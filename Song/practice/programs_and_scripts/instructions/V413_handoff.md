Project Handoff: generate_12_tone_torus-v413-cc0.py (Locked Baseline)


1. Current Locked Baseline

\u2022 Active Script: generate_12_tone_torus-v413-cc0.py (supersedes v412 and v405).
\u2022 Location Note: Created and verified in ~/test3/testmore/test_v413/ (and full_books/); copy up to ~/test3/testmore/ if not already promoted (cp test_v413/generate_12_tone_torus-v413-cc0.py .).
\u2022 Invariant Banner Inside Script: Updated at top of file to v413 (PDF/BOOK COMPENDIUM INVARIANT BASELINE: v413).
\u2022 68000 / Sega Genesis ROM Parity: Verified 100% byte-for-byte identical between # === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR and # === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR across v405, v412, and v413 (diff -u rom_v412.asm rom_v413.asm = 0 lines).

2. What Changed in v413 (v412 -> v413)

Added Amazon KDP Hardcover and Lulu / IngramSpark Hardcover presets directly to --print-on-demand / --pod with zero changes to screen PDF mode, paperback POD mode, interior layout math, or the 68k ROM generator:
\u2022 build_pod_cover_html(..., bleed=0.125): Parameterized outer wrap bleed (b) so paperback keeps 0.125" trim bleed while hardcover presets apply full board-wrap margins.
\u2022 Extended --print-on-demand / --pod Choices:
	\u2022 Paperback (0.125" bleed, +0.000" spine pad): white, cream, color, home, white-home, cream-home, color-home
	\u2022 Amazon KDP Hardcover (0.591" / 15mm board wrap, +0.160" casebound spine pad): hardcover, kdp-hardcover, white-kdp-hardcover, cream-kdp-hardcover, color-hardcover, color-kdp-hardcover
	\u2022 Lulu / IngramSpark Hardcover (0.750" board wrap, +0.250" casewrap spine pad): lulu-hardcover, white-lulu-hardcover, cream-lulu-hardcover, color-lulu-hardcover
\u2022 Non-Blocking Page-Count Warning: Prints a terminal warning if --pod *kdp-hardcover has < 75 or > 550 interior PDF pages (does not abort generation).

3. Verified Production Commands & Dimensions

\u2022 Full-Length Master Grimoire (209\u2013210 interior pages, fits KDP Hardcover 75..550pp & Lulu 24..800pp):bash
# Paperback POD
python3 generate_12_tone_torus-v413-cc0.py --pod color --theme light --covers-theme grimoire --atlas --atlas-per-page 5 --transitions --piano-uniform-off all -o grimoire_pod_paperback.pdf

# Amazon KDP Hardcover POD (0.591" wrap, +0.160" spine)
python3 generate_12_tone_torus-v413-cc0.py --pod color-kdp-hardcover --theme light --covers-theme grimoire --atlas --atlas-per-page 5 --transitions --piano-uniform-off all -o grimoire_pod_kdp_hc.pdf

# Lulu / IngramSpark Hardcover POD (0.750" wrap, +0.250" spine; also supports Linen Wrap + Dust Jacket)
python3 generate_12_tone_torus-v413-cc0.py --pod color-lulu-hardcover --theme light --covers-theme grimoire --atlas --atlas-per-page 5 --transitions --piano-uniform-off all -o grimoire_pod_lulu_hc.pdf
Use code with caution.
\u2022 Single-Volume Mega-Edition (~786 pages with --atlas-per-page 1):
	\u2022 Exceeds Amazon KDP's 550pp hardcover cap (unless split or set to --atlas-per-page 2 -> ~426pp), but fits cleanly in one volume on Lulu Hardcover (800pp max) using --pod color-lulu-hardcover or --pod white-lulu-hardcover.
\u2022 Sega Genesis 68k ROM Export:bash
python3 generate_12_tone_torus-v413-cc0.py --no-album --genesis-asm rom_v413.asm
Use code with caution.

4. Strict Rules & Preferences for Future AI Sessions

1. Patcher Discipline: Always write small, deterministic Python 3.9-compatible patch scripts (make_v414.py) with zero triple quotes (""" or ''') and an explicit assertion that BEGIN_ROM..END_ROM is byte-for-byte unchanged.
2. Preserve Branding & Invariants: Keep the front cover subtitle text (GUITAR & KEYBOARD EDITION \u2022 48 SCALES & ARPEGGIOS \u2022 CC0) unless explicitly requested otherwise, and update the top-of-file INVARIANT BASELINE banner on every version bump.
3. Optional Next Enhancements (Only If Requested):
	\u2022 --cover-only flag to render multi-platform _cover.pdf spreads in ~2 seconds without re-rendering the 210-page _interior.pdf.
	\u2022 Additional --covers-theme palettes discussed: royal-gold (dark royal purple & 24k gold) and tails (workshop navy, fox-fur amber, white & sky blue).
