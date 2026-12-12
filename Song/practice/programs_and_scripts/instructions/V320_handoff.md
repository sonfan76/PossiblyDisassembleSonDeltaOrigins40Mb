# HANDOFF DOCUMENT: 12-TONE TORUS & M68K SYNTH ROM (v320 MILESTONE)
**License:** CC0 1.0 Public Domain  
**Target Platform:** Sega Genesis / Mega Drive (Motorola 68000 + Yamaha YM2612 + TI SN76489 PSG + Z80 PCM)  
**Host Environment:** Devuan Linux (`vasmm68k_mot`, `blastem`, `alsa_to_blastem3.py`, `vkeybd`)  
**Verified Active Artifacts:**
- Generator: `generate_12_tone_torus-v320-cc0.py`
- Assembly: `12_tone_torus_v320_cc0.asm`
- ROM Binary: `12_tone_torus_v320_cc0.bin` (Verified via `verify_rom.py`: `Z80 SHA256=c4a8eaaa4e51 | PCMWaveBank=$004000`)
- ALSA MIDI Bridge: `alsa_to_blastem3.py` (16-channel nibble forwarding + `-v` / `--verbose` / `--midipeek` flag)
- Exclusive Card 0 Launcher: `run_blastem_pc.sh`

---

## 1. Summary of Changes Completed Across This Session (`v302` -> `v320`)

1. **7-Mode `MIDI SUSTAIN` + Smooth YM2612 Hardware Release Tail (`v302`, `v311`\u2013`v314`, `v316`):**
   - `RAM_MIDI_SUSTAIN` (`$FF0194`) supports 7 modes on Page 2 (`ID 28: MIDI SUSTAIN: `):
     - `0 = OFF`: Instant Note-Off on release (unless `CC 64 >= 64`).
     - `1 = HOLD (CC64)`: Infinite sustain until `CC 64 < 64` or switched back to `OFF`.
     - `2 = QUICK (0.5S)`: 30-frame (0.5s) per-voice auto-release (`SoftenMidiVoiceRelease` sets `RR=6` / `$56` before `MidiKeyOffCh`).
     - `3 = SHORT (1.5S)`: 90-frame (1.5s) per-voice auto-release (`RR=6` / `$56`).
     - `4 = MEDIUM (3.0S)`: 180-frame (3.0s) per-voice auto-release (`RR=5` / `$55`).
     - `5 = LONG (6.0S)`: 360-frame (6.0s) per-voice auto-release (`RR=5` / `$55`).
     - `6 = 1-CHORD LATCH`: Holds chord and automatically flushes the previous latched chord (`FlushMidiSustain`) when a fresh note is struck after all physical keys (`RAM_MIDI_HELD == 0`) were lifted, plus a 12-second (`720`-frame) auto-fade safety cap controlled by `RAM_LATCH_CAP` (`$FF01A8`: `1` = 12s auto-fade default, `0` = infinite latch).
   - `RAM_MIDI_HELD` (`$FF0196`) tracks the 5-bit physical key-down mask across MIDI voice slots `0..4`.
   - `RAM_MIDI_SUSTMR` (`$FF019C..$FF01A5`, 5 words) holds per-slot countdown timers ticked in `TickMidiArp` (`move.w 2(sp),d5` stack reload verified in `v314`).
2. **Independent Joypad vs. MIDI Envelopes (`v315`):**
   - Allocated `RAM_JOY_ACTIVE` (`$FF01A6`, word) in `.DispatchArt` (`UpdateLiveScaleSynth`) so releasing Sega 6-button controller keys (`d4 == 0`) always runs one clean Joypad release pass even while `RAM_MIDI_LAST >= 0` (active MIDI note or sustain tail), preventing controller keys from latching during MIDI sustain.
3. **Live Mode-Specific `SUS:` HUD Badge & Visibility Gate (`v317`\u2013`v320`):**
   - Renders 8-character mode-specific tags (`'        '`, `'SUS:HOLD'`, `'SUS:0.5S'`, `'SUS:1.5S'`, `'SUS:3.0S'`, `'SUS:6.0S'`, `'SUS:LTCH'`) at VDP Plane A Row 22, Cols 31..38 (`$4B3E0003`), aligned flush right directly beneath `440HZ`.
   - Gated by `RAM_SUS_HUD_VIS` (`$FF01AA`, word): `0 = HIDDEN`, `1 = AUTO-MIDI` (default: shows `SUS:...` only when `RAM_PORT2_MIDI != 0`, `RAM_MIDI_HEAD != 0`, or `RAM_MIDI_LAST >= 0`), `2 = ALWAYS`.
   - Routes all `.EditMidiSustain` paths through `.HsiFullRedraw` so the HUD badge updates immediately on Page 2 edits.
4. **16-Channel + Omni MIDI Routing (`v308` + `alsa_to_blastem3.py`):**
   - `RAM_MIDI_CHAN` (`$FF0198`) on Page 2 (`ID 29: MIDI CHAN  : `) defaults to `0 = ALL (OMNI)` (plug-and-play for multi-channel controllers like the **Yamaha EZ-AG** transmitting strings on `CH 01..06` and **Roland JX-03**) or filters strictly to `1..16` (`CH 01`..`CH 16`).
   - `alsa_to_blastem3.py` preserves incoming ALSA channel nibbles (`0x90 | ch`, `0x80 | ch`, `0xB0 | ch`, `0xC0 | ch`, `0xE0 | ch`) and supports `-v` / `--verbose` / `--midipeek` live event logging.
5. **Full Real-Time MIDI CC & Pitch Bend Suite (`v303`\u2013`v307`):**
   - `$E0` Pitch Bend: 5-voice live pitch bend (`Ch0..Ch4`) with 60 Hz Joypad spring-back disabled while `RAM_MIDI_LAST >= 0`.
   - `CC 1`: Mod Wheel / JX-03 `C2` Ribbon -> `RAM_AUTO_VIB` (`0..7`) + live `$B4..$B6` update (`RefreshMidiAutoVib`).
   - `CC 3` / `CC 11` (Expression) / `CC 76` (GM2 Vibrato Rate): Sweeps `RAM_LFO_SPEED` (`0..4`), auto-engaging `RAM_AUTO_VIB = 2` (`LUSH`) if `0`, and updating `$22` + `$B4..$B6` live.
   - `CC 10` (Pan): Center-detented around `64` (`0..25` = `PING-PONG`, `26..51` = `OB-XA WIDE`, `52..76` = `NORMAL`, `77..102` = `PIANO 5-V`, `103..127` = `PIANO 88(1-V)`).
   - `CC 64`: Sustain Pedal (`>= 64` ON + `DrawScreen`, `< 64` OFF + `FlushMidiSustain`).
   - `CC 74`: Brightness / VCF Cutoff -> `RAM_GTR_WARP` & `RAM_PNO_WARP` (`0..3`: `OFF`, `MYST`, `ALIEN`, `DRIFT`).
   - `CC 91`: Reverb / Delay -> `RAM_DLY_MODE` (`0..3`: `OFF`, `CHOR`, `SLAP`, `LONG`) + `TriggerDelayPedal` + `DrawScreen`.
   - `CC 93`: Chorus -> `RAM_VOICE_DETUNE` (`0..7`).
   - `CC 120` / `CC 123`: `MidiAllNotesOff` (clears sustain, timers, and voices).
   - `CC 121`: Reset All Controllers (`LFO=2 NORM`, `AUTO_VIB=0`, `STEREO=0`, `DETUNE=0`, `BEND=0`, `SUSTAIN=0` + `FlushMidiSustain`).
   - `$C0`: Program Change (`0..39` -> `INST 00..39`, plus `+128` when `EXT INST` is ON).
6. **Page 3 Guitar `NUT COLOR` Preset Selector (`v309`\u2013`v310`):**
   - `RAM_NUT_PRESET` (`$FF019A`, `0..6`) on Page 3 (`ID 30: NUT COLOR  : `) cycles `GREY ($0AAA)`, `GOLD ($02AE)`, `BRASS ($04CE)`, `BONE ($0CEE)`, `CYAN ($0EE2)`, `MAGENTA($0E2E)`, and `EMERALD($04E4)`.
   - Writes directly to `RAM_NUT_COLOR` (`$FF0142`) and VDP CRAM Pal 0 Color 8 (`$C0100000`) in `.EncApply` without calling `ApplyPalette` (avoiding overwriting active scale colors `$C006..$C00A`).
   - **Archival Note:** `LoadTrackMeta` (`[ALB]` song start) intentionally still calls `ApplyPalette`, producing a brief 1-tick theme-palette flash on `$C006..$C00A` before `DrawScreen` loads `ScaleColors`; leave `ApplyPalette` untouched unless explicitly requested.

---

## 2. Work RAM Map Additions (`$FF018A..$FF01AB`)

| Address | Symbol | Size | Purpose |
| :--- | :--- | :--- | :--- |
| `$FF018A` | `RAM_MIDI_LAST` | word | Most recent MIDI note (`0..127`, or `$FFFF` when MIDI idle) |
| `$FF018C` | `RAM_MIDI_STEP` | word | Active MIDI arpeggiator step index |
| `$FF018E` | `RAM_MIDI_MODE` | word | `0 = SYNTH (14)`, `1 = 5-VOICE POLY` |
| `$FF0190` | `RAM_MIDI_KEYS` | word | `0 = CHROMATIC`, `1 = SCALE SNAP`, `2 = WHITE-DEGREE`, `3 = CHROM-DEGREE` |
| `$FF0192` | `RAM_MENU_PAGE` | word | Active Settings Menu page (`0 = Page 1`, `1 = Page 2`, `2 = Page 3`) |
| `$FF0194` | `RAM_MIDI_SUSTAIN` | word | `0=OFF`, `1=HOLD (CC64)`, `2=QUICK`, `3=SHORT`, `4=MEDIUM`, `5=LONG`, `6=1-CHORD LATCH` |
| `$FF0196` | `RAM_MIDI_HELD` | word | 5-bit mask (`bits 0..4`) of physically held MIDI voice slots |
| `$FF0198` | `RAM_MIDI_CHAN` | word | MIDI channel filter (`0 = ALL (OMNI)`, `1..16 = CH 01..16`) |
| `$FF019A` | `RAM_NUT_PRESET` | word | Page 3 Guitar nut color preset index (`0..6`) |
| `$FF019C` | `RAM_MIDI_SUSTMR` | 5 words | `$FF019C..$FF01A5`: Per-slot 60 Hz sustain release countdowns |
| `$FF01A6` | `RAM_JOY_ACTIVE` | word | `1` while Joypad note buttons (`d4 != 0`) are held; triggers 1 release pass on key-up |
| `$FF01A8` | `RAM_LATCH_CAP` | word | `1 = 12s (720f)` auto-fade cap on `1-CHORD LATCH` (default), `0 = infinite` |
| `$FF01AA` | `RAM_SUS_HUD_VIS` | word | `SUS:` HUD badge policy (`0 = HIDDEN`, `1 = AUTO-MIDI` default, `2 = ALWAYS`) |

*Next free even-aligned Work RAM address: **`$FF01AC`**.*

---

## 3. Settings Menu Layout (`Mode + Start`)

- **Page 1 (`MenuPage1IDs`, 24 rows):** `IDs 0..21` (`HARM INT` through `SCALE ORDER`), `26` (`RESET ALL`), `27` (`EXIT MENU`).
- **Page 2 (`MenuPage2IDs`, 8 rows):** `22` (`COLOR THEME`), `23` (`MIDI MODE`), `24` (`MIDI KEYS`), `25` (`PORT 2 MODE`), `28` (`MIDI SUSTAIN`), `29` (`MIDI CHAN`), `26` (`RESET ALL`), `27` (`EXIT MENU`).
- **Page 3 (`MenuPage3IDs`, 3 rows):** `30` (`NUT COLOR`), `26` (`RESET ALL`), `27` (`EXIT MENU`).

---

## 4. Devuan Linux Audio & Launch Notes (Important for Next Session)

- **Exclusive Hardware Audio (`run_blastem_pc.sh`):** Uses `SDL_AUDIODRIVER=alsa AUDIODEV=plughw:0,0 blastem "$ROM" &` followed by `python3 alsa_to_blastem3.py &` and `aconnect` (`Boutiq` / `Virtual Keyboard` -> `aseqdump`). Works reliably every time, though `plughw:0,0` holds Card 0 exclusively.
- **Shared Audio (`blastem "$ROM"` without `SDL_AUDIODRIVER=alsa`):**
  - Never pass `SDL_AUDIODRIVER=alsa` without `AUDIODEV=plughw:0,0` on Devuan\u2014SDL's raw ALSA backend hangs on a black screen at `Min samples buffered before audio start: 800`.
  - Never kill BlastEm with `xkill`\u2014severing the X11 socket leaves the user audio server (`pipewire` / `pulseaudio`) stream wedged so subsequent `blastem` launches hang until `pulseaudio -k` / `pkill -HUP pipewire` is run.
  - Also ensure `alsa_to_blastem3.py` is located in the working directory (or resolved via `$SCRIPT_DIR` / `$SCRIPT_DIR/..`) before launching the MIDI bridge.

---

## 5. Mandatory Frozen Invariants

1. **`v271` PDF/Book Parity:** Never modify code above `# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR` or below `# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR`. Always verify against `generate_12_tone_torus-v271-cc0.py` if present.
2. **Z80 Cycle-Counted DAC Driver (`Z80DriverBin`, `$0000..$00B8`):** Must stay exact 185 bytes (`Z80 SHA256=c4a8eaaa4e51`) with `JR Z,+9` at `$00AB`.
3. **`PCMWaveBank` Alignment:** Keep `cnop 0,$2000` before `PCMWaveBank` (`$004000`) so the 8KB bank never crosses a `$8000` Z80 bank boundary.
4. **Python Patcher Conventions:** Standalone patchers (`make_v321.py`, etc.) must be Python 3.9+ compatible, use **zero triple-quoted strings** inside generated patchers, use single-match `sub1()` assertions, and include line-by-line 68000 assembly comments.
5. **Motorola Local-Label Scoping (`vasm`):** Never insert a global label (`Label:`) inside the middle of a routine that uses `.LocalLabel` branches above and below it.

---

## 6. Build & Verify Commands (Devuan Linux)

```bash
python3 generate_12_tone_torus-v320-cc0.py --no-album --genesis-asm 12_tone_torus_v320_cc0.asm && \
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v320_cc0.bin 12_tone_torus_v320_cc0.asm && \
python3 verify_rom.py 12_tone_torus_v320_cc0.bin && \
bash run_blastem_pc.sh 12_tone_torus_v320_cc0.bin
