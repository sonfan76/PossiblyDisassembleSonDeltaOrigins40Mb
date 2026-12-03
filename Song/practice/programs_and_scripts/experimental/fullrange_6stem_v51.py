import os
import numpy as np
import scipy.signal as sig
import librosa

def _hz_to_ym_fullrange(hz):
    if hz <= 24.0:
        return 255
    midi = 69.0 + 12.0 * np.log2(hz / 440.0)
    return int(np.clip(round(midi) - 24, 0, 84))

def _stem_rms_db(wav_path):
    if not wav_path or not os.path.isfile(wav_path):
        return -99.0
    y, _ = librosa.load(wav_path, sr=11025, duration=45.0)
    rms = float(np.sqrt(np.mean(y ** 2))) if len(y) > 0 else 0.0
    return 20.0 * np.log10(rms + 1e-9)

def trace_fullrange_voice(wav_path, grid_times, min_midi, max_midi, gate_pct=34, min_hold=2):
    if _stem_rms_db(wav_path) < -38.0:
        return [255] * 1024, [24] * 1024
    y, sr = librosa.load(wav_path, sr=22050)
    y_harm = librosa.effects.harmonic(y, margin=2.5)
    hop_s = 256
    n_bins = max(12, max_midi - min_midi + 1)
    C = np.abs(librosa.cqt(y_harm, sr=sr, hop_length=hop_s, fmin=float(librosa.midi_to_hz(min_midi)), n_bins=n_bins, bins_per_octave=12))
    ft = librosa.frames_to_time(np.arange(C.shape[1]), sr=sr, hop_length=hop_s)
    frame_e = C.max(axis=0)
    end_f = int(np.clip(np.searchsorted(ft, grid_times[-1]), 1, len(frame_e)))
    max_e = float(np.max(frame_e[:end_f])) + 1e-9
    thresh = max(float(np.percentile(frame_e[:end_f], gate_pct)), max_e * 0.12)

    notes, vols, prev, hold_rem = [255] * 1024, [28] * 1024, 255, 0
    for s in range(1024):
        i0 = int(np.clip(np.searchsorted(ft, grid_times[s]), 0, C.shape[1] - 1))
        i1 = int(np.clip(np.searchsorted(ft, grid_times[s + 1]), i0 + 1, C.shape[1]))
        col = C[:, i0:i1].mean(axis=1)
        pk_val = float(col.max())
        if pk_val < thresh:
            prev, hold_rem = 255, 0
            continue
        norm_amp = float(np.clip(pk_val / max_e, 0.05, 1.0))
        vols[s] = int(np.clip(round(34.0 - 26.0 * (norm_amp ** 0.55)), 8, 36))
        if hold_rem > 0 and prev < 254:
            notes[s] = 254
            hold_rem -= 1
            continue
        pks, _ = sig.find_peaks(col, distance=2, prominence=pk_val * 0.24)
        best_bin = int(pks[np.argmax(col[pks])]) if len(pks) > 0 else int(np.argmax(col))
        note = _hz_to_ym_fullrange(float(librosa.midi_to_hz(min_midi + best_bin)))
        notes[s] = 254 if note == prev else note
        prev = note
        hold_rem = max(0, min_hold - 1)
    return notes, vols

def extract_fullrange_6stem(stem_folder, grid_times, style):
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

    ch1, v1 = trace_fullrange_voice(lead_wav, grid_times, 60, 96, gate_pct=34, min_hold=2)
    ch2, v2 = trace_fullrange_voice(sec_stem, grid_times, 52, 79, gate_pct=32, min_hold=3)
    ch3, _ = trace_fullrange_voice(top_stem, grid_times, 45, 67, gate_pct=28, min_hold=4)
    ch4, _ = trace_fullrange_voice(bas, grid_times, 24, 55, gate_pct=22, min_hold=2)
    vols = [min(v1[s], v2[s]) for s in range(1024)]
    print(f"   v51 Full 7.5-Octave + Dynamic TL: lead={os.path.basename(lead_wav)} ({_stem_rms_db(lead_wav):.1f}dB)")
    return ch1, ch2, ch3, ch4, vols
