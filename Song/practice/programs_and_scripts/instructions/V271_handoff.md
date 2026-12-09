# 12-Tone Torus & Sega Genesis 68000 ROM Generator \u2014 Handoff (`v271` Baseline)

## 1. Current Verified Release (`v271`)
* **Master Generator Script:** `generate_12_tone_torus-v271-cc0.py` (CC0 1.0 Public Domain)
* **Build Script:** `build_v271.py` (reads `generate_12_tone_torus-v270-cc0.py` read-only)
* **Exhaustive Test Suite:** `extraextratests/run_exhaustive_tests.py` (version-agnostic; auto-detects highest `vXXX` in directory; **63/63 PASS**)
* **Assembled Sega Genesis ROMs (`/opt/BIN/vasmm68k_mot`):**
  * `12_tone_torus_v271_cc0.bin` (`SCALE_COUNT equ 60`, `PLAYBOOK_COUNT equ 80`, CC0 patches `00..39`)
  * `12_tone_torus_v271_wopn.bin` (`SCALE_COUNT equ 60`, `PLAYBOOK_COUNT equ 80`, CC0 `00..39` + `.wopn` `128..255`)
* **Generated PDF Compendiums (`v271`):**
  * `12_tone_torus_master_grimoire_7pp_140pp-v271.pdf` (`--atlas-per-page 5`, 211 total pages / 209 interior pages)
  * `12_tone_torus_hero_grimoire_787pp-v271.pdf` (`--atlas-per-page 1`, 787 total pages / 785 interior pages)
* **GitHub Archive (`main` @ `bf1b80c`):** `Song/practice/programs_and_scripts/`

---

## 2. What Changed in `v270` & `v271` (Intentional PDF/Book Baseline Update)
**CRITICAL FOR FUTURE DEVELOPERS & AI ASSISTANTS:**
`v271` intentionally superseded `v35` (and `v270`) as the **PDF/Book Compendium Invariant Baseline**. All future 68k ROM patchers (`v272+`) **MUST assert PDF/Book parity against `v271`**, NOT `v35`:
```python
assert s.partition("# === BEGIN SEGA GENESIS") == v271_head
