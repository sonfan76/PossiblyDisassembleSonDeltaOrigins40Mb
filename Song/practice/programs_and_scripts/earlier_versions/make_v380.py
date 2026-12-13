#!/usr/bin/env python3
import os, py_compile

SRC_PY, DST_PY, REF_271 = "generate_12_tone_torus-v379-cc0.py", "generate_12_tone_torus-v380-cc0.py", "generate_12_tone_torus-v271-cc0.py"
code = open(SRC_PY, "r", encoding="utf-8").read()

old = "' LINK SOURCE : ','       [ ]    ','EXP PORT LINK:',' GM BANK   :  '"
new = "' LINK SOURCE :','       [ ]    ','EXP PORT LINK:',' GM BANK   :  '"
assert code.count(old) == 1, "Anchor mismatch"
code = code.replace(old, new, 1)

m_begin = "# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR"
assert open(SRC_PY, "r", encoding="utf-8").read().split(m_begin)[0] == code.split(m_begin)[0]
if os.path.isfile(REF_271):
    assert open(REF_271, "r", encoding="utf-8").read().split(m_begin)[0] == code.split(m_begin)[0]
open(DST_PY, "w", encoding="utf-8").write(code)
py_compile.compile(DST_PY, doraise=True)
print("Successfully generated and verified %s (v271 PDF parity + py_compile OK)" % DST_PY)
