# 12-Tone Torus & M68K Free the Software \u2014 Player's Manual & Technical Handoff

## 1. How to Restore Your Clean `v63` Sound into the ROM Right Now

Your baseline `neural_midi_v63.py` script in `NEW_MIDI_TRYS` was never modified. Run this exact command sequence to re-import `1_Unlock_the_Gate_combined_neural.mid` with `v63`, copy the restored `album_tracks_v39.py` into `~/test3/testmore`, and recompile `12_tone_torus_v104_cc0.bin`:

```bash
cd ~/Downloads/NTRET/videofy/Clip_Sport/ALL/NEW_MIDI_TRYS && \
~/.venv/bin/python3 neural_midi_v63.py --from-midi 1_Unlock_the_Gate_combined_neural.mid --no-vox --track-idx 0 && \
cp album_tracks_v39.py ~/test3/testmore/album_tracks_v39.py && \
cd ~/test3/testmore && \
python3 generate_12_tone_torus-v104-cc0.py --cc0-instruments --genesis-asm 12_tone_torus_v104_cc0.asm && \
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v104_cc0.bin 12_tone_torus_v104_cc0.asm && \
blastem 12_tone_torus_v104_cc0.bin
```

*(Note: Your existing `12_tone_torus_v96_cc0.bin` in `~/test3/testmore/` also still has that exact `v63` album untouched).*

---

## 2. Player's Manual \u2014 How to Play & Use Everything in `v104`

### Hardware Setup
* Plug in **two Sega Genesis 6-Button Controllers** (Port 1 + Port 2).
* Both controllers work together as a unified 9-note scale keyboard + real-time synth & effects rack.

### Top-Level Screen Modes (Tap `Pad 1 A`)
Tapping **Button `A`** on Controller 1 cycles between the three main screens:
1. **`[GTR]` (Guitar Torus & Single-String Fretboard Strip 0\u201315):**
   * Remembers its own independent FM instrument (`RAM_GTR_INST`) and octave (`RAM_GTR_OCT`).
2. **`[PNO]` (Piano / Synth Faceted Torus & Keyboard Strip):**
   * White/black keys shift dynamically when you transpose the root key (`B` or `A + B`).
   * Remembers its own independent FM instrument (`RAM_PNO_INST`) and octave (`RAM_PNO_OCT`).
3. **`[ALB]` (35-Track 9-Voice Album Jukebox):**
   * Plays full-length transcribed songs using 5 FM channels + 8-bit PCM DAC drums + SN76489 PSG.

---

### Live Synthesizer Controls (`[GTR]` & `[PNO]` Modes)

#### Playing Notes (9 Scale Degrees Across Both Pads)
Every button triggers the active scale's exact diatonic degrees at your chosen root key and octave (lighting up the active pitch classes on the 12-tone torus and fretboard/keyboard):
* **Controller 1 `X`:** Degree 1 (Root)
* **Controller 1 `Y`:** Degree 2
* **Controller 1 `Z`:** Degree 3
* **Controller 2 `A`:** Degree 4
* **Controller 2 `B`:** Degree 5
* **Controller 2 `C`:** Degree 6
* **Controller 2 `X`:** Degree 7
* **Controller 2 `Y`:** Degree 8 (Octave)
* **Controller 2 `Z`:** Degree 9 (9th / 2nd + 1 Octave)

#### Scale, Key, Instrument & Octave Selection
* **Pad 1 `Left / Right`:** Step backward/forward through all **48 Scales & Arpeggio Rings**.
* **Pad 1 `Up / Down`:** Jump **7 scales** at a time (or enter/exit the **64 Modulation Playbook** recipes at the top/bottom of the scale list).
* **Hold `Pad 1 A` + Tap `Pad 1 Left / Right`:** Cycle through all **32 built-in CC0 FM Instruments** (`INST 00` to `INST 31`).
* **Pad 1 `B` (when no notes are held):** Transpose Root Key around the 6-key musical circle (`C -> F# -> Bb -> Eb -> D -> A -> C`). In 64-Modulation mode, steps the anchor root chromatically through all **12 keys**.
* **Hold `Pad 1 A` + Tap `Pad 1 B`:** Transpose Root Key without leaving `[GTR]` or `[PNO]`.
* **Pad 1 `C` (when no notes are held):** Cycle **4 VDP Color Palettes**.
* **Pad 1 `Start`:** Auto-audition the current scale ascending and descending on YM2612 Ch1 (press any button to stop early).
* **Pad 2 `Up / Down`:** Shift Octave (`OCT:1` to `OCT:7`).

#### Real-Time Pitch Bends & Whammy Bar
* **Hold `Pad 1 B` while holding notes:** Smooth **Pitch Bend Up** (+3 semitones).
* **Hold `Pad 1 C` while holding notes:** **Whammy Dive-Bomb** (-6 semitones).
* **Hold `Pad 1 Mode`:** Deep LFO **Whammy Vibrato Swell** (+ `Pad 1 Up` to bend up, `+ Pad 1 Down` to dive-bomb; springs back cleanly on release).

---

### The 9 Live Articulation Modes (`Pad 2 Left / Right`)
Tap **Controller 2 `Left` or `Right`** to cycle through all 9 synth modes:

1. **`[POLY]` (Boot Default \u2014 3-Voice Polyphonic Chords):**
   * Hold up to 3 buttons simultaneously to play sustained chords across YM2612 Bank 0 (`Ch1, Ch2, Ch3`).
2. **`[LEGA]` (Monophonic Legato Portamento Glide):**
   * Smoothly glides pitch between held notes without re-triggering the envelope\u2014ideal for singing leads (`INST 00`, `INST 03`, `INST 17`).
3. **`[HARM]` (Twin-Lead Diatonic 3rd Harmony + Moog Sub-Bass):**
   * Automatically harmonizes every note you play with a scale-quantized **diatonic 3rd** (`Ch2`) plus a **-2 octave Moog sub-bass** (`Ch4`).
4. **`[DUAL]` (Unison Dual-Instrument Layer):**
   * Plays **both** your saved `[GTR]` instrument/octave **and** your saved `[PNO]` instrument/octave simultaneously on every keypress (up to 2-note polyphony across `Ch1+Ch2` and `Ch3+Ch4`).
5. **`[DUAL+]` (Staggered Dual-Instrument Bloom):**
   * Fires `[GTR]` immediately on frame 0 and blooms `[PNO]` **`DUAL_PLUS_DELAY` (`6` VBlank frames = ~100 ms)** later for Roland D-50 / Korg M1 attack-plus-pad separation.
6. **`[P+ARP]` (Sustained Polyphonic Chords + Cross-Slot Arpeggiator):**
   * Holds your 1\u20133 note chord on `Ch1..Ch3` (active slot) while simultaneously arpeggiating those held chord notes on `Ch4` using your **other** slot's saved `[GTR]`/`[PNO]` instrument & octave!
7. **`[D+ARP]` (Dual-Instrument Layered Arpeggiator):**
   * Every arpeggio step fires **both** `[GTR]` (`Ch1` @ `RAM_GTR_OCT`) and `[PNO]` (`Ch2` @ `RAM_PNO_OCT`) layered together, leaving `Ch4 + Ch5` free for full stereo ping-pong delay!
8. **`[ARPH]` (Harmonized Twin-Lead Arpeggiator):**
   * Arpeggiates held notes with full diatonic 3rd twin-lead harmony + Moog sub-bass.
9. **`[ARP]` (Classic Single-Voice Shred Arpeggiator):**
   * Classic 1986 Judas Priest / Yngwie single-voice arpeggiator across up to 3 held buttons.

---

### Live Arpeggiator Speeds, Concert Tuning, PSG Harmonies, Stereo Delay & 808 Drums

#### Arpeggiator Speed (`Pad 2 Start` in `[P+ARP]`, `[D+ARP]`, `[ARPH]`, `[ARP]`)
* **Tap `Pad 2 Start`:** Step **forward** through 8 speed presets (displayed on the top-right status bar):
  * `SP:NRM` (`6` frames = 100 ms, boot default)
  * `SP:FST` (`4` frames = 67 ms)
  * `SP:SHD` (`3` frames = 50 ms \u2014 sweep shred)
  * `SP:HYP` (`2` frames = 33 ms \u2014 30 Hz hyper-shred)
  * `SP:60H` (`1` frame = 16.7 ms \u2014 max 60 Hz chip-tune trill)
  * `SP:XSL` (`18` frames = 300 ms \u2014 extra-slow cathedral sweep)
  * `SP:SLW` (`12` frames = 200 ms \u2014 half-speed doom/Baroque)
  * `SP:MED` (`9` frames = 150 ms \u2014 mid-tempo triplet groove)
* **Hold `Pad 2 Start` + Tap `Pad 2 Mode`:** Step **backward** through the 8 speed presets without changing the 808 drum beat.

#### Master Concert Tuning (`Pad 2 Start` in `[POLY]`..`[DUAL+]` or `[ALB]`)
* **Tap `Pad 2 Start`** (in any non-arp mode or `[ALB]`): Cycles **`440HZ`** (Standard) -> **`432HZ`** (Verdi / Sabbath) -> **`444HZ`** (Bright European) -> **`415HZ`** (Historical Baroque). Re-tunes both the YM2612 FM chip and SN76489 PSG simultaneously.

#### 11 SN76489 PSG Sub-Octave & Harmony Modes (`Hold Pad 1 Mode + Tap Pad 2 Left / Right`)
* `PSG:OFF`, `SUB:-1O` (-1 oct), `SUB:-2O` (-2 oct), `SUB:DUO` (-1O + -2O), `5TH:+7` (power chord), `SUB+5TH`, `3RD:MDN` (Maiden diatonic 3rd), `MDN+SUB` (3rd + -1O), `6TH:PRS` (Priest diatonic 6th), `OCT:PRS` (-1O + +1O), `YNG:3+O` (Yngwie 3rd + -1O).

#### Stereo Ping-Pong Delay & Chorus (`Hold Pad 1 Mode + Tap Pad 2 Up / Down`)
* `DLY:OFF` -> `DLY:CHOR` (wide L/R chorus doubler) -> `DLY:SLAP` (~115 ms L / ~230 ms R slapback) -> `DLY:LONG` (~215 ms L / ~430 ms R echo).

#### 808 PCM Drum Machine (`Pad 2 Mode`)
* **Tap `Pad 2 Mode`:** Cycles **`[OFF]`** -> **`[ROC]`** (Rock 4/4) -> **`[DOM]`** (Doom Heavy) -> **`[FNK]`** (Cyber-Funk) -> **`[GLP]`** (Maiden Gallop) -> **`[PNK]`** (Priest Painkiller) -> **`[HMR]`** (Hammer & Anvil).
* **Hold `Pad 2 Mode` (~0.5s):** Jumps straight to **`[OFF]`**.

---

### Album Jukebox Controls (`[ALB]` Mode)
* **Pad 1 `Start`:** Play / Stop active track.
* **Pad 1 `Left / Right`:** Previous / Next track (1\u201335).
* **Pad 1 `Up / Down`:** Jump -5 / +5 tracks.
* **Pad 1 `B`:** Transpose song key in real time.
* **Pad 1 `C`:** Cycle color palette.
* **Pad 1 `Mode` or `Pad 2 Start`:** Cycle Master Concert Tuning (`440HZ / 432HZ / 444HZ / 415HZ`).
* **Pad 1 `A`:** Stop playback and return to `[GTR]`.

---

## 3. Technical Handoff & Rules for Next AI Session

### Strict Project Rules
1. **Never overwrite existing scripts in place:** Read from `generate_12_tone_torus-v104-cc0.py` or `neural_midi_v63.py` and write to a newly numbered file (`v105`, `v66`, etc.).
2. **Preserve `v35` PDF/Book & CLI Parity:** Never edit code above `# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR ===` or below `# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR ===`. Assert parity against `../generate_12_tone_torus-v35-cc0.py`.
3. **Never Guess on Expired Files:** If an uploaded file shows `status="expired"`, tell the user immediately and ask them to re-upload it before generating code.
4. **Compact Terminal Blocks:** Keep shell/Python scripts under ~45 lines per block so they copy-paste cleanly.

### Key File Locations
* **ROM Generator & Binaries (`~/test3/testmore/`):**
  * `generate_12_tone_torus-v104-cc0.py` (latest generator; user-tunable `DUAL_PLUS_DELAY` & `ArpSpeedTable` at top of Section 1)
  * `12_tone_torus_v104_cc0.bin` (`4.0 MB` full album + synth) & `12_tone_torus_v104_noalb.bin` (`512 KB` synth only)
  * `../generate_12_tone_torus-v35-cc0.py` (PDF/CLI parity reference)
* **Neural MIDI Transcriber (`~/Downloads/NTRET/videofy/Clip_Sport/ALL/NEW_MIDI_TRYS/`):**
  * `neural_midi_v63.py` (clean 60 Hz VBlank delta-stream baseline)
  * `album_tracks_v39.py` (35-track archive; must be copied to `~/test3/testmore/` before compiling full ROMs)
  * Python venv: `~/.venv/bin/python3`

### Open Audio Improvement Target (`[ALB]` Mode)
* When improving `neural_midi_v63.py` -> `v66` or `generate_12_tone_torus-v104-cc0.py` -> `v105` for `1_Unlock_the_Gate_combined_neural.mid`:
  1. In `TickAlbumPlayer`, velocity `tl` is currently written only to Op 4 (`$4C..$4E`), leaving multi-carrier patches (`Algo 4..7`, such as `INST 22` Electric Piano and `INST 03` G-Funk Whistle) at full volume on Ops 1\u20133. Scaling all active carrier operators for the channel's algorithm will give proper dynamic contrast between melody and accompaniment.
  2. Avoid assigning high-feedback patches (`FB=7`, like `INST 00` or `INST 17`) to both `Ch1` and detuned `Ch2` simultaneously in `StartAlbumTrack`, as that produces harsh FM self-oscillation/static.







## Development Rules & Workflow Protocol (Mandatory for All Sessions)

### 1. File Handling & Non-Destructive Versioning
* **Never overwrite working scripts in place:** Always read from the previous verified version (`generate_12_tone_torus-v104-cc0.py`, `neural_midi_v63.py`) and write to a newly incremented version (`v105`, `v66`, etc.).
* **Use dedicated patcher scripts (`make_vXXX.py` / `make_neural_vXX.py`):** Build updates via small, reproducible Python patcher scripts that assert exact string matches (`assert s.count(...) == 1`) and run `py_compile.compile(..., doraise=True)` before saving.
* **Name experimental ROM compiles distinctly:** When testing new MIDI transcriptions or synth tweaks, output to a separate test binary (e.g., `12_tone_torus_v104_test_cc0.bin`) so known-good milestone binaries (`12_tone_torus_v104_cc0.bin`, `12_tone_torus_v96_cc0.bin`) stay untouched for direct A/B comparison in BlastEm.
* **Never run destructive git commands** (such as `git checkout` or `git reset`) on user files.

### 2. Strict PDF/Book & CLI Parity Guardrails
* **Do not touch PDF/Book code:** Everything above `# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR ===` in `generate_12_tone_torus-vXX-cc0.py` must remain byte-for-byte identical to `generate_12_tone_torus-v35-cc0.py`.
* **Do not touch CLI argument definitions:** Everything below `# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR ===` must maintain exact parity with `generate_12_tone_torus-v35-cc0.py` (aside from the explicit ROM flags `--no-album`, `--cc0-instruments`, `--use-wopn`, and `--wopn-bank`).
* **Automated parity assertion:** Every `make_vXXX.py` patcher must automatically verify both the PDF header block and CLI block against `../generate_12_tone_torus-v35-cc0.py` before writing the output script.

### 3. Context & File-Expiration Discipline (Zero Guessing)
* **Never guess when an uploaded file has expired:** In long threads, uploaded attachments expire automatically (`status="expired"`). If a file is not active in the current turn, state that immediately and ask the user to re-upload it\u2014never guess indentation, line numbers, stack offsets, or directory paths from memory.
* **Inspect data before changing audio/MIDI pipelines:** Before altering note filtering, velocity scaling, or FM patch mappings, run a read-only diagnostic on the actual `.mid` or `.asm` file to verify note counts, pitch ranges, overlaps, and YM2612 register behavior.

### 4. Terminal & Assembly Ergonomics
* **Keep copy-paste code boxes compact (~40\u201350 lines max):** Split larger updates into sequential `part1` / `part2` / `part3` scripts so terminal paste buffers never wrap, truncate, or drop characters.
* **Keep user-tunable synth parameters commented at the top of Section 1:** Place timing constants and lookup tables (such as `DUAL_PLUS_DELAY` and `ArpSpeedTable`) at the top of Section 1 with clear comments so they can be tweaked without digging through 68000 subroutines.
* **Motorola 68000 syntax compliance (`vasmm68k_mot`):** Always use valid 68000 addressing modes (e.g., load base addresses into `a0..a6` before indexed `(a0,d0.w)` access; never use 68020+ `LABEL(d0.w)` addressing), and always compile both `--cc0-instruments` (`4.0 MB` album ROM) and `--no-album` (`512 KB` standalone synth ROM) after every ROM update.

### 5. Iterative Design Workflow
1. **Brainstorm & agree on controls first** before writing code (avoiding awkward multi-button holds where single taps or clean mode steps work better).
2. **Generate versioned patcher (`make_vXXX.py`)** -> verify `v35` parity + `py_compile`.
3. **Export `.asm` and assemble `.bin`** for both `--cc0-instruments` and `--no-album`.
4. **Test live in BlastEm** and verify VDP display alignment, voice release (no stuck notes), and compatibility across all 9 articulation modes, `PSG:...`, `DLY:...`, and `808` drum grooves.







## 3-Layer Project Separation (Strict Isolation Boundaries)

### Layer 1: PDF / Book Compendium Generator (FROZEN \u2014 DO NOT TOUCH)
* **Location:** Everything above `# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR ===` and below `# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR ===` in `generate_12_tone_torus-v104-cc0.py`.
* **Rule:** Completely frozen while working on Sega Genesis features. Every ROM update must assert byte-for-byte parity against `generate_12_tone_torus-v35-cc0.py`.

### Layer 2: Sega Genesis 68000 ROM (`generate_12_tone_torus-v104-cc0.py` in `~/test3/testmore/`)
* **Sub-Layer 2A \u2014 Live Play Synthesizer (`[GTR]` & `[PNO]` Modes, `RAM_MODE` `0` & `1`):**
  * Handled by `UpdateLiveScaleSynth`, `.PolyMode`, `.MonoArticMode`, `.DualMode` (`[DUAL]`/`[DUAL+]`), `.PArpMode` (`[P+ARP]`), `.ArpMode` (`[D+ARP]`/`[ARPH]`/`[ARP]`), `UpdateLivePSGLayer`, `UpdateDelayPedal`, and `UpdateLiveJamDrum`.
  * **Rule:** Developed and tested independently of the Album Jukebox (including building `--no-album` `12_tone_torus_v104_noalb.bin`). Changes to live play modes must never touch `TickAlbumPlayer`, `StartAlbumTrack`, or `AlbumData`.
* **Sub-Layer 2B \u2014 Album Jukebox Sequencer (`[ALB]` Mode, `RAM_MODE == 2`):**
  * Handled by `LoadTrackMeta`, `StartAlbumTrack`, `StopAlbum`, `TickAlbumPlayer`, and Section 8 (`AlbumTable` / `AlbumPtrs` / `AlbumData`).
  * **Rule:** Isolated from live play modes (`[POLY]`..`[ARP]`). Changes to album playback, FM velocity/TL scaling, or `album_tracks_v39.py` loading must never alter live-play routines.

### Layer 3: Offline Neural MIDI Transcriber (`neural_midi_v63.py` -> `album_tracks_v39.py` in `~/Downloads/NTRET/videofy/Clip_Sport/ALL/NEW_MIDI_TRYS/`)
* **Location:** Completely separate script and directory (`~/.venv/bin/python3`).
* **Workflow:** Converts audio/stems (`Demucs` + `Basic Pitch` + `CLAP`) or combined `.mid` files into 60 Hz VBlank delta-time streams inside `album_tracks_v39.py`, which is then copied into `~/test3/testmore/` only when compiling a full 4 MB album ROM.








## End-to-End Workflow: MP3 -> Neural MIDI -> Sega Genesis 68000 ROM

### Step 1: Separate Stems & Transcribe MP3 to Combined MIDI (`NEW_MIDI_TRYS`)
Run `neural_midi_v63.py` with `--midi-only` so it runs Demucs stem separation (`vocals.wav`, `other.wav`, `bass.wav`, `drums.wav`), Basic Pitch neural note detection, and CLAP genre/instrument detection, saving `*_combined_neural.mid` without touching `album_tracks_v39.py` yet:

```bash
cd ~/Downloads/NTRET/videofy/Clip_Sport/ALL/NEW_MIDI_TRYS && \
~/.venv/bin/python3 neural_midi_v63.py "YOUR_SONG.mp3" --midi-only
```

*(Outputs `YOUR_SONG_combined_neural.mid` plus individual `*_vocals_neural.mid`, `*_other_neural.mid`, and `*_bass_neural.mid` files).*

---

### Step 2: Audition the Transcribed MIDI in TiMidity (Quality Check Before Importing)
Verify tempo, bassline, melody, and drum placement before writing into the ROM archive:

```bash
timidity "YOUR_SONG_combined_neural.mid"
```

---

### Step 3: Import the MIDI into a Specific Track Slot (`--track-idx 0..34`) in `album_tracks_v39.py`
Choose which of the 35 album slots (`0` = Track 1, `1` = Track 2, ..., `34` = Track 35) you want to populate:

* **For vocal songs (metal, rock, synth-pop, Dio, Judas Priest, MJ):**
```bash
cd ~/Downloads/NTRET/videofy/Clip_Sport/ALL/NEW_MIDI_TRYS && \
~/.venv/bin/python3 neural_midi_v63.py --from-midi "YOUR_SONG_combined_neural.mid" --track-idx 0
```

* **For instrumental / rap / G-Funk songs (routes lead melody from `Melody / Chords` instead of vocal stem):**
```bash
cd ~/Downloads/NTRET/videofy/Clip_Sport/ALL/NEW_MIDI_TRYS && \
~/.venv/bin/python3 neural_midi_v63.py --from-midi "YOUR_SONG_combined_neural.mid" --no-vox --track-idx 0
```

* *(Optional)* **Override the 3 FM instruments (`--p1` Lead, `--p2` Rhythm/Chords, `--p3` Bass using CC0 patches `0..31`):**
```bash
~/.venv/bin/python3 neural_midi_v63.py --from-midi "YOUR_SONG_combined_neural.mid" --track-idx 0 --p1 0 --p2 8 --p3 4
```

---

### Step 4: Copy Updated `album_tracks_v39.py` to `~/test3/testmore` & Compile the Genesis ROM
Always compile to a distinct test `.bin` name first so your previous working ROM stays safe for comparison:

```bash
cp ~/Downloads/NTRET/videofy/Clip_Sport/ALL/NEW_MIDI_TRYS/album_tracks_v39.py ~/test3/testmore/album_tracks_v39.py && \
cd ~/test3/testmore && \
python3 generate_12_tone_torus-v104-cc0.py --cc0-instruments --genesis-asm 12_tone_torus_v104_newtrack_cc0.asm && \
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v104_newtrack_cc0.bin 12_tone_torus_v104_newtrack_cc0.asm
```

*(Optional)* **Also compile the external WOPN2 GM bank version (`--use-wopn`):**
```bash
python3 generate_12_tone_torus-v104-cc0.py --use-wopn --genesis-asm 12_tone_torus_v104_newtrack_gm.asm && \
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v104_newtrack_gm.bin 12_tone_torus_v104_newtrack_gm.asm
```

---

### Step 5: Launch & Play in BlastEm
1. Start BlastEm:
```bash
blastem ~/test3/testmore/12_tone_torus_v104_newtrack_cc0.bin
```
2. Tap **Controller 1 `A`** twice (`[GTR]` -> `[PNO]` -> **`[ALB]`**).
3. Use **Controller 1 `Left / Right`** to select your track (`01`..`35`) and press **Controller 1 `Start`** to play/stop.






### `neural_midi_v63.py` vs. `declutter_neural_midi_v65_dense_only_cuts_intros.py`
* **`neural_midi_v63.py` (DEFAULT \u2014 Use for all standard MP3 & MIDI imports):**
  * Highest-numbered `neural_midi_v*` script (tab-completes cleanly). Preserves full pitch range (`MIDI 38..92`), soft intro notes (`vel < 58`), and maps `Melody / Chords` (`prog=4`) cleanly to CC0 `INST 22` (`Warm Analog Electric Piano`).
* **`declutter_neural_midi_v65_dense_only_cuts_intros.py` (RARE / OPTIONAL \u2014 Dense-Chorus Filter Only):**
  * Named explicitly to warn that it cuts notes below `MIDI 48` (`C3`) and `vel < 58` (`vel < 55` on bass), which drops quiet/low intro notes. Rarely needed\u2014only test on overly crowded choruses, and always pass `--p1 22 --p2 3 --p3 9` to avoid its `208` (`INST 17`) high-feedback default.


