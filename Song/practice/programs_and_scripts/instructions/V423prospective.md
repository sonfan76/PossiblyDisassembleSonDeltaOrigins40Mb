Architecture Specification: Sega Team Player Sub-Port 1C MIDI Multiplexing (Freeing Port 2 for 11-Voice Dual-Genesis Link)

Target Generator: generate_12_tone_torus-v25-cc0.py (export_genesis_asm)
Target ROM Version: v423+ (extends ReadPort1TeamPlayer introduced in v334)
Goal: Allow simultaneous 2x 6-Button Controllers (Sub-Ports 1A & 1B) + Hardware MIDI Nibble Input (Sub-Port 1C) on Controller Port 1 ($A10003) via a Sega Team Player multitap, leaving Controller Port 2 ($A10005) 100% free for the 3-wire 4800-baud Dual-Genesis 11-voice crossover cable (MASTER TX / MASTER UNISON -> SLAVE RX).

1. Current State in generate_12_tone_torus-v25-cc0.py

Currently, ReadJoypad calls ReadPort1TeamPlayer, which clocks out:
1. Signature nibbles 0\u20131 ($03, $0F) and header nibbles 2\u20137 ($00, $00, 1A type, 1B type, 1C type, 1D type).
2. Sub-Port 1A (2 or 3 nibbles -> RAM_PAD_CUR / RAM_PAD1_6CUR).
3. Sub-Port 1B (2 or 3 nibbles -> RAM_PAD2_CUR / RAM_PAD2_6CUR).
4. Immediately resets IO_DATA1 = #$60 (TH=1, TR=1) and jumps to .Port2AfterTap -> ReadPort2AutoMIDI.
When RAM_LINK_ROLE != 0 (MASTER, MASTER UNISON, or SLAVE), ReadPort2AutoMIDI branches to .DrainAlsaFifoOnly and never polls hardware DE-9 MIDI nibbles because Port 2 is owned by SendPort2SerialByte / PollPort2SerialRX. Consequently, hardware MIDI + Dual-Genesis 11-voice linking currently requires building the custom 2-plug Dual-Genesis Smart Hub (Guide Diagram 12B).

2. How Sub-Port 1C Hardware Multiplexing Works

The Sega Team Player (MK-1653) is an active state-machine multiplexer clocked by TH (bit 6 of $A10003) and TR (bit 5 of $A10003):
\u2022 After reading Sub-Port 1A (3 nibbles) and Sub-Port 1B (3 nibbles), the Team Player's internal counter advances to Sub-Port 1C.
\u2022 While Sub-Port 1C is selected, the multitap connects Sub-Port 1C's data pins (D0..D3, DE-9 Pins 1\u20134) directly onto Console Port 1 IO_DATA1 bits 3..0.

Hardware Wiring Requirement for Sub-Port 1C (TL Ready Flag)

\u2022 Compatibility Pitfall: Official Sega MK-1653 multitaps pass TR (Pin 9) through on the active sub-port, whereas third-party 4-player taps only pass D0..D3 (Pins 1\u20134) and TL (Pin 6, mapped to bit 4 of IO_DATA1).
\u2022 Zero-Firmware-Change Adapter Mod: On the MIDI adapter's DE-9 plug, jumper Pin 9 (TR Ready, 0=Ready) to Pin 6 (TL) (or drive both Pin 6 and Pin 9 in the .ino sketch). On Port 2, Pin 6 (TL) is tied LOW/unused; on Sub-Port 1C, reading btst #4,IO_DATA1 reads the adapter's TR Ready flag reliably across all Team Player hardware revisions.

3. Exact 68000 ASM Integration Plan (ReadPort1TeamPlayer)


A. Work RAM & Menu Options (Zero Breakage to Existing Addresses)

\u2022 Allocate RAM_TP_1C_MIDI equ $FF0217 (byte) or reuse RAM_PORT1_MODE ($FF0216):
	\u2022 0 = AUTO (TAP) (probes Sub-Port 1C MIDI automatically when Team Player is detected)
	\u2022 1 = STANDARD (no multitap)
	\u2022 2 = TEAM PLAYER (forces Team Player + Sub-Port 1C MIDI)
\u2022 Keep RAM_LINK_ROLE ($FF0220) and RAM_LINK_SRC ($FF021A) completely unchanged.

B. Sub-Port 1C Nibble Drain Loop (Inside ReadPort1TeamPlayer)

Right after .TpReadOnePad finishes reading Sub-Port 1B (before move.b #$60,IO_DATA1 resets the multitap):
1. Advance Team Player Mux to Sub-Port 1C:
	\u2022 Clock one TR toggle (eori.b #$20,IO_DATA1 + nop; nop) so the multitap selects Sub-Port 1C.
2. Check Sub-Port 1C Adapter Ready Flag (bit 4 of IO_DATA1):
	\u2022 Read move.b IO_DATA1,d0.
	\u2022 Test btst #4,d0 (0 = MIDI byte waiting in MCU FIFO, 1 = FIFO empty or no adapter in 1C).
	\u2022 If 1 (empty), branch immediately to .TpFinishIdle (move.b #$60,IO_DATA1, moveq #1,d0, rts) \u2014 costing < 20 CPU cycles when idle.
3. Drain Up to 16 Bytes per VBlank (High Nibble -> Low Nibble):
	\u2022 If bit 4 == 0, d0 & $0F is the High Nibble (bits 7..4). Save in d3 (lsl.w #4,d3).
	\u2022 Clock TR (eori.b #$20,IO_DATA1, nop; nop) to latch the Low Nibble (bits 3..0) from the MCU (genesis_midi_din_promicro_v2.ino / genesis_midi_pico_combo_v3.ino).
	\u2022 Reassemble or.w d1,d3 -> move.w d3,d0 -> jsr ProcessMIDIByte (save/restore d4-d7 around ProcessMIDIByte).
	\u2022 Repeat up to d7 = 15 (16 bytes max per VBlank) while btst #4,IO_DATA1 == 0.
4. Reset Multitap State Machine:
	\u2022 Write move.b #$60,IO_DATA1 (TH=1, TR=1) to return the Team Player to idle before exiting ReadPort1TeamPlayer.

4. Critical Invariants & Pitfalls for Future AI / Developers

1. Preserve .Port2AfterTap Behavior:
	\u2022 When ReadPort1TeamPlayer returns d0 = 1, ReadJoypad branches to .Port2AfterTap -> ReadPort2AutoMIDI. Because RAM_LINK_ROLE is 1 (MASTER TX) or 2 (MASTER UNISON), ReadPort2AutoMIDI automatically takes .DrainAlsaFifoOnly and does not touch IO_DATA2.
2. Do Not Alter SendPort2SerialByte / PollPort2SerialRX Timing:
	\u2022 Port 2 serial TX/RX uses cycle-counted dbf loops (#158 / #156 @ 7.67 MHz = 4800 baud) with ori.w #$0700,sr IRQ masking. Keep Sub-Port 1C polling strictly inside VBlank (ReadJoypad) before StepSoundEngines runs ForwardNoteOnToSlave / SendPort2SerialByte.
3. Register Preservation Around ProcessMIDIByte:
	\u2022 ProcessMIDIByte clobbers d0-d7 and a0-a3. Any loop inside
