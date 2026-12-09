#!/usr/bin/env python3
"""
Standalone v280 -> v281 Patcher for 12-Tone Torus & M68K Free the Software Album ROM.
Adds Settings Row 21: SCALE ORDER (RAM_SCALE_ORDER @ $FF0152) right before RESET ALL (22) & EXIT MENU (23):
  0 = BURIED (MID) [Default]: All 60 scales in Left/Right, with Part 8 (49..60) buried in the middle
                               after Pelog so 01 Harmonic Minor <-> 48 Dominant 7b9 wraps like v248.
  1 = CORE 48      [v248]   : Left/Right cycles 01..48 only.
  2 = BOOK (END)   [v280]   : Left/Right cycles 01..60 in PDF book order.
"""

import os
import sys

SRC_FILE = "generate_12_tone_torus-v280-cc0.py"
DST_FILE = "generate_12_tone_torus-v281-cc0.py"


def patch_v280_to_v281(src_text):
    text = src_text

    text = text.replace(
        "12_tone_torus_v280.bin 12_tone_torus_v280.asm",
        "12_tone_torus_v281.bin 12_tone_torus_v281.asm",
    )

    arch_anchor = '        ";  30. Free-Running RAM_DRIFT_TICK ($FF0150) Fix for Sustained Analog Drift (v280):",'
    text = text.replace(
        arch_anchor,
        '        ";  31. Configurable 3-Mode SCALE ORDER ($FF0152) at Settings Row 21 (v281):",\n'
        '        ";      - WHY: Part 8 adds 12 scales (49..60), placing Chromatic Scale right behind",\n'
        '        ";        01/60 Harmonic Minor on Left (<----). RAM_SCALE_ORDER ($FF0152) defaults to",\n'
        '        ";        0=BURIED (MID) [buries Part 8 after Pelog so 01 <-> 48 wraps like v248],",\n'
        '        ";        with 1=CORE 48 (01..48 only) and 2=BOOK (END) (01..60).",\n'
        '        ";      - HOW: StepScaleByOrder walks BuriedNextTbl/BuriedPrevTbl in Mode 0 and shares",\n'
        '        ";        one limit-wrap path (d2=48 vs 60) for Modes 1 & 2, leaving ScaleTable 0..59 intact.",\n'
        + arch_anchor,
        1,
    )

    ram_anchor = '"RAM_DRIFT_TICK   equ $FF0150    ; word: Free-running frame counter for analog VCO drift RNG",'
    text = text.replace(
        ram_anchor,
        ram_anchor + '\n        "RAM_SCALE_ORDER  equ $FF0152    ; word: Scale cycle order (0=BURIED MID, 1=CORE 48, 2=BOOK END)",',
        1,
    )

    boot_anchor = '        "    clr.w   RAM_VOICE_DETUNE    ; Default VOICE DETUNE = 0 (OFF)",'
    text = text.replace(
        boot_anchor,
        boot_anchor + '\n        "    clr.w   RAM_SCALE_ORDER     ; Default SCALE ORDER = 0 (BURIED MID)",',
        1,
    )
    lr_old = (
        '        "    btst    #2,d2",\n'
        '        "    beq.w   .SNoLeft",\n'
        '        "    subq.w  #1,RAM_SCALE_IDX",\n'
        '        "    bpl.w   .SRedraw",\n'
        '        "    move.w  #SCALE_COUNT-1,RAM_SCALE_IDX",\n'
        '        "    bra.w   .SRedraw",\n'
        '        ".SNoLeft:",\n'
        '        "    btst    #3,d2",\n'
        '        "    beq.w   .SNoRight",\n'
        '        "    addq.w  #1,RAM_SCALE_IDX",\n'
        '        "    cmpi.w  #SCALE_COUNT,RAM_SCALE_IDX",\n'
        '        "    blt.w   .SRedraw",\n'
        '        "    clr.w   RAM_SCALE_IDX",\n'
        '        "    bra.w   .SRedraw",'
    )
    lr_new = (
        '        # WHY & HOW Left/Right D-Pad uses StepScaleByOrder (v281):\n'
        '        # - Why: Linear 0..59 wrapping puts Chromatic Scale (59) immediately behind Harmonic Minor (0).\n'
        '        # - How: Pass d3 = -1 (Left) or +1 (Right) to StepScaleByOrder.\n'
        '        "    btst    #2,d2",\n'
        '        "    beq.w   .SNoLeft",\n'
        '        "    moveq   #-1,d3",\n'
        '        "    jsr     StepScaleByOrder",\n'
        '        "    bra.w   .SRedraw",\n'
        '        ".SNoLeft:",\n'
        '        "    btst    #3,d2",\n'
        '        "    beq.w   .SNoRight",\n'
        '        "    moveq   #1,d3",\n'
        '        "    jsr     StepScaleByOrder",\n'
        '        "    bra.w   .SRedraw",'
    )
    assert lr_old in text
    text = text.replace(lr_old, lr_new, 1)

    text = text.replace(
        '        "    move.w  #22,RAM_MENU_ROW      ; Wrap top -> Row 22 (EXIT MENU)",\n'
        '        "    bra.w   .HsiRedraw",\n'
        '        ".HsiNoUp:",\n'
        '        "    btst    #1,d2",\n'
        '        "    beq.w   .HsiNoDn",\n'
        '        "    addq.w  #1,RAM_MENU_ROW",\n'
        '        "    cmpi.w  #23,RAM_MENU_ROW      ; 23 rows total (0..22)",',
        '        "    move.w  #23,RAM_MENU_ROW      ; Wrap top -> Row 23 (EXIT MENU)",\n'
        '        "    bra.w   .HsiRedraw",\n'
        '        ".HsiNoUp:",\n'
        '        "    btst    #1,d2",\n'
        '        "    beq.w   .HsiNoDn",\n'
        '        "    addq.w  #1,RAM_MENU_ROW",\n'
        '        "    cmpi.w  #24,RAM_MENU_ROW      ; 24 rows total (0..23)",',
        1,
    )

    hsi_disp_old = (
        '        "    cmpi.w  #20,d0                  ; Row 20: VOICE DETUNE (0=OFF, 1=SUBTLE..4=HONKY-TONK)",\n'
        '        "    beq.w   .EditVoiceDetune",\n'
        '        "    cmpi.w  #21,d0                  ; Row 21: RESET ALL restores all factory defaults",\n'
        '        "    beq.w   .HsiResetAll",\n'
        '        "    cmpi.w  #22,d0                  ; Row 22: EXIT MENU closes overlay cleanly",\n'
        '        "    beq.w   .HsiClose",\n'
        '        "    rts",'
    )
    hsi_disp_new = (
        '        "    cmpi.w  #20,d0                  ; Row 20: VOICE DETUNE (0=OFF, 1=SUBTLE..4=HONKY-TONK)",\n'
        '        "    beq.w   .EditVoiceDetune",\n'
        '        "    cmpi.w  #21,d0                  ; Row 21: SCALE ORDER (0=BURIED MID, 1=CORE 48, 2=BOOK END)",\n'
        '        "    beq.w   .EditScaleOrder",\n'
        '        "    cmpi.w  #22,d0                  ; Row 22: RESET ALL restores all factory defaults",\n'
        '        "    beq.w   .HsiResetAll",\n'
        '        "    cmpi.w  #23,d0                  ; Row 23: EXIT MENU closes overlay cleanly",\n'
        '        "    beq.w   .HsiClose",\n'
        '        "    rts",\n'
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
    assert hsi_disp_old in text
    text = text.replace(hsi_disp_old, hsi_disp_new, 1)

    rst_anchor = '        "    clr.w   RAM_VOICE_DETUNE    ; Restore default VOICE DETUNE = 0 (OFF)",'
    text = text.replace(
        rst_anchor,
        rst_anchor + '\n        "    clr.w   RAM_SCALE_ORDER     ; Restore default SCALE ORDER = 0 (BURIED MID)",',
        1,
    )
    buried_ring = list(range(0, 29)) + list(range(48, 60)) + list(range(29, 48))
    next_map = [0] * 60
    prev_map = [0] * 60
    for pos, sc_idx in enumerate(buried_ring):
        next_map[sc_idx] = buried_ring[(pos + 1) % 60]
        prev_map[sc_idx] = buried_ring[(pos - 1) % 60]

    def _fmt_dc_b(vals):
        return "\n".join(
            '        "    dc.b ' + ",".join(str(v) for v in vals[k:k+15]) + '",'
            for k in range(0, len(vals), 15)
        )

    det_tbl_end = (
        '        "    dc.b  0,  6, -6, 11,-11     ; 4 = HONKY-TONK (+/-6, +/-11 F-Num)",\n'
        '        "    even",'
    )
    step_sub = (
        det_tbl_end + '\n'
        '        # WHY & HOW StepScaleByOrder WORKS (v281):\n'
        '        # - Why: Keeps ScaleTable 0..59 unchanged for Playbook/Album while burying Part 8 (48..59)\n'
        '        #        between Parts 1-4 (0..28) and Parts 5-7 (29..47) in Mode 0 (BURIED MID).\n'
        '        # - How: Mode 0 indexes BuriedNextTbl/BuriedPrevTbl; Modes 1 (limit=48) & 2 (limit=60)\n'
        '        #        share one unified wrap check.\n'
        '        "StepScaleByOrder:",\n'
        '        "    move.w  RAM_SCALE_IDX,d0",\n'
        '        "    move.w  RAM_SCALE_ORDER,d1",\n'
        '        "    beq.w   .SsoBuried",\n'
        '        "    moveq   #48,d2              ; Mode 1 (CORE 48) upper bound",\n'
        '        "    cmpi.w  #1,d1",\n'
        '        "    beq.w   .SsoLinear",\n'
        '        "    moveq   #SCALE_COUNT,d2     ; Mode 2 (BOOK END) upper bound (60)",\n'
        '        ".SsoLinear:",\n'
        '        "    cmp.w   d2,d0               ; Clamp >=limit back into range if switching to CORE 48",\n'
        '        "    blt.w   .SsoStep",\n'
        '        "    move.w  d2,d0",\n'
        '        "    tst.w   d3",\n'
        '        "    bmi.w   .SsoStep",\n'
        '        "    clr.w   d0",\n'
        '        "    bra.w   .SsoSave",\n'
        '        ".SsoStep:",\n'
        '        "    add.w   d3,d0",\n'
        '        "    bpl.w   .SsoChkHi",\n'
        '        "    move.w  d2,d0",\n'
        '        "    subq.w  #1,d0",\n'
        '        "    bra.w   .SsoSave",\n'
        '        ".SsoChkHi:",\n'
        '        "    cmp.w   d2,d0",\n'
        '        "    blt.w   .SsoSave",\n'
        '        "    clr.w   d0",\n'
        '        "    bra.w   .SsoSave",\n'
        '        ".SsoBuried:",\n'
        '        "    lea     BuriedNextTbl,a0",\n'
        '        "    tst.w   d3",\n'
        '        "    bpl.w   .SsoLookup",\n'
        '        "    lea     BuriedPrevTbl,a0",\n'
        '        ".SsoLookup:",\n'
        '        "    move.b  (a0,d0.w),d0",\n'
        '        "    andi.w  #$00FF,d0",\n'
        '        ".SsoSave:",\n'
        '        "    move.w  d0,RAM_SCALE_IDX",\n'
        '        "    rts",\n'
        '        "BuriedNextTbl:",\n' + _fmt_dc_b(next_map) + '\n'
        '        "BuriedPrevTbl:",\n' + _fmt_dc_b(prev_map) + '\n'
        '        "    even",'
    )
    assert det_tbl_end in text
    text = text.replace(det_tbl_end, step_sub, 1)

    dso_old = (
        '        "    cmpi.w  #20,d6                  ; Row 20: VOICE DETUNE value string",\n'
        '        "    beq.w   .ValDetuneRow",\n'
        '        "    cmpi.w  #21,d6                  ; Row 21: RESET ALL value string",\n'
        '        "    beq.w   .ValResetRow",\n'
        '        "    lea     ValExitTxt,a0           ; Row 22: EXIT MENU value string",\n'
        '        "    moveq   #12,d1",\n'
        '        "    jsr     PrintMenuStr",\n'
        '        "    bra.w   .RowEnd",'
    )
    dso_new = (
        '        "    cmpi.w  #20,d6                  ; Row 20: VOICE DETUNE value string",\n'
        '        "    beq.w   .ValDetuneRow",\n'
        '        "    cmpi.w  #21,d6                  ; Row 21: SCALE ORDER value string",\n'
        '        "    beq.w   .ValScaleOrderRow",\n'
        '        "    cmpi.w  #22,d6                  ; Row 22: RESET ALL value string",\n'
        '        "    beq.w   .ValResetRow",\n'
        '        "    lea     ValExitTxt,a0           ; Row 23: EXIT MENU value string",\n'
        '        "    moveq   #12,d1",\n'
        '        "    jsr     PrintMenuStr",\n'
        '        "    bra.w   .RowEnd",\n'
        '        ".ValScaleOrderRow:",\n'
        '        "    move.w  RAM_SCALE_ORDER,d0",\n'
        '        "    cmpi.w  #3,d0",\n'
        '        "    blt.w   .VsoIdxOK",\n'
        '        "    clr.w   d0",\n'
        '        ".VsoIdxOK:",\n'
        '        "    mulu.w  #13,d0",\n'
        '        "    lea     ValScaleOrderNames,a0",\n'
        '        "    adda.w  d0,a0",\n'
        '        "    moveq   #12,d1",\n'
        '        "    jsr     PrintMenuStr",\n'
        '        "    bra.w   .RowEnd",'
    )
    assert dso_old in text
    text = text.replace(dso_old, dso_new, 1)

    dso_loop_old = (
        '        "    addq.w  #1,d6",\n'
        '        "    cmpi.w  #23,d6              ; 23 rows total (VDP rows 2..24)",\n'
        '        "    blt.w   .MenuRowLp",\n'
        '        "    move.w  #(25*64+4)*2,d1     ; Row 25: Horizontal divider above P1/P2 footer",\n'
        '        "    jsr     SetPlaneB",\n'
        '        "    move.w  #$A06B,VDP_DATA",\n'
        '        "    moveq   #29,d0",\n'
        '        ".Div2:",\n'
        '        "    move.w  #$A06F,VDP_DATA",\n'
        '        "    dbf     d0,.Div2",\n'
        '        "    move.w  #$A06C,VDP_DATA",'
    )
    dso_loop_new = (
        '        # WHY & HOW Row 25 divider was removed in v281:\n'
        '        # - Why: Fits 24 menu rows (VDP Rows 2..25) directly above the Row 26 P1/P2 footer.\n'
        '        "    addq.w  #1,d6",\n'
        '        "    cmpi.w  #24,d6              ; 24 rows total (VDP rows 2..25)",\n'
        '        "    blt.w   .MenuRowLp",'
    )
    assert dso_loop_old in text
    text = text.replace(dso_loop_old, dso_loop_new, 1)

    text = text.replace(
        '\'AUTO VIBRATO: \',\'VOICE DETUNE: \',\'RESET ALL  :  \',\'EXIT MENU  :  \'"',
        '\'AUTO VIBRATO: \',\'VOICE DETUNE: \',\'SCALE ORDER:  \',\'RESET ALL  :  \',\'EXIT MENU  :  \'"',
        1,
    )
    val_anchor = (
        '"ValDetuneNames: dc.b \'OFF          \',\'SUBTLE       \',\'LUSH         \',\'WIDE         \','
        '\'HONKY-TONK   \',\'SOFT DRIFT   \',\'WARM DRIFT   \',\'WILD DRIFT   \',\'LUSH+DRIFT   \'"'
    )
    text = text.replace(
        val_anchor,
        val_anchor + ',\n        "ValScaleOrderNames: dc.b \'BURIED (MID) \',\'CORE 48      \',\'BOOK (END)   \'"',
        1,
    )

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
    patched = patch_v280_to_v281(src)
    verify_v271_pdf_parity(patched)
    with open(DST_FILE, "w", encoding="utf-8") as fh:
        fh.write(patched)
    print("Wrote {} successfully.".format(DST_FILE))


if __name__ == "__main__":
    main()

