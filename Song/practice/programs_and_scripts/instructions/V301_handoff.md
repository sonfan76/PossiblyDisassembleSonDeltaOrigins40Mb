# 12-Tone Torus & M68K Free the Software \u2014 `v301-cc0` Handoff Document

## 1. Current Baseline & Verified Deliverables (`v301-cc0`)
- **Primary Generator Script:** `generate_12_tone_torus-v301-cc0.py` (603,590 bytes; Devuan Linux, Python 3.9+, `vasmm68k_mot` in `/opt/BIN/vasmm68k_mot`)
- **Patcher Script:** `make_v301.py` (transforms `generate_12_tone_torus-v300-cc0.py` -> `generate_12_tone_torus-v301-cc0.py` with zero triple-quoted strings)
- **Verified `v301` ROM Binaries (all 4 passed `verify_rom.py`):**
  1. `12_tone_torus_v301.bin` \u2014 Extended WOPN2 Full 35-Track Album + Scale ROM (4 MB; `Z80 SHA256=c4a8eaaa4e51`, `PCMWaveBank=$006000`)
  2. `12_tone_torus_v301_cc0.bin` \u2014 CC0 Scale-Only ROM (512 KB; `Z80 SHA256=c4a8eaaa4e51`, `PCMWaveBank=$004000`)
  3. `12_tone_torus_album_v301_cc0.bin` \u2014 CC0 Full 35-Track Album + Scale ROM (4 MB; `Z80 SHA256=c4a8eaaa4e51`, `PCMWaveBank=$004000`)
  4. `12_tone_torus_v301_wopn.bin` \u2014 Extended WOPN2 Scale-Only ROM (512 KB; `Z80 SHA256=c4a8eaaa4e51`, `PCMWaveBank=$006000`)

---

## 2. What Changed in `v301-cc0` (vs. `v300-cc0`)
1. **Classic Centered 32-Column Single-Column Settings Window (`Cols 4..35`):**
   - Restored full-width labels (14 bytes) and values (13 bytes) for all 28 settings (`0..27`), with Torus/HUD peek on the left/right edges, Sonic & Tails emblems flanking Row 1, and the `P1` / `P2` status monitor inside Row 26.
2. **3-Page Top Tab Bar (`PAGE 1   PAGE 2   PAGE 3`):**
   - Controlled by `RAM_MENU_PAGE` (`$FF0192`, word: `0=Page 1`, `1=Page 2`, `2=Page 3`, reset to `0` on `RESET ALL`).
   - Active page tab is highlighted crisp white (`Pal 2`, no cursor on the tab bar).
   - Pressing **Down** past `EXIT MENU` (or **Up** from Row 0) highlights the top tab bar (`RAM_MENU_ROW == -1`), where **Left/Right** cycles `PAGE 1 <-> PAGE 2 <-> PAGE 3`, and **Down** enters Row 0 of the selected page.
3. **Preserved All 28 Internal Setting IDs (`0..27`) & Pinned Footer Actions:**
   - Zero renumbering of internal IDs `0..27` or `.Edit...` handlers.
   - `RESET ALL` (`26`) and `EXIT MENU` (`27`) are always pinned to VDP Rows 24 and 25 at the bottom of every page (with blank navy filler rows above them on sparse pages):
     - **Page 1 (`MenuPage1IDs`, 24 rows):** IDs `0..21` (`HARM INT` through `SCALE ORDER`) + `26` (`RESET ALL`) + `27` (`EXIT MENU`)
     - **Page 2 (`MenuPage2IDs`, 6 rows, 18 open slots):** IDs `22..25` (`COLOR THEME`, `MIDI MODE`, `MIDI KEYS`, `PORT 2 MODE`) + `26` (`RESET ALL`) + `27` (`EXIT MENU`)
     - **Page 3 (`MenuPage3IDs`, 2 rows, 22 open slots):** `26` (`RESET ALL`) + `27` (`EXIT MENU`)
4. **100% Audio, Z80, MIDI & PDF/Book Parity:**
   - Everything outside the Settings menu (`EntryPoint` through `DrawScreen`, `Z80DriverBin`, `PCMWaveBank`, `FNumTables`, `FMPatchBank`, `WriteVoicePitch`, `ApplyPianoPan0/1`, MIDI handlers, and the `v271` PDF/Book + CLI sections) is completely untouched.

---

## 3. Build & Verification Commands (Devuan Linux)
```bash
# 1. Extended WOPN2 Full 35-Track Album + Scale ROM (4 MB)
python3 generate_12_tone_torus-v301-cc0.py --use-wopn --genesis-asm 12_tone_torus_v301.asm
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v301.bin 12_tone_torus_v301.asm

# 2. CC0 Scale-Only ROM (512 KB)
python3 generate_12_tone_torus-v301-cc0.py --no-album --genesis-asm 12_tone_torus_v301_cc0.asm
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v301_cc0.bin 12_tone_torus_v301_cc0.asm

# 3. CC0 Full 35-Track Album + Scale ROM (4 MB)
python3 generate_12_tone_torus-v301-cc0.py --genesis-asm 12_tone_torus_album_v301_cc0.asm
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_album_v301_cc0.bin 12_tone_torus_album_v301_cc0.asm

# 4. Extended WOPN2 Scale-Only ROM (512 KB)
python3 generate_12_tone_torus-v301-cc0.py --no-album --use-wopn --genesis-asm 12_tone_torus_v301_wopn.asm
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v301_wopn.bin 12_tone_torus_v301_wopn.asm

# Verify all 4 ROM invariants
python3 verify_rom.py 12_tone_torus_v301.bin
python3 verify_rom.py 12_tone_torus_v301_cc0.bin
python3 verify_rom.py 12_tone_torus_album_v301_cc0.bin
python3 verify_rom.py 12_tone_torus_v301_wopn.bin
```

---

## 4. Critical Architectural Invariants (Must Enforce in `v302+`)
1. **PDF/Book & CLI Parity (`v271` Baseline):** Never modify lines before `# === BEGIN SEGA GENESIS` or after `# === END SEGA GENESIS`.
2. **Z80 Driver & `PCMWaveBank` Alignment:** Never modify `Z80DriverBin` (`$0000..$00B8`, SHA-256 prefix `c4a8eaaa4e51`) or remove `cnop 0,$2000` before `PCMWaveBank`.
3. **32-Bit Jumps Across `PCMWaveBank`:** Any call crossing `PCMWaveBank` (`>32 KB` offset) must use 32-bit `jsr`/`jmp` (never 16-bit `bsr.w`/`bra.w`).
4. **Work RAM Allocation:** All Work RAM variables are 16-bit words on even addresses. Next available even Work RAM word is **`$FF0194`** (`$FF0192` is `RAM_MENU_PAGE`).
5. **Settings Menu Capacity:** Next new setting ID is **`28`** (18 free slots on **Page 2**, 22 free slots on **Page 3**). Keep `ValJumpTable` local (`.ValJumpTable`) inside `DrawSettingsOverlay` so `vasm` scopes `.Val...` labels properly.
6. **Patcher & Chat Formatting Rules:** Write standalone Python 3.9+ patchers using `"\n".join([...])` lists (no triple-quoted strings) and keep code blocks concise (<100 lines per block) for clean `nedit` copy-paste.

---

## 5. Planned Next Steps for `v302`
- **MIDI Mod Wheel (`CC 1`) Destination Router (`ID 28`, `$FF0194` on Page 2):**
  - Currently `.PmbCC` routes `CC 1` directly to `RAM_AUTO_VIB`.
  - Add a **`MOD WHEEL`** setting on Page 2 (`0=VIBRATO`, `1=OP WARP`, `2=DETUNE`, `3=ARP PAT`, `4=OFF`) so physical MIDI keyboard mod wheels can control expressive parameters live.
- **Additional Page 2 / Page 3 Controls (`$FF0196+`):**
  - `CC 64` Sustain Pedal (`ON / OFF`)
  - `MIDI PROTO` selector (`CC0 NIBBLE`, `GENMDM`, `EVERDRIVE USB`)
  - `NUT COLOR` selector (`$FF0142` already allocated: `GREY`, `GOLD`, `BRASS`, `BONE`, `CYAN`, `MAGENTA`, `EMERALD`)
