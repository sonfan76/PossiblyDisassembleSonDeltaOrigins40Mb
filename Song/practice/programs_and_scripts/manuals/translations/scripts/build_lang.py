#!/usr/bin/env python3
import argparse
import ast
import io
import json
import re
import tokenize
from pathlib import Path

CJK_RE = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uff00-\uffef]")

FILES = [
    "build_rom_quickstart_ja.py",
    "build_rom_main_hud_ja.py",
    "build_rom_menus_ja.py",
    "build_rom_editors_ja.py",
    "build_compendium_and_rom_builder_ja.py",
    "build_genesis_midi_diy_build_guide_ja.py",
]

FONT_STACKS = {
    "ja_arch": '"Noto Sans CJK JP", "IPAexMincho", "Hiragino Mincho ProN", serif',
    "ja_cirno": '"Noto Sans CJK JP", "Hiragino Kaku Gothic ProN", sans-serif',
    "de_arch": '"Liberation Serif", "DejaVu Serif", "Times New Roman", serif',
    "de_grimoire": '"Liberation Serif", "DejaVu Serif", "Times New Roman", serif',
    "ru_arch": '"DejaVu Serif", "Liberation Serif", "Times New Roman", serif',
}

QUOTE_RE = re.compile(r'^[rRuUbBfF]{1,2}("""|\'\'\'|"|\')')


def find_fstring_constant_spans(tok_start_idx: int, tok_text: str):
    tree = ast.parse(tok_text)
    expr_node = tree.body[0].value
    if not isinstance(expr_node, ast.JoinedStr):
        return []
    m = QUOTE_RE.match(tok_text)
    if not m:
        return []
    q = m.group(1)
    body_start = len(m.group(0))
    body_end = len(tok_text) - len(q)
    spans = []
    pos = body_start
    seg_start = body_start
    n = body_end
    tq_d = '"' * 3
    tq_s = "'" * 3
    while pos < n:
        ch = tok_text[pos]
        if ch == "\\":
            pos += 2
            continue
        if ch == "{":
            if pos + 1 < n and tok_text[pos + 1] == "{":
                pos += 2
                continue
            if pos > seg_start:
                spans.append((tok_start_idx + seg_start, tok_start_idx + pos, tok_text[seg_start:pos]))
            depth = 1
            pos += 1
            in_q = None
            while pos < n and depth > 0:
                c = tok_text[pos]
                if in_q:
                    if c == "\\":
                        pos += 2
                        continue
                    if tok_text.startswith(in_q, pos):
                        pos += len(in_q)
                        in_q = None
                        continue
                    pos += 1
                else:
                    if tok_text.startswith(tq_d, pos) or tok_text.startswith(tq_s, pos):
                        in_q = tok_text[pos:pos + 3]
                        pos += 3
                    elif c in ('"', "'"):
                        in_q = c
                        pos += 1
                    elif c == "{":
                        depth += 1
                        pos += 1
                    elif c == "}":
                        depth -= 1
                        pos += 1
                    else:
                        pos += 1
            seg_start = pos
        else:
            pos += 1
    if body_end > seg_start:
        spans.append((tok_start_idx + seg_start, tok_start_idx + body_end, tok_text[seg_start:body_end]))
    return [(s, e, raw_seg, True) for s, e, raw_seg in spans if CJK_RE.search(raw_seg)]


def eval_str_token(tok_str):
    try:
        val = ast.literal_eval(tok_str)
        return val if isinstance(val, str) else None
    except Exception:
        return None


def collect_merged_cjk_strings(code: str):
    lines = code.splitlines(keepends=True)
    line_starts = [0]
    for ln in lines:
        line_starts.append(line_starts[-1] + len(ln))

    def to_idx(pos):
        return line_starts[pos[0] - 1] + pos[1]

    groups = []
    cur = None
    for tok in tokenize.generate_tokens(io.StringIO(code).readline):
        if tok.type == tokenize.STRING:
            s, e = to_idx(tok.start), to_idx(tok.end)
            val = eval_str_token(tok.string)
            if val is None:
                if cur is not None:
                    groups.append(cur)
                    cur = None
                for fs, fe, fval, is_fseg in find_fstring_constant_spans(s, tok.string):
                    groups.append([fs, fe, fval, True])
                continue
            if cur is None:
                cur = [s, e, val, False]
            else:
                cur[1] = e
                cur[2] += val
        elif tok.type in (tokenize.NL, tokenize.INDENT, tokenize.DEDENT, tokenize.COMMENT, tokenize.ENCODING):
            continue
        else:
            if cur is not None:
                groups.append(cur)
                cur = None
    if cur is not None:
        groups.append(cur)
    return [(s, e, val, is_fseg) for s, e, val, is_fseg in groups if CJK_RE.search(val)]


def encode_fstring_segment(rep_str: str) -> str:
    tq_d = '"' * 3
    return rep_str.replace("{", "{{").replace("}", "}}").replace(tq_d, '\\"\\"\\"')


def apply_tokens(src_path: Path, json_path: Path, lang: str):
    code = src_path.read_text(encoding="utf-8")
    trans = json.loads(json_path.read_text(encoding="utf-8"))
    replacements = [v for _, v in sorted(trans.items(), key=lambda kv: int(kv[0].split("#")[-1]))]
    matches = collect_merged_cjk_strings(code)
    if len(matches) != len(replacements):
        raise RuntimeError(f"{src_path.name}: found {len(matches)} CJK strings, expected {len(replacements)}")
    for (s, e, _, is_fseg), rep_str in reversed(list(zip(matches, replacements))):
        if is_fseg:
            code = code[:s] + encode_fstring_segment(rep_str) + code[e:]
        else:
            code = code[:s] + repr(rep_str) + code[e:]
    code = code.replace("_ja.pdf", f"_{lang}.pdf")
    code = re.sub(r'default=(["\'])ja\1', f'default=\\1{lang}\\1', code)
    code = re.sub(r'default=(["\'])en\1', f'default=\\1{lang}\\1', code)
    code = code.replace('choices=["en", "ja"]', f'choices=["en", "ja", "{lang}"]')
    code = code.replace("choices=['en', 'ja']", f"choices=['en', 'ja', '{lang}']")
    code = re.sub(r'^(\s*)(["\'])ja\2(\s*:)', f'\\1\\2{lang}\\2\\3', code, flags=re.MULTILINE)
    code = code.replace('TEXT["ja"]', f'TEXT["{lang}"]')
    code = code.replace("TEXT['ja']", f"TEXT['{lang}']")
    code = code.replace('lang == "ja"', f'lang == "{lang}"')
    code = code.replace("lang == 'ja'", f"lang == '{lang}'")
    code = code.replace('lang != "en"', f'lang in ("ja", "{lang}")')
    code = code.replace("lang != 'en'", f"lang in ('ja', '{lang}')")
    if lang in FONT_STACKS and not lang.startswith("ja"):
        code = code.replace('"Noto Sans CJK JP", "DejaVu Sans", sans-serif', FONT_STACKS[lang])
        code = code.replace('"Noto Sans CJK JP", sans-serif', FONT_STACKS[lang])
    out_name = src_path.name.replace("_ja.py", f"_{lang}.py")
    ast.parse(code)
    Path(out_name).write_text(code, encoding="utf-8")
    print(f"[OK] {out_name}: {len(matches)} strings replaced")


def build_packer(lang: str):
    pm_path = Path("pack_manual_ja.py")
    if not pm_path.exists():
        print("[WARN] pack_manual_ja.py not found; skipping packer generation")
        return
    pm = pm_path.read_text(encoding="utf-8")
    pm = pm.replace("_ja.py", f"_{lang}.py")
    pm = pm.replace("_ja.pdf", f"_{lang}.pdf")
    pm = re.sub(r'default=(["\'])ja\1', f'default=\\1{lang}\\1', pm)
    pm = re.sub(r'default=(["\'])en\1', f'default=\\1{lang}\\1', pm)
    pm = pm.replace('choices=["en", "ja"]', f'choices=["en", "ja", "{lang}"]')
    pm = pm.replace("choices=['en', 'ja']", f"choices=['en', 'ja', '{lang}']")
    out_pm = f"pack_manual_{lang}.py"
    ast.parse(pm)
    Path(out_pm).write_text(pm, encoding="utf-8")
    print(f"[OK] {out_pm}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", required=True, help="Target language code, e.g. ja_arch")
    ap.add_argument("--json-dir", default="strings_translated", help="Folder with *_compact.json")
    args = ap.parse_args()
    json_dir = Path(args.json_dir)
    for fname in FILES:
        src = Path(fname)
        stem = fname[:-6]
        json_path = json_dir / f"{stem}_compact.json"
        if not json_path.exists():
            alt = json_dir / f"{stem}_compact_{args.lang}.json"
            if alt.exists():
                json_path = alt
        apply_tokens(src, json_path, args.lang)
    build_packer(args.lang)


if __name__ == "__main__":
    main()
