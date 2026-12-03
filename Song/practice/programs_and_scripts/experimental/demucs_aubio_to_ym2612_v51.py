from fullrange_6stem_v51 import extract_fullrange_6stem
from stem_closed_loop_v46 import extract_closed_loop_voices
#!/usr/bin/env python3
"""
Neural LAION-CLAP Genre/Section Classifier + Spotify Basic-Pitch Polyphonic Transcription
+ Demucs Stem Separation -> Sega Genesis YM2612 24-Patch Exporter.
"""
import argparse
import os
import subprocess
import numpy as np
import soundfile as sf
import scipy.signal as sig
import librosa
import torch
from transformers import ClapModel, ClapProcessor
import basic_pitch
from basic_pitch.inference import predict as bp_predict
ONNX_MODEL = os.path.join(os.path.dirname(basic_pitch.__file__), "saved_models/icassp_2022/nmp.onnx")

GENRE_PROFILES = [
    ("Death Row G-Funk / Rap", "hip hop rap music with rapping vocals and beat", (22, 16, 9)),
    ("West Coast G-Funk Synth", "west coast g-funk hip hop with deep bass and high synthesizer", (3, 16, 9)),
    ("Brutal Death Metal", "brutal death metal with blast beats and growled vocals", (0, 8, 21)),
    ("Yngwie Neoclassical Shred", "neoclassical shred metal with harpsichord and fast guitar solos", (1, 0, 21)),
    ("NWOBHM Twin-Lead Metal", "1980s heavy metal with twin guitars and galloping bass", (0, 8, 4)),
    ("Judas Priest 86 Synth-Metal", "1980s synth metal with bright brass synthesizer and soaring vocals", (0, 2, 4)),
    ("Dio Classic Heavy Metal", "classic heavy metal with powerful operatic vocals and organ", (5, 6, 9)),
    ("MJ Cyber-Funk Dance", "1980s funk pop dance music with slap bass and clavinet", (5, 16, 4)),
    ("Slow Clean Ballad", "slow emotional ballad with clean acoustic guitar", (5, 7, 13)),
]

_CLAP = None
def get_clap():
    global _CLAP
    if _CLAP is None:
        proc = ClapProcessor.from_pretrained("laion/clap-htsat-unfused")
        model = ClapModel.from_pretrained("laion/clap-htsat-unfused")
        model.eval()
        _CLAP = (proc, model)
    return _CLAP

def classify_song_with_clap(audio_file):
    proc, model = get_clap()
    y, _ = librosa.load(audio_file, sr=48000)
    dur = len(y) / 48000.0
    starts = [t for t in (8.0, dur * 0.35, dur * 0.65) if (t + 15.0) <= dur]
    chunks = [y[int(t * 48000) : int((t + 15.0) * 48000)] for t in starts] or [y[: min(len(y), 48000 * 15)]]
    labels = [g[1] for g in GENRE_PROFILES]
    inputs = proc(text=labels, audio=chunks, sampling_rate=48000, return_tensors="pt", padding=True)
    with torch.no_grad():
        probs = model(**inputs).logits_per_audio.softmax(dim=-1).mean(dim=0).tolist()
    best_idx = int(np.argmax(probs))
    name, _, patches = GENRE_PROFILES[best_idx]
    return name, round(probs[best_idx], 3), patches

def detect_bpm_librosa(drums_wav):
    y, sr = librosa.load(drums_wav, sr=22050)
    tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
    bpm = float(np.asarray(tempo).reshape(-1)[0]) if np.asarray(tempo).size > 0 else 92.0
    while bpm < 72.0:
        bpm *= 2.0
    while bpm > 175.0:
        bpm *= 0.5
    return round(bpm, 1)

def detect_dark_scale_mask(midi_notes):
    pc_hist = np.zeros(12)
    for m in midi_notes:
        if m > 0:
            pc_hist[int(round(m)) % 12] += 1.0
    if pc_hist.sum() == 0:
        return {5, 7, 8, 10, 0, 1, 4}
    raw_tmpls = ("0,2,3,5,7,8,10", "0,2,3,5,7,8,11", "0,1,3,5,7,8,10", "0,3,5,7,10")
    templates = tuple(tuple(map(int, t.split(","))) for t in raw_tmpls)
    best_score, best_pcs = -1.0, {5, 7, 8, 10, 0, 1, 4}
    for root in range(12):
        for tmpl in templates:
            pcs = {(root + iv) % 12 for iv in tmpl}
            score = sum(pc_hist[p] for p in pcs) + 1.5 * pc_hist[root]
            if score > best_score:
                best_score, best_pcs = score, pcs
    return best_pcs

def snap_midi_to_ym(midi_val, allowed_pcs, ref_midi=60.0, fold_bass=False):
    m_int = int(round(midi_val))
    if (m_int % 12) not in allowed_pcs:
        for delta in (-1, 1, -2, 2):
            if ((m_int + delta) % 12) in allowed_pcs:
                m_int += delta
                break
    semi = m_int - 53
    while semi < 0:
        semi += 12
    while semi > 24:
        semi -= 12
    return (semi % 12) if fold_bass else semi

def build_beat_grid_times(drums_wav, bpm):
    y, sr = librosa.load(drums_wav, sr=22050)
    _, beat_frames = librosa.beat.beat_track(y=y, sr=sr, bpm=bpm)
    beat_times = librosa.frames_to_time(beat_frames, sr=sr)
    step_sec = 60.0 / bpm / 4.0
    if len(beat_times) < 8:
        return np.arange(1025) * step_sec
    # Subdivide each real beat into 4 exact 16th-note timestamps to lock onto human swing/groove
    grid = [0.0]
    for b in range(len(beat_times) - 1):
        t0, t1 = float(beat_times[b]), float(beat_times[b + 1])
        for sub in range(1, 5):
            grid.append(t0 + (t1 - t0) * (sub / 4.0))
    while len(grid) < 1025:
        grid.append(grid[-1] + step_sec)
    return np.array(grid[:1025], dtype=np.float64)

def transcribe_phrased_stem(wav_path, grid_times, min_midi, max_midi, allowed_pcs, voices=1, energy_pct=45, onset_delta=0.14, min_hold=2):
    y, sr = librosa.load(wav_path, sr=22050)
    y_harm = librosa.effects.harmonic(y, margin=3.0)
    hop_s = 256
    n_bins = max(24, max_midi - min_midi + 1)
    fmin = float(librosa.midi_to_hz(min_midi))
    C = np.abs(librosa.cqt(y_harm, sr=sr, hop_length=hop_s, fmin=fmin, n_bins=n_bins, bins_per_octave=12))
    ft = librosa.frames_to_time(np.arange(C.shape[1]), sr=sr, hop_length=hop_s)

    onset_frames = librosa.onset.onset_detect(y=y_harm, sr=sr, hop_length=hop_s, backtrack=True, delta=onset_delta)
    onset_times = librosa.frames_to_time(onset_frames, sr=sr, hop_length=hop_s)
    onset_steps = {int(np.searchsorted(grid_times, t)) for t in onset_times if t < grid_times[-1]}

    frame_e = C.max(axis=0)
    end_f = int(np.clip(np.searchsorted(ft, grid_times[-1]), 1, len(frame_e)))
    e_thresh = float(np.percentile(frame_e[:end_f], energy_pct))

    v1, v2 = [255] * 1024, [255] * 1024
    hold_left = 0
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
        v1[s] = snap_midi_to_ym(min_midi + int(peaks[0]), allowed_pcs, fold_bass=False)
        if voices > 1:
            v2[s] = snap_midi_to_ym(min_midi + int(peaks[1] if len(peaks) > 1 else peaks[0]), allowed_pcs, fold_bass=False)
        hold_left = max(1, min_hold - 1)
    return (v1, v2) if voices > 1 else v1

def extract_real_groove_drums(drums_wav, grid_times, extreme_metal=False):
    y, sr = librosa.load(drums_wav, sr=22050)
    hop_s = 256
    S = np.abs(librosa.stft(y, n_fft=1024, hop_length=hop_s))
    freqs = librosa.fft_frequencies(sr=sr, n_fft=1024)
    ft = librosa.frames_to_time(np.arange(S.shape[1]), sr=sr, hop_length=hop_s)
    k_flux = np.maximum(0.0, np.diff(S[(freqs >= 35) & (freqs < 130)].mean(axis=0), prepend=0.0))
    s_flux = np.maximum(0.0, np.diff(S[(freqs >= 150) & (freqs < 2400)].mean(axis=0), prepend=0.0))
    h_flux = np.maximum(0.0, np.diff(S[(freqs >= 5000) & (freqs <= 11000)].mean(axis=0), prepend=0.0))
    kp_arr, sp_arr, hp_arr = np.zeros(1024), np.zeros(1024), np.zeros(1024)
    for s in range(1024):
        i0_f = int(np.clip(np.searchsorted(ft, grid_times[s]), 0, len(k_flux) - 1))
        i1_f = int(np.clip(np.searchsorted(ft, grid_times[s + 1]), i0_f + 1, len(k_flux)))
        kp_arr[s] = float(k_flux[i0_f:i1_f].max())
        sp_arr[s] = float(s_flux[i0_f:i1_f].max())
        hp_arr[s] = float(h_flux[i0_f:i1_f].max())
    drums = [0] * 1024
    for s0 in range(0, 1024, 64):
        k_th = float(np.percentile(kp_arr[s0:s0+64], 72 if extreme_metal else 76))
        s_th = float(np.percentile(sp_arr[s0:s0+64], 75 if extreme_metal else 78))
        h_th = float(np.percentile(hp_arr[s0:s0+64], 72))
        for s in range(s0, min(1024, s0 + 64)):
            if sp_arr[s] > s_th and sp_arr[s] >= kp_arr[s] * 0.80:
                drums[s] = 2
            elif kp_arr[s] > k_th:
                drums[s] = 1
            elif hp_arr[s] > h_th and (s % 2 == 0):
                drums[s] = 3
    return drums

FNUM_TABLE = [644, 681, 722, 765, 810, 858, 910, 964, 1021, 1081, 1146, 1214]

def ym_step_to_hz(note_val, block_offset=0):
    if note_val >= 254:
        return 0.0
    semi = int(note_val)
    oct_blk = 3 + block_offset + (semi // 12)
    fnum = FNUM_TABLE[semi % 12]
    return (fnum * 7670454.0) / (144.0 * (2 ** max(1, (21 - oct_blk))))

def render_ym_steps_to_audio(steps, bpm, sr=11025):
    sp_step = max(64, int(round((60.0 / bpm / 4.0) * sr)))
    out = np.zeros(len(steps) * sp_step, dtype=np.float32)
    t_step = np.arange(sp_step, dtype=np.float32) / sr
    voices = [[0.0, 0.0, 0.0] for _ in range(4)]
    blk_offsets, gains = [0, 0, 0, -1], [0.32, 0.24, 0.20, 0.36]
    for s_idx, row in enumerate(steps):
        p0 = s_idx * sp_step
        for v in range(4):
            n = row[v]
            if n == 255:
                voices[v][0], voices[v][2] = 0.0, 0.0
            elif n < 254:
                voices[v][0], voices[v][2] = ym_step_to_hz(n, blk_offsets[v]), 1.0
            if voices[v][0] > 0.0 and voices[v][2] > 0.01:
                ph = voices[v][1] + 2.0 * np.pi * voices[v][0] * t_step
                out[p0 : p0 + sp_step] += (np.sin(ph + 0.65 * np.sin(2.0 * ph)) * voices[v][2] * gains[v]).astype(np.float32)
                voices[v][1] = float(ph[-1] % (2.0 * np.pi))
                voices[v][2] *= 0.86
    return out

def score_against_target_audio(cand_steps, target_y, sr, bpm, start_step=0):
    synth_y = render_ym_steps_to_audio(cand_steps, bpm, sr=sr)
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

def process_one_track(audio_file, track_idx, bpm=0.0, patches="auto", stems_dir="demucs_out", transcriber="spectral", stems_model="htdemucs_6s"):
    song_base = os.path.splitext(os.path.basename(audio_file))[0]
    stem_folder = os.path.join(stems_dir, stems_model, song_base)
    if not os.path.isdir(stem_folder):
        subprocess.run([os.path.expanduser("~/.venv/bin/demucs"), "-n", stems_model, "-j", "4", "-o", stems_dir, audio_file], check=True)
    vox_wav, oth_wav = os.path.join(stem_folder, "vocals.wav"), os.path.join(stem_folder, "other.wav")
    bas_wav, drm_wav = os.path.join(stem_folder, "bass.wav"), os.path.join(stem_folder, "drums.wav")
    if bpm <= 0:
        bpm = detect_bpm_librosa(drm_wav)
    if patches == "auto":
        style, conf, (p1, p2, p3) = classify_song_with_clap(audio_file)
    else:
        style, conf, (p1, p2, p3) = "Manual", 1.0, tuple(map(int, patches.split(",")))
    extreme = ("Death" in style) or (bpm >= 145)
    grid_times = build_beat_grid_times(drm_wav, bpm)
    if transcriber == "spectral":
        ch1_vox, ch2_gtr, ch3_pad, ch4_bass, ch_vol = extract_fullrange_6stem(stem_folder, grid_times, style)
    else:
        ch1_vox, ch2_gtr, ch3_pad, ch4_bass = extract_closed_loop_voices(vox_wav, oth_wav, bas_wav, grid_times, bpm, style, transcriber=transcriber)
        ch_vol = [16] * 1024
    ch6_drm = extract_real_groove_drums(drm_wav, grid_times, extreme_metal=extreme)
    sec_pool = (22, 3, 22, 11) if ('Rap' in style or 'G-Funk' in style) else (p1, p2, 2, 11)
    ch5_sw = [sec_pool[(s // 64) % len(sec_pool)] if (s % 64 == 0) else 255 for s in range(1024)]
    print(f"[Track {track_idx + 1:02d}] {song_base} | BPM={bpm} | CLAP={style} ({conf}) | Patches={p1},{p2},{p3}")
    return list(zip(ch1_vox, ch2_gtr, ch3_pad, ch4_bass, ch6_drm, ch5_sw, ch_vol)), max(4, min(12, int(round(562.5 / bpm)))), (p1, p2, p3)

def main():
    ap = argparse.ArgumentParser(
        description="Demucs Stem Separator + LAION-CLAP Genre Classifier + Neural Basic-Pitch / CQT Closed-Loop YM2612 Exporter",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Examples:\n  ~/.venv/bin/python3 demucs_aubio_to_ym2612.py song.mp3 --track-idx 0\n  ~/.venv/bin/python3 demucs_aubio_to_ym2612.py song.mp3 --track-idx 0 --transcriber neural\n  ~/.venv/bin/python3 demucs_aubio_to_ym2612.py song.mp3 --track-idx 0 --transcriber cqt\n")
    # Transcription engine selector: hybrid (default: Neural Basic-Pitch + CQT closed-loop), neural (Basic-Pitch ONNX only), or cqt (spectral only)
    ap.add_argument("--transcriber", choices=["spectral", "hybrid", "neural", "cqt"], default="spectral",
                    help="Pitch transcription engine: hybrid (default: Neural Basic-Pitch + CQT closed-loop), neural (Basic-Pitch ONNX), or cqt (spectral)")
    ap.add_argument("audio_file")
    ap.add_argument("--bpm", type=float, default=0.0)
    ap.add_argument("--track-idx", type=int, default=0)
    ap.add_argument("--patches", default="auto")
    ap.add_argument("--stems-dir", default="demucs_out")
    ap.add_argument("--stems-model", choices=["htdemucs_6s", "htdemucs"], default="htdemucs_6s", help="Demucs model: htdemucs_6s (6-stem default) or htdemucs (4-stem)")
    args = ap.parse_args()

    steps, tempo, (p1, p2, p3) = process_one_track(args.audio_file, args.track_idx, args.bpm, args.patches, args.stems_dir, args.transcriber, args.stems_model)

    import album_tracks_v39 as alb
    tracks = list(alb.ALBUM_TRACKS)
    tracks[args.track_idx]["steps"] = steps
    tracks[args.track_idx]["tempo"] = tempo
    tracks[args.track_idx]["p1"] = p1
    tracks[args.track_idx]["p2"] = p2
    tracks[args.track_idx]["p3"] = p3

    with open("album_tracks_v39.py", "w", encoding="utf-8") as af:
        af.write('#!/usr/bin/env python3\n"""35-Track Archive (v39, 1024 steps/track)."""\nALBUM_TRACKS = [\n')
        for tr in tracks:
            af.write(f'    {{"title": {tr["title"]!r}, "sub": {tr["sub"]!r}, "tempo": {tr["tempo"]}, "scale": {tr["scale"]}, "pal": {tr["pal"]}, "p1": {tr["p1"]}, "p2": {tr["p2"]}, "p3": {tr["p3"]}, "steps": [\n')
            for row in tr["steps"]:
                af.write(f'        {row!r},\n')
            af.write('    ]},\n')
        af.write(']\n')

if __name__ == "__main__":
    main()
