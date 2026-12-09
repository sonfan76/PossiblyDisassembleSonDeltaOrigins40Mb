#!/usr/bin/env python3
"""
Standalone patcher: generate_12_tone_torus-v275-cc0.py -> generate_12_tone_torus-v276-cc0.py
Expands Row 20 'VOICE DETUNE: ' (RAM_VOICE_DETUNE $FF014E) from 5 modes (0..4) to 7 non-redundant modes (0..6):
  0=OFF, 1=SUBTLE, 2=LUSH, 3=WIDE, 4=HONKY-TONK,
  5=ANALOG DRIFT (pure per-note RNG VCO pitch drift -2..+2 F-Num),
  6=LUSH+DRIFT (static LUSH chorus +/-2,+/-4 + per-note RNG VCO drift).
- Zero extra RAM bytes (stateless XOR-shift mix of RAM_VBL_CNT + F-Num + FM channel).
- Full Python + 68k ASM how/why comments + strict PDF/Book parity check against v271.
"""

import os
import py_compile
import re
import subprocess
import sys

V271_PY = "generate_12_tone_torus-v271-cc0.py"
SRC_PY = "generate_12_tone_torus-v275-cc0.py"
DST_PY = "generate_12_tone_torus-v276-cc0.py"
VASM_BIN = "/opt/BIN/vasmm68k_mot"

BEGIN_GEN = "# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR (DO NOT TOUCH PDF/BOOK CODE ABOVE) ==="
END_GEN = "# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR (DO NOT TOUCH CLI/MAIN CODE BELOW) ==="


def patch_once(text, old, new, label):
    cnt = text.count(old)
    if cnt != 1:
        raise RuntimeError(f"Anchor mismatch for [{label}]: expected 1 occurrence, found {cnt}")
    return text.replace(old, new, 1)


def verify_vasm_and_build(py_path):
    asm_cc0 = "12_tone_torus_v276_cc0.asm"
    bin_cc0 = "12_tone_torus_v276_cc0.bin"
    lst_cc0 = "12_tone_torus_v276_cc0.lst"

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

    asm_cc0_alb = "12_tone_torus_v276_cc0_album.asm"
    bin_cc0_alb = "12_tone_torus_v276_cc0_album.bin"
    subprocess.run([sys.executable, py_path, "--genesis-asm", asm_cc0_alb], check=True)
    subprocess.run([VASM_BIN, "-Fbin", "-o", bin_cc0_alb, asm_cc0_alb], check=True)

    if os.path.isfile("xg.wopn"):
        asm_wopn = "12_tone_torus_v276_wopn.asm"
        bin_wopn = "12_tone_torus_v276_wopn.bin"
        subprocess.run([sys.executable, py_path, "--use-wopn", "--no-album", "--genesis-asm", asm_wopn], check=True)
        subprocess.run([VASM_BIN, "-Fbin", "-o", bin_wopn, asm_wopn], check=True)

        asm_wopn_alb = "12_tone_torus_v276_wopn_album.asm"
        bin_wopn_alb = "12_tone_torus_v276_wopn_album.bin"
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
        "12_tone_torus_v275.bin 12_tone_torus_v275.asm",
        "12_tone_torus_v276.bin 12_tone_torus_v276.asm",
        "header build comment",
    )

    # 1. Archival engineering note in generated .asm header
    g = patch_once(
        g,
        '";  26. Opt-In Inter-Voice Chorus Detune ($FF014E) at Settings Row 20 (v275):",\n',
        '";  27. Per-Note RNG Analog VCO Drift in VOICE DETUNE ($FF014E) (v276):",\n'
        '";      - WHY: Static channel detunes (1..4) always beat at the exact same starting phase.",\n'
        '";        Vintage analog polysynths (Prophet-5, OB-Xa, CS-80) exhibit slight per-voice thermal",\n'
        '";        pitch drift on every note strike. Adding 5=ANALOG DRIFT and 6=LUSH+DRIFT avoids",\n'
        '";        redundant SUBTLE+DRIFT clutter while giving organic living pitch movement.",\n'
        '";      - HOW: ApplyVoiceDetune mixes RAM_VBL_CNT ($FF0084), current 11-bit F-Num (d3), and FM",\n'
        '";        channel (d5) via shift-XOR to produce a stateless -2..+2 F-Num jitter (-1..+1 on Ch0)",\n'
        '";        using 0 extra RAM bytes and 0 Z80 cycles.",\n'
        '";  26. Opt-In Inter-Voice Chorus Detune ($FF014E) at Settings Row 20 (v275):",\n',
        "archival engineering note 27",
    )

    g = patch_once(
        g,
        '"RAM_VOICE_DETUNE equ $FF014E    ; word: Inter-voice detune (0=OFF, 1=SUBTLE..4=HONKY-TONK)",\n',
        '"RAM_VOICE_DETUNE equ $FF014E    ; word: Voice detune (0=OFF, 1..4=static, 5=ANALOG DRIFT, 6=LUSH+DRIFT)",\n',
        "RAM_VOICE_DETUNE comment",
    )
    # 2. Expand ApplyVoiceDetune with stateless XOR-shift RNG drift for Modes 5 & 6 (full Python + ASM comments)
    g = patch_once(
        g,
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
        '        # WHY & HOW ApplyVoiceDetune WORKS (STATIC SPREAD 1..4 + RNG ANALOG DRIFT 5..6):\n'
        '        # - Input: d3.w = 11-bit YM2612 F-Number, d5.w = FM channel index (0..4).\n'
        '        # - Modes 0..4: Static symmetrical spread from VoiceDetuneTbl (Ch0 stays 0).\n'
        '        # - Mode 5 (ANALOG DRIFT): Pure per-note RNG VCO drift (-2..+2 F-Num; -1..+1 on Ch0).\n'
        '        # - Mode 6 (LUSH+DRIFT): Combines static LUSH chorus (row 2) + per-note RNG drift.\n'
        '        # - Stateless PRNG mixes RAM_VBL_CNT ($FF0084), note F-Num (d3), and channel (d5) via\n'
        '        #   XOR-shift so each note strike breathes organically using 0 extra RAM bytes.\n'
        '        "ApplyVoiceDetune:",\n'
        '        "    move.w  d0,-(sp)",\n'
        '        "    move.w  d1,-(sp)",\n'
        '        "    move.w  RAM_VOICE_DETUNE,d0",\n'
        '        "    beq.w   .AvdExit            ; 0 = OFF: preserve exact pitch",\n'
        '        "    cmpi.w  #7,d0",\n'
        '        "    bge.w   .AvdExit",\n'
        '        "    clr.w   d1                  ; d1 = accumulated signed F-Num delta",\n'
        '        "    cmpi.w  #5,d0               ; Mode 5 = pure ANALOG DRIFT (skip static table)",\n'
        '        "    beq.w   .AvdAddRng",\n'
        '        "    cmpi.w  #6,d0               ; Mode 6 = LUSH+DRIFT (use row 2 static + RNG)",\n'
        '        "    bne.w   .AvdTblLookup",\n'
        '        "    moveq   #2,d0",\n'
        '        ".AvdTblLookup:",\n'
        '        "    mulu.w  #5,d0",\n'
        '        "    add.w   d5,d0",\n'
        '        "    lea     VoiceDetuneTbl,a0",\n'
        '        "    move.b  (a0,d0.w),d1",\n'
        '        "    ext.w   d1                  ; Signed static F-Num delta (-11..+11)",\n'
        '        "    cmpi.w  #5,RAM_VOICE_DETUNE",\n'
        '        "    blt.w   .AvdApplyDelta      ; Modes 1..4: static only",\n'
        '        ".AvdAddRng:                      ; Modes 5..6: add stateless XOR-shift VCO drift",\n'
        '        "    move.w  RAM_VBL_CNT,d0      ; Free-running 60Hz/50Hz hardware VBlank counter",\n'
        '        "    eor.w   d3,d0               ; Mix with note F-Number",\n'
        '        "    ror.w   #5,d0",\n'
        '        "    add.w   d5,d0               ; Decorrelate across FM channels Ch0..Ch4",\n'
        '        "    mulu.w  #25173,d0           ; LCG prime avalanche so consecutive hits vary",\n'
        '        "    lsr.w   #8,d0",\n'
        '        "    tst.w   d5                  ; Keep Ch0 (Lead) extra tight (-1..+1 F-Num)",\n'
        '        "    bne.w   .AvdRngWide",\n'
        '        "    andi.w  #3,d0               ; 0..3 -> map 0->-1, 1->0, 2->0, 3->+1",\n'
        '        "    beq.w   .AvdRngM1",\n'
        '        "    cmpi.w  #3,d0",\n'
        '        "    beq.w   .AvdRngP1",\n'
        '        "    bra.w   .AvdApplyDelta",\n'
        '        ".AvdRngM1:",\n'
        '        "    subq.w  #1,d1",\n'
        '        "    bra.w   .AvdApplyDelta",\n'
        '        ".AvdRngP1:",\n'
        '        "    addq.w  #1,d1",\n'
        '        "    bra.w   .AvdApplyDelta",\n'
        '        ".AvdRngWide:                     ; Ch1..Ch4 get -2..+2 F-Num organic VCO drift",\n'
        '        "    andi.w  #7,d0               ; 0..7 -> -2,-1,0,0,0,0,+1,+2",\n'
        '        "    lea     AnalogDriftRngTbl,a0",\n'
        '        "    move.b  (a0,d0.w),d0",\n'
        '        "    ext.w   d0",\n'
        '        "    add.w   d0,d1",\n'
        '        ".AvdApplyDelta:",\n'
        '        "    tst.w   d1",\n'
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
        '        "AnalogDriftRngTbl:",\n'
        '        "    dc.b -2, -1,  0,  0,  0,  0,  1,  2",\n'
        '        "VoiceDetuneTbl:",\n'
        '        "    dc.b  0,  0,  0,  0,  0     ; 0 = OFF",\n'
        '        "    dc.b  0,  1, -1,  2, -2     ; 1 = SUBTLE (+/-1, +/-2 F-Num)",\n'
        '        "    dc.b  0,  2, -2,  4, -4     ; 2 = LUSH   (+/-2, +/-4 F-Num)",\n'
        '        "    dc.b  0,  4, -4,  7, -7     ; 3 = WIDE   (+/-4, +/-7 F-Num)",\n'
        '        "    dc.b  0,  6, -6, 11,-11     ; 4 = HONKY-TONK (+/-6, +/-11 F-Num)",\n'
        '        "    even",\n',
        "ApplyVoiceDetune 7-mode static + RNG drift",
    )

    # 3. Wrap Row 20 VOICE DETUNE across 0..6 in HandleSettingsInput & DrawSettingsOverlay
    g = patch_once(
        g,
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
        '        ".EditVoiceDetune:",\n'
        '        "    add.w   d3,RAM_VOICE_DETUNE",\n'
        '        "    bpl.w   .EvdMax",\n'
        '        "    move.w  #6,RAM_VOICE_DETUNE",\n'
        '        "    bra.w   .HsiRedraw",\n'
        '        ".EvdMax:",\n'
        '        "    cmpi.w  #7,RAM_VOICE_DETUNE",\n'
        '        "    blt.w   .HsiRedraw",\n'
        '        "    clr.w   RAM_VOICE_DETUNE",\n'
        '        "    bra.w   .HsiRedraw",\n',
        "HandleSettingsInput Row 20 0..6 wrap",
    )

    g = patch_once(
        g,
        '        ".ValDetuneRow:",\n'
        '        "    move.w  RAM_VOICE_DETUNE,d0",\n'
        '        "    cmpi.w  #5,d0",\n'
        '        "    blt.w   .VdtIdxOK",\n',
        '        ".ValDetuneRow:",\n'
        '        "    move.w  RAM_VOICE_DETUNE,d0",\n'
        '        "    cmpi.w  #7,d0",\n'
        '        "    blt.w   .VdtIdxOK",\n',
        "DrawSettingsOverlay Row 20 0..6 bounds",
    )

    g = patch_once(
        g,
        "\"ValDetuneNames: dc.b 'OFF          ','SUBTLE       ','LUSH         ','WIDE         ','HONKY-TONK   '\",",
        "\"ValDetuneNames: dc.b 'OFF          ','SUBTLE       ','LUSH         ','WIDE         ','HONKY-TONK   ','ANALOG DRIFT ','LUSH+DRIFT   '\",",
        "ValDetuneNames 7 entries",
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
    print(f"SUCCESS: Generated & verified {DST_PY} -> 12_tone_torus_v276_cc0.bin")


if __name__ == "__main__":
    main()
