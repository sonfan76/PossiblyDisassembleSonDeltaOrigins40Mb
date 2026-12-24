# 12-Tone Torus ROM & Compendium \u2014 v431 Engineering Handoff

## 1. Current Active Baseline (`v431`)
* **Generator Script**: `generate_12_tone_torus-v431-cc0.py` (CC0 1.0 Public Domain)
* **ROM Assembly & Binary**: `12t431.asm` -> `12t431.bin` (`256 KB` / `262,144` bytes)
* **PDF Compendium**: `12_tone_torus_master_grimoire_5pp_clearkeys_140pp-v431.pdf` (`140` pages, byte-for-byte identical to `v413`/`v430` PDF baseline)
* **Japanese BOOTH Bundle**: `~/12t431_ja_grimoire_pack.zip` (`https://booth.pm`)
* **Build & Verify Commands (Devuan Linux)**:
  ```bash
  # Pure CC0 build
  python3 generate_12_tone_torus-v431-cc0.py --no-album --genesis-asm 12t431.asm && \
  /opt/BIN/vasmm68k_mot -Fbin -o 12t431.bin 12t431.asm && \
  python3 verify_rom.py 12t431.bin

  # Optional .wopn bank build (xg.wopn / gm.wopn)
  python3 generate_12_tone_torus-v431-cc0.py --wopn-bank xg.wopn --no-album --genesis-asm 12t431_wopn.asm && \
  /opt/BIN/vasmm68k_mot -Fbin -o 12t431_wopn.bin 12t431_wopn.asm && \
  python3 verify_rom.py 12t431_wopn.bin
  ```

---

## 2. What Changed in `v431` (Over `v430`)
`v431` adds continuous live-jam browsing and `Mode + Up/Down` multi-pattern jumping for **Scale Runs** on Settings Page 3 without breaking `PlayScale` or interfering with Pad 1 `Mode` whammy vibrato:

1. **New Work RAM Variable (`$FFAE04`)**:
   * `RAM_RUN_BROWSE equ $FFAE04` (word, initialized to `0` at boot in `EntryPoint` and on Page 3 `RESET ALL`).
   * **Modes**:
     * `0` = `DEFAULT      `: `SCALE RUN` wraps `0..17` (includes `17 = DISABLED(OFF)`), `Mode + Up/Down` moves menu cursor normally.
     * `1` = `SKIP ONLY    ` *(hidden RAM-only mode for ROM hackers / custom presets)*: skips `17 = DISABLED(OFF)` (`0..16` wrap), `Mode + Up/Down` disabled.
     * `2` = `SKIP + JMP 2 `: skips `DISABLED(OFF)` (`0..16`), `Mode + Up/Down` on `SCALE RUN` jumps `±2` patterns modulo `17`.
     * `3` = `SKIP + JMP 3 `: skips `DISABLED(OFF)` (`0..16`), `Mode + Up/Down` on `SCALE RUN` jumps `±3` patterns modulo `17`.
     * `4` = `SKIP + JMP 5 `: skips `DISABLED(OFF)` (`0..16`), `Mode + Up/Down` on `SCALE RUN` jumps `±5` patterns modulo `17`.
     * `5` = `SKIP + JMP 10`: skips `DISABLED(OFF)` (`0..16`), `Mode + Up/Down` on `SCALE RUN` jumps `±10` patterns modulo `17`.
     * `6` = `SKIP + RANDOM`: skips `DISABLED(OFF)` (`0..16`), `Mode + Up/Down` on `SCALE RUN` selects a guaranteed-different random pattern (`0..16`) using 16-bit LCG `RAM_RND_SEED`.
2. **New Settings Page 3 Menu Item (ID `58`)**:
   * `MenuPage3IDs` expanded from `21` to `22` items (`d4 = 22` in `.GmpP3`):
     `30,37,38,40,39,42,44,45,46,47,48,49,50,52,53,54,55,56,57,58,26,27`
   * Label (`SingleMenuLabels` ID `58`, exact 14 bytes): `'RUN BROWSE  : '` (renders at VDP Row 21, leaving Rows 22\u201323 open above `RESET ALL` on Row 24 and `EXIT MENU` on Row 25).
   * Visible menu cycles `0 -> 2 -> 3 -> 4 -> 5 -> 6 -> 0` (skipping hidden Mode `1`).
   * Pressing `Start` while hovering on ID `58` launches `PlayScale` preview (IDs `52..58`).
3. **Scoped Whammy Suppression on Page 3 `SCALE RUN` (`RAM_MENU_ROW == 13`)**:
   * In `.ChkModeWhammy`, when `RAM_MENU_OPEN != 0`, `RAM_MENU_PAGE == 2` (Page 3), and `RAM_MENU_ROW == 13` (ID `52`, `SCALE RUN`), holding Pad 1 `Mode` suppresses the deep LFO vibrato swell so `Mode + Up/Down` jumps patterns cleanly without pitch warble. Elsewhere in the menu or gameplay, `Mode` whammy works as normal.

---

## 3. Work RAM Map Tail (`$FFAE00..$FFFDFF`)

| Address | Symbol | Size | Purpose |
| :--- | :--- | :--- | :--- |
| `$FFAD72` | `RAM_RUN_PATTERN` | Word | Scale Run pattern (`0..16` active, `17 = DISABLED(OFF)`) |
| `$FFAD80..$FFADFF` | `RAM_RUN_BUF` | 128B | Pre-expanded Scale Run semitone buffer |
| `$FFAE00` | `RAM_RUN_CUR_OCT` | Word | Current active octave during `PlayScale` |
| `$FFAE02` | `RAM_MIDI_TORUS_ATLAS_KYBD_FIX` | Word | `1` = True root-relative MIDI C=0 (`+12`), `0` = Legacy (`+17`) |
| **`$FFAE04`** | **`RAM_RUN_BROWSE`** | **Word** | **`0=DEFAULT`, `1=SKIP(hid)`, `2..6=SKIP+JMP 2/3/5/10/RANDOM`** |
| `$FFAE06..$FFFDFF` | *(Free Work RAM)* | ~20.4 KB | Next free even word is **`$FFAE06`** (Stack starts at `$FFFE00`) |

---

## 4. Non-Negotiable Invariants & Patch Rules
1. **PDF/Book & CLI Parity Guards**: Never touch anything above `# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR` (`v413` PDF/Book baseline) or below `# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR` (`CLI/main`). Always verify `orig_pre` and `orig_post` byte-for-byte in patch scripts.
2. **`v155` Audio & Z80 Contiguity**: `Z80DriverBin` (`185` bytes, `$0000..$00B8`), `DACKickPCM`, `DACSnarePCM`, and `PCMWaveBank` (`$002000`) must stay contiguous below `$008000` (`RAM_PCM_TUNE_K`: `NTSC=206`, `PAL=208`).
3. **String Table Strides**:
   * `SingleMenuLabels`: **14 bytes** per entry.
   * `Val*Names` value tables: **13 bytes** per entry.
4. **68000 Assembly Hygiene**:
   * Always use `.w` branches (`bra.w`, `beq.w`, `bne.w`, `blt.w`, `bpl.w`, `blo.w`) so no `.s` displacement overflows.
   * Never place a global label inside an existing routine that uses `.local` labels (it resets vasm's local label scope).
   * Always place `even` after `dc.b` blocks and comment every new assembly line with a version tag (`; [RUN-v430a]` / `; [v432]`).
   * Keep Python patch scripts small and incremental, avoiding triple quotes inside generated assembly strings.
