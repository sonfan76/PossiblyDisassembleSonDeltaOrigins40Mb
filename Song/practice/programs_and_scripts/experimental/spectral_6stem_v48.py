import os
import numpy as np
import scipy.signal as sig
import librosa

def _hz_to_ym_step(hz):
    if hz <= 20.0:
        return 255
    midi = 69.0 + 12.0 * np.log2(hz / 440.0)
    semi = int(round(midi)) - 53
    while semi < 0:
        semi += 12
    while semi > 24:
        semi -= 12
    return semi

def _stem_rms_db(wav_path):
    if not wav_path or not os.path.isfile(wav_path):
        return -99.0
    y, _ = librosa.load(wav_path, sr=11025, duration=45.0)
    rms = float(np.sqrt(np.mean(y ** 2))) if len(y) > 0 else 0.0
    return 20.0 * np.log10(rms + 1e-9)

def trace_locked_register(wav_path, grid_times, min_midi, max_midi, gate_pct=36, min_hold=3):
    if _stem_rms_db(wav_path) < -38.0:
        return [255] * 1024
    y, sr = librosa.load(wav_path, sr=22050)
    y_harm = librosa.effects.harmonic(y, margin=3.0)
    hop_s = 256
    n_bins = max(12, max_midi - min_midi + 1)
    C = np.abs(librosa.cqt(y_harm, sr=sr, hop_length=hop_s, fmin=float(librosa.midi_to_hz(min_midi)), n_bins=n_bins, bins_per_octave=12))
    ft = librosa.frames_to_time(np.arange(C.shape[1]), sr=sr, hop_length=hop_s)
    frame_e = C.max(axis=0)
    end_f = int(np.clip(np.searchsorted(ft, grid_times[-1]), 1, len(frame_e)))
    thresh = max(float(np.percentile(frame_e[:end_f], gate_pct)), float(np.max(frame_e[:end_f])) * 0.14)

    out, prev, hold_rem = [255] * 1024, 255, 0
    for s in range(1024):
        i0 = int(np.clip(np.searchsorted(ft, grid_times[s]), 0, C.shape[1] - 1))
        i1 = int(np.clip(np.searchsorted(ft, grid_times[s + 1]), i0 + 1, C.shape[1]))
        col = C[:, i0:i1].mean(axis=1)
        if col.max() < thresh:
            prev, hold_rem = 255, 0
            continue
        if hold_rem > 0 and prev < 254:
            out[s] = 254
            hold_rem -= 1
            continue
        pks, _ = sig.find_peaks(col, distance=3, prominence=col.max() * 0.25)
        best_bin = int(pks[np.argmax(col[pks])]) if len(pks) > 0 else int(np.argmax(col))
        note = _hz_to_ym_step(float(librosa.midi_to_hz(min_midi + best_bin)))
        out[s] = 254 if note == prev else note
        prev = note
        hold_rem = max(0, min_hold - 1)
    return out

def extract_spectral_6stem_voices(stem_folder, grid_times, style):
    vox = os.path.join(stem_folder, "vocals.wav")
    gtr = os.path.join(stem_folder, "guitar.wav")
    pno = os.path.join(stem_folder, "piano.wav")
    oth = os.path.join(stem_folder, "other.wav")
    bas = os.path.join(stem_folder, "bass.wav")

    pitched = [(w, _stem_rms_db(w)) for w in (oth, gtr, pno) if _stem_rms_db(w) >= -38.0]
    pitched.sort(key=lambda x: x[1], reverse=True)
    top_stem = pitched[0][0] if pitched else oth
    sec_stem = pitched[1][0] if len(pitched) > 1 else top_stem
    is_gfunk = ("Rap" in style or "G-Funk" in style)
    lead_wav = top_stem if is_gfunk else (vox if _stem_rms_db(vox) >= -36.0 else top_stem)

    ch1 = trace_locked_register(lead_wav, grid_times, 64, 83, gate_pct=38, min_hold=3)
    ch2 = trace_locked_register(sec_stem, grid_times, 55, 67, gate_pct=34, min_hold=4)
    ch3 = trace_locked_register(top_stem, grid_times, 48, 59, gate_pct=30, min_hold=6)
    ch4 = trace_locked_register(bas, grid_times, 28, 52, gate_pct=24, min_hold=3)
    print(f"   v50 Register-Locked 6-Stem: lead={os.path.basename(lead_wav)} ({_stem_rms_db(lead_wav):.1f}dB)")
    return ch1, ch2, ch3, ch4
