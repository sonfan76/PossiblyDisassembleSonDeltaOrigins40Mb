// ============================================================================
// FILE: genesis_midi_pico_usbhost_v2.ino
// Standalone USB MIDI Host -> Sega Genesis Port 2 Bridge (No PC Required!)
// Target Board: Raspberry Pi Pico / Pico W (RP2040, 3.3V Logic)
//
// HOW IT WORKS:
//   - Turns the Pico's built-in micro-USB port into a USB MIDI Host. Plug any
//     class-compliant USB MIDI keyboard or USB MIDI guitar straight into the
//     Pico using a cheap micro-USB OTG adapter cable.
//
// ARDUINO IDE SETTINGS (Earle Philhower arduino-pico Core):
//   - Tools -> Board     : Raspberry Pi Pico
//   - Tools -> CPU Speed : 120 MHz or 240 MHz
//                          (MUST be a multiple of 12 MHz for PIO-USB Host!)
//   - Tools -> USB Stack : Adafruit TinyUSB Host (native)
//   - Required Libraries : Pico-PIO-USB, Adafruit TinyUSB Library
//
// SEGA GENESIS ROM SETUP:
//   - Mode + Start -> PAGE 2 -> PORT 2 MODE : MIDI LOCKED
//
// POWER & CURRENT LIMITS:
//   - Connect Genesis DE-9 Pin 5 (+5V) -> Pico VBUS (Pin 40) and DE-9 Pin 8 -> GND.
//   - Add a 1N5817 Schottky diode inline from DE-9 Pin 5 -> VBUS if you want
//     to prevent back-feeding +5V into the Genesis when programming via PC.
//   - Genesis Port 2 safely supplies ~100-150 mA. Compact bus-powered USB mini-
//     keyboards work directly; high-draw backlit controllers or MIDI guitar
//     processors should use their own external power supply/batteries.
//
// CRITICAL 3.3V vs. 5V LEVEL-SHIFTING WARNING:
//   - Genesis DE-9 Pin 7 (TH) outputs 5V TTL. Step it down before GP7:
//       Genesis DE-9 Pin 7 (TH) ---[ 1.8k ohm ]---+---> Pico GP7 (PIN_TH)
//                                                 |
//                                            [ 3.3k ohm ]
//                                                 |
//                                                GND
//
// SEGA GENESIS PORT 2 (DE-9 FEMALE) WIRING:
//   - DE-9 Pin 1 (Up / D0)    -> GP2 (Pin 4)
//   - DE-9 Pin 2 (Down / D1)  -> GP3 (Pin 5)
//   - DE-9 Pin 3 (Left / D2)  -> GP4 (Pin 6)
//   - DE-9 Pin 4 (Right / D3) -> GP5 (Pin 7)
//   - DE-9 Pin 5 (+5V VCC)    -> VBUS (Pin 40) (via optional 1N5817 diode)
//   - DE-9 Pin 6 (TL / B)     -> GP6 (Pin 9)
//   - DE-9 Pin 7 (TH / Clock) -> GP7 (Pin 10) VIA 1.8k / 3.3k VOLTAGE DIVIDER!
//   - DE-9 Pin 8 (Ground)     -> GND (Pin 38)
//   - DE-9 Pin 9 (TR / Ready) -> GP8 (Pin 11)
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
  sio_hw->gpio_clr = (0x0F << 2);
  sio_hw->gpio_set = ((uint32_t)(nib & 0x0F) << 2);
}

void tuh_midi_mount_cb(uint8_t idx, const tuh_midi_mount_cb_t* mount_cb_data) {
  (void)idx;
  (void)mount_cb_data;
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
        pushByte(packet[1]);
        pushByte(packet[2]);
        pushByte(packet[3]);
      } else if (cin == 0x0C || cin == 0x0D) {
        pushByte(packet[1]);
        pushByte(packet[2]);
      }
    }
  }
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

  USBHost.begin(0); // Start Native RP2040 USB Host on micro-USB port
}

void loop() {
  USBHost.task();

  if (head != tail) {
    uint8_t b = fifo[tail];
    tail = (tail + 1) & 63;

    uint8_t hiNib = (b >> 4) & 0x0F;
    uint8_t loNib = b & 0x0F;

    while (!(sio_hw->gpio_in & (1u << PIN_TH))) {}  // Wait for Genesis TH=1
    writeNibbleFast(hiNib);
    sio_hw->gpio_clr = (1u << PIN_TR);              // PIN_TR (GP8) = LOW (byte ready)

    noInterrupts();
    while (sio_hw->gpio_in & (1u << PIN_TH)) {}     // Wait for Genesis TH=0
    writeNibbleFast(loNib);                         // Present LOW nibble in 1 cycle
    while (!(sio_hw->gpio_in & (1u << PIN_TH))) {}  // Wait for Genesis TH=1
    sio_hw->gpio_set = (1u << PIN_TR);              // PIN_TR (GP8) = HIGH (idle)
    interrupts();
  }
}
