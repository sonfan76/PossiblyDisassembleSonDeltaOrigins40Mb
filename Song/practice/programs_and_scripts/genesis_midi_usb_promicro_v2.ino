// genesis_midi_usb_promicro_v2.ino
// USB MIDI -> Sega Genesis Port 2 Bridge (1-Cycle Fast Port Write)
// Target: 5V / 16MHz Arduino Pro Micro (ATmega32U4)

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

// Updates A3, A2, A1, A0 (PF4..PF7) in 1 CPU cycle (62.5 ns)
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

    uint8_t hiNib = (b >> 4) & 0x0F;
    uint8_t loNib = b & 0x0F;

    while (!(PINE & _BV(6))) {}   // Wait for Genesis TH=1
    writeNibbleFast(hiNib);
    PORTB &= ~_BV(4);             // PIN_TR (PB4 / Pin 8) = LOW (byte ready)

    noInterrupts();
    while (PINE & _BV(6)) {}      // Wait for Genesis TH=0
    writeNibbleFast(loNib);       // Present LOW nibble in 1 CPU cycle
    while (!(PINE & _BV(6))) {}   // Wait for Genesis TH=1
    PORTB |= _BV(4);              // PIN_TR (PB4 / Pin 8) = HIGH (idle)
    interrupts();
  }
}
