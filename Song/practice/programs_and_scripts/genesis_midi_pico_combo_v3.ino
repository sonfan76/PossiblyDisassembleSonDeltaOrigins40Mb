// ============================================================================
// FILE: genesis_midi_pico_combo_v3.ino
// COMBO MERGER: Standalone USB MIDI Host + 5-Pin DIN MIDI -> Sega Genesis Port 2
// Target Board: Raspberry Pi Pico / Pico W (RP2040, 3.3V Logic)
//
// WHAT'S NEW IN V3:
//   - Full MIDI Running-Status expander on 5-Pin DIN IN: converts compressed
//     DIN streams into complete atomic 2/3-byte packets so USB MIDI and DIN
//     MIDI never corrupt each other's running status when played together.
//   - Expanded 128-byte FIFO for heavy polyphonic chords + pitch bends.
//   - Non-blocking timeout guard + onboard LED activity blink.
//
// ARDUINO IDE SETTINGS (Earle Philhower arduino-pico Core):
//   - Tools -> Board     : Raspberry Pi Pico
//   - Tools -> CPU Speed : 120 MHz or 240 MHz (MUST be a multiple of 12 MHz!)
//   - Tools -> USB Stack : Adafruit TinyUSB Host (native)
//   - Required Libraries : Pico-PIO-USB, Adafruit TinyUSB Library
//
// SEGA GENESIS ROM SETUP:
//   - Mode + Start -> PAGE 2 -> PORT 2 MODE : MIDI LOCKED
//
// CRITICAL 3.3V vs. 5V LEVEL-SHIFTING & WIRING:
//   1. Genesis DE-9 Pin 7 (TH) outputs 5V TTL -> MUST use voltage divider:
//        Genesis DE-9 Pin 7 (TH) ---[ 1.8k ohm ]---+---> Pico GP7 (Pin 10)
//                                                  |
//                                             [ 3.3k ohm ]
//                                                  |
//                                                 GND
//   2. 5-Pin DIN MIDI IN (6N138 Optocoupler powered from Pico 3V3 Pin 36!):
//        - MIDI DIN Pin 4 -> 220 ohm -> 6N138 Pin 2 (1N4148 across Pins 2 & 3)
//        - MIDI DIN Pin 5 -> 6N138 Pin 3
//        - 6N138 Pin 8 -> Pico 3V3 (Pin 36) | Pin 5 -> GND
//        - 6N138 Pin 6 -> Pico GP1 (Pin 2, RX0) + 4.7k ohm pull-up to 3V3
//   3. Genesis Port 2 DE-9 Female:
//        - Pin 1 (Up / D0)    -> GP2 (Pin 4)
//        - Pin 2 (Down / D1)  -> GP3 (Pin 5)
//        - Pin 3 (Left / D2)  -> GP4 (Pin 6)
//        - Pin 4 (Right / D3) -> GP5 (Pin 7)
//        - Pin 5 (+5V VCC)    -> VBUS (Pin 40) (via optional 1N5817 diode)
//        - Pin 6 (TL / B)     -> GP6 (Pin 9)
//        - Pin 7 (TH / Clock) -> GP7 (Pin 10) via 1.8k/3.3k voltage divider!
//        - Pin 8 (Ground)     -> GND (Pin 38)
//        - Pin 9 (TR / Ready) -> GP8 (Pin 11)
// ============================================================================

#include <pio_usb.h>
#include <Adafruit_TinyUSB.h>

const uint8_t PIN_D0 = 2;   // GP2 -> DE-9 Pin 1 (Up)
const uint8_t PIN_D1 = 3;   // GP3 -> DE-9 Pin 2 (Down)
const uint8_t PIN_D2 = 4;   // GP4 -> DE-9 Pin 3 (Left)
const uint8_t PIN_D3 = 5;   // GP5 -> DE-9 Pin 4 (Right)
const uint8_t PIN_TL = 6;   // GP6 -> DE-9 Pin 6 (B / Bit 4)
const uint8_t PIN_TH = 7;   // GP7 -> DE-9 Pin 7 (TH Clock via 5V->3.3V divider!)
const uint8_t PIN_TR = 8;   // GP8 -> DE-9 Pin 9 (C / Bit 5: 0=Byte Ready, 1=Empty)

Adafruit_USBH_Host USBHost;
Adafruit_USBH_MIDI MIDIHost;

uint8_t fifo[128];
volatile uint8_t head = 0, tail = 0;

// 5-Pin DIN Running-Status parser state
uint8_t dinStatus = 0;
uint8_t dinData1  = 0xFF;

inline uint8_t fifoFree() {
  return 127 - ((head - tail) & 127);
}

inline void pushMsg2(uint8_t s, uint8_t d1) {
  if (fifoFree() >= 2) {
    digitalWrite(LED_BUILTIN, HIGH);
    fifo[head] = s;  head = (head + 1) & 127;
    fifo[head] = d1; head = (head + 1) & 127;
  }
}

inline void pushMsg3(uint8_t s, uint8_t d1, uint8_t d2) {
  if (fifoFree() >= 3) {
    digitalWrite(LED_BUILTIN, HIGH);
    fifo[head] = s;  head = (head + 1) & 127;
    fifo[head] = d1; head = (head + 1) & 127;
    fifo[head] = d2; head = (head + 1) & 127;
  }
}

// Expands compressed 5-Pin DIN Running Status into atomic 2/3-byte packets
inline void feedDinByte(uint8_t b) {
  if (b >= 0xF8) return; // Ignore MIDI Clock ($F8) & Active Sensing ($FE)
  if (b & 0x80) {
    if (b >= 0xF0) {
      dinStatus = 0;     // System Common cancels Running Status
    } else {
      dinStatus = b;
    }
    dinData1 = 0xFF;
    return;
  }
  if (dinStatus == 0) return;

  uint8_t cmd = dinStatus & 0xF0;
  if (cmd == 0xC0 || cmd == 0xD0) {
    pushMsg2(dinStatus, b);
  } else if (dinData1 == 0xFF) {
    dinData1 = b;
  } else {
    pushMsg3(dinStatus, dinData1, b);
    dinData1 = 0xFF;
  }
}

inline void writeNibbleFast(uint8_t nib) {
  sio_hw->gpio_clr = (0x0F << 2);
  sio_hw->gpio_set = ((uint32_t)(nib & 0x0F) << 2);
}

void tuh_midi_mount_cb(uint8_t idx, const tuh_midi_mount_cb_t* mount_cb_data) {
  (void)idx; (void)mount_cb_data;
}
void tuh_midi_umount_cb(uint8_t idx) {
  (void)idx;
}

void tuh_midi_rx_cb(uint8_t idx, uint32_t num_packets) {
  (void)idx;
  uint8_t packet[4];
  while (num_packets--) {
    if (tuh_midi_packet_read(idx, packet)) {
      uint8_t cin = packet[0] & 0x0F;
      if (cin == 0x08 || cin == 0x09 || cin == 0x0B || cin == 0x0E) {
        pushMsg3(packet[1], packet[2], packet[3]);
      } else if (cin == 0x0C || cin == 0x0D) {
        pushMsg2(packet[1], packet[2]);
      }
    }
  }
}

void setup() {
  Serial1.setRX(1);        // GP1 (Pin 2) = UART0 RX for 5-Pin DIN MIDI IN
  Serial1.begin(31250);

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

  USBHost.begin(0);        // Start Native RP2040 USB Host on micro-USB port
}

void loop() {
  USBHost.task();

  while (Serial1.available() > 0) {
    feedDinByte(Serial1.read());
  }

  if (head != tail) {
    uint8_t b = fifo[tail];
    tail = (tail + 1) & 127;

    uint8_t hiNib = (b >> 4) & 0x0F;
    uint8_t loNib = b & 0x0F;

    // Wait for Genesis TH=1 (with timeout guard so USBHost.task() never stalls)
    uint32_t guard = 250000;
    while (!(sio_hw->gpio_in & (1u << PIN_TH)) && --guard) {}
    if (!guard) {
      if (head == tail) digitalWrite(LED_BUILTIN, LOW);
      return;
    }

    writeNibbleFast(hiNib);
    sio_hw->gpio_clr = (1u << PIN_TR);

    noInterrupts();
    guard = 250000;
    while ((sio_hw->gpio_in & (1u << PIN_TH)) && --guard) {}
    if (guard) {
      writeNibbleFast(loNib);
      guard = 250000;
      while (!(sio_hw->gpio_in & (1u << PIN_TH)) && --guard) {}
    }
    sio_hw->gpio_set = (1u << PIN_TR);
    interrupts();

    if (head == tail) digitalWrite(LED_BUILTIN, LOW);
  }
}
