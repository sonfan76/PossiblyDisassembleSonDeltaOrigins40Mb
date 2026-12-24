# 12-Tone Torus ROM & Compendium \u2014 v431 Pitfalls & Guardrails

## 1. Python Patcher Rules (Learned in v429\u2013v431)
* **Keep Patchers Small & Incremental (~30\u201350 lines max per script)**: Never emit giant 200+ line monolithic patch scripts in one pass. Split multi-step changes into 2\u20133 tiny sequential scripts (`v431_1.py` -> `v431_2.py` -> `v431_3.py`) and assemble/verify after each step.
* **Never Guess Anchors**: Always inspect the exact verbatim lines in the target `.py` file before writing `sub1()` / `rep_once()` anchors (`assert s.count(old) == 1`).
* **Never Obliterate Existing Comments**: Preserve all prior archival notes and inline `; [TAG]` comments. When modifying an existing instruction or `dc.b` line, keep the prior version above it as `; ARCHIVAL NOTE (vXXX): ...`.
* **No Triple Quotes Inside Generated 68k Code**: Use single-line double-quoted strings (`'        "    move.w  d0,d1 ; comment ; [TAG]",\n'`) and always run `compile(out, DST, "exec")` before writing `DST`.
* **Always Guard PDF/Book & CLI Parity**: Split on `# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR` (`B_MK`) and `# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR` (`E_MK`), and assert `orig_pre` and `orig_post` are byte-for-byte identical before saving.

---

## 2. 68000 Assembly & vasm Rules
* **Always Use `.w` Branches**: Use `bra.w`, `beq.w`, `bne.w`, `blt.w`, `bge.w`, `bpl.w`, `blo.w`. Never rely on default short branches inside large routines (`HandleSettingsInput`, `DrawSettingsOverlay`, `UpdateLiveScaleSynth`, `PlayScale`), as adding 20 lines can push a branch over 127 bytes.
* **No Global Labels Inside `.local` Routines**: Never insert a global label (`MyLabel:`) inside a routine that uses `.local` labels (`.Done:`, `.Loop:`)\u2014`vasm` resets the local label namespace at every global label and will fail to resolve later `.local` targets.
* **Word Alignment (`even`)**: Always place `even` immediately after any `dc.b` table (`ValRunBrowseNames`, `RunBrowseJumpTbl`, etc.) before executable instructions or word/long data.
* **16-Bit Signed vs. Unsigned Comparison**: For unsigned bounds checks (like `0..6` or `0..16`), use `blo.w` / `bhs.w` (or check `< 0` with `bmi.w` / `bpl.w` first before `cmpi.w` + `blt.w`). Never use signed `blt.w` on values `>= $8000` (`32,768`).
* **Comment Every New Assembly Line**: Every added instruction, directive, and label must have an inline explanation + version tag (`; [RUN-v430a]`).

---

## 3. UI, String Stride, & Input Traps
* **Exact String Strides**:
  * `SingleMenuLabels` entries: **14 bytes** (`'LABEL NAME  : '`).
  * `Val*Names` value entries: **13 bytes** (`'VALUE NAME   '`).
  * Off-by-one byte lengths corrupt every subsequent menu label or value display.
* **Page 3 Row Budget (`MenuPage3IDs`)**:
  * Page 3 currently holds **22 items** (`Rows 2..21`), leaving `Rows 22..23` blank above `RESET ALL` (`Row 24`) and `EXIT MENU` (`Row 25`). At most **2 more items** (`24` max) could ever fit on Page 3 before colliding with `RESET ALL`.
* **Pad 1 `Mode` Button Side Effects (`.ChkModeWhammy`)**:
  * Holding Pad 1 `Mode` (`bit 3` of `RAM_PAD1_6CUR+1`) normally engages deep YM2612 LFO whammy vibrato (`$22=$0E`, `$B4..$B6=$CE`) in `UpdateLiveScaleSynth`.
  * Any new `Mode + D-Pad` shortcut on a specific menu row **must** also add a matching row/page guard in `.ChkModeWhammy` (like the `RAM_MENU_PAGE == 2` + `RAM_MENU_ROW == 13` check in `v431`) so holding `Mode` doesn't warble active notes while navigating.
* **Menu Row Index Coupling**:
  * Because `.ChkModeWhammy` checks `cmpi.w #13,RAM_MENU_ROW` for `SCALE RUN` (ID `52`), if items are ever inserted *before* ID `52` in `MenuPage3IDs`, update that row index (`13`) to match!

---

## 4. Audio & Memory Invariants
* **Work RAM Allocation**: Next free even word is **`$FFAE06`** (immediately after `RAM_RUN_BROWSE equ $FFAE04`). Explicitly initialize all new Work RAM variables in `EntryPoint` (cold boot only clears `$FF0000..$FF07FF`) and in `.HsiResetAll`.
* **Z80 Driver & PCM Bank Pinning**: `Z80DriverBin` (`185` bytes, `$0000..$00B8`), `DACKickPCM`, `DACSnarePCM`, and `PCMWaveBank` (`$002000`) must stay contiguous below `$008000` (`v155` audio baseline).
