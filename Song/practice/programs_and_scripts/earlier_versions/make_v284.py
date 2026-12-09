#!/usr/bin/env python3
"""
Standalone v283 -> v284 Patcher for 12-Tone Torus & M68K Free the Software Album ROM.
Makes Pad 1 Up / Down and Playbook/Transition Mode Chains (PB 01/80..TR 80/80) respect
Settings Row 21 SCALE ORDER (RAM_SCALE_ORDER @ $FF0152):
  0 = BURIED (MID) [Default]:
      - Scales (0..59): Part 8 (49..60) buried after Pelog (29), so 01 Harmonic Minor <-> 48 Dominant 7b9
        wraps at both ends while keeping all 60 scales reachable.
      - Playbook/Transitions (0..79): Part 8 transitions TR 69/80..TR 80/80 (indices 68..79) are buried
        in the middle after TR 49/80 Pelog (index 48), so pressing Up from 01 Harmonic Minor lands
        straight on TR 68/80 DOMINANT 7B9 (matching v248) while keeping all 80 chains reachable.
  1 = CORE 48 [v248]:
      - Cycles only the original 48 scales (0..47) and 64 core Playbook/Transition chains
        (PB 01..16 + TR 21..68), skipping Part 8 scales and Part 8 PB/TR entries.
  2 = BOOK (END) [v280]:
      - Linear 0..59 scales and linear 0..79 Playbook/Transitions in exact PDF book order.
  3 = RANDOM (60) [New]:
      - Left/Right in Scale Mode picks a random scale (0..59, != current).
      - Up/Down flips a 50/50 coin (via LCG RAM_RND_SEED @ $FF0154, zero idle per-frame overhead)
        between jumping to a random scale (0..59, != current) or a random Mode chain (0..79, != current,
        random stage). Left/Right inside a Mode chain still steps through its stages cleanly.
- Embeds complete WHY & HOW comments in both Python generator and emitted 68000 assembly.
- Verifies 100% byte-for-byte PDF/Book & CLI parity against generate_12_tone_torus-v271-cc0.py.
"""

import os
import sys

SRC_FILE = "generate_12_tone_torus-v283-cc0.py"
DST_FILE = "generate_12_tone_torus-v284-cc0.py"

def patch_v283_to_v284(src_text):
    text = src_text

    # 1. Update build comment & add archival note for v284
    assert "12_tone_torus_v283.bin" in text, "Expected v283 header comment"
    text = text.replace(
        "12_tone_torus_v283.bin 12_tone_torus_v283.asm",
        "12_tone_torus_v284.bin 12_tone_torus_v284.asm",
    )

    arch_anchor = '        ";  31. Configurable 4-Mode SCALE ORDER ($FF0152) at Settings Row 21 (v283):",'
    text = text.replace(
        arch_anchor,
        '        ";  32. Order-Aware Up/Down Scale & Playbook Navigation + 50/50 Random Mode-Chain Jump (v284):",\n'
        '        ";      - WHY: In v283, Up/Down still jumped raw +/-7 on RAM_SCALE_IDX and entered",\n'
        '        ";        PlaybookTable at TR 80/80 CHROMATIC SCALE instead of TR 68/80 DOMINANT 7B9.",\n'
        '        ";      - HOW: JumpScaleUpDown7 steps 7 scales along RAM_SCALE_ORDER and enters/steps",\n'
        '        ";        PlaybookTable via StepPlaybookByOrder (burying TR 69..80 after TR 49 Pelog",\n'
        '        ";        in Mode 0 BURIED MID, restricting to core 64 chains in Mode 1 CORE 48, linear",\n'
        '        ";        0..79 in Mode 2 BOOK END, and 50/50 random scale vs Mode chain in Mode 3).",\n'
        + arch_anchor,
        1,
    )

    # 2. Scale-Mode Up/Down (+/-7) -> JumpScaleUpDown7 (d3 = -1 Up, +1 Down)
    ud_old = (
        '        "    tst.w   RAM_VIB_HELD",\n'
        '        "    bne.w   .SNoDown",\n'
        '        "    btst    #0,d2",\n'
        '        "    beq.w   .SNoUp",\n'
        '        "    move.w  RAM_SCALE_IDX,d0",\n'
        '        "    subq.w  #7,d0",\n'
        '        "    bpl.w   .SSetU",\n'
        '        "    move.w  #PLAYBOOK_COUNT-1,RAM_PB_IDX",\n'
        '        "    clr.w   RAM_PB_STAGE",\n'
        '        "    move.w  RAM_KEY_ROOT,RAM_PB_BASE",\n'
        '        "    jsr     ApplyPlaybookStage",\n'
        '        "    bra.w   .SRedraw",\n'
        '        ".SSetU:",\n'
        '        "    move.w  d0,RAM_SCALE_IDX",\n'
        '        "    bra.w   .SRedraw",\n'
        '        ".SNoUp:",\n'
        '        "    btst    #1,d2",\n'
        '        "    beq.w   .SNoDown",\n'
        '        "    move.w  RAM_SCALE_IDX,d0",\n'
        '        "    addq.w  #7,d0",\n'
        '        "    cmpi.w  #SCALE_COUNT,d0",\n'
        '        "    blt.w   .SSetD",\n'
        '        "    clr.w   RAM_PB_IDX",\n'
        '        "    clr.w   RAM_PB_STAGE",\n'
        '        "    move.w  RAM_KEY_ROOT,RAM_PB_BASE",\n'
        '        "    jsr     ApplyPlaybookStage",\n'
        '        "    bra.w   .SRedraw",\n'
        '        ".SSetD:",\n'
        '        "    move.w  d0,RAM_SCALE_IDX",\n'
        '        "    bra.w   .SRedraw",'
    )
    ud_new = (
        '        # WHY & HOW Scale-Mode Up/Down uses JumpScaleUpDown7 (v284):\n'
        '        # - Why: Keeps Up/Down aligned with RAM_SCALE_ORDER (BURIED MID, CORE 48, BOOK END, RANDOM 60).\n'
        '        # - How: Pass d3 = -1 (Up) or +1 (Down) to JumpScaleUpDown7.\n'
        '        "    tst.w   RAM_VIB_HELD",\n'
        '        "    bne.w   .SNoDown",\n'
        '        "    btst    #0,d2",\n'
        '        "    beq.w   .SNoUp",\n'
        '        "    moveq   #-1,d3",\n'
        '        "    jsr     JumpScaleUpDown7",\n'
        '        "    bra.w   .SRedraw",\n'
        '        ".SNoUp:",\n'
        '        "    btst    #1,d2",\n'
        '        "    beq.w   .SNoDown",\n'
        '        "    moveq   #1,d3",\n'
        '        "    jsr     JumpScaleUpDown7",\n'
        '        "    bra.w   .SRedraw",'
    )
    assert ud_old in text, "Missing Scale-Mode Up/Down anchor"
    text = text.replace(ud_old, ud_new, 1)

    # 3. Playbook / Mode-Chain Up/Down -> StepPlaybookByOrder (d3 = -1 Up, +1 Down)
    pb_ud_old = (
        '        "    tst.w   RAM_VIB_HELD",\n'
        '        "    bne.w   .SNoDown",\n'
        '        "    btst    #0,d2               ; Up: Prev Recipe (exits to Scale 48 at top)",\n'
        '        "    beq.w   .PBNoUp",\n'
        '        "    subq.w  #1,RAM_PB_IDX",\n'
        '        "    bpl.w   .PBResetStg",\n'
        '        "    move.w  #$FFFF,RAM_PB_IDX",\n'
        '        "    move.w  RAM_PB_BASE,RAM_KEY_ROOT",\n'
        '        "    move.w  #SCALE_COUNT-1,RAM_SCALE_IDX",\n'
        '        "    bra.w   .SRedraw",\n'
        '        ".PBNoUp:",\n'
        '        "    btst    #1,d2               ; Down: Next Recipe (exits to Scale 01 at bottom)",\n'
        '        "    beq.w   .SNoDown",\n'
        '        "    addq.w  #1,RAM_PB_IDX",\n'
        '        "    cmpi.w  #PLAYBOOK_COUNT,RAM_PB_IDX",\n'
        '        "    blt.w   .PBResetStg",\n'
        '        "    move.w  #$FFFF,RAM_PB_IDX",\n'
        '        "    move.w  RAM_PB_BASE,RAM_KEY_ROOT",\n'
        '        "    clr.w   RAM_SCALE_IDX",\n'
        '        "    bra.w   .SRedraw",'
    )
    pb_ud_new = (
        '        # WHY & HOW Playbook/Mode-Chain Up/Down uses StepPlaybookByOrder (v284):\n'
        '        # - Why: Keeps TR 69..80 buried after TR 49 Pelog in BURIED (MID), skips Part 8 PB/TR in\n'
        '        #        CORE 48, walks 0..79 in BOOK (END), and does 50/50 random jump in RANDOM (60).\n'
        '        # - How: Pass d3 = -1 (Up) or +1 (Down) to StepPlaybookByOrder.\n'
        '        "    tst.w   RAM_VIB_HELD",\n'
        '        "    bne.w   .SNoDown",\n'
        '        "    btst    #0,d2               ; Up: Prev Mode Chain per RAM_SCALE_ORDER",\n'
        '        "    beq.w   .PBNoUp",\n'
        '        "    moveq   #-1,d3",\n'
        '        "    jsr     StepPlaybookByOrder",\n'
        '        "    bra.w   .SRedraw",\n'
        '        ".PBNoUp:",\n'
        '        "    btst    #1,d2               ; Down: Next Mode Chain per RAM_SCALE_ORDER",\n'
        '        "    beq.w   .SNoDown",\n'
        '        "    moveq   #1,d3",\n'
        '        "    jsr     StepPlaybookByOrder",\n'
        '        "    bra.w   .SRedraw",'
    )
    assert pb_ud_old in text, "Missing Playbook Up/Down anchor"
    text = text.replace(pb_ud_old, pb_ud_new, 1)

    # 4. Build 80-byte PlaybookBuriedNextTbl / PlaybookBuriedPrevTbl + Up/Down subroutines
    pb_buried_ring = (
        list(range(0, 20)) +
        list(range(20, 49)) +
        list(range(68, 80)) +
        list(range(49, 68))
    )
    assert len(pb_buried_ring) == 80 and sorted(pb_buried_ring) == list(range(80))
    pb_next_map = [0] * 80
    pb_prev_map = [0] * 80
    for pos, pb_idx in enumerate(pb_buried_ring):
        pb_next_map[pb_idx] = pb_buried_ring[(pos + 1) % 80]
        pb_prev_map[pb_idx] = pb_buried_ring[(pos - 1) % 80]

    def _fmt_dc_b16(vals):
        return "\n".join(
            '        "    dc.b ' + ",".join(str(v) for v in vals[k:k+16]) + '",'
            for k in range(0, len(vals), 16)
        )

    tbl_end_anchor = (
        '        "BuriedPrevTbl:",\n'
        '        "    dc.b 47,0,1,2,3,4,5,6,7,8,9,10,11,12,13",\n'
        '        "    dc.b 14,15,16,17,18,19,20,21,22,23,24,25,26,27,59",\n'
        '        "    dc.b 29,30,31,32,33,34,35,36,37,38,39,40,41,42,43",\n'
        '        "    dc.b 44,45,46,28,48,49,50,51,52,53,54,55,56,57,58",\n'
        '        "    even",'
    )
    ud_subs_a = (
        tbl_end_anchor + '\n'
        '        # WHY & HOW JumpScaleUpDown7, StepPlaybookByOrder & RandomPlaybookOrScale WORK (v284):\n'
        '        # - Why: Keeps PlaybookTable 0..79 unchanged in ROM while burying Part 8 transitions\n'
        '        #        (TR 69..80) after TR 49 Pelog in Mode 0 (BURIED MID), restricting Mode 1\n'
        '        #        (CORE 48) to the 64 original PB/TR entries, walking 0..79 in Mode 2 (BOOK END),\n'
        '        #        and flipping a 50/50 coin in Mode 3 (RANDOM 60) between a random scale (0..59)\n'
        '        #        and a random Mode chain (0..79, random stage) with zero idle per-frame overhead.\n'
        '        # - How: JumpScaleUpDown7 steps up to 7 times via StepScaleByOrder and enters PlaybookTable\n'
        '        #        at the top/bottom seam (0 <-> 67 in Modes 0/1, 0 <-> 79 in Mode 2).\n'
        '        #        StepPlaybookByOrder walks PlaybookBuriedNextTbl/PrevTbl in Mode 0, skips Part 8\n'
        '        #        indices (16..19 and 68..79) in Mode 1, steps 0..79 in Mode 2, and calls\n'
        '        #        RandomPlaybookOrScale in Mode 3.\n'
        '        "JumpScaleUpDown7:",\n'
        '        "    ; Inputs: d3.w = -1 (Up) or +1 (Down)",\n'
        '        "    cmpi.w  #3,RAM_SCALE_ORDER",\n'
        '        "    beq.w   RandomPlaybookOrScale",\n'
        '        "    move.w  #47,d4              ; Bottom seam scale index (48/60 Dom 7b9) for BURIED & CORE 48",\n'
        '        "    cmpi.w  #2,RAM_SCALE_ORDER",\n'
        '        "    bne.w   .JsudLoopInit",\n'
        '        "    move.w  #SCALE_COUNT-1,d4   ; Bottom seam scale index (60/60 Chromatic) for BOOK (END)",\n'
        '        ".JsudLoopInit:",\n'
        '        "    moveq   #6,d5               ; Up to 7 steps (dbf 6..0)",\n'
        '        ".JsudLp:",\n'
        '        "    move.w  RAM_SCALE_IDX,d0",\n'
        '        "    tst.w   d3",\n'
        '        "    bmi.w   .JsudChkUpSeam",\n'
        '        "    cmp.w   d4,d0               ; Down on bottom scale -> enter Playbook 01/80",\n'
        '        "    beq.w   .JsudEnterPBDown",\n'
        '        "    bra.w   .JsudDoStep",\n'
        '        ".JsudChkUpSeam:",\n'
        '        "    tst.w   d0                  ; Up on scale 01 -> enter Playbook bottom (TR 68 or TR 80)",\n'
        '        "    beq.w   .JsudEnterPBUp",\n'
        '        ".JsudDoStep:",\n'
        '        "    movem.w d3-d5,-(sp)",\n'
        '        "    jsr     StepScaleByOrder",\n'
        '        "    movem.w (sp)+,d3-d5",\n'
        '        "    dbf     d5,.JsudLp",\n'
        '        "    rts",\n'
        '        ".JsudEnterPBUp:",\n'
        '        "    move.w  #67,RAM_PB_IDX      ; TR 68/80 DOMINANT 7B9 for BURIED (MID) & CORE 48",\n'
        '        "    cmpi.w  #2,RAM_SCALE_ORDER",\n'
        '        "    bne.w   .JsudArmPB",\n'
        '        "    move.w  #PLAYBOOK_COUNT-1,RAM_PB_IDX ; TR 80/80 CHROMATIC for BOOK (END)",\n'
        '        "    bra.w   .JsudArmPB",\n'
        '        ".JsudEnterPBDown:",\n'
        '        "    clr.w   RAM_PB_IDX          ; PB 01/80",\n'
        '        ".JsudArmPB:",\n'
        '        "    clr.w   RAM_PB_STAGE",\n'
        '        "    move.w  RAM_KEY_ROOT,RAM_PB_BASE",\n'
        '        "    jmp     ApplyPlaybookStage",\n'
    )
    ud_subs_b = (
        '        "StepPlaybookByOrder:",\n'
        '        "    ; Inputs: d3.w = -1 (Up) or +1 (Down) while inside PlaybookTable",\n'
        '        "    move.w  RAM_SCALE_ORDER,d1",\n'
        '        "    cmpi.w  #3,d1",\n'
        '        "    beq.w   RandomPlaybookOrScale",\n'
        '        "    move.w  RAM_PB_IDX,d0",\n'
        '        "    tst.w   d1",\n'
        '        "    beq.w   .SpboBuried         ; Mode 0: BURIED (MID) 80-entry ring",\n'
        '        "    cmpi.w  #1,d1",\n'
        '        "    beq.w   .SpboCore48         ; Mode 1: CORE 48 (0..15 and 20..67 only)",\n'
        '        "    add.w   d3,d0               ; Mode 2: BOOK (END) linear 0..79",\n'
        '        "    bpl.w   .SpboBookHi",\n'
        '        "    move.w  #SCALE_COUNT-1,d2   ; Exit top -> Scale 60/60",\n'
        '        "    bra.w   .SpboExitToScale",\n'
        '        ".SpboBookHi:",\n'
        '        "    cmpi.w  #PLAYBOOK_COUNT,d0",\n'
        '        "    blt.w   .SpboSetIdx",\n'
        '        "    clr.w   d2                  ; Exit bottom -> Scale 01/60",\n'
        '        "    bra.w   .SpboExitToScale",\n'
        '        ".SpboCore48:",\n'
        '        "    tst.w   d3",\n'
        '        "    bmi.w   .SpboC48Up",\n'
        '        "    addq.w  #1,d0               ; Down in CORE 48: 0..15 -> 20..67 -> exit to Scale 01",\n'
        '        "    cmpi.w  #16,d0",\n'
        '        "    blt.w   .SpboSetIdx",\n'
        '        "    cmpi.w  #20,d0",\n'
        '        "    bge.w   .SpboC48DnHi",\n'
        '        "    moveq   #20,d0              ; Skip Part 8 PB 17..20 (16..19)",\n'
        '        "    bra.w   .SpboSetIdx",\n'
        '        ".SpboC48DnHi:",\n'
        '        "    cmpi.w  #68,d0",\n'
        '        "    blt.w   .SpboSetIdx",\n'
        '        "    clr.w   d2                  ; Exit bottom -> Scale 01/60",\n'
        '        "    bra.w   .SpboExitToScale",\n'
        '        ".SpboC48Up:",\n'
        '        "    subq.w  #1,d0               ; Up in CORE 48: 67..20 -> 15..0 -> exit to Scale 48",\n'
        '        "    bpl.w   .SpboC48UpGap",\n'
        '        "    moveq   #47,d2              ; Exit top -> Scale 48/60 Dominant 7b9",\n'
        '        "    bra.w   .SpboExitToScale",\n'
        '        ".SpboC48UpGap:",\n'
        '        "    cmpi.w  #16,d0",\n'
        '        "    blt.w   .SpboSetIdx",\n'
        '        "    cmpi.w  #20,d0",\n'
        '        "    bge.w   .SpboSetIdx",\n'
        '        "    moveq   #15,d0              ; Skip Part 8 PB 17..20 (16..19)",\n'
        '        "    bra.w   .SpboSetIdx",\n'
        '        ".SpboBuried:                    ; Mode 0: BURIED (MID) 80-entry ring (top=0, bottom=67)",\n'
        '        "    tst.w   d3",\n'
        '        "    bmi.w   .SpboBuriedUp",\n'
        '        "    cmpi.w  #67,d0              ; Down at bottom seam (TR 68/80) -> exit to Scale 01",\n'
        '        "    bne.w   .SpboBuriedStepDn",\n'
        '        "    clr.w   d2",\n'
        '        "    bra.w   .SpboExitToScale",\n'
        '        ".SpboBuriedStepDn:",\n'
        '        "    lea     PlaybookBuriedNextTbl,a0",\n'
        '        "    move.b  (a0,d0.w),d0",\n'
        '        "    andi.w  #$00FF,d0",\n'
        '        "    bra.w   .SpboSetIdx",\n'
        '        ".SpboBuriedUp:",\n'
        '        "    tst.w   d0                  ; Up at top seam (PB 01/80) -> exit to Scale 48",\n'
        '        "    bne.w   .SpboBuriedStepUp",\n'
        '        "    moveq   #47,d2",\n'
        '        "    bra.w   .SpboExitToScale",\n'
        '        ".SpboBuriedStepUp:",\n'
        '        "    lea     PlaybookBuriedPrevTbl,a0",\n'
        '        "    move.b  (a0,d0.w),d0",\n'
        '        "    andi.w  #$00FF,d0",\n'
        '        ".SpboSetIdx:",\n'
        '        "    move.w  d0,RAM_PB_IDX",\n'
        '        "    clr.w   RAM_PB_STAGE",\n'
        '        "    jmp     ApplyPlaybookStage",\n'
        '        ".SpboExitToScale:",\n'
        '        "    move.w  #$FFFF,RAM_PB_IDX",\n'
        '        "    move.w  RAM_PB_BASE,RAM_KEY_ROOT",\n'
        '        "    move.w  d2,RAM_SCALE_IDX",\n'
        '        "    rts",\n'
    )
    ud_subs_c = (
        '        "RandomPlaybookOrScale:",\n'
        '        "    ; 50/50 coin flip via LCG RAM_RND_SEED ($FF0154) when SCALE ORDER == 3 (RANDOM 60)",\n'
        '        "    move.w  RAM_RND_SEED,d1",\n'
        '        "    mulu.w  #25173,d1",\n'
        '        "    addi.w  #13849,d1",\n'
        '        "    add.w   RAM_SCALE_IDX,d1",\n'
        '        "    add.w   d3,d1",\n'
        '        "    move.w  d1,RAM_RND_SEED",\n'
        '        "    btst    #4,d1               ; 50% bit=0 -> Random Scale (0..59), 50% bit=1 -> Random Mode Chain",\n'
        '        "    bne.w   .RposPickChain",\n'
        '        "    tst.w   RAM_PB_IDX",\n'
        '        "    bmi.w   .RposDoScale",\n'
        '        "    move.w  #$FFFF,RAM_PB_IDX   ; Exit Mode chain back to Scale Mode",\n'
        '        "    move.w  RAM_PB_BASE,RAM_KEY_ROOT",\n'
        '        ".RposDoScale:",\n'
        '        "    bra.w   StepScaleByOrder    ; Picks random scale 0..59 (!= current)",\n'
        '        ".RposPickChain:",\n'
        '        "    tst.w   RAM_PB_IDX",\n'
        '        "    bpl.w   .RposKeepBase",\n'
        '        "    move.w  RAM_KEY_ROOT,RAM_PB_BASE",\n'
        '        ".RposKeepBase:",\n'
        '        "    move.w  RAM_RND_SEED,d1",\n'
        '        "    lsr.w   #3,d1",\n'
        '        "    andi.l  #$00001FFF,d1",\n'
        '        "    divu.w  #PLAYBOOK_COUNT-1,d1 ; Remainder = 0..78",\n'
        '        "    swap    d1",\n'
        '        "    addq.w  #1,d1               ; Non-zero step delta = 1..79 (never repeats current chain)",\n'
        '        "    move.w  RAM_PB_IDX,d0",\n'
        '        "    bpl.w   .RposAddChain",\n'
        '        "    clr.w   d0",\n'
        '        ".RposAddChain:",\n'
        '        "    add.w   d1,d0",\n'
        '        "    cmpi.w  #PLAYBOOK_COUNT,d0",\n'
        '        "    blt.w   .RposSetChain",\n'
        '        "    subi.w  #PLAYBOOK_COUNT,d0",\n'
        '        ".RposSetChain:",\n'
        '        "    move.w  d0,RAM_PB_IDX",\n'
        '        "    mulu.w  #168,d0",\n'
        '        "    lea     PlaybookTable,a0",\n'
        '        "    adda.w  d0,a0",\n'
        '        "    clr.w   d2",\n'
        '        "    move.b  30(a0),d2           ; Stage count (3 or 4)",\n'
        '        "    beq.w   .RposStgZero",\n'
        '        "    move.w  RAM_RND_SEED,d1",\n'
        '        "    lsr.w   #7,d1",\n'
        '        "    andi.l  #$000001FF,d1",\n'
        '        "    divu.w  d2,d1               ; Remainder = random stage 0..num_stages-1",\n'
        '        "    swap    d1",\n'
        '        "    move.w  d1,RAM_PB_STAGE",\n'
        '        "    jmp     ApplyPlaybookStage",\n'
        '        ".RposStgZero:",\n'
        '        "    clr.w   RAM_PB_STAGE",\n'
        '        "    jmp     ApplyPlaybookStage",\n'
        '        "PlaybookBuriedNextTbl:",\n' + _fmt_dc_b16(pb_next_map) + '\n'
        '        "PlaybookBuriedPrevTbl:",\n' + _fmt_dc_b16(pb_prev_map) + '\n'
        '        "    even",'
    )
    assert tbl_end_anchor in text, "Missing BuriedPrevTbl end anchor"
    text = text.replace(tbl_end_anchor, ud_subs_a + ud_subs_b + ud_subs_c, 1)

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
    patched = patch_v283_to_v284(src)
    verify_v271_pdf_parity(patched)
    with open(DST_FILE, "w", encoding="utf-8") as fh:
        fh.write(patched)
    print("Wrote {} successfully.".format(DST_FILE))

if __name__ == "__main__":
    main()
