// ============================================================================
// FILE: genesis_midi_din_promicro_v2.ino
// Standalone 5-Pin DIN MIDI (31250 baud) -> Sega Genesis Port 2 Bridge
// Target Board: 5V / 16MHz Arduino Pro Micro (ATmega32U4)
//   (IMPORTANT: Must be the 5V/16MHz variant, NOT 3.3V/8MHz!)
//
// SEGA GENESIS ROM SETUP:
//   1. Boot the 12-Tone Torus ROM and press Mode + Start to open Settings.
//   2. Go to PAGE 2 and set:
//        - PORT 2 MODE : MIDI LOCKED  (skips 3-frame auto-detect handshake)
//        - MIDI MODE   : 5-VOICE POLY (or SYNTH (14) for Legato/Arp modes)
//        - MIDI CHAN   : ALL (OMNI)   (recommended for 6-channel MIDI guitars)
//
// POWERING:
//   - Powers directly from Genesis DE-9 Pin 5 (+5V) -> Pro Micro VCC (or RAW)
//     and Genesis DE-9 Pin 8 -> GND. No computer required!
//   - WARNING: Disconnect DE-9 Pin 5 (+5V) before plugging a USB cable into
//     a PC to re-flash the Pro Micro so the two 5V rails do not fight.
//
// SEGA GENESIS PORT 2 (DE-9 FEMALE) WIRING (1-Cycle Fast PORTF Write):
//   - DE-9 Pin 1 (Up / D0)    -> Pin A3 (PORTF4)
//   - DE-9 Pin 2 (Down / D1)  -> Pin A2 (PORTF5)
//   - DE-9 Pin 3 (Left / D2)  -> Pin A1 (PORTF6)
//   - DE-9 Pin 4 (Right / D3) -> Pin A0 (PORTF7)
//   - DE-9 Pin 5 (+5V VCC)    -> VCC (disconnect when USB is plugged in!)
//   - DE-9 Pin 6 (TL / B)     -> Pin 6  (PORTD7)
//   - DE-9 Pin 7 (TH / Clock) -> Pin 7  (PORTE6 - input from Genesis)
//   - DE-9 Pin 8 (Ground)     -> GND
//   - DE-9 Pin 9 (TR / Ready) -> Pin 8  (PORTB4 - 0=Byte Ready, 1=Idle)
//
// 5-PIN DIN MIDI IN OPTOCOUPLER WIRING (6N138):
//   - MIDI DIN Pin 4 -> 220 ohm resistor -> 6N138 Pin 2 (Anode)
//   - MIDI DIN Pin 5 -> 6N138 Pin 3 (Cathode)
//   - 1N4148 Diode across 6N138 Pins 2 & 3 (Cathode stripe to Pin 2)
//   - 6N138 Pin 8 -> +5V | Pin 5 -> GND
//   - 6N138 Pin 6 -> Pro Micro Pin 0 (RX1) + 4.7k ohm pull-up to +5V
// ============================================================================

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

// Updates A3, A2, A1, A0 (PF4..PF7) simultaneously in 1 CPU cycle (62.5 ns)
inline void writeNibbleFast(uint8_t nib) {
  PORTF = (PORTF & 0x0F) | ((nib & 0x0F) << 4);
}

void setup() {
  Serial1.begin(31250); // Hardware MIDI UART on RX1 (Pin 0)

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

  TXLED0; // Turn off onboard TX LED initially
}

void loop() {
  // 1. Drain incoming 31.25 kbps MIDI bytes (ignore Active Sensing $FE)
  while (Serial1.available() > 0) {
    uint8_t b = Serial1.read();
    if (b != 0xFE) {
      TXLED1; // Blink onboard LED when MIDI data arrives
      pushByte(b);
    }
  }

  // 2. Serve next MIDI byte to Genesis ReadPort2AutoMIDI (.PollPort2Nibbles)
  if (head != tail) {
    uint8_t b = fifo[tail];
    tail = (tail + 1) & 63;

    uint8_t hiNib = (b >> 4) & 0x0F;
    uint8_t loNib = b & 0x0F;

    // Wait for Genesis TH=1 (with timeout guard if console is off/paused)
    uint16_t guard = 50000;
    while (!(PINE & _BV(6)) && --guard) {}
    if (!guard) { TXLED0; return; }

    writeNibbleFast(hiNib);
    PORTB &= ~_BV(4);             // PIN_TR (Pin 8) = LOW (byte ready)

    noInterrupts();               // Lock timing during ~1.5 us low-nibble window
    guard = 50000;
    while ((PINE & _BV(6)) && --guard) {}      // Wait for Genesis TH=0
    if (guard) {
      writeNibbleFast(loNib);     // Present LOW nibble in 1 CPU cycle
      guard = 50000;
      while (!(PINE & _BV(6)) && --guard) {}   // Wait for Genesis TH=1
    }
    PORTB |= _BV(4);              // PIN_TR (Pin 8) = HIGH (idle)
    interrupts();

    if (head == tail) TXLED0;     // Turn off LED once FIFO is empty
  }
}
