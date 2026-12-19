// genesis_midi_din_bridge_v2.ino
// Standalone 5-Pin DIN MIDI (31250 baud) -> Sega Genesis Port 2 Bridge (1-Cycle Fast Port Write)
// Target: 5V Arduino Pro Micro / Leonardo (ATmega32U4)
// Power directly from Genesis DE-9 Pin 5 (+5V) -> VCC and DE-9 Pin 8 -> GND!

const uint8_t PIN_D0 = 8;   // PORTB4 -> DE-9 Pin 1 (Up)
const uint8_t PIN_D1 = 9;   // PORTB5 -> DE-9 Pin 2 (Down)
const uint8_t PIN_D2 = 10;  // PORTB6 -> DE-9 Pin 3 (Left)
const uint8_t PIN_D3 = 11;  // PORTB7 -> DE-9 Pin 4 (Right)
const uint8_t PIN_TL = 6;   // PORTD7 -> DE-9 Pin 6 (B / Bit 4)
const uint8_t PIN_TH = 7;   // PORTE6 -> DE-9 Pin 7 (TH Clock from Genesis)
const uint8_t PIN_TR = 12;  // PORTD6 -> DE-9 Pin 9 (C / Bit 5: 0=Byte Ready, 1=Empty)

uint8_t fifo[64];
volatile uint8_t head = 0, tail = 0;

inline void pushByte(uint8_t b) {
  uint8_t next = (head + 1) & 63;
  if (next != tail) {
    fifo[head] = b;
    head = next;
  }
}

// Updates all 4 nibble pins (Pins 8..11 / PB4..PB7) in 1 CPU cycle (62.5 ns)
inline void writeNibbleFast(uint8_t nib) {
  PORTB = (PORTB & 0x0F) | ((nib & 0x0F) << 4);
}

void setup() {
  Serial1.begin(31250); // Standard hardware MIDI baud rate on RX1 (Pin 0)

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
  // 1. Read raw 31.25 kbps MIDI bytes from DIN-5 optocoupler (ignore Active Sensing $FE)
  while (Serial1.available() > 0) {
    uint8_t b = Serial1.read();
    if (b != 0xFE) {
      pushByte(b);
    }
  }

  // 2. Serve next MIDI byte to Genesis ReadPort2AutoMIDI (.PollPort2Nibbles)
  if (head != tail) {
    uint8_t b = fifo[tail];
    tail = (tail + 1) & 63;

    uint8_t hiNib = (b >> 4) & 0x0F;
    uint8_t loNib = b & 0x0F;

    // Wait for Genesis TH=1, present HIGH nibble, pull TR=0 (byte ready)
    while (PINE & _BV(6)) {}      // Wait if TH was mid-cycle low, then wait for TH=1
    while (!(PINE & _BV(6))) {}
    writeNibbleFast(hiNib);
    PORTD &= ~_BV(6);             // PIN_TR (PD6) = LOW (byte ready)

    // Mask interrupts during the ~1.5 us low-nibble window
    noInterrupts();
    while (PINE & _BV(6)) {}      // Wait for Genesis to pull TH=0
    writeNibbleFast(loNib);       // Present LOW nibble in 1 CPU cycle
    while (!(PINE & _BV(6))) {}   // Wait for Genesis to raise TH=1
    PORTD |= _BV(6);              // PIN_TR (PD6) = HIGH (idle)
    interrupts();
  }
}
