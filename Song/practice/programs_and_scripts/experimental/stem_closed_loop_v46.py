from neural_bp_engine import transcribe_neural_bp
import os
import numpy as np
import scipy.signal as sig
import librosa

FNUM_TABLE = [644, 681, 722, 765, 810, 858, 910, 964, 1021, 1081, 1146, 1214]

def snap_chromatic_ym(midi_val):
    semi = int(round(midi_val)) - 53
    while semi < 0:
        semi += 12
    while semi > 24:
        semi -= 12
    return semi

def transcribe_band_stem(wav_path, grid_times, min_midi, max_midi, voices=1, energy_pct=50, onset_delta=0.15, min_hold=3, tilt_high=False):
    y, sr = librosa.load(wav_path, sr=22050)
    y_harm = librosa.effects.harmonic(y, margin=3.0)
    hop_s = 256
    n_bins = max(16, max_midi - min_midi + 1)
    C = np.abs(librosa.cqt(y_harm, sr=sr, hop_length=hop_s, fmin=float(librosa.midi_to_hz(min_midi)), n_bins=n_bins, bins_per_octave=12))
    if tilt_high:
        C = C * np.linspace(0.85, 1.25, n_bins, dtype=np.float32)[:, None]
    ft = librosa.frames_to_time(np.arange(C.shape[1]), sr=sr, hop_length=hop_s)
    onset_frames = librosa.onset.onset_detect(y=y_harm, sr=sr, hop_length=hop_s, backtrack=True, delta=onset_delta)
    onset_steps = {int(np.searchsorted(grid_times, t)) for t in librosa.frames_to_time(onset_frames, sr=sr, hop_length=hop_s) if t < grid_times[-1]}
    frame_e = C.max(axis=0)
    end_f = int(np.clip(np.searchsorted(ft, grid_times[-1]), 1, len(frame_e)))
    e_thresh = float(np.percentile(frame_e[:end_f], energy_pct))
    v1, v2, hold_left = [255] * 1024, [255] * 1024, 0
    for s in range(1024):
        i0_f = int(np.clip(np.searchsorted(ft, grid_times[s]), 0, C.shape[1] - 1))
        i1_f = int(np.clip(np.searchsorted(ft, grid_times[s + 1]), i0_f + 1, C.shape[1]))
        col = C[:, i0_f:i1_f].mean(axis=1)
        if col.max() < e_thresh:
            hold_left = 0
            continue
        if hold_left > 0 and (s not in onset_steps):
            v1[s] = 254
            if voices > 1:
                v2[s] = 254
            hold_left -= 1
            continue
        peaks, _ = sig.find_peaks(col, distance=3, prominence=col.max() * 0.25)
        peaks = np.array([int(np.argmax(col))]) if len(peaks) == 0 else peaks[np.argsort(col[peaks])[::-1]]
        v1[s] = snap_chromatic_ym(min_midi + int(peaks[0]))
        if voices > 1:
            v2[s] = snap_chromatic_ym(min_midi + int(peaks[1] if len(peaks) > 1 else peaks[0]))
        # If this is a sharp transient attack after an active note, insert 1-step release so FM re-attacks crisply
        if s > 0 and (s in onset_steps) and v1[s - 1] != 255 and abs(v1[s] - (v1[s - 1] if v1[s - 1] < 254 else v1[s])) >= 3:
            v1[s - 1] = 255
            if voices > 1:
                v2[s - 1] = 255
        hold_left = max(1, min_hold - 1)
    return (v1, v2) if voices > 1 else v1
    return (v1, v2) if voices > 1 else v1

def ym_step_to_hz(note_val, block_offset=0):
    if note_val >= 254:
        return 0.0
    semi = int(note_val)
    oct_blk = 3 + block_offset + (semi // 12)
    return (FNUM_TABLE[semi % 12] * 7670454.0) / (144.0 * (2 ** max(1, (21 - oct_blk))))

def render_stem_voices(voice_rows, bpm, blk_offsets, gains, sr=11025):
    sp_step = max(64, int(round((60.0 / bpm / 4.0) * sr)))
    out = np.zeros(len(voice_rows) * sp_step, dtype=np.float32)
    t_step = np.arange(sp_step, dtype=np.float32) / sr
    voices = [[0.0, 0.0, 0.0] for _ in blk_offsets]
    for s_idx, row in enumerate(voice_rows):
        p0 = s_idx * sp_step
        for v in range(len(blk_offsets)):
            n = row[v]
            if n == 255:
                voices[v][0], voices[v][2] = 0.0, 0.0
            elif n < 254:
                voices[v][0], voices[v][2] = ym_step_to_hz(n, blk_offsets[v]), 1.0
            if voices[v][0] > 0.0 and voices[v][2] > 0.01:
                ph = voices[v][1] + 2.0 * np.pi * voices[v][0] * t_step
                out[p0 : p0 + sp_step] += (np.sin(ph + 0.55 * np.sin(2.0 * ph)) * voices[v][2] * gains[v]).astype(np.float32)
                voices[v][1] = float(ph[-1] % (2.0 * np.pi))
                voices[v][2] *= 0.88
    return out

def score_stem_match(synth_y, target_y, sr, bpm, start_step=0):
    sp_step = max(64, int(round((60.0 / bpm / 4.0) * sr)))
    t0, t1 = start_step * sp_step, min(len(target_y), start_step * sp_step + len(synth_y))
    if t1 - t0 < sp_step * 4:
        return 0.0
    seg_tgt, seg_syn = target_y[t0:t1], synth_y[: t1 - t0]
    c_tgt = librosa.feature.chroma_stft(y=seg_tgt, sr=sr, hop_length=sp_step, n_fft=2048)
    c_syn = librosa.feature.chroma_stft(y=seg_syn, sr=sr, hop_length=sp_step, n_fft=2048)
    m_tgt = librosa.power_to_db(librosa.feature.melspectrogram(y=seg_tgt, sr=sr, hop_length=sp_step, n_mels=32), ref=np.max)
    m_syn = librosa.power_to_db(librosa.feature.melspectrogram(y=seg_syn, sr=sr, hop_length=sp_step, n_mels=32), ref=np.max)
    m = min(c_tgt.shape[1], c_syn.shape[1], m_tgt.shape[1], m_syn.shape[1])
    if m < 4:
        return 0.0
    c_tgt, c_syn, m_tgt, m_syn = c_tgt[:, :m], c_syn[:, :m], m_tgt[:, :m], m_syn[:, :m]
    chroma_sim = float(np.mean(np.sum(c_tgt * c_syn, axis=0) / ((np.linalg.norm(c_tgt, axis=0) * np.linalg.norm(c_syn, axis=0)) + 1e-8)))
    e_tgt, e_syn = librosa.feature.rms(y=seg_tgt, hop_length=sp_step)[0][:m], librosa.feature.rms(y=seg_syn, hop_length=sp_step)[0][:m]
    env_corr = float(np.corrcoef(e_tgt, e_syn)[0, 1]) if (np.std(e_tgt) > 1e-6 and np.std(e_syn) > 1e-6) else 0.0
    mel_corr = float(np.corrcoef(m_tgt.ravel(), m_syn.ravel())[0, 1]) if (np.std(m_tgt) > 1e-6 and np.std(m_syn) > 1e-6) else 0.0
    return 0.45 * chroma_sim + 0.30 * max(0.0, env_corr) + 0.25 * max(0.0, mel_corr)
    return 0.45 * chroma_sim + 0.30 * max(0.0, env_corr) + 0.25 * max(0.0, mel_corr)

def optimize_stem_candidates(cands, target_y, sr, bpm, blk_offsets, gains):
    best_all, scores = [None] * 1024, []
    for s0 in range(0, 1024, 64):
        best_sc, best_blk = -1.0, cands[0][s0 : s0 + 64]
        for c in cands:
            blk = c[s0 : s0 + 64]
            syn = render_stem_voices(blk, bpm, blk_offsets, gains, sr=sr)
            sc = score_stem_match(syn, target_y, sr, bpm, start_step=s0)
            if sc > best_sc:
                best_sc, best_blk = sc, blk
        best_all[s0 : s0 + 64] = best_blk
        scores.append(best_sc)
    return best_all, float(np.mean(scores))

def extract_closed_loop_voices(vox_wav, oth_wav, bas_wav, grid_times, bpm, style, transcriber="hybrid"):
    """
    Closed-loop YM2612 voice extractor supporting three transcription engines:
      - 'neural': Spotify Basic-Pitch ONNX neural note detection (start, end, pitch, amplitude)
      - 'cqt'   : Harmonic-separated Constant-Q spectral peak tracker
      - 'hybrid': Generates candidates from BOTH Neural Basic-Pitch and CQT, then uses the
                  Python YM2612 synthesizer to pick whichever matches each 4-bar stem best.
    """
    bas_y, sr_b = librosa.load(bas_wav, sr=11025)
    bass_cands = []
    if transcriber in ("neural", "hybrid"):
        for ot, ft, ap in ((0.42, 0.30, 25), (0.50, 0.35, 40)):
            bass_cands.append([(n,) for n in transcribe_neural_bp(bas_wav, grid_times, 28, 52, 1, ot, ft, ap)])
    if transcriber in ("cqt", "hybrid"):
        for ep, od, mh in ((26, 0.12, 3), (34, 0.14, 2), (22, 0.10, 4), (40, 0.16, 2)):
            bass_cands.append([(n,) for n in transcribe_band_stem(bas_wav, grid_times, 28, 50, 1, ep, od, mh)])
    best_bass, b_sc = optimize_stem_candidates(bass_cands, bas_y, sr_b, bpm, [-1], [0.45])
    ch4_bass = [r[0] for r in best_bass]

    oth_y, sr_o = librosa.load(oth_wav, sr=11025)
    is_gfunk = ("Rap" in style or "G-Funk" in style)
    lead_src = oth_wav if is_gfunk else vox_wav
    lead_hi = 77 if is_gfunk else 84
    lead_y, _ = librosa.load(lead_src, sr=11025)
    target_harm_y = 0.55 * oth_y + 0.45 * lead_y[:len(oth_y)]

    mel_cands = []
    if transcriber in ("neural", "hybrid"):
        for ot, ft, ap in ((0.45, 0.32, 30), (0.52, 0.38, 45)):
            v1_n = transcribe_neural_bp(lead_src, grid_times, 55, lead_hi, 1, ot, ft, ap)
            v2_n, v3_n = transcribe_neural_bp(oth_wav, grid_times, 46, 72, 2, ot, ft, ap)
            mel_cands.append(list(zip(v1_n, v2_n, v3_n)))
    if transcriber in ("cqt", "hybrid"):
        for ep_hi, ep_lo, od, mh in ((34, 30, 0.12, 3), (42, 36, 0.14, 2), (28, 26, 0.10, 4), (48, 42, 0.16, 2)):
            v1_c = transcribe_band_stem(lead_src, grid_times, 56, lead_hi, 1, ep_hi, od, mh, tilt_high=True)
            v2_c, v3_c = transcribe_band_stem(oth_wav, grid_times, 48, 67, 2, ep_lo, od, max(4, mh), tilt_high=False)
            mel_cands.append(list(zip(v1_c, v2_c, v3_c)))
    best_mel, m_sc = optimize_stem_candidates(mel_cands, target_harm_y, sr_o, bpm, [0, 0, 0], [0.36, 0.26, 0.22])
    ch1_vox, ch2_gtr, ch3_pad = ([r[i] for r in best_mel] for i in range(3))
    print(f"   Closed-Loop Stem Match [{transcriber.upper()}]: Bass={b_sc:.3f} | Melody/Harmony={m_sc:.3f}")
    return ch1_vox, ch2_gtr, ch3_pad, ch4_bass

    return 0.45 * chroma_sim + 0.30 * max(0.0, env_corr) + 0.25 * max(0.0, mel_corr)
