# Handoff & Architecture Notes: 12-Tone Torus ROM Workstation Manual (`v429`)

## 1. Overview & File Map (`~/prototype/wip/`)
This documentation pipeline builds the unified **9-page Sega Genesis / Mega Drive ROM Manual & Compendium Guide** (`quickref_manual_12t_rom.pdf`) for `generate_12_tone_torus-v429-cc0.py` (`12t429.bin`) using **Python 3.9+ and WeasyPrint**.

* **`quickref_build_manual.py`** \u2014 Standalone, single-pass CLI generator producing `quickref_manual_12t_rom.pdf` (9 pages by default).
* **`pack_manual.py`** \u2014 Local build packer that reads the 5 standalone section scripts off disk and embeds them verbatim into `quickref_build_manual.py` without modifying a single byte of their HTML, CSS, or SVG code.
* **Standalone Section Generators (Sources of Truth):**
  1. `build_rom_quickstart.py` (`quickstart`, **Page 1**): Dual 6-button Genesis controller layout + 104-key BlastEm/Kega keyboard locator map + controls table.
  2. `build_rom_main_hud.py` (`hud`, **Page 2**): Annotated 12-Tone Torus CRT HUD, 3/4 sound engine slots (`[GTR]`, `[PNO]`, `[PCM]`, optional `[ALB]`), 14 play/arp modes, SN76489 PSG layers, YM2612 Ch 4/5 stereo delay, 6 Z80 808 drum grooves, 80-entry Playbook, and Rameau 1726 / 4 concert tunings.
  3. `build_rom_menus.py` (`menus`, **Pages 3\u20135**): `MODE+START` (`F+ENTER`) Sonic-style Settings Overlay reference (`PAGE 1` 22 rows, `PAGE 2` 15 rows + MIDI deep dive, `PAGE 3` 19 rows + `INST` rolling wheels).
  4. `build_rom_editors.py` (`editors`, **Pages 6\u20137**): Vertical 24-Fret Guitar & Piano Atlas, 4-Op YM2612 FM Synth Editor (`USR 000..127` Copy-on-Edit), 1,024-Sample WAV Oscilloscope Editor (`USR WAV 00..30`), 4-Wall 128-MIDI Pinwheel Scale Detector (`DetScaleLUT`), and Linux MIDI Studio (`start_dual_genesis_studio.py`, `vkeybd`, `aconnectgui`).
  5. `build_compendium_and_rom_builder.py` (`compendium`, **Pages 8\u20139**): Compendium CLI options, `--flyleaves [duplex|saddle]` (explicitly noting why KDP/Lulu POD omits flyleaves), `--section-breaks [recto|page]`, all 14 themes, `.pk3`/`.zip`/`.otf` cover font scanner, KDP/Lulu POD wrap/spine specs & schematic, 68000/SSF2/XTE memory map, `vasmm68k_mot` quick-build recipes, and tested `v429` 140pp/785pp/787pp ClearKeys & POD commands.

---

## 2. Critical Technical Rules (DO NOT VIOLATE)

1. **NEVER merge or regex-rewrite CSS across sections.**
   * Each standalone generator has tightly calibrated `@page` margins, font sizes, and table paddings tuned to fill ~98\u201399% of its target page(s).
   * Always render each section's HTML independently in memory via `HTML(string=html).render()` and stitch the rendered `Page` objects together with `base_doc.copy(all_pages)` (as implemented in `pack_manual.py` / `quickref_build_manual.py`).
   * Do **not** shell out to `/tmp/` sub-scripts or `pdfunite`.

2. **Standalone XML SVG Entity Rule (`data:image/svg+xml;base64,...`).**
   * WeasyPrint parses base64-encoded `<img>` SVGs as strict standalone XML, which only defines `&amp;`, `&lt;`, `&gt;`, `&quot;`, and `&apos;`.
   * Named HTML entities like `&rarr;`, `&le;`, `&ge;`, `&times;`, `&minus;`, `&bull;`, `&ndash;`, `&mdash;`, or `&plusmn;` will cause WeasyPrint's XML parser to silently drop the entire SVG graphic. Always convert them to numeric character references (`&#8594;`, `&#8804;`, `&#8805;`, `&#215;`, `&#8722;`, `&#8226;`, etc.) inside `svg_img()`.

3. **SVG Namespace Split.**
   * Keep the split SVG namespace string (`ns = "http://w3.org" + "/2000/svg"`) inside generator scripts.

4. **Template String Replacement.**
   * When `pack_manual.py` generates `quickref_build_manual.py`, use a plain `'''...'''` template with a placeholder token (`TEMPLATE.replace("__MODULES_REPR__", repr(mods))`)\u2014never wrap a large Python source template in an outer `f'''...'''` where brace-doubling can corrupt inner f-strings.

---

## 3. CLI Usage & Commands

### Rebuild `quickref_build_manual.py` after editing any standalone `build_*.py` script:
```bash
python3 pack_manual.py && python3 quickref_build_manual.py
```

### Supported CLI Flags on `quickref_build_manual.py`:
* `-o, --output` \u2014 Output PDF filename (default: `quickref_manual_12t_rom.pdf`; alternative naming ideas documented in docstring: `operations_12_tone_torus_rom.pdf`, `12t_rom_operations.pdf`, `handbook_12_tone_torus_rom.pdf`, `manual_12_tone_torus_rom.pdf`).
* `--sections` \u2014 Comma-separated list and order of modules (default: `quickstart,hud,menus,editors,compendium`). Example for ROM-only manual without Compendium/POD guide: `--sections quickstart,hud,menus,editors`.
* `--menu-badge-pos {sub-center,inline-top}` \u2014 Placement of `MODE+START` / `(F+ENTER)` pills in `menus` (default: `sub-center`).
* `--include-dedication` \u2014 Renders the `DEDICATED TO MIRCEA KITSUNE & MJ CC0` line inside the CRT HUD SVG on Page 2.
* `--include-album` \u2014 Includes the optional `[ALB]` CC0 Chiptune Jukebox row in the Sound Engine Slots table on Page 2.

---

## 4. How to Add a New Module (e.g., Hardware MIDI & Soldering Pinout Guide)
1. Create a standalone generator (e.g., `build_rom_hardware.py`) with its own `CSS_HARDWARE` and `build_hardware_pages()` function, verifying its exact page count standalone.
2. Add `("hardware", "build_rom_hardware.py")` to `SOURCES` in `pack_manual.py`.
3. Add an `elif sec == "hardware":` branch inside `TEMPLATE` in `pack_manual.py` that builds its HTML string and appends `HTML(string=html).render()` to `docs`.
4. Run `python3 pack_manual.py && python3 quickref_build_manual.py`.
