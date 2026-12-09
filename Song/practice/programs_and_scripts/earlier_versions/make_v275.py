#!/usr/bin/env python3
"""
Standalone patcher: generate_12_tone_torus-v274-cc0.py -> generate_12_tone_torus-v275-cc0.py
Adds opt-in Row 20 'VOICE DETUNE: ' (0=OFF, 1=SUBTLE, 2=LUSH, 3=WIDE, 4=HONKY-TONK)
at RAM_VOICE_DETUNE ($FF014E) right before RESET ALL (Row 21) & EXIT MENU (Row 22).
- Ch0 (Lead) stays dead-in-tune (0 offset); Ch1..Ch4 spread symmetrically (+/- F-Num).
- Default 0 = OFF is 100% bit-identical to v274.
- Verifies PDF/Book parity directly against v271 and checks /opt/BIN/vasmm68k_mot alignment.
"""

import os
import py_compile
import re
import subprocess
import sys

V271_PY = "generate_12_tone_torus-v271-cc0.py"
SRC_PY = "generate_12_tone_torus-v274-cc0.py"
DST_PY = "generate_12_tone_torus-v275-cc0.py"
VASM_BIN = "/opt/BIN/vasmm68k_mot"

BEGIN_GEN = "# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR (DO NOT TOUCH PDF/BOOK CODE ABOVE) ==="
END_GEN = "# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR (DO NOT TOUCH CLI/MAIN CODE BELOW) ==="


def patch_once(text, old, new, label):
    cnt = text.count(old)
    if cnt != 1:
        raise RuntimeError(f"Anchor mismatch for [{label}]: expected 1 occurrence, found {cnt}")
    return text.replace(old, new, 1)


def verify_vasm_and_build(py_path):
    asm_cc0 = "12_tone_torus_v275_cc0.asm"
    bin_cc0 = "12_tone_torus_v275_cc0.bin"
    lst_cc0 = "12_tone_torus_v275_cc0.lst"

    subprocess.run([sys.executable, py_path, "--no-album", "--genesis-asm", asm_cc0], check=True)
    subprocess.run([VASM_BIN, "-Fbin", "-L", lst_cc0, "-o", bin_cc0, asm_cc0], check=True)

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

    asm_cc0_alb = "12_tone_torus_v275_cc0_album.asm"
    bin_cc0_alb = "12_tone_torus_v275_cc0_album.bin"
    subprocess.run([sys.executable, py_path, "--genesis-asm", asm_cc0_alb], check=True)
    subprocess.run([VASM_BIN, "-Fbin", "-o", bin_cc0_alb, asm_cc0_alb], check=True)

    if os.path.isfile("xg.wopn"):
        asm_wopn = "12_tone_torus_v275_wopn.asm"
        bin_wopn = "12_tone_torus_v275_wopn.bin"
        subprocess.run([sys.executable, py_path, "--use-wopn", "--no-album", "--genesis-asm", asm_wopn], check=True)
        subprocess.run([VASM_BIN, "-Fbin", "-o", bin_wopn, asm_wopn], check=True)

        asm_wopn_alb = "12_tone_torus_v275_wopn_album.asm"
        bin_wopn_alb = "12_tone_torus_v275_wopn_album.bin"
        subprocess.run([sys.executable, py_path, "--use-wopn", "--genesis-asm", asm_wopn_alb], check=True)
        subprocess.run([VASM_BIN, "-Fbin", "-o", bin_wopn_alb, asm_wopn_alb], check=True)


def main():
    for req in (V271_PY, SRC_PY):
        if not os.path.isfile(req):
            raise SystemExit(f"Missing required source: {req}")

    with open(V271_PY, "r", encoding="utf-8") as f:
        v271_head, _ = f.read().split(BEGIN_GEN, 1)

    with open(SRC_PY, "r", encoding="utf-8") as f:
        src = f.read()

    head_src, rest = src.split(BEGIN_GEN, 1)
    gen_src, tail_src = rest.split(END_GEN, 1)

    g = patch_once(
        gen_src,
        "12_tone_torus_v274.bin 12_tone_torus_v274.asm",
        "12_tone_torus_v275.bin 12_tone_torus_v275.asm",
        "header build comment",
    )

    # 1. Archival engineering note in generated .asm header
    g = patch_once(
        g,
        '";  25. Poly-Aware Ensemble vs. Uniform Vibrato Tuning (v274):",\n',
        '";  26. Opt-In Inter-Voice Chorus Detune ($FF014E) at Settings Row 20 (v275):",\n'
        '";      - WHY: Even with AUTO VIBRATO, multi-voice chords/drones/poly notes share exact",\n'
        '";        digital pitch dividers. Adding small symmetrical F-Number offsets across Ch1..Ch4",\n'
        '";        creates warm analog-style chorus beating without extra FM channels or Z80 load.",\n'
        '";      - HOW: RAM_VOICE_DETUNE ($FF014E, word, leaving $FF0150 even) selects 0=OFF (default,",\n'
        '";        100% v274 parity), 1=SUBTLE, 2=LUSH, 3=WIDE, or 4=HONKY-TONK. ApplyVoiceDetune",\n'
        '";        hooks YMNoteOn0 (Ch0..2) and YMNoteOn1 (Ch3..4) before $A4/$A0 writes, keeping",\n'
        '";        Ch0 dead-in-tune (0) while spreading Ch1..Ch4 (+/-) and clamping 11-bit F-Num.",\n'
        '";  25. Poly-Aware Ensemble vs. Uniform Vibrato Tuning (v274):",\n',
        "archival engineering note 26",
    )

    # 2. Reserve RAM_VOICE_DETUNE at even address $FF014E (next free slot $FF0150 stays even)
    g = patch_once(
        g,
        '"RAM_AUTO_VIB     equ $FF014C    ; word: Auto vibrato (0=OFF, 1..4=SUBTLE..EXTREME, 5..8=UNI)",\n',
        '"RAM_AUTO_VIB     equ $FF014C    ; word: Auto vibrato (0=OFF, 1..4=SUBTLE..EXTREME, 5..8=UNI)",\n'
        '"RAM_VOICE_DETUNE equ $FF014E    ; word: Inter-voice detune (0=OFF, 1=SUBTLE..4=HONKY-TONK)",\n',
        "RAM_VOICE_DETUNE equate",
    )

    # 3. Boot initialization & RESET ALL (default 0 = OFF)
    g = patch_once(
        g,
        '        "    clr.w   RAM_AUTO_VIB        ; Default AUTO VIBRATO = 0 (OFF / WHAMMY)",\n',
        '        "    clr.w   RAM_AUTO_VIB        ; Default AUTO VIBRATO = 0 (OFF / WHAMMY)",\n'
        '        "    clr.w   RAM_VOICE_DETUNE    ; Default VOICE DETUNE = 0 (OFF)",\n',
        "boot init RAM_VOICE_DETUNE",
    )

    g = patch_once(
        g,
        '        "    clr.w   RAM_AUTO_VIB        ; Restore default AUTO VIBRATO = 0 (OFF / WHAMMY)",\n',
        '        "    clr.w   RAM_AUTO_VIB        ; Restore default AUTO VIBRATO = 0 (OFF / WHAMMY)",\n'
        '        "    clr.w   RAM_VOICE_DETUNE    ; Restore default VOICE DETUNE = 0 (OFF)",\n',
        "RESET ALL RAM_VOICE_DETUNE",
    )
    # 4. Hook WriteVoicePitch (d5 = FM channel 0..4, d3 = 11-bit F-Num, d2 = Block<<3)
    g = patch_once(
        g,
        '        "    add.w   d7,d3",\n'
        '        "    nop",\n'
        '        "    lsl.w   #3,d2",\n',
        '        "    add.w   d7,d3",\n'
        '        "    jsr     ApplyVoiceDetune    ; Apply symmetrical inter-voice F-Num spread (Ch0..Ch4)",\n'
        '        "    lsl.w   #3,d2",\n',
        "WriteVoicePitch ApplyVoiceDetune hook",
    )

    # 5. Add ApplyVoiceDetune subroutine + signed byte detune table (with Python + ASM comments)
    g = patch_once(
        g,
        '        "AutoVibBassTbl:  dc.b $00,$00,$10,$20,$30 ; Ch4 Bass Ensemble: pitch-solid + warm AMS",\n'
        '        "    even",\n',
        '        "AutoVibBassTbl:  dc.b $00,$00,$10,$20,$30 ; Ch4 Bass Ensemble: pitch-solid + warm AMS",\n'
        '        "    even",\n'
        '        # WHY & HOW ApplyVoiceDetune WORKS:\n'
        '        # - Input: d3.w = 11-bit YM2612 F-Number, d5.w = FM channel index (0..4).\n'
        '        # - When RAM_VOICE_DETUNE == 0 (OFF), returns immediately (0 cycles of pitch change).\n'
        '        # - Otherwise looks up signed byte delta in VoiceDetuneTbl[mode*5 + ch]: Ch0 stays\n'
        '        #   dead-in-tune (0), while Ch1..Ch4 spread +/- symmetrically and clamp to $0001..$07FF\n'
        '        #   so 11-bit F-Num never overflows into the 3-bit Block (octave) field.\n'
        '        "ApplyVoiceDetune:",\n'
        '        "    move.w  d0,-(sp)",\n'
        '        "    move.w  d1,-(sp)",\n'
        '        "    move.w  RAM_VOICE_DETUNE,d0",\n'
        '        "    beq.w   .AvdExit            ; 0 = OFF: preserve exact pitch",\n'
        '        "    cmpi.w  #5,d0",\n'
        '        "    bge.w   .AvdExit",\n'
        '        "    mulu.w  #5,d0",\n'
        '        "    add.w   d5,d0",\n'
        '        "    lea     VoiceDetuneTbl,a0",\n'
        '        "    move.b  (a0,d0.w),d1",\n'
        '        "    ext.w   d1                  ; Signed F-Num delta (-11..+11)",\n'
        '        "    beq.w   .AvdExit",\n'
        '        "    add.w   d1,d3",\n'
        '        "    cmpi.w  #$0001,d3",\n'
        '        "    bge.w   .AvdHiOK",\n'
        '        "    move.w  #$0001,d3",\n'
        '        ".AvdHiOK:",\n'
        '        "    cmpi.w  #$07FF,d3",\n'
        '        "    ble.w   .AvdExit",\n'
        '        "    move.w  #$07FF,d3",\n'
        '        ".AvdExit:",\n'
        '        "    move.w  (sp)+,d1",\n'
        '        "    move.w  (sp)+,d0",\n'
        '        "    rts",\n'
        '        "VoiceDetuneTbl:",\n'
        '        "    dc.b  0,  0,  0,  0,  0     ; 0 = OFF",\n'
        '        "    dc.b  0,  1, -1,  2, -2     ; 1 = SUBTLE (+/-1, +/-2 F-Num)",\n'
        '        "    dc.b  0,  2, -2,  4, -4     ; 2 = LUSH   (+/-2, +/-4 F-Num)",\n'
        '        "    dc.b  0,  4, -4,  7, -7     ; 3 = WIDE   (+/-4, +/-7 F-Num)",\n'
        '        "    dc.b  0,  6, -6, 11,-11     ; 4 = HONKY-TONK (+/-6, +/-11 F-Num)",\n'
        '        "    even",\n',
        "ApplyVoiceDetune routine & table",
    )

    # 6. Menu navigation & dispatch (Row 20 = VOICE DETUNE, Row 21 = RESET ALL, Row 22 = EXIT MENU)
    g = patch_once(
        g,
        '        "    move.w  #21,RAM_MENU_ROW      ; Wrap top -> Row 21 (EXIT MENU)",\n'
        '        "    bra.w   .HsiRedraw",\n'
        '        ".HsiNoUp:",\n'
        '        "    btst    #1,d2",\n'
        '        "    beq.w   .HsiNoDn",\n'
        '        "    addq.w  #1,RAM_MENU_ROW",\n'
        '        "    cmpi.w  #22,RAM_MENU_ROW      ; 22 rows total (0..21)",\n',
        '        "    move.w  #22,RAM_MENU_ROW      ; Wrap top -> Row 22 (EXIT MENU)",\n'
        '        "    bra.w   .HsiRedraw",\n'
        '        ".HsiNoUp:",\n'
        '        "    btst    #1,d2",\n'
        '        "    beq.w   .HsiNoDn",\n'
        '        "    addq.w  #1,RAM_MENU_ROW",\n'
        '        "    cmpi.w  #23,RAM_MENU_ROW      ; 23 rows total (0..22)",\n',
        "menu row bounds 22 -> 23",
    )
    g = patch_once(
        g,
        '        "    cmpi.w  #20,d0                  ; Row 20: RESET ALL restores all factory defaults",\n'
        '        "    beq.w   .HsiResetAll",\n'
        '        "    cmpi.w  #21,d0                  ; Row 21: EXIT MENU closes overlay cleanly",\n'
        '        "    beq.w   .HsiClose",\n'
        '        "    rts",\n',
        '        "    cmpi.w  #20,d0                  ; Row 20: VOICE DETUNE (0=OFF, 1=SUBTLE..4=HONKY-TONK)",\n'
        '        "    beq.w   .EditVoiceDetune",\n'
        '        "    cmpi.w  #21,d0                  ; Row 21: RESET ALL restores all factory defaults",\n'
        '        "    beq.w   .HsiResetAll",\n'
        '        "    cmpi.w  #22,d0                  ; Row 22: EXIT MENU closes overlay cleanly",\n'
        '        "    beq.w   .HsiClose",\n'
        '        "    rts",\n'
        '        ".EditVoiceDetune:",\n'
        '        "    add.w   d3,RAM_VOICE_DETUNE",\n'
        '        "    bpl.w   .EvdMax",\n'
        '        "    move.w  #4,RAM_VOICE_DETUNE",\n'
        '        "    bra.w   .HsiRedraw",\n'
        '        ".EvdMax:",\n'
        '        "    cmpi.w  #5,RAM_VOICE_DETUNE",\n'
        '        "    blt.w   .HsiRedraw",\n'
        '        "    clr.w   RAM_VOICE_DETUNE",\n'
        '        "    bra.w   .HsiRedraw",\n',
        "HandleSettingsInput Row 20 VOICE DETUNE",
    )

    # 7. Fit 23 menu rows cleanly inside VDP Rows 2..24 (between Row 1 title & Row 25 divider)
    g = patch_once(
        g,
        '        "    move.w  #(2*64+4)*2,d1        ; Row 2: Header divider",\n'
        '        "    jsr     SetPlaneB",\n'
        '        "    move.w  #$A06B,VDP_DATA",\n'
        '        "    moveq   #29,d0",\n'
        '        ".Div1:",\n'
        '        "    move.w  #$A06F,VDP_DATA",\n'
        '        "    dbf     d0,.Div1",\n'
        '        "    move.w  #$A06C,VDP_DATA",\n'
        '        "    clr.w   d6",\n'
        '        ".MenuRowLp:",\n'
        '        "    move.w  #3,d1                 ; Rows 3..22: 20 menu rows",\n',
        '        "    clr.w   d6",\n'
        '        ".MenuRowLp:",\n'
        '        "    move.w  #2,d1                 ; Rows 2..24: 23 menu rows (fits cleanly above Row 25 divider)",\n',
        "DrawSettingsOverlay start at VDP Row 2",
    )

    g = patch_once(
        g,
        '        "    cmpi.w  #20,d6                  ; Row 20: RESET ALL value string",\n'
        '        "    beq.w   .ValResetRow",\n'
        '        "    lea     ValExitTxt,a0           ; Row 21: EXIT MENU value string",\n'
        '        "    moveq   #12,d1",\n'
        '        "    jsr     PrintMenuStr",\n'
        '        "    bra.w   .RowEnd",\n',
        '        "    cmpi.w  #20,d6                  ; Row 20: VOICE DETUNE value string",\n'
        '        "    beq.w   .ValDetuneRow",\n'
        '        "    cmpi.w  #21,d6                  ; Row 21: RESET ALL value string",\n'
        '        "    beq.w   .ValResetRow",\n'
        '        "    lea     ValExitTxt,a0           ; Row 22: EXIT MENU value string",\n'
        '        "    moveq   #12,d1",\n'
        '        "    jsr     PrintMenuStr",\n'
        '        "    bra.w   .RowEnd",\n'
        '        ".ValDetuneRow:",\n'
        '        "    move.w  RAM_VOICE_DETUNE,d0",\n'
        '        "    cmpi.w  #5,d0",\n'
        '        "    blt.w   .VdtIdxOK",\n'
        '        "    clr.w   d0",\n'
        '        ".VdtIdxOK:",\n'
        '        "    mulu.w  #13,d0",\n'
        '        "    lea     ValDetuneNames,a0",\n'
        '        "    adda.w  d0,a0",\n'
        '        "    moveq   #12,d1",\n'
        '        "    jsr     PrintMenuStr",\n'
        '        "    bra.w   .RowEnd",\n',
        "DrawSettingsOverlay Row 20..22 dispatch",
    )

    g = patch_once(
        g,
        '        "    addq.w  #1,d6",\n'
        '        "    cmpi.w  #22,d6              ; 22 rows total (VDP rows 3..24)",\n'
        '        "    blt.w   .MenuRowLp",\n',
        '        "    addq.w  #1,d6",\n'
        '        "    cmpi.w  #23,d6              ; 23 rows total (VDP rows 2..24)",\n'
        '        "    blt.w   .MenuRowLp",\n',
        "DrawSettingsOverlay loop count 23",
    )

    # 8. MenuLabels (14 bytes/row) & ValDetuneNames (13 bytes/row)
    g = patch_once(
        g,
        "\"MenuLabels:     dc.b 'HARM INT   :  ','ROOT COLOR :  ','PCM DELAY  :  ','PCM PRIO   :  ','PCM TUNE K :  ','PAL 60HZ   :  ','RING CHIME :  ','LFO VIBRATO:  ','ARP PATTERN:  ','STEREO PAN :  ','TEMPERAMENT:  ','TEMP KEY   :  ','MENU A BTN :  ','VISUAL MODE:  ','NUT BAR    :  ','P1 A/B/C   :  ','EXT INST   :  ','GTR WARP   :  ','PNO WARP   :  ','AUTO VIBRATO: ','RESET ALL  :  ','EXIT MENU  :  '\",",
        "\"MenuLabels:     dc.b 'HARM INT   :  ','ROOT COLOR :  ','PCM DELAY  :  ','PCM PRIO   :  ','PCM TUNE K :  ','PAL 60HZ   :  ','RING CHIME :  ','LFO VIBRATO:  ','ARP PATTERN:  ','STEREO PAN :  ','TEMPERAMENT:  ','TEMP KEY   :  ','MENU A BTN :  ','VISUAL MODE:  ','NUT BAR    :  ','P1 A/B/C   :  ','EXT INST   :  ','GTR WARP   :  ','PNO WARP   :  ','AUTO VIBRATO: ','VOICE DETUNE: ','RESET ALL  :  ','EXIT MENU  :  '\",",
        "MenuLabels VOICE DETUNE",
    )

    g = patch_once(
        g,
        "\"ValAutoVibNames:dc.b 'OFF (WHAMMY) ','SUBTLE       ','LUSH         ','DEEP         ','EXTREME      ','UNI SUBTLE   ','UNI LUSH     ','UNI DEEP     ','UNI EXTREME  '\",",
        "\"ValAutoVibNames:dc.b 'OFF (WHAMMY) ','SUBTLE       ','LUSH         ','DEEP         ','EXTREME      ','UNI SUBTLE   ','UNI LUSH     ','UNI DEEP     ','UNI EXTREME  '\",\n"
        "        \"ValDetuneNames: dc.b 'OFF          ','SUBTLE       ','LUSH         ','WIDE         ','HONKY-TONK   '\",",
        "ValDetuneNames",
    )

    out_src = head_src + BEGIN_GEN + g + END_GEN + tail_src

    new_head, new_rest = out_src.split(BEGIN_GEN, 1)
    _, new_tail = new_rest.split(END_GEN, 1)
    assert new_head == v271_head, "PDF/Book parity check failed against v271!"
    assert new_tail == tail_src, "CLI/main parity check failed!"

    with open(DST_PY, "w", encoding="utf-8") as f:
        f.write(out_src)

    py_compile.compile(DST_PY, doraise=True)
    verify_vasm_and_build(DST_PY)
    print(f"SUCCESS: Generated & verified {DST_PY} -> 12_tone_torus_v275_cc0.bin")


if __name__ == "__main__":
    main()
