12-Tone Torus Sega Genesis MIDI Bridge \u2014 Technical Handoff & Pitfalls

This document captures the current state of the DIY Sega Genesis Controller Port 2 MIDI hardware build guide, microcontroller firmware architecture, verified physical pinouts, and critical hardware/software pitfalls discovered during development.

1. Repository & Artifact Map

\u2022 build_midi_adapter_guide.py: Standalone Python 3 + WeasyPrint generator script containing embedded inline SVG schematics (svg_de9, svg_opt_a, svg_opt_b, svg_dual_link, make_full_schematic, svg_smart_hub, svg_howto_assembly, svg_full_breadboard, svg_end_to_end_blueprint, svg_scrap_salvage, svg_deadbug_bunker).
	\u2022 Build command: python3 build_midi_adapter_guide.py (outputs genesis_midi_diy_build_guide.pdf).
	\u2022 Dependency: weasyprint (pip install weasyprint or system python3-weasyprint).
\u2022 genesis_midi_diy_build_guide.pdf: 13-page illustrated hardware manual covering:
	\u2022 Pages 1\u20133: Port 2 DE-9 pinout, Option A (5V Pro Micro), Option B (3.3V Pi Pico), BOM shopping list, v0/v1 vs. v2/v3 firmware comparison, and Dual-Genesis 11-voice + Sega Team Player setup.
	\u2022 Pages 4\u20139: Full schematics for Pi Pico (USB-Only & Combo), Arduino Nano/Uno, PJRC Teensy 2.0, Teensy 4.0/4.1, Dual-Genesis Smart Hub, Arduino Leonardo, and Legacy v0/v1 reference.
	\u2022 Pages 10\u201313: Beginner assembly prep, verified hole-by-hole breadboard blueprint (Cols 1\u201324), e-waste scrap-bin salvage guide, and zero-breadboard "dead-bug" point-to-point blueprint.
\u2022 Firmware Sketches (.ino):
	\u2022 genesis_midi_din_promicro_v2.ino \u2014 5V ATmega32U4 (PORTF 1-cycle nibble writes, 5-Pin DIN MIDI IN).
	\u2022 genesis_midi_pico_combo_v3.ino \u2014 RP2040 (SIO 1-cycle nibble writes, TinyUSB Host + UART1 DIN MIDI merged with 128-byte FIFO running-status expansion).

2. Verified Hardware Pinouts (Do Not Alter)


Sega Genesis Port 2 (Female DE-9 Plug, Looking Into Holes)


DE-9 Pin	Genesis Signal	Role in Adapter	Pro Micro (5V)	Pi Pico (3.3V)
Pin 1
	Up (D0)	Nibble Bit 0 / Bit 4	A3 (PF4)	GP2
Pin 2
	Down (D1)	Nibble Bit 1 / Bit 5	A2 (PF5)	GP3
Pin 3
	Left (D2)	Nibble Bit 2 / Bit 6	A1 (PF6)	GP4
Pin 4
	Right (D3)	Nibble Bit 3 / Bit 7	A0 (PF7)	GP5
Pin 5
	+5V	Console Power Out (100\u2013150 mA max)	VCC (Disconnect for USB!)	`1N5817 >
Pin 6
	TL	Tied LOW (GND / Bit 4)	Pin 6	GP6
Pin 7
	TH	Clock FROM Genesis (5V TTL)	Pin 7	1.8k\u03a9/3.3k\u03a9 Div \u2192 GP7
Pin 8
	GND	Common Ground	GND	GND
Pin 9
	TR	Handshake Ready (0 = Ready)	Pin 8	GP8


6N138 Optocoupler & 180° 5-Pin DIN MIDI Loop

\u2022 5-Pin DIN (Rear Solder Lugs, 1 \u2013 4 \u2013 2 \u2013 5 \u2013 3): Pin 4 (inner lug) \u2192 220\u03a9 resistor \u2192 6N138 Pin 2 (Anode). Pin 5 (inner lug) \u2192 6N138 Pin 3 (Cathode). Pin 2 (center lug) is NC (never connect shield ground on the receiver side).
\u2022 Protection Diode (1N4148): Connected across 6N138 Pin 2 and Pin 3, with the cathode stripe facing Pin 2 (Anode).
\u2022 Output Pull-Up (4.7k\u03a9): Connected between 6N138 Pin 6 (VO) and +5V (or 3.3V on Pico/Teensy 4.x), feeding the microcontroller's hardware UART RX pin (Pin 0 / RX1 on Pro Micro, GP1 / Pin 2 on Pico).
\u2022 Upside-Down ("Dead-Bug") Orientation: When laid flat on its back with the U-notch facing left, the top legs left-to-right are Pins 1, 2, 3, 4 and the bottom legs left-to-right are Pins 8, 7, 6, 5.

3. Critical Hardware & Software Pitfalls

1. 5V Back-Feeding Into PC USB (Blown Regulators / Ports):
	\u2022 Pitfall: Connecting Genesis DE-9 Pin 5 (+5V) to a 5V Pro Micro/Nano while simultaneously plugging the microcontroller into a PC USB port causes the PC's 5V USB rail and the Genesis 7805 regulator to fight each other.
	\u2022 Rule: Always unplug DE-9 Pin 5 (+5V) before flashing firmware over USB, or place a 1N5817 Schottky diode (stripe facing VBUS) in series on Raspberry Pi Pico builds.
2. 3.3V GPIO Damage on Pi Pico & Teensy 4.0/4.1:
	\u2022 Pitfall: Genesis Port 2 TH (Pin 7) outputs 5V TTL. Driving GP7 (Pico) or Pin 5 (Teensy 4.x) directly from DE-9 Pin 7 will damage the 3.3V MCU.
	\u2022 Rule: Always use the 1.8k\u03a9 (series) + 3.3k\u03a9 (to GND) voltage divider on TH (5V × 3.3 / 5.1 = 3.23V), and power 6N138 Pin 8 from the board's 3.3V pin (never 5V).
3. Never Connect Pin 5 (+5V) on Dual-Genesis Crossover Cables:
	\u2022 Pitfall: When linking two Sega Genesis consoles via Port 2 for 11-voice polyphony (MASTER TX \u2192 SLAVE RX), wiring Pin 5 across both consoles ties two separate 7805 voltage regulators together.
	\u2022 Rule: Only connect 3 wires between Console 1 and Console 2: Pin 1 \u2194 Pin 2, Pin 2 \u2194 Pin 1, and Pin 8 (GND) \u2194 Pin 8 (GND)
