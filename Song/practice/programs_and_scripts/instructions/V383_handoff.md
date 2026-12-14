# 12-Tone Torus & M68K ROM Generator \u2014 v383 Handoff & v384 Roadmap

## 1. Current Baseline State (`v383`)
* **Generator File:** `generate_12_tone_torus-v383-cc0.py` (patched from `v382` via `make_v383.py`)
* **Parity Verification:**
  * **PDF / Book Compendium (`v271` baseline):** 100% intact above `# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR` (60 scales + 20 Playbook recipes).
  * **Audio Core (`v155` lodestone):** 100% preserved (`Z80DriverBin` `$0000..$00B8` with `$00AB` `JR Z,+$09` fix, `PCMWaveBank` `WAV 00..07`, `FMPatchBank` `INST 00..35`, `FNumTables`, `PSGToneTables`, `RAM_PCM_TUNE_K` `NTSC=206` / `PAL=208`).
* **What Was Added in `v383`:**
  * **Page 4 (`INST`) Right-Border Octave Digits (`Col 35`):** Displays the single octave digit (`1..7`) on the center selected row of each wheel (`Row 5` = `GTR`, `Row 13` = `PNO`, `Row 20` = `PCM`), lit crisp white (`$C000`) when focused and yellow (`$A000`) when unfocused, keeping all 27 instrument name columns (`Cols 8..34`) full-width.
  * **Context-Sensitive Octave Control (`HandleInstPage4Octave`):** Pressing **Pad 2 `Up`/`Down`** while on Page 4 (`RAM_MENU_PAGE == 3`) adjusts `RAM_GTR_OCT`, `RAM_PNO_OCT`, or `RAM_PCM_OCT` (`1..7`) exclusively for whichever box is currently focused, syncing `RAM_LIVE_OCT` if that box matches `RAM_MODE`.
  * **Leak Guard (`.ChkOctUD:` in `UpdateLiveScaleSynth`):** Blocks `UpdateLiveScaleSynth` from modifying `RAM_LIVE_OCT` when `RAM_MENU_OPEN != 0` and `RAM_MENU_PAGE == 3`, keeping `GTR`, `PNO`, and `PCM` octaves 100% independent.
* **Next Free Even Work RAM Address:** `$FF02C2`

## 2. Workflow & Coding Rules (Must Follow in `v384+`)
* **Patcher Format:** Deliver standalone `make_vNNN.py` scripts in **short copy-paste boxes** (under ~20 lines per box so nothing overflows `nedit`), using exact `assert code.count(old) == 1` anchors, `v271` PDF/Book parity assertions, and **no `py_compile` or build commands inside `make_vNNN.py`** (compile/build happens outside via `python3 make_vNNN.py && ./build_superwopn.sh NNN`).
* **Python 3.9 Compatibility:** No Python 3.10+ syntax (`match`/`case`, `X | Y` union types).
* **68000 / `vasm` Assembly Rules:** Single-line quoted strings (`"    ..."`), `even` alignment before every word/longword table (`dc.w`, `dc.l`), 32-bit `adda.l` / `jsr` / `jmp` across >32 KB boundaries, and zero changes to `Z80DriverBin` instruction counts.

## 3. Planned `v384` Architecture: High-Res 68k Z80 SRAM Wavetables & External `--pcm-waves` Importer
* **Power-of-2 PCM Wavetable Bank Map (`RAM_PCM_WAV`):**
  * **`WAV 00..31` (32 slots = 1 exact 32 KB Z80 ROM bank):**
    * `WAV 00..07`: Existing 8 CC0 ROM wavetables (`FAIRLIGHT CHOIR` .. `SUB OCTAVE SINE`) \u2014 100% untouched v155 ROM path.
    * `WAV 08..31`: 24 reserved slots for future basic 1,024-byte ROM wavetables.
  * **`WAV 32..127` (96 slots \u2014 68k-Rendered High-Res Z80 SRAM Wavetables):**
    * `WAV 32..39`: Initial 8 68k-synthesized high-res 1,024-byte wavetables (band-limited saw/square/triangle, additive B3 drawbar, glass harmonic, sync lead, sub+octave), computed on demand into unused Z80 SRAM (`$A01000..$A013FF`) with zero ROM overhead and zero ROM bus wait states.
    * `WAV 40..127`: 88 reserved slots for future 68k procedural/harmonic/morphing wavetables.
  * **`WAV 128+` (External `--pcm-waves` CLI Loader):**
    * Starts cleanly at `WAV 128` (mirroring the `128` external boundary in `FMPatchBank`).
    * Scans `.wav` (8/16/24-bit mono/stereo PCM, auto-resampled to 1,024-byte 4-cycle tables), Adventure Kid AKWF single-cycle `.wav`s, raw `.pcm`/`.bin`, and `.zip`/`.pk3` archives.
    * Copies the selected 1,024-byte wavetable into Z80 SRAM (`$A01000..$A013FF`) on patch selection (`SyncPCMToZ80`) and points `$A00F0C/$0F0D` to `$1000` (`$A00F01 = 0`), allowing hundreds/thousands of waves across a 4 MB ROM without ever hitting a 32 KB Z80 ROM bank boundary.
  * **Seamless Gap-Skipping (`PcmStepWave`):** Automatically skips unused reserved ranges (`07 -> 32`, `39 -> 128`) on Pad 1 `A + Left/Right` and Page 4 (`INST`) `PCM` wheel rolls.
