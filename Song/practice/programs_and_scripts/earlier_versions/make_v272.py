#!/usr/bin/env python3
"""
Standalone patcher: generate_12_tone_torus-v271-cc0.py -> generate_12_tone_torus-v272-cc0.py
Adds opt-in Row 19 'AUTO VIBRATO: ' (0=OFF (WHAMMY), 1=SUBTLE, 2=LUSH, 3=DEEP)
at RAM_AUTO_VIB ($FF014C) right before RESET ALL (Row 20) & EXIT MENU (Row 21).
"""

import os
import py_compile
import re
import subprocess
import sys

SRC_PY = "generate_12_tone_torus-v271-cc0.py"
DST_PY = "generate_12_tone_torus-v272-cc0.py"
VASM_BIN = "/opt/BIN/vasmm68k_mot"

BEGIN_GEN = "# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR (DO NOT TOUCH PDF/BOOK CODE ABOVE) ==="
END_GEN = "# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR (DO NOT TOUCH CLI/MAIN CODE BELOW) ==="


def patch_once(text, old, new, label):
    cnt = text.count(old)
    if cnt != 1:
        raise RuntimeError(f"Anchor mismatch for [{label}]: expected 1 occurrence, found {cnt}")
    return text.replace(old, new, 1)


def verify_vasm_and_build(py_path):
    asm_cc0 = "12_tone_torus_v272_cc0.asm"
    bin_cc0 = "12_tone_torus_v272_cc0.bin"
    lst_cc0 = "12_tone_torus_v272_cc0.lst"

    subprocess.run([sys.executable, py_path, "--genesis-asm", asm_cc0], check=True)
    subprocess.run([VASM_BIN, "-Fbin", "-L", lst_cc0, "-o", bin_cc0, asm_cc0], check=True)

    # Verify zero odd-aligned word/longword labels in listing
    sym_re = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)\s+([0-9A-Fa-f]{8})")
    data_lbl_re = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*):\s*(?:dc\.[wl]|dcb\.[wl])")
    word_labels = set()
    with open(asm_cc0, "r", encoding="utf-8") as fa:
        for line in fa:
            m = data_lbl_re.match(line.strip())
            if m:
                word_labels.add(m.group(1))

    odd_hits = []
    with open(lst_cc0, "r", encoding="utf-8", errors="ignore") as fl:
        for line in fl:
            m = sym_re.match(line.strip())
            if m and m.group(1) in word_labels:
                addr = int(m.group(2), 16)
                if addr & 1:
                    odd_hits.append((m.group(1), addr))

    if os.path.exists(lst_cc0):
        os.remove(lst_cc0)

    if odd_hits:
        raise RuntimeError(f"Odd-aligned word/longword label(s) detected: {odd_hits}")

    if os.path.isfile("xg.wopn"):
        asm_wopn = "12_tone_torus_v272_wopn.asm"
        bin_wopn = "12_tone_torus_v272_wopn.bin"
        subprocess.run([sys.executable, py_path, "--use-wopn", "--genesis-asm", asm_wopn], check=True)
        subprocess.run([VASM_BIN, "-Fbin", "-o", bin_wopn, asm_wopn], check=True)


def main():
    if not os.path.isfile(SRC_PY):
        raise SystemExit(f"Missing baseline source: {SRC_PY}")

    with open(SRC_PY, "r", encoding="utf-8") as f:
        src = f.read()

    head_v271, rest = src.split(BEGIN_GEN, 1)
    gen_v271, tail_v271 = rest.split(END_GEN, 1)

    g = gen_v271

    # 1. Version strings & archival engineering comment in generated ASM header
    g = patch_once(
        g,
        "12_tone_torus_v271.bin 12_tone_torus_v271.asm",
        "12_tone_torus_v272.bin 12_tone_torus_v272.asm",
        "header build comment",
    )

    g = patch_once(
        g,
        '";  22. Z80 DAC Driver Invariant ($0000..$00B8):",\n',
        '";  22. Z80 DAC Driver Invariant ($0000..$00B8):",\n'
        '";  23. Opt-In Hands-Free AUTO VIBRATO ($FF014C) at Settings Row 19 (v272):",\n'
        '";      - WHY AUTO VIBRATO IS SEPARATE FROM LFO VIBRATO: LFO VIBRATO ($FF00EE) sets the",\n'
        '";        fast whammy bar (Mode button) vibrato rate, whereas AUTO VIBRATO ($FF014C) adds",\n'
        '";        continuous hands-free vibrato/shimmer (0=OFF/WHAMMY default, 1=SUBTLE, 2=LUSH,",\n'
        '";        3=DEEP) without altering whammy press behavior or using extra FM/PSG voices.",\n'
        '";      - Placed at Row 19 right before RESET ALL (20) & EXIT MENU (21) so Rows 0..18 stay",\n'
        '";        at their exact v271 indices. RAM_AUTO_VIB ($FF014C) is word-sized so $FF014E",\n'
        '";        remains even-aligned for future edits, and ApplyAutoVibB4 preserves $C0 stereo.",\n',
        "archival engineering note 23",
    )

    # 2. Reserve RAM_AUTO_VIB at even address $FF014C (next free slot $FF014E stays even)
    g = patch_once(
        g,
        '        "RAM_PNO_WARP     equ $FF014A    ; word: [PNO] warp (0=OFF, 1=MYST, 2=ALIEN, 3=DRIFT)",\n',
        '        "RAM_PNO_WARP     equ $FF014A    ; word: [PNO] warp (0=OFF, 1=MYST, 2=ALIEN, 3=DRIFT)",\n'
        '        "RAM_AUTO_VIB     equ $FF014C    ; word: Auto vibrato (0=OFF/WHAMMY, 1=SUBTLE, 2=LUSH, 3=DEEP)",\n',
        "RAM_AUTO_VIB equate",
    )

    # 3. Boot initialization (default 0 = OFF / WHAMMY)
    g = patch_once(
        g,
        '        "    clr.w   RAM_PNO_WARP        ; Default PNO WARP = 0 (OFF / NORMAL)",\n',
        '        "    clr.w   RAM_PNO_WARP        ; Default PNO WARP = 0 (OFF / NORMAL)",\n'
        '        "    clr.w   RAM_AUTO_VIB        ; Default AUTO VIBRATO = 0 (OFF / WHAMMY)",\n',
        "boot init RAM_AUTO_VIB",
    )

    # 4. Patch load $B4 hook (LoadFMPatch0 & LoadFMPatch1)
    g = patch_once(
        g,
        '        ".Pan0OK:",\n'
        '        "    jsr     YMWrite0",\n'
        '        "    rts",\n',
        '        ".Pan0OK:",\n'
        '        "    jsr     ApplyAutoVibB4      ; Apply opt-in AUTO VIBRATO AMS/FMS bits if enabled",\n'
        '        "    jsr     YMWrite0",\n'
        '        "    rts",\n',
        "LoadFMPatch0 ApplyAutoVibB4",
    )

    g = patch_once(
        g,
        '        "    move.b  #$B4,d0",\n'
        '        "    add.b   d4,d0",\n'
        '        "    move.b  (a0)+,d1",\n'
        '        "    jsr     YMWrite1",\n'
        '        "    rts",\n',
        '        "    move.b  #$B4,d0",\n'
        '        "    add.b   d4,d0",\n'
        '        "    move.b  (a0)+,d1",\n'
        '        "    jsr     ApplyAutoVibB4      ; Apply opt-in AUTO VIBRATO AMS/FMS bits if enabled",\n'
        '        "    jsr     YMWrite1",\n'
        '        "    rts",\n',
        "LoadFMPatch1 ApplyAutoVibB4",
    )
    # 5. Whammy release restore: keep whammy press 100% untouched, restore Auto Vibrato on release
    g = patch_once(
        g,
        '        "    tst.w   RAM_VIB_HELD",\n'
        '        "    beq.w   .VibDone",\n'
        '        "    clr.w   RAM_VIB_HELD",\n'
        '        "    jsr     ApplyGlobalLFO        ; Restore user-selected YM2612 $22 LFO speed after whammy release",\n'
        '        "    move.w  RAM_INST_IDX,d0",\n'
        '        "    mulu.w  #26,d0",\n'
        '        "    lea     FMPatchBank,a0",\n'
        '        "    adda.w  d0,a0",\n'
        '        "    move.b  25(a0),d1",\n'
        '        "    move.b  #$B4,d0",\n'
        '        "    jsr     YMWrite0",\n'
        '        "    move.b  #$B5,d0",\n'
        '        "    jsr     YMWrite0",\n'
        '        "    move.b  #$B6,d0",\n'
        '        "    jsr     YMWrite0",\n',
        '        "    tst.w   RAM_VIB_HELD",\n'
        '        "    beq.w   .VibDone",\n'
        '        "    clr.w   RAM_VIB_HELD",\n'
        '        "    jsr     ApplyGlobalLFO        ; Restore LFO speed (or Auto Vibrato rate) after whammy release",\n'
        '        "    move.w  RAM_INST_IDX,d0",\n'
        '        "    mulu.w  #26,d0",\n'
        '        "    lea     FMPatchBank,a0",\n'
        '        "    adda.w  d0,a0",\n'
        '        "    move.b  25(a0),d1",\n'
        '        "    jsr     ApplyAutoVibB4      ; Restore opt-in AUTO VIBRATO depth on whammy release",\n'
        '        "    move.b  #$B4,d0",\n'
        '        "    jsr     YMWrite0",\n'
        '        "    move.b  #$B5,d0",\n'
        '        "    jsr     YMWrite0",\n'
        '        "    move.b  #$B6,d0",\n'
        '        "    jsr     YMWrite0",\n',
        "whammy release ApplyAutoVibB4",
    )

    # 6. Menu navigation & dispatch (Row 19 = AUTO VIBRATO, Row 20 = RESET ALL, Row 21 = EXIT MENU)
    g = patch_once(
        g,
        '        "    move.w  #20,RAM_MENU_ROW      ; Wrap top -> Row 20 (EXIT MENU)",\n'
        '        "    bra.w   .HsiRedraw",\n'
        '        ".HsiNoUp:",\n'
        '        "    btst    #1,d2",\n'
        '        "    beq.w   .HsiNoDn",\n'
        '        "    addq.w  #1,RAM_MENU_ROW",\n'
        '        "    cmpi.w  #21,RAM_MENU_ROW      ; 21 rows total (0..20)",\n',
        '        "    move.w  #21,RAM_MENU_ROW      ; Wrap top -> Row 21 (EXIT MENU)",\n'
        '        "    bra.w   .HsiRedraw",\n'
        '        ".HsiNoUp:",\n'
        '        "    btst    #1,d2",\n'
        '        "    beq.w   .HsiNoDn",\n'
        '        "    addq.w  #1,RAM_MENU_ROW",\n'
        '        "    cmpi.w  #22,RAM_MENU_ROW      ; 22 rows total (0..21)",\n',
        "menu row bounds 21 -> 22",
    )

    g = patch_once(
        g,
        '        "    cmpi.w  #19,d0                  ; Row 19: RESET ALL restores all factory defaults",\n'
        '        "    beq.w   .HsiResetAll",\n'
        '        "    cmpi.w  #20,d0                  ; Row 20: EXIT MENU closes overlay cleanly",\n'
        '        "    beq.w   .HsiClose",\n'
        '        "    rts",\n',
        '        "    cmpi.w  #19,d0                  ; Row 19: AUTO VIBRATO (0=OFF/WHAMMY, 1=SUBTLE, 2=LUSH, 3=DEEP)",\n'
        '        "    beq.w   .EditAutoVib",\n'
        '        "    cmpi.w  #20,d0                  ; Row 20: RESET ALL restores all factory defaults",\n'
        '        "    beq.w   .HsiResetAll",\n'
        '        "    cmpi.w  #21,d0                  ; Row 21: EXIT MENU closes overlay cleanly",\n'
        '        "    beq.w   .HsiClose",\n'
        '        "    rts",\n'
        '        ".EditAutoVib:",\n'
        '        "    add.w   d3,RAM_AUTO_VIB",\n'
        '        "    andi.w  #3,RAM_AUTO_VIB",\n'
        '        "    jsr     ApplyGlobalLFO",\n'
        '        "    bra.w   .HsiRedraw",\n',
        "HandleSettingsInput Row 19 AUTO VIBRATO",
    )

    # 7. RESET ALL clears RAM_AUTO_VIB back to 0 (OFF / WHAMMY)
    g = patch_once(
        g,
        '        "    clr.w   RAM_PNO_WARP        ; Restore default PNO WARP = 0 (OFF / NORMAL)",\n',
        '        "    clr.w   RAM_PNO_WARP        ; Restore default PNO WARP = 0 (OFF / NORMAL)",\n'
        '        "    clr.w   RAM_AUTO_VIB        ; Restore default AUTO VIBRATO = 0 (OFF / WHAMMY)",\n',
        "RESET ALL RAM_AUTO_VIB",
    )

    # 8. ApplyGlobalLFO + ApplyAutoVibB4 helpers (with explicit 'even' alignment guard)
    g = patch_once(
        g,
        '        "ApplyGlobalLFO:",\n'
        '        "    move.w  RAM_LFO_SPEED,d0",\n'
        '        "    lea     LfoRegTable,a0",\n'
        '        "    clr.w   d1",\n'
        '        "    move.b  (a0,d0.w),d1",\n'
        '        "    move.b  #$22,d0",\n'
        '        "    jsr     YMWrite0",\n'
        '        "    rts",\n'
        '        "LfoRegTable: dc.b $00,$08,$0B,$0D,$0F,0",\n',
        '        "ApplyGlobalLFO:",\n'
        '        "    tst.w   RAM_AUTO_VIB",\n'
        '        "    beq.w   .AglUseSpeed",\n'
        '        "    move.b  #$22,d0",\n'
        '        "    move.b  #$08,d1             ; Gentle 3.98 Hz LFO rate when AUTO VIBRATO is active",\n'
        '        "    jsr     YMWrite0",\n'
        '        "    rts",\n'
        '        ".AglUseSpeed:",\n'
        '        "    move.w  RAM_LFO_SPEED,d0",\n'
        '        "    lea     LfoRegTable,a0",\n'
        '        "    clr.w   d1",\n'
        '        "    move.b  (a0,d0.w),d1",\n'
        '        "    move.b  #$22,d0",\n'
        '        "    jsr     YMWrite0",\n'
        '        "    rts",\n'
        '        "LfoRegTable: dc.b $00,$08,$0B,$0D,$0F,0",\n'
        '        "ApplyAutoVibB4:",\n'
        '        "    move.w  RAM_AUTO_VIB,d0",\n'
        '        "    beq.w   .AvbDone            ; 0 = OFF (WHAMMY): preserve patch $B4 verbatim",\n'
        '        "    andi.b  #$C0,d1             ; Preserve Left/Right stereo panning bits ($80/$40/$C0)",\n'
        '        "    lea     AutoVibB4Table,a2",\n'
        '        "    or.b    (a2,d0.w),d1        ; Apply SUBTLE (FMS=2), LUSH (AMS=1,FMS=4), or DEEP (AMS=2,FMS=6)",\n'
        '        ".AvbDone:",\n'
        '        "    rts",\n'
        '        "AutoVibB4Table: dc.b $00,$02,$14,$26",\n'
        '        "    even",\n',
        "ApplyGlobalLFO & ApplyAutoVibB4",
    )
    # 9. DrawSettingsOverlay Row 19..21 + footer shift by 1 row (VDP Row 27 bottom border)
    g = patch_once(
        g,
        '        "    cmpi.w  #19,d6                  ; Row 19: RESET ALL value string",\n'
        '        "    beq.w   .ValResetRow",\n'
        '        "    lea     ValExitTxt,a0           ; Row 20: EXIT MENU value string",\n'
        '        "    moveq   #12,d1",\n'
        '        "    jsr     PrintMenuStr",\n'
        '        "    bra.w   .RowEnd",\n',
        '        "    cmpi.w  #19,d6                  ; Row 19: AUTO VIBRATO value string",\n'
        '        "    beq.w   .ValAutoVibRow",\n'
        '        "    cmpi.w  #20,d6                  ; Row 20: RESET ALL value string",\n'
        '        "    beq.w   .ValResetRow",\n'
        '        "    lea     ValExitTxt,a0           ; Row 21: EXIT MENU value string",\n'
        '        "    moveq   #12,d1",\n'
        '        "    jsr     PrintMenuStr",\n'
        '        "    bra.w   .RowEnd",\n'
        '        ".ValAutoVibRow:",\n'
        '        "    move.w  RAM_AUTO_VIB,d0",\n'
        '        "    andi.w  #3,d0",\n'
        '        "    mulu.w  #13,d0",\n'
        '        "    lea     ValAutoVibNames,a0",\n'
        '        "    adda.w  d0,a0",\n'
        '        "    moveq   #12,d1",\n'
        '        "    jsr     PrintMenuStr",\n'
        '        "    bra.w   .RowEnd",\n',
        "DrawSettingsOverlay Row 19..21 dispatch",
    )

    g = patch_once(
        g,
        '        "    addq.w  #1,d6",\n'
        '        "    cmpi.w  #21,d6              ; 21 rows total (VDP rows 3..23)",\n'
        '        "    blt.w   .MenuRowLp",\n'
        '        "    move.w  #(24*64+4)*2,d1     ; Row 24: Horizontal divider above P1/P2 footer",\n'
        '        "    jsr     SetPlaneB",\n'
        '        "    move.w  #$A06B,VDP_DATA",\n'
        '        "    moveq   #29,d0",\n'
        '        ".Div2:",\n'
        '        "    move.w  #$A06F,VDP_DATA",\n'
        '        "    dbf     d0,.Div2",\n'
        '        "    move.w  #$A06C,VDP_DATA",\n'
        '        "    move.w  #(25*64+4)*2,d1     ; Row 25: Live P1/P2 port monitor & [NTSC]/[PAL] tag",\n'
        '        "    jsr     SetPlaneB",\n'
        '        "    move.w  #$A06B,VDP_DATA",\n'
        '        "    lea     PortP1Txt,a0",\n'
        '        "    move.w  #$A000,d3",\n'
        '        "    moveq   #3,d1",\n'
        '        "    jsr     PrintMenuStr",\n'
        '        "    move.w  RAM_PAD_CUR,d2",\n'
        '        "    jsr     PrintHexByteB",\n'
        '        "    move.w  #$A07D,VDP_DATA",\n'
        '        "    move.w  RAM_PAD1_6CUR,d2",\n'
        '        "    jsr     PrintHexByteB",\n'
        '        "    lea     PortP2Txt,a0",\n'
        '        "    moveq   #5,d1",\n'
        '        "    jsr     PrintMenuStr",\n'
        '        "    move.w  RAM_PAD2_CUR,d2",\n'
        '        "    jsr     PrintHexByteB",\n'
        '        "    move.w  #$A07D,VDP_DATA",\n'
        '        "    move.w  RAM_PAD2_6CUR,d2",\n'
        '        "    jsr     PrintHexByteB",\n'
        '        "    lea     Footer60Tag,a0",\n'
        '        "    tst.w   RAM_IS_PAL",\n'
        '        "    beq.w   .FtHz",\n'
        '        "    lea     Footer50Tag,a0",\n'
        '        ".FtHz:",\n'
        '        "    moveq   #9,d1",\n'
        '        "    jsr     PrintMenuStr",\n'
        '        "    move.w  #$A06C,VDP_DATA",\n'
        '        "    move.w  #(26*64+4)*2,d1     ; Row 26: Connected bottom border (leaves Row 27 free)",\n',
        '        "    addq.w  #1,d6",\n'
        '        "    cmpi.w  #22,d6              ; 22 rows total (VDP rows 3..24)",\n'
        '        "    blt.w   .MenuRowLp",\n'
        '        "    move.w  #(25*64+4)*2,d1     ; Row 25: Horizontal divider above P1/P2 footer",\n'
        '        "    jsr     SetPlaneB",\n'
        '        "    move.w  #$A06B,VDP_DATA",\n'
        '        "    moveq   #29,d0",\n'
        '        ".Div2:",\n'
        '        "    move.w  #$A06F,VDP_DATA",\n'
        '        "    dbf     d0,.Div2",\n'
        '        "    move.w  #$A06C,VDP_DATA",\n'
        '        "    move.w  #(26*64+4)*2,d1     ; Row 26: Live P1/P2 port monitor & [NTSC]/[PAL] tag",\n'
        '        "    jsr     SetPlaneB",\n'
        '        "    move.w  #$A06B,VDP_DATA",\n'
        '        "    lea     PortP1Txt,a0",\n'
        '        "    move.w  #$A000,d3",\n'
        '        "    moveq   #3,d1",\n'
        '        "    jsr     PrintMenuStr",\n'
        '        "    move.w  RAM_PAD_CUR,d2",\n'
        '        "    jsr     PrintHexByteB",\n'
        '        "    move.w  #$A07D,VDP_DATA",\n'
        '        "    move.w  RAM_PAD1_6CUR,d2",\n'
        '        "    jsr     PrintHexByteB",\n'
        '        "    lea     PortP2Txt,a0",\n'
        '        "    moveq   #5,d1",\n'
        '        "    jsr     PrintMenuStr",\n'
        '        "    move.w  RAM_PAD2_CUR,d2",\n'
        '        "    jsr     PrintHexByteB",\n'
        '        "    move.w  #$A07D,VDP_DATA",\n'
        '        "    move.w  RAM_PAD2_6CUR,d2",\n'
        '        "    jsr     PrintHexByteB",\n'
        '        "    lea     Footer60Tag,a0",\n'
        '        "    tst.w   RAM_IS_PAL",\n'
        '        "    beq.w   .FtHz",\n'
        '        "    lea     Footer50Tag,a0",\n'
        '        ".FtHz:",\n'
        '        "    moveq   #9,d1",\n'
        '        "    jsr     PrintMenuStr",\n'
        '        "    move.w  #$A06C,VDP_DATA",\n'
        '        "    move.w  #(27*64+4)*2,d1     ; Row 27: Connected bottom border",\n',
        "DrawSettingsOverlay 22 rows + VDP row 27 bottom border",
    )

    # 10. MenuLabels (14 bytes/row) & ValAutoVibNames (13 bytes/row)
    g = patch_once(
        g,
        "\"MenuLabels:     dc.b 'HARM INT   :  ','ROOT COLOR :  ','PCM DELAY  :  ','PCM PRIO   :  ','PCM TUNE K :  ','PAL 60HZ   :  ','RING CHIME :  ','LFO VIBRATO:  ','ARP PATTERN:  ','STEREO PAN :  ','TEMPERAMENT:  ','TEMP KEY   :  ','MENU A BTN :  ','VISUAL MODE:  ','NUT BAR    :  ','P1 A/B/C   :  ','EXT INST   :  ','GTR WARP   :  ','PNO WARP   :  ','RESET ALL  :  ','EXIT MENU  :  '\",",
        "\"MenuLabels:     dc.b 'HARM INT   :  ','ROOT COLOR :  ','PCM DELAY  :  ','PCM PRIO   :  ','PCM TUNE K :  ','PAL 60HZ   :  ','RING CHIME :  ','LFO VIBRATO:  ','ARP PATTERN:  ','STEREO PAN :  ','TEMPERAMENT:  ','TEMP KEY   :  ','MENU A BTN :  ','VISUAL MODE:  ','NUT BAR    :  ','P1 A/B/C   :  ','EXT INST   :  ','GTR WARP   :  ','PNO WARP   :  ','AUTO VIBRATO: ','RESET ALL  :  ','EXIT MENU  :  '\",",
        "MenuLabels AUTO VIBRATO",
    )

    g = patch_once(
        g,
        "\"ValOpWarpNames: dc.b 'OFF (NORMAL) ','MYST         ','ALIEN        ','DRIFT        '\",",
        "\"ValOpWarpNames: dc.b 'OFF (NORMAL) ','MYST         ','ALIEN        ','DRIFT        '\",\n"
        "        \"ValAutoVibNames:dc.b 'OFF (WHAMMY) ','SUBTLE       ','LUSH         ','DEEP         '\",",
        "ValAutoVibNames",
    )

    out_src = head_v271 + BEGIN_GEN + g + END_GEN + tail_v271

    new_head, new_rest = out_src.split(BEGIN_GEN, 1)
    _, new_tail = new_rest.split(END_GEN, 1)
    assert new_head == head_v271, "PDF/Book parity check failed against v271!"
    assert new_tail == tail_v271, "CLI/main parity check failed against v271!"

    with open(DST_PY, "w", encoding="utf-8") as f:
        f.write(out_src)

    py_compile.compile(DST_PY, doraise=True)
    verify_vasm_and_build(DST_PY)
    print(f"SUCCESS: Generated & verified {DST_PY} -> 12_tone_torus_v272_cc0.bin")


if __name__ == "__main__":
    main()
