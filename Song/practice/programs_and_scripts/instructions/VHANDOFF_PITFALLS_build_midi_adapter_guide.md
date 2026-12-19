# AI HANDOFF & HARDWARE PITFALLS (`genesis_midi_diy_build_guide`)

**READ THIS ENTIRE FILE BEFORE EDITING `build_midi_adapter_guide.py` OR ANY `.ino` FIRMWARE.**
Previous AI assistants repeatedly broke the SVG diagrams on Pages 11\u201313 by guessing coordinates and inverting physical IC pinouts. Do not touch any pinout, hole coordinate, or wire path without verifying against the rules below.

---

## 1. PROJECT STATUS & CURRENT FILES
- **`build_midi_adapter_guide.py`**: Generates the 13-page PDF (`genesis_midi_diy_build_guide.pdf`) via `weasyprint`.
- **Pages 1\u201310**: Point-to-point color wiring diagrams for Option A (5V Pro Micro), Option B (3.3V Pi Pico), Nano/Uno, Teensy 2.0, Teensy 4.0/4.1, Leonardo, and legacy v0/v1 reference.
- **Page 11 (`svg_end_to_end_blueprint` / `build_page11`)**: Hole-by-hole solderless breadboard map (24 columns, Rows `a\u2013j`). **Status:** Electrically accurate on paper; labeled `UNTESTED PROTOTYPE` until physical bench testing is completed.
- **Page 12 (`svg_scrap_salvage` / `build_page12`)**: E-waste salvage guide (resistor color bands, fast vs. slow optocouplers, CAT5 24 AWG wire prep).
- **Page 13 (`svg_deadbug_bunker` / `build_page13`)**: Zero-breadboard "dead-bug" point-to-point soldering blueprint.
- **Firmware (`.ino` files)**: All `v2` and `v3` sketches use 1-cycle port register writes (`PORTF`, `PORTD`, `PORTB`, `SIO`, `GPIO6`), interrupt-locked low-nibble windows (`noInterrupts()`), `TH` timeout guards (so USB Host tasks never stall when the Genesis is powered off/paused), and onboard LED MIDI activity indicators.

---

## 2. CRITICAL HARDWARE PITFALLS (DO NOT GET THESE WRONG)

### Pitfall 1: 6N138 Optocoupler Orientation (Right-Side Up vs. Dead-Bug Upside-Down)
Never guess 6N138 pin numbers. Count counter-clockwise from Pin 1 (marked by dot/U-notch):
- **Case A \u2014 Breadboard (Right-Side Up, Legs Down, U-Notch Facing LEFT, straddling Cols 4\u20137):**
  - **Bottom half (`Rows f\u2013j`, isolated below center trench):**
    - `Col 4` = Pin 1 (NC)
    - `Col 5` = **Pin 2 (LED Anode `+`)** \u2190 `220\u03a9` resistor from MIDI DIN Pin 4
    - `Col 6` = **Pin 3 (LED Cathode `-`)** \u2190 Direct wire from MIDI DIN Pin 5
    - `Col 7` = Pin 4 (NC)
  - **Top half (`Rows a\u2013e`, isolated above center trench):**
    - `Col 4` = **Pin 8 (`+5V` or `3.3V`)**
    - `Col 5` = Pin 7 (VB / NC)
    - `Col 6` = **Pin 6 (`VO` / MIDI Out)** \u2190 `4.7k\u03a9` pull-up to `+5V`/`3.3V` + wire to MCU `RX`
    - `Col 7` = **Pin 5 (`GND`)**
  - **1N4148 Protection Diode:** Across **Pin 2 and Pin 3**, with the **cathode stripe facing Pin 2 (Anode)**.
  - *Past AI Failure:* Repeatedly wired MIDI input into the top rows (`a\u2013c`) and power/output into the bottom rows (`f\u2013i`), or shifted Pins 2 & 3 onto Columns 4 & 5 instead of Columns 5 & 6.

- **Case B \u2014 Page 13 "Dead-Bug" (Upside-Down, Belly Up, Legs Facing You, U-Notch Facing LEFT):**
  - Flipping the chip belly-up mirrors top and bottom rows across the horizontal axis:
    - **Top row of legs (left-to-right):** `1 (NC)`, `2 (Anode)`, `3 (Cathode)`, `4 (NC)`
    - **Bottom row of legs (left-to-right):** `8 (+5V)`, `7 (NC)`, `6 (MIDI Out)`, `5 (GND)`

### Pitfall 2: 5-Pin DIN 180° MIDI Pinout (MIDI 1.0 Standard)
- **MIDI Pin 4** = Current Source (`+5V`) \u2192 **`220\u03a9` resistor \u2192 6N138 Pin 2 (Anode)**.
- **MIDI Pin 5** = Current Sink (Data) \u2192 **Direct \u2192 6N138 Pin 3 (Cathode)**.
- **MIDI Pin 2** = Shield/Ground (leave **disconnected / NC** at the MIDI IN jack to prevent ground loops).
- **Physical Lug Order (Rear Solder-Cup View, arc of pins at top, left-to-right):** `3 \u2013 5 \u2013 2 \u2013 4 \u2013 1`. Pins 4 and 5 are the **two inner lugs** flanking center Pin 2.

### Pitfall 3: 5V Pro Micro Footprint & USB Power Conflict
- A real ATmega32U4 Pro Micro has **24 pins (12 per side)**, straddling `Cols 12\u201323` on Page 11 with the USB port at `Col 12` (left):
  - **Top edge (`Row e`, `Cols 12\u201323`):** `TX0(12), RX1(13), GND(14), GND(15), 2(16), 3(17), 4(18), 5(19), 6(20), 7(21), 8(22), 9(23)`
  - **Bottom edge (`Row f`, `Cols 12\u201323`):** `RAW(12), GND(13), RST(14), VCC(15), A3(16), A2(17), A1(18), A0(19), 15(20), 14(21), 16(22), 10(23)`
- **5V Rail Collision Warning:** Genesis DE-9 Pin 5 supplies `+5V` directly to Pro Micro `VCC`. **NEVER plug a PC USB cable into the Pro Micro while Genesis DE-9 Pin 5 (`+5V`) is connected** (unless isolated with a `1N5817` Schottky diode as in the Pico `VBUS` builds).

### Pitfall 4: 3.3V Boards (Raspberry Pi Pico & Teensy 4.0 / 4.1)
- Genesis DE-9 Pin 7 (`TH`) outputs **5V TTL**. On 3.3V boards (`RP2040`, `Teensy 4.x`), you **MUST** use a **`1.8k\u03a9` / `3.3k\u03a9` voltage divider** (`5V * 3.3 / 5.1 = 3.23V`) into `PIN_TH`, and power 6N138 Pin 8 + the `4.7k\u03a9` pull-up from **`3.3V`** (never `5V`).

### Pitfall 5: Sega Genesis DE-9 Port 2 Pinout & Protocol Timing
- **DE-9 Pinout:** `1=Up/D0`, `2=Down/D1`, `3=Left/D2`, `4=Right/D3`, `5=+5V`, `6=TL (tie LOW)`, `7=TH (Clock FROM Genesis)`, `8=GND`, `9=TR (0=Byte Ready, 1=Idle)`.
- **1-Cycle Port Writes Mandatory:** In `ReadPort2AutoMIDI`, the Genesis 68000 reads the low nibble ~1.5 µs (`nop; nop`) after pulling `TH` low. Never replace single-cycle port register writes (`PORTF`, `PORTD`, `PORTB`, `SIO`, `GPIO6`) with slow `digitalWrite()` calls.

---

## 3. SVG COORDINATE & VISUAL ROUTING RULES (PAGES 11\u201313)
If you must edit any SVG layout in `build_midi_adapter_guide.py`:
1. **No Floating Dots:** Every rail jumper wire (`+5V` at `y=73`, `GND` at `y=231`) that travels down a plastic gutter (`cx(col) + 7.5`) **must bend 90° into an actual hole center (`cx(col)`)** at both ends. Never leave a `<circle>` dot sitting on a rail line between two holes.
2. **Clearance Lanes:** Keep horizontal routing tracks separated by at least `4px` (`y=77` vs `y=81` at the top; `y=215` vs `y=220` at the bottom) so red `+5V` wires and black `GND` wires never overlap visually.
3. **Full-Width DE-9 Fan-Out:** Route bottom DE-9 wires horizontally across the full width to each pin's exact `dx` coordinate before rising vertically into the DE-9 connector so lines never cross over the `"GENESIS DE-9"` label text.
4. **Do Not Use "VERIFIED" Until Bench-Tested:** Keep the Page 11 header labeled `UNTESTED PROTOTYPE` until physical hardware testing on a real Sega Genesis confirms clean MIDI playback.
