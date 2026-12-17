# Project Handoff \u2014 The 12-Tone Torus (`v412` Invariant Baseline)

## 1. Current Baseline File
* **Active Script:** `generate_12_tone_torus-v412-cc0.py` (`~1.01 MB`, CC0 1.0 Public Domain)
* **PDF/Book Baseline:** **`v412`** (60 Scales + 20 Modulation Playbook Recipes + 24-Fret Multi-Instrument Atlas + `--flyleaves` + `--section-breaks` + `--print-on-demand`/`--pod` + `--page-fill`).
* **68k Sega Genesis / Mega Drive ROM Baseline:** **100% byte-for-byte unchanged** between `# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR` and `# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR`.

---

## 2. Hard Engineering & Patching Rules (Mandatory for Future Versions)
1. **Python 3.9 Compatibility & No Triple-Quoted Patchers:**
   * Target runtime is Devuan / Debian Python 3.9+.
   * Every deterministic patcher script (`make_v413.py`, etc.) must use standard Python string literals (`"..."` / `'...'`)\u2014never `"""` triple-quoted strings inside patcher scripts\u2014to prevent copy-paste truncation or syntax errors.
2. **Strict Separation of PDF/Book vs. 68k ROM Sections:**
   * Split the source file on `# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR` and `# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR`.
   * **PDF/Book patchers** must assert `out.split(BEGIN_ROM, 1)[1].split(END_ROM, 1)[0] == rom`.
   * **68k ROM patchers** must assert `top` and `bottom` (PDF/Book + CLI parity against `v412`) remain untouched except for ROM-specific CLI flags/version banner.
3. **Preserve Default Screen Layout (`--page-fill default`):**
   * Never alter default top-aligned spacing, `.cover-frame` / `.back-frame` heights (`9.75in` in single-page `--book` mode), or Atlas page packing (`--atlas-per-page 5`).

---

## 3. Complete Summary of PDF/Book Features (`v406` \u2192 `v412`)
* **`--flyleaves [duplex|saddle]`:** Inserts theme-matched blank inside-cover pages and pads total page count to `% 2` (`duplex`, default) or `% 4` (`saddle`).
* **`--section-breaks [recto|page]`:** Inserts blank separator pages between major sections (**Guitar Edition**, **Synth / Piano Edition**, **24-Fret Multi-Instrument Atlas**, and **Scale Transitions & Modulation Guide**) and recalculates Back Cover TOC page numbers (`p. X`) automatically.
* **`--print-on-demand` / `--pod [white|cream|color|home|white-home|cream-home|color-home]`:**
  * Outputs `<out>_interior.pdf` (coverless, even-padded, alternating spine gutters `0.375"`/`0.500"`/`0.625"`, or flat `0.340"` margins for `*-home`).
  * Outputs `<out>_cover.pdf` (single-page full-bleed wrap-around spread with `0.125"` bleed, crop marks, `0.14"` edge-aligned cover border frames, `ISBN / CATALOG` placement box, accurate Back Cover TOC counts, and spine text when `spine >= 0.35"`).
* **`--page-fill <mode>` (`default | spread | notes | interleaved` or `<scales>:<transitions>`):**
  * Applies independently to **Scales** (Guitar & Synth/Piano) and **Transitions / Playbook** pages while leaving the **Atlas** untouched.
  * `spread`: Distributes leftover vertical space evenly between cards on full pages while preserving card border colors (`#CBD5E1`).
  * `notes`: Places a ruled `NOTES` scratchpad box (`#94A3B8`) at the bottom of each page without spilling onto extra pages.
  * `interleaved`: Inserts ruled `NOTES` strips between cards on each page (never after the final card).

---

## 4. Key Internal Anchors in `generate_12_tone_torus-v412-cc0.py`
* **Invariant Banner:** `# === PDF/BOOK COMPENDIUM INVARIANT BASELINE: v412` (immediately above `# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR`).
* **POD Cover Builder:** `def build_pod_cover_html(...)` (top of file; `#pod-spread` uses `height:10.72in;` and `padding:0.14in;` with `ISBN / CATALOG` at `right:0.34in;bottom:0.34in;`).
* **Page-Fill Helpers:** `FILL_MODES`, `_fill_cfg(args)`, `_notes_box(...)`, `_apply_fill(...)` immediately above `def build_html(...)`.
* **Section Break Logic:** `_sec_pad(cur_len)` inside `build_html(...)` controlling `guitar_start`, `kb_start`, `atlas_start`, `trans_start`, and `flyleaf_html` insertions.
* **ROM Boundary Markers:**
  * `# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR`
  * `# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR`

---

## 5. Verification Commands (`v412`)
```bash
# Full 60-scale Commercial POD Build (White stock, recto section breaks, spread scales + notes transitions)
python3 generate_12_tone_torus-v412-cc0.py --pod white --section-breaks recto --page-fill spread:notes --theme light --covers-theme grimoire --atlas --atlas-per-page 5 --transitions --piano-uniform-off all -o 12_tone_torus_pod_white.pdf

# Fast 7-scale (--part 1) Smoke Test
python3 generate_12_tone_torus-v412-cc0.py --pod --section-breaks recto --theme light --covers-theme grimoire --transitions --piano-uniform-off all --part 1 --page-fill interleaved:spread -o v412_smoke.pdf
```
