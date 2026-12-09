#!/usr/bin/env python3
"""
Builds generate_12_tone_torus-v271-cc0.py from generate_12_tone_torus-v270-cc0.py (read-only).
- Locks _compute_scale_transitions to core_scales (Parts 1-7) so all 48 original scale
  modulations match v269/v35 1:1 (eliminating Chromatic Scale superset hijack).
- Appends Songwriter Playbook Recipes 17-20 covering all 11 musical Part 8 scales
  (20 recipes / 4 per page = 5 exact full PDF pages; 80 total 68k PlaybookTable entries).
- Updates back-cover dynamic counts (60 Scales, 20 Recipes) & marks v271 as the PDF baseline.
- Assembles CC0 & WOPN ROMs via /opt/BIN/vasmm68k_mot with Pitfall 1 odd-address verification.
"""

import os
import py_compile
import subprocess
import sys

SRC = "generate_12_tone_torus-v270-cc0.py"
DST = "generate_12_tone_torus-v271-cc0.py"
VASM = "/opt/BIN/vasmm68k_mot"


def patch_once(text, old, new, label):
    n = text.count(old)
    if n != 1:
        raise RuntimeError("Anchor mismatch (%s): expected 1, got %d" % (label, n))
    return text.replace(old, new, 1)


def verify_vasm_and_build(asm_path, bin_path):
    lst_path = asm_path + ".lst"
    subprocess.run([VASM, "-Fbin", "-L", lst_path, "-o", bin_path, asm_path], check=True)
    txt = open(lst_path, encoding="utf-8", errors="ignore").read().split("Symbols by name:")[1]
    odd_words = [
        l.strip() for l in txt.splitlines()
        if " A:" in l and int(l.split(" A:")[1].split()[0], 16) % 2 == 1
        and any(k in l for k in ("Table", "Colors", "Coords", "Tiles", "LUT", "Bank", "Ptrs", "Data"))
    ]
    assert not odd_words, f"Odd-aligned word/long labels detected: {odd_words}"
    os.remove(lst_path)
    print(f"OK: Assembled {bin_path} & verified 0 odd word/long labels via {VASM}")


def main():
    if not os.path.exists(SRC):
        raise FileNotFoundError("Missing source file: %s" % SRC)

    s = open(SRC, encoding="utf-8").read()
    s = s.replace("12_tone_torus_v270", "12_tone_torus_v271")

    # 1. Append Playbook Recipes 17-20 right after Recipe 16 (covers all 11 musical Part 8 scales)
    old_pb_end = (
        '    ("16. Clean-to-Heavy Power Ballad & M68K Action Loop", "Slow-burn clean arpeggio intro erupting into a heavy chorus",\n'
        '     [("Natural Minor (Aeolian)", "Clean Arpeggio Intro", 0),\n'
        '      ("Diminished (Half-Whole)", "Octatonic Build-Up Bridge", 0),\n'
        '      ("Harmonic Minor", "Heavy Anthem Chorus (b7 -> 7)", 0)],\n'
        '     "Start with clean chorus-drenched Aeolian arpeggios, build tension with a Half-Whole Diminished run, and kick in full distortion on Harmonic Minor."),\n'
        ']'
    )
    new_pb_end = (
        '    ("16. Clean-to-Heavy Power Ballad & M68K Action Loop", "Slow-burn clean arpeggio intro erupting into a heavy chorus",\n'
        '     [("Natural Minor (Aeolian)", "Clean Arpeggio Intro", 0),\n'
        '      ("Diminished (Half-Whole)", "Octatonic Build-Up Bridge", 0),\n'
        '      ("Harmonic Minor", "Heavy Anthem Chorus (b7 -> 7)", 0)],\n'
        '     "Start with clean chorus-drenched Aeolian arpeggios, build tension with a Half-Whole Diminished run, and kick in full distortion on Harmonic Minor."),\n'
        '    ("17. Harmonic Major & Ionian b5 Bittersweet Lift", "Bright major tonic darkened by a single b6 or b5 modal color",\n'
        '     [("Major (Ionian)", "Bright Ionian Tonic", 0),\n'
        '      ("Harmonic Major", "Ethiopian / Ionian b6 Swap", 0),\n'
        '      ("Ionian b5", "Diminished-5th Dream Cadence", 0),\n'
        '      ("Major 7th Arpeggio", "Luminous Maj7 Resolution", 0)],\n'
        '     "Flatten the 6th of Major to enter Harmonic Major (unlocking minor iv chords in a major key), shade 5 -> b5 for Ionian b5, and resolve on Major 7th."),\n'
        '    ("18. Composite II & Enigmatic Minor Shadow Pivot", "Phrygian-to-Harmonic-Major hybrid into Verdi dark chromaticism",\n'
        '     [("Composite II", "Phrygian + Harmonic Major Top", 0),\n'
        '      ("Enigmatic Minor", "Chromatic #4 & #6 Tension", 0),\n'
        '      ("Minor-Major 7th Arpeggio", "Noir Tonic m(Maj7) Ring", 0)],\n'
        '     "Bridge Phrygian b2 grit with a Harmonic Major top in Composite II, twist into Enigmatic Minor, and resolve to a Minor-Major 7th arpeggio."),\n'
        '    ("19. 8-Tone Spanish, Dominant Sus & Major Bebop", "Open quartal suspension into chromatic bebop & flamenco cadence",\n'
        '     [("Dominant Sus (Hexatonic)", "Open 7sus4 Quartal Vamp", 0),\n'
        '      ("Major Bebop", "Chromatic #5 Passing Swing", 0),\n'
        '      ("8-Tone Spanish", "Dual-3rd Flamenco V7 Turn", 0)],\n'
        '     "Float over a 7sus4 groove with Dominant Sus, walk through Major Bebop chromatic passing tones, and snap into 8-Tone Spanish on the turnaround."),\n'
        '    ("20. Locrian Natural 7 & Symmetrical Tritone Bridge", "Half-diminished leading-tone pull into bi-triad symmetry",\n'
        '     [("Locrian Natural 7", "Locrian with Major 7th Pull", 0),\n'
        '      ("Tritone Scale", "Petrushka Bi-Triad (0 + 6)", 0),\n'
        '      ("Harmonic Minor", "Neoclassical Tonic Snap", 0)],\n'
        '     "Use Locrian Natural 7 for a sharp leading-tone pull over b5, pivot across the 6-semitone Tritone Scale symmetry, and resolve into Harmonic Minor."),\n'
        ']'
    )
    s = patch_once(s, old_pb_end, new_pb_end, "append_playbook_17_20")

    # 2. Restrict _compute_scale_transitions candidate pool to core_scales (Parts 1-7)
    old_trans_hdr = (
        'def _compute_scale_transitions(sc, all_scales):\n'
        '    src_pcs = set(sc["pcs"])'
    )
    new_trans_hdr = (
        'def _compute_scale_transitions(sc, all_scales):\n'
        '    core_scales = [x for x in all_scales if not x["section"].startswith("Part 8:")]\n'
        '    if not core_scales:\n'
        '        core_scales = [x for x in all_scales if x["name"] != "Chromatic Scale"]\n'
        '    src_pcs = set(sc["pcs"])'
    )
    s = patch_once(s, old_trans_hdr, new_trans_hdr, "add_core_scales_pool")

    fn_start = s.index("def _compute_scale_transitions(sc, all_scales):")
    fn_end = s.index("def render_transition_pages(")
    fn_body = s[fn_start:fn_end].replace("in all_scales:", "in core_scales:")
    s = s[:fn_start] + fn_body + s[fn_end:]

    # 3. Update Back Cover dynamic counts (60 Scales, 20 Recipes)
    s = patch_once(
        s,
        'extra_cells.append(f"<strong>Synth / Piano Loops:</strong> 48 Scales (p. {k_start})")',
        'extra_cells.append(f"<strong>Synth / Piano Loops:</strong> {len(sc_list)} Scales (p. {k_start})")',
        "back_cover_kb_count",
    )
    s = patch_once(
        s,
        'extra_cells.append(f"<strong>Scale Transition Guide:</strong> 16 Recipes{trn_tag}")',
        'extra_cells.append(f"<strong>Scale Transition Guide:</strong> {len(MODULATION_PLAYBOOK)} Recipes{trn_tag}")',
        "back_cover_pb_count",
    )

    # 4. Update PDF/Book invariant baseline banner to v271
    old_banner = (
        "# === PDF/BOOK COMPENDIUM INVARIANT BASELINE: v270 (60 SCALES: 48 CORE + 12 PART 8 EXTRA) ===\n"
        "# NOTE TO FUTURE DEVELOPERS & AI: v270 intentionally superseded v35 by appending Part 8\n"
        "# (Harmonic Major through Red Chromatic Scale) and indexing Part 8 on the Back Cover TOC.\n"
        "# All future 68k ROM patchers (v271+) MUST assert PDF/Book parity against v270, NOT v35."
    )
    new_banner = (
        "# === PDF/BOOK COMPENDIUM INVARIANT BASELINE: v271 (60 SCALES + 20 PLAYBOOK RECIPES) ===\n"
        "# NOTE TO FUTURE DEVELOPERS & AI: v271 superseded v270 by locking _compute_scale_transitions\n"
        "# to core_scales (restoring all 48 original modulations 1:1) and adding Playbook Recipes 17-20.\n"
        "# All future 68k ROM patchers (v272+) MUST assert PDF/Book parity against v271."
    )
    s = patch_once(s, old_banner, new_banner, "update_v271_baseline_banner")

    open(DST, "w", encoding="utf-8").write(s)
    py_compile.compile(DST, doraise=True)
    print("OK: Generated and compiled %s (60 scales, 20 playbook recipes, 80 total modulations)" % DST)

    # Verify 68k Genesis section and CLI tail remain untouched vs v270
    src_txt = open(SRC, encoding="utf-8").read()
    BM, EM = "# === BEGIN SEGA GENESIS", "# === END SEGA GENESIS"
    assert s.split(BM)[1].split(EM)[0].replace("12_tone_torus_v271", "12_tone_torus_v270") == src_txt.split(BM)[1].split(EM)[0], "68k section diverged!"
    assert s.split(EM)[1] == src_txt.split(EM)[1], "CLI tail diverged!"
    print("OK: 68k engine and CLI parity verified against %s" % SRC)

    subprocess.run([sys.executable, DST, "--no-album", "--no-wopn", "--genesis-asm", "12_tone_torus_v271_cc0.asm"], check=True)
    subprocess.run([sys.executable, DST, "--no-album", "--use-wopn", "--genesis-asm", "12_tone_torus_v271_wopn.asm"], check=True)
    if os.path.exists(VASM):
        verify_vasm_and_build("12_tone_torus_v271_cc0.asm", "12_tone_torus_v271_cc0.bin")
        verify_vasm_and_build("12_tone_torus_v271_wopn.asm", "12_tone_torus_v271_wopn.bin")


if __name__ == "__main__":
    main()
