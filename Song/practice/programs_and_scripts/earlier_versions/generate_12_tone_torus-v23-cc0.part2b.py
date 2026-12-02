def parse_torus_labels(raw_list):
    if not raw_list:
        return {}
    labels = {}
    for token in raw_list:
        t = token.strip().lower()
        if t == "none":
            return {}
        elif t == "all":
            for i in range(12):
                labels[i] = str(i)
        elif t == "inlays":
            for i in (3, 5, 7, 9):
                labels[i] = str(i)
        elif ":" in token:
            k, v = token.split(":", 1)
            labels[int(k) % 12] = v
        else:
            idx = int(token) % 12
            labels[idx] = str(idx)
    return labels


def parse_root_note(note_str):
    t = note_str.strip().lower().replace("♯", "#").replace("♭", "b")
    if t.isdigit():
        return int(t) % 12
    if t in NOTE_TO_SEMI:
        return NOTE_TO_SEMI[t]
    raise ValueError(f"Unknown root note '{note_str}'. Use C, C#, Db, D, Eb, E, F, F#, Gb, G, Ab, A, Bb, B.")


def is_scale_highlighted(scale_name, highlight_queries, exact_default=True):
    if not highlight_queries:
        return False
    s_low = scale_name.strip().lower()
    if exact_default:
        return any(s_low == q.strip().lower() for q in highlight_queries)
    return any(q.strip().lower() in s_low for q in highlight_queries)


def render_front_cover(scales, theme_cfg, args, torus_labels):
    queries = [q.lower() for q in args.cover_scale]
    match = next((s for s in scales if any(q in s[1].lower() for q in queries)), scales[0])
    _, name, subtitle, _, _, on_c, off_c, pcs = match

    eff_on = theme_cfg["active_override"] or on_c
    eff_off = theme_cfg["off_default"] if off_c == "#FFFFFF" else off_c
    if args.cover_color:
        if ":" in args.cover_color:
            eff_on, eff_off = args.cover_color.split(":", 1)
        else:
            eff_on = args.cover_color

    cover_svg = make_torus_svg(
        pcs, eff_on, eff_off, theme_cfg["stroke"], theme_cfg["stroke_width"] * 1.35, theme_cfg["text_muted"],
        rotate_steps=args.cover_rotate, show_root_dot=not args.no_root_dot,
        torus_labels=torus_labels if args.cover_labels else {},
        rotate_labels=not args.no_rotate_torus_labels,
        show_nut=False, shape=args.cover_shape, r_outer=78, r_inner=34, size=310
    )
    cover_img = svg_to_img(cover_svg, alt=f"{name} Cover Emblem")

    inst_desc = {
        "both": "Guitar Single-String Loops &amp; Synth/Piano Keyboard Transpositions",
        "guitar": "Guitar Single-String Loops &amp; Chromatic Torus Diagrams",
        "keyboard": "Synth/Piano Faceted Torus &amp; Black-Key Transposition Loops",
    }[args.instrument]

    sub_text = args.subtitle or inst_desc
    return f"""
    <div class="page cover-page">
        <div class="cover-frame">
            <div class="cover-kicker">CC0 1.0 UNIVERSAL PUBLIC DOMAIN EDITION</div>
            <div class="cover-title">{args.title}</div>
            <div class="cover-sub">{sub_text}</div>
            <div class="cover-emblem">{cover_img}</div>
            <div class="cover-caption">Cover Emblem: <strong>{name}</strong> &mdash; {subtitle}</div>
            <div class="cover-footer">
                <span>48 Scales, Modes &amp; Baroque Arpeggios</span>
                <span>&bull;</span>
                <span>Theme: {args.theme.upper()}</span>
            </div>
        </div>
    </div>
    """


def render_back_cover(scales, theme_cfg, args, torus_labels):
    queries = [q.lower() for q in args.back_scale]
    match = next((s for s in scales if any(q in s[1].lower() for q in queries)), scales[0])
    _, name, subtitle, degrees, intervals, on_c, off_c, pcs = match

    eff_on = theme_cfg["active_override"] or on_c
    eff_off = theme_cfg["off_default"] if off_c == "#FFFFFF" else off_c
    if args.back_color:
        if ":" in args.back_color:
            eff_on, eff_off = args.back_color.split(":", 1)
        else:
            eff_on = args.back_color

    back_root_semi = parse_root_note(args.back_keyboard_root)
    back_root_lbl = SEMI_TO_LABEL[back_root_semi]

    t_shape = "faceted" if "faceted" in args.back_layout else "round"
    t_inner = args.keyboard_torus_inner if t_shape == "faceted" else args.guitar_torus_inner
    torus_svg = make_torus_svg(
        pcs, eff_on, eff_off, theme_cfg["stroke"], theme_cfg["stroke_width"], theme_cfg["text_muted"],
        rotate_steps=args.back_rotate, show_root_dot=not args.no_root_dot,
        torus_labels={}, shape=t_shape, r_outer=78, r_inner=t_inner, size=168
    )
    torus_img = svg_to_img(torus_svg, alt=f"{name} Back Torus")

    if "piano" in args.back_layout:
        strip_svg = make_keyboard_svg(
            pcs, eff_on, eff_off, theme_cfg["black_key_off"],
            theme_cfg["stroke"], theme_cfg["stroke_width"],
            theme_cfg["text_main"], theme_cfg["text_muted"],
            root_semi=back_root_semi, root_label=back_root_lbl,
            extra_keys=args.extra_frets, show_root_dot=not args.no_root_dot,
            show_numbers=not args.no_numbers,
            root_shade_mode="darker", root_shade_amount=args.root_shade_amount,
            white_h=44.0, soft_tint=False
        )
    else:
        strip_svg = make_strip_svg(
            pcs, eff_on, eff_off, theme_cfg["stroke"], theme_cfg["stroke_width"],
            theme_cfg["text_main"], theme_cfg["text_muted"],
            fret_w=args.fret_width, extra_frets=args.extra_frets,
            show_root_dot=not args.no_root_dot, show_numbers=not args.no_numbers,
            show_inlays=not args.no_inlays, zero_marker=args.zero_marker,
            show_nut=True, nut_style=args.nut_style,
            nut_color=NUT_PRESETS.get(args.nut_preset, ["#64748B"])[0]
        )
    strip_img = svg_to_img(strip_svg, alt=f"{name} Back Strip")

    show_torus = args.back_layout in ("faceted-piano", "faceted", "round-strip")
    show_strip = args.back_layout in ("faceted-piano", "piano", "round-strip")

    graphic_block = f"""
    <div class="back-showcase">
        <div class="back-showcase-head">
            Back Emblem: <strong>{name}</strong> (Root: {back_root_lbl}) &mdash; <span>{degrees}</span>
        </div>
        <div class="back-showcase-row">
            {f'<div class="back-torus">{torus_img}</div>' if show_torus else ''}
            {f'<div class="back-strip">{strip_img}</div>' if show_strip else ''}
        </div>
    </div>
    """

    info_block = f"""
    <div class="back-info">
        <div class="back-heading">About This Compendium</div>
        <p class="back-p">
            This reference maps all 12 chromatic pitch classes onto a closed circular torus alongside
            unrolled linear loops for both single-string guitar/bass and piano/synthesizer keyboards.
            Active scale tones are highlighted in color while the dashed boundary at step 12 marks
            the seamless octave wrap-around.
        </p>
        <div class="back-grid">
            <div class="back-box">
                <div class="back-box-title">Compendium Sections</div>
                <ul>
                    <li><strong>Part 1:</strong> Recording Session Core (7 Scales &amp; Dim7)</li>
                    <li><strong>Part 2:</strong> Byzantine, Arabic &amp; Exotic Modes (10)</li>
                    <li><strong>Part 3:</strong> Essential Diatonic &amp; Pentatonics (7)</li>
                    <li><strong>Part 4:</strong> World &amp; Japanese Pentatonics (5)</li>
                    <li><strong>Part 5:</strong> Complete Melodic Minor Family (7)</li>
                    <li><strong>Part 6:</strong> Symmetrical, Bebop &amp; Mystic Loops (6)</li>
                    <li><strong>Part 7:</strong> Baroque &amp; Cathedral Arpeggios (6)</li>
                </ul>
            </div>
            <div class="back-box">
                <div class="back-box-title">Interval &amp; Symbol Legend</div>
                <ul>
                    <li><strong>H / W:</strong> Half-Step (1 fret) / Whole-Step (2 frets)</li>
                    <li><strong>m3 / M3 / Aug2:</strong> 3 / 4 / 3 semitone step intervals</li>
                    <li><strong>&bull; (Dot):</strong> Root pitch class 0 anchor</li>
                    <li><strong>Vertical Bar:</strong> Guitar nut boundary (fret 0 | 1)</li>
                    <li><strong>Edge Tab:</strong> Core recording session scale marker</li>
                </ul>
            </div>
        </div>
        <div class="back-cli">
            <strong>Regenerate on Devuan Linux (CC0 Public Domain):</strong><br/>
            <code>python3 generate_12_tone_torus-v23-cc0.py --book --theme {args.theme}</code>
        </div>
    </div>
    """

    if args.back_graphic_pos == "top":
        inner = graphic_block + info_block
    elif args.back_graphic_pos == "middle":
        inner = info_block + graphic_block
    else:
        inner = info_block + '<div class="back-spacer"></div>' + graphic_block

    return f"""
    <div class="page back-page">
        <div class="back-frame">{inner}</div>
    </div>
    """


def render_instrument_pages(scales, theme_cfg, args, torus_labels, mode="guitar", start_page=1, total_pages=16):
    pages = []
    per_page = 1 if (mode == "keyboard" and args.keyboard_all_roots) else args.per_page
    keep_unrot = {s.lower() for s in args.keep_unrotated}
    nut_palette = NUT_PRESETS.get(args.nut_preset, NUT_PRESETS["grey"])

    if args.highlight_color == "auto":
        hl_default_col = theme_cfg["highlight_auto"]
    elif args.highlight_color == "scale":
        hl_default_col = None
    else:
        hl_default_col = args.highlight_color

    primary_kb_semi = parse_root_note(args.keyboard_root)
    primary_kb_label = SEMI_TO_LABEL[primary_kb_semi]

    if mode == "keyboard":
        if args.keyboard_all_roots:
            extra_kb_semis = [s for s in range(12) if s != primary_kb_semi]
        elif args.no_keyboard_extra_roots:
            extra_kb_semis = []
        else:
            extra_kb_semis = [parse_root_note(r) for r in args.keyboard_extra_roots]
    else:
        extra_kb_semis = []

    for page_idx in range(0, len(scales), per_page):
        chunk = scales[page_idx:page_idx + per_page]
        cards_html = []

        for local_i, (section, name, subtitle, degrees, intervals, on_c, off_c, pcs) in enumerate(chunk):
            global_i = page_idx + local_i

            eff_on = theme_cfg["active_override"] or on_c
            eff_off = theme_cfg["off_default"] if off_c == "#FFFFFF" else off_c
            if args.color:
                if ":" in args.color:
                    eff_on, eff_off = args.color.split(":", 1)
                else:
                    eff_on = args.color

            is_hl = is_scale_highlighted(name, args.highlight_list, exact_default=args.highlight_exact)
            hl_col = eff_on if hl_default_col is None else hl_default_col

            card_style = ""
            if is_hl and args.highlight_side == "right":
                card_style = f' style="border-right: 5px solid {hl_col};"'
            elif is_hl and args.highlight_side == "left":
                card_style = f' style="border-left: 5px solid {hl_col};"'

            hl_badge = (
                f' <span class="core-badge" style="color:{hl_col};border-color:{hl_col};">&#9733; CORE</span>'
                if (is_hl and args.highlight_badge) else ""
            )

            base_nut = args.nut_color or nut_palette[global_i % len(nut_palette)]
            t_nut_col = args.torus_nut_color or base_nut
            s_nut_col = args.strip_nut_color or base_nut

            if mode == "guitar":
                rot = 0 if (not args.rotate_all and any(k in name.lower() for k in keep_unrot)) else args.rotate_torus
                t_shape = "round"
                t_inner = args.guitar_torus_inner
                t_nut = args.nut_target in ("torus", "both")
                t_labels = torus_labels
                t_shade = args.torus_root_shade if args.torus_root_shade else (
                    args.root_shade_mode if args.root_shade_target in ("torus", "both") else "none"
                )
                s_shade = args.strip_root_shade if args.strip_root_shade else (
                    args.root_shade_mode if args.root_shade_target in ("strip", "both") else "none"
                )
                right_svg = make_strip_svg(
                    pcs, eff_on, eff_off, theme_cfg["stroke"], theme_cfg["stroke_width"],
                    theme_cfg["text_main"], theme_cfg["text_muted"],
                    fret_w=args.fret_width, extra_frets=args.extra_frets,
                    show_root_dot=not args.no_root_dot, show_numbers=not args.no_numbers,
                    show_inlays=not args.no_inlays, zero_marker=args.zero_marker,
                    show_nut=args.nut_target in ("strip", "both"), nut_style=args.nut_style,
                    nut_color=s_nut_col, root_shade_mode=s_shade, root_shade_amount=args.root_shade_amount
                )
                right_visual = svg_to_img(right_svg, alt=f"{name} Fretboard Strip")
                right_label = "Unrolled Single-String Loop (0 = Open Root, 1–11 = Frets, 12+ = Octave Loop)"
                sec_prefix = section
            else:
                rot = args.keyboard_rotate_torus
                t_shape = args.keyboard_torus_shape
                t_inner = args.keyboard_torus_inner
                t_nut = False
                t_labels = {} if args.no_keyboard_torus_labels else torus_labels
                t_shade = "none"
                s_shade = args.strip_root_shade if args.strip_root_shade else (
                    args.root_shade_mode if args.root_shade_target in ("strip", "both") else "none"
                )

                kb_imgs = []
                show_lbl = bool(extra_kb_semis)
                main_kb_svg = make_keyboard_svg(
                    pcs, eff_on, eff_off, theme_cfg["black_key_off"],
                    theme_cfg["stroke"], theme_cfg["stroke_width"],
                    theme_cfg["text_main"], theme_cfg["text_muted"],
                    root_semi=primary_kb_semi,
                    root_label=primary_kb_label if show_lbl else None,
                    extra_keys=args.extra_frets, show_root_dot=not args.no_root_dot,
                    show_numbers=not args.no_numbers,
                    root_shade_mode=s_shade, root_shade_amount=args.root_shade_amount,
                    white_h=args.keyboard_height, soft_tint=False
                )
                kb_imgs.append(f'<div class="kb-row">{svg_to_img(main_kb_svg, alt=f"{name} Keyboard {primary_kb_label}")}</div>')

                extra_h = 34.0 if args.keyboard_all_roots else args.keyboard_extra_height
                for ex_semi in extra_kb_semis:
                    ex_lbl = SEMI_TO_LABEL[ex_semi]
                    ex_svg = make_keyboard_svg(
                        pcs, eff_on, eff_off, theme_cfg["black_key_off"],
                        theme_cfg["stroke"], theme_cfg["stroke_width"],
                        theme_cfg["text_main"], theme_cfg["text_muted"],
                        root_semi=ex_semi, root_label=ex_lbl,
                        extra_keys=args.extra_frets, show_root_dot=False,
                        show_numbers=not args.no_numbers,
                        root_shade_mode=s_shade, root_shade_amount=args.root_shade_amount,
                        white_h=extra_h, soft_tint=True
                    )
                    kb_imgs.append(f'<div class="kb-row">{svg_to_img(ex_svg, alt=f"{name} Keyboard {ex_lbl}")}</div>')

                right_visual = "".join(kb_imgs)
                if extra_kb_semis:
                    ex_names = ", ".join(SEMI_TO_LABEL[s] for s in extra_kb_semis)
                    right_label = f"Unrolled Keyboard Loop (Top: {primary_kb_label} Root &bull; Below: {ex_names} Black-Key Shifts)"
                else:
                    right_label = f"Unrolled Keyboard Loop ({primary_kb_label} = Root Key 0, 1–11 = Octave, 12+ = Loop)"
                sec_prefix = f"Keyboard Edition — {section}"

            torus_svg = make_torus_svg(
                pcs, eff_on, eff_off, theme_cfg["stroke"], theme_cfg["stroke_width"], theme_cfg["text_muted"],
                rotate_steps=rot, show_root_dot=not args.no_root_dot,
                torus_labels=t_labels, rotate_labels=not args.no_rotate_torus_labels,
                show_nut=t_nut, nut_color=t_nut_col,
                root_shade_mode=t_shade, root_shade_amount=args.root_shade_amount,
                shape=t_shape, r_outer=78, r_inner=t_inner
            )
            torus_img = svg_to_img(torus_svg, alt=f"{name} Torus")

            cards_html.append(f"""
            <div class="card"{card_style}>
                <div class="torus-box">{torus_img}</div>
                <div class="info-box">
                    <div class="section-tag">{sec_prefix}{hl_badge}</div>
                    <div class="scale-title">{name}</div>
                    <div class="scale-sub">{subtitle}</div>
                    <div class="strip-label">{right_label}</div>
                    <div class="strip-box">{right_visual}</div>
                    <div class="meta-row">
                        <span><strong>Degrees:</strong> {degrees}</span>
                        <span><strong>Steps:</strong> {intervals}</span>
                    </div>
                </div>
            </div>
            """)

        curr_page = start_page + (page_idx // per_page)
        header_label = (
            "12-Tone Torus &amp; Single-String Loop Compendium — Guitar Edition (CC0)"
            if mode == "guitar" else
            "12-Tone Faceted Torus &amp; Keyboard Loop Compendium — Synth/Piano Edition (CC0)"
        )
        pages.append(f"""
        <div class="page">
            <div class="header">
                <span>{header_label}</span>
                <span>Page {curr_page} of {total_pages}</span>
            </div>
            <div>{"".join(cards_html)}</div>
        </div>
        """)

    return pages


def build_html(scales, theme_cfg, args, torus_labels):
    per_page = args.per_page
    kb_per_page = 1 if args.keyboard_all_roots else per_page

    g_pages_count = math.ceil(len(scales) / per_page) if args.instrument in ("both", "guitar") else 0
    k_pages_count = math.ceil(len(scales) / kb_per_page) if args.instrument in ("both", "keyboard") else 0
    total_content_pages = g_pages_count + k_pages_count

    pages = []
    if args.cover:
        pages.append(render_front_cover(scales, theme_cfg, args, torus_labels))

    if args.instrument == "both":
        pages.extend(render_instrument_pages(scales, theme_cfg, args, torus_labels, "guitar", 1, total_content_pages))
        pages.extend(render_instrument_pages(scales, theme_cfg, args, torus_labels, "keyboard", g_pages_count + 1, total_content_pages))
    elif args.instrument == "guitar":
        pages.extend(render_instrument_pages(scales, theme_cfg, args, torus_labels, "guitar", 1, total_content_pages))
    else:
        pages.extend(render_instrument_pages(scales, theme_cfg, args, torus_labels, "keyboard", 1, total_content_pages))

    if args.back_cover:
        pages.append(render_back_cover(scales, theme_cfg, args, torus_labels))

    pad = "9px 13px" if per_page >= 4 else "10px 14px"
    gap = "9px" if per_page >= 4 else "11px"

    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  @page {{ size: letter portrait; margin: 0.34in; background: {theme_cfg['page_bg']}; }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    margin: 0; padding: 0; background: {theme_cfg['page_bg']}; color: {theme_cfg['text_main']};
  }}
  .page {{ page-break-after: always; }}
  .page:last-child {{ page-break-after: auto; }}
  .header {{
    display: flex; justify-content: space-between; align-items: center;
    border-bottom: 2px solid {theme_cfg['card_border']}; padding-bottom: 4px; margin-bottom: 9px;
    font-size: 10px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em;
    color: {theme_cfg['text_muted']};
  }}
  .card {{
    border: 1.5px solid {theme_cfg['card_border']}; border-radius: 10px;
    padding: {pad}; margin-bottom: {gap}; background: {theme_cfg['card_bg']};
    display: flex; align-items: center; gap: 14px; break-inside: avoid;
  }}
  .torus-box {{ flex: 0 0 196px; display: flex; justify-content: center; align-items: center; }}
  .info-box {{ flex: 1; }}
  .section-tag {{ font-size: 8.8px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; color: {theme_cfg['text_muted']}; }}
  .core-badge {{
    display: inline-block; margin-left: 6px; padding: 0px 5px; border: 1px solid;
    border-radius: 4px; font-size: 8px; font-weight: 800; letter-spacing: 0.05em;
  }}
  .scale-title {{ font-size: 18px; font-weight: 800; color: {theme_cfg['text_main']}; line-height: 1.15; }}
  .scale-sub {{ font-size: 11px; color: {theme_cfg['text_sub']}; margin-bottom: 4px; }}
  .strip-label {{ font-size: 8.8px; font-weight: 600; color: {theme_cfg['text_muted']}; margin-bottom: 2px; }}
  .strip-box {{ margin-bottom: 4px; }}
  .kb-row {{ margin-bottom: 2px; line-height: 0; }}
  .meta-row {{ display: flex; flex-direction: column; gap: 1px; font-size: 10.5px; color: {theme_cfg['text_main']}; }}

  /* Front & Back Cover Styling */
  .cover-frame, .back-frame {{
    border: 2.5px solid {theme_cfg['card_border']}; border-radius: 14px;
    background: {theme_cfg['card_bg']}; padding: 34px 32px;
    height: 9.55in; box-sizing: border-box;
    display: flex; flex-direction: column; justify-content: space-between;
  }}
  .cover-frame {{ align-items: center; text-align: center; }}
  .cover-kicker {{ font-size: 11px; font-weight: 800; letter-spacing: 0.14em; color: {theme_cfg['text_muted']}; }}
  .cover-title {{ font-size: 34px; font-weight: 900; line-height: 1.15; color: {theme_cfg['text_main']}; margin-top: 10px; }}
  .cover-sub {{ font-size: 15px; font-weight: 500; color: {theme_cfg['text_sub']}; max-width: 520px; }}
  .cover-emblem {{ margin: 18px 0; }}
  .cover-caption {{ font-size: 13px; color: {theme_cfg['text_main']}; }}
  .cover-footer {{
    width: 100%; border-top: 1.5px solid {theme_cfg['card_border']}; padding-top: 12px;
    display: flex; justify-content: center; gap: 14px;
    font-size: 11px; font-weight: 700; color: {theme_cfg['text_muted']}; text-transform: uppercase;
  }}
  .back-spacer {{ flex: 1; }}
  .back-heading {{ font-size: 20px; font-weight: 800; color: {theme_cfg['text_main']}; margin-bottom: 6px; }}
  .back-p {{ font-size: 12px; line-height: 1.5; color: {theme_cfg['text_sub']}; margin: 0 0 14px 0; }}
  .back-grid {{ display: flex; gap: 16px; margin-bottom: 14px; }}
  .back-box {{
    flex: 1; border: 1px solid {theme_cfg['card_border']}; border-radius: 8px;
    padding: 10px 12px; background: {theme_cfg['page_bg']};
  }}
  .back-box-title {{ font-size: 11px; font-weight: 800; text-transform: uppercase; color: {theme_cfg['text_muted']}; margin-bottom: 6px; }}
  .back-box ul {{ margin: 0; padding-left: 16px; font-size: 10.5px; line-height: 1.55; color: {theme_cfg['text_main']}; }}
  .back-cli {{
    border: 1px solid {theme_cfg['card_border']}; border-radius: 8px; padding: 10px 12px;
    background: {theme_cfg['page_bg']}; font-size: 11px; color: {theme_cfg['text_main']};
  }}
  .back-showcase {{
    border: 1.5px solid {theme_cfg['card_border']}; border-radius: 10px;
    padding: 14px 16px; background: {theme_cfg['page_bg']};
  }}
  .back-showcase-head {{ font-size: 12px; color: {theme_cfg['text_main']}; margin-bottom: 10px; }}
  .back-showcase-row {{ display: flex; align-items: center; gap: 16px; }}
  .back-torus {{ flex: 0 0 168px; }}
  .back-strip {{ flex: 1; }}
</style>
</head>
<body>{"".join(pages)}</body>
</html>"""


def main():
    epilog_text = """
DEVUAN LINUX EXAMPLES:
  # 1. Default 32-page dual-instrument guide (Guitar + Keyboard with F# & Bb shifts):
  python3 generate_12_tone_torus-v23-cc0.py

  # 2. Full book with front cover (Diminished 7th cross) & back cover (Harmonic Minor piano):
  python3 generate_12_tone_torus-v23-cc0.py --book --theme stained-glass -o stained_glass_book.pdf

  # 3. Keyboard-only edition anchored on F# with all 5 black-key transposition rows:
  python3 generate_12_tone_torus-v23-cc0.py --instrument keyboard --keyboard-root F# \
      --keyboard-extra-roots C# Eb F# Ab Bb -o keyboard_black_keys.pdf

  # 4. Full 12-key transposition atlas (1 scale per page across all 12 roots):
  python3 generate_12_tone_torus-v23-cc0.py --instrument keyboard --keyboard-all-roots -o kb_atlas.pdf

  # 5. Print only your highlighted recording session core scales:
  python3 generate_12_tone_torus-v23-cc0.py --only-highlighted -o session_core.pdf
"""
    parser = argparse.ArgumentParser(
        prog="generate_12_tone_torus-v23-cc0.py",
        description="12-Tone Torus & Dual-Instrument Loop Compendium Generator (CC0 1.0 Public Domain)",
        epilog=epilog_text,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    g_out = parser.add_argument_group("Output & Edition Selection")
    g_out.add_argument("-o", "--out", default="12_tone_torus_comprehensive_guide.pdf", help="Output PDF path")
    g_out.add_argument("--instrument", default="both", choices=["both", "guitar", "keyboard"],
                       help="Sections to generate: both, guitar, or keyboard (default: both)")
    g_out.add_argument("--per-page", type=int, default=3, help="Cards per page (default: 3)")
    g_out.add_argument("--svg", action="store_true", help="Also export standalone SVG files")
    g_out.add_argument("--svg-dir", default="torus_svgs", help="Directory for standalone SVGs")

    g_theme = parser.add_argument_group("Themes & Color Overrides")
    g_theme.add_argument("--theme", default="light", choices=sorted(THEMES.keys()), help="Visual theme preset (default: light)")
    g_theme.add_argument("--list-themes", action="store_true", help="List all 13 built-in visual themes and exit")
    g_theme.add_argument("--page-bg", help="Override page background hex")
    g_theme.add_argument("--card-bg", help="Override card background hex")
    g_theme.add_argument("--card-border", help="Override card border hex")
    g_theme.add_argument("--text-color", help="Override primary text hex")
    g_theme.add_argument("--color", help="Override ACTIVE[:INACTIVE] hex colors across all scales")

    g_scale = parser.add_argument_group("Scale Filtering & Session Highlights")
    g_scale.add_argument("--scale", nargs="+", help="Filter scales by partial name (e.g. --scale Harmonic Phrygian)")
    g_scale.add_argument("--list-scales", action="store_true", help="List all 48 scales/arpeggios and exit")
    g_scale.add_argument("--highlight", nargs="*", default=None,
                         help="Custom scale names to highlight (default: built-in recording session core)")
    g_scale.add_argument("--no-highlight", action="store_true", help="Disable session highlight edge bars")
    g_scale.add_argument("--only-highlighted", action="store_true", help="Render only highlighted session scales")
    g_scale.add_argument("--highlight-side", default="right", choices=["right", "left", "none"],
                         help="Card edge for highlight bar (default: right)")
    g_scale.add_argument("--highlight-color", default="auto",
                         help="Highlight bar color: 'auto' (subtle grey), 'scale', or hex (default: auto)")
    g_scale.add_argument("--highlight-badge", action="store_true", help="Show '★ CORE' text badge next to section title")

    g_torus = parser.add_argument_group("Guitar & Keyboard Torus Geometry")
    g_torus.add_argument("--rotate-torus", type=int, default=-1, help="Guitar torus step rotation (default: -1)")
    g_torus.add_argument("--keyboard-rotate-torus", type=int, default=0, help="Keyboard torus step rotation (default: 0)")
    g_torus.add_argument("--keyboard-torus-shape", default="faceted", choices=["faceted", "round"],
                         help="Keyboard torus shape: faceted dodecagon or round (default: faceted)")
    g_torus.add_argument("--guitar-torus-inner", type=float, default=34.0, help="Guitar torus inner radius (default: 34.0)")
    g_torus.add_argument("--keyboard-torus-inner", type=float, default=45.0, help="Keyboard torus inner radius (default: 45.0)")
    g_torus.add_argument("--keep-unrotated", nargs="*", default=["Diminished 7th Arpeggio"], help="Scales kept unrotated")
    g_torus.add_argument("--rotate-all", action="store_true", help="Rotate all scales including exceptions")
    g_torus.add_argument("--no-root-dot", action="store_true", help="Hide root indicator dot")
    g_torus.add_argument("--torus-labels", nargs="*", default=["1"], help="Torus external labels (1, inlays, all, none)")
    g_torus.add_argument("--no-keyboard-torus-labels", action="store_true", help="Hide external labels on keyboard torus")
    g_torus.add_argument("--no-rotate-torus-labels", action="store_true", help="Keep torus numbers upright")

    g_strip = parser.add_argument_group("Guitar Fretboard & Piano Keyboard Loops")
    g_strip.add_argument("--fret-width", type=float, default=30.0, help="Guitar strip fret width in px (default: 30.0)")
    g_strip.add_argument("--extra-frets", type=int, default=4, help="Ghosted octave continuation steps (default: 4)")
    g_strip.add_argument("--no-numbers", action="store_true", help="Hide step numbers beneath strips")
    g_strip.add_argument("--no-inlays", action="store_true", help="Hide guitar fretboard inlay dots")
    g_strip.add_argument("--zero-marker", default="dots", choices=["dots", "bar", "none"], help="Open-string 0 marker")
    g_strip.add_argument("--keyboard-root", default="C", help="Primary piano strip root note (default: C)")
    g_strip.add_argument("--keyboard-extra-roots", nargs="*", default=["F#", "Bb"],
                         help="Extra shifted-root piano rows below primary row (default: F# Bb)")
    g_strip.add_argument("--no-keyboard-extra-roots", action="store_true", help="Hide extra shifted-root piano rows")
    g_strip.add_argument("--keyboard-all-roots", action="store_true",
                         help="1-card-per-page Keyboard Atlas showing all 12 chromatic roots")
    g_strip.add_argument("--keyboard-height", type=float, default=42.0, help="Primary piano strip height in px (default: 42.0)")
    g_strip.add_argument("--keyboard-extra-height", type=float, default=35.0,
                         help="Extra shifted piano strip height in px (default: 35.0)")

    g_nut = parser.add_argument_group("Nut Markers & Root 0 Shading")
    g_nut.add_argument("--nut-target", default="strip", choices=["none", "torus", "strip", "both"], help="Where to show nut")
    g_nut.add_argument("--nut-style", default="outside", choices=["outside", "over"], help="Strip nut style")
    g_nut.add_argument("--nut-preset", default=None, choices=sorted(NUT_PRESETS.keys()), help="Nut color preset")
    g_nut.add_argument("--list-nut-presets", action="store_true", help="List all nut color presets and exit")
    g_nut.add_argument("--nut-color", help="Shared custom nut hex color")
    g_nut.add_argument("--torus-nut-color", help="Custom nut hex color for torus only")
    g_nut.add_argument("--strip-nut-color", help="Custom nut hex color for strip only")
    g_nut.add_argument("--root-shade-target", default="strip", choices=["none", "strip", "torus", "both"],
                       help="Where to shade root 0 (default: strip)")
    g_nut.add_argument("--root-shade-mode", default="darker", choices=["darker", "lighter"],
                       help="Root 0 shading direction (default: darker)")
    g_nut.add_argument("--root-shade-amount", type=float, default=0.24,
                       help="Root 0 shading intensity 0.0-0.85 (default: 0.24)")
    g_nut.add_argument("--torus-root-shade", choices=["none", "darker", "lighter"],
                       help="Independent root 0 shade override for torus")
    g_nut.add_argument("--strip-root-shade", choices=["none", "darker", "lighter"],
                       help="Independent root 0 shade override for strip")

    g_book = parser.add_argument_group("Front & Back Book Covers")
    g_book.add_argument("--book", action="store_true", help="Enable both front cover and back cover")
    g_book.add_argument("--cover", action="store_true", help="Include front cover page")
    g_book.add_argument("--back-cover", action="store_true", help="Include back cover page")
    g_book.add_argument("--title", default="12-Tone Torus &amp; Loop Compendium", help="Front cover main title")
    g_book.add_argument("--subtitle", default=None, help="Front cover subtitle override")
    g_book.add_argument("--cover-scale", nargs="+", default=["Diminished 7th Arpeggio"],
                        help="Scale featured on front cover (default: Diminished 7th Arpeggio)")
    g_book.add_argument("--cover-rotate", type=int, default=0, help="Front cover torus step rotation (default: 0)")
    g_book.add_argument("--cover-shape", default="round", choices=["round", "faceted"], help="Front cover torus shape")
    g_book.add_argument("--cover-color", help="Front cover ACTIVE[:INACTIVE] hex color override")
    g_book.add_argument("--cover-labels", action="store_true", help="Show external numbers on front cover torus")
    g_book.add_argument("--back-scale", nargs="+", default=["Harmonic Minor"],
                        help="Scale featured on back cover (default: Harmonic Minor)")
    g_book.add_argument("--back-layout", default="faceted-piano",
                        choices=["faceted-piano", "faceted", "piano", "round-strip"],
                        help="Back cover graphic layout (default: faceted-piano)")
    g_book.add_argument("--back-rotate", type=int, default=0, help="Back cover torus rotation (default: 0)")
    g_book.add_argument("--back-color", help="Back cover ACTIVE[:INACTIVE] hex color override")
    g_book.add_argument("--back-keyboard-root", default="C", help="Back cover piano strip root note (default: C)")
    g_book.add_argument("--back-graphic-pos", default="bottom", choices=["bottom", "middle", "top"],
                        help="Vertical position of graphic on back cover (default: bottom)")

    g_blank = parser.add_argument_group("Blank Practice Worksheets")
    g_blank.add_argument("--blank", action="store_true", help="Generate blank practice worksheets")
    g_blank.add_argument("--blank-pages", type=int, default=1, help="Number of blank worksheet pages")

    args = parser.parse_args()

    if args.book:
        args.cover = True
        args.back_cover = True

    if args.no_highlight:
        args.highlight_list = []
        args.highlight_exact = True
    elif args.highlight is not None:
        args.highlight_list = args.highlight
        args.highlight_exact = False
    else:
        args.highlight_list = DEFAULT_SESSION_HIGHLIGHTS
        args.highlight_exact = True

    if args.list_themes:
        for k, v in sorted(THEMES.items()):
            print(f"{k:15s} - {v['desc']}")
        return

    if args.list_nut_presets:
        for k, v in sorted(NUT_PRESETS.items()):
            print(f"{k:12s} - {', '.join(v)}")
        return

    if args.list_scales:
        for i, (_, name, _, _, _, _, _, pcs) in enumerate(SCALES, 1):
            star = " *" if is_scale_highlighted(name, args.highlight_list, exact_default=args.highlight_exact) else ""
            print(f"{i:2d}. {name:28s} {pcs}{star}")
        return

    theme_cfg = dict(THEMES[args.theme])
    if args.page_bg:
        theme_cfg["page_bg"] = args.page_bg
    if args.card_bg:
        theme_cfg["card_bg"] = args.card_bg
    if args.card_border:
        theme_cfg["card_border"] = args.card_border
    if args.text_color:
        theme_cfg["text_main"] = args.text_color
    if args.nut_preset is None:
        args.nut_preset = theme_cfg["nut_preset"]

    if args.blank:
        selected = [
            ("Custom Scale / Mode Worksheet", "________________________________________",
             "Notes / Tuning: ________________________", "_____________________", "_____________________",
             theme_cfg["off_default"], theme_cfg["off_default"], [])
        ] * (args.per_page * args.blank_pages)
    else:
        selected = SCALES
        if args.scale:
            queries = [q.lower() for q in args.scale]
            selected = [s for s in selected if any(q in s[1].lower() for q in queries)]
        if args.only_highlighted:
            selected = [
                s for s in selected
                if is_scale_highlighted(s[1], args.highlight_list, exact_default=args.highlight_exact)
            ]
        if not selected:
            print("No matching scales found.")
            return

    torus_labels = parse_torus_labels(args.torus_labels)

    if args.svg:
        os.makedirs(args.svg_dir, exist_ok=True)
        nut_palette = NUT_PRESETS.get(args.nut_preset, NUT_PRESETS["grey"])
        primary_kb_semi = parse_root_note(args.keyboard_root)
        for idx, (_, name, _, _, _, on_c, off_c, pcs) in enumerate(selected):
            slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
            eff_on = theme_cfg["active_override"] or on_c
            eff_off = theme_cfg["off_default"] if off_c == "#FFFFFF" else off_c
            if args.color:
                eff_on, eff_off = args.color.split(":", 1) if ":" in args.color else (args.color, eff_off)
            base_nut = args.nut_color or nut_palette[idx % len(nut_palette)]
            t_shade = args.torus_root_shade or (args.root_shade_mode if args.root_shade_target in ("torus", "both") else "none")
            s_shade = args.strip_root_shade or (args.root_shade_mode if args.root_shade_target in ("strip", "both") else "none")

            if args.instrument in ("both", "guitar"):
                t_svg = make_torus_svg(
                    pcs, eff_on, eff_off, theme_cfg["stroke"], theme_cfg["stroke_width"], theme_cfg["text_muted"],
                    rotate_steps=args.rotate_torus, show_root_dot=not args.no_root_dot,
                    torus_labels=torus_labels, rotate_labels=not args.no_rotate_torus_labels,
                    show_nut=args.nut_target in ("torus", "both"), nut_color=args.torus_nut_color or base_nut,
                    root_shade_mode=t_shade, root_shade_amount=args.root_shade_amount,
                    shape="round", r_outer=78, r_inner=args.guitar_torus_inner
                )
                s_svg = make_strip_svg(
                    pcs, eff_on, eff_off, theme_cfg["stroke"], theme_cfg["stroke_width"],
                    theme_cfg["text_main"], theme_cfg["text_muted"],
                    fret_w=args.fret_width, extra_frets=args.extra_frets,
                    show_root_dot=not args.no_root_dot, show_numbers=not args.no_numbers,
                    show_inlays=not args.no_inlays, zero_marker=args.zero_marker,
                    show_nut=args.nut_target in ("strip", "both"), nut_style=args.nut_style,
                    nut_color=args.strip_nut_color or base_nut,
                    root_shade_mode=s_shade, root_shade_amount=args.root_shade_amount
                )
                with open(os.path.join(args.svg_dir, f"{slug}_guitar_torus.svg"), "w") as f:
                    f.write(t_svg)
                with open(os.path.join(args.svg_dir, f"{slug}_guitar_strip.svg"), "w") as f:
                    f.write(s_svg)

            if args.instrument in ("both", "keyboard"):
                kt_svg = make_torus_svg(
                    pcs, eff_on, eff_off, theme_cfg["stroke"], theme_cfg["stroke_width"], theme_cfg["text_muted"],
                    rotate_steps=args.keyboard_rotate_torus, show_root_dot=not args.no_root_dot,
                    torus_labels={} if args.no_keyboard_torus_labels else torus_labels,
                    rotate_labels=not args.no_rotate_torus_labels,
                    show_nut=False, root_shade_mode="none",
                    shape=args.keyboard_torus_shape, r_outer=78, r_inner=args.keyboard_torus_inner
                )
                ks_svg = make_keyboard_svg(
                    pcs, eff_on, eff_off, theme_cfg["black_key_off"],
                    theme_cfg["stroke"], theme_cfg["stroke_width"],
                    theme_cfg["text_main"], theme_cfg["text_muted"],
                    root_semi=primary_kb_semi, extra_keys=args.extra_frets,
                    show_root_dot=not args.no_root_dot, show_numbers=not args.no_numbers,
                    root_shade_mode=s_shade, root_shade_amount=args.root_shade_amount,
                    white_h=args.keyboard_height, soft_tint=False
                )
                with open(os.path.join(args.svg_dir, f"{slug}_keyboard_torus.svg"), "w") as f:
                    f.write(kt_svg)
                with open(os.path.join(args.svg_dir, f"{slug}_keyboard_strip.svg"), "w") as f:
                    f.write(ks_svg)
        print(f"Exported SVGs to {args.svg_dir}/")

    html_str = build_html(selected, theme_cfg, args, torus_labels)
    HTML(string=html_str).write_pdf(args.out)
    print(f"Generated {args.out} (instrument={args.instrument}, theme={args.theme}, book={args.book})")


if __name__ == "__main__":
    main()
