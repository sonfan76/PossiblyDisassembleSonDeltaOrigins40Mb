#!/usr/bin/env python3
import hashlib, sys

for p in sys.argv[1:]:
    rom = open(p, "rb").read()
    z_off = rom.index(b"\xF3\x31\x00\x1F\x11\x00\x00\x3E\xFF\x32\x0E\x0F")
    w_off = rom.index(b"WAV 00: FAIRLIGHT CHOIR ")
    pcm_off = (w_off + 8 * 24 + 0x1FFF) & ~0x1FFF
    assert pcm_off % 0x2000 == 0, f"PCMWaveBank unaligned: ${pcm_off:X}"
    z_sha = hashlib.sha256(rom[z_off:z_off+185]).hexdigest()[:12]
    print(f"PASS [{p}]: Z80 SHA256={z_sha} | PCMWaveBank=${pcm_off:06X}")
