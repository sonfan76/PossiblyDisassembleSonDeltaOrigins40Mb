# 12-Tone Torus & M68K Free Software Album \u2014 Engineering Pitfalls & Lessons Learned (v339)
**License:** CC0 1.0 Universal (Public Domain)  
**Scope:** Real Sega Genesis / Mega Drive Hardware, BlastEm Emulation, `vasmm68k_mot`, and Devuan Linux ALSA/PulseAudio  

---

## 1. Sega Genesis Hardware & I/O Pitfalls

### 1.1 Port 2 Serial `IO_CTRL2` Collisions with Controller 2 (`P2:01-00` & `X-Y-Z` Flicker)
- **The Trap:** Leaving `IO_CTRL2 = $01` (Pin 0 Output, Pins 1..6 Input) after configuring or transmitting on the Port 2 DE-9 serial link breaks the standard Sega 6-button `TH` (`$40`) handshake on Port 2:
  1. Reading `IO_DATA2` with `IO_CTRL2 = $01` causes Bit 0 (Pad 2 D-Pad Up) to read active (`P2:01-00`), triggering phantom `OCT` increments every time `LINK ROLE` is toggled.
  2. In BlastEm (where a virtual 6-button Pad 2 is attached to Port 2 alongside the RAM link), leaving `IO_CTRL2 = $01` after `SendPort2SerialByte` interrupts the 4-cycle `TH` sequence on the next frame, causing Pad 2 `X-Y-Z` buttons to rapidly oscillate on/off.
- **The Fix (`v337`\u2013`v338`):** Always restore `IO_CTRL2 = $40` and `IO_DATA2 = $40` when Port 2 serial TX/RX exits (`.ElrSetSerPort`, `.Sp2TxExit`, and `PollPort2SerialRX`), and skip Pad 2 polling only when `RAM_LINK_ROLE == 3` (`SLAVE`).

### 1.2 Never Tie Pin 5 (`+5V`) on a Dual-Console DE-9 Link Cable
- **The Trap:** Standard DE-9 controller extension cables wire all 9 pins straight through, including **Pin 5 (`+5V`)**. Connecting two powered Sega Genesis consoles with Pin 5 tied together creates a voltage rail fight between two independent 7805 voltage regulators.
- **The Fix:** Build a **3-wire crossover cable** connecting **only** Pin 1 (`TX`) $\leftrightarrow$ Pin 2 (`RX`), Pin 2 (`CTS`) $\leftrightarrow$ Pin 1 (`READY`), and Pin 8 (`GND`) $\leftrightarrow$ Pin 8 (`GND`). Leave Pin 5 (`+5V`) completely disconnected.

### 1.3 Unplugged Serial Polling Frame-Rate Stalls
- **The Trap:** Waiting synchronously for a Slave `READY` pulse on Port 2 when no cable is plugged in (or in single-window emulator tests) stalls the 68000 main loop and drops frame rate below 60 fps.
- **The Fix (`v333`):** `SendPort2SerialByte` tests `btst #1,IO_DATA2` (CTS) immediately on entry\u2014if Pin 2 idles High (`1`), it exits in 0 bit-cycles while still pushing the byte into `RAM_LINK_TX_BUF` for the BlastEm host bridge.

### 1.4 VDP Settings Overlay Blank-Row Overwrites (`MenuPage2IDs` Non-Contiguous Rows)
- **The Trap:** When pinning a special menu item (like Secret Row ID `41` `[ ]` on VDP Row 23) out of sequential order, `DrawSettingsOverlay`'s `.BlankRowLp` normally starts at `d5 = d4` (the item count, `15`) and clears up to Row 23\u2014both leaving Row 14 un-drawn (transparent hole) and wiping out Row 23 right after it was drawn.
- **The Fix (`v339`):** On Page 2 (`RAM_MENU_PAGE == 1`), run a dedicated `.BlankPage2Lp` starting at `d5 = 14` and stopping at `cmpi.w #23,d5` (`bge.w .DrawFooter`).

---

## 2. `vasmm68k_mot` Assembler Pitfalls

### 2.1 Non-Local Labels Break Local `.` Label Scopes
- **The Trap:** Inserting a global/non-local data label (such as `MandoSymChars:`) inside the body of a subroutine (`DrawSettingsOverlay:`) splits `vasm`'s local `.` symbol scope in two, causing `error 3007: undefined symbol <MandoSymChars .MenuRowLp>` for every `.` branch after it.
- **The Fix:** Place all `dc.b` / `dc.w` lookup tables **after** the enclosing subroutine finishes (e.g., below `NutColorPresets:`), never mid-subroutine.

---

## 3. BlastEm & Devuan Linux Audio/MIDI Pitfalls

### 3.1 USB Audio+MIDI Synths (Roland JX-03 / Boutique) Hijacking PulseAudio
- **The Trap:** When a class-compliant USB Audio + MIDI synth (such as Roland Boutique ID `0582`) is plugged in on Devuan/Linux, PulseAudio switches the default audio sink to the synth's USB audio interface\u2014freezing BlastEm's SDL audio callback and stalling emulation.
- **The Fix:** Add a one-time `eudev` rule telling PulseAudio to ignore the synth's audio card while leaving ALSA raw/sequencer MIDI active:
  ```bash
  echo 'SUBSYSTEM=="sound", KERNEL=="card*", ATTRS{idVendor}=="0582", ENV{PULSE_IGNORE}="1"' \
    | sudo tee /etc/udev/rules.d/99-jx03-midi-only.rules
  sudo udevadm control --reload-rules && sudo udevadm trigger --subsystem-match=sound
  ```

### 3.2 `aseqdump` 4 KB Pipe Buffering & Symbolic Note Names
- **The Trap:**
  1. Piping `aseqdump` directly into Python (`subprocess.Popen(["aseqdump"], stdout=PIPE)`) causes glibc stdio to block-buffer stdout in **4,096-byte chunks**\u2014silencing incoming MIDI until hundreds of notes accumulate.
  2. `aseqdump` prints pitches as symbolic note names (`note C4`, `note F#3`) rather than integers, so regexes matching only `\d+` silently drop all Note-On/Note-Off events.
- **The Fix (`start_dual_genesis_studio.py`):** Launch with `["stdbuf", "-oL", "aseqdump"]` for immediate line-by-line flushing, and parse `(\d+|[A-G][#b]?-?\d+)` through the `NOTES` lookup table.

### 3.3 BlastEm Little-Endian Word Byte-Swapping in `/proc/<pid>/mem`
- **The Trap:** On x86_64 Linux, BlastEm stores big-endian 68000 Work RAM (`$FF0000`) as host little-endian 16-bit words. Writing sequential bytes to linear host addresses swaps every odd/even byte pair (`$90 $3C` becomes `$3C $90`), corrupting MIDI status bytes and magic signatures (`$5A3C` appears in `/proc/<pid>/mem` as `0x3C 0x5A`).
- **The Fix:** Always XOR byte offsets within ring buffers by `1` (`offset ^ 1`) when reading or writing bytes through `/proc/<pid>/mem`, and match both byte orders (`(b"\x3C\x5A", b"\x5A\x3C")`) plus the `$FFFF` guard words when scanning for Work RAM base.

### 3.4 Orphaned Background BlastEm Processes Hijacking `/proc` PID Scans
- **The Trap:** If previous BlastEm windows remain open in the background, sorting `/proc` PIDs alphabetically attaches the ALSA MIDI and Dual-Genesis RAM link bridges to the stale background processes instead of the newly launched windows.
- **The Fix (`start_dual_genesis_studio.py`):** Spawn `slave_proc` and `master_proc` directly via `subprocess.Popen` inside the Python launcher and bind `/proc/<pid>/mem` to `slave_proc.pid` and `master_proc.pid` explicitly, with `SIGINT`/`SIGTERM` cleanup handlers terminating all child processes on exit.
