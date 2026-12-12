#!/usr/bin/env python3
import os
import struct
import time

def get_rams():
    out = []
    for pid in sorted(os.listdir("/proc")):
        if not pid.isdigit():
            continue
        try:
            if b"blastem" not in open(f"/proc/{pid}/cmdline", "rb").read().lower():
                continue
            mem = open(f"/proc/{pid}/mem", "r+b", buffering=0)
            maps = open(f"/proc/{pid}/maps", encoding="utf-8").readlines()
        except Exception:
            continue
        for ln in maps:
            if "rw-p" not in ln:
                continue
            a, b = [int(x, 16) for x in ln.split()[0].split("-")]
            if (b - a) < 0x10000 or (b - a) > 0x20000000:
                continue
            try:
                mem.seek(a)
                buf = mem.read(b - a)
            except OSError:
                continue
            for sig in (b"\x3C\x5A", b"\x5A\x3C"):
                pos = 0
                while True:
                    i = buf.find(sig, pos)
                    if i < 0:
                        break
                    pos = i + 2
                    base = i - 0x0154
                    if base >= 0 and base + 0x02C0 <= len(buf):
                        if buf[base + 0x0222 : base + 0x0224] in (b"LN", b"NL"):
                            out.append((int(pid), mem, a + base))
                            break
                if out and out[-1][0] == int(pid):
                    break
            if out and out[-1][0] == int(pid):
                break
    return out

def main():
    insts = get_rams()
    if len(insts) < 2:
        raise SystemExit(f"Found {len(insts)} BlastEm instance(s); need 2.")
    (p1, m1, b1), (p2, m2, b2) = insts[0], insts[1]
    print(f"Linked BlastEm PID {p1} <-> PID {p2} (Ctrl+C to stop)")
    while True:
        for (ms, bs), (md, bd) in (((m1, b1), (m2, b2)), ((m2, b2), (m1, b1))):
            ms.seek(bs + 0x0220)
            role, _, hd, tl = struct.unpack("<HHHH", ms.read(8))
            if role in (1, 2) and hd != tl:
                ms.seek(bs + 0x0228)
                tx = ms.read(64)
                md.seek(bd + 0x026A)
                rxh, _ = struct.unpack("<HH", md.read(4))
                while tl != hd:
                    md.seek(bd + 0x026E + ((rxh & 63) ^ 1))
                    md.write(bytes([tx[(tl & 63) ^ 1]]))
                    rxh = (rxh + 1) & 63
                    tl = (tl + 1) & 63
                ms.seek(bs + 0x0226)
                ms.write(struct.pack("<H", tl))
                md.seek(bd + 0x026A)
                md.write(struct.pack("<H", rxh))
        time.sleep(0.002)

if __name__ == "__main__":
    main()
