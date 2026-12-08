#!/usr/bin/env python3
import glob, json, os, re, subprocess, sys, time

cwd = os.path.abspath(os.getcwd())
if os.path.basename(cwd) != "extraextratests":
    msg = f"ERROR: You must be inside 'extraextratests' to run this script (current: {cwd})"
    print(msg, flush=True); print(msg, file=sys.stderr, flush=True); sys.exit(1)

SCRIPT = "./generate_12_tone_torus-v246-cc0.py"
if not os.path.isfile(SCRIPT):
    msg = f"ERROR: Target script not found in current directory: {SCRIPT}"
    print(msg, flush=True); print(msg, file=sys.stderr, flush=True); sys.exit(1)

REPORT_JSON = "test_report_v246_TEST_OUT.json"

TESTS = [
    ("1a_NOFONT_GRIMOIRE", "grimoire_book-v246_NOFONT_TEST_OUT.pdf",
     ["--book", "--theme", "light", "--covers-theme", "grimoire", "-o", "grimoire_book-v246_NOFONT_TEST_OUT.pdf"]),
    ("1b_NOFONT_COVERNOTSPECIFIED", "grimoire_book-v246_NOFONT_COVERNOTSPECIFIED_TEST_OUT.pdf",
     ["--book", "--theme", "light", "-o", "grimoire_book-v246_NOFONT_COVERNOTSPECIFIED_TEST_OUT.pdf"]),
    ("1c_NOFONT_THEMENOTSPECIFIED", "grimoire_book-v246_NOFONT_COVERNOTSPECIFIED_THEMENOTSPECIFIED_TEST_OUT.pdf",
     ["--book", "-o", "grimoire_book-v246_NOFONT_COVERNOTSPECIFIED_THEMENOTSPECIFIED_TEST_OUT.pdf"]),
    ("1d_NOFONT_NOTBOOK", "grimoire_book-v246_NOFONT_COVERNOTSPECIFIED_THEMENOTSPECIFIED_NOTBOOK_TEST_OUT.pdf",
     ["-o", "grimoire_book-v246_NOFONT_COVERNOTSPECIFIED_THEMENOTSPECIFIED_NOTBOOK_TEST_OUT.pdf"]),
    ("2a_DETAILED_COVERS_FACETED", "test_v246_2a_detailed_covers_TEST_OUT.pdf",
     ["--book", "--covers-theme", "grimoire", "--cover-style", "detailed", "--cover-shape", "faceted",
      "--cover-scale", "Hungarian Minor", "--cover-rotate", "5", "--back-style", "detailed",
      "--back-layout", "round-strip", "--back-scale", "Enigmatic", "--back-rotate", "2",
      "--back-color", "#10B981:#1E293B", "--back-keyboard-root", "F#", "--back-graphic-pos", "middle",
      "--title", "CUSTOM TORUS CODEX", "--subtitle", "EXOTIC MODES",
      "--dedication", "For late-night sessions", "-o", "test_v246_2a_detailed_covers_TEST_OUT.pdf"]),
    ("2b_BACK_LAYOUT_FACETED", "test_v246_2b_back_faceted_TEST_OUT.pdf",
     ["--book", "--covers-theme", "grimoire", "--back-layout", "faceted", "--back-graphic-pos", "top",
      "--no-dedication", "-o", "test_v246_2b_back_faceted_TEST_OUT.pdf"]),
    ("2c_BACK_LAYOUT_PIANO", "test_v246_2c_back_piano_TEST_OUT.pdf",
     ["--book", "--covers-theme", "grimoire", "--back-layout", "piano", "--back-keyboard-root", "Bb",
      "-o", "test_v246_2c_back_piano_TEST_OUT.pdf"]),
    ("2d_SPLIT_COVER_THEMES", "test_v246_2d_split_themes_TEST_OUT.pdf",
     ["--book", "--theme", "light", "--cover-theme", "grimoire", "--back-theme", "parchment",
      "-o", "test_v246_2d_split_themes_TEST_OUT.pdf"]),
    ("2e_FRONT_COVER_ONLY", "test_v246_2e_front_only_TEST_OUT.pdf",
     ["--cover", "--covers-theme", "grimoire", "-o", "test_v246_2e_front_only_TEST_OUT.pdf"]),
    ("2f_BACK_COVER_ONLY", "test_v246_2f_back_only_TEST_OUT.pdf",
     ["--back-cover", "--covers-theme", "grimoire", "-o", "test_v246_2f_back_only_TEST_OUT.pdf"]),
    ("2g_V25_ALT_EMBLEM", "test_v246_2g_v25_emblem_TEST_OUT.pdf",
     ["--book", "--covers-theme", "grimoire", "--cover-emblem", "v25", "--cover-rotate", "3",
      "-o", "test_v246_2g_v25_emblem_TEST_OUT.pdf"]),
    ("3a_FONT_GOTHIC", "test_v246_3a_font_gothic_TEST_OUT.pdf",
     ["--cover", "--covers-theme", "grimoire", "--cover-font", "gothic", "-o", "test_v246_3a_font_gothic_TEST_OUT.pdf"]),
    ("3b_FONT_CLASSIC", "test_v246_3b_font_classic_TEST_OUT.pdf",
     ["--cover", "--covers-theme", "grimoire", "--cover-font", "classic", "-o", "test_v246_3b_font_classic_TEST_OUT.pdf"]),
    ("3c_FONT_MODERN", "test_v246_3c_font_modern_TEST_OUT.pdf",
     ["--cover", "--covers-theme", "grimoire", "--cover-font", "modern", "-o", "test_v246_3c_font_modern_TEST_OUT.pdf"]),
    ("3d_FONT_CUSTOM_CSS", "test_v246_3d_font_custom_css_TEST_OUT.pdf",
     ["--cover", "--covers-theme", "grimoire", "--cover-font-family", "DejaVu Sans Mono, monospace",
      "-o", "test_v246_3d_font_custom_css_TEST_OUT.pdf"]),
    ("3e_FONT_MISSING_FILE", "test_v246_3e_font_missing_file_TEST_OUT.pdf",
     ["--cover", "--covers-theme", "grimoire", "--cover-font-file", "does_not_exist.pk3",
      "--cover-font-scan-depth", "2", "-o", "test_v246_3e_font_missing_file_TEST_OUT.pdf"]),
    *[(f"4_THEME_{th.upper().replace('-', '_')}", f"test_v246_4_theme_{th}_TEST_OUT.pdf",
       ["--book", "--theme", th, "--scale", "Harmonic Minor", "Diminished 7th", "-o", f"test_v246_4_theme_{th}_TEST_OUT.pdf"])
      for th in ["light", "grimoire", "dark", "stained-glass", "cathedral", "baroque",
                 "warbeast", "yngwie", "jp86", "doom", "parchment", "blueprint", "ebony", "phosphor"]],
    ("5a_CUSTOM_COLOR_DARKER_ROOT", "test_v246_5a_color_darker_TEST_OUT.pdf",
     ["--book", "--color", "#DC2626:#E2E8F0", "--root-shade", "darker", "--root-shade-amount", "0.246",
      "--scale", "Harmonic Minor", "-o", "test_v246_5a_color_darker_TEST_OUT.pdf"]),
    ("5b_LIGHTER_ROOT_SHADE", "test_v246_5b_lighter_root_TEST_OUT.pdf",
     ["--book", "--theme", "dark", "--root-shade", "lighter", "--root-shade-amount", "0.45",
      "--scale", "Harmonic Minor", "-o", "test_v246_5b_lighter_root_TEST_OUT.pdf"]),
    ("5c_MONO_MODE", "test_v246_5c_mono_TEST_OUT.pdf",
     ["--book", "--mono", "--scale", "Harmonic Minor", "-o", "test_v246_5c_mono_TEST_OUT.pdf"]),
    *[(f"6_NUT_{np.upper().replace('-', '_')}", f"test_v246_6_nut_{np}_TEST_OUT.pdf",
       ["--instrument", "guitar", "--nut-preset", np, "--scale", "Harmonic Minor", "-o", f"test_v246_6_nut_{np}_TEST_OUT.pdf"])
      for np in ["grey", "grey-alt", "alternate", "gold", "brass", "bone",
                 "priest", "jp86", "amber", "genesis", "doom", "emerald"]],
    ("6b_GUITAR_24FRETS_FACETED_STEPS", "test_v246_6b_guitar_24frets_TEST_OUT.pdf",
     ["--book", "--instrument", "guitar", "--per-page", "4", "--extra-frets", "24",
      "--guitar-torus-shape", "faceted", "--torus-labels", "steps", "--rotate", "2",
      "--highlight-side", "left", "--highlight-badge", "-o", "test_v246_6b_guitar_24frets_TEST_OUT.pdf"]),
    ("6c_GUITAR_NO_NUT_INLAYS_NUMBERS_DOT", "test_v246_6c_guitar_minimal_TEST_OUT.pdf",
     ["--instrument", "guitar", "--no-nut", "--no-inlays", "--no-numbers", "--no-root-dot",
      "--torus-labels", "intervals", "--scale", "Harmonic Minor", "-o", "test_v246_6c_guitar_minimal_TEST_OUT.pdf"]),
    ("7a_KEYBOARD_CUSTOM_ROOTS", "test_v246_7a_kbd_custom_roots_TEST_OUT.pdf",
     ["--book", "--instrument", "keyboard", "--per-page", "2", "--keyboard-root", "E",
      "--keyboard-extra-roots", "A", "D", "G", "B", "--keyboard-extra-height", "28",
      "--keyboard-torus-shape", "round", "--keyboard-torus-inner", "30",
      "--scale", "Harmonic Minor", "-o", "test_v246_7a_kbd_custom_roots_TEST_OUT.pdf"]),
    ("7b_KEYBOARD_NO_EXTRA_ROOTS", "test_v246_7b_kbd_single_root_TEST_OUT.pdf",
     ["--instrument", "keyboard", "--no-keyboard-extra-roots", "--scale", "Harmonic Minor",
      "-o", "test_v246_7b_kbd_single_root_TEST_OUT.pdf"]),
    ("7c_KEYBOARD_ALL_12_ROOTS", "test_v246_7c_kbd_all_12_roots_TEST_OUT.pdf",
     ["--book", "--instrument", "keyboard", "--per-page", "1", "--keyboard-all-roots",
      "--scale", "Harmonic Minor", "-o", "test_v246_7c_kbd_all_12_roots_TEST_OUT.pdf"]),
    ("8a_FILTERED_PARTS", "test_v246_8a_filtered_parts_TEST_OUT.pdf",
     ["--book", "--part", "Byzantine", "Japanese", "-o", "test_v246_8a_filtered_parts_TEST_OUT.pdf"]),
    ("8b_ONLY_HIGHLIGHTED", "test_v246_8b_only_highlighted_TEST_OUT.pdf",
     ["--book", "--only-highlighted", "-o", "test_v246_8b_only_highlighted_TEST_OUT.pdf"]),
    ("8c_CUSTOM_HIGHLIGHT_NO_BADGE", "test_v246_8c_custom_highlight_TEST_OUT.pdf",
     ["--instrument", "guitar", "--highlight", "Major (Ionian)", "Lydian", "--no-highlight-badge",
      "--part", "Diatonic", "-o", "test_v246_8c_custom_highlight_TEST_OUT.pdf"]),
    ("8d_NO_HIGHLIGHT", "test_v246_8d_no_highlight_TEST_OUT.pdf",
     ["--instrument", "guitar", "--no-highlight", "--part", "Session Core", "-o", "test_v246_8d_no_highlight_TEST_OUT.pdf"]),
    ("8e_SVG_EXPORT", "svg_v246_exhaustive_TEST_OUT",
     ["--svg", "--svg-dir", "./svg_v246_exhaustive_TEST_OUT", "--part", "Baroque"]),
    ("8f_LIST_SCALES", None, ["--list-scales"]),
    ("8g_LIST_THEMES", None, ["--list-themes"]),
    ("9a_SHADE_TORUS", "test_v246_9a_shade_torus_TEST_OUT.pdf", ["--scale", "Harmonic Minor", "--root-shade-target", "torus", "-o", "test_v246_9a_shade_torus_TEST_OUT.pdf"]),
    ("9b_ATLAS_1PP", "test_v246_9b_atlas_1pp_TEST_OUT.pdf", ["--book", "--theme", "light", "--covers-theme", "grimoire", "--scale", "Harmonic Minor", "--atlas", "-o", "test_v246_9b_atlas_1pp_TEST_OUT.pdf"]),
    ("9c_ATLAS_4PP", "test_v246_9c_atlas_4pp_TEST_OUT.pdf", ["--theme", "grimoire", "--scale", "Phrygian Dominant", "--atlas", "--atlas-per-page", "4", "-o", "test_v246_9c_atlas_4pp_TEST_OUT.pdf"]),
    ("9d_GENESIS_ASM", None, ["--genesis-asm", "test_v246_9d_genesis_TEST_OUT.asm"]),
    ("9e_TRANSITIONS_ONLY", "test_v246_9e_transitions_only_TEST_OUT.pdf", ["--book", "--theme", "light", "--covers-theme", "grimoire", "--transitions-only", "-o", "test_v246_9e_transitions_only_TEST_OUT.pdf"]),
    ("9f_COMBINED_ATLAS_TRANSITIONS", "test_v246_9f_combined_TEST_OUT.pdf", ["--book", "--theme", "light", "--covers-theme", "grimoire", "--scale", "Harmonic Minor", "--atlas", "--atlas-per-page", "4", "--transitions", "-o", "test_v246_9f_combined_TEST_OUT.pdf"]),
]

def count_pdf_pages(path):
    try:
        return len(re.findall(rb"/Type\s*/Page\b", open(path, "rb").read()))
    except Exception:
        return -1

results, passed, failed = [], 0, 0
for name, out_target, cli_args in TESTS:
    t0 = time.time()
    proc = subprocess.run([sys.executable, SCRIPT] + cli_args, capture_output=True, text=True)
    dt = round(time.time() - t0, 2)
    ok = (proc.returncode == 0)
    meta = {}
    if out_target:
        if out_target.endswith(".pdf"):
            exists = os.path.isfile(out_target) and os.path.getsize(out_target) > 0
            ok = ok and exists
            meta = {"bytes": os.path.getsize(out_target) if exists else 0, "pages": count_pdf_pages(out_target) if exists else 0}
        else:
            svgs = sorted(glob.glob(os.path.join(out_target, "*.svg")))
            ok = ok and len(svgs) > 0
            meta = {"svg_count": len(svgs), "svg_files": [os.path.basename(x) for x in svgs]}
    status = "PASS" if ok else "FAIL"
    passed += int(ok); failed += int(not ok)
    rec = {"name": name, "status": status, "rc": proc.returncode, "sec": dt, "args": cli_args,
           "meta": meta, "stdout_tail": proc.stdout.strip().splitlines()[-3:], "stderr": proc.stderr.strip()}
    results.append(rec)
    print(f"[{status}] {name} ({dt}s) {json.dumps(meta)}", flush=True)
    if not ok and proc.stderr.strip():
        print("  ERR:", proc.stderr.strip().splitlines()[-1], flush=True)

summary = {"script": SCRIPT, "total": len(TESTS), "passed": passed, "failed": failed,
           "failures": [r for r in results if r["status"] == "FAIL"], "results": results}
open(REPORT_JSON, "w").write(json.dumps(summary, indent=2))
print("\n=== PARSEABLE_REPORT_START ===", flush=True)
print(json.dumps({"total": passed + failed, "passed": passed, "failed": failed,
                  "failures": [{"name": f["name"], "args": f["args"], "stderr": f["stderr"]} for f in summary["failures"]],
                  "pdfs": {r["name"]: r["meta"] for r in results if r["meta"]}}, separators=(",", ":")), flush=True)
print("=== PARSEABLE_REPORT_END ===", flush=True)
