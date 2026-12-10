# Sega Genesis / Mega Drive Hardware MIDI Bridge Guide (`v297+`)

**Public Domain (CC0 1.0 Universal)**  
Compatible with `generate_12_tone_torus-v297-cc0.py` and later 68000 ROM builds.

---

## 1. Controller Port 2 (DE-9 Female) Wiring Pinout

Cut a Sega Genesis controller extension cable and connect the 7 signal/power wires below to your microcontroller (**Arduino Pro Micro / Leonardo**, **Teensy**, or **Raspberry Pi Pico**):

| DE-9 Pin | Genesis Signal | `IO_DATA2` (`$A10005`) Bit | MCU Direction | Suggested MCU Pin |
| :--- | :--- | :--- | :--- | :--- |
| **Pin 1** | Up | Bit 0 (`D0`) | Output | **D2** (GP2) |
| **Pin 2** | Down | Bit 1 (`D1`) | Output | **D3** (GP3) |
| **Pin 3** | Left | Bit 2 (`D2`) | Output | **D4** (GP4) |
| **Pin 4** | Right | Bit 3 (`D3`) | Output | **D5** (GP5) |
| **Pin 5** | +5V VCC | — | Power (Bus-powered DIN mode only) | **VIN / 5V** *(disconnect if USB-powered)* |
| **Pin 6** | TL / B | Bit 4 | Output (`LOW` in MIDI mode) | **D6** (GP6) |
| **Pin 7** | **TH** | Bit 6 (Output from Genesis) | **Input** (`TH` Clock) | **D7** (GP7) |
| **Pin 8** | **GND** | — | Common Ground | **GND** |
| **Pin 9** | **TR / C** | Bit 5 (`0` = Byte Ready, `1` = Idle) | **Output** | **D8** (GP8) |

> **3.3V Board Protection (Raspberry Pi Pico):** Add a `1kΩ` series resistor on `D0..D3`, `TL`, `TH`, and `TR` to protect 3.3V GPIO pins against the Genesis console's internal 5V pull-up resistors.

---

## 2. `TH`-Clocked 4-Bit Nibble Protocol (`ReadPort2AutoMIDI`)

1. **Idle State:** MCU holds `TR` (DE-9 Pin 9) `HIGH` (`1`) and `TL` (DE-9 Pin 6) `LOW` (`0`).
2. **Byte Ready:** When a MIDI byte is queued, the MCU waits for Genesis `TH` (DE-9 Pin 7) `HIGH`, places the **upper nibble (`b >> 4`)** on `D0..D3` (Pins 1–4), and pulls `TR` `LOW` (`0`).
3. **Nibble Clocking:**
   - Genesis reads the upper nibble while `TH = 1`, then pulls `TH = 0`.
   - MCU sees `TH = 0` and places the **lower nibble (`b & 0x0F`)** on `D0..D3`.
   - Genesis reads the lower nibble, then raises `TH = 1`.
   - MCU raises `TR = 1` (idle) until the next byte is ready.

---

## 3. Standalone 5-Pin DIN MIDI (`31250 Baud`) Optocoupler Circuit

To plug a hardware MIDI keyboard directly into the adapter without a PC, wire a **6N138** (or **PC900V / H11L1**) optocoupler to your microcontroller's hardware UART `RX` (`Serial1`):

- **DIN Pin 4** → `220Ω` resistor → **6N138 Pin 2** (Anode)
- **DIN Pin 5** → **6N138 Pin 3** (Cathode) *(place a `1N4148` diode across Pins 2 & 3, cathode/band to Pin 2)*
- **DIN Pin 2** → Leave disconnected on receiver side (prevents ground loops)
- **6N138 Pin 8** → `+5V` (or `+3.3V` on Pico)
- **6N138 Pin 5** → `GND`
- **6N138 Pin 6** → MCU **`RX` (`Serial1` RX: Pin 0 on Pro Micro, GP1 on Pico)** + `470Ω` pull-up to `+5V`/`+3.3V`
- **6N138 Pin 7** → `4.7kΩ` resistor to `GND`

---

## 4. Firmware Sketch A: USB-MIDI Bridge (`genesis_usb_midi_bridge.ino`)

Select **USB Type: MIDI** in the Arduino IDE and flash to an Arduino Pro Micro / Leonardo, Teensy, or Raspberry Pi Pico:

```cpp
#include <MIDIUSB.h> // ATmega32U4 (Pro Micro/Leonardo); use usbMIDI on Teensy

const uint8_t PIN_D0 = 2; // DE-9 Pin 1 (Up)
const uint8_t PIN_D1 = 3; // DE-9 Pin 2 (Down)
const uint8_t PIN_D2 = 4; // DE-9 Pin 3 (Left)
const uint8_t PIN_D3 = 5; // DE-9 Pin 4 (Right)
const uint8_t PIN_TL = 6; // DE-9 Pin 6 (B / Bit 4)
const uint8_t PIN_TH = 7; // DE-9 Pin 7 (TH Clock from Genesis)
const uint8_t PIN_TR = 8; // DE-9 Pin 9 (C / Bit 5: 0=Byte Ready, 1=Empty)

uint8_t fifo[64];
volatile uint8_t head = 0, tail = 0;

inline void pushByte(uint8_t b) {
  uint8_t next = (head + 1) & 63;
  if (next != tail) { fifo[head] = b; head = next; }
}

inline void writeNibble(uint8_t nib) {
  digitalWrite(PIN_D0, (nib >> 0) & 1);
  digitalWrite(PIN_D1, (nib >> 1) & 1);
  digitalWrite(PIN_D2, (nib >> 2) & 1);
  digitalWrite(PIN_D3, (nib >> 3) & 1);
}

void setup() {
  pinMode(PIN_D0, OUTPUT); pinMode(PIN_D1, OUTPUT);
  pinMode(PIN_D2, OUTPUT); pinMode(PIN_D3, OUTPUT);
  pinMode(PIN_TL, OUTPUT); pinMode(PIN_TR, OUTPUT);
  pinMode(PIN_TH, INPUT);
  digitalWrite(PIN_TL, LOW);
  digitalWrite(PIN_TR, HIGH);
  writeNibble(0x0F);
}

void loop() {
  midiEventPacket_t rx = MidiUSB.read();
  while (rx.header != 0) {
    uint8_t cin = rx.header & 0x0F;
    if (cin == 0x08 || cin == 0x09 || cin == 0x0B || cin == 0x0E) {
      pushByte(rx.byte1); pushByte(rx.byte2); pushByte(rx.byte3);
    } else if (cin == 0x0C || cin == 0x0D) {
      pushByte(rx.byte1); pushByte(rx.byte2);
    }
    rx = MidiUSB.read();
  }

  if (head != tail) {
    uint8_t b = fifo[tail];
    tail = (tail + 1) & 63;
    while (digitalRead(PIN_TH) == LOW) {}
    writeNibble(b >> 4);
    digitalWrite(PIN_TR, LOW);
    while (digitalRead(PIN_TH) == HIGH) {}
    writeNibble(b & 0x0F);
    while (digitalRead(PIN_TH) == LOW) {}
    digitalWrite(PIN_TR, HIGH);
  }
}
```

---

## 5. Firmware Sketch B: Standalone 5-Pin DIN MIDI (`genesis_din_midi_bridge.ino`)

Bus-powered directly from Genesis **DE-9 Pin 5 (+5V)** and **Pin 8 (GND)**:

```cpp
const uint8_t PIN_D0 = 2; // DE-9 Pin 1 (Up)
const uint8_t PIN_D1 = 3; // DE-9 Pin 2 (Down)
const uint8_t PIN_D2 = 4; // DE-9 Pin 3 (Left)
const uint8_t PIN_D3 = 5; // DE-9 Pin 4 (Right)
const uint8_t PIN_TL = 6; // DE-9 Pin 6 (B / Bit 4)
const uint8_t PIN_TH = 7; // DE-9 Pin 7 (TH Clock from Genesis)
const uint8_t PIN_TR = 8; // DE-9 Pin 9 (C / Bit 5: 0=Byte Ready, 1=Empty)

uint8_t fifo[64];
volatile uint8_t head = 0, tail = 0;

inline void pushByte(uint8_t b) {
  uint8_t next = (head + 1) & 63;
  if (next != tail) { fifo[head] = b; head = next; }
}

inline void writeNibble(uint8_t nib) {
  digitalWrite(PIN_D0, (nib >> 0) & 1);
  digitalWrite(PIN_D1, (nib >> 1) & 1);
  digitalWrite(PIN_D2, (nib >> 2) & 1);
  digitalWrite(PIN_D3, (nib >> 3) & 1);
}

void setup() {
  Serial1.begin(31250);
  pinMode(PIN_D0, OUTPUT); pinMode(PIN_D1, OUTPUT);
  pinMode(PIN_D2, OUTPUT); pinMode(PIN_D3, OUTPUT);
  pinMode(PIN_TL, OUTPUT); pinMode(PIN_TR, OUTPUT);
  pinMode(PIN_TH, INPUT);
  digitalWrite(PIN_TL, LOW);
  digitalWrite(PIN_TR, HIGH);
  writeNibble(0x0F);
}

void loop() {
  while (Serial1.available() > 0) {
    uint8_t b = Serial1.read();
    if (b != 0xFE) pushByte(b);
  }

  if (head != tail) {
    uint8_t b = fifo[tail];
    tail = (tail + 1) & 63;
    while (digitalRead(PIN_TH) == LOW) {}
    writeNibble(b >> 4);
    digitalWrite(PIN_TR, LOW);
    while (digitalRead(PIN_TH) == HIGH) {}
    writeNibble(b & 0x0F);
    while (digitalRead(PIN_TH) == LOW) {}
    digitalWrite(PIN_TR, HIGH);
  }
}
```

---

## 6. Supported ROM Settings & MIDI Messages (`v297+`)

- **Settings Menu (`Pad 1 Mode + Start`):**
  - **Row 23 (`MIDI MOD`):** `SYNTH 14` (routes MIDI through all 14 HUD synth/arp modes) or `5-V POLY` (5-voice polyphonic FM).
  - **Row 24 (`MIDI KEY`):** `CHROMATIC`, `SCL SNAP` (nearest scale tone), `WHT-DEG` (white keys to scale degrees), `CHR-DEG` (all 12 keys to scale degrees).
  - **Row 25 (`PORT2 MD`):** Set to **`MIDI LOCK`** when using a hardware DE-9 bridge.
- **Supported MIDI Messages:**
  - **Note On / Note Off (`$90` / `$80`)** — locked to HUD `OCT:1..7` (`MIDI 60` = `OCT:4`) and active slot (`[GTR]`, `[PNO]`, or pure `[PCM]`).
  - **Program Change (`$C0`)** — `0..39` selects built-in CC0 patches; `0..127` selects `INST 128..255` when `EXT INST` is `ON`.
  - **Pitch Bend (`$E0`)** — real-time pitch bend across FM, PSG, and `[PCM]`.
  - **Control Change (`$B0`):** `CC 1` = Auto Vibrato depth, `CC 74` = `[GTR]`/`[PNO]` Op Warp, `CC 93` = Voice Detune / Analog Drift, `CC 120` / `CC 123` = All Notes Off.
