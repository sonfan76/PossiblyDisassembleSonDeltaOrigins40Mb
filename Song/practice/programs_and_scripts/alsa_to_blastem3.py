#!/usr/bin/env python3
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

mem, base = find_ram()
print(f"Connected to BlastEm 68k Work RAM @ 0x{base:X}")
proc = subprocess.Popen(["aseqdump"], stdout=subprocess.PIPE, text=True)
for line in proc.stdout:
    if "Clock" in line or "Active Sensing" in line:
        continue
    m = re.search(r"Note (on|off)\s+\d+,\s*note\s+(\d+|[A-G][#b]?-?\d+)(?:,\s*velocity\s+(\d+))?", line)
    if m:
        kind, tok, vel = m.group(1), m.group(2), int(m.group(3) or 0)
        note = int(tok) if tok.isdigit() else NOTES[re.match(r"[A-G][#b]?", tok).group(0)] + (int(re.search(r"-?\d+", tok).group(0)) + 1) * 12
        push(mem, base, [0x90 if (kind == "on" and vel > 0) else 0x80, note, vel])
    elif "Control change" in line:
        n = [int(x) for x in re.findall(r"\d+", line)]
        if len(n) >= 3: push(mem, base, [0xB0, n[1], n[2]])
    elif "Program change" in line:
        n = [int(x) for x in re.findall(r"\d+", line)]
        if len(n) >= 2: push(mem, base, [0xC0, n[1]])
    elif "Pitch bend" in line:
        n = [int(x) for x in re.findall(r"-?\d+", line)]
        if len(n) >= 2: push(mem, base, [0xE0, 0, max(0, min(127, (n[1] + 8192) >> 7))])
