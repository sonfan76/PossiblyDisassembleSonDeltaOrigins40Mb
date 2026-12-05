# 12-Tone Torus & M68K Free the Software \u2014 Complete Master Manual & Technical Handoff (`v105` + `v63`)

**Dedicated in memory of Mircea Kitsune & Michael Jackson \u2022 CC0 1.0 Public Domain**

---

## 1. Current Verified Golden Baseline (`v105` + `v63`)

* **ROM & PDF/SVG Generator (`~/test3/testmore/generate_12_tone_torus-v105-cc0.py`):**
  * Passes **63/63** exhaustive PDF, cover, font, theme, nut, 24-fret atlas, scale transition, SVG, and `--genesis-asm` tests (`run_exhaustive_tests_v105.py`, `0` failures).
  * Maintains exact PDF/Book and CLI parity with `generate_12_tone_torus-v35-cc0.py`.
  * Includes all **9 live articulation modes**, **8 forward/backward live Arp speeds**, **32 built-in CC0 FM instruments** (`INST 00..31`), optional external `.wopn` GM bank support (`INST 128..255`), and improved multi-carrier velocity scaling (`$4C` Op 4 + `$44` Op 2) in `TickAlbumPlayer`.
* **Neural MIDI Transcriber (`~/Downloads/NTRET/videofy/Clip_Sport/ALL/NEW_MIDI_TRYS/neural_midi_v63.py`):**
  * **Official Golden Baseline** for all MP3 and `.mid` imports. Preserves full intro note ranges (`MIDI 38..92`), soft intro hits, and 60 Hz VBlank delta-time event streams (`events`) with zero 1,024-step cap.
  * *(Retired experimental scripts in `NEW_MIDI_TRYS` are prefixed with `bad_`\u2014such as `bad_neural_midi_v65_cuts_intros_static.py` and `bad_neural_midi_v66_mangles_intro.py`\u2014do not use them as defaults).*

---

## 2. Directory & File Inventory

### A. ROM Generator & Compiles (`~/test3/testmore/`)
* `generate_12_tone_torus-v105-cc0.py` \u2014 Latest verified ROM + PDF/SVG generator.
* `12_tone_torus_v105_cc0.bin` (`4.0 MB`) \u2014 Full 35-track Album + Live Synth ROM using built-in CC0 instruments (`--cc0-instruments`, default).
* `12_tone_torus_v105_gm.bin` (`4.0 MB`) \u2014 Full 35-track Album + Live Synth ROM using external `xg.wopn` / `gm.wopn` GM bank (`--use-wopn`).
* `12_tone_torus_v105_noalb.bin` (`512 KB`) \u2014 Standalone Live Synth ROM without album data (`--no-album`).
* `album_tracks_v39.py` \u2014 Active copy of the 35-track album database (`ALBUM_TRACKS`).
* `../generate_12_tone_torus-v35-cc0.py` \u2014 PDF/Book & CLI parity reference baseline.
* `../extraextratests/run_exhaustive_tests_v105.py` \u2014 63-test automated verification suite (`63/63 PASS`).

### B. Neural MIDI Transcriber & Track Archive (`~/Downloads/NTRET/videofy/Clip_Sport/ALL/NEW_MIDI_TRYS/`)
* `neural_midi_v63.py` \u2014 Verified Demucs + Basic Pitch (`nmp.onnx`) + CLAP + 60 Hz VBlank delta-stream transcriber.
* `album_tracks_v39.py` \u2014 Master 35-track archive (`ALBUM_TRACKS`).
* `1_Unlock_the_Gate_combined_neural.mid` \u2014 Combined 4-track MIDI for Track 0 (`92.3 BPM`).
* Python Virtual Environment: `~/.venv/bin/python3` (`demucs`, `basic_pitch`, `torch`, `transformers`, `pretty_midi`, `librosa`).

---

## 3. Mandatory Development Rules & 3-Layer Architecture

### Strict Project Rules
1. **Never overwrite working scripts in place:** Always read from the previous verified version (`generate_12_tone_torus-v105-cc0.py`, `neural_midi_v63.py`) and write to a newly numbered file (`v106`, `v67`, etc.) via a dedicated Python patcher script (`make_vXXX.py`) that asserts exact string matches and compiles with `py_compile`.
2. **Name experimental ROM builds distinctly:** Compile test runs to separate filenames (e.g., `12_tone_torus_v105_test_cc0.bin`) so verified baselines (`12_tone_torus_v105_cc0.bin`, `_gm.bin`, `_noalb.bin`) remain untouched.
3. **Never guess when uploaded files expire:** In long chat threads, uploaded files expire automatically (`status="expired"`). If a file is not active in the current turn, state that immediately and ask the user to re-upload it\u2014never guess line numbers, register offsets, or directory paths.
4. **Compact copy-paste blocks:** Keep shell/Python code boxes under ~45\u201350 lines so they paste cleanly into terminal buffers without truncation.
5. **Upload binary `.mid` or `.bin` files as `.zip` or ASCII dumps:** Raw binary uploads have `0x00` bytes stripped by the chat uploader; wrap them in a `.zip` or export text note dumps first.
6. **Motorola 68000 `vasmm68k_mot` syntax:** Always load table bases into `a0..a6` before indexed `(a0,d0.w)` access (never use 68020+ `LABEL(d0.w)` addressing), and always build all 3 ROM variants (`_cc0.bin`, `_gm.bin`, `_noalb.bin`) after ROM updates.

### Strict 3-Layer Isolation Boundaries
* **Layer 1 \u2014 PDF / Book Compendium Generator (FROZEN):** Everything above `# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR ===` and below `# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR ===` in `generate_12_tone_torus-v105-cc0.py`. Must stay byte-for-byte identical to `generate_12_tone_torus-v35-cc0.py` (verified by `run_exhaustive_tests_v105.py`).
* **Layer 2A \u2014 Sega Genesis Live Play Synth (`[GTR]` & `[PNO]` Modes, `RAM_MODE` `0` & `1`):** `UpdateLiveScaleSynth`, `.PolyMode`, `.MonoArticMode`, `.DualMode` (`[DUAL]`/`[DUAL+]`), `.PArpMode` (`[P+ARP]`), `.ArpMode` (`[D+ARP]`/`[ARPH]`/`[ARP]`), `UpdateLivePSGLayer`, `UpdateDelayPedal`, and `UpdateLiveJamDrum`. Developed and tested independently of the album sequencer.
* **Layer 2B \u2014 Sega Genesis Album Jukebox (`[ALB]` Mode, `RAM_MODE == 2`):** `LoadTrackMeta`, `StartAlbumTrack`, `StopAlbum`, `TickAlbumPlayer`, and Section 8 (`AlbumTable` / `AlbumPtrs` / `AlbumData`). Isolated from live play modes.
* **Layer 3 \u2014 Offline Neural MIDI Transcriber (`neural_midi_v63.py` in `NEW_MIDI_TRYS`):** Generates 60 Hz VBlank delta-time streams into `album_tracks_v39.py`, which is copied into `~/test3/testmore/` only when compiling full 4 MB album ROMs.

---

## 4. End-to-End Workflows & Exact Commands

### Workflow A: MP3 -> Neural MIDI -> Sega Genesis ROM (`v63` + `v105`)

1. **Separate Stems & Transcribe MP3 to Combined MIDI (without modifying `album_tracks_v39.py` yet):**
```bash
cd ~/Downloads/NTRET/videofy/Clip_Sport/ALL/NEW_MIDI_TRYS && \
~/.venv/bin/python3 neural_midi_v63.py "YOUR_SONG.mp3" --midi-only
```

2. **Audition Combined MIDI in TiMidity:**
```bash
timidity "YOUR_SONG_combined_neural.mid"
```

3. **Import MIDI into Slot `--track-idx 0..34` in `album_tracks_v39.py`:**
* **Vocal songs (metal, rock, synth-pop, Dio, Judas Priest, MJ):**
```bash
cd ~/Downloads/NTRET/videofy/Clip_Sport/ALL/NEW_MIDI_TRYS && \
~/.venv/bin/python3 neural_midi_v63.py --from-midi "YOUR_SONG_combined_neural.mid" --track-idx 0
```
* **Instrumental / Rap / G-Funk songs (routes lead melody from `Melody / Chords`):**
```bash
cd ~/Downloads/NTRET/videofy/Clip_Sport/ALL/NEW_MIDI_TRYS && \
~/.venv/bin/python3 neural_midi_v63.py --from-midi "YOUR_SONG_combined_neural.mid" --no-vox --track-idx 0
```
*(Optional patch overrides: `--p1 <0..31> --p2 <0..31> --p3 <0..31>`).*

4. **Sync `album_tracks_v39.py` & Compile All 3 `v105` Genesis ROM Variants:**
```bash
cp ~/Downloads/NTRET/videofy/Clip_Sport/ALL/NEW_MIDI_TRYS/album_tracks_v39.py ~/test3/testmore/album_tracks_v39.py && \
cd ~/test3/testmore && \
python3 generate_12_tone_torus-v105-cc0.py --cc0-instruments --genesis-asm 12_tone_torus_v105_cc0.asm && \
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v105_cc0.bin 12_tone_torus_v105_cc0.asm && \
python3 generate_12_tone_torus-v105-cc0.py --use-wopn --genesis-asm 12_tone_torus_v105_gm.asm && \
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v105_gm.bin 12_tone_torus_v105_gm.asm && \
python3 generate_12_tone_torus-v105-cc0.py --no-album --genesis-asm 12_tone_torus_v105_noalb.asm && \
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v105_noalb.bin 12_tone_torus_v105_noalb.asm
```

5. **Run in BlastEm:**
```bash
blastem ~/test3/testmore/12_tone_torus_v105_cc0.bin
```

### Workflow B: Build Guitar Grimoire PDF Compendium & Run 63-Test Suite
```bash
cd ~/test3/testmore && \
python3 generate_12_tone_torus-v105-cc0.py --book --theme light --covers-theme grimoire \
  --atlas --transitions -o 12_tone_torus_grimoire_v105.pdf
```
```bash
cd ~/test3/extraextratests && python3 run_exhaustive_tests_v105.py
```

---

## 5. Complete Sega Genesis Player's Manual (`v105`)

### Hardware Setup & Top-Level Screen Modes (Tap `Pad 1 A`)
* Plug in **two Sega Genesis 6-Button Controllers** (Port 1 + Port 2).
* Tap **`Pad 1 A`** to cycle between:
  1. **`[GTR]`** \u2014 Guitar Torus & Single-String Fretboard Strip (`0\u201315`); saves its own patch (`RAM_GTR_INST`) and octave (`RAM_GTR_OCT`).
  2. **`[PNO]`** \u2014 Piano/Synth Faceted Torus & Keyboard Strip (black/white keys shift with root key); saves its own patch (`RAM_PNO_INST`) and octave (`RAM_PNO_OCT`).
  3. **`[ALB]`** \u2014 35-Track 9-Voice Album Jukebox (`5 FM + 8-bit PCM DAC + SN76489 PSG`).

### Live Synthesizer Controls (`[GTR]` & `[PNO]` Modes)
* **9 Scale Degree Notes Across Both Pads:**
  * `Pad 1 X` = Deg 1 (Root) | `Pad 1 Y` = Deg 2 | `Pad 1 Z` = Deg 3
  * `Pad 2 A` = Deg 4 | `Pad 2 B` = Deg 5 | `Pad 2 C` = Deg 6
  * `Pad 2 X` = Deg 7 | `Pad 2 Y` = Deg 8 (Octave) | `Pad 2 Z` = Deg 9 (9th)
* **Pad 1 `Left / Right`:** Cycle **48 Scales & Arpeggio Rings** (or stages inside the **64 Modulation Playbook**).
* **Pad 1 `Up / Down`:** Jump **7 scales** at a time (or enter/exit the **64 Modulation Playbook** at the top/bottom of the scale list).
* **Hold `Pad 1 A` + Tap `Pad 1 Left / Right`:** Cycle **32 built-in CC0 FM Instruments** (`INST 00..31`).
* **Pad 1 `B` (when idle) or Hold `Pad 1 A` + `B`:** Transpose Root Key (`C -> F# -> Bb -> Eb -> D -> A -> C`; steps all 12 chromatic anchor keys in 64-Modulation mode).
* **Pad 1 `C` (when idle):** Cycle **4 VDP Color Palettes**.
* **Pad 1 `Start`:** Auto-audition current scale ascending & descending on YM2612 Ch1 (press any button to abort).
* **Hold `Pad 1 B` / `C` while holding notes:** Pitch Bend Up (+3 st) / Whammy Dive-Bomb (-6 st).
* **Hold `Pad 1 Mode`:** Whammy LFO Vibrato Swell (`+ Pad 1 Up/Down` for whammy bend up/down).
* **Pad 2 `Up / Down`:** Shift Octave (`OCT:1` to `OCT:7`).

### The 9 Live Articulation Modes (`Pad 2 Left / Right`)
1. **`[POLY]`** \u2014 3-voice polyphonic chords (`Ch1, Ch2, Ch3`).
2. **`[LEGA]`** \u2014 Monophonic legato portamento glide between held notes.
3. **`[HARM]`** \u2014 Twin-lead diatonic 3rd harmony (`Ch1 + Ch2`) + Moog sub-bass (`Ch4`).
4. **`[DUAL]`** \u2014 Unison 2-note polyphonic `[GTR]` + `[PNO]` dual-instrument layer (`Ch1+Ch2` & `Ch3+Ch4`) using each slot's saved patch & octave.
5. **`[DUAL+]`** \u2014 Staggered `[GTR]` -> `[PNO]` bloom (`[PNO]` enters `DUAL_PLUS_DELAY` VBlank frames after `[GTR]`, tunable at top of Section 1, default `6`).
6. **`[P+ARP]`** \u2014 Sustained 3-voice chord (`Ch1..Ch3`, active slot) + simultaneous 16th-note arpeggiator (`Ch4`, other slot's saved patch & octave).
7. **`[D+ARP]`** \u2014 Dual-instrument 16th-note arpeggiator (`[GTR]` on `Ch1` + `[PNO]` on `Ch2` simultaneously, leaving `Ch4 + Ch5` free for stereo ping-pong delay).
8. **`[ARPH]`** \u2014 Harmonized twin-lead 3rd + sub-bass arpeggiator.
9. **`[ARP]`** \u2014 Classic single-voice 16th-note shred arpeggiator.

### Live Arp Speeds, Concert Tuning, PSG Harmonies, Stereo Delay & 808 Drums
* **Arpeggiator Speed (`Pad 2 Start` in `[P+ARP]`..`[ARP]`):**
  * **Tap `Pad 2 Start`:** Step **forward** through 8 speed presets (`ArpSpeedTable`): `SP:NRM` (`6`), `SP:FST` (`4`), `SP:SHD` (`3`), `SP:HYP` (`2`), `SP:60H` (`1` = 60 Hz), `SP:XSL` (`18`), `SP:SLW` (`12`), `SP:MED` (`9`).
  * **Hold `Pad 2 Start` + Tap `Pad 2 Mode`:** Step **backward** through the 8 speed presets without changing drums.
* **Master Concert Tuning (`Pad 2 Start` in `[POLY]`..`[DUAL+]` or `[ALB]`):** Cycles `440HZ` / `432HZ` / `444HZ` / `415HZ` across both YM2612 and SN76489 PSG.
* **11 SN76489 PSG Modes (`Hold Pad 1 Mode + Tap Pad 2 Left / Right`):** `PSG:OFF`, `SUB:-1O`, `SUB:-2O`, `SUB:DUO`, `5TH:+7`, `SUB+5TH`, `3RD:MDN`, `MDN+SUB`, `6TH:PRS`, `OCT:PRS`, `YNG:3+O`.
* **Stereo Ping-Pong Delay (`Hold Pad 1 Mode + Tap Pad 2 Up / Down`):** `DLY:OFF`, `DLY:CHOR`, `DLY:SLAP`, `DLY:LONG` (`Ch4` Left `$80`, `Ch5` Right `$40`).
* **808 PCM Drum Machine (`Pad 2 Mode`):** Cycles `[OFF]`, `[ROC]`, `[DOM]`, `[FNK]`, `[GLP]`, `[PNK]`, `[HMR]` (Hold `Pad 2 Mode` ~0.5s to jump directly to `[OFF]`).

### Album Jukebox Controls (`[ALB]` Mode)
* **Pad 1 `Start`:** Play / Stop active track | **Pad 1 `Left/Right`:** Prev / Next track (`1\u201335`) | **Pad 1 `Up/Down`:** `-5 / +5` tracks.
* **Pad 1 `B`:** Transpose song key | **Pad 1 `C`:** Cycle color palette | **Pad 1 `Mode` or `Pad 2 Start`:** Cycle `440HZ / 432HZ / 444HZ / 415HZ` | **Pad 1 `A`:** Stop and return to `[GTR]`.

---

## 6. Future Audio Roadmap Options (For Next Sessions)
1. **Batch-Populate Remaining Album Slots (`--track-idx 1..34`):** Use `neural_midi_v63.py` to transcribe additional tracks into `album_tracks_v39.py` while keeping the `v105` + `v63` pipeline intact.
2. **Optional On-ROM 68000 Standard MIDI File (SMF) Parser (`--embed-midi`):** Support embedding raw `.mid` files via `incbin` alongside an optional 68000 SMF parser (`TickMIDIPlayer`) for direct `.mid` playback with mid-song `0xC0` Program Change support, while keeping the pre-compiled 60 Hz VBlank event stream (`neural_midi_v63.py`) as the zero-CPU-overhead default.
3. **Optional Direct MP3/WAV -> 8-Bit PCM Streaming Slots (`--pcm-track`):** Convert studio audio directly via `ffmpeg -i input.mp3 -ac 1 -ar 11025 -f u8 track.pcm` and stream raw 8-bit samples to YM2612 DAC `$2A` (`~6.0\u20138.5 min` at 8\u201311 kHz, or `~12\u201317 min` with 4-bit ADPCM inside the 4 MB ROM) for tracks where exact studio vocal/recording fidelity is desired.
