# 12-Tone Torus & M68K Free Software Album \u2014 Release & Engineering Handoff (v339)
**License:** CC0 1.0 Universal (Public Domain)  
**Target Hardware:** Sega Genesis / Mega Drive (Motorola 68000 + Zilog Z80, YM2612 + SN76489 PSG)  
**Generator & Print Compendium:** Python 3 + WeasyPrint (`v271` PDF/Book Parity Verified)  

---

## 1. Final Release File Set (Clean GitHub Upload List)
Only these **5 files** are required for a complete, self-contained repository release (all intermediate `make_v3xx.py` patchers and legacy `.sh` / separate bridge `.py` scripts are superseded):

1. **`generate_12_tone_torus-v339-cc0.py`**  
   - Single-source generator producing both the print/PDF compendium (`--book`, `--atlas`, `--transitions`, custom `.pk3`/`.otf`/`.ttf` cover fonts) and the 68000/Z80 ROM (`--genesis-asm`).
   - Verified byte-for-byte parity with the `v271` PDF/Book baseline.
2. **`12_tone_torus_v339.asm`**  
   - Exported Motorola 68000 assembly source (`vasmm68k_mot -Fbin` compatible, zero warnings/errors).
3. **`12_tone_torus_v339.bin`**  
   - Assembled 336 KB Sega Genesis / Mega Drive ROM binary (flashcart and emulator ready).
4. **`start_dual_genesis_studio.py`**  
   - Self-contained Python studio launcher (zero external `.sh` or helper `.py` dependencies).
   - Supports Dual-Genesis Link + ALSA MIDI (`./start_dual_genesis_studio.py`), single-console mode (`--solo`), custom ROM paths, and live MIDI event monitoring (`--midipeek` / `-v`).
   - Uses `stdbuf -oL aseqdump`, exact child PID `/proc/<pid>/mem` targeting, and automatic `aconnect` wiring for Roland Boutique (`JX-03`) and `Virtual Keyboard`.
5. **`DUAL_GENESIS_CABLE.txt`**  
   - Hardware soldering diagram, DE-9 front/solder-cup pinouts, multimeter continuity checklist, and console configuration instructions.

---

## 2. Architecture & Milestone Summary (`v327` -> `v339`)

### A. Dual-Genesis Link Engine (`LINK ROLE` on Settings Page 3, `$FF0220`)
- **4 Link Modes:**
  - `OFF (SOLO)` (`0`): Default boot state; 100% native single-console operation with zero overhead.
  - `MASTER (TX)` (`1`, HUD `[MSTR]`): Polyphonic voice overflow\u2014routes 6th+ simultaneous MIDI notes (and 4th+ Joypad buttons when `LINK SOURCE != MIDI ONLY`) to the Slave console for **10\u201312 voice polyphony**.
  - `MASTER UNISON` (`2`, HUD `[UNIS]`): Mirrors all Note-On/Note-Off events to the Slave for **dual-YM2612 / FM+PCM layering** (e.g., `444HZ` Master + `440HZ` Slave for +15.7-cent analog-style dual-oscillator chorus).
  - `SLAVE (RX)` (`3`, HUD `[SLAV]`): Receives notes, Program Changes (`$C0`), Pitch Bend (`$E0`), and Control Changes (`$B0`) from the Master console.
- **Full Expression & CC Mirroring:** Mirrors Mod Wheel (`CC 1`), Volume (`CC 7`), Pan (`CC 10`), Sustain (`CC 64`), Delay (`CC 91`), Warp (`CC 93`), Detune (`CC 94`), Program Changes (`$C0`), and Pitch Bend (`$E0`).
- **Anti-Stuck-Note Protections:**
  - 64-byte TX/RX ring FIFOs (`$003F` mask) in Work RAM (`$FF0220..$FF02AF`).
  - Slot-wrap auto-release when voice slots cycle under heavy polyphony.
  - `AutoFlushSlaveIfIdle`: Automatically transmits `CC 123` (All Notes Off) when all Master keys and buttons lift.
- **Physical DE-9 Port 2 Serial + BlastEm IPC Coexistence:**
  - Interrupt-masked (`ori.w #$0700,sr`) 4800-baud 8-N-1 bit-banged serial TX/RX on Controller Port 2 (`IO_DATA2` `$A10005` / `IO_CTRL2` `$A1000B`) with CTS/READY flow control and an instant 0-cycle unplugged fast-exit (`btst #1,IO_DATA2`).
  - Restores `IO_CTRL2 = $40` / `IO_DATA2 = $40` when idle so BlastEm Controller 2 / dual-controller play works cleanly without phantom `P2:01-00` octave jumps.

### B. Opt-In `LINK SOURCE` (`$FF021A`, Indented Sub-Row on Settings Page 3)
- **`MIDI ONLY` (`0`, Default):** Keeps existing controller behavior (local-only Joypad play) while forwarding external MIDI to the Slave.
- **`ALL(MIDI+PAD)` (`1`):** Forwards both external ALSA/Port 2 MIDI and Joypad / dual-controller notes across the link.
- **`PAD ONLY` (`2`):** Forwards only Joypad / dual-controller notes across the link while keeping MIDI local to the Master.

### C. Sega Team Player Port 1 Multitap (`PORT 1 MODE` on Settings Page 3, `$FF0216`)
- **`AUTO (TAP)` (`0`, Default):** Probes the Sega Team Player `TH`/`TR` nibble signature (`$03`, `$0F`, `$00`, `$00`) on Controller Port 1 (`$A10003`); if detected, maps **Sub-Port 1A -> Pad 1** and **Sub-Port 1B -> Pad 2** (3-button and 6-button `X/Y/Z/Mode`), freeing **Controller Port 2** on real consoles for the 3-wire DE-9 link cable. Falls back automatically to standard 6-button reading if no multitap is present.
- **`STANDARD` (`1`):** Bypasses multitap probing completely (safe fallback for custom/wireless pads).
- **`TEAM PLAYER` (`2`):** Forces Team Player protocol on Port 1.

### D. Secret Page 2 Mandolin `X-Y-Z` Easter Egg (`$FF021C`, VDP Row 23)
- **Location:** Unlabeled bracket box `[ ]` pinned to **VDP Row 23** (slightly left of center, directly above `RESET ALL :` and `EXIT MENU :`) on **Settings Page 2** (`Row ID 41`).
- **4 Symbolic Speeds (Works on Real Hardware & BlastEm):**
  - `[ ]` (`0`, Default): Solid sustained hold on all buttons.
  - `[*]` (`1`, Hyper-Fast \u2014 30 plucks/sec): 1 frame on / 1 frame off Sicilian mandolin tremolo on Pad 2 `X-Y-Z` while all other buttons sustain solidly.
  - `[+]` (`2`, Fast \u2014 15 plucks/sec): 2 frames on / 2 frames off trill.
  - `[-]` (`3`, Medium \u2014 10 plucks/sec): 3 frames on / 3 frames off rhythmic pulse.

---

## 3. Quick-Start Verification Commands
```bash
# 1. Export & assemble ROM from master Python generator
python3 generate_12_tone_torus-v339-cc0.py --genesis-asm 12_tone_torus_v339.asm
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v339.bin 12_tone_torus_v339.asm

# 2. Launch Dual-Genesis Studio (Window 1 = SLAVE, Window 2 = MASTER / UNISON)
./start_dual_genesis_studio.py

# 3. Launch Solo-Genesis Studio
./start_dual_genesis_studio.py --solo

# 4. Generate Print/PDF Compendium (unchanged v271 parity)
python3 generate_12_tone_torus-v339-cc0.py --book --theme light --covers-theme grimoire -o grimoire_book-v339.pdf
```

---

## 4. Future Backlog Ideas (Post-v339)
- **Cartridge / Side Expansion Bus (`$400000` / `/TIME` `$A130xx`) Parallel Link Option:** Single-cycle byte latch transfer between two consoles that leaves **both** front Controller Ports 1 and 2 open for a 2-plug dual-controller without needing a Sega Team Player multitap.
- **Repository `README.md`:** Concise user manual documenting all 41 settings across Pages 1\u20133, `.wopn`/`.scl` loading, and Dual-Genesis setup.
