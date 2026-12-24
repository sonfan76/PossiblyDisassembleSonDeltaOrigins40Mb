# 12-TONE TORUS & M68K SYNTH WORKSTATION \u2014 DEVELOPER HANDOFF MANUAL (v430)

## 1. CURRENT BASELINE & KEY FILES
- **Active Generator Script:** `generate_12_tone_torus-v430-cc0.py` (~1,561,630 bytes, CC0 1.0 Public Domain)
  - Synced in `~/test3/`, `~/test3/testmore/`, and `~/test3/extraextratests/`
- **Previous Baseline:** `generate_12_tone_torus-v429-cc0.py` -> tested via `make_v429a.py` (`generate_12_tone_torus-v429a-cc0.py`) -> promoted to `v430`
- **PDF / Book Compendium Baseline:** `v413` (`orig_pre` above `# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR` \u2014 100% untouched)
- **Z80 Driver Binary Hash (`Z80DriverBin`):** `1807f3dfd530` (~37.6 kHz cycle-counted PCM wavetable + 808 drum mixer)
- **Bank 0 PCM Pinning (`PCMWaveBank`):** `$002000` (must remain strictly `< $008000` so the Z80 `$6000` bank register never requires dynamic switching mid-sample)
- **Assembler & Verifier:** `/opt/BIN/vasmm68k_mot` and `verify_rom.py`

---

## 2. WHAT CHANGED IN v430 (TRUE ROOT-RELATIVE MIDI VISUALS ON TORUS & ATLAS)

### Root Cause Diagnosed
- In `v290` / `v326`, both `RebuildMidiTorus` (held MIDI notes) and `TickMidiArp` (`.TmaMod12`, MIDI arpeggiator lead cell) added `addi.w #17` (`+12 + 5`, copied from `TriggerFMNote0` where note `0 = F`).
- Because standard MIDI already defines `60 = C4` (`60 mod 12 = 0`), adding `+17` instead of `+12` shifted all live MIDI highlights **+5 semitones (a Perfect 4th)** across:
  1. Main Torus 12-wedge ring,
  2. Main `[GTR]` / `[PNO]` / `[PCM]` 16-cell strip,
  3. Guitar Atlas 2-octave piano roll (`ALL OCTAVES` mode), and
  4. All 5 Guitar Atlas fretboards (`6-STR`, `7-STR`, `8-STR`, `4-BASS`, `5-BASS` in `ALL OCTAVES` mode).
- Meanwhile, the **4-Wall 128-MIDI Pinwheel Scale Detector** (`DetGetKeyState128`) and Guitar Atlas `EXACT PITCH` mode (`AtlasCheckExactSemi`) read raw `RAM_MIDI_NOTES` (`0..127`) without `+5` and were already accurate.

### Implementation (`v429a` -> `v430`)
- **Work RAM Allocation:** `RAM_MIDI_TORUS_ATLAS_KYBD_FIX equ $FFAE02` (free even-aligned word immediately following `RAM_RUN_CUR_OCT equ $FFAE00`; emits 0 ROM bytes).
- **Boot Initialization (`EntryPoint`):** `move.w #1,RAM_MIDI_TORUS_ATLAS_KYBD_FIX` (explicitly initialized since `.ClrRAM` clears `$FF0000..$FF07FF`).
- **Runtime Behavior:**
  - `RAM_MIDI_TORUS_ATLAS_KYBD_FIX = 1` (**default**): `RebuildMidiTorus` and `TickMidiArp` use `addi.w #12`, aligning all Torus, Strip, Atlas Piano Roll, and Atlas Fretboard highlights 1:1 with the active root (`Cell 0 = root`) and the Pinwheel Scale Detector.
  - `RAM_MIDI_TORUS_ATLAS_KYBD_FIX = 0` (**legacy fallback**): Adds `addq.w #5` (`+17` total) to restore pre-`v430` `+5` semitone behavior if ever needed for comparison.
- **100% Untouched Subsystems:**
  - 4-Wall Pinwheel Scale Detector (`Det*`, `DetScaleLUT`),
  - Joypad note play (`X, Y, Z, A, B, C`),
  - Audio pitch tables (`MidiNoteToPitch16`, `TriggerFMNote0`, YM2612/PSG/Z80),
  - Z80 driver binary (`1807f3dfd530`),
  - `v413` PDF/Book compendium & CLI/Main sections.

---

## 3. VERIFIED BUILD & TEST MATRIX (v429a / v430)
- **Linear 2.00 MiB Album Build:**
  - `PASS [12_tone_torus_v429a.bin]: LINEAR (2.00 MiB, end=$001FFFFF) | Z80=1807f3dfd530 | PCMWaveBank=$002000`
- **5 GiB FEVERDREAM Sidecar Build (`build_feverdream_5gb.sh`):**
  - Assembled, verified via `verify_rom.py`, concatenated `.feverdream.bin` sidecar to exact `5,368,184,832` bytes (`5119.94 MiB` + header), and verified clean.
- **BlastEm + `vkeybd` Hardware/MIDI Visual Verification:**
  - Confirmed 1:1 pitch-class alignment across `[E]` Harmonic Minor (`6-STR`), `[C]` Major Ionian (`6-STR`), Main `[PNO]`/`[GTR]` strip, and all 4-Wall Pinwheel Scale Detector modes.

---

## 4. WORK RAM TAIL MAP (`$FFAD00..$FFAE02`)
- `$FFAE00`: `RAM_RUN_CUR_OCT` (word \u2014 Scale-Run active octave `0..7`)
- `$FFAE02`: `RAM_MIDI_TORUS_ATLAS_KYBD_FIX` (word \u2014 `1`=Fixed true MIDI `+12` default, `0`=Legacy `+5` shift `+17`)
- **Next Free Even-Aligned Work RAM Word:** **`$FFAE04`** (68000 stack starts at `$00FFFE00`; remember `.ClrRAM` only zeroes `$FF0000..$FF07FF`, so always initialize new `$FF0800+` variables explicitly in `EntryPoint`).

---

## 5. MANDATORY PYTHON PATCHER & 68000 ENGINEERING RULES
1. **Incremental Development & Promotion:** Patch `generate_12_tone_torus-v430-cc0.py` -> `generate_12_tone_torus-v430a-cc0.py` via a standalone `make_v430a.py` script; test with `/opt/BIN/vasmm68k_mot`, `verify_rom.py`, and `blastem` before promoting to `v431`.
2. **No Triple Quotes Inside Emitted 68k Line Lists:** Always use single-quoted Python string literals (`'        "...",\n'`) in patcher scripts and `rep_once(text, old, new, label)` with `assert cnt == 1`.
3. **Section Parity Guards:** Split on `# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR` and `# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR` and assert `orig_pre` (`v413` PDF/Book) and `orig_post` (CLI/Main) remain byte-for-byte identical unless intentionally editing PDF/CLI code.
4. **Preserve All Existing Comments:** Never delete or overwrite existing assembly comments; tag all new lines with `; [TAG-v430a]`.
5. **68000 Branch & Label Safety:** Always use `.w` branches (`bne.w`, `beq.w`, `bra.w`), never `.s`, and never insert non-dotted global labels inside routines that use `.local` labels.
6. **Build Naming Convention:** Omit `_noalbum` on standard `--no-album` builds (`12_tone_torus_v430.bin`); use `_album` only when building with the 35-track jukebox included (`12_tone_torus_v430_album.bin`).

---

## 6. STANDARD BUILD COMMANDS
```bash
# Fast No-Album Synth/MIDI Build (default naming)
python3 generate_12_tone_torus-v430-cc0.py --no-album --genesis-asm 12_tone_torus_v430.asm
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v430.bin 12_tone_torus_v430.asm
python3 verify_rom.py 12_tone_torus_v430.bin
blastem 12_tone_torus_v430.bin

# Full 2.00 MiB Album Build
python3 generate_12_tone_torus-v430-cc0.py --genesis-asm 12_tone_torus_v430_album.asm
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v430_album.bin 12_tone_torus_v430_album.asm
python3 verify_rom.py 12_tone_torus_v430_album.bin
```
