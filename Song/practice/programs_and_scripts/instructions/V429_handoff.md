# SEGA GENESIS / MEGA DRIVE ROM GENERATOR (`12_tone_torus`) \u2014 AI & DEVELOPER HANDOFF MANUAL

> **Current Verified Baseline:** `generate_12_tone_torus-v429-cc0.py` (`12_tone_torus_v429.bin`)
> **Target Toolchain:** Devuan Linux + Python 3 + `/opt/BIN/vasmm68k_mot` + `verify_rom.py` + BlastEm
> **Mandatory Directive:** Read and obey every rule in this handoff before writing a single line of Python or 68000 assembly. Do not guess anchors, do not overload existing RAM variables, do not modify `MainLoop` or unrelated audio engines, and build/test in small incremental sub-versions (`v429a`, `v429b`, ...).

---

## 1. Current Baseline State (`v429`)

`generate_12_tone_torus-v429-cc0.py` is tested and working cleanly across 16-bit and 32-bit FM/PCM builds (`HAS_FM32_BANK`, `HAS_EXP_32BIT_SSF2`, `HAS_XTE_EXPERIMENTAL`, `HAS_FEVERDREAM_2TB`):

* **Settings Page 3 Rows 15\u201320 (`IDs 52..57`):**
  * **ID 52 (`SCALE RUN   : `):** `RAM_RUN_PATTERN` (`$FFAD72`, `0..17` \u2014 17 melodic/arpeggio/shred patterns + `17=DISABLED(OFF)`).
  * **ID 53 (`RUN SPEED   : `):** `RAM_RUN_SPEED` (`$FFAD74`, `0..11` \u2014 `NORMAL (11F)` through `MAX (60HZ)`, including fractional `40HZ`/`45HZ` and `X-SLOW (28F)`..`RELAXED (13F)`).
  * **ID 54 (`RUN OCTAVES : `):** `RAM_RUN_OCTAVES` (`$FFAD76`, `0..5` \u2014 `1 OCT (+1)`, `2 OCT (+2)`, `3 OCT (+3)`, `1 OCT (-1)`, `2 OCT (-2)`, `3 OCT (-3)`).
  * **ID 55 (`RUN LOOP    : `):** `RAM_RUN_LOOP` (`$FFAD78`, `0..1` \u2014 `ONCE (1X)`, `LOOP (REPEAT)`).
  * **ID 56 (`RUN GATE    : `):** `RAM_RUN_GATE` (`$FFAD7A`, `0..1` \u2014 `LEGATO (100%)`, `STACCATO(75%)`).
  * **ID 57 (`RUN START   : `):** `RAM_RUN_START` (`$FFAD70`, `0..19` \u2014 `DEFAULT(OCT4)`, `FOLLOW (LOCK)`, `FOLLOW (LIVE)`, `SLOT -1..-3 OCT`, `SLOT +1..+3 OCT`, `FIXED OCT 0..7`, `RANDOM OCT`, `OCT WALK +/-1`, `CHAOS STEP`).
* **Mid-Run Live Controls & Work RAM Toggles:**
  * `RAM_RUN_MENU_KEEP` (`$FFAD7C`, default `1`): Pressing `Mode + Start` (`F + Enter` in BlastEm) opens or closes the Settings overlay live in both directions (`Torus <-> Menu`) without stopping the run (`0` = legacy `v428e` abort).
  * `RAM_RUN_JAM_ON` (`$FFAD7E`, default `1`): Enables live play-along on top of an active Scale Run (`StepSoundEngines` ticks every VBlank, ducking Ch 0 while live Joypad/MIDI notes are held and restoring the run's FM patch upon release), plus mid-run Pad 1 D-Pad scale/menu navigation, Pad 1 `A` slot/instrument cycling (`CONTROL` mode), and Pad 1 `B` root key transposition (`0` = legacy `v428f` mute-while-running).
  * Direct Page 3 Preview: Pressing `Start` (`Enter`) while hovering on `IDs 52..57` auditions the run immediately inside Page 3.

---

## 2. Non-Negotiable Engineering & Patching Rules

1. **Incremental Sub-Versions (`v429a`, `v429b`, ...):**
   * Never combine multiple features or large rewrites into a single patch script.
   * Split features into small, isolated steps (e.g., **Step 1:** RAM equates, boot defaults, Settings UI; **Step 2:** Core 68k audio/gameplay routine).
   * Compile with `vasmm68k_mot`, run `verify_rom.py`, and verify in BlastEm after **every** step before proceeding.
   * Promote to the next integer version (`v430`) only after all sub-versions are verified.
2. **Strict Isolation ("Do Not Touch What We Are Not Editing"):**
   * **NEVER** edit `MainLoop`, `StepSoundEngines`, `ReadJoypad`, `YMWrite0`/`YMWrite1`, `Z80DriverBin`, `[DUAL]`/`[POLY]`/`[HARM]`/`[TRIPL]`, or Master/Slave Link code unless the user explicitly asks to modify those systems.
   * Keep new logic strictly inside self-contained subroutines. Preserve registers (`movem.l ...,-(sp)`) around every `jsr` to `DrawScreen`, `HandleSettingsInput`, or `StepSoundEngines`.
3. **Reversible Feature Flags in Work RAM:**
   * Gate every new behavioral change behind an explicit 16-bit Work RAM flag (initialized to its new default `1` at boot in `EntryPoint`) so poking `0` in BlastEm immediately reverts to the exact prior behavior.
4. **Never Overload Existing State Variables:**
   * Never reuse `RAM_LEAD_PC`, `RAM_VBL_CNT`, or `RAM_ACTIVE_MASK` to track new UI/loop states (`RAM_LEAD_PC` toggles between `0..11` and `$FFFF` during `[DUAL]` and MIDI play; overloading it causes stray `rts` crashes and stuck notes). Always allocate a dedicated, even-aligned Work RAM word in free space (`$FFAE02..$FFFDFF`).

---

## 3. Python Patcher Rules (`make_vXXX.py`)

1. **Standalone Python Scripts Only:**
   * Always provide a complete, standalone Python patcher (`make_v430a.py`) that reads `SRC_FILE` (`utf-8`) and writes `DST_FILE` (`utf-8`). Never output shell one-liners.
   * If a script is long, split it cleanly into two `cat << 'EOF'` blocks (create + append) so generation never truncates.
2. **Exact `rep_once()` Anchor Matching (`assert count == 1`):**
   * Route every single replacement through:
     ```python
     def rep_once(text, old, new, label):
         cnt = text.count(old)
         assert cnt == 1, "Anchor mismatch [%s]: expected 1, got %d" % (label, cnt)
         return text.replace(old, new, 1)
     ```
   * Copy exact verbatim lines (including whitespace and comments) from the user's current `generate_12_tone_torus-vXXX-cc0.py` file. Never guess line text.
3. **Mandatory Section Boundary & Parity Checks:**
   * Split `src` on:
     ```python
     BEGIN_MARK = "# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR"
     END_MARK = "# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR"
     ```
   * Edit **only** `rom_sec`, and assert byte-for-byte parity before writing `DST_FILE`:
     ```python
     out = pre_rom + BEGIN_MARK + rom_sec + END_MARK + post_rom
     assert out.split(BEGIN_MARK, 1)[0] == orig_pre, "v413 PDF/Book parity check failed"
     assert out.split(END_MARK, 1)[1] == orig_post, "CLI/Main parity check failed"
     ```

---

## 4. `vasmm68k_mot` 68000 Assembler Pitfalls

1. **Use `.w` Branches by Default:**
   * `.s` branches (`bra.s`, `beq.s`, `bne.s`, `bmi.s`, `bpl.s`, `blt.s`, `bge.s`, `blo.s`) have a strict `[-128, +127]` byte range and frequently fail with `error 2029: branch destination out of range`. Default to **`.w`** for any branch spanning more than ~10 instructions.
2. **Never Put Global Labels Inside Existing Routines:**
   * In `vasm` Motorola syntax, any non-dotted label (`MySub:`) starts a new local-label scope and breaks `.local` label lookups above/below it (`error 3007: undefined symbol`). Place new global subroutines outside existing routines and use `.dotted` labels inside them.
3. **Always `even`-Align After `dc.b` Blocks:**
   * Odd-length `dc.b` tables misalign following code/word tables and trigger 68000 Address Error crashes (`IntReturn`). Always emit `"    even"` after `dc.b` tables.
4. **32-Bit Offsets & Unsigned Comparisons (`>= 32,768`):**
   * Always use `adda.l` (never `adda.w`) for table indexing (`ScaleTable`, `FMPatchBank`, `PatchNames`, `PCMWaveNames`).
   * Use unsigned branches (`bls.w`, `blo.w`, `bcc.w`, `bcs.w`) when comparing patch/wave indices that can reach `32,768+` (`$8000+`), and guard `[PCM]` (`cmpi.w #2,RAM_MODE`) before calling `LoadFMPatch0`.

---

## 5. Verified Work RAM Map (`v429`)

| Address Range | Owner / Contents | Notes |
| :--- | :--- | :--- |
| `$FF0000..$FF02FF` | Core synth, MIDI, Link FIFOs, Atlas, FM32/PCM32 state | Packed; do not insert here |
| `$FF0300..$FF1E0F` | `RAM_USR_PATCH_BANK` (128 × 54B) + FM Synth Editor state | Reserved |
| `$FF2000..$FFA37F` | `RAM_USR_WAV_BANK` (32 × 1,024B; slot 31 scratch) + `RAM_USR_WAV_NAMES` | Reserved |
| `$FFA400..$FFAC1F` | `RAM_WAVSYN_UNDO1` (`$FFA400`), `UNDO2` (`$FFA800`), WAV Editor state | Reserved |
| `$FFAC20..$FFAD5B` | Scale Detector state & `RAM_DETECT_KEY_CACHE` | Reserved |
| `$FFAD5C..$FFAD71` | Gen 2 Port 1 MIDI Relay (`RAM_SLV_P1_BUF` = `$FFAD62..$FFAD71`) | **Ends at `$FFAD71`** |
| `$FFAD70..$FFAD7F` | `RAM_RUN_START` (`$70`), `PATTERN` (`$72`), `SPEED` (`$74`), `OCTAVES` (`$76`), `LOOP` (`$78`), `GATE` (`$7A`), `MENU_KEEP` (`$7C`), `JAM_ON` (`$7E`) | Even-aligned words |
| `$FFAD80..$FFADFF` | `RAM_RUN_BUF` (128B expanded Scale Run semitones) | **Ends at `$FFADFF`** |
| `$FFAE00..$FFAE01` | `RAM_RUN_CUR_OCT` (active Scale Run base octave `0..7`) | Even-aligned word |
| **`$FFAE02..$FFFDFF`** | **FREE WORK RAM (~20 KB)** (Stack grows down from `$00FFFE00`) | **Allocate all new variables here (even addresses only)** |

---

## 6. Settings UI Strides & Hardware Invariants

* **String Strides (Count Every Character!):**
  * `SingleMenuLabels`: **14 bytes** (`'LABEL NAME  : '`).
  * Settings value tables (`Val*Names`): **13 bytes** (`'VALUE NAME   '`).
  * `PatchNames` / `PCMWaveNames`: **28 bytes** (HUD prints 24 chars).
* **Menu Pages:** Update `moveq #N,d4` in `GetMenuPageTable` when adding an ID to `MenuPage1IDs`/`2`/`3`, and reset new variables in `.HsiResetAll`.
* **YM2612 & Z80 Invariants:**
  * FM channels: Bank 0 `Ch 0..2` (`$00..$02`), Bank 1 `Ch 3..4` (`$04..$05`), Bank 1 `Ch 5` = PCM DAC (`$2B = $80`).
  * **Never** alter `Z80DriverBin` (`$0000..$00B8`), and keep `DACKickPCM`, `DACSnarePCM`, and `PCMWaveBank` contiguous under `$008000`.

---

## 7. Standard Devuan Build & Verification Commands

```bash
python3 make_vXXX.py
python3 generate_12_tone_torus-vXXX-cc0.py --no-album --genesis-asm 12_tone_torus_vXXX.asm
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_vXXX.bin 12_tone_torus_vXXX.asm
python3 verify_rom.py 12_tone_torus_vXXX.bin
