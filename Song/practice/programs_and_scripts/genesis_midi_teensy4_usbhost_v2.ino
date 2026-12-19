// ============================================================================
// FILE: genesis_midi_teensy4_usbhost_v2.ino
// Standalone USB MIDI Host -> Sega Genesis Port 2 Bridge (No PC Required!)
// Target Board: PJRC Teensy 4.0 or Teensy 4.1 (600 MHz ARM Cortex-M7, 3.3V Logic)
//
// HOW IT WORKS:
//   - Uses the Teensy 4.0/4.1 dedicated 5-pin USB Host header (5V, D-, D+, GND, GND)
//     to connect directly to a USB MIDI keyboard, USB MIDI guitar, or USB hub.
//
// SEGA GENESIS ROM SETUP:
//   - Mode + Start -> PAGE 2 -> PORT 2 MODE : MIDI LOCKED
//
// CRITICAL 3.3V vs. 5V LEVEL-SHIFTING WARNING:
//   - Teensy 4.0 and 4.1 GPIO pins are strictly 3.3V ONLY (NOT 5V-tolerant!).
//   - Genesis DE-9 Pin 7 (TH) outputs 5V TTL. Step it down before Pin 5:
//       Genesis DE-9 Pin 7 (TH) ---[ 1.8k ohm ]---+---> Teensy Pin 5 (PIN_TH)
//                                                 |
//                                            [ 3.3k ohm ]
//                                                 |
//                                                GND
//
// POWER WARNING:
//   - Connect Genesis DE-9 Pin 5 (+5V) -> Teensy VIN (5V) and DE-9 Pin 8 -> GND.
//   - Cut the VUSB-to-VIN pad on the bottom of the Teensy 4.x if you ever plug
//     both the Genesis DE-9 cable and a PC micro-USB cable in at the same time.
//
// SEGA GENESIS PORT 2 (DE-9 FEMALE) WIRING (1-Cycle GPIO6 Write):
//   - DE-9 Pin 1 (Up / D0)    -> Pin 19 (GPIO6_IO16)
//   - DE-9 Pin 2 (Down / D1)  -> Pin 18 (GPIO6_IO17)
//   - DE-9 Pin 3 (Left / D2)  -> Pin 14 (GPIO6_IO18)
//   - DE-9 Pin 4 (Right / D3) -> Pin 15 (GPIO6_IO19)
//   - DE-9 Pin 5 (+5V VCC)    -> VIN (5V)
//   - DE-9 Pin 6 (TL / B)     -> Pin 4
//   - DE-9 Pin 7 (TH / Clock) -> Pin 5  VIA 1.8k / 3.3k VOLTAGE DIVIDER!
//   - DE-9 Pin 8 (Ground)     -> GND
//   - DE-9 Pin 9 (TR / Ready) -> Pin 6
// ============================================================================

#include <USBHost_t36.h>

const uint8_t PIN_D0 = 19;  // GPIO6_IO16 -> DE-9 Pin 1 (Up)
const uint8_t PIN_D1 = 18;  // GPIO6_IO17 -> DE-9 Pin 2 (Down)
const uint8_t PIN_D2 = 14;  // GPIO6_IO18 -> DE-9 Pin 3 (Left)
const uint8_t PIN_D3 = 15;  // GPIO6_IO19 -> DE-9 Pin 4 (Right)
const uint8_t PIN_TL = 4;   // DE-9 Pin 6 (B / Bit 4)
const uint8_t PIN_TH = 5;   // DE-9 Pin 7 (TH Clock via 5V->3.3V voltage divider!)
const uint8_t PIN_TR = 6;   // DE-9 Pin 9 (C / Bit 5: 0=Byte Ready, 1=Empty)

USBHost myusb;
USBHub hub1(myusb);
MIDIDevice midi1(myusb);

uint8_t fifo[64];
volatile uint8_t head = 0, tail = 0;

inline void pushByte(uint8_t b) {
  uint8_t next = (head + 1) & 63;
  if (next != tail) {
    fifo[head] = b;
    head = next;
  }
}

// Updates Pins 19, 18, 14, 15 (GPIO6 bits 16..19) atomically in 1 cycle
inline void writeNibbleFast(uint8_t nib) {
  GPIO6_DR_CLEAR = (0x0Ful << 16);
  GPIO6_DR_SET   = ((uint32_t)(nib & 0x0F) << 16);
}

void onNoteOff(byte ch, byte note, byte vel) {
  pushByte(0x80 | ((ch - 1) & 0x0F)); pushByte(note & 0x7F); pushByte(vel & 0x7F);
}
void onNoteOn(byte ch, byte note, byte vel) {
  pushByte(0x90 | ((ch - 1) & 0x0F)); pushByte(note & 0x7F); pushByte(vel & 0x7F);
}
void onControlChange(byte ch, byte cc, byte val) {
  pushByte(0xB0 | ((ch - 1) & 0x0F)); pushByte(cc & 0x7F); pushByte(val & 0x7F);
}
void onProgramChange(byte ch, byte pgm) {
  pushByte(0xC0 | ((ch - 1) & 0x0F)); pushByte(pgm & 0x7F);
}
void onPitchChange(byte ch, int pitch) {
  uint16_t val = (uint16_t)(pitch + 8192) & 0x3FFF;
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

  digitalWriteFast(PIN_TL, LOW);
  digitalWriteFast(PIN_TR, HIGH);
  writeNibbleFast(0x0F);

  myusb.begin();
  midi1.setHandleNoteOff(onNoteOff);
  midi1.setHandleNoteOn(onNoteOn);
  midi1.setHandleControlChange(onControlChange);
  midi1.setHandleProgramChange(onProgramChange);
  midi1.setHandlePitchChange(onPitchChange);
}

void loop() {
  myusb.Task();
  midi1.read();

  if (head != tail) {
    uint8_t b = fifo[tail];
    tail = (tail + 1) & 63;

    uint8_t hiNib = (b >> 4) & 0x0F;
    uint8_t loNib = b & 0x0F;

    while (!digitalReadFast(PIN_TH)) {}   // Wait for Genesis TH=1
    writeNibbleFast(hiNib);
    digitalWriteFast(PIN_TR, LOW);        // PIN_TR (Pin 6) = LOW (byte ready)

    noInterrupts();
    while (digitalReadFast(PIN_TH)) {}    // Wait for Genesis TH=0
    writeNibbleFast(loNib);               // Present LOW nibble in 1 cycle
    while (!digitalReadFast(PIN_TH)) {}   // Wait for Genesis TH=1
    digitalWriteFast(PIN_TR, HIGH);       // PIN_TR (Pin 6) = HIGH (idle)
    interrupts();
  }
}
