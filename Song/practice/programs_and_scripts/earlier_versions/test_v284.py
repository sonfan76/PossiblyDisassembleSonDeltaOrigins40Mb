#!/usr/bin/env python3
"""
Automated QA & Regression Suite for 12-Tone Torus & M68K Album ROM (v284).
Verifies:
  1. 100% byte-for-byte PDF/Book & CLI parity against generate_12_tone_torus-v271-cc0.py
  2. Work RAM alignment ($FF0152 RAM_SCALE_ORDER, $FF0154 RAM_RND_SEED) & boot/reset defaults
  3. Exact Hamiltonian cycle & inverse invariants on BuriedNextTbl/PrevTbl (60) and
     PlaybookBuriedNextTbl/PrevTbl (80), plus 01/60 <-> 48/60 and PB 01/80 <-> TR 68/80 seams
  4. Cross-bank jmp ApplyPlaybookStage instructions (zero out-of-range bra.w)
  5. Compiled ROM invariants across all 4 variants (Z80 SHA256, PCMWaveBank alignment, UI strings)
"""

import hashlib
import os
import re
import sys

GEN_V284 = "generate_12_tone_torus-v284-cc0.py"
EXPECTED_Z80_SHA256_PREFIX = "c4a8eaaa4e51"

ROMS = [
    ("12_tone_torus_v284_cc0.bin", 0x004000, 0x080000),
    ("12_tone_torus_v284_cc0_album.bin", 0x004000, 0x400000),
    ("12_tone_torus_v284_wopn.bin", 0x006000, 0x080000),
    ("12_tone_torus_v284_wopn_album.bin", 0x006000, 0x400000),
]

passed = 0
failed = 0

def check(cond, msg):
    global passed, failed
    if cond:
        passed += 1
        print("  [PASS] " + msg)
    else:
        failed += 1
        print("  [FAIL] " + msg)

def extract_dc_b_table(src, label, expected_len):
    m = re.search(
        r'"' + re.escape(label) + r':",(.*?)(?:"    even"|"BuriedPrevTbl:"|"PlaybookBuriedPrevTbl:")',
        src,
        re.S,
    )
    if not m:
        return None
    vals = []
    for line in m.group(1).splitlines():
        dm = re.search(r'"    dc\.b ([0-9,]+)"', line)
        if dm:
            vals.extend(int(x) for x in dm.group(1).split(","))
    return vals if len(vals) == expected_len else None

def main():
    print("=== 12-Tone Torus v284 Automated QA Suite ===")
    if not os.path.isfile(GEN_V284):
        sys.exit("Error: {} not found.".format(GEN_V284))

    src = open(GEN_V284, "r", encoding="utf-8").read()

    # 1. PDF/Book & CLI parity against v271
    beg = "# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR"
    end = "# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR"
    p_head, _, p_rest = src.partition(beg)
    _, _, p_tail = p_rest.partition(end)
    v271_path = None
    for cand in ("generate_12_tone_torus-v271-cc0.py", os.path.join("..", "extraextratests", "generate_12_tone_torus-v271-cc0.py")):
        if os.path.isfile(cand):
            v271_path = cand
            break
    if v271_path:
        ref = open(v271_path, "r", encoding="utf-8").read()
        r_head, _, r_rest = ref.partition(beg)
        _, _, r_tail = r_rest.partition(end)
        check(p_head == r_head, "PDF/Book section is 100% byte-identical to v271")
        check(p_tail == r_tail, "CLI/main section is 100% byte-identical to v271")
    else:
        print("  [SKIP] v271 reference not found locally")

    # 2. RAM alignment, boot defaults, and zero idle overhead
    check('"RAM_SCALE_ORDER  equ $FF0152' in src, "RAM_SCALE_ORDER allocated at even slot $FF0152")
    check('"RAM_RND_SEED     equ $FF0154' in src, "RAM_RND_SEED allocated at even slot $FF0154")
    check(src.count('"    clr.w   RAM_SCALE_ORDER') >= 2, "RAM_SCALE_ORDER initialized to 0 (BURIED MID) at boot and RESET ALL")
    check(src.count('"    move.w  #$5A3C,RAM_RND_SEED') >= 2, "RAM_RND_SEED initialized to $5A3C at boot and RESET ALL")
    check('"bra.w   ApplyPlaybookStage"' not in src, "Zero out-of-range bra.w ApplyPlaybookStage instructions remain")
    check(src.count('"    jmp     ApplyPlaybookStage"') >= 4, "All cross-bank ApplyPlaybookStage tail-calls use jmp")

    # 3. Scale BuriedNextTbl / BuriedPrevTbl (60-element Hamiltonian cycle)
    s_next = extract_dc_b_table(src, "BuriedNextTbl", 60)
    s_prev = extract_dc_b_table(src, "BuriedPrevTbl", 60)
    check(s_next is not None and s_prev is not None, "Extracted 60-byte BuriedNextTbl and BuriedPrevTbl")
    if s_next and s_prev:
        check(all(s_prev[s_next[i]] == i and s_next[s_prev[i]] == i for i in range(60)),
              "BuriedNextTbl and BuriedPrevTbl are exact mutual inverses for all 60 scales")
        visited = []
        cur = 0
        for _ in range(60):
            visited.append(cur)
            cur = s_next[cur]
        check(cur == 0 and sorted(visited) == list(range(60)),
              "BuriedNextTbl visits all 60 scales in a single closed cycle")
        check(s_prev[0] == 47 and s_next[47] == 0,
              "01/60 Harmonic Minor (0) <-> 48/60 Dominant 7b9 (47) wrap directly at seam")
        check(visited[29:41] == list(range(48, 60)),
              "All 12 Part 8 scales (49/60..60/60) are buried in the middle after Pelog (29/60)")

    # 4. PlaybookBuriedNextTbl / PlaybookBuriedPrevTbl (80-element Hamiltonian cycle)
    p_next = extract_dc_b_table(src, "PlaybookBuriedNextTbl", 80)
    p_prev = extract_dc_b_table(src, "PlaybookBuriedPrevTbl", 80)
    check(p_next is not None and p_prev is not None, "Extracted 80-byte PlaybookBuriedNextTbl and PlaybookBuriedPrevTbl")
    if p_next and p_prev:
        check(all(p_prev[p_next[i]] == i and p_next[p_prev[i]] == i for i in range(80)),
              "PlaybookBuriedNextTbl and PlaybookBuriedPrevTbl are exact mutual inverses for all 80 chains")
        p_vis = []
        cur = 0
        for _ in range(80):
            p_vis.append(cur)
            cur = p_next[cur]
        check(cur == 0 and sorted(p_vis) == list(range(80)),
              "PlaybookBuriedNextTbl visits all 80 PB/TR chains in a single closed cycle")
        check(p_prev[0] == 67 and p_next[67] == 0,
              "PB 01/80 (0) <-> TR 68/80 Dominant 7b9 (67) sit at top/bottom seam")
        check(p_vis[49:61] == list(range(68, 80)),
              "All 12 Part 8 transitions (TR 69/80..TR 80/80) are buried in the middle after TR 49/80 Pelog")

    # 5. Compiled ROM binary invariants across all 4 variants
    for rom_name, expected_pcm_off, expected_size in ROMS:
        if not os.path.isfile(rom_name):
            print("  [SKIP] {} not found".format(rom_name))
            continue
        rom = open(rom_name, "rb").read()
        check(len(rom) == expected_size, "{}: exact ROM size ${:06X}".format(rom_name, expected_size))
        z80_pos = rom.find(b"\xF3\x31\x00\x1F\x11\x00\x00")
        z80_sha = hashlib.sha256(rom[z80_pos:z80_pos + 185]).hexdigest()[:12] if z80_pos >= 0 else ""
        check(z80_sha == EXPECTED_Z80_SHA256_PREFIX,
              "{}: Z80DriverBin SHA256 prefix == {}".format(rom_name, EXPECTED_Z80_SHA256_PREFIX))
        pcm_pos = rom.find(b"\x92\x9B\xA3\xAB\xB2\xBA\xC1\xC7")
        check(pcm_pos == expected_pcm_off,
              "{}: PCMWaveBank aligned at ${:06X}".format(rom_name, expected_pcm_off))
        check(b"SCALE ORDER:  " in rom and b"RANDOM (60)  " in rom,
              "{}: Settings Row 21 SCALE ORDER & RANDOM (60) strings present".format(rom_name))

    print("\nSummary: {} PASSED, {} FAILED".format(passed, failed))
    sys.exit(1 if failed else 0)

if __name__ == "__main__":
    main()
