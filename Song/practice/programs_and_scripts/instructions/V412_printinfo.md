# The 12-Tone Torus \u2014 Print, Book & Page-Fill Guide (`v412` Baseline)

**Invariant Baseline:** `generate_12_tone_torus-v412-cc0.py`  
*(60 Scales + 20 Modulation Playbook Recipes + 24-Fret Multi-Instrument Atlas; 68k Sega Genesis / Mega Drive ROM generator remains 100% byte-for-byte identical to `v405`.)*

---

## 1. Summary of Changes (`v406` \u2192 `v412`)

1. **Inside-Cover Flyleaves (`--flyleaves [duplex|saddle]`):**
   * Inserts blank theme-matched inside-cover flyleaves (`duplex` pads total pages to an even multiple of `2`; `saddle` pads total pages to a multiple of `4` for booklet/saddle-stitch folding).
2. **Section Separator Breaks (`--section-breaks [recto|page]`):**
   * Inserts blank separator pages between major book sections (**Guitar Edition**, **Synth / Piano Edition**, **24-Fret Multi-Instrument Atlas**, and **Scale Transitions & Modulation Guide**) and automatically updates all Back Cover TOC page numbers (`p. X`) to match.
   * `recto` *(default when flag is passed)*: Starts every major section on a right-hand (odd) page.
   * `page`: Always inserts a blank separator page between every major section.
3. **Print-On-Demand Two-File Export (`--print-on-demand` / `--pod`):**
   * Generates two press-ready PDFs from a single command:
     * `<name>_interior.pdf`: Coverless interior padded to an even page count with alternating inside spine gutters (`0.375"` for `<150pp`, `0.500"` for `150\u2013300pp`, `0.625"` for `>300pp`) or flat `0.340"` margins (`*-home` variants).
     * `<name>_cover.pdf`: Single-page wrap-around cover spread (`Back Cover + Spine + Front Cover`) with `0.125"` outer trim bleed, trim & spine-fold crop marks, edge-aligned `0.14"` cover border frames, `ISBN / CATALOG` placement box, accurate Back Cover TOC page counts, and automatic spine text (`THE 12-TONE TORUS \u2022 COMPENDIUM`) whenever `spine >= 0.35"`.
4. **Vertical Page Fill (`--page-fill`):**
   * Controls vertical space distribution on **Scales** (Guitar & Synth/Piano) and **Transitions / Playbook** pages without altering the **24-Fret Multi-Instrument Atlas**, covers, or page counts:
     * `default` *(default)*: Tight top-aligned cards optimized for screen/online reading.
     * `spread`: Evenly distributes leftover vertical space between cards on full pages while keeping partial final pages top-aligned and preserving card border colors.
     * `notes`: Places a ruled `NOTES` scratchpad box at the bottom of each page.
     * `interleaved`: Places compact ruled `NOTES` strips directly between each card on the page (never after the final card).
     * `<scales>:<transitions>`: Mix-and-match any two modes independently (e.g., `spread:notes`, `spread:interleaved`, `default:notes`, `interleaved:spread`).

---

## 2. New Command-Line Options

| Flag | Values | Default | Description |
| :--- | :--- | :--- | :--- |
| `--flyleaves` | `[duplex \| saddle]` | `None` | Inserts blank inside-cover pages and pads total pages to `% 2` (`duplex`) or `% 4` (`saddle`). |
| `--section-breaks` | `[recto \| page]` | `None` | Inserts blank pages between major sections (`recto` = start each section on an odd/right-hand page; `page` = always insert a blank separator page) and updates TOC page numbers. |
| `--print-on-demand` / `--pod` | `[white \| cream \| color \| home \| white-home \| cream-home \| color-home]` | `None` | Exports `<out>_interior.pdf` + `<out>_cover.pdf` with stock-calibrated spine width (`white`: `0.002252"/pg`, `cream`: `0.0025"/pg`, `color`: `0.002347"/pg`). `*-home` keeps flat `0.34"` margins for home/office printing. |
| `--page-fill` | `default \| spread \| notes \| interleaved` or `<scales>:<transitions>` | `default` | Controls vertical spacing / ruled `NOTES` boxes on Scales and Transitions/Playbook pages (leaves Atlas untouched). |

---

## 3. Full Production Commands (`60` Scales)

### A. Commercial Print-On-Demand (KDP / Lulu / Barnes & Noble Press / IngramSpark)
* **White Paper Stock + Spread Scales + Bottom Notes on Transitions + Recto Section Breaks:**
  ```bash
  python3 generate_12_tone_torus-v412-cc0.py --pod white --section-breaks recto --page-fill spread:notes --theme light --covers-theme grimoire --atlas --atlas-per-page 5 --transitions --piano-uniform-off all -o 12_tone_torus_pod_white.pdf
  ```
* **Cream Paper Stock + Spread Scales + Interleaved Notes on Transitions:**
  ```bash
  python3 generate_12_tone_torus-v412-cc0.py --print-on-demand cream --section-breaks recto --page-fill spread:interleaved --theme light --covers-theme grimoire --atlas --atlas-per-page 5 --transitions --piano-uniform-off all -o 12_tone_torus_pod_cream.pdf
  ```

### B. Home / Local Print Shop Edition (Flat `0.34"` Margins + Wrap-Around Cover)
```bash
python3 generate_12_tone_torus-v412-cc0.py --pod home --section-breaks recto --page-fill interleaved --theme light --covers-theme grimoire --atlas --atlas-per-page 5 --transitions --piano-uniform-off all -o 12_tone_torus_home_pod.pdf
```

### C. Single-File Duplex Book Edition (With Front/Back Covers & Flyleaves)
```bash
python3 generate_12_tone_torus-v412-cc0.py --book --flyleaves duplex --section-breaks recto --page-fill spread:notes --theme light --covers-theme grimoire --atlas --atlas-per-page 5 --transitions --piano-uniform-off all -o 12_tone_torus_book.pdf
```

### D. Screen / Online Reference Edition (Untouched `default` Compact Layout)
```bash
python3 generate_12_tone_torus-v412-cc0.py --book --theme dark --covers-theme grimoire --atlas --atlas-per-page 5 --transitions --piano-uniform-off all -o 12_tone_torus_screen.pdf
```
