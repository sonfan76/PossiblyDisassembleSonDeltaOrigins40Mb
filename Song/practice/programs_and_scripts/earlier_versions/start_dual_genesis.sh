#!/usr/bin/env bash

# ;=============================================================================
# ; Dual-Genesis Studio Launcher & ALSA MIDI Bridge (CC0 1.0 Public Domain)
# ; Usage: ./start_dual_genesis.sh [optional_rom.bin]
# ;-----------------------------------------------------------------------------
# ; 1. WINDOW ROLES (Settings -> Mode + Start -> Page 3 -> LINK ROLE):
# ;    - Window 1 (opens first)  -> SLAVE (RX)      [SLAV]
# ;    - Window 2 (opens second) -> MASTER (TX)     [MSTR] (10-11 voice poly)
# ;                              or MASTER UNISON   [UNIS] (dual-synth layer)
# ;    (alsa_to_blastem3.py automatically attaches to the newest BlastEm PID.)
# ;-----------------------------------------------------------------------------
# ; 2. ONE-TIME ROOT SETUP (Devuan / eudev):
# ;    Prevents USB Audio+MIDI synths (Roland JX-03 / Boutique ID 0582) from
# ;    hijacking PulseAudio's output sink and freezing BlastEm's audio loop:
# ;
# ;    echo 'SUBSYSTEM=="sound", KERNEL=="card*", ATTRS{idVendor}=="0582", ENV{PULSE_IGNORE}="1"' \
# ;      | sudo tee /etc/udev/rules.d/99-jx03-midi-only.rules
# ;    sudo udevadm control --reload-rules && sudo udevadm trigger --subsystem-match=sound
# ;-----------------------------------------------------------------------------
# ; 3. REAL HARDWARE DE-9 PORT 2 CABLE (4800 baud 8-N-1, 3-wire crossover):
# ;    Master Pin 1 (TX) -> Slave Pin 2 (RX)
# ;    Master Pin 2 (RX) <- Slave Pin 1 (TX)
# ;    Master Pin 8 (GND) <-> Slave Pin 8 (GND)
# ;=============================================================================

# Usage: ./start_dual_genesis.sh [optional_rom.bin]
#
# SETUP & LINUX NOTES (Devuan / ALSA / PulseAudio):
# 1. WINDOW ORDER: Window 1 launches first -> set to SLAVE (RX) [SLAV].
#    Window 2 launches second -> set to MASTER (TX) [MSTR] or MASTER UNISON [UNIS].
#    (alsa_to_blastem3.py automatically attaches to the newest BlastEm PID.)
# 2. USB SYNTH AUDIO FREEZE FIX (Roland JX-03 / Boutique ID 0582):
#    Synths that expose USB Audio + USB MIDI can cause PulseAudio to switch sinks
#    and stall BlastEm. Keep MIDI-only mode via eudev:
#      echo 'SUBSYSTEM=="sound", KERNEL=="card*", ATTRS{idVendor}=="0582", ENV{PULSE_IGNORE}="1"' \
#        | sudo tee /etc/udev/rules.d/99-jx03-midi-only.rules
#      sudo udevadm control --reload-rules && sudo udevadm trigger --subsystem-match=sound
# 3. REAL HARDWARE DE-9 PORT 2 CABLE (4800 baud 8-N-1):
#    Master Pin 1 (TX) -> Slave Pin 2 (RX) | Master Pin 2 (RX) <- Slave Pin 1 (TX) | Pin 8 GND


SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ -n "$1" ]; then
    ROM="$1"
    [ ! -f "$ROM" ] && [ -f "$HOME/12t/$ROM" ] && ROM="$HOME/12t/$ROM"
else
    ROM=$(ls -t 12_tone_torus*.bin 12t*.bin "$HOME/12t/"12_tone_torus*.bin "$HOME/12t/"12t*.bin 2>/dev/null | head -n 1)
    [ -z "$ROM" ] && ROM="12_tone_torus_v327.bin"
fi

if [ ! -f "$ROM" ]; then
    echo "ERROR: ROM file '$ROM' not found."
    exit 1
fi

BRIDGE="alsa_to_blastem3.py"
[ ! -f "$BRIDGE" ] && [ -f "$SCRIPT_DIR/alsa_to_blastem3.py" ] && BRIDGE="$SCRIPT_DIR/alsa_to_blastem3.py"

LINK="dual_blastem_link.py"
[ ! -f "$LINK" ] && [ -f "$SCRIPT_DIR/dual_blastem_link.py" ] && LINK="$SCRIPT_DIR/dual_blastem_link.py"

echo "=================================================================="
echo " Launching Dual-Genesis Studio ($ROM)"
echo "------------------------------------------------------------------"
echo " 1. Launching SLAVE window first..."
blastem "$ROM" &
SLAVE_PID=$!
sleep 1.5

echo " 2. Launching MASTER window second..."
blastem "$ROM" &
MASTER_PID=$!
sleep 1.5

trap 'kill "$LINK_PID" "$BRIDGE_PID" "$MASTER_PID" "$SLAVE_PID" 2>/dev/null' EXIT

echo " 3. Starting ALSA MIDI Bridge -> MASTER (PID $MASTER_PID)..."
python3 "$BRIDGE" &
BRIDGE_PID=$!
sleep 0.8

DEST_PORT=$(aconnect -l | awk '/client [0-9]+: .aseqdump./ {gsub(":", "", $2); print $2":0"; exit}')
if [ -n "$DEST_PORT" ]; then
    BOUTIQ_PORT=$(aconnect -l | awk '/client [0-9]+: .Boutiq./ {gsub(":", "", $2); print $2":0"; exit}')
    VKEYBD_PORT=$(aconnect -l | awk '/client [0-9]+: .Virtual Keyboard./ {gsub(":", "", $2); print $2":0"; exit}')
    [ -n "$BOUTIQ_PORT" ] && aconnect "$BOUTIQ_PORT" "$DEST_PORT" 2>/dev/null && echo "    Wired JX-03 ($BOUTIQ_PORT) -> $DEST_PORT"
    [ -n "$VKEYBD_PORT" ] && aconnect "$VKEYBD_PORT" "$DEST_PORT" 2>/dev/null && echo "    Wired vkeybd ($VKEYBD_PORT) -> $DEST_PORT"
fi

echo " 4. Linking SLAVE ($SLAVE_PID) <-> MASTER ($MASTER_PID)..."
echo "------------------------------------------------------------------"
echo " IN BLASTEm (Mode + Start -> Page 3 -> LINK ROLE):"
echo "   * 1st window (opened first)  -> set to SLAVE (RX)"
echo "   * 2nd window (opened second) -> set to MASTER (TX)"
echo " Press Ctrl+C here to close everything cleanly."
echo "=================================================================="

python3 "$LINK" &
LINK_PID=$!

wait "$MASTER_PID" "$SLAVE_PID"
