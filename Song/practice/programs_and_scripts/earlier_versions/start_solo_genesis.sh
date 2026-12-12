#!/usr/bin/env bash
# ;=============================================================================
# ; Solo-Genesis Studio Launcher & ALSA MIDI Bridge (CC0 1.0 Public Domain)
# ; Usage: ./start_solo_genesis.sh [optional_rom.bin]
# ;-----------------------------------------------------------------------------
# ; 1. ONE-TIME ROOT SETUP (Devuan / eudev):
# ;    Prevents USB Audio+MIDI synths (Roland JX-03 / Boutique ID 0582) from
# ;    hijacking PulseAudio's output sink and freezing BlastEm's audio loop:
# ;
# ;    echo 'SUBSYSTEM=="sound", KERNEL=="card*", ATTRS{idVendor}=="0582", ENV{PULSE_IGNORE}="1"' \
# ;      | sudo tee /etc/udev/rules.d/99-jx03-midi-only.rules
# ;    sudo udevadm control --reload-rules && sudo udevadm trigger --subsystem-match=sound
# ;-----------------------------------------------------------------------------
# ; 2. RUNTIME (100% unprivileged user):
# ;    - Auto-selects the newest 12_tone_torus*.bin ROM if none is specified.
# ;    - Launches BlastEm, attaches alsa_to_blastem3.py, and auto-wires JX-03 &
# ;      vkeybd via aconnect. Press Ctrl+C here to close everything cleanly.
# ;=============================================================================

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ -n "$1" ]; then
    ROM="$1"
    [ ! -f "$ROM" ] && [ -f "$HOME/12t/$ROM" ] && ROM="$HOME/12t/$ROM"
else
    ROM=$(ls -t 12_tone_torus*.bin 12t*.bin "$HOME/12t/"12_tone_torus*.bin "$HOME/12t/"12t*.bin 2>/dev/null | head -n 1)
    [ -z "$ROM" ] && ROM="12_tone_torus_v328.bin"
fi

if [ ! -f "$ROM" ]; then
    echo "ERROR: ROM file '$ROM' not found."
    exit 1
fi

BRIDGE="alsa_to_blastem3.py"
[ ! -f "$BRIDGE" ] && [ -f "$SCRIPT_DIR/alsa_to_blastem3.py" ] && BRIDGE="$SCRIPT_DIR/alsa_to_blastem3.py"

echo "=================================================================="
echo " Launching Solo-Genesis Studio ($ROM)"
echo "------------------------------------------------------------------"
blastem "$ROM" &
EMU_PID=$!
sleep 1.5

trap 'kill "$BRIDGE_PID" "$EMU_PID" 2>/dev/null' EXIT

python3 "$BRIDGE" &
BRIDGE_PID=$!
sleep 0.8

DEST_PORT=$(aconnect -l | awk '/client [0-9]+: .aseqdump./ {gsub(":", "", $2); print $2":0"; exit}')
if [ -n "$DEST_PORT" ]; then
    BOUTIQ_PORT=$(aconnect -l | awk '/client [0-9]+: .Boutiq./ {gsub(":", "", $2); print $2":0"; exit}')
    VKEYBD_PORT=$(aconnect -l | awk '/client [0-9]+: .Virtual Keyboard./ {gsub(":", "", $2); print $2":0"; exit}')
    [ -n "$BOUTIQ_PORT" ] && aconnect "$BOUTIQ_PORT" "$DEST_PORT" 2>/dev/null && echo " Wired JX-03 ($BOUTIQ_PORT) -> $DEST_PORT"
    [ -n "$VKEYBD_PORT" ] && aconnect "$VKEYBD_PORT" "$DEST_PORT" 2>/dev/null && echo " Wired vkeybd ($VKEYBD_PORT) -> $DEST_PORT"
fi

echo " Press Ctrl+C here to close everything cleanly."
echo "=================================================================="
wait "$EMU_PID"
