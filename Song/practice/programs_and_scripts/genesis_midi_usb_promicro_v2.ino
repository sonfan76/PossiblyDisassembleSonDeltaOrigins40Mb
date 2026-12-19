// ============================================================================
// FILE: genesis_midi_usb_promicro_v2.ino
// USB Device MIDI -> Sega Genesis Port 2 Bridge (1-Cycle Fast Port Write)
// Target Board: 5V / 16MHz Arduino Pro Micro (ATmega32U4)
// Required Library: MIDIUSB (install via Arduino Library Manager)
//
// HOW IT WORKS:
//   - Plugs into a PC, Mac, or Raspberry Pi via USB and appears as a class-
//     compliant USB MIDI interface. Route your USB MIDI keyboard/guitar to it.
//   - NOTE: ATmega32U4 cannot act as a standalone USB Host without a PC/Pi.
//
// SEGA GENESIS ROM SETUP:
//   - Mode + Start -> PAGE 2 -> PORT 2 MODE : MIDI LOCKED
//
// POWER WARNING:
//   - Leave DE-9 Pin 5 (+5V) DISCONNECTED! The Pro Micro gets its +5V from
//     the PC/Pi USB cable. Only connect DE-9 Pin 8 (GND) for common ground.
//
// SEGA GENESIS PORT 2 (DE-9 FEMALE) WIRING:
//   - DE-9 Pin 1 (Up / D0)    -> Pin A3 (PORTF4)
//   - DE-9 Pin 2 (Down / D1)  -> Pin A2 (PORTF5)
//   - DE-9 Pin 3 (Left / D2)  -> Pin A1 (PORTF6)
//   - DE-9 Pin 4 (Right / D3) -> Pin A0 (PORTF7)
//   - DE-9 Pin 5 (+5V VCC)    -> DO NOT CONNECT (USB provides 5V)
//   - DE-9 Pin 6 (TL / B)     -> Pin 6  (PORTD7)
//   - DE-9 Pin 7 (TH / Clock) -> Pin 7  (PORTE6)
//   - DE-9 Pin 8 (Ground)     -> GND
//   - DE-9 Pin 9 (TR / Ready) -> Pin 8  (PORTB4)
// ============================================================================

#include <MIDIUSB.h>

const uint8_t PIN_D0 = A3;  // PORTF4 -> DE-9 Pin 1 (Up)
const uint8_t PIN_D1 = A2;  // PORTF5 -> DE-9 Pin 2 (Down)
const uint8_t PIN_D2 = A1;  // PORTF6 -> DE-9 Pin 3 (Left)
const uint8_t PIN_D3 = A0;  // PORTF7 -> DE-9 Pin 4 (Right)
const uint8_t PIN_TL = 6;   // PORTD7 -> DE-9 Pin 6 (B / Bit 4)
const uint8_t PIN_TH = 7;   // PORTE6 -> DE-9 Pin 7 (TH Clock from Genesis)
const uint8_t PIN_TR = 8;   // PORTB4 -> DE-9 Pin 9 (C / Bit 5: 0=Byte Ready, 1=Empty)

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
  PORTF = (PORTF & 0x0F) | ((nib & 0x0F) << 4);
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

  TXLED0;
}

void loop() {
  midiEventPacket_t rx = MidiUSB.read();
  while (rx.header != 0) {
    uint8_t cin = rx.header & 0x0F;
    if (cin == 0x08 || cin == 0x09 || cin == 0x0B || cin == 0x0E) {
      TXLED1;
      pushByte(rx.byte1);
      pushByte(rx.byte2);
      pushByte(rx.byte3);
    } else if (cin == 0x0C || cin == 0x0D) {
      TXLED1;
      pushByte(rx.byte1);
      pushByte(rx.byte2);
    }
    rx = MidiUSB.read();
  }

  if (head != tail) {
    uint8_t b = fifo[tail];
    tail = (tail + 1) & 63;

    uint8_t hiNib = (b >> 4) & 0x0F;
    uint8_t loNib = b & 0x0F;

    uint16_t guard = 50000;
    while (!(PINE & _BV(6)) && --guard) {}
    if (!guard) { TXLED0; return; }

    writeNibbleFast(hiNib);
    PORTB &= ~_BV(4);

    noInterrupts();
    guard = 50000;
    while ((PINE & _BV(6)) && --guard) {}
    if (guard) {
      writeNibbleFast(loNib);
      guard = 50000;
      while (!(PINE & _BV(6)) && --guard) {}
    }
    PORTB |= _BV(4);
    interrupts();

    if (head == tail) TXLED0;
  }
}
