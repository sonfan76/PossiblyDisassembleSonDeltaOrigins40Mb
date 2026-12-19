#!/usr/bin/env bash
set -euo pipefail

V="${1:-420}"
ROM="/12_tone_torus_v${V}_feverdream_5gb.bin"
XAUTH="${XAUTHORITY:-$(find /home -maxdepth 2 -name .Xauthority 2>/dev/null | head -n 1)}"

DISPLAY="${DISPLAY:-:0}" XAUTHORITY="${XAUTH}" blastem "${ROM}"
