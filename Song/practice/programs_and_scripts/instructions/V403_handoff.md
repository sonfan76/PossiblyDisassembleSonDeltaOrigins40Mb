# 12-Tone Torus Generator \u2014 Complete Technical Handoff (v403)

## 1. Current Baseline & Verification Status
- **Active Generator:** `generate_12_tone_torus-v403-cc0.py` (`993,563` bytes), deterministically patched from `generate_12_tone_torus-v402-cc0.py` via `make_v403.py`.
- **v398 PDF/Book Compendium Invariance:** Verified byte-for-byte identical across all `1,105` lines (`44,867` bytes) above `# === BEGIN SEGA GENESIS` (`make_v403.py` enforces an explicit assertion against `generate_12_tone_torus-v398-cc0.py` on disk).
- **Exact SHA-256 ROM Parity (`v398` == `v403`):**
  - `6.94 MiB` (`$006EFFFF`): `1b94aa423e8366ffe62f4f507ce368187db179928a4ff98da21683c0ac0adcc9`
  - `31.94 MiB` (`$01FEFFFF`): `f5377a7f2f647d3d94b3c730b643d388f825e126245a77819ea3a2d299d9f968`
- **All Regression Scripts Passing (`403`):**
  - `./build_exp_ssf2.sh 403` (`6.94 MiB`, `31.94 MiB`, `127.94 MiB` Exp 8-bit SSF2)
  - `bash build_normal_401.sh 403` (`0.25`, `0.50` Album, `4.00`, `6.94` X3, `8.00`, `31.94` Pro)
  - `bash build_test_401.sh 403` (`6.94`, `10.00`, `255.94 MiB` XTE with `FM32-Slot6-Pages=4`)
  - **Audio Invariants:** `Z80=1807f3dfd530` (37.6 kHz DAC/Wavetable driver), `PCMWaveBank=$002000`.

---

## 2. Full ROM Ceiling & Bank-Switching Hierarchy

| Tier | `--max-rom-mb` | End Address | Mapper Registers & Equates |
| :--- | :--- | :--- | :--- |
| **Linear** | `0.25 .. 4.00` | `$0003FFFF .. $003FFFFF` | Flat 24-bit bus (`HAS_SSF2=0`, `"SEGA MEGA DRIVE "`) |
| **Standard SSF2** | `6.00 .. 32.00` (`6.94`, `31.94`) | `$005FFFFF .. $01FFFFFF` | 8-bit SSF2 (`$A130F1..$A130FF`, `Pages 7..63`) |
| **Expanded 8-Bit SSF2** | `47.94 .. 128.00` | `$02FEFFFF .. $07FFFFFF` | 8-bit SSF2 (`HAS_EXP_32BIT_SSF2=1`, `Pages 7..255`) |
| **XTE-EXPERIMENTAL** | `255.94 .. 4095.94` (`4 GiB`) | `$0FFEFFFF .. $FFFEFFFF` | 16-bit XTE (`HAS_XTE_EXPERIMENTAL=1`, `$A130F0..$A130FE`, `Pages 7..8191`, single `.bin`) |
| **FEVERDREAM 16-Bit** | `4096 .. 32767.94` (`5..32 GiB`) | `$FFFFFFFF .. $7FFFEFFFF` | 16-bit XTE (`HAS_FEVERDREAM_2TB=0`, `Pages 8192..65535`, sidecar or raw ORG) |
| **FEVERDREAM 32-Bit** | `> 32767.94 .. 2097151.94` (`2 TiB`) | `$800000000 .. $1FFFFFEFFFF` | 32-bit `move.l` (`HAS_FEVERDREAM_2TB=1`, `$A130FC`/`$A130FE`, `Pages 8192..4194303`) |

### Why Two Boundaries Exist (`4 GiB` vs. `32 GiB`)
1. **`4 GiB` (`4,095.94 MiB` / `$FFFEFFFF`) Toolchain & Header Wall:** Single-pass 32-bit `vasm` `ORG` and the 32-bit Genesis ROM End Header (`$1A4`) cap out at `8,192` pages (`$FFFEFFFF`). Any `--max-rom-mb > 4095.94` (`_cap_end > 0xFFFEFFFF`) is blocked by a CLI guard unless `--feverdream-5gb-to-2tb-sidecar` or `--vasm-5gb-to-2tb-insanity` is passed.
2. **`32 GiB` (`32,767.94 MiB` / `$7FFFEFFFF`) 16-Bit XTE Word Wall:** From `> 4 GiB` (`4,096 MiB` / `5 GiB`) up to `32 GiB`, the 16-bit word latch (`move.w d1,$A130FC` / `move.w d2,$A130FE`) addresses all `65,536` pages (`HAS_FEVERDREAM_2TB = 0`). Above `32 GiB` up to `2 TiB`, `HAS_FEVERDREAM_2TB = 1` switches Slot 6 and Slot 7 writes to 32-bit longwords (`move.l`).

---

## 3. Building & Stitching `FEVERDREAM` (`5 GiB` to `2 TiB`)
1. **Sidecar Mode (`--feverdream-5gb-to-2tb-sidecar`) \u2014 Compatible with standard `vasmm68k_mot`:**
   - Caps `.asm` assembly at `$FFFEFFFF` (`4,095.94 MiB`).
   - Writes `<out>.feverdream.bin` starting with a `64 KiB` (`0x10000`) zero-alignment header (bridging `$FFFEFFFF` -> `$100000000` = exact start of **Page `8192`**), followed by overflow `512 KiB` `FM32` / `PCM` pages.
   - **Verified & Booted `5.0 GiB` (`5,368,184,832`-byte) Build Recipe:**
     ```bash
     python3 generate_12_tone_torus-v403-cc0.py \
       --genesis-asm out_fd.asm \
       --no-album \
       --ssf2-fm-bank \
       --max-rom-mb 5119.94 \
       --pad-to-max-rom \
       --feverdream-5gb-to-2tb-sidecar
     /opt/BIN/vasmm68k_mot -Fbin -o out_fd.bin out_fd.asm
     cat out_fd.feverdream.bin >> out_fd.bin
     ```
2. **Raw 64-Bit ORG Mode (`--vasm-5gb-to-2tb-insanity`):**
   - Emits raw `> 4 GiB` (`$100000000 .. $1FFFFFEFFFF`) `ORG` directives directly into `.asm` without the `$FFFEFFFF` cap or sidecar split.

---

## 4. Environment & Storage Management (`~/test3/testmore`)
- **Assembler:** `/opt/BIN/vasmm68k_mot -Fbin -o <out.bin> <in.asm>`
- **SSD Constraint:** Usermode `/home` shares `/dev/nvme0n1p5` (`~4.0 GiB` free). Always archive test `.asm`/`.bin` outputs with 6-thread `zstd` (`zstd --ultra -19 --long=29 -T6`) and remove raw multi-hundred-MB binaries after verification. Run multi-GB `FEVERDREAM` builds only in a temporary `/root` directory and `rm -rf` immediately after testing.

---

## 5. Shelved Roadmap for `v404+`
1. **Preserve `CHOR` & `[T+HRM]` Audio Character (DO NOT ALTER):**
   - Leave `TriggerDelayPedal`, `UpdateDelayPedal` (`RAM_DLY_MODE == 1`), and Z80/PCM timing completely untouched unless explicitly requested after live hardware/emulator listening tests\u2014the organic Z80/PCM interaction gives `[T+HRM]` its signature soul.
2. **Secondary `FM32` (`INST >= 32,000`) `$B4/$B5` Lookup Cleanup:**
   - Primary voice loading (`LoadFMPatch0`, `LoadFMPatch1`, `[HARM]` lead/harmony/sub) already resolves `FM32` pages cleanly via `FM32_ResolvePatchAddr`.
   - When ready for `v404`, route the remaining 10 secondary `FMPatchBank + 25` (`$B4/$B5` stereo pan & LFO sensitivity) reads (`.NoCh2PanFix`, `.SkipCh2Pan_2`, `.SkipCh2Pan_3`, `.SkipCh2Pan_4`, `.NoBndClr`, `RefreshMidiAutoVib`, `ApplyPiano88Ch0`, `CalcPianoPanB4`, `ApplyMidiVelocityTL`, `ApplyGmChannelPan`) through `FM32_ResolvePatchAddr` when `HAS_FM32_BANK == 1`, and convert signed `tst.w`/`ble.w` checks on `RAM_INST_IDX` (`32,768..65,535`, `$8000..$FFFF`) to unsigned (`blo`/`bls`/`bhi`/`bhs`).
3. **New Feature Idea \u2014 Opt-In Random Pan & LFO Shimmer Mode:**
   - Add an intentional `STEREO PAN` or `AUTO VIBRATO` option that randomizes per-voice YM2612 `$B4..$B6` (`L/R` speaker routing + `AMS`/`PMS` LFO depth) on note triggers.
