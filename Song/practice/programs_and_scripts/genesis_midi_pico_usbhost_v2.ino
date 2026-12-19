// genesis_midi_pico_usbhost_v2.ino
// Standalone USB MIDI Host -> Sega Genesis Port 2 Bridge (No PC Required!)
// Target: Raspberry Pi Pico (RP2040)
// Arduino IDE Settings:
//   - Board: Raspberry Pi Pico
//   - CPU Speed: 120 MHz or 240 MHz (MUST be a multiple of 12 MHz for PIO-USB!)
//   - USB Stack: Adafruit TinyUSB Host (native)
//
// WARNING: Add a 1.8k/3.3k voltage divider on PIN_TH (GP7) to step 5V Genesis TH -> 3.3V!

#include <pio_usb.h>
#include <Adafruit_TinyUSB.h>

// Genesis Port 2 DE-9 Pin Mapping (Contiguous GP2..GP5 for 1-cycle SIO nibble writes)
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

// Updates GP2..GP5 in a single RP2040 SIO cycle
inline void writeNibbleFast(uint8_t nib) {
  sio_hw->gpio_clr = (0x0F << 2);
  sio_hw->gpio_set = ((uint32_t)(nib & 0x0F) << 2);
}

// Called automatically when a USB MIDI keyboard or guitar is plugged into the OTG port
void tuh_midi_mount_cb(uint8_t idx, const tuh_midi_mount_cb_t* mount_cb_data) {
  (void)idx;
  (void)mount_cb_data;
}

void tuh_midi_umount_cb(uint8_t idx) {
  (void)idx;
}

// Receives raw USB MIDI packets directly from your plugged-in USB keyboard or guitar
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

  // Start Native RP2040 USB Host on the Pico's built-in micro-USB port
  USBHost.begin(0);
}

void loop() {
  // 1. Poll USB Host stack for incoming MIDI packets from your keyboard/guitar
  USBHost.task();

  // 2. Serve next MIDI byte to Genesis ReadPort2AutoMIDI (.PollPort2Nibbles)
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
