# Sega Genesis / Mega Drive Hardware MIDI Bridge Guide (`v297+`)

## Overview
The **12-Tone Torus & M68K Album ROM** (`v297+`) supports live external MIDI input on **Controller Port 2** (`$A10005`) via `ReadPort2AutoMIDI`, alongside ALSA/emulator FIFO MIDI on PC. On real Sega Genesis / Mega Drive hardware, you can connect either a **USB-MIDI controller** (via PC/USB host) or a **standalone 5-pin DIN MIDI keyboard** (with zero PC required) using a small microcontroller (`Arduino Pro Micro / Leonardo`, `Teensy`, or `Raspberry Pi Pico`).

---

## 1. Sega Genesis Port 2 (DE-9 Female) Wiring Pinout

Cut a Sega Genesis controller extension cable and wire these 7 signal/power lines to your microcontroller:

| DE-9 Pin | Genesis Signal | `IO_DATA2` Bit | Direction (MCU) | Suggested MCU Pin | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Pin 1** | Up | Bit 0 (`D0`) | Output | **D2** (GP2) | Nibble Data Bit 0 |
| **Pin 2** | Down | Bit 1 (`D1`) | Output | **D3** (GP3) | Nibble Data Bit 1 |
| **Pin 3** | Left | Bit 2 (`D2`) | Output | **D4** (GP4) | Nibble Data Bit 2 |
| **Pin 4** | Right | Bit 3 (`D3`) | Output | **D5** (GP5) | Nibble Data Bit 3 |
| **Pin 5** | +5V VCC | — | Power (Optional) | **5V / VIN** | Powers standalone DIN adapter; disconnect if USB-powered |
| **Pin 6** | TL / B | Bit 4 | Output | **D6** (GP6) | Hold `LOW` (`0`) in MIDI mode |
| **Pin 7** | **TH** | Bit 6 (Genesis Out) | **Input** | **D7** (GP7) | Clock from Genesis (`1` = High Nibble, `0` = Low Nibble) |
| **Pin 8** | **GND** | — | Common Ground | **GND** | Must connect to MCU `GND` |
| **Pin 9** | **TR / C** | Bit 5 | **Output** | **D8** (GP8) | `0` = Byte Ready, `1` = FIFO Empty |

> **3.3V Microcontroller Note (Raspberry Pi Pico / RP2040):** The Genesis controller port has internal pull-ups to `+5V`. Place a `1kΩ` series resistor on each data line (`D0..D3`, `TL`, `TH`, `TR`) when using a 3.3V-only board. 5V boards (`Arduino Pro Micro / Leonardo`, `Teensy 2.0/3.2/3.5`) connect directly.

---

## 2. Wire Protocol Summary (`ReadPort2AutoMIDI`)
1. When the bridge has no queued MIDI bytes, it holds `TR` (`Pin 9`) **`HIGH` (`1`)**.
2. When at least one MIDI byte is queued in the bridge FIFO:
   - Wait for Genesis `TH` (`Pin 7`) == `HIGH`.
   - Drive the **upper 4 bits** (`byte >> 4`) onto `D0..D3` (`Pins 1..4`) and pull `TR` (`Pin 9`) **`LOW` (`0`)** to signal data ready.
   - Wait for Genesis to pull `TH` == `LOW`, then drive the **lower 4 bits** (`byte & 0x0F`) onto `D0..D3`.
   - Wait for Genesis to raise `TH` == `HIGH` at the end of the byte, then return `TR` to **`HIGH` (`1`)**.
3. In the ROM's **System Settings (`Pad 1 Mode + Start`)**, set **`PORT2 MD` (Row 25)** to **`MIDI LOCK`** for instant polling without needing a startup handshake.

---

## 3. Option A: USB-MIDI Bridge Firmware (`genesis_usb_midi_bridge.ino`)
Flash to an **Arduino Pro Micro / Leonardo** (with `MIDIUSB` library) or **Teensy / Pico** (set **USB Type: MIDI** in Arduino IDE):

```cpp
#include <MIDIUSB.h> // For ATmega32U4 (Pro Micro/Leonardo); use usbMIDI on Teensy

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
  pinMode(PIN_D0, OUTPUT);
  pinMode(PIN_D1, OUTPUT);
  pinMode(PIN_D2, OUTPUT);
  pinMode(PIN_D3, OUTPUT);
  pinMode(PIN_TL, OUTPUT);
  pinMode(PIN_TR, OUTPUT);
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
      pushByte(rx.byte1);
      pushByte(rx.byte2);
      pushByte(rx.byte3);
    } else if (cin == 0x0C || cin == 0x0D) {
      pushByte(rx.byte1);
      pushByte(rx.byte2);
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

## 4. Option B: Standalone 5-Pin DIN MIDI Bridge (`genesis_din_midi_bridge.ino`)

### Optocoupler Input Circuit (`6N138` / `PC900V` / `H11L1`)
- **DIN Pin 4** -> `220Ω` resistor -> **6N138 Pin 2** (Anode)
- **DIN Pin 5** -> **6N138 Pin 3** (Cathode) *(place a `1N4148` diode across Pins 2 & 3, cathode/band to Pin 2)*
- **DIN Pin 2** -> Leave disconnected on the receiver jack to avoid ground loops
- **6N138 Pin 8** -> Microcontroller `+5V` (or `+3.3V` on Pico)
- **6N138 Pin 5** -> Microcontroller `GND`
- **6N138 Pin 6** -> Microcontroller **`RX` (`Serial1`)** + `470Ω` pull-up resistor to `+5V` / `+3.3V`
- **6N138 Pin 7** -> `4.7kΩ` resistor to `GND`

### Standalone UART (`31250 baud`) Firmware
```cpp
// Standalone 5-Pin DIN MIDI (31250 baud) -> Sega Genesis Port 2 Bridge
// Bus-powered from Genesis DE-9 Pin 5 (+5V) -> 5V/VIN and Pin 8 -> GND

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

  pinMode(PIN_D0, OUTPUT);
  pinMode(PIN_D1, OUTPUT);
  pinMode(PIN_D2, OUTPUT);
  pinMode(PIN_D3, OUTPUT);
  pinMode(PIN_TL, OUTPUT);
  pinMode(PIN_TR, OUTPUT);
  pinMode(PIN_TH, INPUT);

  digitalWrite(PIN_TL, LOW);
  digitalWrite(PIN_TR, HIGH);
  writeNibble(0x0F);
}

void loop() {
  while (Serial1.available() > 0) {
    uint8_t b = Serial1.read();
    if (b != 0xFE) {
      pushByte(b);
    }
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

## 5. Supported MIDI Messages in `v297+`
- **Note On / Note Off (`$90` / `$80`):** Routed through all **14 HUD synth modes** (`MIDI MOD: SYNTH 14`) or **5-voice polyphony** (`MIDI MOD: 5-V POLY`), quantized by **`MIDI KEY`** (`CHROMATIC`, `SCL SNAP`, `WHT-DEG`, `CHR-DEG`).
- **Program Change (`$C0`):** Selects built-in patches `0..39` (and `128..255` when `EXT INST` is `ON`).
- **Pitch Bend (`$E0`):** Real-time pitch bend across active FM, PSG, and `[PCM]` voices.
- **Control Change (`$B0`):**
  - `CC 1` (Mod Wheel): Sets `AUTO VIBRATO` depth (`0..7`).
  - `CC 74` (Brightness/Cutoff): Cycles `GTR WARP` & `PNO WARP` (`NORMAL`, `MYST`, `ALIEN`, `DRIFT`).
  - `CC 93` (Chorus): Sets `VOICE DETUNE` (`0..7`).
  - `CC 120` / `CC 123`: All Sound Off / All Notes Off panic.
