# Engineering Pitfalls & Hardware Invariants (`v271` Baseline)

## \u274c Pitfall 1: Odd-Aligned 68000 Word / Longword Labels (`Address Error`)
* **Symptom:** Selecting `[ARP]`, `[HARM]`, or word-indexed lookup tables triggers a 68000 Address Error exception (`IntReturn` `rte` loop / `DFFFFE` freeze).
* **Root Cause:** Motorola 68000 throws an Address Error if `move.w` or `move.l` reads from an odd ROM address. Odd-length byte string tables (`PatchNames`, `OctNames`, `TuneNames`, `JamNames`, `PlaybookTable`) will push subsequent `dc.w` / `dc.l` tables onto odd boundaries unless explicitly aligned.
* **Rule:** Always place `even` immediately before word/longword tables (`OctNames`, `ArpSpeedTable`, `HarmStepTable`, `PlaybookTable`, `AlbumPtrs`).
* **Verification:** Assemble with `/opt/BIN/vasmm68k_mot -Fbin -L out.lst` and assert zero odd addresses on any `Table`, `Colors`, `Coords`, `Tiles`, `LUT`, `Bank`, `Ptrs`, or `Data` symbol.

## \u274c Pitfall 2: Z80 32KB Bank Boundary Crossing on `PCMWaveBank`
* **Symptom:** `[PCM]` wavetable playback goes permanently silent after an 808 drum hit (`SendDrumToZ80`) invalidates the Z80 bank cache.
* **Root Cause:** `Z80DriverBin` maps only one 32KB (`$8000`) ROM bank into `$6000` (`$A00F0A/$0F0B`) and indexes wavetables via `ADD HL,DE`. If the 8KB (`$2000`) `PCMWaveBank` straddles a `$8000` boundary, `DE + HL` wraps past `$FFFF` into `$0000` Z80 RAM.
* **Rule:** Keep `cnop 0,$2000` (NOT `$8000`, which wastes ~24KB and breaks 16-bit branches) immediately before `PCMWaveBank:`. Keep 32-bit `jsr` (not `bsr.w`) in `MainLoop` for routines located past `PCMWaveBank` (`PlayRingChimeIfOn`, `DrawSettingsOverlay`, `ClearPlaneB`, `HandleSettingsInput`, `ResetLiveVoicesOnSlotSwitch`, `RebuildRotatedFNum`).

## \u274c Pitfall 3: Z80 DAC Driver Cycle Count & `WriteSil` Jump Offset (`Z80DriverBin`)
* **Rule:** `Z80DriverBin` (`$0000..$00B8`) is a cycle-counted ~37.6 kHz phase-accumulator loop. **Never alter its instruction count or byte layout**, and preserve `JR Z,+9` (`$28,$09`) at `$00AB` so `WriteSil` jumps cleanly to `JP $000C` at `$00B6` without landing mid-operand.

## \u274c Pitfall 4: `PlaybookTable` 16-Bit Signed Indexing Ceiling (`adda.w`)
* **Symptom:** Adding more than ~175 scales without upgrading `adda.w` causes `PlaybookTable` offsets > 32,767 bytes to sign-extend negative and crash.
* **Root Cause:** `ApplyPlaybookStage` and `.HeaderPlaybook` compute `mulu.w #168,d0` followed by `adda.w d0,a0`.
* **Current `v271` Usage:** `80` entries (`20 PB + 60 TR` × 168 bytes = `13,440` bytes \u2014 **115 scale slots remaining** before hitting the 32,767-byte ceiling). To expand past 175 scales, upgrade both `adda.w d0,a0` instructions to `adda.l d0,a0`.

## \u274c Pitfall 5: `Chromatic Scale` / `Part 8` Superset Hijack in `_compute_scale_transitions`
* **Symptom:** Adding `Chromatic Scale` (`[0..11]`) or `Part 8` scales to `SCALES` causes existing scales in `Parts 1\u20137` (such as `Harmonic Minor` or `Locrian`) to replace their canonical modal transitions with `Chromatic Scale` (100% pitch-class overlap) or `8-Tone Spanish`.
* **Rule (`v271` Lock):** Inside `_compute_scale_transitions(sc, all_scales)`, always filter the candidate search pool to `core_scales = [x for x in all_scales if not x["section"].startswith("Part 8:")]`. This preserves all 48 canonical transitions in `Parts 1\u20137` 1:1 while routing `Part 8` scales cleanly into `Parts 1\u20137`.

## \u274c Pitfall 6: Preserving Scale Indices `0..47` for `album_tracks_v39.py`
* **Rule:** Always append new scales at the **end** of `SCALES` (indices `48+`). `AlbumTable` stores each track's linked scale index as a single byte (`move.b 1(a0),d1`) calibrated to indices `0..47`.

## \u274c Pitfall 7: VDP Book Sprite VRAM Layout & 320px Scanline Pixel Limit
* **Rule:**
  * Keep `BookSpriteTiles` split at **315 tiles** (`$00C0..$01FA`) so all 9 tiles of Wedge 11 lit load contiguously at `$0001..$0009` without crossing the `$4000` 16KB VRAM bank boundary.
  * Keep strip sprites within the H40 (`320×224`) hardware limit of **320 sprite pixels per scanline** (`BOOK LARGE` uses Plane B XL tiles for the 128×128 torus + 16×32 single-cell sprites at 10px pitch = 256px max/scanline).

## \u274c Pitfall 8: PDF/Book Compendium Invariant Baseline (`v271`, Superseded `v35`)
* **Rule:** `v271` (`generate_12_tone_torus-v271-cc0.py`) intentionally superseded `v35` after adding `Part 8` (60 scales total), `MODULATION_PLAYBOOK` Recipes `17\u201320`, and the `core_scales` transition lock.
* **Future Patchers (`v272+`):** Must read `generate_12_tone_torus-v271-cc0.py` read-only and assert:
  ```python
  assert s.partition("# === BEGIN SEGA GENESIS") == v271_head
