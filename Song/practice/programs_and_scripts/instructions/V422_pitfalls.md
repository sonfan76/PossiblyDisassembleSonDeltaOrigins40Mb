# Trials, Tribulations & 68000 Pitfalls (`v413` \u2192 `v422`)
### *Engineering Post-Mortem for the 12-Tone Torus Sega Genesis / Mega Drive Compendium*

> *"Dedicated to Miles 'Tails' Prower\u2014our two-tailed kitsune with a secret (and Mach-1 wind-wash privileges) who rode shotgun through 5.0 GiB of 68000 assembly without ever dropping a frame."*

Building a single-file Python generator that emits both a 60-scale music theory compendium PDF/book and a Sega Genesis / Mega Drive ROM scaling from **0.25 MiB flat linear** all the way to **5.0 GiB (`5119.94 MiB`) FEVERDREAM** uncovers hardware and 68k traps you will never hit in an ordinary 4 MiB homebrew. Below is every pitfall we hit\u2014and the exact rules that keep future builds rock-solid.

---

## 1. The Bit-15 (`$8000`) vs. Bit-24 (`$01008000`) Namespace Trap
- **What happened:** On `<= 32 MiB` builds, `USR WAV 00..15` was encoded in a 16-bit word as `$8000..$800F` (`btst #15,d0`). Once `> 32 MiB` builds (`HAS_EXP_32BIT_SSF2=1`) pushed external `AKWF.zip` / WAV tables past `32,768` (`$00008000`), ROM wave `32,768` collided head-on with bit 15 (`$8000`), tricking the Z80 loader, HUD printer, and `WavSynEnsureGhostUsr` into treating ROM waves as user waves (and vice versa).
- **The Rule:**
  - On `<= 32 MiB` (`HAS_EXP_32BIT_SSF2=0`), `USR WAV` lives at bit 15 (`$8000..$801E`).
  - On `> 32 MiB` (`HAS_EXP_32BIT_SSF2=1`), `USR WAV` MUST live at **bit 24 (`$01008000..$0100801E`)** and every check on that path MUST use `btst #24,d0`, never `btst #15,d0`.

---

## 2. The `$50` (`'P'`) ROM Padding Bleed (`"PPPPPPPPPPPPPPPPPPPPPPPPPPP"`)
- **What happened:** When `--pad-to-max-rom` pads a multi-gigabyte ROM out to its boundary, `PCM_WAV_MAX` can exceed the embedded 28-byte `PCMWaveNames` table (`PCM_NAME_MAX`). Whenever a rolling wheel or HUD lookup multiplied an out-of-range wave index by `28`, it walked straight past `PCMWaveNames` into `$50` (`'P'`) filler bytes.
- **The Rule:** Always clamp ROM wave indices against **`PCM_NAME_MAX`** immediately before computing `index * 28` into `PCMWaveNames`, on both 16-bit and 32-bit paths.

---

## 3. Work RAM Overlap Inside `RAM_USR_WAV_BANK` (`$FF2000..$FF9FFF`)
- **What happened:** `RAM_USR_WAV_BANK` occupies `$FF2000..$FF9FFF` (`32 × 1,024` bytes). Earlier, `RAM_USR_WAV_COUNT..RAM_WAVSYN_LY1` had been placed at `$FF6180..$FF619E`\u2014smack inside **Slot 16** of `RAM_USR_WAV_BANK`. Staging or editing waves could overwrite `RAM_USR_WAV_COUNT` and `RAM_WAVSYN_SRC_L` with raw 8-bit PCM sample bytes (`$02..$FD`), spawning phantom `USR WAV` entries during wheel scrolling.
- **The Rule:** Keep `$FF2000..$FF9FFF` strictly dedicated to the 32 × 1,024B waveform buffers:
  - **Slots `0..30` (`$FF2000..$FF9BFF`):** User Copy-on-Edit `USR WAV` slots (31 slots max).
  - **Slot `31` (`$FF9C00..$FF9FFF`):** Non-destructive scratch buffer for `.WsrpExt` neighbor previews so `RAM_WAVSYN_UNDO1` (`$FFA400`) and `RAM_WAVSYN_UNDO2` (`$FFA800`) are never clobbered.
  - **`$FFAC00..$FFAC1E`:** All `WAVSYN` editor state variables (`RAM_USR_WAV_COUNT` through `RAM_WAVSYN_LY1`).

---

## 4. The `subq.l #1,d0` Upper-Word `$FFFF` Trap (`$FFFF8000`)
- **What happened:** In `ExpStepPcmWave32`, stepping backward (`<---`) from `WAV 00` (`d0.l = $00000000`) via `subq.l #1,d0` left `d0.l = $FFFFFFFF`. Loading `move.w RAM_USR_WAV_COUNT,d0` only overwrote the lower 16 bits, leaving the upper word `$FFFF` (`d0.l = $FFFF8000` instead of `$01008000`). On the very next `<---` press, `$FFFF8000 - 1 = $FFFF7FFF` missed `cmpi.l #$01007FFF,d0` and fell through to `clr.l d0` (`WAV 00`), trapping backward navigation in an endless `WAV 00 <-> USR WAV 00` loop.
- **The Rule:** On the 68000, `move.w` NEVER clears bits 16\u201331 of a data register. Always `clr.l d0` (or `moveq #0,d0`) before loading a 16-bit word that will be OR'd into a 32-bit tagged index.

---

## 5. Forgetting to Sync `RAM_WAVSYN_SRC_L` on Copy-on-Edit
- **What happened:** When editing a ROM wave in `WAV SYNTH ED`, `WavSynEnsureGhostUsr` cloned it into `USR WAV 00` and updated `RAM_PCM_WAV_L`, but left `RAM_WAVSYN_SRC_L` pointing at `0` (`WAV 00`). Unlocking and re-editing re-triggered `.WseguAllocNew`, cloning duplicate `USR WAV` slots every time, while `WavSynOffsetWave` computed `±5` neighbor thumbnails around `WAV 00` instead of `USR WAV 00`.
- **The Rule:** `WavSynEnsureGhostUsr` must always sync `RAM_WAVSYN_SRC_L` to the active `USR WAV` tag (`$010080xx` on `> 32 MiB`, `$000080xx` on `<= 32 MiB`), and `WavSynOffsetWave` (`> 32 MiB`) must delegate directly to `ExpOffsetWave32`.

---

## 6. `PlayScale` (`Start` Roll) Calling `LoadFMPatch0` in `[PCM]` Mode (`RAM_MODE == 2`)
- **What happened:** `PlayScale` unconditionally called `LoadFMPatch0(RAM_INST_IDX)` at startup. On `HAS_FM32_BANK=1` builds (`31.94 MiB` FM32 and `5.0 GiB`), when `[PCM]` mode (`RAM_MODE == 2`) had `USR WAV 00` (`RAM_INST_IDX = $8000`) selected, `FM32_ExpandRegD0` expanded `$8000` to `32,768` (bit 24 = 0) and mapped **SSF2 Slot 6 (`$A130FC`)** into `$00` ROM padding, corrupting YM2612 state and stalling the scale roll after 1 note.
- **The Rule:** When `HAS_FM32_BANK=1`, `PlayScale` MUST skip `LoadFMPatch0` whenever `RAM_MODE == 2` (`[PCM]`). Also, any future `Start` audition patterns (metal guitar pedal-point riffs, triplets, sweeps) should only call `LoadFMPatch0` when `RAM_MODE != 2`.

---

## 7. `vasm` 4 GiB Signed-32-Bit Limit & `verify_rom.py` Order on `5.0 GiB` Builds
- **What happened:** `vasmm68k_mot` tracks section offsets using signed 32-bit integers (`2 GiB` / `4 GiB` ceiling), and `verify_rom.py` validates the base 68k ROM header/checksum up to `$FFFEFFFF`.
- **The Rule:** For builds `> 4.00 GiB` (such as `5119.94 MiB`), the Python generator emits a `4.00 GiB` base `.asm` plus a `.feverdream.bin` sidecar. Run `vasmm68k_mot` and `python3 verify_rom.py` on the `4.00 GiB` base `.bin` **first**, and only concatenate `.feverdream.bin >> base.bin` afterward.

---

## 8. Python Patcher Discipline (`3.9+` Safety & Strict `1:1` Anchors)
- **What happened:** Short assembly anchors like `move.w RAM_INST_IDX,d0 / moveq #0,d1 / jsr LoadFMPatch0` appear in 5 different routines (`PlayScale`, `.MLegaFM`, `.ArpSingleFM`, `.LegaSingleFM`, `.TmaSingleFM`).
- **The Rule:**
  1. Never use triple-quoted strings (`'''` or `"""`) inside generator patch scripts\u2014always use explicit line-by-line string concatenation with `\n` so Python 3.9+ never trips on nested quotes or escapes.
  2. Always include the enclosing routine label (e.g., `PlayScale:`) in replacement anchors and assert `text.count(old) == 1` before replacing.
  3. Always split on `# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR` and `# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR` and assert `top` and `bottom` are byte-for-byte unchanged so the `v413` PDF/Book invariant can never drift.
