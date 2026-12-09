#!/usr/bin/env python3
"""
Standalone patcher: generate_12_tone_torus-v272-cc0.py -> generate_12_tone_torus-v273-cc0.py
Expands Row 19 'AUTO VIBRATO: ' (RAM_AUTO_VIB $FF014C) to 9 modes (0..8):
  0=OFF (WHAMMY), 1=SUBTLE, 2=LUSH, 3=DEEP, 4=EXTREME (role-varied per FM channel),
  5=UNI SUBTLE, 6=UNI LUSH, 7=UNI DEEP, 8=UNI EXTREME (uniform across all FM channels).
- Zero detune changes, zero Z80 driver changes, zero extra RAM bytes.
- Uses standard naming for no-album ROMs and '_album' suffix for album ROMs.
"""

import os
import py_compile
import re
import subprocess
import sys

SRC_PY = "generate_12_tone_torus-v272-cc0.py"
DST_PY = "generate_12_tone_torus-v273-cc0.py"
VASM_BIN = "/opt/BIN/vasmm68k_mot"

BEGIN_GEN = "# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR (DO NOT TOUCH PDF/BOOK CODE ABOVE) ==="
END_GEN = "# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR (DO NOT TOUCH CLI/MAIN CODE BELOW) ==="


def patch_once(text, old, new, label):
    cnt = text.count(old)
    if cnt != 1:
        raise RuntimeError(f"Anchor mismatch for [{label}]: expected 1 occurrence, found {cnt}")
    return text.replace(old, new, 1)


def verify_vasm_and_build(py_path):
    asm_cc0 = "12_tone_torus_v273_cc0.asm"
    bin_cc0 = "12_tone_torus_v273_cc0.bin"
    lst_cc0 = "12_tone_torus_v273_cc0.lst"

    # 1. Standard CC0 ROM (no-album) + odd-address alignment verification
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

    # 2. Full CC0 Album ROM (_album)
    asm_cc0_alb = "12_tone_torus_v273_cc0_album.asm"
    bin_cc0_alb = "12_tone_torus_v273_cc0_album.bin"
    subprocess.run([sys.executable, py_path, "--genesis-asm", asm_cc0_alb], check=True)
    subprocess.run([VASM_BIN, "-Fbin", "-o", bin_cc0_alb, asm_cc0_alb], check=True)

    # 3. WOPN standard + _album ROMs if xg.wopn is present
    if os.path.isfile("xg.wopn"):
        asm_wopn = "12_tone_torus_v273_wopn.asm"
        bin_wopn = "12_tone_torus_v273_wopn.bin"
        subprocess.run([sys.executable, py_path, "--use-wopn", "--no-album", "--genesis-asm", asm_wopn], check=True)
        subprocess.run([VASM_BIN, "-Fbin", "-o", bin_wopn, asm_wopn], check=True)

        asm_wopn_alb = "12_tone_torus_v273_wopn_album.asm"
        bin_wopn_alb = "12_tone_torus_v273_wopn_album.bin"
        subprocess.run([sys.executable, py_path, "--use-wopn", "--genesis-asm", asm_wopn_alb], check=True)
        subprocess.run([VASM_BIN, "-Fbin", "-o", bin_wopn_alb, asm_wopn_alb], check=True)


def main():
    if not os.path.isfile(SRC_PY):
        raise SystemExit(f"Missing baseline source: {SRC_PY}")

    with open(SRC_PY, "r", encoding="utf-8") as f:
        src = f.read()

    head_v272, rest = src.split(BEGIN_GEN, 1)
    gen_v272, tail_v272 = rest.split(END_GEN, 1)

    g = gen_v272

    # 1. Version strings & archival engineering note
    g = patch_once(
        g,
        "12_tone_torus_v272.bin 12_tone_torus_v272.asm",
        "12_tone_torus_v273.bin 12_tone_torus_v273.asm",
        "header build comment",
    )

    g = patch_once(
        g,
        '";  23. Opt-In Hands-Free AUTO VIBRATO ($FF014C) at Settings Row 19 (v272):",\n',
        '";  24. 9-Mode Role-Varied & Uniform AUTO VIBRATO ($FF014C) (v273):",\n'
        '";      - Expands AUTO VIBRATO (0..8) with role-varied ensemble depths (1=SUBTLE,",\n'
        '";        2=LUSH, 3=DEEP, 4=EXTREME: Lead Ch0 full, Harmony/Chords Ch1-3 gentler,",\n'
        '";        Bass Ch4 pitch-solid) plus uniform modes (5=UNI SUBTLE..8=UNI EXTREME).",\n'
        '";  23. Opt-In Hands-Free AUTO VIBRATO ($FF014C) at Settings Row 19 (v272):",\n',
        "archival engineering note 24",
    )

    g = patch_once(
        g,
        '"RAM_AUTO_VIB     equ $FF014C    ; word: Auto vibrato (0=OFF/WHAMMY, 1=SUBTLE, 2=LUSH, 3=DEEP)",\n',
        '"RAM_AUTO_VIB     equ $FF014C    ; word: Auto vibrato (0=OFF, 1..4=SUBTLE..EXTREME, 5..8=UNI)",\n',
        "RAM_AUTO_VIB comment",
    )
    # 2. Pass FM channel index (0..2 in LoadFMPatch0, 3..4 in LoadFMPatch1, 0 on Whammy release) into ApplyAutoVibB4
    g = patch_once(
        g,
        '        ".Pan0OK:",\n'
        '        "    jsr     ApplyAutoVibB4      ; Apply opt-in AUTO VIBRATO AMS/FMS bits if enabled",\n'
        '        "    jsr     YMWrite0",\n'
        '        "    rts",\n',
        '        ".Pan0OK:",\n'
        '        "    clr.w   d2",\n'
        '        "    move.b  d4,d2               ; FM channel index 0..2 (Lead / Harmony / Chord)",\n'
        '        "    jsr     ApplyAutoVibB4      ; Apply role-varied or uniform AUTO VIBRATO bits",\n'
        '        "    jsr     YMWrite0",\n'
        '        "    rts",\n',
        "LoadFMPatch0 channel arg",
    )

    g = patch_once(
        g,
        '        "    move.b  #$B4,d0",\n'
        '        "    add.b   d4,d0",\n'
        '        "    move.b  (a0)+,d1",\n'
        '        "    jsr     ApplyAutoVibB4      ; Apply opt-in AUTO VIBRATO AMS/FMS bits if enabled",\n'
        '        "    jsr     YMWrite1",\n'
        '        "    rts",\n',
        '        "    move.b  #$B4,d0",\n'
        '        "    add.b   d4,d0",\n'
        '        "    move.b  (a0)+,d1",\n'
        '        "    clr.w   d2",\n'
        '        "    move.b  d4,d2",\n'
        '        "    addq.w  #3,d2               ; FM channel index 3..4 (Chord 3 / Bass)",\n'
        '        "    jsr     ApplyAutoVibB4      ; Apply role-varied or uniform AUTO VIBRATO bits",\n'
        '        "    jsr     YMWrite1",\n'
        '        "    rts",\n',
        "LoadFMPatch1 channel arg",
    )

    g = patch_once(
        g,
        '        "    move.b  25(a0),d1",\n'
        '        "    jsr     ApplyAutoVibB4      ; Restore opt-in AUTO VIBRATO depth on whammy release",\n',
        '        "    move.b  25(a0),d1",\n'
        '        "    clr.w   d2                  ; Lead channel 0 on whammy release",\n'
        '        "    jsr     ApplyAutoVibB4      ; Restore opt-in AUTO VIBRATO depth on whammy release",\n',
        "whammy release channel arg",
    )

    # 3. Wrap Row 19 AUTO VIBRATO across 0..8 (signed wrap for Left/Right)
    g = patch_once(
        g,
        '        ".EditAutoVib:",\n'
        '        "    add.w   d3,RAM_AUTO_VIB",\n'
        '        "    andi.w  #3,RAM_AUTO_VIB",\n'
        '        "    jsr     ApplyGlobalLFO",\n'
        '        "    bra.w   .HsiRedraw",\n',
        '        ".EditAutoVib:",\n'
        '        "    add.w   d3,RAM_AUTO_VIB",\n'
        '        "    bpl.w   .EavMax",\n'
        '        "    move.w  #8,RAM_AUTO_VIB",\n'
        '        "    bra.w   .EavApply",\n'
        '        ".EavMax:",\n'
        '        "    cmpi.w  #9,RAM_AUTO_VIB",\n'
        '        "    blt.w   .EavApply",\n'
        '        "    clr.w   RAM_AUTO_VIB",\n'
        '        ".EavApply:",\n'
        '        "    jsr     ApplyGlobalLFO",\n'
        '        "    bra.w   .HsiRedraw",\n',
        "EditAutoVib 0..8 wrap",
    )

    # 4. Role-varied + uniform ApplyAutoVibB4 lookup (d2 = FM channel 0..4, d0 = mode 0..8)
    g = patch_once(
        g,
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
        '        "ApplyAutoVibB4:",\n'
        '        "    move.w  RAM_AUTO_VIB,d0",\n'
        '        "    beq.w   .AvbDone            ; 0 = OFF (WHAMMY): preserve patch $B4 verbatim",\n'
        '        "    cmpi.w  #9,d0",\n'
        '        "    bge.w   .AvbDone",\n'
        '        "    andi.b  #$C0,d1             ; Preserve Left/Right stereo panning bits ($80/$40/$C0)",\n'
        '        "    cmpi.w  #5,d0               ; Modes 5..8 = Uniform across all channels",\n'
        '        "    bge.w   .AvbUniform",\n'
        '        "    tst.w   d2                  ; Modes 1..4 = Ensemble: Ch0 Lead gets full depth",\n'
        '        "    beq.w   .AvbLead",\n'
        '        "    cmpi.w  #4,d2               ; Ch4 Bass gets pitch-solid depth",\n'
        '        "    beq.w   .AvbBass",\n'
        '        "    lea     AutoVibChordTbl,a2  ; Ch1..3 Harmony/Chords get gentler chorus shimmer",\n'
        '        "    or.b    (a2,d0.w),d1",\n'
        '        "    rts",\n'
        '        ".AvbBass:",\n'
        '        "    lea     AutoVibBassTbl,a2",\n'
        '        "    or.b    (a2,d0.w),d1",\n'
        '        "    rts",\n'
        '        ".AvbUniform:",\n'
        '        "    subq.w  #4,d0               ; Map 5..8 -> 1..4 in AutoVibLeadTbl",\n'
        '        ".AvbLead:",\n'
        '        "    lea     AutoVibLeadTbl,a2",\n'
        '        "    or.b    (a2,d0.w),d1",\n'
        '        ".AvbDone:",\n'
        '        "    rts",\n'
        '        "AutoVibLeadTbl:  dc.b $00,$02,$14,$26,$37 ; 1=SUBTLE, 2=LUSH, 3=DEEP, 4=EXTREME",\n'
        '        "AutoVibChordTbl: dc.b $00,$10,$12,$23,$24 ; Gentler shimmer so chords stay in tune",\n'
        '        "AutoVibBassTbl:  dc.b $00,$00,$00,$10,$11 ; Pitch-solid low end on Bass (Ch4)",\n'
        '        "    even",\n',
        "ApplyAutoVibB4 9-mode role-varied table",
    )

    # 5. DrawSettingsOverlay Row 19 (0..8) & 9 x 13-byte ValAutoVibNames
    g = patch_once(
        g,
        '        ".ValAutoVibRow:",\n'
        '        "    move.w  RAM_AUTO_VIB,d0",\n'
        '        "    andi.w  #3,d0",\n'
        '        "    mulu.w  #13,d0",\n',
        '        ".ValAutoVibRow:",\n'
        '        "    move.w  RAM_AUTO_VIB,d0",\n'
        '        "    cmpi.w  #9,d0",\n'
        '        "    blt.w   .VavIdxOK",\n'
        '        "    clr.w   d0",\n'
        '        ".VavIdxOK:",\n'
        '        "    mulu.w  #13,d0",\n',
        "DrawSettingsOverlay Row 19 0..8 bounds",
    )

    g = patch_once(
        g,
        "\"ValAutoVibNames:dc.b 'OFF (WHAMMY) ','SUBTLE       ','LUSH         ','DEEP         '\",",
        "\"ValAutoVibNames:dc.b 'OFF (WHAMMY) ','SUBTLE       ','LUSH         ','DEEP         ','EXTREME      ','UNI SUBTLE   ','UNI LUSH     ','UNI DEEP     ','UNI EXTREME  '\",",
        "ValAutoVibNames 9 entries",
    )

    out_src = head_v272 + BEGIN_GEN + g + END_GEN + tail_v272

    new_head, new_rest = out_src.split(BEGIN_GEN, 1)
    _, new_tail = new_rest.split(END_GEN, 1)
    assert new_head == head_v272, "PDF/Book parity check failed against v271/v272!"
    assert new_tail == tail_v272, "CLI/main parity check failed against v271/v272!"

    with open(DST_PY, "w", encoding="utf-8") as f:
        f.write(out_src)

    py_compile.compile(DST_PY, doraise=True)
    verify_vasm_and_build(DST_PY)
    print(f"SUCCESS: Generated & verified {DST_PY} -> 12_tone_torus_v273_cc0.bin")


if __name__ == "__main__":
    main()
