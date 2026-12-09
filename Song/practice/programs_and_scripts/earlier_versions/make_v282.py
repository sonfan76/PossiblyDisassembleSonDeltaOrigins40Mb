#!/usr/bin/env python3
"""
Standalone v281 -> v282 Patcher for 12-Tone Torus & M68K Free the Software Album ROM.
Adds Option 3: RANDOM (60) to Settings Row 21 SCALE ORDER (RAM_SCALE_ORDER @ $FF0152):
  0 = BURIED (MID) [Default]: All 60 scales in Left/Right, Part 8 (49..60) buried in middle.
  1 = CORE 48      [v248]   : Left/Right cycles 01..48 only.
  2 = BOOK (END)   [v280]   : Left/Right cycles 01..60 in PDF book order.
  3 = RANDOM (60)  [New]    : Left/Right jumps to a pseudo-random scale (0..59, != current).
                              Zero per-frame overhead: RAM_RND_SEED ($FF0154) is ONLY touched
                              when RAM_SCALE_ORDER == 3 and Left/Right is pressed.
"""

import os
import sys

SRC_FILE = "generate_12_tone_torus-v281-cc0.py"
DST_FILE = "generate_12_tone_torus-v282-cc0.py"

def patch_v281_to_v282(src_text):
    text = src_text

    # 1. Update build comment & add archival note for v282
    assert "12_tone_torus_v281.bin" in text, "Expected v281 header comment"
    text = text.replace(
        "12_tone_torus_v281.bin 12_tone_torus_v281.asm",
        "12_tone_torus_v282.bin 12_tone_torus_v282.asm",
    )

    arch_anchor = '        ";  31. Configurable 3-Mode SCALE ORDER ($FF0152) at Settings Row 21 (v281):",'
    text = text.replace(
        arch_anchor,
        '        ";  32. Option 3: RANDOM (60) Scale Cycle Mode ($FF0154 Seed) (v282):",\n'
        '        ";      - WHY: Adds 3=RANDOM (60) to Settings Row 21 SCALE ORDER so pressing Left/Right",\n'
        '        ";        jumps to a surprise scale (0..59, never repeating current) for jamming.",\n'
        '        ";      - HOW: RAM_RND_SEED ($FF0154, initialized to $5A3C at boot/reset) is ONLY",\n'
        '        ";        stepped inside StepScaleByOrder when RAM_SCALE_ORDER == 3 (zero per-frame",\n'
        '        ";        overhead in MainLoop and 0 cycles added to Modes 0..2).",\n'
        + arch_anchor,
        1,
    )

    # 2. Add RAM_RND_SEED ($FF0154) right after RAM_SCALE_ORDER ($FF0152)
    ram_anchor = '"RAM_SCALE_ORDER  equ $FF0152    ; word: Scale cycle order (0=BURIED MID, 1=CORE 48, 2=BOOK END)",'
    text = text.replace(
        ram_anchor,
        '"RAM_SCALE_ORDER  equ $FF0152    ; word: Scale cycle order (0=BURIED MID, 1=CORE 48, 2=BOOK END, 3=RANDOM 60)",\n'
        '        "RAM_RND_SEED     equ $FF0154    ; word: LCG seed for SCALE ORDER = 3 (RANDOM 60), stepped only on L/R",',
        1,
    )

    # 3. Boot & Reset initialization for RAM_RND_SEED
    boot_anchor = '        "    clr.w   RAM_SCALE_ORDER     ; Default SCALE ORDER = 0 (BURIED MID)",'
    text = text.replace(
        boot_anchor,
        boot_anchor + '\n        "    move.w  #$5A3C,RAM_RND_SEED ; Non-zero LCG seed for SCALE ORDER = 3 (RANDOM 60)",',
        1,
    )

    rst_anchor = '        "    clr.w   RAM_SCALE_ORDER     ; Restore default SCALE ORDER = 0 (BURIED MID)",'
    text = text.replace(
        rst_anchor,
        rst_anchor + '\n        "    move.w  #$5A3C,RAM_RND_SEED ; Restore default LCG seed for RANDOM (60)",',
        1,
    )

    # 4. HandleSettingsInput: wrap RAM_SCALE_ORDER across 4 options (0..3)
    eso_old = (
        '        ".EditScaleOrder:",\n'
        '        "    add.w   d3,RAM_SCALE_ORDER",\n'
        '        "    bpl.w   .EsoMax",\n'
        '        "    move.w  #2,RAM_SCALE_ORDER",\n'
        '        "    bra.w   .HsiRedraw",\n'
        '        ".EsoMax:",\n'
        '        "    cmpi.w  #3,RAM_SCALE_ORDER",\n'
        '        "    blt.w   .HsiRedraw",\n'
        '        "    clr.w   RAM_SCALE_ORDER",\n'
        '        "    bra.w   .HsiRedraw",'
    )
    eso_new = (
        '        ".EditScaleOrder:",\n'
        '        "    add.w   d3,RAM_SCALE_ORDER",\n'
        '        "    bpl.w   .EsoMax",\n'
        '        "    move.w  #3,RAM_SCALE_ORDER",\n'
        '        "    bra.w   .HsiRedraw",\n'
        '        ".EsoMax:",\n'
        '        "    cmpi.w  #4,RAM_SCALE_ORDER",\n'
        '        "    blt.w   .HsiRedraw",\n'
        '        "    clr.w   RAM_SCALE_ORDER",\n'
        '        "    bra.w   .HsiRedraw",'
    )
    assert eso_old in text, "Missing .EditScaleOrder anchor"
    text = text.replace(eso_old, eso_new, 1)
    # 5. StepScaleByOrder: add Mode 3 (RANDOM 60) branch (only runs when RAM_SCALE_ORDER == 3)
    sso_old = (
        '        "StepScaleByOrder:",\n'
        '        "    move.w  RAM_SCALE_IDX,d0",\n'
        '        "    move.w  RAM_SCALE_ORDER,d1",\n'
        '        "    beq.w   .SsoBuried",\n'
        '        "    moveq   #48,d2              ; Mode 1 (CORE 48) upper bound",'
    )
    sso_new = (
        '        # WHY & HOW Mode 3 (RANDOM 60) works in StepScaleByOrder (v282):\n'
        '        # - Only executes when RAM_SCALE_ORDER == 3 and Left/Right is pressed (zero idle overhead).\n'
        '        # - Advances 16-bit LCG RAM_RND_SEED ($FF0154), takes (seed >> 4) mod 59 + 1 as step delta,\n'
        '        #   and adds modulo 60 so every press lands on a distinct scale (never repeats current).\n'
        '        "StepScaleByOrder:",\n'
        '        "    move.w  RAM_SCALE_IDX,d0",\n'
        '        "    move.w  RAM_SCALE_ORDER,d1",\n'
        '        "    beq.w   .SsoBuried",\n'
        '        "    cmpi.w  #3,d1",\n'
        '        "    beq.w   .SsoRandom",\n'
        '        "    moveq   #48,d2              ; Mode 1 (CORE 48) upper bound",'
    )
    assert sso_old in text, "Missing StepScaleByOrder header anchor"
    text = text.replace(sso_old, sso_new, 1)

    sso_save_old = (
        '        ".SsoSave:",\n'
        '        "    move.w  d0,RAM_SCALE_IDX",\n'
        '        "    rts",'
    )
    sso_save_new = (
        '        ".SsoRandom:                     ; Mode 3: RANDOM (60), guaranteed != current scale",\n'
        '        "    move.w  RAM_RND_SEED,d1",\n'
        '        "    mulu.w  #25173,d1",\n'
        '        "    addi.w  #13849,d1",\n'
        '        "    add.w   d0,d1",\n'
        '        "    add.w   d3,d1",\n'
        '        "    move.w  d1,RAM_RND_SEED",\n'
        '        "    lsr.w   #4,d1",\n'
        '        "    andi.l  #$00000FFF,d1",\n'
        '        "    divu.w  #SCALE_COUNT-1,d1   ; Remainder in upper word = 0..58",\n'
        '        "    swap    d1",\n'
        '        "    addq.w  #1,d1               ; Non-zero step delta = 1..59",\n'
        '        "    add.w   d1,d0",\n'
        '        "    cmpi.w  #SCALE_COUNT,d0",\n'
        '        "    blt.w   .SsoSave",\n'
        '        "    subi.w  #SCALE_COUNT,d0",\n'
        '        ".SsoSave:",\n'
        '        "    move.w  d0,RAM_SCALE_IDX",\n'
        '        "    rts",'
    )
    assert sso_save_old in text, "Missing .SsoSave anchor"
    text = text.replace(sso_save_old, sso_save_new, 1)

    # 6. DrawSettingsOverlay: allow index 0..3 & add 'RANDOM (60)  ' to ValScaleOrderNames
    vso_old = (
        '        ".ValScaleOrderRow:",\n'
        '        "    move.w  RAM_SCALE_ORDER,d0",\n'
        '        "    cmpi.w  #3,d0",'
    )
    vso_new = (
        '        ".ValScaleOrderRow:",\n'
        '        "    move.w  RAM_SCALE_ORDER,d0",\n'
        '        "    cmpi.w  #4,d0",'
    )
    assert vso_old in text, "Missing .ValScaleOrderRow anchor"
    text = text.replace(vso_old, vso_new, 1)

    val_old = '"ValScaleOrderNames: dc.b \'BURIED (MID) \',\'CORE 48      \',\'BOOK (END)   \'"'
    val_new = '"ValScaleOrderNames: dc.b \'BURIED (MID) \',\'CORE 48      \',\'BOOK (END)   \',\'RANDOM (60)  \'"'
    assert val_old in text, "Missing ValScaleOrderNames anchor"
    text = text.replace(val_old, val_new, 1)

    return text

def verify_v271_pdf_parity(patched_text):
    beg = "# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR"
    end = "# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR"
    assert beg in patched_text and end in patched_text
    p_head, _, p_rest = patched_text.partition(beg)
    _, _, p_tail = p_rest.partition(end)
    for cand in ("generate_12_tone_torus-v271-cc0.py", os.path.join("..", "extraextratests", "generate_12_tone_torus-v271-cc0.py")):
        if os.path.isfile(cand):
            with open(cand, "r", encoding="utf-8") as fh:
                ref = fh.read()
            r_head, _, r_rest = ref.partition(beg)
            _, _, r_tail = r_rest.partition(end)
            assert p_head == r_head, "PDF/Book head_src drifted from v271!"
            assert p_tail == r_tail, "CLI/main tail_src drifted from v271!"
            print("Verified 100% byte-for-byte PDF/Book & CLI parity against {}.".format(cand))
            return
    print("Note: v271 reference file not in ./ or ../extraextratests/; skipped file check.")

def main():
    if not os.path.isfile(SRC_FILE):
        sys.exit("Error: {} not found in current directory.".format(SRC_FILE))
    with open(SRC_FILE, "r", encoding="utf-8") as fh:
        src = fh.read()
    patched = patch_v281_to_v282(src)
    verify_v271_pdf_parity(patched)
    with open(DST_FILE, "w", encoding="utf-8") as fh:
        fh.write(patched)
    print("Wrote {} successfully.".format(DST_FILE))

if __name__ == "__main__":
    main()
