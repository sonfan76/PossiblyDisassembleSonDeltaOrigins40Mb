// ============================================================================
// FILE: genesis_midi_din_nano_v2.ino
// Standalone 5-Pin DIN MIDI (31250 baud) -> Sega Genesis Port 2 Bridge
// Target Board: 5V Arduino Nano or Arduino Uno (ATmega328P)
//   (Keeps the original Pins 2..8 layout with 1-cycle PORTD nibble writes!)
//   (NOTE: ATmega328P has no native USB MIDI; this is for 5-pin DIN MIDI IN.)
//
// SEGA GENESIS ROM SETUP:
//   - Mode + Start -> PAGE 2 -> PORT 2 MODE : MIDI LOCKED
//
// POWER & FLASHING WARNING:
//   - Powers directly from Genesis DE-9 Pin 5 (+5V) -> Nano/Uno 5V pin.
//   - IMPORTANT: Unplug the wire on Pin 0 (RX) and disconnect DE-9 Pin 5 (+5V)
//     before uploading sketches over USB, as Pin 0 shares the USB UART.
//
// SEGA GENESIS PORT 2 (DE-9 FEMALE) WIRING:
//   - DE-9 Pin 1 (Up / D0)    -> Pin 2 (PORTD2)
//   - DE-9 Pin 2 (Down / D1)  -> Pin 3 (PORTD3)
//   - DE-9 Pin 3 (Left / D2)  -> Pin 4 (PORTD4)
//   - DE-9 Pin 4 (Right / D3) -> Pin 5 (PORTD5)
//   - DE-9 Pin 5 (+5V VCC)    -> 5V pin (disconnect when USB is plugged in!)
//   - DE-9 Pin 6 (TL / B)     -> Pin 6 (PORTD6)
//   - DE-9 Pin 7 (TH / Clock) -> Pin 7 (PORTD7)
//   - DE-9 Pin 8 (Ground)     -> GND
//   - DE-9 Pin 9 (TR / Ready) -> Pin 8 (PORTB0 - 0=Byte Ready, 1=Idle)
//
// 5-PIN DIN MIDI IN OPTOCOUPLER WIRING (6N138):
//   - MIDI DIN Pin 4 -> 220 ohm resistor -> 6N138 Pin 2 (Anode)
//   - MIDI DIN Pin 5 -> 6N138 Pin 3 (Cathode)
//   - 1N4148 Diode across 6N138 Pins 2 & 3 (Cathode stripe to Pin 2)
//   - 6N138 Pin 8 -> +5V | Pin 5 -> GND
//   - 6N138 Pin 6 -> Nano/Uno Pin 0 (RX) + 4.7k ohm pull-up to +5V
// ============================================================================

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

// Updates Pins 2, 3, 4, 5 (PD2..PD5) simultaneously in 1 CPU cycle (62.5 ns)
inline void writeNibbleFast(uint8_t nib) {
  PORTD = (PORTD & 0xC3) | ((nib & 0x0F) << 2);
}

void setup() {
  Serial.begin(31250); // Hardware MIDI UART on RX (Pin 0)

  pinMode(LED_BUILTIN, OUTPUT);
  pinMode(PIN_D0, OUTPUT);
  pinMode(PIN_D1, OUTPUT);
  pinMode(PIN_D2, OUTPUT);
  pinMode(PIN_D3, OUTPUT);
  pinMode(PIN_TL, OUTPUT);
  pinMode(PIN_TR, OUTPUT);
  pinMode(PIN_TH, INPUT);

  digitalWrite(LED_BUILTIN, LOW);
  digitalWrite(PIN_TL, LOW);
  digitalWrite(PIN_TR, HIGH);
  writeNibbleFast(0x0F);
}

void loop() {
  while (Serial.available() > 0) {
    uint8_t b = Serial.read();
    if (b != 0xFE) {
      digitalWrite(LED_BUILTIN, HIGH);
      pushByte(b);
    }
  }

  if (head != tail) {
    uint8_t b = fifo[tail];
    tail = (tail + 1) & 63;

    uint8_t hiNib = (b >> 4) & 0x0F;
    uint8_t loNib = b & 0x0F;

    uint16_t guard = 50000;
    while (!(PIND & _BV(7)) && --guard) {}
    if (!guard) { digitalWrite(LED_BUILTIN, LOW); return; }

    writeNibbleFast(hiNib);
    PORTB &= ~_BV(0);             // PIN_TR (Pin 8) = LOW (byte ready)

    noInterrupts();
    guard = 50000;
    while ((PIND & _BV(7)) && --guard) {}
    if (guard) {
      writeNibbleFast(loNib);     // Present LOW nibble in 1 CPU cycle
      guard = 50000;
      while (!(PIND & _BV(7)) && --guard) {}
    }
    PORTB |= _BV(0);              // PIN_TR (Pin 8) = HIGH (idle)
    interrupts();

    if (head == tail) digitalWrite(LED_BUILTIN, LOW);
  }
}
