# 12-Tone Torus (`v280`) \u2014 Session Handoff Document

## 1. Current Release Baseline (`v280`)
- **Primary Generator Script:** `generate_12_tone_torus-v280-cc0.py`
- **PDF/Book Baseline Parity Anchor:** `generate_12_tone_torus-v271-cc0.py` (`head_src` and `tail_src` outside `# === BEGIN/END SEGA GENESIS / MEGA DRIVE ROM GENERATOR ===` remain byte-for-byte identical to `v271`).
- **Assembler:** `/opt/BIN/vasmm68k_mot` (Devuan Linux, Python 3.9).
- **ROM Naming Convention:**
  - Standard (no-album, `--no-album`, ~1.6 MB): `12_tone_torus_v280_cc0.bin`, `12_tone_torus_v280_wopn.bin`
  - Album (default without `--no-album`, ~4.0 MB): `12_tone_torus_v280_cc0_album.bin`, `12_tone_torus_v280_wopn_album.bin`

## 2. What Was Added Since `v271` (`v272` -> `v280`)
1. **Settings Row 19 \u2014 `AUTO VIBRATO:` (`RAM_AUTO_VIB` @ `$FF014C`, word):**
   - 9 modes (`0..8`, 13-byte strings in `ValAutoVibNames`):
     - `0: OFF (WHAMMY)` (default \u2014 100% bit-identical to `v271`; whammy bar `Mode` button only)
     - `1: SUBTLE` / `2: LUSH` / `3: DEEP` / `4: EXTREME` (Poly-aware Ensemble: `Ch0` Lead gets full `AMS`+`FMS` depth; `Ch1..Ch3` get pure `AMS` shimmer with `FMS=0` on `1..3` and `FMS=1` on `4` so chords stay in tune; `Ch4` Bass stays pitch-solid)
     - `5: UNI SUBTLE` / `6: UNI LUSH` / `7: UNI DEEP` / `8: UNI EXTREME` (Uniform depth across all FM channels `Ch0..Ch4`)
   - **Whammy (`Mode`) preservation:** Pressing `Mode` triggers the exact `v271` fast whammy burst (`$22 = $0E`, `$B4..$B6` `FMS=7`); releasing `Mode` restores the user's `AUTO VIBRATO` rate (`$22 = $08`, 3.98 Hz) and depth.
2. **Settings Row 20 \u2014 `VOICE DETUNE:` (`RAM_VOICE_DETUNE` @ `$FF014E`, word) + `RAM_DRIFT_TICK` (`$FF0150`, word):**
   - 9 modes (`0..8`, 13-byte strings in `ValDetuneNames`):
     - `0: OFF` (default \u2014 100% bit-identical to `v271`)
     - `1: SUBTLE` (`Ch0=0, Ch1=+1, Ch2=-1, Ch3=+2, Ch4=-2` F-Num)
     - `2: LUSH` (`Ch0=0, Ch1=+2, Ch2=-2, Ch3=+4, Ch4=-4` F-Num)
     - `3: WIDE` (`Ch0=0, Ch1=+4, Ch2=-4, Ch3=+7, Ch4=-7` F-Num)
     - `4: HONKY-TONK` (`Ch0=0, Ch1=+6, Ch2=-6, Ch3=+11, Ch4=-11` F-Num)
     - `5: SOFT DRIFT` (Time-varying RNG VCO wander `-2..+2` F-Num; `-1..+1` on `Ch0`)
     - `6: WARM DRIFT` (Time-varying RNG VCO wander `-4..+4` F-Num; `-2..+2` on `Ch0`)
     - `7: WILD DRIFT` (Time-varying RNG VCO wander `-8..+8` F-Num; `-3..+3` on `Ch0`)
     - `8: LUSH+DRIFT` (Static `LUSH` chorus `±2/±4` + `WARM DRIFT` `-4..+4` F-Num wander; placed at index `8` so pressing Left from `0: OFF` wraps directly into `8: LUSH+DRIFT`)
   - Sustained active voices (`RAM_SLIDE_CUR[0..4] >= 0`) refresh every 8 frames (`~7.5 Hz` = ~133 ms steps) via `RAM_DRIFT_TICK` inside `UpdateLiveScaleSynth` (`.VibDone:`).
3. **Settings Overlay Layout (`DrawSettingsOverlay`):**
   - Expanded from 21 rows (`0..20`) to **23 rows (`0..22`)** inside the single-column yellow frame (`VDP Rows 0..27`):
     - `Rows 0..18`: Unchanged from `v271` (`HARM INT` through `PNO WARP`)
     - `Row 19`: `AUTO VIBRATO: `
     - `Row 20`: `VOICE DETUNE: `
     - `Row 21`: `RESET ALL  :  `
     - `Row 22`: `EXIT MENU  :  `

## 3. Verified Build & Test Commands
Run from `~/test3/testmore/`:
```bash
# Build all 4 ROMs (standard no-album + _album for both CC0 and WOPN)
python3 generate_12_tone_torus-v280-cc0.py --no-album --genesis-asm 12_tone_torus_v280_cc0.asm
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v280_cc0.bin 12_tone_torus_v280_cc0.asm

python3 generate_12_tone_torus-v280-cc0.py --genesis-asm 12_tone_torus_v280_cc0_album.asm
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v280_cc0_album.bin 12_tone_torus_v280_cc0_album.asm

python3 generate_12_tone_torus-v280-cc0.py --use-wopn --no-album --genesis-asm 12_tone_torus_v280_wopn.asm
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v280_wopn.bin 12_tone_torus_v280_wopn.asm

python3 generate_12_tone_torus-v280-cc0.py --use-wopn --genesis-asm 12_tone_torus_v280_wopn_album.asm
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v280_wopn_album.bin 12_tone_torus_v280_wopn_album.asm

# Binary ROM integrity check (Z80 SHA256 + 8KB PCMWaveBank alignment)
python3 verify_rom.py 12_tone_torus_v280_cc0.bin 12_tone_torus_v280_cc0_album.bin 12_tone_torus_v280_wopn.bin 12_tone_torus_v280_wopn_album.bin
```

Run exhaustive PDF/Book + ASM test suite (must run from inside `../extraextratests/`):
```bash
cd ../extraextratests && python3 run_exhaustive_tests.py --ver v280
```
- **Current Verified Status:** `4/4 PASS` on `verify_rom.py` (`Z80 SHA256=c4a8eaaa4e51`, `PCMWaveBank=$004000` CC0 / `$006000` WOPN) and `63/63 PASS` (`0` failures) on `run_exhaustive_tests.py --ver v280`.

## 4. Next Steps If Continuing (`v281+`)
- The single-column Settings Overlay (`23` rows across `VDP Rows 0..27`) is now at **maximum vertical capacity**. Any new Settings menu item requires refactoring `DrawSettingsOverlay` and `HandleSettingsInput` into a **2-column layout**.
- Next free even-aligned Work RAM address: **`$FF0152`**.
