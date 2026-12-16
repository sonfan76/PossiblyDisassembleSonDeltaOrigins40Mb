# HANDOFF: `generate_12_tone_torus-v405-cc0.py`
**Date:** December 16, 2026  
**Workspace:** `/home/r00t/test3/testmore/` (Devuan Linux, Python 3.9, `/opt/BIN/vasmm68k_mot`)  
**Status:** Verified, Live-Tested in BlastEm (up to 63,065 FM patches & 5.0 GiB FEVERDREAM), and Archived (`archive405_builds.tar.zst` = `2.2 MiB` via `zstd --ultra -22 --long=31 -T6`)  
**Version Note:** `v404` was intentionally skipped (`v403` -> `v405`). `generate_12_tone_torus-v403-cc0.py` remains untouched on disk.

---

## 1. Executive Summary & What Was Accomplished in `v405`
`v405` is a pure, surgical bugfix release built on top of `v403` (`generate_12_tone_torus-v403-cc0.py`) via `make_v405.py`. It adds **zero new UI features**, preserves **100% byte-for-byte parity on all standard/non-FM32 builds (`HAS_FM32_BANK == 0`)**, preserves **100% byte-for-byte parity on the `v398` PDF/Book compendium (`121,016` bytes)**, and leaves all `v155` core audio invariants untouched.

Specifically, `v405` resolved two critical bugs that occurred when `HAS_FM32_BANK == 1` (`--ssf2-fm-bank` or `> 32,256` external `.tfi` patches) was pushed past `32,000` and `32,768` (`$8000`) patches:
1. **10 Secondary `FMPatchBank` Lookups Bypassed `FM32_ResolvePatchAddr`:**  
   In `v403`, `LoadFMPatch0` and `LoadFMPatch1` properly resolved banked Slot 6 patches via `FM32_ResolvePatchAddr`, and `DrawScreen` / `DrawInstPage4Overlay` properly resolved HUD names via `FM32_ResolveNameAddr`. However, 10 secondary routines still executed flat Bank 0 pointer arithmetic (`mulu.w #26,d0` + `lea FMPatchBank,a0` + `adda.l d0,a0`) to read byte `25(a0)` (YM2612 `$B4/$B5` stereo pan & LFO AMS/PMS sensitivity) or byte `4(a1,d3.w)` (carrier Total Level `TL`). Above patch `32,256` (`+$0CC800`), flat Bank 0 indexing walked past the end of `FMPatchBank` into unrelated ROM data, corrupting Ch2 stereo panning, whammy-release LFO restoration, piano panning, and GM velocity scaling.
2. **Signed 16-Bit Comparisons Failed at `INST >= 32,768` (`$8000..$FFFF`):**  
   On the Motorola 68000, `tst.w`, `bpl.w`, `ble.w`, and `blt.w` interpret bit 15 (`$8000 = 32,768`) as the sign bit (`-32,768..-1`). Scrolling forward or backward past `32,768` on `A+Left`, `A+Right`, `A+Up`, `A+Down`, or the Page 4 (`INST`) rolling wheel misfired and wrapped prematurely to `0` or `39`.

---

## 2. Immutable Baselines & Do-Not-Touch Invariants (CRITICAL FOR NEXT AI)
Future AI assistants MUST obey every rule below without exception:

1. **Audio Baseline (`v155` \u2014 `generate_12_tone_torus-v155-cc0.py`):**
   * **`Z80DriverBin` (`185` bytes, `$0000..$00B8`):** Cycle-counted ~37.6 kHz phase-accumulator + 808 PCM drum DAC loop, including the `$00AB` `JR Z,+9` `WriteSil` fix (`Z80=1807f3dfd530`). **NEVER alter a single byte or instruction count in `Z80DriverBin`.**
   * **Contiguous Bank 0 Audio Pinning (`< $008000`):** `DACKickPCM`, `DACSnarePCM`, and `PCMWaveBank` (`WAV 00..16`, `PCMWaveBank=$002000`) MUST remain contiguous below `$008000` (Bank 0). Never insert variable-length name or patch tables above `PCMWaveBank`.
   * **`$A00F0B` Bank Cache Invalidation (`v398`):** Whenever `.SbExtWave` / `.SbExtWave32` stages external `WAV 017+` into Z80 SRAM (`$A00B00..$A00EFF`), it MUST write `$FF` to `$A00F0B` so `.SbSetBaseAddr` restores ROM bank pointers when returning to `WAV 00..16`.
   * **`CHOR` (`RAM_DLY_MODE == 1`) & `[T+HRM]` Timing:** `TriggerDelayPedal` and `UpdateDelayPedal` were intentionally left untouched in `v405` to preserve the exact Z80/PCM timing interaction.
   * **Temperament & Concert Pitch Lock:** `FNumTables` & `PSGToneTables` (`EQUAL 12-TET` + `RAMEAU 1726` across `440/432/444/415 Hz`) and `RAM_PCM_TUNE_K` (`206` NTSC / `208` PAL) remain unchanged.
2. **PDF / Book Compendium Baseline (`v398` \u2014 `generate_12_tone_torus-v398-cc0.py`):**
   * Everything above `# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR` (`121,016` bytes) is frozen at `v398` (`60` scales, `20` modulation playbook recipes, `--piano-uniform-off`). Every future patcher script MUST assert byte-for-byte parity against `v398` before writing output.
3. **Python 3.9 & `nedit` Formatting Rules:**
   * Always target Python 3.9 syntax.
   * **Never use triple-quoted strings (`"""`)** in patcher scripts (`make_v40x.py`); use explicit single-quoted string concatenation (`'...\n'`) with `rep_once()` exact-1-match assertions.
   * Keep code blocks concise (`<= 80` lines per box) for clean pasting into `nedit`.
   * Never introduce non-local labels mid-subroutine in 68k assembly (`vasm` scopes `.local` labels to the nearest preceding global label).

---

## 3. Exact Technical Details of `v405` Changes

### A. 10 Secondary `FMPatchBank` Lookups Gated Behind `ifne HAS_FM32_BANK`
Every secondary lookup now checks `ifne HAS_FM32_BANK`. When `HAS_FM32_BANK == 1`, it zero-extends `d0` (`andi.l #$0000FFFF,d0`) and calls `FM32_ResolvePatchAddr`, which maps SSF2 Slot 6 (`$A130FD` / `$A130FC` / `$A130FC.l`) to the target 512 KiB page (`9,709` patches/page = `26B` YM2612 data + `28B` HUD name) and returns `a0 -> 26B patch data`. When `HAS_FM32_BANK == 0`, the `else` branch assembles the exact original `mulu.w #26,d0` + `lea FMPatchBank,a0` instructions (`0` bytes changed).

| # | Routine / Local Scope | Purpose | Register Adaptation |
|---|---|---|---|
| 1 | `.NoBndClr` (`UpdateLiveScaleSynth`) | Restore `$B4/$B5/$B6` stereo pan & LFO on whammy (`Mode`) release | `d0.l -> a0`, reads `25(a0)` |
| 2 | `.NoCh2PanFix` (`.PolyMode`) | Restore centered/patch Ch2 `$B5` pan in `[POLY]` | `d0.l -> a0`, reads `25(a0)` |
| 3 | `.SkipCh2Pan_2` (`.DualMode`) | Restore `[PNO]` Ch2 `$B5` pan in `[DUAL]`/`[TRIPL]` | `d0.l -> a0`, reads `25(a0)` |
| 4 | `.SkipCh2Pan_3` (`.PArpMode`) | Restore Ch2 `$B5` pan in `[P+ARP]` | `d0.l -> a0`, reads `25(a0)` |
| 5 | `.SkipCh2Pan_4` (`.DArpTrig`) | Restore `[PNO]` Ch2 `$B5` pan in `[D+ARP]`/`[T+ARP]` | `d0.l -> a0`, reads `25(a0)` |
| 6 | `RefreshMidiAutoVib` | Live CC 1 / CC 3 `$B4..$B6` LFO sensitivity update on held notes | `d0.l -> a0`, reads `25(a0)` |
| 7 | `ApplyPiano88Ch0` | 88-key graduated L->R stereo crossfade (`Ch0` L + `Ch1` R) | `jsr FM32_ResolvePatchAddr` + `movea.l a0,a1` |
| 8 | `CalcPianoPanB4` | 3-zone pitch-tracked `$B4` pan (`PIANO 5-V` / `PIANO 88` fallback) | `d0.l -> a0`, reads `25(a0)` |
| 9 | `ApplyMidiVelocityTL` | GM MULTI velocity + CC 7 carrier `TL` attenuation | `jsr FM32_ResolvePatchAddr` + `movea.l a0,a1` |
| 10 | `ApplyGmChannelPan` | GM MULTI CC 10 per-channel YM2612 `$B4` stereo pan | `d0.l -> a0`, reads `25(a0)` (also fixes `25(a1,d3.w)` 16-bit signed wrap) |

### B. Unsigned 16-Bit Browser Comparisons (`INST 32,768..65,535` / `$8000..$FFFF`)
* **`.AChkLNeg` (`A+Left`):** Replaced `tst.w RAM_INST_IDX` + `bpl.w .SRedraw` with `cmpi.w #$FFFF,RAM_INST_IDX` + `bne.w .SRedraw`.
* **`.AChkRMax` (`A+Right`):** Replaced signed `ble.w .SRedraw` with unsigned `bls.w .SRedraw`.
* **`.AChkUNeg` (`A+Up`):** Replaced `tst.w RAM_INST_IDX` + `bpl.w .AChkUNx` with `cmpi.w #$FFFF,RAM_INST_IDX` + `bne.w .AChkUNx`.
* **`.AChkDMax` (`A+Down`):** Replaced signed `ble.w .AChkDNx` with unsigned `bls.w .AChkDNx`.
* **`InstStepPatch` (`.IspFMax` & `.IspBNeg`, Page 4 `INST` wheel):** Replaced signed `ble.w .IspDone` with unsigned `bls.w .IspDone`, and `tst.w d0` + `bpl.w .IspDone` with `cmpi.w #$FFFF,d0` + `bne.w .IspDone`.

### C. Permanent Drift Safeguards
* **Top Header Archival Engineering Note (`v405`):** Explicitly documents the `FM32_ResolvePatchAddr` contract (`d0.l -> a0`) and lists all 12 callers (`LoadFMPatch0`, `LoadFMPatch1`, plus the 10 secondary routines).
* **Build-Time Self-Check Assertion (`export_genesis_asm`):** When `_use_fm32_bank` is active, asserts `_asm_blob.count("FM32_ResolvePatchAddr") >= 13` (1 definition + 12 call sites) before writing the `.asm` file.

---

## 4. Verification & Saved Workspace Artifacts
* **Active Generators in `/home/r00t/test3/testmore/`:**
  * `generate_12_tone_torus-v405-cc0.py` (`1,001,201` bytes \u2014 current verified master; `.py` files are kept live and excluded from ROM archives).
  * `make_v405.py` (deterministic `v403` -> `v405` patcher).
  * `generate_12_tone_torus-v403-cc0.py` (frozen fallback).
* **Build & Regression Verification (All Passed `verify_rom.py`):**
  * `build_normal_401.sh 405`: `0.25 MiB` Linear, `0.50 MiB` Album, `4.00 MiB` Linear, `6.94 MiB` X3 SSF2, `8.00 MiB` Complete Auto, `31.94 MiB` Pro32 (`Z80=1807f3dfd530`, `PCMWaveBank=$002000`, `0` bytes changed vs `v403`).
  * `build_test_401.sh 405`: `6.94 MiB` Slot 6 FM X3, `10.00 MiB` Slot 6 FM Auto, `255.94 MiB` XTE (`FM32-Slot6-Pages=4`).
  * **Archived ROMs:** All 9 verified `.bin` files were packed into `archive405_builds.tar.zst` (`2.2 MiB` via `zstd --ultra -22 --long=31 -T6`) and loose `.bin`/`.asm` files were cleaned up.
* **Live `> 32,768` Patch Stress Test & Favorite Patch Saved:**
  * Generated a 35,000-patch synthetic `.zip` (`/tmp/stress_tfi_35k.zip`) + real library (`30,297` patches) -> `FM32-Slot6-Pages=7` (`~63,066` patches).
  * Live-tested in BlastEm scrolling past `32,768` (`$8000`) up to `63,065: STRESS` and stepping backward cleanly (`62,586: STRESS`) at `60 fps`.
  * Extracted favorite patch `stress_32289.tfi` (`INST 62586`, `Algo=1, FB=1, Op4 MUL=9, DR=31, RR=7`) permanently to **`patches/lucky_62586_bell_pluck.tfi`**.
* **Giant `5.0 GiB FEVERDREAM` Test:**
  * Built `5119.94 MiB` (`4,095.94 MiB` base + `64 KiB` align + `2,047` overflow pages = `5.0 GiB` exact, `SHA1: 398f764d6ed931a9e1626b3e254da1c40c4f74a5`) and booted cleanly in BlastEm.
  * *(Reminder: if `/test_fd_5gb_405.bin` is still on `/`, delete it as `root` via `rm -f /test_fd_5gb_405.bin` to reclaim `5.0 GiB` on `/`.)*

---

## 5. Future Backlog (Parking Lot — Optional Feature for Any Future Version, Not Necessarily v406)
* **Opt-in Random Per-Voice Pan / LFO Shimmer (`$B4..$B6`):** Add a randomized stereo/LFO spread mode under `STEREO PAN` or `AUTO VIBRATO` (gated cleanly so existing modes `0..4` / `0..8` remain untouched).
