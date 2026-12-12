# 12-Tone Torus & M68K Free Software Album \u2014 System & Firmware Architecture (v339)
**License:** CC0 1.0 Universal (Public Domain)  
**Target Architecture:** Sega Genesis / Mega Drive (NTSC/PAL)  
**CPUs & Sound Chips:** Motorola 68000 (7.67 MHz) + Zilog Z80 (3.58 MHz) | Yamaha YM2612 (6-Ch FM) + TI SN76489 (4-Ch PSG)  

---

## 1. Dual-Artifact Single-Source Pipeline
`generate_12_tone_torus-v339-cc0.py` is structured into three strictly isolated zones to maintain byte-for-byte parity between the print compendium and the 68000 ROM:
1. **Zone 1 \u2014 Print & SVG Compendium Engine (Lines 1\u2013874):** Pure Python SVG geometry generators (`make_torus_svg`, `make_strip_svg`, `make_keyboard_svg`), 60-scale / 80-modulation / 12-key atlas renderers, and WeasyPrint HTML/CSS layout (`v271` frozen invariant baseline).
2. **Zone 2 \u2014 M68K & Z80 ROM Code Generator:** Emits Motorola syntax assembly (`--genesis-asm`), embeds pre-assembled Z80 PCM driver machine code (`Z80DriverBin`), compiles 8-bit PCM waveforms (`WAV 00..07`), builds 1BPP bitmap font glyphs, computes microtonal YM2612 F-Number / SN76489 tone lookup tables, and injects custom `.wopn` FM banks or `.scl` Scala tunings at build time.
3. **Zone 3 \u2014 CLI Entrypoint (`parse_args` / `main`):** Dispatches either WeasyPrint PDF rendering or M68K assembly export (`v271` frozen invariant baseline).

---

## 2. Genesis Work RAM (`$FF0000\u2013$FFFFFF`) Memory Map

| Address Range | Size | Symbol(s) | Purpose & Byte-Swap Notes |
| :--- | :--- | :--- | :--- |
| `$FF0000\u2013$FF0153` | 340 B | Core Synth State | Scale index (`0..59`), root (`0..11`), octave (`1..7`), 14-mode articulation, 5-slot poly allocator, FM patch (`0..39`), delay/vibrato/detune state, and 35-track album player state. |
| `$FF0154\u2013$FF0155` | 2 B | `RAM_ALSA_SIG` | Magic signature `$5A3C` (stored in BlastEm host RAM as `0x3C 0x5A` due to little-endian 16-bit word storage). |
| `$FF0156\u2013$FF015D` | 8 B | Legacy MIDI State | Running status, expected byte count, and active sustain flags. |
| `$FF015E\u2013$FF015F` | 2 B | `RAM_ALSA_GUARD` | `$FFFF` guard word used by `start_dual_genesis_studio.py` to validate Work RAM base address. |
| `$FF0160\u2013$FF0163` | 4 B | `RAM_ALSA_HEAD/TAIL` | 16-byte ALSA MIDI ring FIFO head/tail pointers (`& $000F`). |
| `$FF0164\u2013$FF0173` | 16 B | `RAM_ALSA_BUF` | 16-byte ALSA MIDI ring buffer (written by host bridge via `((head & 15) ^ 1)` byte-swap). |
| `$FF0174\u2013$FF017D` | 10 B | `RAM_ALSA_PAD` | `$FF * 10` secondary signature guard block. |
| `$FF0200\u2013$FF0215` | 22 B | Page 2 & 3 State | Sustain latch cap, HUD mode, GM patch source, GM Ch10 drums, dynamic velocity, CC7/CC10 mix, and root step. |
| `$FF0216\u2013$FF0217` | 2 B | `RAM_PORT1_MODE` | Controller Port 1 mode (`0 = AUTO (TAP)`, `1 = STANDARD`, `2 = TEAM PLAYER`). |
| `$FF0218\u2013$FF0219` | 2 B | `RAM_JOY_LNK_OLD` | Previous frame's 12-bit Joypad note mask for Dual-Genesis Link edge detection. |
| `$FF021A\u2013$FF021B` | 2 B | `RAM_LINK_SRC` | Dual-Genesis Link TX source (`0 = MIDI ONLY`, `1 = ALL(MIDI+PAD)`, `2 = PAD ONLY`). |
| `$FF021C\u2013$FF021F` | 4 B | `RAM_MANDOLIN_XYZ` / `TMR` | Page 2 Row 23 secret `[ ]/[*]/[+]/[-]` tier (`0..3`) and VBlank pulse phase counter. |
| `$FF0220\u2013$FF0221` | 2 B | `RAM_LINK_ROLE` | Link role (`0 = OFF`, `1 = MASTER TX`, `2 = MASTER UNISON`, `3 = SLAVE RX`). |
| `$FF0222\u2013$FF0223` | 2 B | `RAM_LINK_SIG` | Magic signature `'LN'` (`$4C4E`, stored as `'NL'` in little-endian host RAM). |
| `$FF0224\u2013$FF0227` | 4 B | `RAM_LINK_TX_HD/TL` | 64-byte Dual-Genesis TX ring FIFO head/tail indices (`& $003F`). |
| `$FF0228\u2013$FF0267` | 64 B | `RAM_LINK_TX_BUF` | Outgoing Dual-Genesis Link packet ring buffer. |
| `$FF026A\u2013$FF026D` | 4 B | `RAM_LINK_RX_HD/TL` | 64-byte Dual-Genesis RX ring FIFO head/tail indices (`& $003F`). |
| `$FF026E\u2013$FF02AD` | 64 B | `RAM_LINK_RX_BUF` | Incoming Dual-Genesis Link packet ring buffer. |

---

## 3. Hardware I/O & Communication Protocols

### A. Dual-Genesis Port 2 Serial Link (`4800 Baud 8-N-1`, Bit-Banged)
* **Physical Wiring (3-Wire DE-9 Crossover):**
  * Master Pin 1 (`IO_DATA2` Bit 0, Output `TX`) $\rightarrow$ Slave Pin 2 (`IO_DATA2` Bit 1, Input `RX`)
  * Master Pin 2 (`IO_DATA2` Bit 1, Input `CTS`) $\leftarrow$ Slave Pin 1 (`IO_DATA2` Bit 0, Output `READY`)
  * Master Pin 8 (`GND`) $\leftrightarrow$ Slave Pin 8 (`GND`) \u2014 *Pin 5 (`+5V`) strictly disconnected.*
* **Cycle-Exact Timing (NTSC 68000 @ 7.670454 MHz):**
  * 1 bit period @ 4800 baud = $\frac{7,670,454}{4800} \approx 1,598$ CPU cycles (`dbra` delay constant `157` $\times 10$ cycles + loop overhead).
  * Interrupts are masked (`move.w sr,-(sp)` / `ori.w #$0700,sr`) strictly during the 10-bit (~2.08 ms) byte frame to prevent VBlank/HBlank jitter, then immediately restored.
* **Unplugged & Emulator Coexistence Guards:**
  * **CTS Fast-Exit:** `SendPort2SerialByte` tests `btst #1,IO_DATA2` (CTS). When unplugged or in BlastEm, Pin 2 idles High (`1`), exiting in 0 bit-cycles while still latching the byte into `RAM_LINK_TX_BUF` (and `$400000` `EXP_LINK_PORT`) for the host IPC bridge.
  * **Idle TH Restoration:** `.ElrSetSerPort`, `.Sp2TxExit`, and `PollPort2SerialRX` restore `IO_CTRL2 = $40` / `IO_DATA2 = $40` when idle so virtual 6-button Controller 2 in BlastEm operates without TH-reset flicker or phantom `P2:01-00` octave triggers.

### B. Sega Team Player Port 1 Multitap Protocol (`ReadPort1TeamPlayer`)
* **Purpose:** Allows a 2-plug custom dual-controller to connect to **Controller Port 1** alone on real consoles, leaving **Controller Port 2** dedicated to the DE-9 link cable.
* **Handshake Sequence (`IO_CTRL1 = $60`: TH=Out, TR=Out, TL=In):**
  1. Drive `TH=1, TR=1` (`$60`) $\rightarrow$ verify signature nibble `$03`.
  2. Drive `TH=0, TR=1` (`$20`) $\rightarrow$ verify signature nibble `$0F`.
  3. Toggle `TR` (`eori.b #$20,IO_DATA1`) across nibbles 2\u20137 to read `$00`, `$00`, and controller type IDs for Sub-Ports `1A..1D` (`0 = 3-button`, `1 = 6-button`).
  4. Clock 2 nibbles (`R L D U`, `Start A C B`) + optional 3rd nibble (`Mode X Y Z`) for Sub-Port `1A` into `RAM_PAD_CUR`/`RAM_PAD1_6CUR` and Sub-Port `1B` into `RAM_PAD2_CUR`/`RAM_PAD2_6CUR`.
  5. Restore `IO_CTRL1 = $40`, `IO_DATA1 = $40` on exit or fallback (`AUTO (TAP)` mode).

### C. Z80 Co-Processor PCM Sample Engine (`Z80DriverBin`)
* **Bus Arbitration:** 68000 asserts `Z80_BUSREQ` (`$A11100 = $0100`), waits for `btst #0,Z80_BUSREQ`, writes sample start/end pointers and trigger flags into Z80 shared RAM (`$A00000..$A01FFF`), and releases bus (`$0000`).
* **Sample Playback:** Z80 streams 8-bit unsigned PCM data directly from 68000 ROM space via the Z80 bank register (`$A06000`) into YM2612 DAC register `$2A` (Channel 6 DAC mode) at ~11\u201316 kHz.

---

## 4. Host Studio Bridge Internals (`start_dual_genesis_studio.py`)
* **Process Isolation:** Spawns Slave (`slave_proc`) and Master (`master_proc`) BlastEm instances via `subprocess.Popen` and binds directly to `slave_proc.pid` and `master_proc.pid`, preventing background emulator processes from hijacking routing.
* **Endian-Aware Memory Translation:** BlastEm stores 68000 Work RAM as host little-endian 16-bit words. All byte reads/writes in `run_alsa_bridge` and `run_dual_link` apply `offset ^ 1` address XORing to preserve big-endian byte ordering across the 68000 boundary.
* **Zero-Latency ALSA MIDI Pipeline:** Runs `stdbuf -oL aseqdump` in a daemon thread to bypass 4 KB stdio pipe buffering, translates both numeric notes and symbolic note names (`C4`, `F#3`) into raw MIDI bytes (`$80/$90/$B0/$C0/$E0`), and auto-wires `Boutiq` / `JX-03` and `Virtual Keyboard` via `aconnect`.
