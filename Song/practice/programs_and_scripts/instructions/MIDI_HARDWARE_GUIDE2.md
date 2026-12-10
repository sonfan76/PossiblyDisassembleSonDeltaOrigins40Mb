# Sega Genesis / Mega Drive Hardware MIDI Bridge Guide (`v297+`)

## 1. Overview
`generate_12_tone_torus-v297-cc0.py` supports live external MIDI input on **Controller Port 2** (`IO_DATA2` at `$A10005`) via `ReadPort2AutoMIDI`, in addition to PC emulator FIFO injection (`RAM_MIDI_FIFO`).

Using a microcontroller (`Arduino Pro Micro`, `Leonardo`, `Teensy`, or `Raspberry Pi Pico`), you can connect either a **USB-MIDI controller** or a **standalone 5-pin DIN MIDI keyboard** directly to a real Sega Genesis / Mega Drive.

---

## 2. Controller Port 2 (DE-9 Female) Wiring Pinout
Cut a standard Sega Genesis controller extension cable and connect the 7 signal/power lines to your microcontroller:

| DE-9 Pin | Genesis Signal | `IO_DATA2` Bit | MCU Direction | Suggested MCU Pin |
| :--- | :--- | :--- | :--- | :--- |
| **Pin 1** | Up | Bit 0 (`D0`) | Output | **D2** (`GP2`) |
| **Pin 2** | Down | Bit 1 (`D1`) | Output | **D3** (`GP3`) |
| **Pin 3** | Left | Bit 2 (`D2`) | Output | **D4** (`GP4`) |
| **Pin 4** | Right | Bit 3 (`D3`) | Output | **D5** (`GP5`) |
| **Pin 5** | +5V VCC | — | Power Input | **5V / VIN** *(bus-powered; disconnect when USB is plugged in)* |
| **Pin 6** | TL / B | Bit 4 | Output (`0` in MIDI mode) | **D6** (`GP6`) |
| **Pin 7** | **TH** | Bit 6 (Genesis Output) | **Input** (`TH` clock) | **D7** (`GP7`) |
| **Pin 8** | **GND** | — | Common Ground | **GND** |
| **Pin 9** | **TR / C** | Bit 5 (`0` = Byte Ready, `1` = Idle) | **Output** | **D8** (`GP8`) |

> **3.3V Microcontroller Note (Raspberry Pi Pico / RP2040):** Place a `1kΩ` series resistor on each signal line (`D0..D3`, `TL`, `TH`, `TR`) to protect 3.3V GPIO pins against the Genesis's internal 5V pull-up resistors.

---

## 3. `TH`-Clocked Nibble Transfer Protocol (`ReadPort2AutoMIDI`)
1. **Idle State:** MCU holds `TR` (`Pin 9`, Bit 5) **HIGH (`1`)** and `TL` (`Pin 6`, Bit 4) **LOW (`0`)**.
2. **Byte Ready & High Nibble:** When a MIDI byte is queued and Genesis `TH` (`Pin 7`, Bit 6) is **HIGH (`1`)**, MCU places `byte >> 4` onto `D0..D3` (`Pins 1..4`) and pulls `TR` **LOW (`0`)**.
3. **Low Nibble:** Genesis reads the upper nibble, pulls `TH` **LOW (`0`)**, and MCU places `byte & 0x0F` onto `D0..D3`.
4. **End of Byte:** Genesis reads the lower nibble, raises `TH` **HIGH (`1`)**, and MCU returns `TR` **HIGH (`1`)**.

---

## 4. Option A: USB-MIDI Bridge Firmware (`genesis_usb_midi_bridge.ino`)
Select **USB Type: MIDI** in the Arduino IDE and flash to an **Arduino Pro Micro / Leonardo** (or adapt `MidiUSB` to `usbMIDI` on Teensy):

```cpp
#include <MIDIUSB.h>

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

## 5. Option B: Standalone 5-Pin DIN MIDI Firmware (`genesis_din_midi_bridge.ino`)

### 6N138 Optocoupler Input Circuit
* **DIN Pin 4** -> `220Ω` resistor -> **6N138 Pin 2** (Anode)
* **DIN Pin 5** -> **6N138 Pin 3** (Cathode) *(plus `1N4148` reverse-protection diode across Pins 2 & 3, cathode to Pin 2)*
* **DIN Pin 2** -> Unconnected on receiver side (prevents ground loops)
* **6N138 Pin 8** -> Microcontroller `+5V` (or `+3.3V` on Pico)
* **6N138 Pin 5** -> Microcontroller `GND`
* **6N138 Pin 6** -> Microcontroller **`RX` (`Serial1` RX)** + `470Ω` pull-up to `+5V`/`+3.3V`
* **6N138 Pin 7** -> `4.7kΩ` resistor to `GND`

### Standalone UART Sketch (`31250 baud`)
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

## 6. Supported MIDI Messages & Settings (`v297+`)
* **System Settings (`Pad 1 Mode + Start`):**
  * **Row 23 (`MIDI MOD`):** `SYNTH 14` (routes MIDI through all 14 HUD synth/articulation modes, with automatic 5-voice polyphony in `[POLY]`) or `5-V POLY` (forces 5-voice YM2612 polyphony across all modes).
  * **Row 24 (`MIDI KEY`):** `CHROMATIC`, `SCL SNAP` (quantizes off-scale notes to nearest scale pitch), `WHT-DEG` (white keys map to scale degrees, black keys ignored), or `CHR-DEG` (all 12 keys map sequentially to scale degrees).
  * **Row 25 (`PORT2 MD`):** Set to **`MIDI LOCK`** when using a physical Port 2 DE-9 adapter, `AUTO` for automatic handshake detection / PC BlastEm FIFO, or `PAD ONLY` to lock Port 2 to a standard Sega controller.
* **Incoming MIDI Messages:**
  * **Note On (`$9n`) / Note Off (`$8n`):** Triggers active synth mode (`[GTR]`, `[PNO]`, or pure `[PCM]` wavetable) locked to `RAM_LIVE_OCT`.
  * **Program Change (`$Cn`):** Selects `INST 00..39` (or `INST 128..255` when `EXT INST` is `ON`).
  * **Pitch Bend (`$En`):** Real-time pitch bend across FM, PSG, and `[PCM]` voices.
  * **Control Change (`$Bn`):** `CC 1` (`AUTO VIBRATO`), `CC 74` (`GTR/PNO WARP`), `CC 93` (`VOICE DETUNE`), `CC 120 / 123` (All Sound / All Notes Off).
