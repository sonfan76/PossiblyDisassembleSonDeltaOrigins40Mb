#!/usr/bin/env python3
import argparse
import re
import subprocess

NOTES = {"C":0,"C#":1,"Db":1,"D":2,"D#":3,"Eb":3,"E":4,"F":5,"F#":6,"Gb":6,"G":7,"G#":8,"Ab":8,"A":9,"A#":10,"Bb":10,"B":11}

def find_ram():
    pid = subprocess.check_output(["pgrep", "-n", "blastem"]).decode().strip()
    mem = open(f"/proc/{pid}/mem", "r+b", buffering=0)
    with open(f"/proc/{pid}/maps", encoding="utf-8") as f:
        for line in f:
            if "rw-p" not in line:
                continue
            a, b = [int(x, 16) for x in line.split()[0].split("-")]
            if (b - a) < 0x10000 or (b - a) > 0x4000000:
                continue
            try:
                mem.seek(a)
                buf = mem.read(b - a)
            except OSError:
                continue
            for sig in (b"\x3C\x5A", b"\x5A\x3C"):
                pos = 0
                while True:
                    idx = buf.find(sig, pos)
                    if idx < 0:
                        break
                    pos = idx + 2
                    if idx >= 0x0154 and idx + 0x30 <= len(buf):
                        base = idx - 0x0154
                        if buf[base + 0x015E : base + 0x0160] == b"\xFF\xFF" and buf[base + 0x0174 : base + 0x017E] == b"\xFF" * 10:
                            return mem, a + base
    raise RuntimeError("68k Work RAM not found in BlastEm")

def push(mem, base, data):
    mem.seek(base + 0x0160)
    head = int.from_bytes(mem.read(2), "little")
    for b in data:
        mem.seek(base + 0x0164 + ((head & 15) ^ 1))
        mem.write(bytes([b & 0xFF]))
        head = (head + 1) & 15
    mem.seek(base + 0x0160)
    mem.write(head.to_bytes(2, "little"))

def main():
    parser = argparse.ArgumentParser(description="ALSA MIDI to BlastEm 68k Work RAM bridge")
    parser.add_argument(
        "-v", "--verbose", "--midipeek",
        dest="midipeek",
        action="store_true",
        help="Print incoming ALSA MIDI events to stdout",
    )
    args = parser.parse_args()

    mem, base = find_ram()
    print(f"Connected to BlastEm 68k Work RAM @ 0x{base:X}")
    proc = subprocess.Popen(["aseqdump"], stdout=subprocess.PIPE, text=True)
    for line in proc.stdout:
        if "Clock" in line or "Active Sensing" in line:
            continue
        if args.midipeek:
            print(line, end="", flush=True)
        m = re.search(r"Note (on|off)\s+(\d+),\s*note\s+(\d+|[A-G][#b]?-?\d+)(?:,\s*velocity\s+(\d+))?", line)
        if m:
            kind, ch, tok, vel = m.group(1), int(m.group(2)) & 15, m.group(3), int(m.group(4) or 0)
            note = int(tok) if tok.isdigit() else NOTES[re.match(r"[A-G][#b]?", tok).group(0)] + (int(re.search(r"-?\d+", tok).group(0)) + 1) * 12
            push(mem, base, [(0x90 if (kind == "on" and vel > 0) else 0x80) | ch, note, vel])
            continue
        m = re.search(r"Control change\s+(\d+),\s*controller\s+(\d+),\s*value\s+(-?\d+)", line)
        if m:
            ch, cc, val = int(m.group(1)) & 15, int(m.group(2)) & 127, max(0, min(127, int(m.group(3))))
            push(mem, base, [0xB0 | ch, cc, val])
            continue
        m = re.search(r"Program change\s+(\d+),\s*program\s+(\d+)", line)
        if m:
            ch = int(m.group(1)) & 15
            push(mem, base, [0xC0 | ch, int(m.group(2)) & 127])
            continue
        m = re.search(r"Pitch bend\s+(\d+),\s*value\s+(-?\d+)", line)
        if m:
            ch = int(m.group(1)) & 15
            bend = max(-8192, min(8191, int(m.group(2))))
            push(mem, base, [0xE0 | ch, 0, max(0, min(127, (bend + 8192) >> 7))])

if __name__ == "__main__":
    main()
