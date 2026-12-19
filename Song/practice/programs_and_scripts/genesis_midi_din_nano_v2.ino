// genesis_midi_din_nano_v2.ino
// Standalone 5-Pin DIN MIDI (31250 baud) -> Sega Genesis Port 2 Bridge (1-Cycle Fast Port Write)
// Target: 5V Arduino Nano / Uno (ATmega328P) \u2014 keeps original Pins 2..8 layout!

const uint8_t PIN_D0 = 2; // PORTD2 -> DE-9 Pin 1 (Up)
const uint8_t PIN_D1 = 3; // PORTD3 -> DE-9 Pin 2 (Down)
const uint8_t PIN_D2 = 4; // PORTD4 -> DE-9 Pin 3 (Left)
const uint8_t PIN_D3 = 5; // PORTD5 -> DE-9 Pin 4 (Right)
const uint8_t PIN_TL = 6; // PORTD6 -> DE-9 Pin 6 (B / Bit 4)
const uint8_t PIN_TH = 7; // PORTD7 -> DE-9 Pin 7 (TH Clock from Genesis)
const uint8_t PIN_TR = 8; // PORTB0 -> DE-9 Pin 9 (C / Bit 5: 0=Byte Ready, 1=Empty)

uint8_t fifo[64];
volatile uint8_t head = 0, tail = 0;

inline void pushByte(uint8_t b) {
  uint8_t next = (head + 1) & 63;
  if (next != tail) {
    fifo[head] = b;
    head = next;
  }
}

// Updates Pins 2, 3, 4, 5 (PD2..PD5) in 1 CPU cycle (62.5 ns)
inline void writeNibbleFast(uint8_t nib) {
  PORTD = (PORTD & 0xC3) | ((nib & 0x0F) << 2);
}

void setup() {
  Serial.begin(31250); // Hardware MIDI on RX (Pin 0)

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
  while (Serial.available() > 0) {
    uint8_t b = Serial.read();
    if (b != 0xFE) {
      pushByte(b);
    }
  }

  if (head != tail) {
    uint8_t b = fifo[tail];
    tail = (tail + 1) & 63;

    uint8_t hiNib = (b >> 4) & 0x0F;
    uint8_t loNib = b & 0x0F;

    while (!(PIND & _BV(7))) {}   // Wait for Genesis TH=1 (PD7)
    writeNibbleFast(hiNib);
    PORTB &= ~_BV(0);             // PIN_TR (PB0 / Pin 8) = LOW (byte ready)

    noInterrupts();
    while (PIND & _BV(7)) {}      // Wait for Genesis TH=0
    writeNibbleFast(loNib);       // Present LOW nibble in 1 CPU cycle
    while (!(PIND & _BV(7))) {}   // Wait for Genesis TH=1
    PORTB |= _BV(0);              // PIN_TR (PB0 / Pin 8) = HIGH (idle)
    interrupts();
  }
}
