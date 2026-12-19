// ============================================================================
// FILE: genesis_midi_teensy4_combo_v2.ino
// COMBO: Standalone USB MIDI Host + 5-Pin DIN MIDI IN -> Sega Genesis Port 2
// Target Board: PJRC Teensy 4.0 or Teensy 4.1 (600 MHz ARM Cortex-M7, 3.3V)
//
// HOW IT WORKS:
//   - Merges incoming MIDI from BOTH the 5-pin USB Host header (USB keyboards/
//     guitars) AND Pin 0 Serial1 RX (5-pin DIN MIDI gear) into one FIFO.
//
// SEGA GENESIS ROM SETUP:
//   - Mode + Start -> PAGE 2 -> PORT 2 MODE : MIDI LOCKED
//
// CRITICAL 3.3V vs. 5V LEVEL-SHIFTING & WIRING:
//   1. Genesis DE-9 Pin 7 (TH) outputs 5V TTL -> MUST use voltage divider:
//        Genesis DE-9 Pin 7 (TH) ---[ 1.8k ohm ]---+---> Teensy Pin 5 (PIN_TH)
//                                                  |
//                                             [ 3.3k ohm ]
//                                                  |
//                                                 GND
//   2. 5-Pin DIN MIDI IN (6N138 Optocoupler powered from Teensy 3.3V pin!):
//        - MIDI DIN Pin 4 -> 220 ohm -> 6N138 Pin 2 (1N4148 across Pins 2 & 3)
//        - MIDI DIN Pin 5 -> 6N138 Pin 3
//        - 6N138 Pin 8 -> Teensy 3.3V | Pin 5 -> GND
//        - 6N138 Pin 6 -> Teensy Pin 0 (RX1) + 4.7k ohm pull-up to 3.3V
//   3. Genesis Port 2 DE-9 Female:
//        - Pin 1 (Up / D0)    -> Pin 19 (GPIO6_IO16)
//        - Pin 2 (Down / D1)  -> Pin 18 (GPIO6_IO17)
//        - Pin 3 (Left / D2)  -> Pin 14 (GPIO6_IO18)
//        - Pin 4 (Right / D3) -> Pin 15 (GPIO6_IO19)
//        - Pin 5 (+5V VCC)    -> VIN (5V) (cut VUSB-VIN pad if using PC USB too)
//        - Pin 6 (TL / B)     -> Pin 4
//        - Pin 7 (TH / Clock) -> Pin 5 via 1.8k/3.3k voltage divider!
//        - Pin 8 (Ground)     -> GND
//        - Pin 9 (TR / Ready) -> Pin 6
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
  Serial1.begin(31250); // 5-Pin DIN MIDI IN on Teensy Pin 0 (RX1)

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
  // 1. Poll USB Host MIDI (keyboard/guitar on 5-pin USB Host header)
  myusb.Task();
  midi1.read();

  // 2. Poll 5-Pin DIN MIDI (hardware UART on Pin 0, ignore Active Sensing $FE)
  while (Serial1.available() > 0) {
    uint8_t b = Serial1.read();
    if (b != 0xFE) {
      pushByte(b);
    }
  }

  // 3. Serve next merged MIDI byte to Genesis ReadPort2AutoMIDI (.PollPort2Nibbles)
  if (head != tail) {
    uint8_t b = fifo[tail];
    tail = (tail + 1) & 63;

    uint8_t hiNib = (b >> 4) & 0x0F;
    uint8_t loNib = b & 0x0F;

    while (!digitalReadFast(PIN_TH)) {}
    writeNibbleFast(hiNib);
    digitalWriteFast(PIN_TR, LOW);

    noInterrupts();
    while (digitalReadFast(PIN_TH)) {}
    writeNibbleFast(loNib);
    while (!digitalReadFast(PIN_TH)) {}
    digitalWriteFast(PIN_TR, HIGH);
    interrupts();
  }
}
