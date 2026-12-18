# 12-Tone Torus `v418` \u2014 Interactive `WAV SYNTH ED` (`RAM_SUBSCREEN = 3`) Blueprint

## 1. Design Goals & Baseline Invariants
* **Zero Audio Regression (`v155` Invariant):** `Z80DriverBin` (`185B`, `Z80=1807f3dfd530`), Bank-0 PCM pinning (`<$008000`), and `RAM_PCM_TUNE_K` (`206` NTSC / `208` PAL) remain untouched.
* **Zero PDF/Book Regression (`v413` Invariant):** Everything outside `# === BEGIN SEGA GENESIS` .. `# === END SEGA GENESIS` remains byte-for-byte identical to `v417`.
* **Unified UX with `FM SYNTH ED` (`RAM_SUBSCREEN = 2`):**
  * **Page 4 (`INST`) Row 4 Context-Sensitive Entry:**
    * When `RAM_MODE == 0` (`[GTR]`) or `1` (`[PNO]`): Row 4 displays **`FM SYNTH ED:  `** (`RAM_SUBSCREEN = 2`).
    * When `RAM_MODE == 2` (`[PCM]`): Row 4 displays **`WAV SYNTH ED: `** (`RAM_SUBSCREEN = 3`).
    * When already inside `RAM_SUBSCREEN == 2` or `3`: Row 4 displays **`EXIT EDITOR : `** and restores `RAM_WAVSYN_PREV_SUB` (`0` = Torus, `1` = Guitar Atlas).
  * **Two-Mode Navigation:**
    * **Browse Mode (`RAM_WAVSYN_ROW == 0`):** `Up` / `Down` rolls the `[PCM]` waveform drum (`-2, -1` / Center / `+1, +2`) with turbo multipliers (`A` = `±10`, `Mode` = `±100`, `A + Mode` = `±1,000`) and plays the waveform live on `X`/`Y`/`Z`/`Start`/MIDI.
    * **Lock-In Edit Mode (`RAM_WAVSYN_ROW = 1..3`):** `A` or `Right` locks in; **`B`** or **`RAM_WAVSYN_EXIT_GUARD` (`2`)** extra presses past top/bottom unlocks back to Browse Mode.
  * **Copy-on-Edit ("Ghost Overlay" \u2192 `USR WAV 00..15`):**
    * Boots with `RAM_USR_WAV_COUNT = 0` (zero fake repeats).
    * First draw stroke or DSP transform on a ROM/AKWF waveform clones its `1,024`-byte 8-bit unsigned PCM buffer + `24`-char name into `RAM_USR_WAV_BANK[RAM_USR_WAV_COUNT]` and appends `USR WAV 00..15` onto the end of the `[PCM]` library (`WAV_MAX <-> USR WAV 00..N-1 <-> WAV 00`).

---

## 2. Work RAM Allocation (`$FF2000..$FF61FF` \u2014 `16,896` Bytes)
*(Confirmed free in 68000 Work RAM `$FF0000..$FFFFFF`, well clear of `RAM_USR_PATCH_BANK` `$FF0300..$FF1E0F` and the stack at `$FFFE00`.)*

| Address | Symbol | Size | Purpose |
|---|---|---|---|
| `$FF2000` | `RAM_USR_WAV_BANK` | `16,384B` | `16 × 1,024B` user-created 8-bit unsigned (`$00..$FF`, center `$80`) PCM buffers |
| `$FF6000` | `RAM_USR_WAV_NAMES` | `384B` | `16 × 24B` ASCII HUD titles (`'USR WAV 00: <12B title>'`) |
| `$FF6180` | `RAM_USR_WAV_COUNT` | word | Number of materialized `USR WAV` slots (`0..16`; boots at `0`) |
| `$FF6182` | `RAM_WAVSYN_ROW` | word | `0` = Browse Mode, `1` = Waveform Draw Canvas, `2` = Wave Shapers, `3` = DSP Tools |
| `$FF6184` | `RAM_WAVSYN_X` | word | Active horizontal draw cursor on `256×64` canvas (`0..255`, step `1` or `4` w/ `Mode`) |
| `$FF6186` | `RAM_WAVSYN_TOOL` | word | Selected preset/DSP index (`0..4` on Row 2; `0..3` on Row 3) |
| `$FF6188` | `RAM_WAVSYN_SRC_L` | long | Active 32-bit/16-bit `[PCM]` waveform index in editor |
| `$FF618C` | `RAM_WAVSYN_IS_GHOST` | word | `1` when editing a Ghost `USR WAV` copy inside `RAM_SUBSCREEN == 3`, `0` otherwise |
| `$FF618E` | `RAM_WAVSYN_GHOST_ID` | word | Target `USR WAV` slot (`0..15`) for active Ghost copy |
| `$FF6190` | `RAM_WAVSYN_OVERSCR` | word | Edge over-scroll counter in Lock-In Edit Mode |
| `$FF6192` | `RAM_WAVSYN_EXIT_GUARD` | word | Extra `Up`/`Down` presses past top/bottom to unlock (default `= 2`) |
| `$FF6194` | `RAM_WAVSYN_PREV_SUB` | word | Return subscreen (`0` = Torus, `1` = Atlas) on exit |
| `$FF6196` | `RAM_WAVSYN_STICKY` | word | `0` (default) = Browse scroll retires Ghost lock; `1` = sticky |
## 3. VRAM `$8000` Oscilloscope Canvas (`256 × 64` Pixels = `256` Tiles)

### VRAM Dynamic Cache (`RAM_ATLAS_VRAM_OK == 3`)
* Reuses the shared `$8000..$FFFF` dynamic tile cache (`$0400..$04FF` = `256` tiles × `32B` = `8,192B`, occupying only `25%` of the `32 KB` dynamic region).
* **Plane A Tilemap Layout (`Rows 6..13`, `Cols 4..35` \u2014 Centered `32 × 8` Grid):**
  * **Column-Major Tile Indexing (`tile_id = $0400 + col * 8 + row`):**
    * `col = 0..31` (`X = col * 8 .. col * 8 + 7`, covering `256` horizontal pixels).
    * `row = 0..7` (`Y = row * 8 .. row * 8 + 7`, covering `64` vertical pixels).
    * **Why Column-Major:** Every vertical `8 × 64` pixel slice (`col = X >> 3`) occupies **8 contiguous tiles (`256` bytes = `64` longwords)** in VRAM! Redrawing a single edited column takes `< 350` CPU cycles (`~0.04 ms`, well inside a single V-Blank).

### Pixel-to-Sample Mapping & Color Encoding
* **Sample Index (`0..1,023`):** Each horizontal pixel `X` (`0..255`) represents `4` samples (`base = X << 2`). To prevent visual aliasing on sharp transients, compute `y_min` and `y_max` across the `4` samples `[X*4 .. X*4 + 3]` plus linear connection to `X - 1`, filling a continuous vertical span `[y_top .. y_bot]` so the waveform always renders as an unbroken solid trace.
* **Amplitude Mapping (`$00..$FF` \u2192 `Y = 0..63`):**
  * `Y = 63 - (sample >> 2)` (`$FF` top `Y=0`, `$80` center zero-axis `Y=31`, `$00` bottom `Y=63`).
* **4bpp Palette Indices (Synced to Active `ScaleColors` in CRAM Pal 0):**
  * `Color 0`: Transparent / deep dark canvas background (`$0000`).
  * `Color 7`: Subtle grid border & center zero-crossing line (`Y = 31`, dotted every 4 pixels).
  * `Color 3` / `Color 5`: Active `ScaleColors` bright/shaded waveform trace (`y_top .. y_bot`).
  * `Color 1` (`$0EEE` crisp white): Vertical crosshair cursor at `X == RAM_WAVSYN_X` so you see exact draw position at all times.

---

## 4. `40 × 28` Plane A Screen Layout

```text
Row 00:  [MINI WAVE PREVIEW]  WAV 002: AKWF_DIST_01         (Neighbor -2, dimmed)
Row 01:  [MINI WAVE PREVIEW]  WAV 003: AKWF_HOLLOW          (Neighbor -1, dimmed)
Row 02:  ------------------------------------------------------------------------
Row 03:  > WAV 004: AKWF_SAW_01        [1024 SMP | 37.6kHz] (Active center banner)
Row 04:  ------------------------------------------------------------------------
Row 05:      +1.0 ----------------------------------------------------------
Rows 06..13:      |        [ 256 x 64 PIXEL LIVE WAVEFORM CANVAS ]         |
Row 14:      -1.0 ----------------------------------------------------------
Row 15:  X: 064/255   SMP: 0256   VAL: \$C8 (+72)   [EDIT: LOCKED]
Row 16:  ------------------------------------------------------------------------
Row 17:    SHAPERS : [SINE]   SAW    SQUARE   TRIANGLE   NOISE
Row 18:    DSP OPS :  SMOOTH   INVERT   NORMALIZE   HALF-FOLD
Row 19:  ------------------------------------------------------------------------
Row 23:  UD:ROW LR:CURS A+UD:DRAW B:UNLOCK X/Y/Z/ST:PLAY
Row 25:  ------------------------------------------------------------------------
Row 26:  [MINI WAVE PREVIEW]  WAV 005: AKWF_SQUARE_01       (Neighbor +1, dimmed)
Row 27:  [MINI WAVE PREVIEW]  WAV 006: AKWF_PULSE_25        (Neighbor +2, dimmed)
```
## 5. Interactive Drawing, Wave Shapers & DSP Algorithms

### Row 1 \u2014 Direct Waveform Pen (`A + Up / Down`)
1. **Materialize Copy-on-Edit (`WavSynEnsureGhostUsr`):**
   * If `RAM_WAVSYN_IS_GHOST == 0` and active index is a ROM/AKWF wave, copy its `1,024` bytes into `RAM_USR_WAV_BANK[RAM_USR_WAV_COUNT]`, format `'USR WAV XX: <title>'`, increment `RAM_USR_WAV_COUNT`, set `RAM_WAVSYN_IS_GHOST = 1`, and point active `[PCM]` index to `$01008000 | slot` (`$8000 | slot` in 16-bit mode).
2. **Smooth 4-Sample Brush (`X = RAM_WAVSYN_X`):**
   * Holding **`A + Up`** raises amplitude (`+4` per tap, `+16` with `Mode + A + Up`, clamped `$00..$FF`); holding **`A + Down`** lowers amplitude (`-4` / `-16`).
   * Writes the new amplitude across the `4` samples `[X*4 .. X*4 + 3]` and linearly interpolates `4` samples to the left and right neighbors (`[X*4 - 4 .. X*4 - 1]` and `[X*4 + 4 .. X*4 + 7]`) so hand-drawn curves stay smooth without harsh stair-step buzz.
   * Re-renders only the affected VRAM column(s) (`col = X >> 3`, plus adjacent column if on a `0`/`7` pixel boundary) and pushes the updated `1,024B` buffer to Z80 RAM (`$A00B00`).

### Row 2 \u2014 Mathematical Wave Shapers (`A + Left / Right` Applies Preset)
* **`0: SINE`** \u2014 256-entry quarter-wave sine LUT mirrored across `1,024` samples (`$80 + 120 * sin(2*pi*n/1024)`).
* **`1: SAW`** \u2014 Linear ramp `$08 -> $F8` across `1,024` samples (`val = 8 + ((n * 240) >> 10)`).
* **`2: SQUARE`** \u2014 `$F8` for `n = 0..511`, `$08` for `n = 512..1023`.
* **`3: TRIANGLE`** \u2014 Linear up `$08 -> $F8` (`0..511`), linear down `$F8 -> $08` (`512..1023`).
* **`4: NOISE`** \u2014 16-bit Galois LFSR (`$B400` tap) scaled to `$10..$F0`.

### Row 3 \u2014 In-Place DSP Transforms (`A + Left / Right` Applies Transform)
* **`0: SMOOTH`** \u2014 Circular 3-tap low-pass filter (`out[n] = (in[n-1] + 2*in[n] + in[n+1]) >> 2`) to tame harsh high harmonics.
* **`1: INVERT`** \u2014 Phase inversion (`out[n] = $FF - in[n]`).
* **`2: NORMALIZE`** \u2014 Finds peak `|in[n] - $80|`, computes integer scale factor `124 / peak`, and expands waveform to full `$04..$FC` dynamic range without clipping.
* **`3: HALF-FOLD`** \u2014 West-Coast wavefolder (`val > $E0` folds back downward: `$1C0 - val`), adding rich metallic odd/even overtones.

---

## 6. Live Z80 Playback Integration (`$A00B00` Staging)
* **Zero Z80 Binary Changes:** Your existing `v155` Z80 driver (`Z80DriverBin`) plays whatever `1,024`-byte 8-bit unsigned PCM buffer is staged at Z80 RAM `$A00B00` (with `$A00F0B = $FF` cache invalidation).
* **Hook Points (`ResolvePcmWavePtr`):**
  * Whenever bit 15 (`$8000..$800F`) is set on the `[PCM]` wave index (or `RAM_SUBSCREEN == 3` and `RAM_WAVSYN_IS_GHOST == 1`), point source pointer `a0` directly to `RAM_USR_WAV_BANK + (slot * 1024)` instead of `PCMWaveBank` or Slot 7 ROM.
  * `WavSynSyncLiveZ80` copies `1,024` bytes from `RAM_USR_WAV_BANK[slot]` into Z80 RAM `$A00B00` (acquiring Z80 bus via `$A11100 = $0100`, waiting for `$A11100` bit 0 == 0, bursting `1,024` bytes, setting `$A00F0B = $FF`, and releasing `$A11100 = $0000`) so pressing **`X`/`Y`/`Z`/`Start`/MIDI** inside `WAV SYNTH ED` or back on the main Torus plays your custom waveform immediately.
## 7. Phased Implementation Roadmap (`v417` \u2192 `v418`)

Each patch script (`make_v418a.py` .. `make_v418d.py`) will stay small, deterministic, Python 3.9 safe, and preserve `v155` audio + `v413` PDF invariance:

1. **`v418a` \u2014 Page 4 Context Entry + `256 × 64` Live Oscilloscope Viewer:**
   * Update Page 4 (`INST`) Row 4 so `[PCM]` (`RAM_MODE == 2`) shows **`WAV SYNTH ED: `** and enters `RAM_SUBSCREEN = 3`.
   * Allocate `256` dynamic tiles (`$0400..$04FF`) in VRAM when `RAM_ATLAS_VRAM_OK == 3` and render the `32 × 8` oscilloscope grid (`WavSynRenderCanvas`) for any ROM, AKWF, or Slot 7 waveform.
   * Wire Browse Mode (`Up`/`Down` + `A`/`Mode` turbo multipliers) and live `X`/`Y`/`Z`/`Start`/MIDI auditioning.
2. **`v418b` \u2014 Direct Waveform Pen (`A + Up/Down`) & Single-Column Fast Redraw:**
   * Add Lock-In Edit Mode (`A`/`Right` to lock in; `B` or `2` extra edge taps to unlock), X cursor movement (`Left`/`Right`), smooth 4-sample brush drawing (`A + Up/Down`), single-column VRAM tile updates (`WavSynRenderCol`), and live Z80 `$A00B00` staging.
3. **`v418c` \u2014 Copy-on-Edit (`USR WAV 00..15`) & End-of-Line `[PCM]` Integration:**
   * Wire `WavSynEnsureGhostUsr` + dual-tag `$01008000..$0100800F` / `$8000..$800F` resolution into `ResolvePcmWavePtr`, `PcmStepWave`, `FM32_StepPcm32`, and HUD name printers so created `USR WAV 00..15` slots appear permanently at the end of the `[PCM]` list (`WAV_MAX <-> USR WAV 00..N-1 <-> WAV 00`).
4. **`v418d` \u2014 Wave Shapers (`SINE`, `SAW`, `SQUARE`, `TRIANGLE`, `NOISE`) & DSP Transforms (`SMOOTH`, `INVERT`, `NORMALIZE`, `HALF-FOLD`):**
   * Add Rows 2 & 3 preset generators and DSP processors + regression & stress verification (`build_normal_401.sh 418`, `build_test_401.sh 418`, `build_stress_417.sh 418`).
---

## 8. CRITICAL HARD-STOP INVARIANT: ZERO Z80 DRIVER MODIFICATIONS
* **Rule:** **NEVER modify, reorder, or add a single instruction or byte to `Z80DriverBin` (`$0000..$00B8`, 185 bytes, SHA-256 prefix `Z80=1807f3dfd530`).**
* **Why:** Every cycle in the `v155` Z80 PCM loop is calibrated to maintain exact `~37.6 kHz` sample timing (`RAM_PCM_TUNE_K = 206` NTSC / `208` PAL). Adding even one instruction to Z80 code will detune every PCM wave across the entire ROM.
* **How `WAV SYNTH ED` Stays 100% 68000-Side:**
  * All waveform editing, shaping, and Copy-on-Edit storage happen exclusively on the **68000** in Work RAM (`RAM_USR_WAV_BANK` at `$FF2000..$FF5FFF`).
  * Playback uses the **existing 68000 \u2192 Z80 RAM staging mechanism**: the 68000 requests the Z80 bus (`$A11100`), copies the `1,024`-byte 8-bit unsigned buffer into Z80 RAM `$A00B00`, writes `$FF` to `$A00F0B` to invalidate the Z80 stage cache, and releases the bus\u2014leaving the Z80 binary untouched.
  * Every `v418*` build **must** pass `verify_rom.py` with **`Z80=1807f3dfd530`**.
