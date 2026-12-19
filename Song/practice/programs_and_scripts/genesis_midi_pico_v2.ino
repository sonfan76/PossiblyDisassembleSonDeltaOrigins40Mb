// ============================================================================
// FILE: genesis_midi_pico_v2.ino
// USB Device MIDI + 5-Pin DIN MIDI -> Sega Genesis Port 2 Bridge
// Target Board: Raspberry Pi Pico / Pico W (RP2040, 3.3V Logic)
//
// ARDUINO IDE SETTINGS (Earle Philhower arduino-pico Core):
//   - Tools -> Board     : Raspberry Pi Pico
//   - Tools -> USB Stack : Adafruit TinyUSB
//   - Required Libraries : Adafruit TinyUSB Library, MIDI Library (FortySevenEffects)
//
// SEGA GENESIS ROM SETUP:
//   - Mode + Start -> PAGE 2 -> PORT 2 MODE : MIDI LOCKED
//
// CRITICAL 3.3V vs. 5V LEVEL-SHIFTING WARNING:
//   - The RP2040 runs at 3.3V and is NOT 5V-tolerant!
//   - Genesis DE-9 Pin 7 (TH) outputs 5V TTL. You MUST step it down via a
//     voltage divider before connecting to GP7:
//       Genesis DE-9 Pin 7 (TH) ---[ 1.8k ohm ]---+---> Pico GP7 (PIN_TH)
//                                                 |
//                                            [ 3.3k ohm ]
//                                                 |
//                                                GND
//   - Outputs GP2..GP6 & GP8 drive 3.3V into the Genesis, which exceeds the
//     Genesis 74HC/VDP 2.0V logic-high threshold cleanly.
//   - If using optional 5-Pin DIN MIDI on GP1 (UART0 RX), power the 6N138
//     optocoupler from Pico 3V3 (Pin 36) instead of 5V!
//
// SEGA GENESIS PORT 2 (DE-9 FEMALE) WIRING (1-Cycle RP2040 SIO Write):
//   - DE-9 Pin 1 (Up / D0)    -> GP2 (Pin 4)
//   - DE-9 Pin 2 (Down / D1)  -> GP3 (Pin 5)
//   - DE-9 Pin 3 (Left / D2)  -> GP4 (Pin 6)
//   - DE-9 Pin 4 (Right / D3) -> GP5 (Pin 7)
//   - DE-9 Pin 5 (+5V VCC)    -> VBUS (Pin 40) ONLY when standalone (no PC USB)
//   - DE-9 Pin 6 (TL / B)     -> GP6 (Pin 9)
//   - DE-9 Pin 7 (TH / Clock) -> GP7 (Pin 10) VIA 1.8k / 3.3k VOLTAGE DIVIDER!
//   - DE-9 Pin 8 (Ground)     -> GND (Pin 3, 8, 13, 18, 23, 28, 33, or 38)
//   - DE-9 Pin 9 (TR / Ready) -> GP8 (Pin 11)
// ============================================================================

#include <Adafruit_TinyUSB.h>
#include <MIDI.h>

const uint8_t PIN_D0 = 2;   // GP2 -> DE-9 Pin 1 (Up)
const uint8_t PIN_D1 = 3;   // GP3 -> DE-9 Pin 2 (Down)
const uint8_t PIN_D2 = 4;   // GP4 -> DE-9 Pin 3 (Left)
const uint8_t PIN_D3 = 5;   // GP5 -> DE-9 Pin 4 (Right)
const uint8_t PIN_TL = 6;   // GP6 -> DE-9 Pin 6 (B / Bit 4)
const uint8_t PIN_TH = 7;   // GP7 -> DE-9 Pin 7 (TH Clock via 5V->3.3V divider!)
const uint8_t PIN_TR = 8;   // GP8 -> DE-9 Pin 9 (C / Bit 5: 0=Byte Ready, 1=Empty)

Adafruit_USBD_MIDI usb_midi;
MIDI_CREATE_INSTANCE(Adafruit_USBD_MIDI, usb_midi, MIDI_USB);
MIDI_CREATE_INSTANCE(HardwareSerial, Serial1, MIDI_DIN); // Optional 3.3V opto MIDI IN on GP1

uint8_t fifo[64];
volatile uint8_t head = 0, tail = 0;

inline void pushByte(uint8_t b) {
  uint8_t next = (head + 1) & 63;
  if (next != tail) {
    fifo[head] = b;
    head = next;
  }
}

// Updates GP2..GP5 simultaneously in a single 7.5 ns RP2040 SIO cycle
inline void writeNibbleFast(uint8_t nib) {
  sio_hw->gpio_clr = (0x0F << 2);
  sio_hw->gpio_set = ((uint32_t)(nib & 0x0F) << 2);
}

void handleNoteOff(byte ch, byte note, byte vel) {
  pushByte(0x80 | ((ch - 1) & 0x0F)); pushByte(note & 0x7F); pushByte(vel & 0x7F);
}
void handleNoteOn(byte ch, byte note, byte vel) {
  pushByte(0x90 | ((ch - 1) & 0x0F)); pushByte(note & 0x7F); pushByte(vel & 0x7F);
}
void handleControlChange(byte ch, byte cc, byte val) {
  pushByte(0xB0 | ((ch - 1) & 0x0F)); pushByte(cc & 0x7F); pushByte(val & 0x7F);
}
void handleProgramChange(byte ch, byte pgm) {
  pushByte(0xC0 | ((ch - 1) & 0x0F)); pushByte(pgm & 0x7F);
}
void handlePitchBend(byte ch, int bend) {
  uint16_t val = (uint16_t)(bend + 8192) & 0x3FFF;
  pushByte(0xE0 | ((ch - 1) & 0x0F));
  pushByte(val & 0x7F);
  pushByte((val >> 7) & 0x7F);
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
  writeNibbleFast(0x0F);

  MIDI_USB.begin(MIDI_CHANNEL_OMNI);
  MIDI_USB.turnThruOff();
  MIDI_USB.setHandleNoteOff(handleNoteOff);
  MIDI_USB.setHandleNoteOn(handleNoteOn);
  MIDI_USB.setHandleControlChange(handleControlChange);
  MIDI_USB.setHandleProgramChange(handleProgramChange);
  MIDI_USB.setHandlePitchBend(handlePitchBend);

  Serial1.setRX(1); // GP1 (Pin 2) = UART0 RX for optional 3.3V 5-pin DIN optocoupler
  MIDI_DIN.begin(MIDI_CHANNEL_OMNI);
  MIDI_DIN.turnThruOff();
  MIDI_DIN.setHandleNoteOff(handleNoteOff);
  MIDI_DIN.setHandleNoteOn(handleNoteOn);
  MIDI_DIN.setHandleControlChange(handleControlChange);
  MIDI_DIN.setHandleProgramChange(handleProgramChange);
  MIDI_DIN.setHandlePitchBend(handlePitchBend);
}

void loop() {
  MIDI_USB.read();
  MIDI_DIN.read();

  if (head != tail) {
    uint8_t b = fifo[tail];
    tail = (tail + 1) & 63;

    uint8_t hiNib = (b >> 4) & 0x0F;
    uint8_t loNib = b & 0x0F;

    while (!(sio_hw->gpio_in & (1u << PIN_TH))) {}  // Wait for Genesis TH=1
    writeNibbleFast(hiNib);
    sio_hw->gpio_clr = (1u << PIN_TR);              // PIN_TR (GP8) = LOW (byte ready)

    noInterrupts();
    while (sio_hw->gpio_in & (1u << PIN_TH)) {}     // Wait for Genesis TH=0
    writeNibbleFast(loNib);                         // Present LOW nibble in 1 cycle
    while (!(sio_hw->gpio_in & (1u << PIN_TH))) {}  // Wait for Genesis TH=1
    sio_hw->gpio_set = (1u << PIN_TR);              // PIN_TR (GP8) = HIGH (idle)
    interrupts();
  }
}
