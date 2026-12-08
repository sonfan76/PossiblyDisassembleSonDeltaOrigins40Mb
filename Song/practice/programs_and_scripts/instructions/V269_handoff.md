# Project Handoff \u2014 `v269` Milestone (`12-Tone Torus & M68K Free the Software`)

**Date:** December 8, 2026  
**License:** CC0 1.0 Universal (Public Domain)  
**Verified Baseline Script:** `generate_12_tone_torus-v269-cc0.py`  
**Verified Exhaustive Test Suite:** `run_exhaustive_tests_v269.py` (**63 / 63 PASS**, 0 failures)

---

## 1. Current Verified Artifacts (`v269`)
* **`generate_12_tone_torus-v269-cc0.py`**: Master generator script (PDF/SVG compendium via WeasyPrint + Sega Genesis / Mega Drive 68000 `.asm` exporter).
* **`12_tone_torus_v269_cc0.bin` (`512 KB`, `$0007FFFF`)**: Standalone CC0 Genesis ROM (`INST 00..39`).
  * Build:
    ```bash
    python3 generate_12_tone_torus-v269-cc0.py --no-album --no-wopn --genesis-asm 12_tone_torus_v269_cc0.asm
    /opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v269_cc0.bin 12_tone_torus_v269_cc0.asm
    ```
* **`12_tone_torus_v269_wopn.bin` (`512 KB`, `$0007FFFF`)**: Extended Genesis ROM (`INST 00..39` CC0 + `INST 128..255` from local `xg.wopn`, kept out of git repo for CC0 purity).
  * Build:
    ```bash
    python3 generate_12_tone_torus-v269-cc0.py --no-album --use-wopn --genesis-asm 12_tone_torus_v269_wopn.asm
    /opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v269_wopn.bin 12_tone_torus_v269_wopn.asm
    ```

---

## 2. What Was Completed & Locked In (`v260` -> `v269`)
1. **Independent Per-Slot FM Warps (`v261`)**:
   * Split single `OP WARP` into **Row 17 `GTR WARP` (`$FF0148`)** and **Row 18 `PNO WARP` (`$FF014A`)** in the 21-row (`0..20`) Settings Overlay (`Mode + Start` on Pad 1).
   * Each slot independently cycles `0=OFF (NORMAL)`, `1=MYST`, `2=ALIEN`, `3=DRIFT`.
   * Fixed Row 9 `STEREO PAN` display check (`cmpi.w #9,d6`) and guarded `.Lfp0Dispatch` / `.Lfp1Dispatch` with `tst.w d0` before condition branches.
2. **4 New Built-in CC0 FM Instruments (`INST 36..39`, `v262`\u2013`v268`)**:
   * **`INST 36: SHAMISEN`** (Algo 5, FB 6 \u2014 woody *sawari* plucked string).
   * **`INST 37: HARPSICHORD 2`** (Algo 1 `$39`, FB 7 \u2014 crisp `12x+1x+15x -> 1x` shred harpsichord).
   * **`INST 38: HARPSICHORD 3`** (Algo 1 `$39`, FB 7 \u2014 living Baroque `6x+0.5x+10x -> 1x` with `AM=1` & `$D0` soundboard shimmer).
   * **`INST 39: HARPSICHORD III `** (Algo 1 `$39`, FB 7 \u2014 `0.5x` carrier `$70` + `+12` semitone Block scaling in `CalcScaleDegreePitch`, full `$06` presence).
   * Reserved padding adjusted to `88*26` (`FMPatchBank`) and `88*24` (`PatchNames`) so `INST 128..255` align on exact 24-byte `PatchNames` boundaries.
3. **16-Bit Alignment Hygiene (`v269`)**:
   * Added `even` directives before `OctNames`, `ArpSpeedTable`, and `HarmStepTable`, eliminating 68000 `Address Error` (`AERR` -> `DFFFFE` freeze) in `[ARP]` and `[HARM]` modes.
   * Verified `ODD WORD/LONG TABLES: []` via `vasmm68k_mot -L`.

---

## 3. Critical Hardware & Code Invariants (DO NOT BREAK)
* **Read-Only Source Rule**: Never overwrite `generate_12_tone_torus-v269-cc0.py`; always generate `v270` via a standalone patch script (`make_v270.py`) and verify with `run_exhaustive_tests_v269.py`.
* **PDF/SVG Compendium Parity**: Never modify lines above `# === BEGIN SEGA GENESIS` without verifying against `run_exhaustive_tests_v269.py`.
* **Z80 DAC Driver (`$0000..$00B8`) & `PCMWaveBank` (`cnop 0,$2000`)**: Never alter `Z80DriverBin` instruction count or move `PCMWaveBank` across a `$8000` Z80 bank boundary.
* **68000 Word/Long Alignment**: Always place `even` after `dc.b` strings before any `dc.w` or `dc.l` table, and run the `vasm` odd-label check on every build.
* **ROM Size / Mapper Rule**:
  * ROMs `<= 512 KB` (`$0007FFFF`) or `<= 2 MB` (`$001FFFFF`) run in flat linear mode with zero mapper setup.
  * ROMs `> 2 MB` (`$003FFFFF` 4 MB up to `32 MB`) trigger the SSF2 mapper in BlastEm/EverDrive and require `"SEGA SSF"` header / `$A130F3..$A130FF` bank register initialization at boot (`v269` album builds should use `$001FFFFF` until SSF2 init is added).

---

## 4. Planned Next Priorities (`v270+`)
1. **MIDI Importer Overhaul (`album_tracks_v39.py` generator)**:
   * Replace the old MIDI importer with a clean multi-track converter featuring 4-voice priority allocation (`Ch1` Lead, `Ch2` Twin/Harmony, `Ch3` Rhythm/Chords, `Ch4+5` Bass/Sub), proper GM-to-CC0/WOPN patch mapping, Drum `Ch 10` -> `1/2/3` (Kick/Snare/Hat), accurate BPM delta-time RLE packing, and `$001FFFFF` (2 MB) flat ROM support.
2. **Multi-Format FM Patch Bank Loader + `"SEGA SSF"` Expansion**:
   * Support `.tfi`, `.dmp`, `.vgi`, `.fui`, `.opm`, and `.wopn` banks beyond 128 external slots (`128` patches × `N` banks, with `A + Up/Down` bank jumping and optional `"SEGA SSF"` 32 MB banking).
3. **SRAM Battery Save (`$200001` odd-byte SRAM)**:
   * Save user settings (`RAM_HARM_INT`..`RAM_PNO_WARP`), favorite patches, and custom presets across power cycles.
