# V422 Handoff \u2014 12-Tone Torus Sega Genesis / Mega Drive ROM & Compendium

**Date:** December 18, 2026  
**Active Script:** `generate_12_tone_torus-v422-cc0.py`  
**Status:** Verified across 0.25 MiB CC0, 4.00 MiB Linear, 6.94 MiB Mega EverDrive X3, 31.94 MiB (95k FM + 2k WAV stress test), and 5.0 GiB (`5119.94 MiB`) FEVERDREAM builds.

---

## 1. What Was Fixed in `v420` \u2192 `v422`

### A. Bit-24 (`$010080xx`) vs. Bit-15 (`$80xx`) `USR WAV` Namespace Isolation (`v420`\u2013`v421`)
- **Problem:** On `> 32 MiB` builds (`HAS_EXP_32BIT_SSF2=1`), external ROM PCM wave indices reach `32,768+` (`$00008000+`), colliding with the 16-bit `USR WAV` tag bit 15 (`$8000`). On padded multi-GiB ROMs, `PCM_WAV_MAX` also exceeded the embedded `PCMWaveNames` table (`PCM_NAME_MAX`), causing Page 4 `[PCM]` wheel and HUD lookups to walk past `PCMWaveNames` into `$50` (`'P'`) ROM filler (`"PPPPPPPPPPPPPPPPPPPPPPPPPPP"`).
- **Fix:**
  - Standardized `> 32 MiB` `USR WAV` indices on **bit 24 (`$01008000..$0100801E`)** across `DrawScreen` HUD, `SyncPCMToZ80`, `WavSynResolvePtr`, `ExpStepPcmWave32`, `ExpOffsetWave32`, and `WavSynEnsureGhostUsr`.
  - Clamped ROM wave name lookups to `PCM_NAME_MAX` before multiplying by the 28-byte `PCMWaveNames` stride.
  - Fixed `WavSynResolvePtr` (`.WsrpExt`) to pass `d0` into `SyncPCMToZ80` so external `AKWF.zip` waves (`WAV 017+`) draw their true 1,024-sample waveforms on the oscilloscope and `±5` mini-thumbnails.

### B. Work RAM Overlap & Editor State Sync (`v421`)
- **Problem:** `RAM_USR_WAV_BANK` spans `$FF2000..$FF9FFF` (`32 × 1,024B` slots), while `RAM_USR_WAV_COUNT..RAM_WAVSYN_LY1` had been placed at `$FF6180..$FF619E` (inside Slot 16 of `RAM_USR_WAV_BANK`), allowing raw 8-bit PCM sample bytes to overwrite `RAM_USR_WAV_COUNT` and `RAM_WAVSYN_SRC_L`. Additionally, `ExpStepPcmWave32` did not clear the `$FFFF` upper word of `d0.l` before loading `RAM_USR_WAV_COUNT` on `< 0` wrap (`$FFFF8000`), trapping `<---` backward navigation in a `USR WAV` loop.
- **Fix:**
  - Relocated `RAM_USR_WAV_COUNT..RAM_WAVSYN_LY1` to free Work RAM at **`$FFAC00..$FFAC1E`** (safely above `RAM_WAVSYN_UNDO2` at `$FFA800..$FFABFF`).
  - Capped user `USR WAV` slots at `31` (`0..30`) and reserved **Slot 31 (`$FF9C00..$FF9FFF`)** as scratch space for `.WsrpExt` neighbor previews so `RAM_WAVSYN_UNDO1/2` are never clobbered.
  - Synced `RAM_WAVSYN_SRC_L` inside `WavSynEnsureGhostUsr` so unlocking and re-editing updates the active `USR WAV` instead of cloning duplicate slots, and routed `WavSynOffsetWave` (`> 32 MiB`) through `ExpOffsetWave32`.
  - Added `clr.l d0` in `ExpStepPcmWave32` before loading `RAM_USR_WAV_COUNT` on `< 0` wrap.

### C. `PlayScale` (`Start` Roll) `[PCM]` Slot-6 Guard & 32-Bit `.SbUsrWav` (`v422`)
- **Problem:** On `HAS_FM32_BANK=1` builds, `PlayScale` called `LoadFMPatch0(RAM_INST_IDX)` even in `[PCM]` mode (`RAM_MODE == 2`). With `USR WAV 00` selected (`RAM_INST_IDX = $8000`), `FM32_ExpandRegD0` expanded `$8000` to `32,768` (bit 24 = 0) and mapped SSF2 Slot 6 (`$A130FC`) into `$00` filler bytes, corrupting YM2612 state and stalling the scale roll after 1 note.
- **Fix:**
  - Gated `LoadFMPatch0` in `PlayScale` behind `ifne HAS_FM32_BANK` to skip FM patch loading whenever `RAM_MODE == 2` (`[PCM]`).
  - Updated `SyncPCMToZ80` (`.SbUsrWav`) under `ifne HAS_EXP_32BIT_SSF2` to read `RAM_PCM_WAV_L` directly.

---

## 2. Hard Invariants (Do Not Break in Future Versions)

1. **PDF / Book & CLI Invariant:** Everything above `# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR` and below `# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR` in `generate_12_tone_torus-v422-cc0.py` is **100% byte-for-byte identical to the locked `v413` baseline**.
2. **Work RAM Map (`$FF2000..$FFAC1E`):**
   - `$FF2000..$FF9FFF`: `RAM_USR_WAV_BANK` (`0..30` = user `USR WAV` slots, `31` = `.WsrpExt` scratch buffer).
   - `$FFA000..$FFA3FF`: `RAM_USR_WAV_NAMES` (`32 × 28B`).
   - `$FFA400..$FFA7FF`: `RAM_WAVSYN_UNDO1` (`1,024B`).
   - `$FFA800..$FFABFF`: `RAM_WAVSYN_UNDO2` (`1,024B`).
   - `$FFAC00..$FFAC1E`: `RAM_USR_WAV_COUNT..RAM_WAVSYN_LY1` (NEVER place variables inside `$FF2000..$FF9FFF`).
3. **`> 32 MiB` Tag Convention (`HAS_EXP_32BIT_SSF2=1`):**
   - `USR WAV 00..30` = `$01008000..$0100801E` (test `btst #24,d0`, never `btst #15,d0`).
   - External ROM waves = `17..PCM_WAV_MAX` (`$00000011+`).
4. **Audio Baseline (`v155` Parity):**
   - `Z80DriverBin`, `PCMWaveBank` (`WAV 00..07`), `FNumTables`, and `PSGToneTables` remain untouched from the `v155` hardware audio baseline.
   - Any future `Start` audition patterns (e.g., metal guitar pedal-point riffs, triplets, sweep arpeggios) only need to feed `RAM_NOTE_BUF` into `WriteVoicePitch` (`[GTR]`/`[PNO]`) or `RAM_SLIDE_CUR` + `TriggerPCMWave` (`[PCM]`)\u2014they do **not** need separate 16-bit vs. 32-bit code paths, as long as `LoadFMPatch0` is skipped when `RAM_MODE == 2`.

---

## 3. Canonical Build Commands (`v422`)

### A. Standard CC0 Build (`0.25 MiB` Linear, `--no-album`)
```bash
python3 generate_12_tone_torus-v422-cc0.py --no-album --genesis-asm 12_tone_torus_v422.asm
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v422.bin 12_tone_torus_v422.asm
python3 verify_rom.py 12_tone_torus_v422.bin
```

### B. Real Hardware Flashcart Builds (`4.00 MiB` Linear + `6.94 MiB` Mega EverDrive X3)
```bash
./build_flashcarts.sh 422
# Outputs:
#   12_tone_torus_v422_4mb.bin     (4.00 MiB flat linear, universal flashcart compatible)
#   12_tone_torus_v422_x3_7mb.bin  (6.94 MiB STD-SSF2, all 6 SSF2 pages filled)
```

### C. `5.0 GiB` (`5119.94 MiB`) FEVERDREAM Build (BlastEm)
```bash
./build_and_move_5gb.sh 422 && ./run_blastem_5gb.sh 422
# Note: verify_rom.py MUST run on the 4.00 GiB base .bin BEFORE concatenating .feverdream.bin!
```

---

## 4. Wishlist / Next Ideas
- **Selectable Metal Guitar `Start` Audition Patterns:** Add a pattern selector on `Start` (e.g., Up/Down Scale, Malmsteen Pedal-Tone Lick, 3-Note-Per-String Triplets, Diminished Sweep Arpeggio, Thrash Pedal Riff) driving `RAM_NOTE_BUF` + `TriggerPCMWave` / `WriteVoicePitch` across all 60 scales and Guitar Atlas fret highlights.
