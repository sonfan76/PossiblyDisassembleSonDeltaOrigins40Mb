#!/usr/bin/env bash
# Usage: ./run_blastem_midigeneric.sh [optional_rom.bin] [optional_midi_name_filter]

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ -n "$1" ]; then
    ROM="$1"
    [ ! -f "$ROM" ] && [ -f "$HOME/12t/$ROM" ] && ROM="$HOME/12t/$ROM"
else
    ROM=$(ls -t 12_tone_torus*.bin 12t*.bin "$HOME/12t/"12_tone_torus*.bin "$HOME/12t/"12t*.bin 2>/dev/null | head -n 1)
    [ -z "$ROM" ] && ROM="12_tone_torus_v297_cc0.bin"
fi

if [ ! -f "$ROM" ]; then
    echo "ERROR: ROM file '$ROM' not found."
    exit 1
fi

MIDI_FILTER="${2:-}"

BRIDGE="alsa_to_blastem3.py"
[ ! -f "$BRIDGE" ] && [ -f "$SCRIPT_DIR/alsa_to_blastem3.py" ] && BRIDGE="$SCRIPT_DIR/alsa_to_blastem3.py"

echo "Launching $ROM (Audio -> PC Card 0)..."
SDL_AUDIODRIVER=alsa AUDIODEV=plughw:0,0 blastem "$ROM" &
BLASTEM_PID=$!

sleep 1.5
python3 "$BRIDGE" &
BRIDGE_PID=$!
trap 'kill "$BRIDGE_PID" 2>/dev/null' EXIT

sleep 0.8
DEST_PORT=$(aconnect -l | awk '/client [0-9]+: .aseqdump./ {gsub(":", "", $2); print $2":0"; exit}')
if [ -n "$DEST_PORT" ]; then
    aconnect -l | awk -v filt="$MIDI_FILTER" '
        BEGIN { q = sprintf("%c", 39) }
        /^client [0-9]+:/ {
            cid = $2; sub(":", "", cid)
            cname = $0; sub("^client [0-9]+: " q, "", cname); sub(q ".*$", "", cname)
            skip = (cid == 0 || cname == "System" || cname == "Midi Through" || cname ~ /aseqdump/)
            if (filt != "" && tolower(cname) !~ tolower(filt)) skip = 1
            next
        }
        !skip && /^[[:space:]]+[0-9]+ / {
            pid = $1
            print cid ":" pid "|" cname
        }
    ' | while IFS='|' read -r SRC_PORT SRC_NAME; do
        aconnect "$SRC_PORT" "$DEST_PORT" 2>/dev/null && echo "Wired $SRC_NAME ($SRC_PORT) -> $DEST_PORT"
    done
fi

wait "$BLASTEM_PID"
