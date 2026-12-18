# 12-Tone Torus \u2014 `v419` Handoff & Next-Session Bugfix Blueprint

## 1. Current Baseline & Verified Invariants
* **Active Generator:** `generate_12_tone_torus-v419-cc0.py` (promoted from `v418x`, CC0 / Public Domain).
* **Z80 Audio Invariance (`v155` Baseline):** `Z80DriverBin` (`185B`, `Z80=1807f3dfd530`), Bank-0 PCM pinning (`<$008000`), and `RAM_PCM_TUNE_K` (`206` NTSC / `208` PAL) are 100% untouched.
* **PDF/Book Invariance (`v413` Baseline):** All code outside `# === BEGIN SEGA GENESIS` .. `# === END SEGA GENESIS` is byte-for-byte identical to `v413` (`719K` `--book` PDF verified).

## 2. What Shipped in `v419` (`WAV SYNTH ED`, `RAM_SUBSCREEN = 3`)
* **Full `304 × 120` (`38 × 15`) Edge-to-Edge Oscilloscope (`Rows 6..20`, `Cols 1..38`):**
  * Cols `0..33` (`510` tiles) live at VRAM `$8000..$BFBF` (`$0400..$05FD`); Cols `34..37` (`60` tiles) live at `$D000..$D77F` (`$0680..$06BB`); `10` live `24 × 8` neighbor mini-thumbnails (`30` tiles) live at `$F000..$F3BF` (`$0780..$079D`).
  * Combined Row 5 header: `1024-WAV:` (`9B` slate-grey) + `>` (`1B` Browse cursor) + active `28B` wave title (`Cols 1..38` exact).
  * `±5` neighbor wave drum on `Rows 0..4` (`-5..-1`) and `Rows 23..27` (`+1..+5`).
* **32 `USR WAV` Slots (`USR WAV 00..31`):**
  * `RAM_USR_WAV_BANK` at `$FF2000..$FF9FFF` (`32 × 1,024B`), `RAM_USR_WAV_NAMES` at `$FFA000..$FFA37F` (`32 × 28B`), `RAM_WAVSYN_UNDO1` at `$FFA400..$FFA7FF`, and `RAM_WAVSYN_UNDO2` at `$FFA800..$FFABFF` (leaves `21+ KB` free Work RAM before `$FFFE00`).
* **Waveform Crafting Suite (`Rows 1..4`):**
  * **Row 1 (`DRAW`):** Fine 1-col pen (`A + U/D`), wide 5-col cosine brush (`Mode + A + U/D`), continuous horizontal pen sweep (`A + L/R`), and **2-point diagonal line draw (`Mode + A` drop anchor -> move -> `Mode + A` connect)** with live `X=000 Y=128` readout and bright red **`L:000MD:WIDE)`** indicator (`Pal 2` `$C0420000 = $000E`) when armed (`B`, same-X `Mode+A`, or row change disarms cleanly).
  * **Row 2 (`SHAPER`):** `10` non-destructive `±25%` blend shapers.
  * **Row 3 (`DSP OP`):** `17` transforms including `MIRROR / SYM`, `CLIP / DRIVE`, `TIME REVERSE`, `SUB-OCTAVE`, `DC CENTER`, `RING MOD 2X`, **`MORPH +-1`**, **`MORPH +-2`**, **`MORPH +-3`** (`A+L` / `A+R`, works across ROM & `USR WAV` slots), and 2-deep **`UNDO LAST OP`**.
  * **Row 4 (`WAV GEN`):** `10` start-from-scratch waveform templates.

## 3. Known Bug #1 (Priority Fix for `v420a`): External AKWF Waves (`WAV 017+`) Show Wave 000 Graph
### Symptom
* On `31.94 MiB` / `255.94 MiB` / `5.0 GiB` builds with `AKWF.zip` stuffed into Slot 7 (`$A130FF`), scrolling to external waves (`WAV 017..4369+`) inside `WAV SYNTH ED` displays the correct HUD title (`WAV 4369: AKWF VIOLIN 001`) and plays the real AKWF audio\u2014**but the `304 × 120` oscilloscope trace and `24 × 8` neighbor mini-thumbnails show `WAV 000: FAIRLIGHT CHOIR` instead of the AKWF waveform**.
* *(Note: Once you edit an external AKWF wave via Copy-on-Edit into `USR WAV 00..31`, its graph renders properly because `RAM_WAVSYN_IS_GHOST == 1` points to `$FF2000+`.)*

### Exact Root Cause
1. In `WavSynResolvePtr`, external waves (`d0 >= 17`) are read from Slot 7 ROM (`$380000..$3FFFFF`) via `PcmReadWave32` into **`RAM_WAVSYN_UNDO1` (`$FFA400`)**\u2014**however**, in `v418q` when `RAM_USR_WAV_BANK` was expanded from 15 slots (`$FF2000..$FF5BFF`, where slot 15 was `$FF5C00`) to 32 slots (`$FF2000..$FF9FFF`), check `WavSynResolvePtr` to ensure `.WsrpExt` writes into `RAM_WAVSYN_UNDO1` (`$FFA400`) and **not** a hardcoded `RAM_USR_WAV_BANK+15360` (`$FF5C00`, which is now inside `USR WAV 15`!).
2. Even more importantly, in `WavSynRenderColumnRange` and `WavSynDrawPrevNextRow`, verify that `bsr.w WavSynResolvePtr` is called **before** rendering columns `0..37` (or before each neighbor thumbnail `-5..-1` / `+1..+5`) AND that `PcmReadWave32` properly maps Slot 7 (`$A130FF` / `$A130FE`) even when `RAM_EXT_INST_ON == 0`!
   * **Why `PcmReadWave32` can return `WAV 000`:** If `RAM_EXT_INST_ON == 0` or if `WavSynResolvePtr` falls back to `PCMWaveBank` (`WAV 000`) when a flag isn't set, `a0` points to `PCMWaveBank` (`FAIRLIGHT CHOIR`) instead of staging the Slot 7 AKWF bytes into `RAM_WAVSYN_UNDO1` (`$FFA400`).

### Exact Fix (`v420a`)
1. Inspect `WavSynResolvePtr` and `PcmReadWave32` via `grep -n -C 25 "WavSynResolvePtr:" generate_12_tone_torus-v419-cc0.py`.
2. Ensure `WavSynResolvePtr` stages any wave index `>= 17` (with bit 15 == 0) from Slot 7 ROM (`PcmReadWave32`) directly into **`RAM_WAVSYN_UNDO1` (`$FFA400`)** regardless of `RAM_EXT_INST_ON`, and returns `lea RAM_WAVSYN_UNDO1,a0`.
3. In `WavSynDrawPrevNextRow` (`24 × 8` neighbor thumbnails), call `WavSynResolvePtr` for each neighbor index `d0.l` (saving/restoring `RAM_WAVSYN_SRC_L` and `RAM_WAVSYN_IS_GHOST`, just like `.WsadDoMorph` already does!) so all `±5` neighbor thumbnails also display their true AKWF waveforms.

## 4. Known Bug #2 (Priority Fix for `v420b`): 5.0 GiB FEVERDREAM Page 4 `[PCM]` Wheel `PPPPPP` & `Enter` Wrap
### Symptom
* On the giant `5.0 GiB` (`5119.94 MiB`) FEVERDREAM sidecar ROM (`--feverdream-5gb-to-2tb-sidecar`), opening **Settings \u2192 Page 4 (`INST`)** shows corrupted `'PPPPPPPPPPPP...'` lines in the bottom `[PCM]` drum (`image_98snMC.png`), and pressing `Enter`/`Start` or stepping while on `[PCM]` can temporarily make the `[PCM]` wave disappear from the Page 4 drum (while still remaining selectable on the Main Torus).

### Exact Root Cause
1. **`'PPPPPPPPPPPP'` Garbage Text on Page 4 `[PCM]` Drum:**
   * On Page 4 (`DrawInstPage4`), the 5-row `[PCM]` drum calls `PcmOffsetWave32` for offsets `-2, -1, 0, +1, +2` and passes each resulting `32-bit` index `d0.l` to `FM32_ResolvePcmNameAddr`.
   * When `HAS_FEVERDREAM_2TB == 1` (`5.0 GiB` sidecar mode), wave indices above the `127,488` XTE table (`>= 127,488`, or when `PcmOffsetWave32` wraps past `FM32_PCM_MAX` into the FEVERDREAM sidecar region) either exceed the `PCMWaveNames` table bounds in Slot 7 or compute a `24-byte` name offset that lands in unmapped/padded `$50` (`'P'`) filler bytes!
2. **Disappearing `[PCM]` Selection on `Enter` / Mode Switch:**
   * When `RAM_FM32_PCM_L` holds a `32-bit` wave index `>= 65,536` (or `>= 32,768` with bit 15 set), the low `16-bit` word `RAM_PCM_WAV` (`move.w d0,RAM_PCM_WAV`) collides with bit 15 (`$8000` = `USR WAV` tag!) if any routine reconstructs `RAM_FM32_PCM_L` from `RAM_PCM_WAV` without preserving the upper 16 bits!
   * Specifically, when `RAM_PCM_WAV` has bit 15 set (`$8000..$FFFF`, i.e., wave `32,768..65,535`), `btst #15,d0` in the `USR WAV` check misidentifies ROM wave `32,768+` as a `USR WAV` slot (`$8000..$801F`)!

### Exact Fix (`v420b`)
1. Inspect `FM32_ResolvePcmNameAddr`, `PcmOffsetWave32`, and `DrawInstPage4` (`grep -n -C 25 "FM32_ResolvePcmNameAddr:" generate_12_tone_torus-v419-cc0.py`).
2. **Separate `USR WAV` Tag From Bit 15 in 32-Bit Mode (`HAS_FM32_BANK == 1`):**
   * Use **bit 24 (`$01000000..$0100001F`)** *exclusively* for `USR WAV 00..31` in `32-bit` mode (instead of `btst #15`), so ROM waves `32,768..127,488+` never collide with `USR WAV`!
   * Keep `btst #15` (`$8000..$801F`) only in the `else` (`HAS_FM32_BANK == 0`) 16-bit branch where `EXT_WAV_MAX < 32,768`.
3. **Bounds-Guard `FM32_ResolvePcmNameAddr`:**
   * Clamp or format a clean fallback title (`'FD WAV XXXXX: SIDE-CAR  '`) whenever `d0.l` exceeds the embedded `PCMWaveNames` count (`FM32_PCM_NAME_MAX`) so Page 4 never reads `$50` (`'P'`) padding bytes.
