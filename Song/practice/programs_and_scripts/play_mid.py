#!/usr/bin/env python3
import struct, sys, time
from alsa_to_blastem3 import find_ram, push

def read_vlq(buf: bytes, i: int):
    v = 0
    while True:
        b = buf[i]; i += 1
        v = (v << 7) | (b & 0x7F)
        if not (b & 0x80):
            return v, i

def parse_mid(path: str):
    d = open(path, "rb").read()
    _, ntrks, tpqn = struct.unpack(">HHH", d[8:14])
    pos = 8 + struct.unpack(">I", d[4:8])[0]
    evs = []
    for _ in range(ntrks):
        tlen = struct.unpack(">I", d[pos+4:pos+8])[0]
        i, end, tick, run = pos + 8, pos + 8 + tlen, 0, 0
        while i < end:
            dt, i = read_vlq(d, i); tick += dt
            st = d[i]
            if st < 0x80:
                st = run
            else:
                i += 1
                if st < 0xF0:
                    run = st
            if st == 0xFF:
                mt = d[i]; ln, i = read_vlq(d, i + 1)
                if mt == 0x51 and ln == 3:
                    evs.append((tick, 0, "tempo", int.from_bytes(d[i:i+3], "big")))
                i += ln
            elif st in (0xF0, 0xF7):
                ln, i = read_vlq(d, i); i += ln
            else:
                n = 1 if (st & 0xF0) in (0xC0, 0xD0) else 2
                evs.append((tick, 1, "midi", bytes([st]) + d[i:i+n])); i += n
        pos = end
    evs.sort(key=lambda x: (x[0], x[1]))
    return tpqn, evs

def push_safe(mem, base, data):
    while True:
        mem.seek(base + 0x0160)
        head = int.from_bytes(mem.read(2), "little")
        tail = int.from_bytes(mem.read(2), "little")
        if ((head - tail) & 15) + len(data) < 14:
            break
        time.sleep(0.004)
    push(mem, base, data)

def main():
    tpqn, evs = parse_mid(sys.argv[1] if len(sys.argv) > 1 else "korobeiniki_tetris.mid")
    mem, base = find_ram()
    tempo, last_t = 500000, 0
    try:
        for tick, _, kind, payload in evs:
            if tick > last_t:
                time.sleep((tick - last_t) * (tempo / 1_000_000.0) / tpqn)
                last_t = tick
            if kind == "tempo":
                tempo = payload
            else:
                push_safe(mem, base, payload)
    finally:
        for ch in range(16):
            push_safe(mem, base, [0xB0 | ch, 123, 0])

if __name__ == "__main__":
    main()
