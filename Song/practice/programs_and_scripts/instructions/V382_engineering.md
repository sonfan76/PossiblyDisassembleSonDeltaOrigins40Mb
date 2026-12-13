# AI Engineering Workflow & Coding Rules (`12-Tone Torus & M68K ROM`)

Follow these rules strictly on every turn. Every rule below exists because violating it previously wasted hours of debugging.

---

## 1. Patch Architecture & File Discipline
* **NEVER rewrite the whole generator (`generate_12_tone_torus-vNNN-cc0.py`):**
  * The generator is ~1,600+ lines. Always generate `v(NNN+1)` by writing a small, self-contained **`make_v(NNN+1).py`** script that reads `generate_12_tone_torus-vNNN-cc0.py`, applies exact string replacements, verifies invariants, writes the new file, and runs `py_compile.compile(DST_PY, doraise=True)`.
* **Keep patchers compact and single-purpose:**
  * Implement **one logical feature or bugfix per `make_vNNN.py`**.
  * Keep `make_vNNN.py` short (ideally < 80 lines) so it never gets truncated or exceeds output limits. If a feature is large, split `make_vNNN.py` into two clean copy-paste blocks or put Python helpers into a separate imported module.
* **Verify every anchor with `assert t.count(old) == n`:**
  * Never assume an inline comment or whitespace matches from memory\u2014always read the exact lines from the uploaded `.py` source before writing `rep(t, old, new, n)`.
  * Never emit unclosed quotes or raw newlines inside generated 68000 assembly list strings (`"    move.w d0,d1",\n`).

---

## 2. Motorola 68000 & vasm Assembly Rules
* **Strict Word Alignment (`even`):**
  * On the 68000, any word (`.w`) or longword (`.l`) read/write (`move.w`, `move.l`, `jsr`, `dc.w`, `dc.l`) at an **odd** ROM or RAM address triggers a fatal **Address Error (`AERR`)** exception.
  * Always place `even` after any `dc.b` table (including odd-length strings or lookup tables) before any `.w`/`.l` data or label.
  * Keep all Work RAM variables (`$FF0000..$FF02FF`) word-sized (`2` bytes) on even addresses so the next free slot is always word-aligned.
* **32-Bit Addressing Above 32 KB / 64 KB:**
  * `PCMWaveBank` (8 KB) and `.tfi` patch banks (`26` bytes × up to `32,256` patches = up to `838 KB`) push code/data past 32 KB and 64 KB.
  * Use **`jsr` / `jmp`** (32-bit absolute) instead of `bsr.w` / `bra.w` when calling subroutines across `PCMWaveBank` or `FMPatchBank`.
  * Use **`mulu.w #stride,d0` followed by `adda.l d0,a0`** (32-bit `adda.l`, NEVER `adda.w`) when indexing `FMPatchBank` (`* 26`) or `PatchNames` (`* 28`).
* **Never Use Immediate Constants as Destination Operands:**
  * `cmpi.w #512,EXT_INST_MAX` is invalid/broken in `vasm` when `EXT_INST_MAX` is an `equ` constant\u2014always load the `equ` into a data register (`move.w #EXT_INST_MAX,d0`) first.
* **Respect `vasm` `.local` Label Scoping:**
  * A `.local` label (`.Loop`) is scoped to the nearest global label (`RoutineName:`) above it. Never branch across a global label into another routine's `.local` label.
* **Preserve Caller Registers:**
  * Explicitly save/restore working registers (`movem.l ...,-(sp)` / `movem.l (sp)+,...`) inside subroutines called from loops, and verify stack offsets (`2(sp)`, `4(sp)`, etc.) carefully when pushing words vs. longwords.

---

## 3. VDP, Tilemap & String Stride Precision
* **Count Exact Byte Lengths on Fixed-Stride Tables:**
  * `SingleMenuLabels` entries MUST be **exact 14 bytes** (`mulu.w #14,d0`). One extra or missing space shifts every subsequent label in the menu (e.g., turning `'GM BANK'` into `': GM BANK'` and shifting the secret `[ ]` mandolin box off-center).
  * `.ValJumpTable` string tables MUST be **exact 13 bytes** (`mulu.w #13,d0`).
  * `PatchNames` and `PCMWaveNames` MUST be **exact 28 bytes** (`27` visible chars + 1 pad space, `mulu.w #28,d0`).
* **Respect VDP Plane Priority & CRAM Palettes:**
  * Plane A bottom HUD rows (`Row 24`, `Row 25`) use `priority = 1` (`$8000`). If Plane B draws `priority = 1` tiles (`$8000`) over those rows without clearing Plane A first, Plane A occludes Plane B.
  * `PrintMenuStr` treats `d3 == $0001` as the dimmed-grey `N/A` sentinel (14-glyph subset). Never use `$8000` as a sentinel, because `$8000` is Palette 0 (Crisp White on Deep Navy).
  * Always verify total tile count per Settings box row (`Cols 4..35` = **32 tiles** from left `$A06B` to right `$A06C`) so the right `|` border aligns flush and never collides with the Tails sprite (`Cols 33..34`).

---

## 4. Hardware & Scope Discipline
* **Do Not Touch `Z80DriverBin` (`$0000..$00B8`) or `v155` Audio Math:**
  * `Z80DriverBin` is cycle-counted. Leave its 185 bytes untouched.
  * Keep `cnop 0,$8000` before `PCMWaveBank` whenever `.tfi` patches are compiled in, and keep 24-bit bank-bit packing (`swap` + `btst #15`) in `InitZ80Driver` and `SendDrumToZ80`.
* **Only Build Features That Can Be Tested Right Now:**
  * Do not add speculative importers or unused code paths until test files exist in `~/test3/testmore/patches/`.
* **Keep Responses Concise & Actionable:**
  * Explain root causes briefly in plain terms, give exact copy-pasteable commands, and verify invariants (`v271` PDF parity + `v155` audio parity + `py_compile`) before finishing.
