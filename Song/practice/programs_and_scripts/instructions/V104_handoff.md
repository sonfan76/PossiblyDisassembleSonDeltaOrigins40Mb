# 12-Tone Torus & Sega Genesis 68000 Synthesizer / Album ROM \u2014 Technical Handoff

## 1. Strict Development & Patching Rules (Must Follow)
1. **Never overwrite scripts in place:** Always read from the previous version (`generate_12_tone_torus-v104-cc0.py`, `neural_midi_v63.py`) and write to a newly versioned file (`v105`, `v66`, etc.).
2. **Preserve PDF/Book & CLI Parity:** Never alter the PDF/WeasyPrint compendium code above `# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR ===` or the `argparse` CLI below `# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR ===`. Every ROM generator update must assert exact parity against `generate_12_tone_torus-v35-cc0.py`.
3. **Never Guess on Expired Files:** If an uploaded file expires from context (`status="expired"`), immediately ask the user to re-upload it rather than guessing line contents, indentation, or paths.
4. **Keep Terminal Blocks Compact:** Keep shell/Python generator blocks short (~40\u201350 lines max) so they copy-paste cleanly without overflowing terminal buffers.
5. **Non-Destructive Test Compiles:** Name experimental album builds distinctly (e.g., `12_tone_torus_v104_v65_cc0.bin`) so known-good baselines (`12_tone_torus_v104_cc0.bin`) stay intact for A/B comparison.

---

## 2. Directory & File Inventory

### ROM Generator & Compiles (`~/test3/testmore/`)
* `generate_12_tone_torus-v104-cc0.py` \u2014 **Latest verified ROM + PDF generator** (48 scales, 64 modulations, 32 built-in CC0 FM instruments, optional `.wopn` GM bank support, 9 live articulation modes, 8 forward/backward arp speeds).
* `12_tone_torus_v104_cc0.bin` (`4.0 MB`) \u2014 Full 35-track Album + Live Synth ROM using built-in CC0 instruments (`--cc0-instruments`).
* `12_tone_torus_v104_noalb.bin` (`512 KB`) \u2014 Standalone Live Synth ROM without album data (`--no-album`).
* `12_tone_torus_v104_v65_cc0.bin` / `12_tone_torus_v104_v65_gm.bin` \u2014 Experimental test compiles from `neural_midi_v65.py`.
* `generate_12_tone_torus-v96-cc0.py` / `12_tone_torus_v96_cc0.bin` \u2014 Earlier verified CC0 album baseline (album data is byte-identical to `12_tone_torus_v104_cc0.bin`).
* `../generate_12_tone_torus-v35-cc0.py` \u2014 Reference baseline used to assert PDF/Book and CLI parity.

### Neural MIDI Transcription & Track Archive (`~/Downloads/NTRET/videofy/Clip_Sport/ALL/NEW_MIDI_TRYS/`)
* `album_tracks_v39.py` \u2014 35-track album database (`ALBUM_TRACKS`, copied into `~/test3/testmore/` before compiling full ROMs).
* `neural_midi_v63.py` \u2014 Baseline Demucs + Basic Pitch (`nmp.onnx`) + CLAP + 60 Hz VBlank delta-stream transcriber.
* `neural_midi_v65.py` \u2014 Experimental transcriber that filters low-velocity Basic Pitch ghost harmonics (`vel < 58` melody, `vel < 55` bass) and remaps GM `prog=4`.
* `1_Unlock_the_Gate_combined_neural.mid` \u2014 Combined 4-track MIDI for Track 0 (`92.3 BPM`):
  * Track 0 (`Vocals`, `prog=80`): 447 notes, pitch `27..85`, `vel=25..108`
  * Track 1 (`Melody / Chords`, `prog=4`): 3,651 notes, pitch `30..101`, `vel=22..109`, `3,371` overlapping notes
  * Track 2 (`Bass`, `prog=33`): 831 notes, pitch `27..65`, `vel=24..106`
  * Track 3 (`Drums`, `is_drum=True`): 361 notes, pitch `36..42`, `vel=85..115`

---

## 3. Build Commands (Devuan Linux)

### Compile Full 4 MB CC0 Album ROM + 512 KB No-Album ROM
```bash
cd ~/test3/testmore && \
python3 generate_12_tone_torus-v104-cc0.py --cc0-instruments --genesis-asm 12_tone_torus_v104_cc0.asm && \
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v104_cc0.bin 12_tone_torus_v104_cc0.asm && \
python3 generate_12_tone_torus-v104-cc0.py --no-album --genesis-asm 12_tone_torus_v104_noalb.asm && \
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v104_noalb.bin 12_tone_torus_v104_noalb.asm
```

### Compile Optional WOPN2 GM Bank ROM (`--use-wopn` / `--wopn-bank`)
```bash
cd ~/test3/testmore && \
python3 generate_12_tone_torus-v104-cc0.py --use-wopn --genesis-asm 12_tone_torus_v104_gm.asm && \
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v104_gm.bin 12_tone_torus_v104_gm.asm
```

### Run in Emulator
```bash
blastem ~/test3/testmore/12_tone_torus_v104_cc0.bin
```

---

## 4. `v104` Sega Genesis ROM Architecture & Controls

### Hardware Voice Allocation
* **YM2612 Bank 0 (`Ch1, Ch2, Ch3`):** Polyphonic chords, twin-lead harmony, `[DUAL]` / `[DUAL+]` Layer 1 & Layer 2, or `[P+ARP]` sustained chords.
* **YM2612 Bank 1 (`Ch4, Ch5`):** Sub-bass (`[HARM]`/`[ARPH]`), `[DUAL]`/`[DUAL+]` Pair 1 (`Ch4`), `[P+ARP]` arpeggiator (`Ch4`), or Stereo Ping-Pong Delay (`Ch4` Left `$80`, `Ch5` Right `$40`).
* **YM2612 Ch6 (`$2B = $80`):** Non-blocking 8-bit PCM DAC drum player (`DACKickPCM`, `DACSnarePCM`) pumped via read-only HV counter `$C00009`.
* **SN76489 PSG (`$C00011`):** 11 live sub-octave & diatonic harmony modes (`Ch0`, `Ch1`) + noise hi-hat (`Ch3`).

### 9 Live Articulation Modes (`Pad 2 Left / Right`)
0. **`[POLY]`** \u2014 3-voice polyphonic chords (`Ch1..Ch3` active patch).
1. **`[LEGA]`** \u2014 Monophonic legato portamento glide.
2. **`[HARM]`** \u2014 Twin-lead diatonic 3rd harmony + Moog sub-bass (`Ch1 + Ch2 + Ch4`).
3. **`[DUAL]`** \u2014 Unison 2-note polyphonic `[GTR]` + `[PNO]` layer (`Ch1+Ch2` and `Ch3+Ch4`) using separate saved `[GTR]` and `[PNO]` patches & octaves.
4. **`[DUAL+]`** \u2014 Staggered 2-note polyphonic `[GTR]` -> `[PNO]` layer (`[PNO]` blooms `DUAL_PLUS_DELAY` VBlank frames after `[GTR]`; tunable constant at top of Section 1, default `6`).
5. **`[P+ARP]`** \u2014 Sustained 3-voice chord (`Ch1..Ch3` active slot) + simultaneous 16th-note arpeggiator (`Ch4` using the other slot's saved patch & octave).
6. **`[D+ARP]`** \u2014 Dual-instrument 16th-note arpeggiator (`[GTR]` on `Ch1` + `[PNO]` on `Ch2` simultaneously).
7. **`[ARPH]`** \u2014 Harmonized twin-lead 3rd + sub-bass arpeggiator.
8. **`[ARP]`** \u2014 Single-voice 16th-note shred arpeggiator.

### Controller Mapping (`[GTR]` & `[PNO]` Live Modes)
* **Scale Degree Notes (9 degrees):** `Pad 1 X, Y, Z` (Degrees 1\u20133) + `Pad 2 A, B, C, X, Y, Z` (Degrees 4\u20139).
* **Pad 1 `Left/Right`:** Cycle 48 Scales (or 64 Modulation Playbook stages).
* **Pad 1 `Up/Down`:** Jump 7 scales (or enter/exit 64 Modulation Playbook).
* **Pad 1 `A` (tap):** Switch `[GTR]` <-> `[PNO]` <-> `[ALB]` (saves/restores `INST` and `OCT` independently per slot).
* **Hold `A` + Pad 1 `Left/Right`:** Cycle 32 built-in CC0 FM patches (`INST 00..31`).
* **Pad 1 `B` / `C`:** Root key / Palette when idle; Pitch Bend Up (`B`) / Dive-Bomb (`C`) while holding notes.
* **Hold `Pad 1 Mode`:** Whammy vibrato; `+ Pad 2 Left/Right` = `PSG:...` (11 modes); `+ Pad 2 Up/Down` = `DLY:OFF/CHOR/SLAP/LONG`.
* **Pad 2 `Up/Down`:** Octave (`OCT:1..7`).
* **Pad 2 `Left/Right`:** Cycle 9 Articulation Modes (`[POLY]`..`[ARP]`).
* **Pad 2 `Mode`:** Cycle 808 Drum Grooves (`[OFF]`, `[ROC]`, `[DOM]`, `[FNK]`, `[GLP]`, `[PNK]`, `[HMR]`).
* **Pad 2 `Start`:**
  * In non-Arp modes (`[POLY]`..`[DUAL+]`): Cycle Master Concert Tuning (`440HZ / 432HZ / 444HZ / 415HZ`).
  * In Arp modes (`[P+ARP]`..`[ARP]`): Step **forward** through 8 Arp Speeds (`SP:NRM=6`, `SP:FST=4`, `SP:SHD=3`, `SP:HYP=2`, `SP:60H=1`, `SP:XSL=18`, `SP:SLW=12`, `SP:MED=9`).
  * **Hold `Pad 2 Start` + Tap `Pad 2 Mode`** in Arp modes: Step **backward** through the 8 Arp Speeds without changing drums.

---

## 5. Open Issue for Next Session: Album Track 0 (`1_Unlock_the_Gate`) Audio Quality
* **Symptom:** Compared to TiMidity playing `1_Unlock_the_Gate_combined_neural.mid`, the Genesis `[ALB]` playback sounds muddy/off-swing on `v63`, and `v65` (`12_tone_torus_v104_v65_cc0.bin`) introduced static.
* **Root Causes Identified So Far (Verify Against Active Files Before Patching):**
  1. **YM2612 Carrier Volume Scaling (`TickAlbumPlayer` in `generate_12_tone_torus-v104-cc0.py`):** Currently writes velocity `tl` only to Operator 4 (`$4C..$4E`). For multi-carrier algorithms (`Algo 4..7`, including `INST 22` Electric Piano and `INST 03` G-Funk Whistle), Operators 1\u20133 remain at `$00` (maximum volume), causing background chord notes to blast at full volume and clip/distort.
  2. **Algorithm Feedback / Detune Clipping:** Loading high-feedback patches (`FB=7`) onto both `Ch1` and detuned `Ch2` simultaneously in `StartAlbumTrack` causes harsh distortion/static on certain patches.
  3. **Polyphonic Note Priority & Overlap Handling (`neural_midi_v63.py`):** Track 1 (`Melody / Chords`) contains `3,651` notes with `3,371` overlaps (`vel = 22..109`). Mapping this onto 3 FM channels (`Ch1..Ch3`) needs clean separation between top melody (`Ch1`) and sparse chord stabs (`Ch2, Ch3`) plus multi-operator carrier `TL` scaling in `TickAlbumPlayer`.
