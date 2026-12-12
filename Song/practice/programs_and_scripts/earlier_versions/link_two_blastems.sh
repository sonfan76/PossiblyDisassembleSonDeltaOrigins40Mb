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
            for ln in open(f"/proc/{pid}/maps"):
                if "rw-p" not in ln:
                    continue
                a, b = [int(x, 16) for x in ln.split()[0].split("-")]
                if not (0x10000 <= (b - a) <= 0x4000000):
                    continue
                mem.seek(a)
                buf = mem.read(b - a)
                for sig in (b"\x3C\x5A", b"\x5A\x3C"):
                    i = buf.find(sig)
                    if i >= 0x154 and buf[i - 0x154 + 0x222 : i - 0x154 + 0x224] in (b"LN", b"NL"):
                        out.append((int(pid), mem, a + i - 0x154))
                        break
                if out and out[-1][0] == int(pid):
                    break
        except Exception:
            pass
    return out

def main():
    insts = get_rams()
    if len(insts) < 2:
        raise SystemExit(f"Found {len(insts)} BlastEm instance(s); need 2.")
    (p1, m1, b1), (p2, m2, b2) = insts[0], insts[1]
    print(f"Linked BlastEm PID {p1} <-> PID {p2} (Ctrl+C to stop)")
    while True:
        for (ms, bs), (md, bd) in (((m1, b1), (m2, b2)), ((m2, b2), (m1, b1))):
            ms.seek(bs + 0x220)
            role, _, hd, tl = struct.unpack("<HHHH", ms.read(8))
            if role == 1 and hd != tl:
                ms.seek(bs + 0x228)
                tx = ms.read(16)
                md.seek(bd + 0x23A)
                rxh, _ = struct.unpack("<HH", md.read(4))
                while tl != hd:
                    md.seek(bd + 0x23E + ((rxh & 15) ^ 1))
                    md.write(bytes([tx[(tl & 15) ^ 1]]))
                    rxh = (rxh + 1) & 15
                    tl = (tl + 1) & 15
                ms.seek(bs + 0x226)
                ms.write(struct.pack("<H", tl))
                md.seek(bd + 0x23A)
                md.write(struct.pack("<H", rxh))
        time.sleep(0.002)

if __name__ == "__main__":
    main()
