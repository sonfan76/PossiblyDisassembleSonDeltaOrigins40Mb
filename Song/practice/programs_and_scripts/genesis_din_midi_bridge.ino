// Standalone 5-Pin DIN MIDI (31250 baud) -> Sega Genesis Port 2 Bridge
// Power directly from Genesis DE-9 Pin 5 (+5V) -> VIN/5V and DE-9 Pin 8 -> GND!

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
  Serial1.begin(31250); // Standard hardware MIDI baud rate on RX pin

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

    // Wait for Genesis TH=1, present HIGH nibble, pull TR=0 (byte ready)
    while (digitalRead(PIN_TH) == LOW) {}
    writeNibble(b >> 4);
    digitalWrite(PIN_TR, LOW);

    // Wait for Genesis to pull TH=0, then present LOW nibble
    while (digitalRead(PIN_TH) == HIGH) {}
    writeNibble(b & 0x0F);

    // Wait for Genesis to raise TH=1 at end of byte, then set TR=1 (idle)
    while (digitalRead(PIN_TH) == LOW) {}
    digitalWrite(PIN_TR, HIGH);
  }
}
