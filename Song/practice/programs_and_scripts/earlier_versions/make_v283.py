#!/usr/bin/env python3
"""
Standalone v282 -> v283 Patcher for 12-Tone Torus & M68K Free the Software Album ROM.
- Fixes fallthrough at the end of .SsoLookup into .SsoRandom in StepScaleByOrder by adding
  'bra.w .SsoSave' so Mode 0 (BURIED MID) saves its table lookup instead of running Mode 3 (RANDOM 60).
- Verifies 100% byte-for-byte PDF/Book & CLI parity against generate_12_tone_torus-v271-cc0.py.
"""

import os
import sys

SRC_FILE = "generate_12_tone_torus-v282-cc0.py"
DST_FILE = "generate_12_tone_torus-v283-cc0.py"

def patch_v282_to_v283(src_text):
    text = src_text

    assert "12_tone_torus_v282.bin" in text, "Expected v282 header comment"
    text = text.replace(
        "12_tone_torus_v282.bin 12_tone_torus_v282.asm",
        "12_tone_torus_v283.bin 12_tone_torus_v283.asm",
    )

    arch_anchor = '        ";  32. Option 3: RANDOM (60) Scale Cycle Mode ($FF0154 Seed) (v282):",'
    text = text.replace(
        arch_anchor,
        '        ";  33. Fix .SsoLookup -> .SsoRandom Fallthrough in StepScaleByOrder (v283):",\n'
        '        ";      - WHY: In v282, .SsoLookup lacked bra.w .SsoSave before .SsoRandom, causing",\n'
        '        ";        Mode 0 (BURIED MID) to fall through into RANDOM (60) on every Left/Right press.",\n'
        '        ";      - HOW: Added bra.w .SsoSave immediately after andi.w #$00FF,d0 in .SsoLookup.",\n'
        + arch_anchor,
        1,
    )

    bug_old = (
        '        ".SsoLookup:",\n'
        '        "    move.b  (a0,d0.w),d0",\n'
        '        "    andi.w  #$00FF,d0",\n'
        '        ".SsoRandom:                     ; Mode 3: RANDOM (60), guaranteed != current scale",'
    )
    bug_new = (
        '        ".SsoLookup:",\n'
        '        "    move.b  (a0,d0.w),d0",\n'
        '        "    andi.w  #$00FF,d0",\n'
        '        "    bra.w   .SsoSave",\n'
        '        ".SsoRandom:                     ; Mode 3: RANDOM (60), guaranteed != current scale",'
    )
    assert bug_old in text, "Missing .SsoLookup fallthrough anchor"
    text = text.replace(bug_old, bug_new, 1)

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
    patched = patch_v282_to_v283(src)
    verify_v271_pdf_parity(patched)
    with open(DST_FILE, "w", encoding="utf-8") as fh:
        fh.write(patched)
    print("Wrote {} successfully.".format(DST_FILE))

if __name__ == "__main__":
    main()
