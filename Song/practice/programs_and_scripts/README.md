# The 12-Tone Torus & Loop Compendium (`v35` — CC0 1.0 Public Domain)

**Dedicated in memory of Mircea Kitsune.**
To the extent possible under law, all code, diagrams, scale tables, and Sega Genesis / Mega Drive 68000 assembly sources in this compendium are dedicated to the public domain under **CC0 1.0 Universal**.

---

## 1. Master Grimoire Editions (Recommended Builds First)

Place your custom cover font archive (e.g., `font-anatolianmotif.pk3`) in the same folder as `generate_12_tone_torus-v35-cc0.py` (it is auto-discovered automatically) and run:

### A. Compact Studio Master Grimoire (`198 Pages` — 4 Keys/Page Atlas + Transition Guide)
Includes Pitch-Black Grimoire Covers, Guitar Single-String Loops (`0-15`), Transposed Synth/Piano Loops (`C / F# / Bb`), the 12-Key 24-Fret Multi-Instrument Atlas (`4 keys/page`), the 16-Recipe Songwriter's Modulation Playbook, the 48-Scale Transition Guide, and a dynamic page-numbered Back Cover TOC:

```bash
python3 generate_12_tone_torus-v35-cc0.py \
  --book --theme light --covers-theme grimoire \
  --atlas --atlas-per-page 4 --transitions \
  -o 12_tone_torus_master_grimoire_198pp-v35.pdf
```

### B. Full-Page Archival Master Grimoire (`630 Pages` — 1 Key/Page Full Vertical Necks)
Same complete compendium, with full-page vertical 24-fret neck diagrams (`6-String Guitar`, `8-String Guitar`, `5-String Bass`, `4-String Bass`, and `2-Octave Keyboard`) for all 48 scales across all 12 chromatic keys:

```bash
python3 generate_12_tone_torus-v35-cc0.py \
  --book --theme light --covers-theme grimoire \
  --atlas --atlas-per-page 1 --transitions \
  -o 12_tone_torus_master_grimoire_630pp-v35.pdf
```

---

## 2. Standard Compendium & Theme Recipes

| Edition / Goal | Command |
| :--- | :--- |
| **34-Page Core Grimoire** (Guitar + Keyboard, no Atlas/Transitions) | `python3 generate_12_tone_torus-v35-cc0.py --book --theme light --covers-theme grimoire -o grimoire_34pp-v35.pdf` |
| **Standalone Scale Transition & Modulation Guide** (`22 Pages`) | `python3 generate_12_tone_torus-v35-cc0.py --book --theme light --covers-theme grimoire --transitions-only -o transition_guide_22pp-v35.pdf` |
| **Detailed Back Cover Edition** (Index + Reading Legend + CLI Box) | `python3 generate_12_tone_torus-v35-cc0.py --book --theme light --covers-theme grimoire --back-style detailed --atlas --atlas-per-page 4 --transitions -o master_detailed_back-v35.pdf` |
| **Pitch-Black Dark Mode Interior** | `python3 generate_12_tone_torus-v35-cc0.py --book --theme grimoire -o grimoire_dark_interior-v35.pdf` |
| **1986 Synth-Metal (`jp86`) or Stained-Glass Theme** | `python3 generate_12_tone_torus-v35-cc0.py --book --theme jp86 --covers-theme jp86 -o grimoire_jp86-v35.pdf` |
| **1984 Scalloped Maple (`yngwie`) Theme** | `python3 generate_12_tone_torus-v35-cc0.py --book --theme yngwie --covers-theme cathedral -o grimoire_yngwie-v35.pdf` |

---

## 3. Filtering, Custom Roots & Vector SVG Export

* **Single Scale or Specific Keys in the 24-Fret Atlas**:
  ```bash
  python3 generate_12_tone_torus-v35-cc0.py --book --theme light --covers-theme grimoire \
    --scale "Harmonic Minor" "Phrygian Dominant" --atlas --atlas-keys E A D -o harmonic_phrygian_EAD.pdf
  ```
* **Session Core Scales Only (`11 Core Scales`)**:
  ```bash
  python3 generate_12_tone_torus-v35-cc0.py --book --theme light --covers-theme grimoire --only-highlighted -o session_core-v35.pdf
  ```
* **All 12 Chromatic Keyboard Roots per Scale**:
  ```bash
  python3 generate_12_tone_torus-v35-cc0.py --instrument keyboard --keyboard-all-roots -o keyboard_12roots-v35.pdf
  ```
* **Standalone Vector SVGs (All 48 Torus Rings)**:
  ```bash
  python3 generate_12_tone_torus-v35-cc0.py --svg --svg-dir torus_svgs_v35
  ```
* **List All 48 Scales or All 14 Built-In Themes**:
  ```bash
  python3 generate_12_tone_torus-v35-cc0.py --list-scales
  python3 generate_12_tone_torus-v35-cc0.py --list-themes
  ```

---

## 4. Sega Genesis / Mega Drive 68000 ROM Export (`vasmm68k_mot`)

Generate the standalone Motorola 68000 assembly source and assemble a playable 512 KB Sega Genesis / Mega Drive `.bin` ROM cartridge:

```bash
python3 generate_12_tone_torus-v35-cc0.py --genesis-asm 12_tone_torus_genesis-v35.asm
/opt/BIN/vasmm68k_mot ./12_tone_torus_genesis-v35.asm -chklabels -nocase -L listings.txt -Fbin -o 12_tone_torus_genesis-v35.bin
```

### Cartridge Controls (Kega Fusion / BlastEm / Real Hardware)
* **D-Pad Left / Right**: Previous / Next Scale (`01/48` to `48/48`)
* **D-Pad Up / Down**: Jump `-7` / `+7` Scales
* **Button A**: Toggle Guitar Fret Strip vs. Piano Keyboard Strip
* **Button B**: Shift Piano Root (`C -> F# -> Bb -> Eb -> D -> A`)
* **Button C**: Cycle 4 Hardware CRAM Color Palettes (`Grimoire` / `Studio Light` / `Cathedral` / `JP86`)

---

## 5. Devuan Linux Setup

```bash
sudo apt update && sudo apt install -y weasyprint
chmod +x generate_12_tone_torus-v35-cc0.py
```





--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
* **Some notes:

v155 is a good "audio compare" base: when testing if anything really changed. There are more things after it but it's a good baseline for testing


v35 used to be the old PDF baseline but it is now

v271 as more scales were added.


* **Some commands:

* **ROM:

python3 generate_12_tone_torus-v300-cc0.py --genesis-asm 12_tone_torus_album_v300_cc0.asm && /opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_album_v300_cc0.bin 12_tone_torus_album_v300_cc0.asm && python3 verify_rom.py 12_tone_torus_album_v300_cc0.bin && python3 generate_12_tone_torus-v300-cc0.py --no-album --use-wopn --genesis-asm 12_tone_torus_v300_wopn.asm && /opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v300_wopn.bin 12_tone_torus_v300_wopn.asm && python3 verify_rom.py 12_tone_torus_v300_wopn.bin && python3 generate_12_tone_torus-v300-cc0.py --use-wopn --genesis-asm 12_tone_torus_album_v300_wopn.asm && /opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_album_v300_wopn.bin 12_tone_torus_album_v300_wopn.asm && python3 verify_rom.py 12_tone_torus_album_v300_wopn.bin


* **Book:

python3 generate_12_tone_torus-v300-cc0.py --book --theme light --covers-theme grimoire --atlas --atlas-per-page 5 --transitions -o 12_tone_torus_master_grimoire_7pp_140pp-v300.pdf

* **(big book)

python3 generate_12_tone_torus-v271-cc0.py --book --theme light --covers-theme grimoire --atlas --atlas-per-page 1 --transitions -o 12_tone_torus_master_grimoire_787pp-v271.pdf


* **Rom again:
python3 generate_12_tone_torus-v300-cc0.py --no-album --genesis-asm 12t300.asm && /opt/BIN/vasmm68k_mot -Fbin -o 12t300.bin 12t300.asm


* **(linux midi connect after running aconnect gui and plugging in some keyboard (or vkeybd))
* 
./run_blastem_pc.sh 12_tone_torus_v300_cc0.bin

Some more commands:
#Gen a small book with clear keys (ie the unused black keys get same as unused white keys in the scale so it's... clear):

python3 generate_12_tone_torus-v398-cc0.py --book --theme light --covers-theme grimoire --atlas --atlas-per-page 5 --transitions --piano-uniform-off all -o 12_tone_torus_master_grimoire_7pp_140pp-v398.pdf


#take a look

open 12_tone_torus_master_grimoire_7pp_140pp-v398.pdf


#make it the correct file name if it's good

mv 12_tone_torus_master_grimoire_7pp_140pp-v398.pdf 12_tone_torus_master_grimoire_5pp_clearkeys_140pp-v398.pdf



#gen the rom, but just the inbuilt stuff

python3 generate_12_tone_torus-v398-cc0.py --no-album --genesis-asm 12t398.asm && /opt/BIN/vasmm68k_mot -Fbin -o 12t398.bin 12t398.asm




















