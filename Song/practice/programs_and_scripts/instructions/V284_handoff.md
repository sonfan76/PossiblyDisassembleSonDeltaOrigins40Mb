# 12-Tone Torus & M68K Album ROM \u2014 v284 Handoff Reference

## 1. Release Identity & Verified Baseline
- **Generator Script:** `generate_12_tone_torus-v284-cc0.py` (CC0 1.0 Public Domain)
- **PDF / Book Parity:** Locked byte-for-byte to **v271** (`60` scales across Parts 1\u20138 + `20` Songwriter's Modulation Playbook recipes).
- **Audio & Synth Engine:** Locked byte-for-byte to **v280** (`40` built-in CC0 FM patches `INST 00..39` + `128` optional `.wopn` remap slots `INST 128..255`, `8` PCM wavetables `WAV 00..07`, `9`-mode `AUTO VIBRATO`, `9`-mode `VOICE DETUNE` with sustained drift, and `35` transcribed album tracks).
- **Verified Test Status:**
  - `run_exhaustive_tests.py`: **63 / 63 PASS** (`0` failures)
  - `test_v284.py`: **34 / 34 PASS** (`0` failures)
  - `verify_rom.py`: **4 / 4 PASS** across all 4 ROM variants

## 2. What Changed in v281\u2013v284
1. **Configurable 4-Mode `SCALE ORDER` (`RAM_SCALE_ORDER` @ `$FF0152`):**
   - **`0 = BURIED (MID)` *(Default)*:** Cycles all **60 scales** (`BuriedNextTbl` / `BuriedPrevTbl`) and all **80 Playbook/Transition chains** (`PlaybookBuriedNextTbl` / `PlaybookBuriedPrevTbl`) in single closed Hamiltonian loops, burying Part 8 scales (`49/60..60/60`) after `29/60 Pelog` and Part 8 transitions (`TR 69/80..TR 80/80`) after `TR 49/80 Pelog`. Pressing Left (`<----`) from `01/60 HARMONIC MINOR` wraps directly to `48/60 DOMINANT 7B9`, and pressing Up from `01/60 HARMONIC MINOR` lands directly on `TR 68/80: DOMINANT 7B9` (restoring the `v248` wrap feel while keeping all 60 scales and 80 chains reachable).
   - **`1 = CORE 48`:** Restricts `<----`/`---->` and `Up`/`Down` to the original `48` scales (`0..47`) and `64` core Playbook/Transition chains (`0..15` and `20..67`).
   - **`2 = BOOK (END)`:** Linear `0..59` scales and `0..79` Playbook/Transitions in exact PDF book order.
   - **`3 = RANDOM (60)`:** `<----`/`---->` in Scale Mode jumps to a non-repeating pseudo-random scale (`0..59`, `!= current`). `Up`/`Down` (both in Scale Mode and inside a Mode chain) flips a **50/50 coin** via `RAM_RND_SEED` (`$FF0154`) between jumping to a non-repeating random scale (`0..59`) and jumping into a non-repeating random Mode chain (`0..79`, random stage).
2. **Zero Idle Per-Frame Overhead:**
   - `RAM_RND_SEED` (`$FF0154`) is **only** read and updated inside `StepScaleByOrder` and `RandomPlaybookOrScale` when `RAM_SCALE_ORDER == 3` and Pad 1 D-Pad is pressed. Modes `0..2` and all idle frames execute zero extra instructions.
3. **24-Row Single-Column Settings Overlay (`Rows 0..23` on VDP Rows `2..25`):**
   - Replaced the old Row 25 horizontal divider rule with Row 23 (`EXIT MENU  :`), placing `SCALE ORDER:` at **Row 21** right before `RESET ALL  :` (**Row 22**) and `EXIT MENU  :` (**Row 23**), directly above the Row 26 `P1: / P2:` footer and Row 27 bottom border.
## 3. Work RAM Map (`$FF0140`\u2013`$FF0156`)

| Address | Symbol | Size | Default | Purpose |
|---|---|---|---|---|
| `$FF0140` | `RAM_NUT_STYLE` | Word | `3` | Guitar nut bar (`0=NONE`, `1=SIDES`, `2=ACROSS`, `3=SIDES+ACROSS`) |
| `$FF0142` | `RAM_NUT_COLOR` | Word | `$0AAA` | 12-bit CRAM `0BGR` color for guitar nut bar |
| `$FF0144` | `RAM_P1_ABC_NOTES` | Word | `0` | Pad 1 A/B/C mode (`0=CONTROL`, `1=3 NOTES (-3,-2,-1)`) |
| `$FF0146` | `RAM_EXT_INST_ON` | Word | `0` | External `.wopn` bank toggle (`0=OFF`, `1=ON (+128)`) |
| `$FF0148` | `RAM_GTR_WARP` | Word | `0` | `[GTR]` operator warp (`0=OFF`, `1=MYST`, `2=ALIEN`, `3=DRIFT`) |
| `$FF014A` | `RAM_PNO_WARP` | Word | `0` | `[PNO]` operator warp (`0=OFF`, `1=MYST`, `2=ALIEN`, `3=DRIFT`) |
| `$FF014C` | `RAM_AUTO_VIB` | Word | `0` | Hands-free auto vibrato (`0=OFF`, `1..4=Ensemble`, `5..8=Uniform`) |
| `$FF014E` | `RAM_VOICE_DETUNE` | Word | `0` | Inter-voice chorus & analog VCO drift (`0..8`) |
| `$FF0150` | `RAM_DRIFT_TICK` | Word | `0` | Free-running frame counter for sustained analog drift (`~7.5 Hz`) |
| `$FF0152` | `RAM_SCALE_ORDER` | Word | `0` | Scale/Playbook order (`0=BURIED MID`, `1=CORE 48`, `2=BOOK END`, `3=RANDOM 60`) |
| `$FF0154` | `RAM_RND_SEED` | Word | `$5A3C` | 16-bit LCG seed for `SCALE ORDER = 3` (stepped only on D-Pad press) |
| **`$FF0156`** | *(Free)* | \u2014 | \u2014 | **Next free even-aligned Work RAM address for `v285+`** |

## 4. Settings Overlay Row Map (`Rows 0..23`)

| Row | VDP Row | Label | RAM Variable | Values |
|---|---|---|---|---|
| `0..18` | `2..20` | `HARM INT` .. `PNO WARP` | `$FF00E4`..`$FF014A` | Unchanged from `v271` |
| `19` | `21` | `AUTO VIBRATO:` | `RAM_AUTO_VIB` (`$FF014C`) | `OFF (WHAMMY)`, `SUBTLE`..`EXTREME`, `UNI SUBTLE`..`UNI EXTREME` |
| `20` | `22` | `VOICE DETUNE:` | `RAM_VOICE_DETUNE` (`$FF014E`) | `OFF`, `SUBTLE`..`HONKY-TONK`, `SOFT/WARM/WILD DRIFT`, `LUSH+DRIFT` |
| `21` | `23` | `SCALE ORDER:  ` | `RAM_SCALE_ORDER` (`$FF0152`) | `BURIED (MID) `, `CORE 48      `, `BOOK (END)   `, `RANDOM (60)  ` |
| `22` | `24` | `RESET ALL  :  ` | *(Action)* | Restores all factory defaults (`RAM_SCALE_ORDER=0`, `RAM_RND_SEED=$5A3C`) |
| `23` | `25` | `EXIT MENU  :  ` | `RAM_MENU_OPEN` (`$FF00E8`) | Closes Settings Overlay and restores Book Sprites |
## 5. Critical Engineering Invariants & Pitfalls for v285+
1. **PDF / Book & CLI Invariance (`v271`):** Never modify anything outside `# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR` and `# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR`. Always assert byte-for-byte parity against `generate_12_tone_torus-v271-cc0.py`.
2. **Z80 Driver Cycle Count (`$0000..$00B8`):** `Z80DriverBin` is a cycle-counted `185`-byte ~37.6 kHz DAC mixer (`SHA256` prefix `c4a8eaaa4e51`). Never alter its instruction count.
3. **`PCMWaveBank` Alignment (`cnop 0,$2000`):** Must remain `$2000`-aligned (`$004000` in CC0 builds, `$006000` in WOPN builds) so Z80 `DE + HL` wavetable reads never wrap across a `$8000` ROM bank window.
4. **68000 `±32 KB` Cross-Bank Jumps:** Subroutines placed after `PCMWaveBank` (including `StepScaleByOrder`, `JumpScaleUpDown7`, `StepPlaybookByOrder`, `RandomPlaybookOrScale`, `DrawSettingsOverlay`, and `HandleSettingsInput`) are more than `32 KB` away from routines before `PCMWaveBank` (such as `ApplyPlaybookStage` and `DrawScreen`). Always use unsized `jmp` or `jsr` (never `bra.w` or `bsr.w`) when jumping across `PCMWaveBank`.
5. **16-Bit Alignment:** Always emit `even` after byte data tables (`dc.b`) or ASCII string blocks before any `.w`/`.l` data or executable 68k instructions.
6. **Settings Overlay Vertical Ceiling:** At **24 rows (`0..23` on VDP Rows `2..25`)**, the single-column Settings Overlay has reached the vertical limit of the 28-row NTSC VDP screen. Adding a 25th row in `v285+` will require refactoring `DrawSettingsOverlay` and `HandleSettingsInput` into a **2-column layout**.
7. **Python 3.9 Compatibility:** All generator, patcher, and test scripts must remain compatible with Devuan Linux Python 3.9.

## 6. Build & Verification Commands
    # 1. Generate and assemble all 4 v284 ROM variants
    python3 generate_12_tone_torus-v284-cc0.py --no-album --genesis-asm 12_tone_torus_v284_cc0.asm
    /opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v284_cc0.bin 12_tone_torus_v284_cc0.asm

    python3 generate_12_tone_torus-v284-cc0.py --genesis-asm 12_tone_torus_v284_cc0_album.asm
    /opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v284_cc0_album.bin 12_tone_torus_v284_cc0_album.asm

    python3 generate_12_tone_torus-v284-cc0.py --use-wopn --no-album --genesis-asm 12_tone_torus_v284_wopn.asm
    /opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v284_wopn.bin 12_tone_torus_v284_wopn.asm

    python3 generate_12_tone_torus-v284-cc0.py --use-wopn --genesis-asm 12_tone_torus_v284_wopn_album.asm
    /opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v284_wopn_album.bin 12_tone_torus_v284_wopn_album.asm

    # 2. Run ROM & automated QA verification
    python3 verify_rom.py 12_tone_torus_v284_cc0.bin 12_tone_torus_v284_cc0_album.bin 12_tone_torus_v284_wopn.bin 12_tone_torus_v284_wopn_album.bin
    python3 test_v284.py
