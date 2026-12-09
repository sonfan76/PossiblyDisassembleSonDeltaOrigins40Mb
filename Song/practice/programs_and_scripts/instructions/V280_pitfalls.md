# 12-Tone Torus (`v280`) \u2014 Engineering Pitfalls & Hard-Won Rules

## 1. Never Clobber `d0` Inside `ApplyAutoVibB4` (The `v277` `MYST` Regression)
- **What Happened:** In `LoadFMPatch0` and `LoadFMPatch1`, `d0` holds the target YM2612 register address (`$B4`, `$B5`, or `$B6`) when `ApplyAutoVibB4` is called. Loading `RAM_AUTO_VIB` into `d0` without `move.w d0,-(sp)` / `move.w (sp)+,d0` caused `YMWrite0` / `YMWrite1` to write `$C0` to register `$00` instead of `$B4..$B6`, breaking stereo panning and `MYST` LFO swells.
- **Rule:** Every helper called between setting `d0`/`d1` and calling `YMWrite0`/`YMWrite1` **must** preserve `d0` across **all** exit paths (`bra.w .AvbDone` -> `move.w (sp)+,d0` -> `rts` \u2014 never early `rts` before popping!).

## 2. Never Use `RAM_VBL_CNT` as a Free-Running Frame Timer (The `v279` Drift Bug)
- **What Happened:** `WaitVBlankAndPumpDAC` executes `clr.w RAM_VBL_CNT` both before and after waiting for the VBlank interrupt. Consequently, `RAM_VBL_CNT` is **always `1`** during `UpdateLiveScaleSynth`, so `(RAM_VBL_CNT & 7)` never equaled `0` and sustained-note drift never fired.
- **Rule:** Always use `RAM_DRIFT_TICK` (`$FF0150`) for frame counting/RNG stepping, and never alter `WaitVBlankAndPumpDAC` or `RAM_VBL_CNT`.

## 3. Motorola 68000 Odd-Address Alignment (`even` Directive & Word RAM)
- **ROM Data:** String tables (`MenuLabels` = 14 bytes/entry, `ValAutoVibNames` / `ValDetuneNames` = 13 bytes/entry) have odd byte lengths when multiplied by an odd item count (e.g., `9 * 13 = 117` bytes). Always place `even` immediately after `dc.b` tables and before any code label or `dc.w`/`dc.l` table, and verify with `vasmm68k_mot -L`.
- **Work RAM:** Always allocate new variables on **even** addresses (`$FF014C`, `$FF014E`, `$FF0150`, next `$FF0152`) and reserve full words (`.w`) even for small integers so the next slot stays even for future developers.

## 4. ROM Size & Naming Convention (`--no-album` vs. `_album`)
- `generate_12_tone_torus-v280-cc0.py --genesis-asm ...` bundles the 32 Mbit M68K Free Software Album PCM tracks (~4.0 MB) by default unless `--no-album` (~1.6 MB) is passed.
- **Project Convention:** Standard filenames (`12_tone_torus_v280_cc0.bin`, `12_tone_torus_v280_wopn.bin`) are built **with `--no-album`**, and `_album` filenames (`12_tone_torus_v280_cc0_album.bin`, `12_tone_torus_v280_wopn_album.bin`) are built **without `--no-album`**.

## 5. Z80 Driver & `PCMWaveBank` Invariants (`verify_rom.py`)
- `Z80DriverBin` (`185` bytes, SHA256 prefix `c4a8eaaa4e51`) must never be modified.
- `PCMWaveBank` must remain aligned on an 8 KB boundary (`cnop 0,$2000` -> `$004000` for CC0, `$006000` for WOPN). Always verify all 4 ROM builds with `python3 verify_rom.py`.

## 6. Settings Overlay Vertical Capacity & `run_exhaustive_tests.py` CWD Guard
- The single-column Settings Overlay now uses **23 rows (`VDP Rows 2..24`)** between the top border/title (`Rows 0..1`) and the P1/P2 port footer/bottom border (`Rows 25..27`). Do not add a 24th row without converting the Settings Overlay to a 2-column layout.
- `run_exhaustive_tests.py` enforces `os.path.basename(os.getcwd()) == "extraextratests"` and expects the target `generate_12_tone_torus-<ver>-cc0.py` inside `extraextratests/`.
- Every patcher script must assert byte-for-byte parity on the PDF/Book section against `generate_12_tone_torus-v271-cc0.py`.
