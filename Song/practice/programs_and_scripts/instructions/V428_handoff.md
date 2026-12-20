# Engineering Handoff: `v428` \u2014 Genesis 2 (Slave Full ROM) Port 1 MIDI Relay

## 1. Overview & Purpose
`v428` (`generate_12_tone_torus-v428-cc0.py`) adds an additive dual-console topology requiring **zero hardware or microcontroller firmware modifications**:
* **Genesis 1 (Master) Port 1 (`$A10003`):** Sega Team Player multitap with **Pad 1 (Sub-Port 1A)** and **Pad 2 (Sub-Port 1B)**.
* **Genesis 1 Port 2 (`$A10005`) \(\leftrightarrow\) Genesis 2 Port 2 (`$A10005`):** Existing 3-wire DE-9 crossover cable (`G1 Pin 1` \(\leftrightarrow\) `G2 Pin 2`, `G2 Pin 1` \(\leftrightarrow\) `G1 Pin 2`, `Pin 8 GND` \(\leftrightarrow\) `Pin 8 GND`; do **not** connect `Pin 5 +5V`).
* **Genesis 2 (Slave, running full ROM) Port 1 (`$A10003`):** Unmodified Sega Port 2 MIDI adapter (connected via a mechanical DB9 2-way A/B switch box or hot-swapped after setting `LINK ROLE : SLAVE (RX)`).

All existing modes (`OFF (SOLO)`, Port 2 MIDI, Smart Hub `12B`, BlastEm ALSA/IPC dual-Genesis, `EXP PORT LINK`, `v413` PDF/Book generator, Z80 DAC, Scale Detector, FM/WAV Synth Editors, and `16-bit` / `32-bit` / `FEVERDREAM` ROM builds) remain completely intact.

---

## 2. Work RAM Allocation (`$FFAD5C..$FFAD71`, 22 Bytes)
Placed immediately after `RAM_DETECT_RING` (`$FFAD54..$FFAD5B`) with zero overlap:

| Symbol | Address | Size | Purpose |
| :--- | :--- | :--- | :--- |
| `RAM_P1_MIDI_ON` | `$FFAD5C` | Word | `1` once Genesis 2 Port 1 locks onto MIDI adapter, `0` otherwise |
| `RAM_P1_HANDSHK` | `$FFAD5E` | Word | 3-frame `0xFF / 0x00` handshake pulse counter on Genesis 2 Port 1 |
| `RAM_SLV_P1_LEN` | `$FFAD60` | Word | Number of queued MIDI bytes (`0..16`) buffered from Gen 2 Port 1 |
| `RAM_SLV_P1_BUF` | `$FFAD62..$FFAD71` | 16 Bytes | Staging buffer on Slave TX; reused on Master as RX burst buffer |

---

## 3. Signal Flow & Protocol (`GEN2-_SLAVE_W_FULL_ROM_-P1-MIDI`)
1. **Detection & Nibble Read (`PollSlavePort1MIDI` in `ReadJoypad`):**
   * Runs **only** when `RAM_LINK_ROLE == 3` (`SLAVE (RX)`).
   * Watches for the 3-frame alternating `$00FF/$000F` \(\rightarrow\) `$0000/$0000` \(\rightarrow\) `$00FF/$000F` signature on Genesis 2 Port 1 and sets `RAM_P1_MIDI_ON = 1`.
   * Once locked, `.ReadStdPort1` jumps straight to `PollSlavePort1MIDI` (bypassing the 4-cycle Sega gamepad `TH` toggles so the adapter's nibble state machine stays synced), clocking up to 16 `TH`/`TR` nibble pairs into `RAM_SLV_P1_BUF`.
   * Receiving `$FF` sentinel clears `RAM_P1_MIDI_ON` back to `0` (clean return to gamepad mode).
2. **Asynchronous Cross-Crystal Handshake (`FlushSlaveP1MidiTX` \(\leftrightarrow\) `PollMasterRevWireRX`):**
   * **Idle State:** Both consoles leave `IO_CTRL2 = #$40` / `IO_DATA2 = #$40` (open pins float High via internal Genesis pull-ups), giving Genesis 1 a 1-instruction (`0 µs`) exit when idle.
   * **Request (`MIDI_REQ = 0`):** When `RAM_SLV_P1_LEN > 0`, Genesis 2 pulls `G2 Pin 1` Low (`#$00`) and holds it across VBlanks (pausing `PollPort2SerialRX`) until Master answers.
   * **Acknowledge (`CTS ACK`):** When Genesis 1 enters `PollMasterRevWireRX` (inside `ReadPort2AutoMIDI`) and sees `G1 Pin 2 == 0`, it pulls `G1 Pin 1` Low (`#$00`) and waits up to `d2 = 15000` (`~19.5 ms`, >1 full 60/50 Hz frame) for Genesis 2's next VBlank.
   * **Burst Transfer (4800 Baud):** Genesis 2 sees `CTS Low`, raises `Pin 1` High (`~105 µs` UART idle setup), and shifts all `1..16` buffered bytes at 4800 baud (`ori.w #$0700,sr` IRQ-masked) up `G2 Pin 1` \(\rightarrow\) `G1 Pin 2`.
   * **Burst Dispatch:** Genesis 1 samples the entire back-to-back burst into `RAM_SLV_P1_BUF` **before** calling `ProcessMIDIByte` (preventing `DrawScreen` / `YMWrite0` delays from dropping bytes 2 and 3 of multi-byte Note-On packets), then overflows Voices 6\u201311 back down to Genesis 2 as usual.

---

## 4. Hardware Setup & Boot Sequence
1. **Genesis 1 (Master):**
   * Plug Sega Team Player into **Port 1** (Pad 1 in `1A`, Pad 2 in `1B`).
   * Plug 3-wire crossover cable into **Port 2**.
   * Open Settings Page 3 (`Mode + Start`) and set **`LINK ROLE : MASTER (TX)`** (or **`MASTER UNISON`**).
2. **Genesis 2 (Slave):**
   * Plug other end of the 3-wire crossover cable into **Port 2**.
   * With a controller in **Port 1** (or DB9 A/B switch box set to Controller), open Settings Page 3 and set **`LINK ROLE : SLAVE (RX)`**, then close the menu.
   * Flip the DB9 A/B switch box to the MIDI adapter (or hot-swap the MIDI adapter into **Port 1**).

---

## 5. Build & Verification Commands (Devuan Linux)
```bash
python3 generate_12_tone_torus-v428-cc0.py --no-album --genesis-asm 12_tone_torus_v428.asm
/opt/BIN/vasmm68k_mot -Fbin -o 12_tone_torus_v428.bin 12_tone_torus_v428.asm
python3 verify_rom.py 12_tone_torus_v428.bin
```

## 6. Invariants & Guardrails for Future Edits
* **Comment Prefix & Tag:** All lines belonging to this subsystem use `; GEN2-_SLAVE_W_FULL_ROM_-P1-MIDI:` and `; [GEN2-_SLAVE_W_FULL_ROM_-P1-MIDI-v425]` / `-v426` / `-v427` / `-v428`.
* **Solo Parity:** Never remove the `cmpi.w #3,RAM_LINK_ROLE` / `tst.w RAM_LINK_ROLE` fast exits; `LINK ROLE = OFF (SOLO)` must remain zero-overhead.
* **Upstream Invariants:** `v413` PDF/Book generator, `Z80DriverBin` (`$0000..$00B8`), `PCMWaveBank` (`$002000` alignment), and `DetScaleLUT` remain untouched.
