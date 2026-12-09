#!/usr/bin/env python3
"""
Standalone patcher: generate_12_tone_torus-v278-cc0.py -> generate_12_tone_torus-v279-cc0.py
Makes sustained/held notes slowly wander over time in RNG drift modes (5=SOFT DRIFT,
6=WARM DRIFT, 7=WILD DRIFT, 8=LUSH+DRIFT) by refreshing active RAM_SLIDE_CUR voices
every 8 VBlank frames (~7.5 Hz slow VCO thermal wander) inside UpdateLiveScaleSynth.
- Modes 0..4 (OFF..HONKY-TONK) remain 100% bit-identical to v278.
- Zero extra RAM bytes, zero Z80 impact, full Python + ASM how/why comments.
- Asserts PDF/Book parity directly against v271.
"""

import os
import py_compile
import re
import subprocess
import sys

V271_PY = "generate_12_tone_torus-v271-cc0.py"
SRC_PY = "generate_12_tone_torus-v278-cc0.py"
DST_PY = "generate_12_tone_torus-v279-cc0.py"
VASM_BIN = "/opt/BIN/vasmm68k_mot"

BEGIN_GEN = "# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR (DO NOT TOUCH PDF/BOOK CODE ABOVE) ==="
END_GEN = "# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR (DO NOT TOUCH CLI/MAIN CODE BELOW) ==="


def patch_once(text, old, new, label):
    cnt = text.count(old)
    if cnt != 1:
        raise RuntimeError(f"Anchor mismatch for [{label}]: expected 1 occurrence, found {cnt}")
    return text.replace(old, new, 1)


def verify_vasm_and_build(py_path):
    asm_cc0 = "12_tone_torus_v279_cc0.asm"
    bin_cc0 = "12_tone_torus_v279_cc0.bin"
    lst_cc0 = "12_tone_torus_v279_cc0.lst"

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

    asm_cc0_alb = "12_tone_torus_v279_cc0_album.asm"
    bin_cc0_alb = "12_tone_torus_v279_cc0_album.bin"
    subprocess.run([sys.executable, py_path, "--genesis-asm", asm_cc0_alb], check=True)
    subprocess.run([VASM_BIN, "-Fbin", "-o", bin_cc0_alb, asm_cc0_alb], check=True)

    if os.path.isfile("xg.wopn"):
        asm_wopn = "12_tone_torus_v279_wopn.asm"
        bin_wopn = "12_tone_torus_v279_wopn.bin"
        subprocess.run([sys.executable, py_path, "--use-wopn", "--no-album", "--genesis-asm", asm_wopn], check=True)
        subprocess.run([VASM_BIN, "-Fbin", "-o", bin_wopn, asm_wopn], check=True)

        asm_wopn_alb = "12_tone_torus_v279_wopn_album.asm"
        bin_wopn_alb = "12_tone_torus_v279_wopn_album.bin"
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
        "12_tone_torus_v278.bin 12_tone_torus_v278.asm",
        "12_tone_torus_v279.bin 12_tone_torus_v279.asm",
        "header build comment",
    )

    # 1. Archival engineering note in generated .asm header
    g = patch_once(
        g,
        '";  28. Scaled RNG Analog Drift Tiers (SOFT / WARM / WILD / LUSH+DRIFT) (v277):",\n',
        '";  29. Continuous Time-Varying Drift on Sustained Notes (v279):",\n'
        '";      - WHY: In v277-v278, ApplyVoiceDetune ran only at Key-On (WriteVoicePitch), so held",\n'
        '";        notes stayed locked to their initial attack offset instead of slowly wandering.",\n'
        '";      - HOW: At .VibDone in UpdateLiveScaleSynth, when RAM_VOICE_DETUNE >= 5 (SOFT/WARM/",\n'
        '";        WILD/LUSH+DRIFT) and RAM_ACTIVE_MASK != 0, every 8 VBlank frames ((RAM_VBL_CNT & 7)",\n'
        '";        == 0, ~7.5 Hz) active voices in RAM_SLIDE_CUR[0..4] refresh via WriteVoicePitch",\n'
        '";        using (RAM_VBL_CNT >> 3) in ApplyVoiceDetune for smooth, organic analog wander.",\n'
        '";  28. Scaled RNG Analog Drift Tiers (SOFT / WARM / WILD / LUSH+DRIFT) (v277):",\n',
        "archival engineering note 29",
    )
    # 2. Refresh held voices every 8 VBlank frames (~7.5 Hz) at .VibDone when RAM_VOICE_DETUNE >= 5
    g = patch_once(
        g,
        '        ".VibDone:",\n'
        '        "    move.w RAM_PAD2_NEW,d0",\n',
        '        ".VibDone:",\n'
        '        # WHY & HOW SUSTAINED-NOTE ANALOG DRIFT WORKS (v279):\n'
        '        # - Modes 5..8 (SOFT/WARM/WILD/LUSH+DRIFT) refresh active held voices (RAM_SLIDE_CUR >= 0)\n'
        '        #   every 8 VBlank frames (~7.5 Hz = ~133ms steps) so sustained chords & leads slowly\n'
        '        #   wander like warming analog VCOs without 60Hz buzz or touching Modes 0..4.\n'
        '        "    cmpi.w  #5,RAM_VOICE_DETUNE",\n'
        '        "    blt.w   .NoSustDrift",\n'
        '        "    tst.w   RAM_ACTIVE_MASK",\n'
        '        "    beq.w   .NoSustDrift",\n'
        '        "    move.w  RAM_VBL_CNT,d0",\n'
        '        "    andi.w  #7,d0",\n'
        '        "    bne.w   .NoSustDrift",\n'
        '        "    lea     RAM_SLIDE_CUR,a2",\n'
        '        "    lea     RAM_SLIDE_DET,a4",\n'
        '        "    moveq   #0,d5",\n'
        '        ".SustDriftLp:",\n'
        '        "    move.w  (a2)+,d4",\n'
        '        "    bmi.w   .SustDriftNx",\n'
        '        "    move.w  (a4),d7",\n'
        '        "    move.w  d5,-(sp)",\n'
        '        "    jsr     WriteVoicePitch",\n'
        '        "    move.w  (sp)+,d5",\n'
        '        ".SustDriftNx:",\n'
        '        "    addq.l  #2,a4",\n'
        '        "    addq.w  #1,d5",\n'
        '        "    cmpi.w  #5,d5",\n'
        '        "    blt.w   .SustDriftLp",\n'
        '        ".NoSustDrift:",\n'
        '        "    move.w RAM_PAD2_NEW,d0",\n',
        "UpdateLiveScaleSynth sustained-note drift",
    )

    # 3. Preserve a0 inside ApplyVoiceDetune & step RNG by (RAM_VBL_CNT >> 3) for ~7.5 Hz wander
    g = patch_once(
        g,
        '        "ApplyVoiceDetune:",\n'
        '        "    move.w  d0,-(sp)",\n'
        '        "    move.w  d1,-(sp)",\n',
        '        "ApplyVoiceDetune:",\n'
        '        "    move.l  a0,-(sp)            ; Preserve caller address register a0",\n'
        '        "    move.w  d0,-(sp)",\n'
        '        "    move.w  d1,-(sp)",\n',
        "ApplyVoiceDetune save a0",
    )

    g = patch_once(
        g,
        '        ".AvdAddRng:                      ; Modes 5..8: add stateless XOR-shift VCO drift",\n'
        '        "    move.w  RAM_VBL_CNT,d0      ; Free-running 60Hz/50Hz hardware VBlank counter",\n'
        '        "    eor.w   d3,d0               ; Mix with note F-Number",\n',
        '        ".AvdAddRng:                      ; Modes 5..8: add stateless XOR-shift VCO drift",\n'
        '        "    move.w  RAM_VBL_CNT,d0      ; Free-running 60Hz/50Hz hardware VBlank counter",\n'
        '        "    lsr.w   #3,d0               ; Step every 8 frames (~133ms) for smooth VCO wander",\n'
        '        "    eor.w   d3,d0               ; Mix with note F-Number",\n',
        "ApplyVoiceDetune 8-frame wander step",
    )

    g = patch_once(
        g,
        '        ".AvdExit:",\n'
        '        "    move.w  (sp)+,d1",\n'
        '        "    move.w  (sp)+,d0",\n'
        '        "    rts",\n',
        '        ".AvdExit:",\n'
        '        "    move.w  (sp)+,d1",\n'
        '        "    move.w  (sp)+,d0",\n'
        '        "    move.l  (sp)+,a0",\n'
        '        "    rts",\n',
        "ApplyVoiceDetune restore a0",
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
    print(f"SUCCESS: Generated & verified {DST_PY} -> 12_tone_torus_v279_cc0.bin")


if __name__ == "__main__":
    main()
