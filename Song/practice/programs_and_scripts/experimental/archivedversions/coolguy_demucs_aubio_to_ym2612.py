#!/usr/bin/env python3
"""
Demucs Neural Stem Separation + Warm 16-Bit Sega Genesis FM Arrangement Generator
Balances Vocal (Ch1), Lead Guitar (Ch2), Sustained Fifth Pad (Ch3), Punchy FM Bass (Ch4),
and PCM Kick/Snare + PSG Hi-Hat (no buzzing PSG square waves).
"""
import argparse
import os
import subprocess
import numpy as np
import soundfile as sf
import scipy.signal as sig

def load_mono_22k(wav_path):
    y, sr = sf.read(wav_path, dtype="float32", always_2d=False)
    if y.ndim > 1:
        y = y.mean(axis=1)
    if sr != 22050:
        g = np.gcd(sr, 22050)
        y = sig.resample_poly(y, 22050 // g, sr // g).astype(np.float32)
        sr = 22050
    return y, sr

def analyze_stem_timbre(wav_path):
    y, sr = load_mono_22k(wav_path)
    if np.max(np.abs(y)) < 1e-4:
        return 1000.0, 2.0, 0.05
    _, _, S = sig.stft(y, fs=sr, nperseg=1024, noverlap=512)
    mag = np.abs(S) + 1e-12
    freqs = np.fft.rfftfreq(1024, d=1.0 / sr)[:, None]
    centroid = float(np.sum(freqs * mag) / np.sum(mag))
    frame_rms = np.sqrt(np.mean(mag ** 2, axis=0))
    active = frame_rms[frame_rms > np.percentile(frame_rms, 30)]
    crest = float(np.percentile(active, 95) / (np.median(active) + 1e-9)) if len(active) > 0 else 2.0
    flatness = float(np.median(np.exp(np.mean(np.log(mag), axis=0)) / np.mean(mag, axis=0)))
    return centroid, crest, flatness

def auto_select_patches(vocals_wav, other_wav, bass_wav):
    v_cent, v_crest, v_flat = analyze_stem_timbre(vocals_wav)
    o_cent, o_crest, o_flat = analyze_stem_timbre(other_wav)
    b_cent, b_crest, _ = analyze_stem_timbre(bass_wav)
    p1 = 0 if (v_flat > 0.045 or v_cent > 2100) else (3 if (v_cent < 1250 and v_crest < 2.4) else 5)
    if o_flat > 0.04:
        p2 = 8 if o_cent < 1700 else 0
    elif o_crest > 2.8:
        p2 = 1 if o_cent > 1800 else 7
    else:
        p2 = 2 if o_cent > 1500 else 11
    p3 = 4 if (b_crest > 2.3 or b_cent > 320) else 9
    desc = f"vox({int(v_cent)}Hz)->P{p1}, gtr/keys({int(o_cent)}Hz,flat={o_flat:.3f})->P{p2}, bass({int(b_cent)}Hz)->P{p3}"
    return (p1, p2, p3), desc

def estimate_frame_midi(frame, sr, fmin_hz, fmax_hz):
    frame = frame - np.mean(frame)
    if np.max(np.abs(frame)) < 1e-4:
        return -1.0
    win = np.hanning(len(frame))
    spec = np.abs(np.fft.rfft(frame * win, n=8192))
    freqs = np.fft.rfftfreq(8192, d=1.0 / sr)

    max_bin = len(spec) // 3
    hps = spec[:max_bin].copy()
    hps *= spec[0 : max_bin * 2 : 2]
    hps *= spec[0 : max_bin * 3 : 3]

    valid = np.where((freqs[:max_bin] >= fmin_hz) & (freqs[:max_bin] <= fmax_hz))[0]
    if len(valid) == 0:
        return -1.0
    best_bin = valid[int(np.argmax(hps[valid]))]
    if hps[best_bin] <= 0:
        return -1.0
    hz = float(freqs[best_bin])
    return 69.0 + 12.0 * np.log2(hz / 440.0)

def detect_dark_scale_mask(midi_notes):
    pc_hist = np.zeros(12)
    for m in midi_notes:
        if m > 0:
            pc_hist[int(round(m)) % 12] += 1.0
    if pc_hist.sum() == 0:
        return {5, 7, 8, 10, 0, 1, 4}

    raw_tmpls = (
        "0,2,3,5,7,8,10",
        "0,2,3,5,7,8,11",
        "0,1,3,5,7,8,10",
        "0,3,5,7,10",
    )
    templates = tuple(tuple(map(int, t.split(","))) for t in raw_tmpls)
    best_score = -1.0
    best_pcs = {5, 7, 8, 10, 0, 1, 4}
    for root in range(12):
        for tmpl in templates:
            pcs = {(root + iv) % 12 for iv in tmpl}
            score = sum(pc_hist[p] for p in pcs) + 1.5 * pc_hist[root]
            if score > best_score:
                best_score = score
                best_pcs = pcs
    return best_pcs

def snap_midi_to_ym(midi_val, allowed_pcs, ref_midi=60.0, fold_bass=False):
    if midi_val <= 0:
        return 255
    while midi_val - ref_midi > 7.5:
        midi_val -= 12.0
    while ref_midi - midi_val > 7.5:
        midi_val += 12.0

    m_int = int(round(midi_val))
    if (m_int % 12) not in allowed_pcs:
        for delta in (-1, 1, -2, 2):
            if ((m_int + delta) % 12) in allowed_pcs:
                m_int += delta
                break

    semi = m_int - 53  # F3 = MIDI 53
    while semi < 0:
        semi += 12
    while semi > 24:
        semi -= 12
    return (semi % 12) if fold_bass else semi

def extract_clean_track(wav_path, bpm, fmin_hz, fmax_hz, grid_div=2, fold_bass=False, allowed_pcs=None, lift_octave=False, energy_pct=30):
    y, sr = load_mono_22k(wav_path)
    step_sec = 60.0 / bpm / 4.0
    hop_s = max(128, int(round(step_sec * sr)))
    n_frames = len(y) // hop_s

    rms = np.array([
        np.sqrt(np.mean(y[i * hop_s : (i + 1) * hop_s] ** 2))
        for i in range(n_frames)
    ], dtype=np.float32)
    rms_thresh = float(np.percentile(rms, energy_pct)) if len(rms) > 0 else 0.005

    raw_midi = []
    for i in range(1024):
        if i >= n_frames or rms[i] < rms_thresh:
            raw_midi.append(-1.0)
            continue
        c = i * hop_s + hop_s // 2
        w0 = max(0, c - 2048)
        w1 = min(len(y), w0 + 4096)
        raw_midi.append(estimate_frame_midi(y[w0:w1], sr, fmin_hz, fmax_hz))

    valid_m = [m for m in raw_midi if m > 0]
    ref_midi = float(np.median(valid_m)) if valid_m else 60.0
    if allowed_pcs is None:
        allowed_pcs = detect_dark_scale_mask(valid_m)

    out = [255] * 1024
    prev_note = 255
    for g_start in range(0, 1024, grid_div):
        window_m = [raw_midi[j] for j in range(g_start, min(1024, g_start + grid_div)) if raw_midi[j] > 0]
        if not window_m:
            prev_note = 255
            continue
        med_m = float(np.median(window_m))
        note = snap_midi_to_ym(med_m, allowed_pcs, ref_midi=ref_midi, fold_bass=fold_bass)
        if lift_octave and note < 12:
            note += 12
        if note == prev_note and (g_start % 8 != 0):
            out[g_start] = 254
        else:
            out[g_start] = note
            prev_note = note
        for k in range(1, grid_div):
            if g_start + k < 1024:
                out[g_start + k] = 254
    return out, allowed_pcs

def build_sustained_fifth_pad(ch4_bass):
    """Sustained half-bar (8-step) power-chord 5th (+7 semitones) on FM Ch3 so the mix breathes."""
    ch3_pad = [255] * 1024
    cur_root = 255
    for i in range(1024):
        b = ch4_bass[i]
        if b < 254:
            cur_root = b
        elif b == 255:
            cur_root = 255
        if i % 8 == 0:
            ch3_pad[i] = ((cur_root + 7) % 24) if cur_root != 255 else 255
        else:
            ch3_pad[i] = 254 if ch3_pad[(i // 8) * 8] != 255 else 255
    return ch3_pad

def extract_drums_quantized(drums_wav, bpm):
    y, sr = load_mono_22k(drums_wav)
    step_sec = 60.0 / bpm / 4.0
    hop_s = max(128, int(round(step_sec * sr)))
    _, _, S = sig.stft(y, fs=sr, nperseg=1024, noverlap=1024 - hop_s)
    mag = np.abs(S)
    freqs = np.fft.rfftfreq(1024, d=1.0 / sr)

    low_e = mag[(freqs >= 40) & (freqs < 150)].mean(axis=0)
    mid_e = mag[(freqs >= 150) & (freqs < 2500)].mean(axis=0)
    hi_e = mag[(freqs >= 4000) & (freqs <= 10000)].mean(axis=0)

    k_th = float(np.percentile(low_e, 70))
    s_th = float(np.percentile(mid_e, 74))
    h_th = float(np.percentile(hi_e, 58))

    drums = []
    for i in range(1024):
        st = i % 16
        if i >= len(low_e):
            drums.append(0)
        elif low_e[i] > k_th and (st % 2 == 0):
            drums.append(1)
        elif mid_e[i] > s_th and (st % 4 == 0):
            drums.append(2)
        elif hi_e[i] > h_th and (st % 2 == 0):
            drums.append(3)
        else:
            drums.append(0)
    return drums

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio_file")
    ap.add_argument("--bpm", type=float, default=92.0)
    ap.add_argument("--track-idx", type=int, default=0)
    ap.add_argument("--patches", default="auto", help="Comma-separated p1,p2,p3 FM patch IDs (default: 5,0,4 warm Genesis mix)")
    ap.add_argument("--stems-dir", default="demucs_out")
    args = ap.parse_args()

    song_base = os.path.splitext(os.path.basename(args.audio_file))[0]
    stem_folder = os.path.join(args.stems_dir, "htdemucs", song_base)
    if not os.path.isdir(stem_folder):
        demucs_bin = os.path.expanduser("~/.venv/bin/demucs")
        print(f"Running Demucs (4 CPU jobs) on {args.audio_file}...")
        subprocess.run([demucs_bin, "-j", "4", "-o", args.stems_dir, args.audio_file], check=True)

    print("Building warm 16-bit Genesis FM mix from separated stems...")
    ch4_bass, key_pcs = extract_clean_track(os.path.join(stem_folder, "bass.wav"), args.bpm, 42.0, 220.0, grid_div=2, fold_bass=True, energy_pct=25)
    ch2_gtr, _ = extract_clean_track(os.path.join(stem_folder, "other.wav"), args.bpm, 130.0, 880.0, grid_div=4, fold_bass=False, allowed_pcs=key_pcs, lift_octave=True, energy_pct=42)
    ch1_vox, _ = extract_clean_track(os.path.join(stem_folder, "vocals.wav"), args.bpm, 160.0, 980.0, grid_div=2, fold_bass=False, allowed_pcs=key_pcs, lift_octave=False, energy_pct=30)
    ch3_pad = build_sustained_fifth_pad(ch4_bass)
    ch6_drm = extract_drums_quantized(os.path.join(stem_folder, "drums.wav"), args.bpm)
    ch5_psg = [255] * 1024  # Keep PSG square muted so FM synthesis stays warm and clean

    if args.patches == "auto":
        (p1, p2, p3), desc = auto_select_patches(
            os.path.join(stem_folder, "vocals.wav"),
            os.path.join(stem_folder, "other.wav"),
            os.path.join(stem_folder, "bass.wav"),
        )
        print("Auto-matched YM2612 patches:", desc)
    else:
        p1, p2, p3 = map(int, args.patches.split(","))

    import album_tracks_v39 as alb
    tracks = list(alb.ALBUM_TRACKS)
    tracks[args.track_idx]["steps"] = list(zip(ch1_vox, ch2_gtr, ch3_pad, ch4_bass, ch6_drm, ch5_psg))
    tracks[args.track_idx]["tempo"] = max(4, min(12, int(round(562.5 / args.bpm))))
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
    print(f"Updated Track {args.track_idx + 1} with warm Genesis FM mix (tempo={tracks[args.track_idx]['tempo']}, patches={p1},{p2},{p3}, dark_key={sorted(key_pcs)})!")

if __name__ == "__main__":
    main()
