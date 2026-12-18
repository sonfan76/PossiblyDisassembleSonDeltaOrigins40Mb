# 12-Tone Torus \u2014 AI Engineering Pitfalls & Hard Rules (`v417+`)

## 1. Python Patcher Rules (Zero Assertion Errors on First Try)
1. **Large File Truncation (`~1.2 MB` / `18,000+` Lines):**
   * When the user attaches `generate_12_tone_torus-vXXX-cc0.py`, the file context truncates after the first ~600 lines, cutting off the 68000 assembly routines near the bottom.
   * **NEVER guess or hallucinate exact anchor lines** (comments, spacing, or local labels) from memory in the truncated region\u2014that causes `AssertionError: Anchor mismatch (0)`.
   * **Rule:** Before writing any `make_vXXX.py` patcher targeting lines past line 600, either:
     * Inspect the exact lines first via a targeted read-only `sed -n '<start>,<end>p'` or `grep -n -C 5` command (for lines newly added in the current session whose exact strings are already in recent assistant messages, copy them verbatim), OR
     * Extract new modular assembly subsystems into a small external `.asm` include file (`include "fmsyn_usr.asm"`, `< 25 KB`) so the entire module fits un-truncated in a single upload.
2. **Every Line Inside `rom` Must Be a Valid Python String Literal:**
   * The assembly source inside `rom` is a list of double-quoted Python strings (`'        "label:  opcode  ops ; comment",\n'`).
   * **Pitfall (`v416f`):** Dropping a bare `.LocalLabel:` line without `'        "` outer quotes triggers `SyntaxError: invalid syntax` in Python before `vasm` ever runs.
   * **Pitfall (`v416l`):** Escaped single quotes (`\'`) inside Python string anchors must match the exact quoting style (`"..."` vs `'...'`) used in the target file.
3. **Strict Python 3.9 Compatibility & Paste-Box Length Limits:**
   * Target runtime is Python 3.9 on Devuan. Avoid Python 3.10+ syntax (`match`/`case`, `X | Y` union types).
   * Keep every code block under **~45\u201360 lines** (or split multi-step scripts into numbered parts) so pasting into `nedit` or terminal buffers never overflows.
4. **PDF/Book Invariance Guard (`v413` Baseline):**
   * Always split `code` on `# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR` and `# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR`, modify **only** `rom`, and assert `out.split(BEGIN_ROM, 1)[0] == top and out.split(END_ROM, 1)[1] == bottom`.

## 2. `vasm` 68000 Assembly & CPU Pitfalls
1. **Local Labels (`.Label`) Across `ifne` / `else` / `endc` (`vasm error 3007`):**
   * In `vasm` (`vasmm68k_mot`), conditional blocks (`ifne`/`else`/`endc`) reset or isolate `.LocalLabel` scope\u2014and any label defined *inside* `ifne` or `else` will be skipped when that branch is inactive, causing `error 3007: undefined symbol`.
   * **Rule:** Never jump across `ifne`/`else`/`endc` boundaries using `.LocalLabel`. Always place shared target labels **after** `endc` and use non-dot global labels (e.g., `Lfp1GotPtr:`) when branching out of conditional blocks.
   * Never emit a duplicate `endc` when replacing the header of an existing `ifne ... endc` block (`error 65: unexpected "endif" without "if"`).
2. **`addq` / `subq` Immediate Range (`1..8` Only \u2014 `vasm warning 2026`):**
   * 68000 `addq` and `subq` only accept immediates **`1..8`** (where `8` is encoded as `0`). Passing `#9` or `#10` triggers `warning 2026: operand value out of range`. Use `adda.w #9,a0` or `addi.w #9,d0` for offsets `> 8`.
3. **Signed vs. Unsigned Patch Index Comparisons (`$8000..$FFFF` Trap):**
   * `EXT_INST_MAX` reaches `32,255` (`$7DFF`), and user `USR` tags use **`$8000..$807F` (bit 15)**.
   * Any `tst.w`, `bmi.w`, `blt.w`, or `ble.w` on a patch index treats `$8000..$FFFF` as **negative**! Always use unsigned branches (`bcs`/`bls`/`bhi`/`bcc`) or explicit bit tests (`btst #15,d0`), and mask `andi.w #$007F,d1` before comparing a `USR` slot against `RAM_USR_COUNT` (`v416p` bug: unmasked `$8001` signed-compared `< RAM_USR_COUNT` as true, exposing all 128 uncreated `USR` slots).
4. **YM2612 Channel Index (`d4`) vs. Instrument Layer (`[GTR]`/`[PNO]`):**
   * Inside `LoadFMPatch0`, `d4` is the **hardware YM2612 channel (`0, 1, 2` for Voices 1\u20133)**, **NOT** the `[GTR]` (`0`) vs. `[PNO]` (`1`) instrument layer (`v416m` segfault: checking `cmpi.w #1,d4` overwrote Note 2's patch index with `0` and sent an untagged `$01000000` pointer out of bounds). Always expand/inspect `d0` directly (`FM32_ExpandRegD0` + `btst #15,d0`) across **both** `LoadFMPatch0` and `LoadFMPatch1`.

## 3. Genesis Hardware, SSF2 Mapper & UX Architecture Rules
1. **Zero Z80 Driver Modifications (`Z80=1807f3dfd530`):**
   * Never add or alter a single instruction in `Z80DriverBin` (`185B`). All custom FM/WAV features run 100% on the 68000 side, staging `1,024`-byte WAVs via Z80 RAM `$A00B00` + `$A00F0B=$FF`.
2. **SSF2 (`$A130F1`) & XTE (`$A130FE`) 32-Bit Addressing:**
   * Enabling `--ssf2-fm-bank` pads the ROM ceiling (`_end_addr`) to at least `0x005FFFFF` (`6.0 MiB`). Standard non-SSF2 builds stay `~256 KB` (`0x0003FFFF`).
   * **Dual-Tag User Slots (`$01008000..$0100807F`):** Always set **both** bit 24 (`$01000000`, 32-bit SSF2/FM32 path) and bit 15 (`$8000`, 16-bit WOPN/CC0 path) on `USR` indices, and never strip `$8000` when wrapping or stepping (`v416o` bug: `$01000000` without `$8000` bypassed `btst #15` and crashed Slot 6 page math).
   * Every `FMPatchBank` / `PatchNames` / `FM32_Resolve*` lookup path (audio playback, pan/LFO readers, main HUD, and Page 4 wheels) must check `btst #15` for `USR` slots before indexing ROM tables.
3. **Subscreen Input Isolation (`RAM_SUBSCREEN >= 2`):**
   * When inside a full-screen editor (`RAM_SUBSCREEN == 2` or `3`), intercept Pad 1 at `.ScaleInputStart` so MainLoop's `A`-button handlers (`.ChkARel` / `.ChkAHold`) do not cycle `[GTR]`/`[PNO]`/`[PCM]` or ROM instruments behind the user's back\u2014while explicitly forwarding `Start` to `PlayScale` so the user can audition scales live.
4. **CRAM Palette Highlighting Saves VRAM Tiles:**
   * Instead of duplicating `16×16` knob tiles in VRAM for focused vs. unfocused states, draw focused `16×16` knobs with **Palette 0 (`$0000`)** and unfocused `16×16` knobs with **Palette 3 (`$6000`)** (`v416j`).
5. **UX Rules Proven in `v416`\u2013`v417`:**
   * **Boot with `RAM_USR_COUNT = 0`:** Never pre-fill user banks with modulo-repeated ROM patches; materialize `USR` slots strictly via **Copy-on-Edit** when the user modifies a parameter.
   * **Two-Mode Editor Navigation:** Start in **Browse Mode (`Row 0`)** so `Up`/`Down` scrolls real instruments with turbo speeds (`A`/`Mode`); require deliberate lock-in (`A`/`Right`) to enter **Edit Mode**, and require **`B`** or **`RAM_FMSYN_EXIT_GUARD` (`2`)** extra edge taps past top/bottom to unlock\u2014retiring `IS_GHOST` when scrolling in Browse Mode so multiple instruments can be auditioned and edited in one session.
   * **Symmetric Wrapping:** Always verify forward (`LAST_ROM -> USR 000 -> INST 00`) **and** backward (`INST 00 -> USR LAST -> LAST_ROM`) wrapping with `EXT INST` both `OFF` and `ON`.

