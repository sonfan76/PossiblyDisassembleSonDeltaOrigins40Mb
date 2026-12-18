#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

V="${1:-417}"
PY="generate_12_tone_torus-v${V}-cc0.py"
VASM="/opt/BIN/vasmm68k_mot"
STRESS_ZIP="/tmp/stress_tfi_65k.zip"
OUT_BASE="12_tone_torus_v${V}_stress_95k_2kwav"

WOPNS=(
  patches/gmpatches/gm.wopn
  patches/gmpatches/gs-by-papiezak-and-sneakernets.wopn
  patches/gmpatches/Doom32x-fixx.wopn
  patches/gmpatches/gems-fmlib-gmize.wopn
  patches/gmpatches/FMTowns.wopn
  patches/gmpatches/Tomsoft.wopn
  patches/gmpatches/Nineko.wopn
  patches/tfi_patches_clean.zip
)

trap 'rm -f "$STRESS_ZIP" "${OUT_BASE}.asm"' EXIT

python3 -c '
import sys, zipfile
with zipfile.ZipFile(sys.argv[1], "w", compression=zipfile.ZIP_STORED) as zf:
    for i in range(65000):
        b = bytearray(42)
        b[0] = i & 7
        b[1] = (i >> 3) & 7
        b[2 + 3*10 + 0] = 1 + ((i >> 6) & 15)
        b[2 + 3*10 + 2] = 0x10 + ((i >> 10) & 7)
        b[2 + 3*10 + 4] = 0x18 + ((i >> 13) & 7)
        b[2 + 3*10 + 5] = (i >> 16) & 1
        b[2 + 3*10 + 7] = 0x07
        zf.writestr(f"stress_{i:05d}.tfi", b)
' "$STRESS_ZIP"

python3 "$PY" --no-album --ssf2-fm-bank --max-rom-mb 31.94 \
  --use-wopn --tfi-patches "${WOPNS[@]}" "$STRESS_ZIP" \
  --max-tfi-patches 100000 \
  --pcm-waves AKWF.zip --max-pcm-waves 2048 \
  --genesis-asm "${OUT_BASE}.asm"

"$VASM" -Fbin -o "${OUT_BASE}.bin" "${OUT_BASE}.asm"
python3 verify_rom.py "${OUT_BASE}.bin"
ls -lh "${OUT_BASE}.bin"
