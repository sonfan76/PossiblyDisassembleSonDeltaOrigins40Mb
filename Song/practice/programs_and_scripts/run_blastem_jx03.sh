#!/usr/bin/env bash
# Usage: ./run_blastem_jx03.sh [optional_rom.bin]

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ -n "$1" ]; then
    ROM="$1"
    [ ! -f "$ROM" ] && [ -f "$HOME/12t/$ROM" ] && ROM="$HOME/12t/$ROM"
else
    ROM=$(ls -t 12_tone_torus*.bin 12t*.bin "$HOME/12t/"12_tone_torus*.bin "$HOME/12t/"12t*.bin 2>/dev/null | head -n 1)
    [ -z "$ROM" ] && ROM="12_tone_torus_v291_cc0.bin"
fi

if [ ! -f "$ROM" ]; then
    echo "ERROR: ROM file '$ROM' not found."
    exit 1
fi

if ! aplay -l | grep -q "Boutiq"; then
    echo "ERROR: Roland JX-03 ('Boutiq') not detected. Power it on first!"
    exit 1
fi

BRIDGE="alsa_to_blastem3.py"
[ ! -f "$BRIDGE" ] && [ -f "$SCRIPT_DIR/alsa_to_blastem3.py" ] && BRIDGE="$SCRIPT_DIR/alsa_to_blastem3.py"

echo "Launching $ROM (Audio -> JX-03 Card 1)..."
SDL_AUDIODRIVER=alsa AUDIODEV=plughw:1,0 blastem "$ROM" &
BLASTEM_PID=$!

sleep 1.5
python3 "$BRIDGE" &
BRIDGE_PID=$!

sleep 0.8
DEST_PORT=$(aconnect -l | awk '/client [0-9]+: .aseqdump./ {gsub(":", "", $2); print $2":0"; exit}')
if [ -n "$DEST_PORT" ]; then
    BOUTIQ_PORT=$(aconnect -l | awk '/client [0-9]+: .Boutiq./ {gsub(":", "", $2); print $2":0"; exit}')
    VKEYBD_PORT=$(aconnect -l | awk '/client [0-9]+: .Virtual Keyboard./ {gsub(":", "", $2); print $2":0"; exit}')
    [ -n "$BOUTIQ_PORT" ] && aconnect "$BOUTIQ_PORT" "$DEST_PORT" 2>/dev/null && echo "Wired JX-03 ($BOUTIQ_PORT) -> $DEST_PORT"
    [ -n "$VKEYBD_PORT" ] && aconnect "$VKEYBD_PORT" "$DEST_PORT" 2>/dev/null && echo "Wired vkeybd ($VKEYBD_PORT) -> $DEST_PORT"
fi

wait "$BLASTEM_PID"
kill "$BRIDGE_PID" 2>/dev/null
