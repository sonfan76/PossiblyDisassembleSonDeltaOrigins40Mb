# Project Handoff: `generate_12_tone_torus-v412-cc0.py`

## 1. Current Baseline Status
* **Active Script:** `generate_12_tone_torus-v412-cc0.py` (1,011,769 bytes)
* **PDF / Book Compendium Invariant:** **v412** (supersedes `v411`)
* **68k ROM Generator Invariant:** **v405** (100% byte-identical between `v405` and `v412`)

---

## 2. What Changed in v412 (from v411)
1. **Added `--section-breaks [recto|page]`:**
   * `recto` (default when flag is passed without value): Inserts a blank separator page (`flyleaf_html`) between major book sections (Guitar, Keyboard, Atlas, Transitions) whenever the preceding section ends on an odd page, forcing every major section to open on a right-hand (recto) page.
   * `page`: Always inserts a single blank separator page between major book sections.
   * Dynamically recalculates `guitar_start`, `kb_start`, `atlas_start`, `trans_start`, and `total_content_pages` so Table of Contents page numbers and footers stay exact.
2. **POD Cover Edge Alignment & Vertical Balance (`--print-on-demand` / `--pod`):**
   * Changed POD front/back cover outer padding from `0.34in` to `0.14in` and frame height from `10.32in` to `10.72in` so borders align evenly `0.14in` from the trim edge.
   * Aligned the back-cover ISBN/Catalog barcode box to `right:0.34in; bottom:0.34in` (`0.20in` inside the `0.14in` border).
   * Fixed back-cover HTML extraction in `build_pod_cover_html()` from `parts[2]` to `parts[-1]` so `--section-breaks` flyleaf `<div class="page cover-page">` elements never hijack the back cover.
   * Added `#pod-spread` vertical spacing rules (`.grimoire-top`, `.grimoire-emblem`, `.cover-top`, `.cover-center`, `.back-graphic-card`, `.dedication-line`) so interior elements fill the `10.72in` frame cleanly without bottom whitespace.
3. **Card Border Preservation in Spread Mode (`--page-fill spread`):**
   * Changed card margin injection from replacing `class="..."` with a duplicate `style="..."` attribute to prepending `margin-bottom` into the existing inline `style="..."` string, preserving card `border-color` (`#CBD5E1`).

---

## 3. Mandatory Guardrails for v413+ Patchers
Any future patch script (`make_v413.py`+) **MUST** enforce all of the following rules:

1. **Split & Lock Both Invariant Regions:**
   * **68000 ROM Block:** Bounded by `# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR` and `# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR`. Must remain **100% byte-for-byte identical** to `v405` / `v412` unless explicitly modifying ROM features.
   * **PDF/Book Engine:** Bounded by `# === PDF/BOOK COMPENDIUM INVARIANT BASELINE: v412` down to `BEGIN_ROM` (plus PDF CLI args in `bottom`). Must remain **100% byte-for-byte identical** to `v412` when developing `v413+` 68k ROM features.
2. **Python 3.9 Compatibility & Zero Triple Quotes:**
   * Patcher scripts must avoid triple-quoted strings (`"""` / `'''`) and Python 3.10+ syntax so they execute cleanly on Debian/Devuan system Python.
3. **Exact Anchor Assertions:**
   * Every replacement in a patcher must assert `text.count(old) == 1` before replacing.
4. **POD Cover Extraction Warning:**
   * Any blank/separator page using `class="page cover-page"` increases `base_html.split('<div class="page cover-page"')` length. Always reference `parts[-1]` for the back cover.

---

## 4. Quick Verification Commands

### Verify 68k ROM Generator Parity (`v405` vs `v412`)
```bash
python3 -c '
B, E = "# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR", "# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR"
r405 = open("generate_12_tone_torus-v405-cc0.py").read().split(B,1)[1].split(E,1)[0]
r412 = open("generate_12_tone_torus-v412-cc0.py").read().split(B,1)[1].split(E,1)[0]
assert r405 == r412
print("ROM GENERATOR PARITY OK:", len(r412), "bytes")
'
```

### Verify `.asm` Output SHA-256 Parity (`v405` vs `v412`)
```bash
python3 generate_12_tone_torus-v405-cc0.py --genesis-asm test_v405.asm && \
python3 generate_12_tone_torus-v412-cc0.py --genesis-asm test_v412.asm && \
sha256sum test_v405.asm test_v412.asm && \
rm -f test_v405.asm test_v412.asm
```

### Verify PDF/Book Invariant Parity (`v412` vs `v413+`)
```bash
python3 -c '
B = "# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR"
p412 = open("generate_12_tone_torus-v412-cc0.py").read().split(B,1)[0]
p413 = open("generate_12_tone_torus-v413-cc0.py").read().split(B,1)[0]
assert p412 == p413
print("PDF/BOOK BASELINE PARITY OK:", len(p413), "bytes")
'
```
