#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Run once in ~/prototype/wip/ to pack the 5 standalone generators into quickref_build_manual_sumerian_uria.py."""
import os
import re
from pathlib import Path

SOURCES = [
    ("quickstart", "build_rom_quickstart_sumerian_uria.py"),
    ("hud", "build_rom_main_hud_sumerian_uria.py"),
    ("menus", "build_rom_menus_sumerian_uria.py"),
    ("editors", "build_rom_editors_sumerian_uria.py"),
    ("compendium", "build_compendium_and_rom_builder_sumerian_uria.py"),
]

mods = {}
for key, fname in SOURCES:
    raw = Path(fname).read_bytes()
    src = raw.decode("utf-8", errors="replace")
    src = re.sub(r"\n?if __name__ == [\"']__main__[\"']:[\s\S]*$", "\n", src)
    mods[key] = src

TEMPLATE = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
12-Tone Torus ROM Workstation & Compendium Manual Generator (Japanese Default)
Default output: quickref_manual_12t_rom_sumerian_uria.pdf
"""
import argparse
import sys
import types
from weasyprint import HTML

MODULES = __MODULES_ASCII__

def load_mod(name):
    m = types.ModuleType(f"sec_{name}")
    exec(MODULES[name], m.__dict__)
    return m

def main():
    p = argparse.ArgumentParser(description="Build unified 12-Tone Torus ROM manual PDF.")
    p.add_argument("-o", "--output", default="quickref_manual_12t_rom_sumerian_uria.pdf")
    p.add_argument("--sections", default="quickstart,hud,menus,editors,compendium")
    p.add_argument("--menu-badge-pos", choices=["sub-center", "inline-top"], default="sub-center")
    p.add_argument("--include-dedication", action="store_true")
    p.add_argument("--include-album", action="store_true")
    p.add_argument("--lang", choices=["en", "ja", "sumerian_uria"], default="sumerian_uria")
    args = p.parse_args()

    order = [s.strip() for s in args.sections.split(",") if s.strip()]
    for s in order:
        if s not in MODULES:
            sys.exit(f"Unknown section: {s}. Valid: {', '.join(MODULES)}")

    docs = []
    for sec in order:
        m = load_mod(sec)
        if sec == "quickstart":
            html = f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{m.CSS_STYLE}</style></head><body>{m.build_quickstart_page(lang=args.lang)}</body></html>'
        elif sec == "hud":
            html = f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{m.CSS_MAIN_HUD}</style></head><body>{m.build_main_hud_pages(lang=args.lang)}</body></html>'
        elif sec == "menus":
            html = f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{m.CSS_MENUS}</style></head><body>{m.build_menus_pages(args.menu_badge_pos, lang=args.lang)}</body></html>'
        elif sec == "editors":
            html = f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{m.CSS_EDITORS}</style></head><body>{m.build_editors_pages(lang=args.lang)}</body></html>'
        elif sec == "compendium":
            html = m.build_html(lang=args.lang)
        docs.append(HTML(string=html).render())

    base_doc = docs[0]
    all_pages = [page for doc in docs for page in doc.pages]
    final_doc = base_doc.copy(all_pages)
    print(f"Rendered pages: {len(all_pages)}")
    final_doc.write_pdf(args.output)
    print(f"Wrote {args.output}")

if __name__ == "__main__":
    main()
'''

out = TEMPLATE.replace("__MODULES_ASCII__", ascii(mods))
Path("quickref_build_manual_sumerian_uria.py").write_text(out, encoding="ascii")
os.chmod("quickref_build_manual_sumerian_uria.py", 0o755)
print("Generated pure-ASCII quickref_build_manual_sumerian_uria.py successfully.")
