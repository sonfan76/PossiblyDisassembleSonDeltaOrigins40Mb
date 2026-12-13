#!/usr/bin/env python3
import argparse
import glob
import os
import re
import signal
import struct
import subprocess
import threading
import time

def find_newest_rom(pattern="12_tone_torus*.bin"):
    matches = [m for m in glob.glob(pattern) if os.path.isfile(m)]
    if not matches:
        raise SystemExit("ERROR: No %s found in current folder." % pattern)
    return max(matches, key=os.path.getmtime)

def find_ram_base(pid, timeout=6.0):
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            mem = open("/proc/%d/mem" % pid, "r+b", buffering=0)
            maps = open("/proc/%d/maps" % pid, encoding="utf-8").readlines()
        except Exception:
            time.sleep(0.1)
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
                            return mem, a + base
        try:
            mem.close()
        except Exception:
            pass
        time.sleep(0.15)
    raise RuntimeError("Timed out locating Genesis Work RAM in BlastEm PID %d" % pid)
def run_alsa_midi(mm, mb, stop_evt):
    def push(b):
        mm.seek(mb + 0x0160)
        hd, _ = struct.unpack("<HH", mm.read(4))
        mm.seek(mb + 0x0164 + ((hd & 15) ^ 1))
        mm.write(bytes([b & 0xFF]))
        mm.seek(mb + 0x0160)
        mm.write(struct.pack("<H", (hd + 1) & 15))
    proc = subprocess.Popen(["stdbuf", "-oL", "aseqdump"], stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL, text=True, bufsize=1)
    try:
        for line in proc.stdout:
            if stop_evt.is_set():
                break
            m = re.search(r"(Note on|Note off|Control change|Program change|Pitch bend)\s+(\d+)(?:,\s*(?:note|controller|value)\s+(-?\d+))?(?:,\s*(?:velocity|value)\s+(-?\d+))?", line)
            if not m:
                continue
            kind, ch = m.group(1), int(m.group(2))
            a = int(m.group(3)) if m.group(3) else 0
            b = int(m.group(4)) if m.group(4) else 0
            if kind == "Note on":
                pkt = [0x90 | ch, a & 127, b & 127]
            elif kind == "Note off":
                pkt = [0x80 | ch, a & 127, b & 127]
            elif kind == "Control change":
                pkt = [0xB0 | ch, a & 127, b & 127]
            elif kind == "Program change":
                pkt = [0xC0 | ch, a & 127]
            else:
                v = a + 8192
                pkt = [0xE0 | ch, v & 127, (v >> 7) & 127]
            for byte_val in pkt:
                push(byte_val)
    finally:
        proc.terminate()

def main():
    ap = argparse.ArgumentParser(description="Test Expansion Port ($400000) Modes via /proc/mem")
    ap.add_argument("--mode", choices=["latch", "bushold", "stub"], default="latch")
    ap.add_argument("--rom", default=None)
    ap.add_argument("--stub-rom", default=None)
    args = ap.parse_args()
    main_rom = args.rom or find_newest_rom("12_tone_torus*.bin")
    slave_rom = args.stub_rom or (find_newest_rom("slave_stub*.bin") if args.mode == "stub" else main_rom)
    stop_evt = threading.Event()
    p_slv = subprocess.Popen(["blastem", slave_rom])
    time.sleep(1.2)
    p_mst = subprocess.Popen(["blastem", main_rom])
    time.sleep(1.0)
    mm, mb = find_ram_base(p_mst.pid)
    threading.Thread(target=run_alsa_midi, args=(mm, mb, stop_evt), daemon=True).start()
    if args.mode == "latch":
        sm, sb = find_ram_base(p_slv.pid)
        mm.seek(mb + 0x0220); mm.write(struct.pack("<H", 1))
        mm.seek(mb + 0x02BA); mm.write(struct.pack("<H", 1))
        sm.seek(sb + 0x0220); sm.write(struct.pack("<H", 3))
        sm.seek(sb + 0x02BA); sm.write(struct.pack("<H", 1))
        sm.seek(sb + 0x018E); sm.write(struct.pack("<H", 1))
        print("[TEST 1: LATCH $400000] Window 1=SLAVE, Window 2=MASTER (EXP=1)")
    elif args.mode == "bushold":
        sm, sb = find_ram_base(p_slv.pid)
        mm.seek(mb + 0x0220); mm.write(struct.pack("<H", 2))
        mm.seek(mb + 0x02BA); mm.write(struct.pack("<H", 2))
        sm.seek(sb + 0x0220); sm.write(struct.pack("<H", 3))
        sm.seek(sb + 0x02BA); sm.write(struct.pack("<H", 2))
        print("[TEST 2: BUS HOLD (YM)] Window 1=Slave Halted (STOP #$2700), Window 2=MASTER UNISON")
    else:
        mm.seek(mb + 0x0220); mm.write(struct.pack("<H", 2))
        mm.seek(mb + 0x02BA); mm.write(struct.pack("<H", 2))
        print("[TEST 3: SLAVE STUB ROM] Window 1=READY Stub, Window 2=MASTER UNISON")
    try:
        while p_mst.poll() is None and p_slv.poll() is None:
            if args.mode == "latch":
                mm.seek(mb + 0x0220)
                role, _, hd, tl = struct.unpack("<HHHH", mm.read(8))
                if role in (1, 2) and hd != tl:
                    mm.seek(mb + 0x0228); tx = mm.read(64)
                    sm.seek(sb + 0x026A); rxh, _ = struct.unpack("<HH", sm.read(4))
                    while tl != hd:
                        sm.seek(sb + 0x026E + ((rxh & 63) ^ 1))
                        sm.write(bytes([tx[(tl & 63) ^ 1]]))
                        rxh = (rxh + 1) & 63; tl = (tl + 1) & 63
                    mm.seek(mb + 0x0226); mm.write(struct.pack("<H", tl))
                    sm.seek(sb + 0x026A); sm.write(struct.pack("<H", rxh))
            time.sleep(0.002)
    except KeyboardInterrupt:
        pass
    finally:
        stop_evt.set()
        for p in (p_mst, p_slv):
            if p.poll() is None:
                p.terminate()

if __name__ == "__main__":
    main()
