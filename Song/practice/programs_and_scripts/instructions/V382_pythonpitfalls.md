# Concrete Python & 68000/Z80/VDP Pitfalls (`v271`\u2013`v382` Post-Mortem)

---

## Part A: Python Generator & Patcher Pitfalls

### 1. Single-Quoted String Escaping Inside Generated ASM Lines
* **What went wrong:** Emitting `'    dc.b 'INST 00: ...''` inside a Python single-quoted string (`'...'`) without escaping internal single quotes (`\'`) caused immediate `SyntaxError` on `py_compile`.
* **Rule:** Always wrap ASM source lines in single quotes (`'        "    move.w  d0,d1",\n'`) and escape any literal apostrophe inside ASM comments or `dc.b` strings as `\'`.

### 2. Multi-Line String Concatenation Missing Trailing `",\n`
* **What went wrong:** Writing two ASM instructions inside one Python string literal with a raw newline (`'        ".EgbRndCh: lea RAM_GM_CH_INST,a0\n        "    moveq #15,d2",\n'`) caused `SyntaxError: EOL while scanning string literal`.
* **Rule:** Every ASM line inside `asm = [...]` MUST be its own complete quoted Python string ending with `",\n`.

### 3. Guessing Inline Comments or Whitespace in `rep(code, old, new)`
* **What went wrong:** Writing `code.replace(...)` with guessed comments (e.g. omitting `; [INST-v359]`) or wrong indentation (4 spaces vs 8 spaces) caused `AssertionError: Expected 1 matches, got 0`.
* **Rule:** Always inspect the exact lines in the uploaded `.py` source before writing an anchor, and always route replacements through `rep(t, old, new, n=1)` with `assert t.count(old) == n`.

### 4. Fixed-Width Stride Drift in Python String Builders
* **What went wrong:**
  * `'INST 39: HARPSICHORD III '` was 25 bytes instead of 24, shifting every `.wopn` and `.tfi` name in `PatchNames` by +1 byte (`YINST 167:`).
  * `' LINK SOURCE : '` was 15 bytes instead of 14, shifting `EXP PORT LINK:` and `GM BANK` by +1 byte so `:` appeared before `GM BANK` (`: GM BANK`) and shifted the secret `[ ]` mandolin box 1 column left.
* **Rule:** Enforce exact fixed widths in Python using `[:N].ljust(N)` and assert `len(label) == 14` on every `SingleMenuLabels` entry and `len(val) == 13` on every `.ValJumpTable` entry.

### 5. Cross-File Deduplication Shrinking 128-Patch GM Banks Below 115
* **What went wrong:** When loading multiple `.wopn` GM banks (`gm.wopn`, `gm-old.wopn`), deduplicating identical patches across files dropped the second bank below 115 patches, causing it to dump into loose `512+` patches instead of registering as a `GM BANK` on Page 2.
* **Rule:** Deduplicate within each `.wopn` bank (or skip empty/silent slots in multi-bank `xg.wopn` where `inst[34] & 0x01` or carrier `AR == 0` / `TL >= $58`), and gate `GM BANK` registration on `115 <= len(uniq_src) <= 140`.

### 6. Over-Large Single-Turn Outputs Truncating Mid-Script
* **What went wrong:** Emitting >120 lines in a single code block risks truncation or copy-paste errors in terminals.
* **Rule:** Keep `make_vNNN.py` scripts under ~80 lines (one logical change per version), or split into 2 clean boxes if larger.

---

## Part B: Motorola 68000, Z80 & VDP Assembly Pitfalls

### 7. Odd-Address `dc.b` Tables Causing 68000 Address Error (`AERR`)
* **What went wrong:** Odd-length `dc.b` strings (`ArticNames`, `ArpSpdNames`, `SingleMenuLabels`) placed subsequent `.w` tables (`ArpSpeedTable`, `HarmStepTable`, `ScaleColors`) at odd ROM addresses (`$0000DCE3`), crashing `move.w (a0,d0.w)` with a 68000 Address Error (`DFFFFE` freeze).
* **Rule:** Always put `even` after every `dc.b` block before any `dc.w`, `dc.l`, or executable label.

### 8. 16-Bit `adda.w` / `bra.w` / `bsr.w` Overflow Past 32 KB / 64 KB
* **What went wrong:**
  * `mulu.w #26,d0` + `adda.w d0,a0` wrapped around at 64 KB (`> 2,520` `.tfi` patches), loading garbage FM registers.
  * `bsr.w` / `bra.w` has a signed 16-bit range (`±32 KB`), which fails once `PCMWaveBank` (`cnop 0,$8000`) or `.tfi` banks push routines more than 32 KB apart.
* **Rule:** Always use `adda.l d0,a0` for table lookups (`FMPatchBank`, `PatchNames`) and `jsr` / `jmp` for cross-section calls.

### 9. Immediate Constants as `cmpi.w` Destination Operands
* **What went wrong:** `cmpi.w #512,EXT_INST_MAX` (where `EXT_INST_MAX` is an `equ`) failed to jump `255 -> 512` cleanly.
* **Rule:** Always load `equ` constants into a register (`move.w #EXT_INST_MAX,d0` -> `cmpi.w #512,d0`) before comparing.

### 10. `vasm` `.local` Label Scope Collisions
* **What went wrong:** Defining a new global label (like `DrawInstFooter:`) between a routine and its `.local` branch target (`.Ip4Close`) broke `vasm` assembly with undefined local symbol errors.
* **Rule:** Never branch to `.local` labels across a global label; use self-contained subroutines or global labels.

### 11. Z80 24-Bit Bank Bit-Shifting Above 1 MB (`$100000`)
* **What went wrong:** `InitZ80Driver` and `SendDrumToZ80` shifted `addr >> 15` (`d1`) and did `lsr.w #1,d1` for `$A00F0B`/`$A00F09`, which shifted `A20` into `A19` once `PCMWaveBank` crossed `$100000` (1 MB), corrupting `Fairlight Choir` (`WAV 00`) and 808 Drums.
* **Rule:** Always extract `A23..A16` via `swap d1` -> `$A00F0B` (`$0F09` for drums) and `A15` via `btst #15,d0` -> bit 7 (`$80`) of `$A00F0A` (`$0F08` for drums) to match `Z80DriverBin`'s `RLCA` + `RRCA` loop.

### 12. VDP Plane A Priority-1 Occlusion & `PrintMenuStr` Sentinels
* **What went wrong:**
  * Passing `d3 = $8000` to `PrintMenuStr` triggered `.PrintMenuDim` (which only maps the 14 letters of `EXT INST : N/A (CC0)`), turning `RESET ALL` / `EXIT MENU` into garbled grey `ESET A / EXIT EN`.
  * Plane A `Row 24` and `Row 25` draw HUD text with `priority = 1` (`$8000`), occluding Plane B `$8000` tiles unless Plane A `Cols 4..35` on Rows 24\u201325 are cleared while Page 4 (`INST`) is open.
* **Rule:** Keep `$0001` as `PrintMenuStr`'s dimmed sentinel, reserve `$8000` (Pal 0: Crisp White on Deep Navy) for active Page 4 tabs/buttons, and keep Row 1 at exact 32 tiles (`Cols 4..35`) so the right `|` border sits at `Col 35` clear of the Tails sprite (`Cols 33..34`).
