#!/usr/bin/env python3
"""Run once in ~/prototype/wip/ to pack the 5 standalone generators into quickref_build_manual.py."""
import os
import re
from pathlib import Path

SOURCES = [
    ("quickstart", "build_rom_quickstart.py"),
    ("hud", "build_rom_main_hud.py"),
    ("menus", "build_rom_menus.py"),
    ("editors", "build_rom_editors.py"),
    ("compendium", "build_compendium_and_rom_builder.py"),
]

mods = {}
for key, fname in SOURCES:
    src = Path(fname).read_text(encoding="utf-8")
    src = re.sub(r"\n?if __name__ == [\"']__main__[\"']:[\s\S]*$", "\n", src)
    mods[key] = src

TEMPLATE = '''#!/usr/bin/env python3
"""
12-Tone Torus ROM Workstation & Compendium Manual Generator
Default output: quickref_manual_12t_rom.pdf
Alternative filename ideas:
  - operations_12_tone_torus_rom.pdf
  - 12t_rom_operations.pdf
  - handbook_12_tone_torus_rom.pdf
  - manual_12_tone_torus_rom.pdf
"""
import argparse
import sys
import types
from weasyprint import HTML

MODULES = __MODULES_REPR__

def load_mod(name):
    m = types.ModuleType(f"sec_{name}")
    exec(MODULES[name], m.__dict__)
    return m

def main():
    p = argparse.ArgumentParser(description="Build unified 12-Tone Torus ROM manual PDF.")
    p.add_argument("-o", "--output", default="quickref_manual_12t_rom.pdf")
    p.add_argument("--sections", default="quickstart,hud,menus,editors,compendium")
    p.add_argument("--menu-badge-pos", choices=["sub-center", "inline-top"], default="sub-center")
    p.add_argument("--include-dedication", action="store_true")
    p.add_argument("--include-album", action="store_true")
    args = p.parse_args()

    order = [s.strip() for s in args.sections.split(",") if s.strip()]
    for s in order:
        if s not in MODULES:
            sys.exit(f"Unknown section: {s}. Valid: {', '.join(MODULES)}")

    docs = []
    for sec in order:
        m = load_mod(sec)
        if sec == "quickstart":
            html = f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{m.CSS_STYLE}</style></head><body>{m.build_quickstart_page()}</body></html>'
        elif sec == "hud":
            html = m.build_main_hud_html(args.include_dedication, args.include_album)
        elif sec == "menus":
            html = f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{m.CSS_MENUS}</style></head><body>{m.build_menus_pages(args.menu_badge_pos)}</body></html>'
        elif sec == "editors":
            html = f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{m.CSS_EDITORS}</style></head><body>{m.build_editors_pages()}</body></html>'
        elif sec == "compendium":
            html = m.build_html()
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

out = TEMPLATE.replace("__MODULES_REPR__", repr(mods))
Path("quickref_build_manual.py").write_text(out, encoding="utf-8")
os.chmod("quickref_build_manual.py", 0o755)
print("Generated quickref_build_manual.py successfully.")
