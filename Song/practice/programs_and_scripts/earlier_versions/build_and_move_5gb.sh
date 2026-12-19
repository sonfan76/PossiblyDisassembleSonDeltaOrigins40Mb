#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

V="${1:-420}"
OUT="12_tone_torus_v${V}_feverdream_5gb"

python3 "generate_12_tone_torus-v${V}-cc0.py" --no-album --ssf2-fm-bank --xte-experimental \
  --feverdream-5gb-to-2tb-sidecar --max-rom-mb 5119.94 --pad-to-max-rom \
  --use-wopn --tfi-patches patches/gmpatches/gm.wopn \
                patches/gmpatches/gs-by-papiezak-and-sneakernets.wopn \
                patches/gmpatches/Doom32x-fixx.wopn \
                patches/gmpatches/gems-fmlib-gmize.wopn \
                patches/gmpatches/FMTowns.wopn \
                patches/gmpatches/Tomsoft.wopn \
                patches/gmpatches/Nineko.wopn \
                patches/tfi_patches_clean.zip \
  --pcm-waves AKWF.zip --max-pcm-waves 28000 \
  --genesis-asm "${OUT}.asm"

/opt/BIN/vasmm68k_mot -Fbin -o "${OUT}.bin" "${OUT}.asm"
python3 verify_rom.py "${OUT}.bin"

cat "${OUT}.feverdream.bin" >> "${OUT}.bin"
rm -f "${OUT}.feverdream.bin" "${OUT}.asm"

ACTUAL_SZ=$(stat -c%s "${OUT}.bin")
[ "${ACTUAL_SZ}" -eq 5368184832 ] || { echo "Size mismatch: ${ACTUAL_SZ}"; exit 1; }

mv -f "${OUT}.bin" "/${OUT}.bin"
chmod 777 "/${OUT}.bin"
ls -lh "/${OUT}.bin"
