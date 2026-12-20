# 12-Tone Torus (`v423` -> `v424`) \u2014 Engineering Handoff & Lessons Learned

## Current Milestone
- **Active Generator:** `generate_12_tone_torus-v424-cc0.py` (promoted from verified `v423t`)
- **Active ROM / Assembly:** `12_tone_torus_v424.bin` / `12_tone_torus_v424.asm`
- **Previous `v423` Series Baseline:** `generate_12_tone_torus-v423r-cc0.py` (`v423*` `.bin`/`.asm` archived in `v423_bins_asms_*.tar.xz`)

## `v423` -> `v424` Development Summary
1. **`v423` Series Foundations (`v423a`\u2013`v423t`)**
   - Built out the live **Scale Detect** sub-screen (`RAM_SUBSCREEN == 4`), 122-word VBlank border key cache (`RAM_DETECT_KEY_CACHE`), uppercase flat note/chord readout (`NOTES :`), `[LOCK]` / `C:CLR` pad controls, and 8-attack sliding ring buffer (`RAM_DETECT_RING`).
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

## Pitfalls Hit & Technical Lessons Learned (68k ASM + Python Generator)
1. **Use Precomputed Lookup Tables Over Runtime Scoring Heuristics on 68000**
   - *Pitfall:* Multi-pass 720-rotation scoring loops with streak counters, decay-less PC weights, and tie-breaker biases are slow, stateful, and prone to edge-case drift (e.g., white keys tying between `C Major` and `E Neapolitan Minor`, or old root weights locking `#1 FIT`).
   - *Rule:* Whenever an input space fits in a small bitmask (`12` pitch classes = `4,096` states), precompute the exact answers in Python at build time and emit a flat ROM lookup table (`DetScaleLUT`). On the 68000, a `32 KiB` table in Bank 0 replaces hundreds of instructions with a 3-instruction O(1) read.
2. **Never Clobber Live Loop/Caller Registers (`d0`/`d1`) During Inline Patching**
   - *Pitfall:* Replacing a literal `cmpi.w #3,RAM_DETECT_STREAK` with `move.w RAM_DETECT_STREAK,d0` overwrote `d0` (which held `RAM_DETECT_TOP_SC`), causing `.DmApplyMorph` to write `d0 = 3` (`04/60 MINOR BLUES`) on every morph. Similarly, loading `RAM_DETECT_RING_LEN` into `d0` inside `.DcnPushLp` destroyed the live pitch-class bitmask.
   - *Rule:* Always audit register liveness across the entire enclosing loop and fall-through labels before substituting a memory-to-register compare, or reload output registers (`RAM_DETECT_TOP_SC` -> `d0`, `RAM_DETECT_TOP_RT` -> `d1`) explicitly right before committing state.
3. **Never Double-Increment Monotonic Ring Cursors**
   - *Pitfall:* Incrementing `RAM_DETECT_EVENTS` both once per Note-On batch and again per-note inside `.DcnRingStore` caused `+2` steps per note, skipping every odd ring slot and halving the sliding window from 12 notes to 6.
   - *Rule:* Advance ring cursors in exactly one place per pushed element.
4. **Python Generator Patching Guardrails (`rep_once`)**
   - *Pitfall:* Asserting `'"""' not in rom_slice` failed because `export_genesis_asm` already contains a valid Python docstring inside the `BEGIN_ROM..END_ROM` markers; guessing indentation/comments on `rep_once` anchors caused repeated `expected 1 match, got 0` failures.
   - *Rule:* Always verify `rep_once` anchors character-for-character against the exact source file, keep patch scripts free of triple-quoted string literals inside emitted 68k lists, and verify preserved comment markers (`;EXPERIMENTAL`, `; THIRTYTWOBIT-FM:`, `; XTE-EXPERIMENTAL:`, `; FEVERDREAM:`, `; FM32-BROWSER:`).
5. **Bank 0 Placement vs. SSF2 32-Bit Mapper (`$380000..$FFFEFFFF`)**
   - *Rule:* Fixed Bank 0 (`$000000..$37FFFF`, `3.5 MiB`) stays permanently mapped without page swaps. Placing new lookup tables at the end of Bank 0 (after `AlbumData`, before `org $380000`) avoids shifting any `< $008000` Z80 audio banks or early data tables and requires zero page-swap logic.
6. **Low-RAM Linux Build & BlastEm Execution for 5 GiB FEVERDREAM ROMs**
   - *Pitfall:* `vasmm68k_mot` and `blastem` both allocate multi-gigabyte virtual buffers when assembling or loading the `5,368,184,832`-byte ROM and get OOM-killed on tight RAM.
   - *Rule:* Wrap both `build_and_move_5gb.sh` and `blastem` inside a cleanup `trap` subshell with a temporary disk-backed swapfile (`/var/tmp/swap_build`, 4 GiB) + `vm.overcommit_memory=1`, and launch `blastem` as `r00t` (`su - r00t -c 'DISPLAY=:0 PATH="/opt/BIN:$PATH" blastem ...'`).

## Verified Build & Stress-Test Commands
```bash
# Standard Full-Album Build & Verification
python3 generate_12_tone_torus-v424-cc0.py --genesis-asm 12_tone_torus_v424.asm
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v424.bin 12_tone_torus_v424.asm
python3 verify_rom.py 12_tone_torus_v424.bin

# Solo-Genesis Studio Launch
python3 start_dual_genesis_studio.py --solo 12_tone_torus_v424.bin
```

## Notes for Next Session
- **Next Potential Enhancements (`v425+`):**
  - Run `--book` PDF/Book parity check on `generate_12_tone_torus-v424-cc0.py` to keep documentation in sync with `v424`.
  - Optional custom user scale masks or live detector presets.

