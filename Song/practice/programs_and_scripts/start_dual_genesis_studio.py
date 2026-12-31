#!/usr/bin/env python3
# ;=============================================================================
# ; Dual-Genesis & Solo-Genesis Studio Launcher (CC0 1.0 Public Domain)
# ; Self-contained ALSA MIDI + Dual-Genesis RAM Link Bridge (Zero external .py)
# ;
# ; Usage:
# ;   ./dual_genesis_studio.py                  # Dual-Genesis (Newest ROM, 6-V POLY Slave)
# ;   ./dual_genesis_studio.py --slave-5v       # Dual-Genesis (Legacy 5-V POLY + DAC Slave)
# ;   ./dual_genesis_studio.py --solo           # Solo-Genesis (Newest ROM)
# ;   ./dual_genesis_studio.py my_rom.bin       # Dual-Genesis (Specific ROM)
# ;   ./dual_genesis_studio.py --solo my.bin    # Solo-Genesis (Specific ROM)
# ;-----------------------------------------------------------------------------
# ; 1. WINDOW ROLES (Settings -> Mode + Start -> Page 3 -> LINK ROLE):
# ;    - Window 1 (opens first)  -> SLAVE (RX)      [SLAV] (defaults to 6-V POLY)
# ;    - Window 2 (opens second) -> MASTER (TX)     [MSTR] (12-voice poly w/ 6-V Slave)
# ;                              or MASTER UNISON   [UNIS] (dual-synth layer)
# ;-----------------------------------------------------------------------------
# ; 2. ONE-TIME ROOT SETUP (Devuan / eudev):
# ;    Prevents USB Audio+MIDI synths (Roland JX-03 / Boutique ID 0582) from
# ;    hijacking PulseAudio's output sink and freezing BlastEm's audio loop:
# ;
# ;    echo 'SUBSYSTEM=="sound", KERNEL=="card*", ATTRS{idVendor}=="0582", ENV{PULSE_IGNORE}="1"' \
# ;      | sudo tee /etc/udev/rules.d/99-jx03-midi-only.rules
# ;    sudo udevadm control --reload-rules && sudo udevadm trigger --subsystem-match=sound
# ;-----------------------------------------------------------------------------
# ; 3. REAL HARDWARE DE-9 PORT 2 CABLE (4800 baud 8-N-1, 3-wire crossover):
# ;    Master Pin 1 (TX) -> Slave Pin 2 (RX)
# ;    Master Pin 2 (RX) <- Slave Pin 1 (TX)
# ;    Master Pin 8 (GND) <-> Slave Pin 8 (GND)
# ;=============================================================================

import argparse
import glob
import os
import re
import signal
import struct
import subprocess
import threading
import time

CHANNELS = set(range(16))  # All 16 MIDI channels (OMNI)


def find_newest_rom(explicit_rom=None):
    if explicit_rom:
        if os.path.isfile(explicit_rom):
            return explicit_rom
        alt = os.path.join(os.path.expanduser("~/12t"), explicit_rom)
        if os.path.isfile(alt):
            return alt
        raise SystemExit(f"ERROR: ROM file '{explicit_rom}' not found.")

    patterns = [
        "12_tone_torus*.bin",
        "12t*.bin",
        os.path.join(os.path.expanduser("~/12t"), "12_tone_torus*.bin"),
        os.path.join(os.path.expanduser("~/12t"), "12t*.bin"),
    ]
    matches = []
    for pat in patterns:
        matches.extend(glob.glob(pat))
    matches = [m for m in set(matches) if os.path.isfile(m)]
    if not matches:
        raise SystemExit("ERROR: No 12_tone_torus*.bin ROM found in current folder or ~/12t.")
    return max(matches, key=os.path.getmtime)


def find_ram_base(pid, sig_bytes, sig_offset, check_offset=None, check_magic=None, timeout=6.0):
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            mem = open(f"/proc/{pid}/mem", "r+b", buffering=0)
            maps = open(f"/proc/{pid}/maps", encoding="utf-8").readlines()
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

            for sig in sig_bytes:
                pos = 0
                while True:
                    i = buf.find(sig, pos)
                    if i < 0:
                        break
                    pos = i + 2
                    base = i - sig_offset
                    if base >= 0 and base + 0x02C0 <= len(buf):
                        if check_offset is None or buf[base + check_offset : base + check_offset + 2] in check_magic:
                            return mem, a + base
        try:
            mem.close()
        except Exception:
            pass
        time.sleep(0.15)
    raise RuntimeError(f"Timed out locating Genesis Work RAM in BlastEm PID {pid}")


def run_dual_link(master_pid, slave_pid, stop_evt, auto_role=1, link_src=1, slave_poly6=True):
    try:
        mm, mb = find_ram_base(master_pid, (b"\x3C\x5A", b"\x5A\x3C"), 0x0154, 0x0222, (b"LN", b"NL"))
        sm, sb = find_ram_base(slave_pid, (b"\x3C\x5A", b"\x5A\x3C"), 0x0154, 0x0222, (b"LN", b"NL"))
    except Exception as exc:
        print(f"[LINK] Warning: {exc}")
        return

    if auto_role:
        mm.seek(mb + 0x0220)
        mm.write(struct.pack("<H", auto_role))
        mm.seek(mb + 0x021A)
        mm.write(struct.pack("<H", link_src))
        sm.seek(sb + 0x0220)
        sm.write(struct.pack("<H", 3))
        if slave_poly6:
            sm.seek(sb + 0x018E)
            sm.write(struct.pack("<H", 3))
            sm.seek(sb + 0xAE50)
            sm.write(struct.pack("<H", 1))
            slv_mode_lbl = "6-V POLY"
        else:
            sm.seek(sb + 0x018E)
            sm.write(struct.pack("<H", 1))
            sm.seek(sb + 0xAE50)
            sm.write(struct.pack("<H", 0))
            slv_mode_lbl = "5-V POLY"
        role_lbl = "MASTER UNISON" if auto_role == 2 else "MASTER (TX)"
        src_lbl = ("MIDI ONLY", "ALL(MIDI+PAD)", "PAD ONLY")[link_src]
        print(f"[LINK] Auto-configured Window 1=SLAVE (RX, {slv_mode_lbl}), Window 2={role_lbl} [{src_lbl}]")
    print(f"[LINK] Linked Master PID {master_pid} <-> Slave PID {slave_pid}")
    pairs = (((mm, mb), (sm, sb)), ((sm, sb), (mm, mb)))
    while not stop_evt.is_set():
        try:
            for (ms, bs), (md, bd) in pairs:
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
        except Exception:
            break
        time.sleep(0.002)


def run_alsa_bridge(target_pid, stop_evt):
    try:
        mem, base = find_ram_base(target_pid, (b"\x3C\x5A", b"\x5A\x3C"), 0x0154, 0x0222, (b"LN", b"NL"))
    except Exception as exc:
        print(f"[MIDI] Warning: {exc}")
        return

    def push(b):
        mem.seek(base + 0x0160)
        hd, _ = struct.unpack("<HH", mem.read(4))
        mem.seek(base + 0x0164 + ((hd & 15) ^ 1))
        mem.write(bytes([b & 0xFF]))
        mem.seek(base + 0x0160)
        mem.write(struct.pack("<H", (hd + 1) & 15))

    proc = subprocess.Popen(
        ["stdbuf", "-oL", "aseqdump"],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        bufsize=1,
    )
    print(f"[MIDI] ALSA bridge attached to Master PID {target_pid} (aseqdump PID {proc.pid})")

    def wire_ports():
        for _ in range(25):
            time.sleep(0.2)
            try:
                out = subprocess.check_output(["aconnect", "-l"], text=True, stderr=subprocess.DEVNULL)
            except Exception:
                continue
            dest = None
            sources = []
            for line in out.splitlines():
                m = re.match(r"^client\s+(\d+):\s+'([^']+)'", line)
                if not m:
                    continue
                cid, name = m.group(1), m.group(2)
                if "aseqdump" in name and dest is None:
                    dest = f"{cid}:0"
                elif any(k in name.lower() for k in ("boutiq", "jx-03", "virtual keyboard")):
                    sources.append((name, f"{cid}:0"))
            if dest:
                for name, src in sources:
                    res = subprocess.run(["aconnect", src, dest], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    if res.returncode == 0:
                        print(f"[MIDI] Wired {name} ({src}) -> {dest}")
                return

    threading.Thread(target=wire_ports, daemon=True).start()

    try:
        for line in proc.stdout:
            if stop_evt.is_set():
                break
            m = re.search(
                r"(Note on|Note off|Control change|Program change|Pitch bend)\s+(\d+)(?:,\s*(?:note|controller|value)\s+(-?\d+))?(?:,\s*(?:velocity|value)\s+(-?\d+))?",
                line,
            )
            if not m:
                continue
            kind, ch = m.group(1), int(m.group(2))
            if ch not in CHANNELS:
                continue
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
    parser = argparse.ArgumentParser(description="Dual-Genesis & Solo-Genesis Studio Launcher")
    parser.add_argument("rom", nargs="?", help="Optional .bin ROM path (defaults to newest 12_tone_torus*.bin)")
    parser.add_argument("--solo", action="store_true", help="Launch a single BlastEm instance instead of Dual-Genesis")
    parser.add_argument("--unison", action="store_true", help="Auto-set Window 2 to MASTER UNISON (default: MASTER TX)")
    parser.add_argument("--midi-only", action="store_true", help="Auto-set Window 2 LINK SOURCE = MIDI ONLY (default: ALL)")
    parser.add_argument("--link-src", choices=["midi", "all", "pad"], default="all", help="Window 2 LINK SOURCE (default: all)")
    parser.add_argument("--slave-5v", action="store_true", help="Configure Slave for legacy 5-V POLY + DAC instead of 6-V POLY")
    parser.add_argument("--no-auto-role", action="store_true", help="Leave both windows in OFF (SOLO) for manual setup")
    args = parser.parse_args()

    rom_path = find_newest_rom(args.rom)
    stop_evt = threading.Event()
    procs = []

    def cleanup(*_):
        stop_evt.set()
        for p in reversed(procs):
            if p.poll() is None:
                p.terminate()

    signal.signal(signal.SIGINT, cleanup)
    signal.signal(signal.SIGTERM, cleanup)

    print("==================================================================")
    if args.solo:
        print(f" Launching Solo-Genesis Studio ({rom_path})")
        print("------------------------------------------------------------------")
        master_proc = subprocess.Popen(["blastem", rom_path])
        procs.append(master_proc)
    else:
        print(f" Launching Dual-Genesis Studio ({rom_path})")
        print("------------------------------------------------------------------")
        print(" 1. Opening SLAVE window first   -> set LINK ROLE = SLAVE (RX)")
        slave_proc = subprocess.Popen(["blastem", rom_path])
        procs.append(slave_proc)
        time.sleep(1.2)

        print(" 2. Opening MASTER window second -> set LINK ROLE = MASTER / UNISON")
        master_proc = subprocess.Popen(["blastem", rom_path])
        procs.append(master_proc)
        time.sleep(1.0)

        auto_role = 0 if args.no_auto_role else (2 if args.unison else 1)
        link_src = 0 if args.midi_only else {"midi": 0, "all": 1, "pad": 2}[args.link_src]
        slave_poly6 = not args.slave_5v
        threading.Thread(
            target=run_dual_link,
            args=(master_proc.pid, slave_proc.pid, stop_evt, auto_role, link_src, slave_poly6),
            daemon=True,
        ).start()

    threading.Thread(
        target=run_alsa_bridge,
        args=(master_proc.pid, stop_evt),
        daemon=True,
    ).start()

    print(" Press Ctrl+C here to close all windows & bridges cleanly.")
    print("==================================================================")

    try:
        master_proc.wait()
    finally:
        cleanup()


if __name__ == "__main__":
    main()
