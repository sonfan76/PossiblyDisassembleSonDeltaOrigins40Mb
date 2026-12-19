// ============================================================================
// FILE: genesis_midi_teensy2_v2.ino
// USB Device MIDI + 5-Pin DIN MIDI -> Sega Genesis Port 2 Bridge
// Target Board: PJRC Teensy 2.0 (ATmega32U4, 5V native)
//   (NOTE: Teensy 2.0 is a USB Device, not a standalone USB Host. Use USB
//    via a PC/Pi, or use 5-Pin DIN MIDI IN standalone without a PC.)
//
// ARDUINO IDE / TEENSYDUINO SETTINGS:
//   - Tools -> Board    : Teensy 2.0
//   - Tools -> USB Type : MIDI  (or Serial + MIDI)
//
// SEGA GENESIS ROM SETUP:
//   - Mode + Start -> PAGE 2 -> PORT 2 MODE : MIDI LOCKED
//
// POWER WARNING:
//   - If running standalone 5-Pin DIN MIDI (no USB), connect Genesis DE-9
//     Pin 5 (+5V) -> Teensy 5V pin.
//   - If plugged into a PC via USB, disconnect DE-9 Pin 5 (+5V) unless you
//     have cut the Teensy 2.0 VUSB-to-5V trace on the underside of the board.
//
// SEGA GENESIS PORT 2 (DE-9 FEMALE) WIRING (1-Cycle Fast PORTB Write):
//   - DE-9 Pin 1 (Up / D0)    -> Pin 0 (PORTB0)
//   - DE-9 Pin 2 (Down / D1)  -> Pin 1 (PORTB1)
//   - DE-9 Pin 3 (Left / D2)  -> Pin 2 (PORTB2)
//   - DE-9 Pin 4 (Right / D3) -> Pin 3 (PORTB3)
//   - DE-9 Pin 5 (+5V VCC)    -> 5V pin (only when standalone without USB!)
//   - DE-9 Pin 6 (TL / B)     -> Pin 4 (PORTB4)
//   - DE-9 Pin 7 (TH / Clock) -> Pin 5 (PORTD0)
//   - DE-9 Pin 8 (Ground)     -> GND
//   - DE-9 Pin 9 (TR / Ready) -> Pin 6 (PORTD1)
//
// OPTIONAL 5-PIN DIN MIDI IN (6N138 Optocoupler):
//   - 6N138 Pin 6 -> Teensy 2.0 Pin 7 (RX1) + 4.7k ohm pull-up to +5V
// ============================================================================

const uint8_t PIN_D0 = 0;   // PORTB0 -> DE-9 Pin 1 (Up)
const uint8_t PIN_D1 = 1;   // PORTB1 -> DE-9 Pin 2 (Down)
const uint8_t PIN_D2 = 2;   // PORTB2 -> DE-9 Pin 3 (Left)
const uint8_t PIN_D3 = 3;   // PORTB3 -> DE-9 Pin 4 (Right)
const uint8_t PIN_TL = 4;   // PORTB4 -> DE-9 Pin 6 (B / Bit 4)
const uint8_t PIN_TH = 5;   // PORTD0 -> DE-9 Pin 7 (TH Clock from Genesis)
const uint8_t PIN_TR = 6;   // PORTD1 -> DE-9 Pin 9 (C / Bit 5: 0=Byte Ready, 1=Empty)

uint8_t fifo[64];
volatile uint8_t head = 0, tail = 0;

inline void pushByte(uint8_t b) {
  uint8_t next = (head + 1) & 63;
  if (next != tail) {
    fifo[head] = b;
    head = next;
  }
}

// Updates Teensy 2.0 Pins 0, 1, 2, 3 (PB0..PB3) simultaneously in 1 CPU cycle
inline void writeNibbleFast(uint8_t nib) {
  PORTB = (PORTB & 0xF0) | (nib & 0x0F);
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
  Serial1.begin(31250); // Optional 5-Pin DIN MIDI IN on Teensy 2.0 Pin 7 (RX1)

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

  usbMIDI.setHandleNoteOff(onNoteOff);
  usbMIDI.setHandleNoteOn(onNoteOn);
  usbMIDI.setHandleControlChange(onControlChange);
  usbMIDI.setHandleProgramChange(onProgramChange);
  usbMIDI.setHandlePitchChange(onPitchChange);
}

void loop() {
  usbMIDI.read();

  while (Serial1.available() > 0) {
    uint8_t b = Serial1.read();
    if (b != 0xFE) pushByte(b);
  }

  if (head != tail) {
    uint8_t b = fifo[tail];
    tail = (tail + 1) & 63;

    uint8_t hiNib = (b >> 4) & 0x0F;
    uint8_t loNib = b & 0x0F;

    while (!(PIND & _BV(0))) {}   // Wait for Genesis TH=1 (Pin 5)
    writeNibbleFast(hiNib);
    PORTD &= ~_BV(1);             // PIN_TR (Pin 6) = LOW (byte ready)

    noInterrupts();
    while (PIND & _BV(0)) {}      // Wait for Genesis TH=0
    writeNibbleFast(loNib);       // Present LOW nibble in 1 CPU cycle
    while (!(PIND & _BV(0))) {}   // Wait for Genesis TH=1
    PORTD |= _BV(1);              // PIN_TR (Pin 6) = HIGH (idle)
    interrupts();
  }
}
