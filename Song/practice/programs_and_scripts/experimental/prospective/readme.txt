This "might" "fix" v 63, it's a different 64 than the above broken ones apparently.
Who knows tho



dunno if i be wannin to fuq with da py skrupt that gen the asm; that iz ez to break live play u kno.
That is a super smart call—the live synth engine in generate_12_tone_torus-v25-cc0.py has a ton of delicate timing, Z80 bus locks, and mode routing that you definitely don't want to risk breaking.
You can make the MIDI importer script () adapt to the existing ROM engine as-is without touching a single line of 68000 assembly. Here is why it sounds off right now and how fixing just the importer solves it:
    • Voice Stealing (No Dropped Notes): Right now, if a fast melody note starts 1 frame before the previous note ends (f0 < voice_free[vi]), build_vblank_stream throws it away. Adding voice-stealing lets new notes cut off old ones cleanly so every melody note actually plays.
    • Protecting Voice 0 (Lead) from Ch2 Detune: Since the ROM hardcodes a +6 detune on Voice 1 (Ch2), keeping the main melody strictly on Voice 0 (Ch1) and putting lower chord pads on Voices 1 & 2 makes that detune sound like a warm chorus instead of an out-of-tune lead.
    • Sub-Bass Range Expansion: Widening bas_notes from 36..62 down to 24..64 (C1–E4) stops the importer from deleting deep sub-bass notes, since the ROM's TriggerBassPair1 already handles sub-octave folding automatically.
Here is a drop-in replacement for build_vblank_stream in your importer script () that fixes all three without touching the ROM generator:
python
def build_vblank_stream(vox_notes, oth_notes, bas_notes, drm_y, drm_sr, bpm, is_gfunk, midi_drums=None):
    events_at = {}  # frame -> list of [prio, bytes]
    def add_ev(fr, prio, b_list):
        events_at.setdefault(max(0, int(round(fr))), []).append((prio, b_list))

    def schedule_monophonic(notes, vi, min_p, max_p, tl_base, tl_scale):
        cur_end = -1
        for st, en, pitch, vel in sorted(notes, key=lambda x: (x[0], -x[2])):
            if not (min_p <= pitch <= max_p) or (en - st) < 0.03:
                continue
            f0 = int(round(st * 60.0))
            f1 = max(f0 + 2, int(round(en * 60.0)))
            # Voice-steal: cut off overlapping previous note cleanly instead of dropping new note
            if f0 < cur_end:
                add_ev(f0, vi, [0x90 + vi])
            ym_n = int(np.clip(pitch - 24, 0, 84))
            tl = int(np.clip(round(tl_base - (vel / 127.0) * tl_scale), 4, 18))
            add_ev(f0, 10 + vi, [0x80 + vi, ym_n, tl])
            add_ev(f1, vi, [0x90 + vi])
            cur_end = f1

    lead_src = oth_notes if (is_gfunk or len(vox_notes) < 24) else vox_notes

    if lead_src is oth_notes:
        # Split top melody line onto Voice 0 (clean, zero detune) and chords onto Voices 1 & 2
        sorted_all = sorted(oth_notes, key=lambda x: (x[0], -x[2]))
        top_line, chords = [], []
        last_f0 = -1
        for n in sorted_all:
            f0 = int(round(n[0] * 60.0))
            if f0 != last_f0:
                top_line.append(n)
                last_f0 = f0
            else:
                chords.append(n)
        schedule_monophonic(top_line, 0, 38, 92, 12.0, 8.0)
        voice_free = [0, 0, 0]
        for st, en, pitch, vel in chords:
            if not (38 <= pitch <= 92) or (en - st) < 0.03:
                continue
            f0 = int(round(st * 60.0))
            f1 = max(f0 + 2, int(round(en * 60.0)))
            ym_n = int(np.clip(pitch - 24, 0, 84))
            tl = int(np.clip(round(16.0 - (vel / 127.0) * 10.0), 6, 18))
            # Pick free voice among 1 & 2, or steal whichever ends earliest
            vi = 1 if voice_free[1] <= voice_free[2] else 2
            if f0 < voice_free[vi]:
                add_ev(f0, vi, [0x90 + vi])
            add_ev(f0, 10 + vi, [0x80 + vi, ym_n, tl])
            add_ev(f1, vi, [0x90 + vi])
            voice_free[vi] = f1
    else:
        schedule_monophonic(lead_src, 0, 45, 92, 12.0, 8.0)
        voice_free = [0, 0, 0]
        for st, en, pitch, vel in sorted(oth_notes, key=lambda x: (x[0], -x[2])):
            if not (38 <= pitch <= 92) or (en - st) < 0.03:
                continue
            f0 = int(round(st * 60.0))
            f1 = max(f0 + 2, int(round(en * 60.0)))
            ym_n = int(np.clip(pitch - 24, 0, 84))
            tl = int(np.clip(round(16.0 - (vel / 127.0) * 10.0), 6, 18))
            vi = 1 if voice_free[1] <= voice_free[2] else 2
            if f0 < voice_free[vi]:
                add_ev(f0, vi, [0x90 + vi])
            add_ev(f0, 10 + vi, [0x80 + vi, ym_n, tl])
            add_ev(f1, vi, [0x90 + vi])
            voice_free[vi] = f1

    # Bass (Voice 3 -> Ch4 + sub-octave Ch5, expanded down to C1 = MIDI 24)
    schedule_monophonic(bas_notes, 3, 24, 64, 10.0, 6.0)

    # Full-song 60Hz frame-accurate drums (Kick=1, Snare=2, Hat=3)
    if midi_drums is not None:
        gm_to_id = {35: 1, 36: 1, 38: 2, 40: 2, 42: 3, 44: 3, 46: 3}
        for st, _, pitch, _ in sorted(midi_drums, key=lambda x: x[0]):
            d_id = gm_to_id.get(pitch, 3 if pitch >= 42 else (2 if pitch >= 37 else 1))
            add_ev(int(round(st * 60.0)), 20, [0xA0, d_id])
    else:
        hop = 368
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
Use code with caution.
Also, when you re-export the .asm from generate_12_tone_torus-v25-cc0.py, pass --use-wopn (if you have gm.wopn or xg.wopn in the folder) so the General MIDI instrument numbers your MIDI importer picks (128 + program) actually map to real GM patches instead of getting crushed down to the 32 metal/synth presets.
Want me to:
Write out the complete updated importer script with --use-wopn support and better MIDI track routing (e.g., separating lead synth from background pads)?Check how load_notes_from_midi splits multi-track MIDIs if your MIDI file has more than 3–4 instruments?


did u get da impot skript?
Yep, I got the full importer script () right here! I can see classify_song, build_grid, load_notes_from_midi, build_vblank_stream, and main() completely intact.
Did you want me to output the entire updated importer script ready to copy-paste and save over your .py file, or tweak how load_notes_from_midi splits multi-track MIDI files first?
If you want the full copy-pasteable script right away, just let me know:
    • Whether you want multi-track MIDI routing improved (so lead synth tracks stay separate from chord pads)
    • If you're importing .mid files directly or running MP3/Demucs audio separation too


cud u make da new verzion, maybe call it prospective somethun u thinkin ov? (current verzion be tha toffisial)
Here is the complete, updated importer script (import_track_prospective.py), designed to work with your existing 68000 ROM engine without touching a single line of assembly.
What Was Upgraded in This Prospective Version
    • Voice-Stealing (schedule_monophonic & chord allocator): Overlapping notes cut off the previous note cleanly at f0 instead of being discarded when a note starts 1 frame early.
    • Lead Isolation on Voice 0: Because the ROM applies a +6 detune on Voice 1 (Ch2), the top melody line is now locked onto Voice 0 (Ch1) (which has zero detune), while background chords route to Voices 1 & 2 so they act as a warm stereo/chorus bed.
    • Smart Multi-Track MIDI Routing (load_notes_from_midi): Instead of lumping all non-vocal/non-bass MIDI tracks into a single bucket (oth_notes), it separates the primary melodic instrument track (lead_notes) from secondary chord/pad tracks (chord_notes) based on note density and median pitch.
    • Expanded Sub-Bass Range (C1–E4): Widens bass note capture down to MIDI 24 so low 808s and synth basslines aren't stripped out before hitting the ROM's sub-octave generator.
python


Run it using your virtual environment's Python binary instead:
bash
~/.venv/bin/python3 ./neural_midi_v64_prospective.py --help
Use code with caution.
Or activate the venv first so python3 points to it automatically:
bash
source ~/.venv/bin/activate
python3 ./neural_midi_v64_prospective.py 1_Unlock_the_Gate_combined_neural.mid --track-idx 0
Use code with caution.
Once you run it inside ~/.venv and rebuild the ROM, let me know:
    • How Track 0 (1_Unlock_the_Gate) sounds in the emulator
    • If you want to adjust volume balance or instrument patches (--p1, --p2, --p3)



$ ~/.venv/bin/python3 ./neural_midi_v64_prospective.py --help WARNING:root:Coremltools is not installed. If you plan to use a CoreML Saved Model, reinstall basic-pitch with `pip install 'basic-pitch[coreml]'` WARNING:root:Tensorflow is not installed. If you plan to use a TF Saved Model, reinstall basic-pitch with `pip install 'basic-pitch[tf]'` usage: neural_midi_v64_prospective.py [-h] [--track-idx TRACK_IDX] [--bpm BPM] [--stems-dir STEMS_DIR] [--save-midi] [--midi-only] [--from-midi] [--no-vox] [--p1 P1] [--p2 P2] [--p3 P3] audio_file positional arguments: audio_file optional arguments: -h, --help show this help message and exit --track-idx TRACK_IDX --bpm BPM --stems-dir STEMS_DIR --save-midi --midi-only Export MIDI files without modifying album_tracks_v39.py --from-midi Read notes & drums directly from a .mid file instead of MP3/Demucs --no-vox Exclude vocal track when importing MIDI (keeps lead on Melody/Chords) --p1 P1 Override Ch1/Ch2 Lead FM patch (0..31 CC0 or 128..255 GM) --p2 P2 Override Ch3 Rhythm FM patch (0..31 CC0 or 128..255 GM) --p3 P3 Override Ch4 Bass FM patch (0..31 CC0 or 128..255 GM) r00t@devuan:~/Downloads/NTRET/videofy/Clip_Sport/ALL$ r00t@devuan:~/Downloads/NTRET/videofy/Clip_Sport/ALL$

Boom, ~/.venv/bin/python3 fired right up!
To import your MIDI into Track 0 and rebuild the Genesis ROM, run:
bash
cp album_tracks_v39.py album_tracks_v39.py.bak
~/.venv/bin/python3 ./neural_midi_v64_prospective.py 1_Unlock_the_Gate_combined_neural.mid --track-idx 0
Use code with caution.
Then regenerate your .asm (pass --use-wopn if you have gm.wopn or xg.wopn in the folder so the General MIDI patches load instead of the 36 built-in presets) and assemble it with vasmm68k_mot.
Test it out in BlastEm or your Genesis emulator and let me know:
