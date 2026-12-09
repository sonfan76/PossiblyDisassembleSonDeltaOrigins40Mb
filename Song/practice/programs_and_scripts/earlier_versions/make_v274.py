#!/usr/bin/env python3
"""
Standalone patcher: generate_12_tone_torus-v273-cc0.py -> generate_12_tone_torus-v274-cc0.py
Refines AutoVibChordTbl / AutoVibBassTbl so Ensemble modes (1..4) give Ch0 full vibrato
while Ch1..4 stay pitch-solid with warm AMS tremolo shimmer\u2014making Ensemble vs. Uniform (5..8)
clearly distinct in Poly Mode. Includes full Python + ASM how/why documentation comments
and asserts PDF/Book parity directly against v271.
"""

import os
import py_compile
import re
import subprocess
import sys

V271_PY = "generate_12_tone_torus-v271-cc0.py"
SRC_PY = "generate_12_tone_torus-v273-cc0.py"
DST_PY = "generate_12_tone_torus-v274-cc0.py"
VASM_BIN = "/opt/BIN/vasmm68k_mot"

BEGIN_GEN = "# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR (DO NOT TOUCH PDF/BOOK CODE ABOVE) ==="
END_GEN = "# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR (DO NOT TOUCH CLI/MAIN CODE BELOW) ==="


def patch_once(text, old, new, label):
    cnt = text.count(old)
    if cnt != 1:
        raise RuntimeError(f"Anchor mismatch for [{label}]: expected 1 occurrence, found {cnt}")
    return text.replace(old, new, 1)


def verify_vasm_and_build(py_path):
    asm_cc0 = "12_tone_torus_v274_cc0.asm"
    bin_cc0 = "12_tone_torus_v274_cc0.bin"
    lst_cc0 = "12_tone_torus_v274_cc0.lst"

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

    asm_cc0_alb = "12_tone_torus_v274_cc0_album.asm"
    bin_cc0_alb = "12_tone_torus_v274_cc0_album.bin"
    subprocess.run([sys.executable, py_path, "--genesis-asm", asm_cc0_alb], check=True)
    subprocess.run([VASM_BIN, "-Fbin", "-o", bin_cc0_alb, asm_cc0_alb], check=True)

    if os.path.isfile("xg.wopn"):
        asm_wopn = "12_tone_torus_v274_wopn.asm"
        bin_wopn = "12_tone_torus_v274_wopn.bin"
        subprocess.run([sys.executable, py_path, "--use-wopn", "--no-album", "--genesis-asm", asm_wopn], check=True)
        subprocess.run([VASM_BIN, "-Fbin", "-o", bin_wopn, asm_wopn], check=True)

        asm_wopn_alb = "12_tone_torus_v274_wopn_album.asm"
        bin_wopn_alb = "12_tone_torus_v274_wopn_album.bin"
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
        "12_tone_torus_v273.bin 12_tone_torus_v273.asm",
        "12_tone_torus_v274.bin 12_tone_torus_v274.asm",
        "header build comment",
    )

    # 1. Archival engineering note in generated .asm header
    g = patch_once(
        g,
        '";  24. 9-Mode Role-Varied & Uniform AUTO VIBRATO ($FF014C) (v273):",\n',
        '";  25. Poly-Aware Ensemble vs. Uniform Vibrato Tuning (v274):",\n'
        '";      - WHY: In Poly Mode, simultaneous notes allocate across FM channels Ch0..Ch4.",\n'
        '";        Giving Ch1..Ch3 nonzero FMS pitch vibrato blurred Ensemble (1..4) into Uniform",\n'
        '";        (5..8) when holding multi-note chords.",\n'
        '";      - HOW: AutoVibChordTbl ($00,$10,$20,$30,$31) and AutoVibBassTbl ($00,$00,$10,$20,$30)",\n'
        '";        use pure AMS amplitude shimmer (FMS=0) on Ch1..Ch4 for SUBTLE..DEEP so poly chords",\n'
        '";        stay locked in tune while Ch0 sings with full pitch vibrato, whereas UNI modes",\n'
        '";        (5..8) apply full FMS+AMS across every held voice.",\n'
        '";  24. 9-Mode Role-Varied & Uniform AUTO VIBRATO ($FF014C) (v273):",\n',
        "archival engineering note 25",
    )

    # 2. Inline Python + ASM documentation comments directly above ApplyAutoVibB4 & lookup tables
    g = patch_once(
        g,
        '        "ApplyAutoVibB4:",\n',
        '        # WHY & HOW ApplyAutoVibB4 DIFFERS BETWEEN ENSEMBLE (1..4) AND UNIFORM (5..8):\n'
        '        # - In Poly Mode, held notes allocate across YM2612 channels Ch0..Ch4.\n'
        '        # - Ensemble modes (1=SUBTLE..4=EXTREME) give Ch0 (lead/first poly voice) full pitch\n'
        '        #   vibrato + shimmer, while Ch1..Ch4 use pure AMS amplitude shimmer (FMS=0 in\n'
        '        #   SUBTLE..DEEP) so chords stay dead-in-tune instead of warbling like UNI (5..8).\n'
        '        "ApplyAutoVibB4:",\n'
        '        "    ; d0 = RAM_AUTO_VIB (0..8), d1 = patch+pan $B4 byte, d2 = FM channel (0..4)",\n',
        "Python + ASM ApplyAutoVibB4 comments",
    )

    g = patch_once(
        g,
        '        "AutoVibLeadTbl:  dc.b $00,$02,$14,$26,$37 ; 1=SUBTLE, 2=LUSH, 3=DEEP, 4=EXTREME",\n'
        '        "AutoVibChordTbl: dc.b $00,$10,$12,$23,$24 ; Gentler shimmer so chords stay in tune",\n'
        '        "AutoVibBassTbl:  dc.b $00,$00,$00,$10,$11 ; Pitch-solid low end on Bass (Ch4)",\n',
        '        "AutoVibLeadTbl:  dc.b $00,$02,$14,$26,$37 ; Ch0 & UNI: 1=SUBTLE, 2=LUSH, 3=DEEP, 4=EXTREME",\n'
        '        "AutoVibChordTbl: dc.b $00,$10,$20,$30,$31 ; Ch1-3 Ensemble: pure AMS shimmer (FMS=0 on 1..3)",\n'
        '        "AutoVibBassTbl:  dc.b $00,$00,$10,$20,$30 ; Ch4 Bass Ensemble: pitch-solid + warm AMS",\n',
        "AutoVibChordTbl & AutoVibBassTbl poly contrast",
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
    print(f"SUCCESS: Generated & verified {DST_PY} -> 12_tone_torus_v274_cc0.bin")


if __name__ == "__main__":
    main()
