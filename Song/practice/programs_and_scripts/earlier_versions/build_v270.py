#!/usr/bin/env python3
"""
Builds generate_12_tone_torus-v270-cc0.py from generate_12_tone_torus-v269-cc0.py (read-only).
- Appends Part 8: Extended Parent Scales & Chromatic Reference (12 extra unique-necklace scales,
  starting with Harmonic Major and ending with Chromatic Scale in #DC2626 red) to both the
  PDF/Book compendium and the 68k Sega Genesis ROM (60 scales total).
- Updates the Back Cover TOC to index Part 8 while keeping the book title & cover branding intact.
- Updates the PDF/Book invariant baseline marker from v35 -> v270 for all future patchers (v271+).
- Assembles CC0 & WOPN ROMs via /opt/BIN/vasmm68k_mot and runs the Pitfall 1 odd-address check.
"""

import os
import py_compile
import subprocess
import sys

SRC = "generate_12_tone_torus-v269-cc0.py"
DST = "generate_12_tone_torus-v270-cc0.py"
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
    s = s.replace("12_tone_torus_v269", "12_tone_torus_v270")

    # 1. Append Part 8 (12 missing parent patterns + Red Chromatic Scale) right after Part 7
    old_scales_end = (
        '    ("Part 7: Baroque & Cathedral Arpeggio Rings", "Dominant 7b9", "Neoclassical V7b9 Pedal Arpeggio",\n'
        '     "1  b2  3  5  b7", "H - Aug2 - m3 - m3 - W", "#9333EA", "#FFFFFF", [0, 1, 4, 7, 10]),\n'
        ']'
    )
    new_scales_end = (
        '    ("Part 7: Baroque & Cathedral Arpeggio Rings", "Dominant 7b9", "Neoclassical V7b9 Pedal Arpeggio",\n'
        '     "1  b2  3  5  b7", "H - Aug2 - m3 - m3 - W", "#9333EA", "#FFFFFF", [0, 1, 4, 7, 10]),\n'
        '\n'
        '    # --- PART 8: EXTENDED PARENT SCALES & CHROMATIC REFERENCE (EXTRA) ---\n'
        '    ("Part 8: Extended Parent Scales & Chromatic Reference", "Harmonic Major", "Major Scale with Flat b6 (Ionian b6)",\n'
        '     "1  2  3  4  5  b6  7", "W - W - H - W - H - Aug2 - H", "#E11D48", "#FFFFFF", [0, 2, 4, 5, 7, 8, 11]),\n'
        '    ("Part 8: Extended Parent Scales & Chromatic Reference", "Enigmatic Minor", "Dark Minor Counterpart to Verdi\'s Enigmatic",\n'
        '     "1  b2  b3  #4  5  #6  7", "H - W - Aug2 - H - Aug2 - H - H", "#EA580C", "#FFFFFF", [0, 1, 3, 6, 7, 10, 11]),\n'
        '    ("Part 8: Extended Parent Scales & Chromatic Reference", "Composite II", "Phrygian Lower Half + Harmonic Major Top",\n'
        '     "1  b2  b3  3  5  b6  7", "H - W - H - m3 - H - Aug2 - H", "#C026D3", "#FFFFFF", [0, 1, 3, 4, 7, 8, 11]),\n'
        '    ("Part 8: Extended Parent Scales & Chromatic Reference", "Ionian b5", "Major Scale with Diminished 5th",\n'
        '     "1  2  3  4  b5  6  7", "W - W - H - H - Aug2 - W - H", "#0284C7", "#FFFFFF", [0, 2, 4, 5, 6, 9, 11]),\n'
        '    ("Part 8: Extended Parent Scales & Chromatic Reference", "Locrian Natural 7", "Locrian with Raised Major 7th Leading Tone",\n'
        '     "1  b2  b3  4  b5  b6  7", "H - W - W - H - W - Aug2 - H", "#475569", "#FFFFFF", [0, 1, 3, 5, 6, 8, 11]),\n'
        '    ("Part 8: Extended Parent Scales & Chromatic Reference", "Dominant Sus (Hexatonic)", "6-Note Mixolydian Without the 3rd",\n'
        '     "1  2  4  5  6  b7", "W - m3 - W - W - H - W", "#CA8A04", "#FFFFFF", [0, 2, 5, 7, 9, 10]),\n'
        '    ("Part 8: Extended Parent Scales & Chromatic Reference", "Tritone Scale", "Symmetrical 6-Note Petrushka / Bi-Triad Scale",\n'
        '     "1  b2  3  b5  5  b7", "H - M3 - W - H - M3 - W", "#0D9488", "#FFFFFF", [0, 1, 4, 6, 7, 10]),\n'
        '    ("Part 8: Extended Parent Scales & Chromatic Reference", "8-Tone Spanish", "Phrygian Dominant with Dual 3rds + b5",\n'
        '     "1  b2  b3  3  4  b5  b6  b7", "H - W - H - H - H - W - W - W", "#B91C1C", "#FFFFFF", [0, 1, 3, 4, 5, 6, 8, 10]),\n'
        '    ("Part 8: Extended Parent Scales & Chromatic Reference", "Major Bebop", "Major Scale with Chromatic #5/b6 Passing Tone",\n'
        '     "1  2  3  4  5  #5  6  7", "W - W - H - W - H - H - W - H", "#15803D", "#FFFFFF", [0, 2, 4, 5, 7, 8, 9, 11]),\n'
        '    ("Part 8: Extended Parent Scales & Chromatic Reference", "Major 7th Arpeggio", "Lydian & Ionian Tonic 7th Chord Skeleton",\n'
        '     "1  3  5  7", "M3 - m3 - M3 - H", "#16A34A", "#FFFFFF", [0, 4, 7, 11]),\n'
        '    ("Part 8: Extended Parent Scales & Chromatic Reference", "Minor-Major 7th Arpeggio", "Harmonic & Melodic Minor Tonic 7th Skeleton",\n'
        '     "1  b3  5  7", "m3 - M3 - M3 - H", "#7C3AED", "#FFFFFF", [0, 3, 7, 11]),\n'
        '    ("Part 8: Extended Parent Scales & Chromatic Reference", "Chromatic Scale", "All 12 Semitones (Complete Torus Reference)",\n'
        '     "1 b2 2 b3 3 4 b5 5 b6 6 b7 7", "12 Half-Steps (H x 12)", "#DC2626", "#FFFFFF", [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]),\n'
        ']'
    )
    s = patch_once(s, old_scales_end, new_scales_end, "append_part8_scales")

    # 2. Index Part 8 on the Back Cover TOC (both grimoire and detailed styles)
    old_toc_vars = '    p5_pg, p6_pg, p7_pg = _part_pg("Part 5:"), _part_pg("Part 6:"), _part_pg("Part 7:")'
    new_toc_vars = '    p5_pg, p6_pg, p7_pg, p8_pg = _part_pg("Part 5:"), _part_pg("Part 6:"), _part_pg("Part 7:"), _part_pg("Part 8:")'
    s = patch_once(s, old_toc_vars, new_toc_vars, "back_cover_p8_var")

    old_grimoire_toc = (
        '                <tr>\n'
        '                    <td><strong>Part 4:</strong> World &amp; Japanese Pentatonics{p4_pg}</td>\n'
        '                    <td>{first_extra}</td>\n'
        '                </tr>\n'
        '                {"".join(extra_rows[1:])}'
    )
    new_grimoire_toc = (
        '                <tr>\n'
        '                    <td><strong>Part 4:</strong> World &amp; Japanese Pentatonics{p4_pg}</td>\n'
        '                    <td><strong>Part 8:</strong> Extended Parent &amp; Chromatic{p8_pg}</td>\n'
        '                </tr>\n'
        '                {"".join(extra_rows)}'
    )
    s = patch_once(s, old_grimoire_toc, new_grimoire_toc, "back_cover_grimoire_p8")

    old_detailed_toc = (
        '                                <li><strong>Part 7:</strong> Baroque &amp; Cathedral Arpeggios (6){p7_pg}{kb_tag}</li>\n'
        '                                {(\'<li><strong>Part 8:</strong> 12-Key 24-Fret Atlas\' + atl_tag + \'</li>\') if a_start else ""}\n'
        '                                {(\'<li><strong>Part 9:</strong> Scale Transition Guide\' + trn_tag + \'</li>\') if t_start else ""}'
    )
    new_detailed_toc = (
        '                                <li><strong>Part 7:</strong> Baroque &amp; Cathedral Arpeggios (6){p7_pg}</li>\n'
        '                                <li><strong>Part 8:</strong> Extended Parent &amp; Chromatic (12){p8_pg}{kb_tag}</li>\n'
        '                                {(\'<li><strong>Part 9:</strong> 12-Key 24-Fret Atlas\' + atl_tag + \'</li>\') if a_start else ""}\n'
        '                                {(\'<li><strong>Part 10:</strong> Scale Transition Guide\' + trn_tag + \'</li>\') if t_start else ""}'
    )
    s = patch_once(s, old_detailed_toc, new_detailed_toc, "back_cover_detailed_p8")

    # 3. Record v270 as the new PDF/Book invariant baseline right above # === BEGIN SEGA GENESIS
    old_genesis_marker = "# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR (DO NOT TOUCH PDF/BOOK CODE ABOVE) ==="
    new_genesis_marker = (
        "# === PDF/BOOK COMPENDIUM INVARIANT BASELINE: v270 (60 SCALES: 48 CORE + 12 PART 8 EXTRA) ===\n"
        "# NOTE TO FUTURE DEVELOPERS & AI: v270 intentionally superseded v35 by appending Part 8\n"
        "# (Harmonic Major through Red Chromatic Scale) and indexing Part 8 on the Back Cover TOC.\n"
        "# All future 68k ROM patchers (v271+) MUST assert PDF/Book parity against v270, NOT v35.\n"
        "# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR (DO NOT TOUCH PDF/BOOK CODE ABOVE) ==="
    )
    s = patch_once(s, old_genesis_marker, new_genesis_marker, "mark_v270_pdf_baseline")

    open(DST, "w", encoding="utf-8").write(s)
    py_compile.compile(DST, doraise=True)
    print("OK: Generated and compiled %s (60 scales = 48 core + 12 Part 8 extra)" % DST)

    # Verify 68k Genesis section and CLI tail remain untouched vs v269
    src_txt = open(SRC, encoding="utf-8").read()
    BM, EM = "# === BEGIN SEGA GENESIS", "# === END SEGA GENESIS"
    assert s.split(BM)[1].split(EM)[0].replace("12_tone_torus_v270", "12_tone_torus_v269") == src_txt.split(BM)[1].split(EM)[0], "68k section diverged!"
    assert s.split(EM)[1] == src_txt.split(EM)[1], "CLI tail diverged!"
    print("OK: 68k engine and CLI parity verified against %s" % SRC)

    subprocess.run([sys.executable, DST, "--no-album", "--no-wopn", "--genesis-asm", "12_tone_torus_v270_cc0.asm"], check=True)
    subprocess.run([sys.executable, DST, "--no-album", "--use-wopn", "--genesis-asm", "12_tone_torus_v270_wopn.asm"], check=True)
    if os.path.exists(VASM):
        verify_vasm_and_build("12_tone_torus_v270_cc0.asm", "12_tone_torus_v270_cc0.bin")
        verify_vasm_and_build("12_tone_torus_v270_wopn.asm", "12_tone_torus_v270_wopn.bin")


if __name__ == "__main__":
    main()
