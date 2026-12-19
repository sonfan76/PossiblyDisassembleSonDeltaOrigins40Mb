// genesis_midi_din_promicro_v2.ino
// Standalone 5-Pin DIN MIDI (31250 baud) -> Sega Genesis Port 2 Bridge
// Target: 5V / 16MHz Arduino Pro Micro (ATmega32U4)
// Power directly from Genesis DE-9 Pin 5 (+5V) -> VCC and DE-9 Pin 8 -> GND!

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
  Serial1.begin(31250); // Hardware MIDI on RX1 (Pin 0)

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
  while (Serial1.available() > 0) {
    uint8_t b = Serial1.read();
    if (b != 0xFE) {
      pushByte(b);
    }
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
