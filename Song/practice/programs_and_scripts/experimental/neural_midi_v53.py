#!/usr/bin/env python3
import argparse, os, subprocess
import numpy as np
import librosa, torch
from transformers import ClapModel, ClapProcessor
import basic_pitch
from basic_pitch.inference import predict as bp_predict

ONNX_MODEL = os.path.join(os.path.dirname(basic_pitch.__file__), "saved_models/icassp_2022/nmp.onnx")

GENRE_PROFILES = [
    ("Death Row G-Funk / Rap", "hip hop rap music with rapping vocals and beat", (22, 11, 9)),
    ("West Coast G-Funk Synth", "west coast g-funk hip hop with deep bass and high synthesizer", (3, 22, 9)),
    ("Brutal Death Metal", "brutal death metal with blast beats and growled vocals", (0, 8, 21)),
    ("Yngwie Neoclassical Shred", "neoclassical shred metal with harpsichord and fast guitar solos", (1, 0, 21)),
    ("NWOBHM Twin-Lead Metal", "1980s heavy metal with twin guitars and galloping bass", (0, 8, 4)),
    ("Judas Priest 86 Synth-Metal", "1980s synth metal with bright brass synthesizer and soaring vocals", (0, 2, 4)),
    ("Dio Classic Heavy Metal", "classic heavy metal with powerful operatic vocals and organ", (5, 6, 9)),
    ("MJ Cyber-Funk Dance", "1980s funk pop dance music with slap bass and clavinet", (5, 16, 4)),
    ("Slow Clean Ballad", "slow emotional ballad with clean acoustic guitar", (5, 7, 13)),
]

def classify_song(audio_file):
    proc = ClapProcessor.from_pretrained("laion/clap-htsat-unfused")
    model = ClapModel.from_pretrained("laion/clap-htsat-unfused")
    model.eval()
    y, _ = librosa.load(audio_file, sr=48000)
    dur = len(y) / 48000.0
    starts = [t for t in (8.0, dur * 0.35, dur * 0.65) if (t + 15.0) <= dur]
    chunks = [y[int(t * 48000):int((t + 15.0) * 48000)] for t in starts] or [y[:min(len(y), 48000 * 15)]]
    inputs = proc(text=[g[1] for g in GENRE_PROFILES], audio=chunks, sampling_rate=48000, return_tensors="pt", padding=True)
    with torch.no_grad():
        probs = model(**inputs).logits_per_audio.softmax(dim=-1).mean(dim=0).tolist()
    idx = int(np.argmax(probs))
    return GENRE_PROFILES[idx][0], round(probs[idx], 3), GENRE_PROFILES[idx][2]

def build_grid(drums_wav, bpm_override=0.0):
    y, sr = librosa.load(drums_wav, sr=22050)
    tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
    bpm = bpm_override if bpm_override > 0 else (float(np.asarray(tempo).reshape(-1)[0]) if np.asarray(tempo).size > 0 else 92.0)
    while bpm < 72.0: bpm *= 2.0
    while bpm > 175.0: bpm *= 0.5
    bpm = round(bpm, 1)
    beat_times = librosa.frames_to_time(beat_frames, sr=sr)
    step_sec = 60.0 / bpm / 4.0
    if len(beat_times) < 8:
        return np.arange(1025) * step_sec, bpm, y, sr
    grid = [0.0]
    for b in range(len(beat_times) - 1):
        t0, t1 = float(beat_times[b]), float(beat_times[b + 1])
        for sub in range(1, 5): grid.append(t0 + (t1 - t0) * (sub / 4.0))
    while len(grid) < 1025: grid.append(grid[-1] + step_sec)
    return np.array(grid[:1025], dtype=np.float64), bpm, y, sr

def run_basic_pitch_midi(wav_path, onset_th=0.42, frame_th=0.28):
    _, midi_data, _ = bp_predict(wav_path, ONNX_MODEL, onset_threshold=onset_th, frame_threshold=frame_th, minimum_note_length=80)
    notes = [(float(n.start), float(n.end), int(n.pitch), int(n.velocity)) for inst in midi_data.instruments for n in inst.notes]
    notes.sort(key=lambda x: (x[0], -x[2]))
    return midi_data, notes

def assign_polyphonic_voices(notes, grid_times, min_midi=38, max_midi=96):
    ch1, ch2, ch3, vols = [255] * 1024, [255] * 1024, [255] * 1024, [20] * 1024
    prev_p = [-1, -1, -1]
    filtered = [n for n in notes if min_midi <= n[2] <= max_midi and n[0] < grid_times[-1]]
    for s in range(1024):
        t0, t1 = grid_times[s], grid_times[s + 1]
        active = [n for n in filtered if n[0] <= 0.5 * (t0 + t1) and n[1] >= t0 + 0.25 * (t1 - t0)]
        if not active:
            prev_p = [-1, -1, -1]
            continue
        active.sort(key=lambda x: (-x[2], -x[3]))
        distinct = []
        for n in active:
            if all(abs(n[2] - d[2]) >= 2 for d in distinct): distinct.append(n)
            if len(distinct) == 3: break
        vols[s] = int(np.clip(round(32.0 - (max(n[3] for n in distinct) / 127.0) * 22.0), 8, 32))
        for v_i, ch_arr in enumerate((ch1, ch2, ch3)):
            if v_i >= len(distinct):
                prev_p[v_i] = -1
                continue
            st_t, _, pitch, _ = distinct[v_i]
            ym_note = int(np.clip(pitch - 24, 0, 84))
            if ym_note == prev_p[v_i] and st_t < t0 - 0.02:
                ch_arr[s] = 254
            else:
                ch_arr[s], prev_p[v_i] = ym_note, ym_note
    return ch1, ch2, ch3, vols

def assign_bass_voice(notes, grid_times):
    ch4, prev_p = [255] * 1024, -1
    filtered = [n for n in notes if 24 <= n[2] <= 58 and n[0] < grid_times[-1]]
    for s in range(1024):
        t0, t1 = grid_times[s], grid_times[s + 1]
        active = [n for n in filtered if n[0] <= 0.5 * (t0 + t1) and n[1] >= t0 + 0.20 * (t1 - t0)]
        if not active:
            prev_p = -1
            continue
        active.sort(key=lambda x: (x[2], -x[3]))
        st_t, _, pitch, _ = active[0]
        ym_note = int(np.clip(pitch - 24, 0, 84))
        ch4[s] = 254 if (ym_note == prev_p and st_t < t0 - 0.02) else ym_note
        prev_p = ym_note
    return ch4

def extract_drums(y, sr, grid_times, extreme_metal=False):
    hop_s = 256
    S = np.abs(librosa.stft(y, n_fft=1024, hop_length=hop_s))
    freqs = librosa.fft_frequencies(sr=sr, n_fft=1024)
    ft = librosa.frames_to_time(np.arange(S.shape[1]), sr=sr, hop_length=hop_s)
    k_flux = np.maximum(0.0, np.diff(S[(freqs >= 35) & (freqs < 130)].mean(axis=0), prepend=0.0))
    s_flux = np.maximum(0.0, np.diff(S[(freqs >= 150) & (freqs < 2400)].mean(axis=0), prepend=0.0))
    h_flux = np.maximum(0.0, np.diff(S[(freqs >= 5000) & (freqs <= 11000)].mean(axis=0), prepend=0.0))
    kp, sp, hp = np.zeros(1024), np.zeros(1024), np.zeros(1024)
    for s in range(1024):
        i0 = int(np.clip(np.searchsorted(ft, grid_times[s]), 0, len(k_flux) - 1))
        i1 = int(np.clip(np.searchsorted(ft, grid_times[s + 1]), i0 + 1, len(k_flux)))
        kp[s], sp[s], hp[s] = float(k_flux[i0:i1].max()), float(s_flux[i0:i1].max()), float(h_flux[i0:i1].max())
    drums = [0] * 1024
    for s0 in range(0, 1024, 64):
        k_th = float(np.percentile(kp[s0:s0+64], 72 if extreme_metal else 76))
        s_th = float(np.percentile(sp[s0:s0+64], 75 if extreme_metal else 78))
        h_th = float(np.percentile(hp[s0:s0+64], 72))
        for s in range(s0, min(1024, s0 + 64)):
            if sp[s] > s_th and sp[s] >= kp[s] * 0.80: drums[s] = 2
            elif kp[s] > k_th: drums[s] = 1
            elif hp[s] > h_th and (s % 2 == 0): drums[s] = 3
    return drums

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio_file")
    ap.add_argument("--track-idx", type=int, default=0)
    ap.add_argument("--bpm", type=float, default=0.0)
    ap.add_argument("--stems-dir", default="demucs_out")
    ap.add_argument("--save-midi", action="store_true")
    args = ap.parse_args()
    song_base = os.path.splitext(os.path.basename(args.audio_file))[0]
    stem_folder = os.path.join(args.stems_dir, "htdemucs", song_base)
    if not os.path.isdir(stem_folder):
        subprocess.run([os.path.expanduser("~/.venv/bin/demucs"), "-j", "4", "-o", args.stems_dir, args.audio_file], check=True)
    grid_times, bpm, drm_y, drm_sr = build_grid(os.path.join(stem_folder, "drums.wav"), args.bpm)
    style, conf, (p1, p2, p3) = classify_song(args.audio_file)
    is_gfunk = ("Rap" in style or "G-Funk" in style)
    oth_midi, oth_notes = run_basic_pitch_midi(os.path.join(stem_folder, "other.wav"))
    bas_midi, bas_notes = run_basic_pitch_midi(os.path.join(stem_folder, "bass.wav"), 0.40, 0.28)
    poly_notes = oth_notes if is_gfunk else (run_basic_pitch_midi(os.path.join(stem_folder, "vocals.wav"), 0.45, 0.30)[1] + oth_notes)
    if args.save_midi:
        oth_midi.write(f"{song_base}_other_neural.mid")
        bas_midi.write(f"{song_base}_bass_neural.mid")
    ch1, ch2, ch3, vols = assign_polyphonic_voices(poly_notes, grid_times)
    ch4 = assign_bass_voice(bas_notes, grid_times)
    ch6 = extract_drums(drm_y, drm_sr, grid_times, ("Death" in style) or (bpm >= 145))
    sec_pool = (22, 3, 22, 11) if is_gfunk else (p1, p2, 2, 11)
    ch5_sw = [sec_pool[(s // 64) % len(sec_pool)] if (s % 64 == 0) else 255 for s in range(1024)]
    import album_tracks_v39 as alb
    tracks = list(alb.ALBUM_TRACKS)
    tracks[args.track_idx].update({"steps": list(zip(ch1, ch2, ch3, ch4, ch6, ch5_sw, vols)), "tempo": max(4, min(12, int(round(562.5 / bpm)))), "p1": p1, "p2": p2, "p3": p3})
    with open("album_tracks_v39.py", "w", encoding="utf-8") as af:
        af.write('#!/usr/bin/env python3\n"""35-Track Archive (v39, 1024 steps/track)."""\nALBUM_TRACKS = [\n')
        for tr in tracks:
            af.write(f'    {{"title": {tr["title"]!r}, "sub": {tr["sub"]!r}, "tempo": {tr["tempo"]}, "scale": {tr["scale"]}, "pal": {tr["pal"]}, "p1": {tr["p1"]}, "p2": {tr["p2"]}, "p3": {tr["p3"]}, "steps": [\n')
            for row in tr["steps"]: af.write(f'        {row!r},\n')
            af.write('    ]},\n')
        af.write(']\n')
    print(f"DONE -> {len(oth_notes)} melodic MIDI notes + {len(bas_notes)} bass MIDI notes written!")

if __name__ == "__main__":
    main()
