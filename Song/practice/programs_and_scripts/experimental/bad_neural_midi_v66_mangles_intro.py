#!/usr/bin/env python3
import argparse, os, subprocess
import numpy as np
import librosa, torch
import pretty_midi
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

DRUM_ID_TO_GM = {
    1: (36, 115),  # Acoustic Bass Drum (Kick)
    2: (38, 110),  # Acoustic Snare
    3: (42, 85),   # Closed Hi-Hat
}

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

def build_drum_midi_instrument(drum_steps, grid_times):
    drum_inst = pretty_midi.Instrument(program=0, is_drum=True, name="Drums")
    for s, d_id in enumerate(drum_steps):
        if d_id in DRUM_ID_TO_GM:
            gm_pitch, vel = DRUM_ID_TO_GM[d_id]
            t0 = float(grid_times[s])
            t1 = float(grid_times[s + 1]) if (s + 1) < len(grid_times) else (t0 + 0.12)
            end_t = max(t0 + 0.04, t0 + 0.65 * (t1 - t0))
            drum_inst.notes.append(pretty_midi.Note(
                velocity=vel,
                pitch=gm_pitch,
                start=t0,
                end=end_t,
            ))
    return drum_inst

def save_combined_midi(out_path, bpm, tracks_spec, drum_steps=None, grid_times=None):
    pm = pretty_midi.PrettyMIDI(initial_tempo=bpm)
    for name, program, src_midi in tracks_spec:
        inst = pretty_midi.Instrument(program=program, name=name)
        for src_inst in src_midi.instruments:
            for n in src_inst.notes:
                inst.notes.append(pretty_midi.Note(
                    velocity=int(n.velocity),
                    pitch=int(n.pitch),
                    start=float(n.start),
                    end=float(n.end),
                ))
        pm.instruments.append(inst)
    if drum_steps is not None and grid_times is not None:
        pm.instruments.append(build_drum_midi_instrument(drum_steps, grid_times))
    pm.write(out_path)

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


def load_notes_from_midi(midi_path):
    pm = pretty_midi.PrettyMIDI(midi_path)
    vox_n, oth_n, bas_n, drm_n = [], [], [], []
    gm_p1, gm_p2, gm_p3 = None, None, None
    for inst in pm.instruments:
        nm = (inst.name or "").lower()
        notes = [(float(n.start), float(n.end), int(n.pitch), int(n.velocity)) for n in inst.notes]
        if inst.is_drum:
            drm_n.extend(notes)
        elif "vocal" in nm:
            vox_n.extend(notes)
            if gm_p1 is None: gm_p1 = 128 + int(inst.program)
        elif "bass" in nm or (notes and np.median([x[2] for x in notes]) < 48):
            bas_n.extend(notes)
            if gm_p3 is None: gm_p3 = 128 + int(inst.program)
        else:
            oth_n.extend(notes)
            if gm_p2 is None: gm_p2 = 128 + int(inst.program)
    if gm_p1 is None:
        gm_p1 = gm_p2 if gm_p2 is not None else 128
    if gm_p2 is None:
        gm_p2 = gm_p1
    if gm_p3 is None:
        gm_p3 = 161  # 128 + 33 (GM Fingered Bass)
    est_bpm = float(pm.get_tempo_changes()[1][0]) if len(pm.get_tempo_changes()[1]) > 0 else 120.0
    return vox_n, oth_n, bas_n, drm_n, round(est_bpm, 1), (gm_p1, gm_p2, gm_p3)

def build_vblank_stream(vox_notes, oth_notes, bas_notes, drm_y, drm_sr, bpm, is_gfunk, midi_drums=None):
    # Exact 60Hz VBlank event stream (no 1024-step cap, no grid quantization!)
    events_at = {}  # frame -> list of [prio, bytes]
    def add_ev(fr, prio, b_list):
        events_at.setdefault(max(0, int(round(fr))), []).append((prio, b_list))

    # Lead (Voice 0) & Accompaniment (Voices 1, 2)
    lead_src = oth_notes if (is_gfunk or len(vox_notes) < 24) else vox_notes
    chord_src = oth_notes
    voice_free = [0, 0, 0]

    if lead_src is chord_src:
        # Keep full 38..92 range + all velocities, but sort same-frame notes by -velocity so loud melody beats faint ghosts
        for st, en, pitch, vel in sorted(chord_src, key=lambda x: (int(round(x[0] * 60.0)), -x[3], -x[2])):
            if not (38 <= pitch <= 92) or en - st < 0.04:
                continue
            f0, f1 = int(round(st * 60.0)), max(int(round(st * 60.0)) + 2, int(round(en * 60.0)))
            ym_n = int(np.clip(pitch - 24, 0, 84))
            tl = int(np.clip(round(16.0 - (vel / 127.0) * 12.0), 4, 18))
            for vi in range(3):
                if voice_free[vi] <= f0:
                    add_ev(f0, 10 + vi, [0x80 + vi, ym_n, tl])
                    add_ev(f1, vi, [0x90 + vi])
                    voice_free[vi] = f1
                    break
    else:
        for st, en, pitch, vel in sorted(lead_src, key=lambda x: x[0]):
            if not (45 <= pitch <= 92) or en - st < 0.04:
                continue
            f0, f1 = int(round(st * 60.0)), max(int(round(st * 60.0)) + 2, int(round(en * 60.0)))
            if f0 < voice_free[0]:
                continue
            ym_n = int(np.clip(pitch - 24, 0, 84))
            tl = int(np.clip(round(12.0 - (vel / 127.0) * 8.0), 4, 14))
            add_ev(f0, 10, [0x80, ym_n, tl])
            add_ev(f1, 0, [0x90])
            voice_free[0] = f1
        for st, en, pitch, vel in sorted(chord_src, key=lambda x: (x[0], -x[2])):
            if not (38 <= pitch <= 92) or en - st < 0.04:
                continue
            f0, f1 = int(round(st * 60.0)), max(int(round(st * 60.0)) + 2, int(round(en * 60.0)))
            ym_n = int(np.clip(pitch - 24, 0, 84))
            tl = int(np.clip(round(16.0 - (vel / 127.0) * 10.0), 6, 18))
            for vi in (1, 2):
                if voice_free[vi] <= f0:
                    add_ev(f0, 10 + vi, [0x80 + vi, ym_n, tl])
                    add_ev(f1, vi, [0x90 + vi])
                    voice_free[vi] = f1
                    break

    # Bass (Voice 3 -> Ch4 + sub-octave Ch5, floor C2 = MIDI 36, non-overlapping)
    bass_free = 0
    for st, en, pitch, vel in sorted(bas_notes, key=lambda x: (int(round(x[0] * 60.0)), -x[3], -x[2])):
        if not (28 <= pitch <= 62) or en - st < 0.04:
            continue
        if pitch < 36:
            pitch += 12  # Fold Ab1/Bb1 (MIDI 28..35) up +1 oct so Ch4+Ch5 sub-octave hits true fundamental
        f0, f1 = int(round(st * 60.0)), max(int(round(st * 60.0)) + 2, int(round(en * 60.0)))
        if f0 < bass_free:
            continue
        ym_n = int(np.clip(pitch - 24, 0, 84))
        add_ev(f0, 13, [0x83, ym_n, 8])
        add_ev(f1, 3, [0x93])
        bass_free = f1

    # Full-song 60Hz frame-accurate drums (Kick=1, Snare=2, Hat=3)
    if midi_drums is not None:
        gm_to_id = {35: 1, 36: 1, 38: 2, 40: 2, 42: 3, 44: 3, 46: 3}
        for st, _, pitch, _ in sorted(midi_drums, key=lambda x: x[0]):
            d_id = gm_to_id.get(pitch, 3 if pitch >= 42 else (2 if pitch >= 37 else 1))
            add_ev(int(round(st * 60.0)), 20, [0xA0, d_id])
    else:
        hop = 368  # ~60Hz at 22050Hz
        S = np.abs(librosa.stft(drm_y, n_fft=1024, hop_length=hop))
        freqs = librosa.fft_frequencies(sr=drm_sr, n_fft=1024)
        kf = np.maximum(0.0, np.diff(S[(freqs >= 35) & (freqs < 130)].mean(axis=0), prepend=0.0))
        sf = np.maximum(0.0, np.diff(S[(freqs >= 150) & (freqs < 2400)].mean(axis=0), prepend=0.0))
        hf = np.maximum(0.0, np.diff(S[(freqs >= 5000) & (freqs <= 11000)].mean(axis=0), prepend=0.0))
        k_th, s_th, h_th = float(np.percentile(kf, 88)), float(np.percentile(sf, 90)), float(np.percentile(hf, 86))
        cool_k = cool_s = cool_h = -10
        for fr in range(len(kf)):
            if sf[fr] > s_th and sf[fr] >= kf[fr] * 0.85 and fr - cool_s >= 6:
                add_ev(fr, 20, [0xA0, 2]); cool_s = fr
            elif kf[fr] > k_th and fr - cool_k >= 6:
                add_ev(fr, 20, [0xA0, 1]); cool_k = fr
            elif hf[fr] > h_th and fr - cool_h >= 4:
                add_ev(fr, 20, [0xA0, 3]); cool_h = fr

    # Serialize into delta-time byte stream (0x01..0x7F wait frames, 0xFF end)
    stream = []
    cur_f = 0
    for fr in sorted(events_at.keys()):
        delta = fr - cur_f
        while delta > 0:
            step = min(127, delta)
            stream.append(step)
            delta -= step
        cur_f = fr
        for _, b_list in sorted(events_at[fr], key=lambda x: x[0]):
            stream.extend(b_list)
    stream.append(0xFF)
    return stream

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio_file")
    ap.add_argument("--track-idx", type=int, default=0)
    ap.add_argument("--bpm", type=float, default=0.0)
    ap.add_argument("--stems-dir", default="demucs_out")
    ap.add_argument("--save-midi", action="store_true")
    ap.add_argument("--midi-only", action="store_true", help="Export MIDI files without modifying album_tracks_v39.py")
    ap.add_argument("--from-midi", action="store_true", help="Read notes & drums directly from a .mid file instead of MP3/Demucs")
    ap.add_argument("--no-vox", action="store_true", help="Exclude vocal track when importing MIDI (keeps lead on Melody/Chords)")
    ap.add_argument("--p1", type=int, default=-1, help="Override Ch1/Ch2 Lead FM patch (0..31 CC0 or 128..255 GM)")
    ap.add_argument("--p2", type=int, default=-1, help="Override Ch3 Rhythm FM patch (0..31 CC0 or 128..255 GM)")
    ap.add_argument("--p3", type=int, default=-1, help="Override Ch4 Bass FM patch (0..31 CC0 or 128..255 GM)")
    args = ap.parse_args()

    if args.from_midi or args.audio_file.lower().endswith((".mid", ".midi")):
        vox_notes, oth_notes, bas_notes, drm_notes, m_bpm, (gm_p1, gm_p2, gm_p3) = load_notes_from_midi(args.audio_file)
        if args.no_vox:
            vox_notes = []
            gm_p1 = gm_p2
        bpm = args.bpm if args.bpm > 0 else m_bpm
        is_gfunk = (len(vox_notes) == 0)
        p1 = args.p1 if args.p1 >= 0 else gm_p1
        p2 = args.p2 if args.p2 >= 0 else gm_p2
        p3 = args.p3 if args.p3 >= 0 else gm_p3
        ev_stream = build_vblank_stream(vox_notes, oth_notes, bas_notes, None, None, bpm, is_gfunk, midi_drums=drm_notes)
        import album_tracks_v39 as alb
        tracks = list(alb.ALBUM_TRACKS)
        tracks[args.track_idx].update({
            "events": ev_stream,
            "tempo": max(4, min(15, int(round(900.0 / bpm)))),
            "p1": p1, "p2": p2, "p3": p3,
        })
        with open("album_tracks_v39.py", "w", encoding="utf-8") as af:
            af.write('#!/usr/bin/env python3\n"""35-Track Archive (v39, 1024 steps/track)."""\nALBUM_TRACKS = [\n')
            for tr in tracks:
                ev_part = f', "events": {tr["events"]!r}' if "events" in tr else ""
                af.write(f'    {{"title": {tr["title"]!r}, "sub": {tr["sub"]!r}, "tempo": {tr["tempo"]}, "scale": {tr["scale"]}, "pal": {tr["pal"]}, "p1": {tr["p1"]}, "p2": {tr["p2"]}, "p3": {tr["p3"]}{ev_part}, "steps": [\n')
                for row in tr["steps"]: af.write(f'        {row!r},\n')
                af.write('    ]},\n')
            af.write(']\n')
        print(f"MIDI IMPORTED -> {len(vox_notes)} vocal + {len(oth_notes)} melodic + {len(bas_notes)} bass + {len(drm_notes)} drum events written to track {args.track_idx}!")
        return

    song_base = os.path.splitext(os.path.basename(args.audio_file))[0]
    stem_folder = os.path.join(args.stems_dir, "htdemucs", song_base)
    if not os.path.isdir(stem_folder):
        subprocess.run([os.path.expanduser("~/.venv/bin/demucs"), "-j", "4", "-o", args.stems_dir, args.audio_file], check=True)

    grid_times, bpm, drm_y, drm_sr = build_grid(os.path.join(stem_folder, "drums.wav"), args.bpm)
    style, conf, (p1, p2, p3) = classify_song(args.audio_file)
    is_gfunk = ("Rap" in style or "G-Funk" in style)

    vox_midi, vox_notes = run_basic_pitch_midi(os.path.join(stem_folder, "vocals.wav"), 0.45, 0.30)
    oth_midi, oth_notes = run_basic_pitch_midi(os.path.join(stem_folder, "other.wav"))
    bas_midi, bas_notes = run_basic_pitch_midi(os.path.join(stem_folder, "bass.wav"), 0.40, 0.28)
    ch6 = extract_drums(drm_y, drm_sr, grid_times, ("Death" in style) or (bpm >= 145))

    if args.save_midi or args.midi_only:
        vox_midi.write(f"{song_base}_vocals_neural.mid")
        oth_midi.write(f"{song_base}_other_neural.mid")
        bas_midi.write(f"{song_base}_bass_neural.mid")
        save_combined_midi(
            f"{song_base}_combined_neural.mid",
            bpm,
            [
                ("Vocals", 80, vox_midi),          # Square Lead
                ("Melody / Chords", 4, oth_midi),  # Electric Piano
                ("Bass", 33, bas_midi),            # Fingered Bass
            ],
            drum_steps=ch6,
            grid_times=grid_times,
        )
        print(f"MIDI SAVED -> {song_base}_combined_neural.mid (+ 3 individual stem MIDIs + GM Ch10 Drums)")

    if args.midi_only:
        return

    poly_notes = oth_notes if is_gfunk else (vox_notes + oth_notes)
    ch1, ch2, ch3, vols = assign_polyphonic_voices(poly_notes, grid_times)
    ch4 = assign_bass_voice(bas_notes, grid_times)
    sec_pool = (22, 3, 22, 11) if is_gfunk else (p1, p2, 2, 11)
    ch5_sw = [sec_pool[(s // 64) % len(sec_pool)] if (s % 64 == 0) else 255 for s in range(1024)]

    import album_tracks_v39 as alb
    tracks = list(alb.ALBUM_TRACKS)
    print(f"CLAP Detected: {style} (conf={conf}) -> patches={(p1, p2, p3)}")
    ev_stream = build_vblank_stream(vox_notes, oth_notes, bas_notes, drm_y, drm_sr, bpm, is_gfunk)
    tracks[args.track_idx].update({
        "steps": list(zip(ch1, ch2, ch3, ch4, ch6, ch5_sw, vols)),
        "events": ev_stream,
        "tempo": max(4, min(15, int(round(900.0 / bpm)))),
        "p1": p1, "p2": p2, "p3": p3,
    })
    with open("album_tracks_v39.py", "w", encoding="utf-8") as af:
        af.write('#!/usr/bin/env python3\n"""35-Track Archive (v39, 1024 steps/track)."""\nALBUM_TRACKS = [\n')
        for tr in tracks:
            ev_part = f', "events": {tr["events"]!r}' if "events" in tr else ""
            af.write(f'    {{"title": {tr["title"]!r}, "sub": {tr["sub"]!r}, "tempo": {tr["tempo"]}, "scale": {tr["scale"]}, "pal": {tr["pal"]}, "p1": {tr["p1"]}, "p2": {tr["p2"]}, "p3": {tr["p3"]}{ev_part}, "steps": [\n')
            for row in tr["steps"]: af.write(f'        {row!r},\n')
            af.write('    ]},\n')
        af.write(']\n')
    print(f"DONE -> {len(vox_notes)} vocal + {len(oth_notes)} melodic + {len(bas_notes)} bass MIDI notes + drums written!")

if __name__ == "__main__":
    main()
