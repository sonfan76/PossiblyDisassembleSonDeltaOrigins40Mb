# 12-Tone Torus (`v423` -> `v424`) \u2014 Engineering Handoff

## Current Milestone
- **Active Generator:** `generate_12_tone_torus-v424-cc0.py` (promoted from verified `v423t`)
- **Active ROM / Assembly:** `12_tone_torus_v424.bin` / `12_tone_torus_v424.asm`
- **Previous `v423` Series Baseline:** `generate_12_tone_torus-v423r-cc0.py` (`v423*` `.bin`/`.asm` archived in `v423_bins_asms_*.tar.xz`)

## `v423` -> `v424` Development Summary
1. **`v423` Series Foundations (`v423a`\u2013`v423t`)**
   - Built out the live **Scale Detect** sub-screen (`RAM_SUBSCREEN == 4`), 122-word VBlank border key cache (`RAM_DETECT_KEY_CACHE`), uppercase flat note/chord readout (`NOTES :`), `[LOCK]` / `C:CLR` pad controls, and 8-attack sliding ring buffer (`RAM_DETECT_RING`).
   - Diagnosed and resolved register-clobber (`d0` overwritten by streak/ring length), double-increment event counter, and lingering per-PC root weight bugs discovered during `v423r`\u2013`v423v` testing.
2. **`v424` Architecture Upgrade: O(1) 4,096-Entry Top-4 ROM Lookup Table (`DetScaleLUT`)**
   - Replaced the multi-pass 720-rotation scoring loop, confirmation streak counters, and lingering per-PC frequency weights with a build-time precomputed `4,096 × 4-word` (`32,768` bytes) ROM table (`DetScaleLUT`) indexed directly by the 12-bit pitch-class mask (`$000..$FFF`).
   - Each 16-bit entry packs `(scale_idx << 8) | root_pc` for the top 4 matching scales (`#1 FIT` through `#4`).
   - Placed at the end of fixed Bank 0 (`< $380000`, right after `AlbumData` and before `org $380000`), leaving all Z80 audio boundaries (`< $008000`), 68000 code sections, `ScaleTable`, `ScaleColors`, `PlaybookTable`, and SSF2 32-bit mapper pages (`$380000..$FFFEFFFF`) completely untouched.
3. **Instant Table-Driven 68000 Scale Detection (`DetectMatch720`)**
   - Unpacks `#1 FIT` through `#4` into `RAM_DETECT_TOP_SC` (`$FFAC30`) and `RAM_DETECT_TOP_RT` (`$FFAC38`) in O(1), and immediately updates `RAM_SCALE_IDX`, `RAM_KEY_ROOT`, `DetInvalidateKeyCache`, and `RebuildRotatedFNum` when unlocked (`RAM_DETECT_LOCK == 0`) and external MIDI is active (`RAM_MIDI_LAST >= 0`).
4. **Unquantized Scale Detect MIDI Input & Repeated-Note Refresh**
   - `ApplyMidiKeyMap` bypasses scale snapping when `RAM_SUBSCREEN == 4` (Scale Detect) so raw incoming MIDI pitch classes are always read accurately.
   - `.DsdMarkDirty` preserves `RAM_DETECT_NEED_720 = 1` on repeated Note-On events even when `RAM_DETECT_MASK == RAM_DETECT_PREV_MSK`.
5. **Dead Code & Unused Work RAM Cleanup**
   - Stripped ~170 lines of unreachable `.DmLegacyUnused` assembly and removed unused detector Work RAM variables (`RAM_DETECT_FIRST_PC`, `RAM_DETECT_LAST_PC`, `RAM_DETECT_TOP_PTS`, `RAM_DETECT_COOLDOWN`, `RAM_DETECT_PC_WEIGHT`, `RAM_DETECT_RPOS`, `RAM_DETECT_CAND_SC`, `RAM_DETECT_CAND_RT`, `RAM_DETECT_STREAK`).

## Verified Build & Stress-Test Commands
```bash
# Standard Full-Album Build & Verification
python3 generate_12_tone_torus-v424-cc0.py --genesis-asm 12_tone_torus_v424.asm
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v424.bin 12_tone_torus_v424.asm
python3 verify_rom.py 12_tone_torus_v424.bin

# Solo-Genesis Studio Launch
python3 start_dual_genesis_studio.py --solo 12_tone_torus_v424.bin

# 5 GiB FEVERDREAM Stress Test (verified on v423t -> promoted to v424)
# Verified: 5,368,184,832 bytes, Bank 0 (< \$380000), Slot 6 FM banks, and 28,000 Slot 7 PCM waves isolated.
```

## Notes for Next Session
- **Low-RAM / Disk Guardrail:** On hosts with tight RAM/disk when assembling or launching 5 GiB FEVERDREAM builds (`build_and_move_5gb.sh 424`), use a temporary disk-backed swapfile (`/var/tmp/swap_build`, 4 GiB) + `vm.overcommit_memory=1` inside a cleanup `trap` subshell, and run `blastem` as user `r00t` (`su - r00t -c 'DISPLAY=:0 PATH="/opt/BIN:$PATH" blastem ...'`).
- **Next Potential Enhancements (`v425+`):**
  - Run `--book` PDF/Book parity check on `generate_12_tone_torus-v424-cc0.py` to keep documentation in sync with `v424`.
  - Optional custom user scale masks or live detector presets.
