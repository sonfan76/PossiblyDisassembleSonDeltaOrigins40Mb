# 12-Tone Torus & Neural MIDI \u2014 Version Milestones, Commands & Audio History

## 1. Milestone Version History (`generate_12_tone_torus-vXX-cc0.py`)

### PDF/Book Baseline
* **`v25` / `v35` (`generate_12_tone_torus-v35-cc0.py`):**
  * **Why it matters:** The canonical 48-scale, 14-theme WeasyPrint PDF/Book & SVG generator baseline (`--book`, `--covers-theme grimoire`, `--cover-font-file *.pk3`, `--atlas`, `--transitions`).
  * **Rule:** Every subsequent ROM generator (`v40` through `v104`) must pass byte-for-byte parity checks against `v35` for all PDF/book rendering above `# === BEGIN SEGA GENESIS ===` and all CLI `argparse` handling below `# === END SEGA GENESIS ===`.

### YM2612 FM Engine & WOPN2 / CC0 Milestones
* **`v94`:** First version with external `.wopn` (`xg.wopn` / `gm.wopn`) bank loading; auto-loaded `.wopn` whenever present in the working directory (requiring moving `.wopn` out to build pure CC0).
* **`v95`:** Added explicit `--no-wopn` and `--wopn-bank FILE.wopn` CLI flags, and fixed the YM2612 4-operator register interleaving order to `(0, 2, 1, 3)` (`Op1, Op3, Op2, Op4`).
* **`v96` (`12_tone_torus_v96_cc0.bin` \u2014 Verified Clean CC0 Album Milestone):**
  * Flipped default to `--cc0-instruments` (safe pure CC0 `0..31` instruments even if `xg.wopn` sits in the folder) and added `--use-wopn` for optional GM `128..255` banks.
  * Contains the clean `v63`-imported 35-track album data (`AlbumTable` + `AlbumData` is byte-identical between `v96_cc0` and `v104_cc0`).

### Live Synthesizer & Dual-Slot Milestones (`v97` -> `v104`)
* **`v97` / `v98`:** Added independent per-mode instrument & octave memory (`RAM_GTR_INST` / `RAM_GTR_OCT` vs `RAM_PNO_INST` / `RAM_PNO_OCT` at `$FF00A8..$FF00AE`) so tapping **Button `A`** switches between `[GTR]` and `[PNO]` without overwriting each slot's chosen patch or octave.
* **`v99` / `v100` / `v101` (`12_tone_torus_v101_cc0.bin` \u2014 Verified Clean `[DUAL]` Milestone):**
  * Added **`[DUAL]`** (2-note polyphonic `[GTR]` + `[PNO]` dual-instrument layering across `Ch1+Ch2` and `Ch3+Ch4`).
  * Fixed register/stack clobbering by storing pair/button/pitch scratch words in Work RAM (`$FF00B0..$FF00BA`) and clearing `RAM_DLY_T1`/`R1` on Pair 1 handoff so notes never stick on.
* **`v102` (`12_tone_torus_v102_cc0.bin` \u2014 9-Mode Ring Milestone):**
  * Expanded live modes from 6 to **9 modes** with 7-character aligned status labels (`ArticNames` stride `7`):
    `[POLY]`, `[LEGA]`, `[HARM]`, `[DUAL]`, **`[DUAL+]`**, **`[P+ARP]`**, **`[D+ARP]`**, `[ARPH]`, `[ARP]`.
  * Added user-tunable `DUAL_PLUS_DELAY equ 6` constant at top of Section 1 for `[DUAL+]` Layer-2 (`[PNO]`) stagger bloom.
* **`v103` / `v104` (`12_tone_torus_v104_cc0.bin` & `12_tone_torus_v104_noalb.bin` \u2014 Current Latest Milestone):**
  * Added **8 live Arpeggiator Speed presets** (`ArpSpeedTable: dc.w 6,4,3,2,1,18,12,9` -> `SP:NRM`, `SP:FST`, `SP:SHD`, `SP:HYP`, `SP:60H`, `SP:XSL`, `SP:SLW`, `SP:MED`).
  * **Pad 2 `Start`** steps forward through `SP:...` in Arp modes (`[P+ARP]`..`[ARP]`) and cycles Concert Tuning (`440HZ / 432HZ / 444HZ / 415HZ`) in non-Arp modes (`[POLY]`..`[DUAL+]`).
  * **Hold `Pad 2 Start` + Tap `Pad 2 Mode`** in Arp modes steps **backward** through `SP:...` without disturbing the 808 drum groove.

---

## 2. Neural MIDI Transcriber History (`neural_midi_vXX.py`)

### Location & Virtual Environment
* **Directory:** `~/Downloads/NTRET/videofy/Clip_Sport/ALL/NEW_MIDI_TRYS/`
* **Python Environment:** `~/.venv/bin/python3` (contains `demucs`, `basic_pitch`, `torch`, `transformers`, `pretty_midi`, `librosa`).

### Version Sound Profiles & Differences
* **`neural_midi_v55` \u2013 `v61`:**
  * Original 1,024-step fixed 16th-note grid quantizer (`steps` array). Limited to 1,024 steps (~64 bars) and quantized swing rhythms onto a rigid 16th-note grid.
* **`neural_midi_v62` / `neural_midi_v63` (`neural_midi_v63.py` \u2014 Current Clean Baseline):**
  * Introduced **60 Hz VBlank delta-time event streams (`events`)** (`0x01..0x7F` frame waits, `0x80+vi` note on, `0x90+vi` note off, `0xA0` drum hit, `0xFF` end) with **no 1,024-step cap** (transcribes full-length songs).
  * Added `--save-midi` / `--midi-only` (writes `*_vocals_neural.mid`, `*_other_neural.mid`, `*_bass_neural.mid`, and `*_combined_neural.mid` with GM Ch10 drums) and `--from-midi` + `--no-vox` + `--p1/--p2/--p3` for direct MIDI-to-ROM importing.
  * **Sound character (`v63`):** Smooth, non-static playback on CC0 (`p1=22, p2=22, p3=4`), with continuous polyphonic sustain via `voice_free`\u2014though dense Basic Pitch overtones in `'Melody / Chords'` (`3,651` notes, `3,371` overlaps) soften the rhythmic swing compared to TiMidity.
* **`neural_midi_v64` (Deleted / Broken):**
  * Attempted onset-frame bucketing (`buckets[f0]`) and 1-frame note pre-emption (`cut_f = f0 - 1`), which chopped sustained melody notes into 16 ms clicks. Deleted.
* **`neural_midi_v65` (`neural_midi_v65.py` \u2014 Experimental):**
  * Filtered low-velocity Basic Pitch notes (`vel >= 58` melody, `vel >= 55` bass) and changed default `gm_p1` to `208` (`GM 80: Square Lead`), which mapped to CC0 `INST 17` (`Feedback = 7`) and introduced static/harshness on `12_tone_torus_v104_v65_cc0.bin`.

---

## 3. Exact CLI Commands Used Across Workflows

### A. Transcribe an MP3 to Combined MIDI (Inspect/Audition in TiMidity First)
```bash
cd ~/Downloads/NTRET/videofy/Clip_Sport/ALL/NEW_MIDI_TRYS && \
~/.venv/bin/python3 neural_midi_v63.py "SONG_FILE.mp3" --midi-only
```

### B. Audition Combined MIDI with TiMidity
```bash
timidity 1_Unlock_the_Gate_combined_neural.mid
```

### C. Import Combined MIDI into `album_tracks_v39.py` (with `v63` Clean Baseline)
```bash
cd ~/Downloads/NTRET/videofy/Clip_Sport/ALL/NEW_MIDI_TRYS && \
~/.venv/bin/python3 neural_midi_v63.py --from-midi 1_Unlock_the_Gate_combined_neural.mid --no-vox --track-idx 0
```
*(Optional patch overrides: `--p1 22 --p2 3 --p3 9` for CC0, or `--p1 132 --p2 132 --p3 161` for GM).*

### D. Sync `album_tracks_v39.py` & Compile All Genesis ROM Variants (`~/test3/testmore`)
```bash
cp ~/Downloads/NTRET/videofy/Clip_Sport/ALL/NEW_MIDI_TRYS/album_tracks_v39.py ~/test3/testmore/album_tracks_v39.py && \
cd ~/test3/testmore && \
python3 generate_12_tone_torus-v104-cc0.py --cc0-instruments --genesis-asm 12_tone_torus_v104_cc0.asm && \
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v104_cc0.bin 12_tone_torus_v104_cc0.asm && \
python3 generate_12_tone_torus-v104-cc0.py --no-album --genesis-asm 12_tone_torus_v104_noalb.asm && \
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v104_noalb.bin 12_tone_torus_v104_noalb.asm
```

### E. Build the PDF / Guitar Grimoire Compendium (Identical CLI Across `v35`\u2013`v104`)
```bash
cd ~/test3/testmore && \
python3 generate_12_tone_torus-v104-cc0.py --book --theme light --covers-theme grimoire \
  --atlas --transitions -o 12_tone_torus_grimoire_v104.pdf
```

### F. Run ROMs in BlastEm
```bash
blastem ~/test3/testmore/12_tone_torus_v104_cc0.bin
```
