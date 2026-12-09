#!/usr/bin/env python3
"""
Standalone patcher: generate_12_tone_torus-v279-cc0.py -> generate_12_tone_torus-v280-cc0.py
Fixes sustained-note & Key-On RNG drift by using a dedicated free-running counter
RAM_DRIFT_TICK ($FF0150) instead of RAM_VBL_CNT (which WaitVBlankAndPumpDAC clears to 0
every VBlank frame, keeping RAM_VBL_CNT pinned at 1 during UpdateLiveScaleSynth).
"""

import os
import py_compile
import re
import subprocess
import sys

V271_PY = "generate_12_tone_torus-v271-cc0.py"
SRC_PY = "generate_12_tone_torus-v279-cc0.py"
DST_PY = "generate_12_tone_torus-v280-cc0.py"
VASM_BIN = "/opt/BIN/vasmm68k_mot"

BEGIN_GEN = "# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR (DO NOT TOUCH PDF/BOOK CODE ABOVE) ==="
END_GEN = "# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR (DO NOT TOUCH CLI/MAIN CODE BELOW) ==="


def patch_once(text, old, new, label):
    cnt = text.count(old)
    if cnt != 1:
        raise RuntimeError(f"Anchor mismatch for [{label}]: expected 1 occurrence, found {cnt}")
    return text.replace(old, new, 1)


def verify_vasm_and_build(py_path):
    asm_cc0 = "12_tone_torus_v280_cc0.asm"
    bin_cc0 = "12_tone_torus_v280_cc0.bin"
    lst_cc0 = "12_tone_torus_v280_cc0.lst"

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

    asm_cc0_alb = "12_tone_torus_v280_cc0_album.asm"
    bin_cc0_alb = "12_tone_torus_v280_cc0_album.bin"
    subprocess.run([sys.executable, py_path, "--genesis-asm", asm_cc0_alb], check=True)
    subprocess.run([VASM_BIN, "-Fbin", "-o", bin_cc0_alb, asm_cc0_alb], check=True)

    if os.path.isfile("xg.wopn"):
        asm_wopn = "12_tone_torus_v280_wopn.asm"
        bin_wopn = "12_tone_torus_v280_wopn.bin"
        subprocess.run([sys.executable, py_path, "--use-wopn", "--no-album", "--genesis-asm", asm_wopn], check=True)
        subprocess.run([VASM_BIN, "-Fbin", "-o", bin_wopn, asm_wopn], check=True)

        asm_wopn_alb = "12_tone_torus_v280_wopn_album.asm"
        bin_wopn_alb = "12_tone_torus_v280_wopn_album.bin"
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
        "12_tone_torus_v279.bin 12_tone_torus_v279.asm",
        "12_tone_torus_v280.bin 12_tone_torus_v280.asm",
        "header build comment",
    )

    g = patch_once(
        g,
        '";  29. Continuous Time-Varying Drift on Sustained Notes (v279):",\n',
        '";  30. Free-Running RAM_DRIFT_TICK ($FF0150) Fix for Sustained Analog Drift (v280):",\n'
        '";      - WHY: WaitVBlankAndPumpDAC executes clr.w RAM_VBL_CNT every frame, so RAM_VBL_CNT",\n'
        '";        was always 1 during UpdateLiveScaleSynth and (RAM_VBL_CNT & 7) never hit 0.",\n'
        '";      - HOW: Dedicated word RAM_DRIFT_TICK ($FF0150, keeping $FF0152 even) increments",\n'
        '";        every frame in .VibDone when RAM_VOICE_DETUNE >= 5, triggering sustained pitch",\n'
        '";        wander every 8 frames (~7.5 Hz) and advancing the RNG seed on every note.",\n'
        '";  29. Continuous Time-Varying Drift on Sustained Notes (v279):",\n',
        "archival engineering note 30",
    )

    g = patch_once(
        g,
        '"RAM_VOICE_DETUNE equ $FF014E    ; word: Voice detune (0=OFF, 1..4=static, 5..7=DRIFT, 8=LUSH+DRIFT)",\n',
        '"RAM_VOICE_DETUNE equ $FF014E    ; word: Voice detune (0=OFF, 1..4=static, 5..7=DRIFT, 8=LUSH+DRIFT)",\n'
        '"RAM_DRIFT_TICK   equ $FF0150    ; word: Free-running frame counter for analog VCO drift RNG",\n',
        "RAM_DRIFT_TICK equate",
    )

    g = patch_once(
        g,
        '        "    cmpi.w  #5,RAM_VOICE_DETUNE",\n'
        '        "    blt.w   .NoSustDrift",\n'
        '        "    tst.w   RAM_ACTIVE_MASK",\n'
        '        "    beq.w   .NoSustDrift",\n'
        '        "    move.w  RAM_VBL_CNT,d0",\n'
        '        "    andi.w  #7,d0",\n'
        '        "    bne.w   .NoSustDrift",\n',
        '        "    cmpi.w  #5,RAM_VOICE_DETUNE",\n'
        '        "    blt.w   .NoSustDrift",\n'
        '        "    addq.w  #1,RAM_DRIFT_TICK     ; Advance free-running drift frame counter",\n'
        '        "    tst.w   RAM_ACTIVE_MASK",\n'
        '        "    beq.w   .NoSustDrift",\n'
        '        "    move.w  RAM_DRIFT_TICK,d0",\n'
        '        "    andi.w  #7,d0               ; Refresh held voices every 8 frames (~7.5 Hz)",\n'
        '        "    bne.w   .NoSustDrift",\n',
        "UpdateLiveScaleSynth RAM_DRIFT_TICK",
    )

    g = patch_once(
        g,
        '        "    move.w  RAM_VBL_CNT,d0      ; Free-running 60Hz/50Hz hardware VBlank counter",\n'
        '        "    lsr.w   #3,d0               ; Step every 8 frames (~133ms) for smooth VCO wander",\n',
        '        "    move.w  RAM_DRIFT_TICK,d0   ; Free-running drift frame counter ($FF0150)",\n'
        '        "    lsr.w   #3,d0               ; Step every 8 frames (~133ms) for smooth VCO wander",\n',
        "ApplyVoiceDetune RAM_DRIFT_TICK",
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
    print(f"SUCCESS: Generated & verified {DST_PY} -> 12_tone_torus_v280_cc0.bin")


if __name__ == "__main__":
    main()
