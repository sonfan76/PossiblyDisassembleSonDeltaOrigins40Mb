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


def parse_note_to_semi(token):
    t = token.strip()
    if t.isdigit():
        return int(t) % 12
    key = t.lower()
    if key in NOTE_TO_SEMI:
        return NOTE_TO_SEMI[key]
    raise ValueError(f"Unknown note name: '{token}'. Use C, C#, Db, D, Eb, E, F, F#, Gb, G, Ab, A, Bb, B, or 0-11.")


def find_scale_by_query(query, fallback_idx=0):
    q = query.strip().lower()
    for item in SCALES:
        if item[1].lower() == q:
            return item
    for item in SCALES:
        if q in item[1].lower():
            return item
    return SCALES[fallback_idx]


def is_scale_highlighted(scale_name, highlight_list):
    if not highlight_list:
        return False
    sn = scale_name.strip().lower()
    return any(sn == h.strip().lower() for h in highlight_list)


def resolve_highlight_color(args, theme_cfg, scale_on_color):
    hc = (args.highlight_color or "auto").strip().lower()
    if hc == "auto":
        return theme_cfg.get("highlight_default", "#94A3B8")
    elif hc == "scale":
        return scale_on_color
    return args.highlight_color


def build_front_cover_html(cover_theme_cfg, args, torus_labels):
    _, c_name, c_sub, _, _, c_on, c_off, c_pcs = find_scale_by_query(args.cover_scale, fallback_idx=6)
    eff_on = cover_theme_cfg["active_override"] or c_on
    eff_off = cover_theme_cfg["off_default"] if c_off == "#FFFFFF" else c_off
    if args.cover_color:
        if ":" in args.cover_color:
            eff_on, eff_off = args.cover_color.split(":", 1)
        else:
            eff_on = args.cover_color

    r_in = args.keyboard_torus_inner if args.cover_shape == "faceted" else args.guitar_torus_inner
    cover_svg = make_torus_svg(
        c_pcs, eff_on, eff_off, cover_theme_cfg["stroke"], cover_theme_cfg["stroke_width"] + 0.5,
        cover_theme_cfg["text_muted"], rotate_steps=args.cover_rotate,
        show_root_dot=not args.no_root_dot,
        torus_labels={} if args.cover_shape == "faceted" else torus_labels,
        rotate_labels=not args.no_rotate_torus_labels,
        show_nut=False, root_shade_mode="none",
        shape=args.cover_shape, r_outer=80, r_inner=r_in, size=310
    )
    cover_img = svg_to_img(cover_svg, alt=f"{c_name} Cover Emblem", style="display:block; margin:0 auto;")

    if args.cover_style == "grimoire":
        return f"""
        <div class="page cover-page" style="background:{cover_theme_cfg['page_bg']}; color:{cover_theme_cfg['text_main']};">
            <div class="cover-frame cover-grimoire" style="border-color:{cover_theme_cfg['card_border']}; background:{cover_theme_cfg['page_bg']};">
                <div class="grimoire-top">
                    <div class="grimoire-title" style="color:{cover_theme_cfg['text_main']};">{args.title}</div>
                    <div class="grimoire-rule" style="background:{cover_theme_cfg['card_border']};"></div>
                    <div class="grimoire-sub" style="color:{cover_theme_cfg['text_sub']};">{args.subtitle}</div>
                </div>
                <div class="grimoire-emblem">{cover_img}</div>
                <div class="grimoire-bottom" style="color:{cover_theme_cfg['text_muted']};">
                    <span>GUITAR &amp; KEYBOARD EDITION &bull; 48 SCALES &amp; ARPEGGIOS &bull; CC0</span>
                </div>
            </div>
        </div>
        """

    return f"""
    <div class="page cover-page" style="background:{cover_theme_cfg['page_bg']}; color:{cover_theme_cfg['text_main']};">
        <div class="cover-frame" style="border-color:{cover_theme_cfg['card_border']}; background:{cover_theme_cfg['card_bg']};">
            <div class="cover-top">
                <div class="cover-kicker" style="color:{cover_theme_cfg['text_muted']};">PUBLIC DOMAIN MUSIC THEORY REFERENCE &bull; CC0 1.0 UNIVERSAL</div>
                <div class="cover-title" style="color:{cover_theme_cfg['text_main']};">{args.title}</div>
                <div class="cover-sub" style="color:{cover_theme_cfg['text_sub']};">{args.subtitle}</div>
            </div>
            <div class="cover-center">
                {cover_img}
                <div class="cover-emblem-caption" style="color:{cover_theme_cfg['text_muted']};">
                    Featured Ring: <strong style="color:{cover_theme_cfg['text_main']};">{c_name}</strong> &mdash; {c_sub}
                </div>
            </div>
            <div class="cover-bottom" style="border-top-color:{cover_theme_cfg['card_border']};">
                <div class="cover-stats" style="color:{cover_theme_cfg['text_main']};">
                    <span>48 Scales, Modes &amp; Baroque Arpeggios</span>
                    <span>&bull;</span>
                    <span>12-Tone Torus + Guitar Fret &amp; Piano Keyboard Loops</span>
                </div>
                <div class="cover-edition" style="color:{cover_theme_cfg['text_muted']};">
                    Edition: {args.instrument.upper()} &bull; Interior Theme: {args.theme.upper()} &bull; Cover Theme: {cover_theme_cfg['name'].upper()}
                </div>
            </div>
        </div>
    </div>
    """


def build_back_cover_html(back_theme_cfg, args, torus_labels):
    _, b_name, b_sub, b_deg, b_int, b_on, b_off, b_pcs = find_scale_by_query(args.back_scale, fallback_idx=0)
    eff_on = back_theme_cfg["active_override"] or b_on
    eff_off = back_theme_cfg["off_default"] if b_off == "#FFFFFF" else b_off
    if args.back_color:
        if ":" in args.back_color:
            eff_on, eff_off = args.back_color.split(":", 1)
        else:
            eff_on = args.back_color

    b_root_semi = parse_note_to_semi(args.back_keyboard_root)
    b_root_lbl = SEMI_TO_LABEL[b_root_semi]

    t_shape = "faceted" if "faceted" in args.back_layout else "round"
    t_inner = args.keyboard_torus_inner if t_shape == "faceted" else args.guitar_torus_inner
    torus_svg = make_torus_svg(
        b_pcs, eff_on, eff_off, back_theme_cfg["stroke"], back_theme_cfg["stroke_width"],
        back_theme_cfg["text_muted"], rotate_steps=args.back_rotate,
        show_root_dot=not args.no_root_dot,
        torus_labels={} if t_shape == "faceted" else torus_labels,
        rotate_labels=not args.no_rotate_torus_labels,
        show_nut=False, root_shade_mode="none",
        shape=t_shape, r_outer=78, r_inner=t_inner, size=144
    )
    torus_img = svg_to_img(torus_svg, alt=f"{b_name} Torus", style="display:block; margin:0 auto;")

    s_shade = args.strip_root_shade if args.strip_root_shade else (
        args.root_shade_mode if args.root_shade_target in ("strip", "both") else "none"
    )
    if "piano" in args.back_layout:
        strip_svg = make_keyboard_svg(
            b_pcs, eff_on, eff_off, back_theme_cfg["black_key_off"],
            back_theme_cfg["stroke"], back_theme_cfg["stroke_width"],
            back_theme_cfg["text_main"], back_theme_cfg["text_muted"],
            root_semi=b_root_semi, root_label=b_root_lbl, extra_keys=args.extra_frets,
            show_root_dot=not args.no_root_dot, show_numbers=not args.no_numbers,
            root_shade_mode=s_shade, root_shade_amount=args.root_shade_amount,
            white_h=44.0, soft_tint=False
        )
    else:
        strip_svg = make_strip_svg(
            b_pcs, eff_on, eff_off, back_theme_cfg["stroke"], back_theme_cfg["stroke_width"],
            back_theme_cfg["text_main"], back_theme_cfg["text_muted"],
            fret_w=args.fret_width, extra_frets=args.extra_frets,
            show_root_dot=not args.no_root_dot, show_numbers=not args.no_numbers,
            show_inlays=not args.no_inlays, zero_marker=args.zero_marker,
            show_nut=True, nut_style=args.nut_style,
            nut_color=NUT_PRESETS[back_theme_cfg["nut_preset"]][0],
            root_shade_mode=s_shade, root_shade_amount=args.root_shade_amount
        )
    strip_img = svg_to_img(strip_svg, alt=f"{b_name} Back Cover Strip", style="max-width:100%; height:auto; display:block; margin:0 auto;")

    if args.back_layout == "faceted":
        graphic_inner = f'<div style="text-align:center;">{torus_img}</div>'
    elif args.back_layout == "piano":
        graphic_inner = f'<div style="text-align:center;">{strip_img}</div>'
    else:
        graphic_inner = f"""
        <table class="back-graphic-table" cellspacing="0" cellpadding="0">
            <tr>
                <td class="back-torus-cell">{torus_img}</td>
                <td class="back-strip-cell">{strip_img}</td>
            </tr>
        </table>
        """

    graphic_block = f"""
    <div class="back-graphic-card" style="border-color:{back_theme_cfg['card_border']}; background:{back_theme_cfg['card_bg']};">
        <div class="back-graphic-head">
            <span style="color:{back_theme_cfg['text_main']}; font-weight:800;">{b_name}</span>
            <span style="color:{back_theme_cfg['text_muted']}; font-size:9.5px;">&nbsp;&mdash; {b_sub} &bull; Degrees: {b_deg}</span>
        </div>
        {graphic_inner}
    </div>
    """

    if args.back_style == "grimoire":
        top_block = f"""
        <div class="back-grimoire-top">
            <div class="back-grimoire-heading" style="color:{back_theme_cfg['text_main']};">{args.title}</div>
            <div class="grimoire-rule" style="background:{back_theme_cfg['card_border']};"></div>
            <table class="back-toc-table" style="color:{back_theme_cfg['text_sub']};">
                <tr>
                    <td><strong>Part 1:</strong> Recording Session Core</td>
                    <td><strong>Part 5:</strong> Complete Melodic Minor Family</td>
                </tr>
                <tr>
                    <td><strong>Part 2:</strong> Byzantine, Arabic &amp; Exotic Scales</td>
                    <td><strong>Part 6:</strong> Symmetrical, Bebop &amp; Mystic Loops</td>
                </tr>
                <tr>
                    <td><strong>Part 3:</strong> Essential Diatonic Modes &amp; Pentatonics</td>
                    <td><strong>Part 7:</strong> Baroque &amp; Cathedral Arpeggio Rings</td>
                </tr>
                <tr>
                    <td><strong>Part 4:</strong> World &amp; Japanese Pentatonics</td>
                    <td style="color:{back_theme_cfg['text_muted']};">CC0 1.0 Public Domain &bull; Dual-Instrument Edition</td>
                </tr>
            </table>
        </div>
        """
    else:
        top_block = f"""
        <div class="back-top">
            <div class="back-heading" style="color:{back_theme_cfg['text_main']};">About This Compendium</div>
            <p class="back-copy" style="color:{back_theme_cfg['text_sub']};">
                A visual geometric reference mapping 48 essential scales, exotic modes, Japanese pentatonics,
                symmetrical octatonic loops, and Baroque arpeggios onto a 12-semitone circular torus alongside
                unrolled single-string guitar fret strips and multi-root piano keyboard layouts.
            </p>
            <table class="back-grid-table" cellspacing="0" cellpadding="0">
                <tr>
                    <td class="back-box-cell" style="padding-right:6px;">
                        <div class="back-box" style="border-color:{back_theme_cfg['card_border']}; background:{back_theme_cfg['card_bg']};">
                            <div class="back-box-title" style="color:{back_theme_cfg['text_main']};">Compendium Index</div>
                            <ul class="back-list" style="color:{back_theme_cfg['text_sub']};">
                                <li><strong>Part 1:</strong> Recording Session Core (7 Scales)</li>
                                <li><strong>Part 2:</strong> Byzantine, Arabic &amp; Exotic (10 Scales)</li>
                                <li><strong>Part 3:</strong> Essential Diatonic Modes &amp; Pentatonics (7)</li>
                                <li><strong>Part 4:</strong> World &amp; Japanese Pentatonics (5)</li>
                                <li><strong>Part 5:</strong> Complete Melodic Minor Family (7 Modes)</li>
                                <li><strong>Part 6:</strong> Symmetrical, Bebop &amp; Mystic Loops (6)</li>
                                <li><strong>Part 7:</strong> Baroque &amp; Cathedral Arpeggio Rings (6)</li>
                            </ul>
                        </div>
                    </td>
                    <td class="back-box-cell" style="padding-left:6px;">
                        <div class="back-box" style="border-color:{back_theme_cfg['card_border']}; background:{back_theme_cfg['card_bg']};">
                            <div class="back-box-title" style="color:{back_theme_cfg['text_main']};">Reading the Loops &amp; Symbols</div>
                            <ul class="back-list" style="color:{back_theme_cfg['text_sub']};">
                                <li><strong>0 / Shaded Cell:</strong> Tonic Root (Open String or Key Root)</li>
                                <li><strong>12+ Ghosted Cells:</strong> Octave Loop Continuation</li>
                                <li><strong>Steps:</strong> H=1, W=2, m3=3, M3=4, Aug2=3 semitones</li>
                                <li><strong>Right Edge Tab:</strong> Highlighted Session Core Scale</li>
                            </ul>
                            <div class="back-cli" style="color:{back_theme_cfg['text_muted']}; border-top-color:{back_theme_cfg['card_border']};">
                                Regenerate on Devuan Linux:<br/>
                                <code>python3 generate_12_tone_torus-v24-cc0.py --book</code>
                            </div>
                        </div>
                    </td>
                </tr>
            </table>
        </div>
        """

    if args.back_graphic_pos == "top":
        body_sections = f'<div style="margin-bottom:24px;">{graphic_block}</div>{top_block}'
    elif args.back_graphic_pos == "middle":
        body_sections = f'{top_block}<div style="margin-top:48px;">{graphic_block}</div>'
    else:
        spacer = "165px" if args.back_style == "grimoire" else "70px"
        body_sections = f'{top_block}<div style="margin-top:{spacer};">{graphic_block}</div>'

    return f"""
    <div class="page cover-page" style="background:{back_theme_cfg['page_bg']}; color:{back_theme_cfg['text_main']};">
        <div class="back-frame" style="border-color:{back_theme_cfg['card_border']}; background:{back_theme_cfg['page_bg']};">
            {body_sections}
        </div>
    </div>
    """


def render_instrument_pages(scales, theme_cfg, args, torus_labels, mode="guitar", start_page=1, total_pages=16):
    pages = []
    per_page = 1 if (mode == "keyboard" and args.keyboard_all_roots) else args.per_page
    keep_unrot = {s.lower() for s in args.keep_unrotated}
    nut_palette = NUT_PRESETS.get(args.nut_preset, NUT_PRESETS["grey"])

    if mode == "keyboard":
        primary_semi = parse_note_to_semi(args.keyboard_root)
        primary_lbl = SEMI_TO_LABEL[primary_semi]
        if args.keyboard_all_roots:
            extra_semis = [s for s in range(12) if s != primary_semi]
        elif args.no_keyboard_extra_roots:
            extra_semis = []
        else:
            extra_semis = [parse_note_to_semi(tok) for tok in args.keyboard_extra_roots]
            extra_semis = [s for s in extra_semis if s != primary_semi]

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

            base_nut = args.nut_color or nut_palette[global_i % len(nut_palette)]
            t_nut_col = args.torus_nut_color or base_nut
            s_nut_col = args.strip_nut_color or base_nut

            highlighted = (not args.no_highlight) and is_scale_highlighted(name, args.highlight)
            hl_col = resolve_highlight_color(args, theme_cfg, eff_on)
            card_extra_style = ""
            badge_html = ""
            if highlighted and args.highlight_side != "none":
                if args.highlight_side == "right":
                    card_extra_style = f" border-right: 5px solid {hl_col};"
                else:
                    card_extra_style = f" border-left: 5px solid {hl_col};"
                if args.highlight_badge:
                    badge_html = (
                        f'<span class="core-badge" style="color:{hl_col}; border-color:{hl_col};">'
                        f'&#9733; CORE</span>'
                    )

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
                right_visual = svg_to_img(right_svg, alt=f"{name} Fretboard Strip", style="max-width:100%; height:auto; display:block;")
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
                show_lbl = bool(extra_semis) or (primary_semi != 0)
                main_kb_svg = make_keyboard_svg(
                    pcs, eff_on, eff_off, theme_cfg["black_key_off"],
                    theme_cfg["stroke"], theme_cfg["stroke_width"],
                    theme_cfg["text_main"], theme_cfg["text_muted"],
                    root_semi=primary_semi, root_label=(primary_lbl if show_lbl else None),
                    extra_keys=args.extra_frets, show_root_dot=not args.no_root_dot,
                    show_numbers=not args.no_numbers,
                    root_shade_mode=s_shade, root_shade_amount=args.root_shade_amount,
                    white_h=40.0, soft_tint=False
                )
                kb_imgs = [
                    f'<div class="kb-row">{svg_to_img(main_kb_svg, alt=f"{name} Keyboard ({primary_lbl})", style="max-width:100%; height:auto; display:block;")}</div>'
                ]
                extra_h = 38.0 if args.keyboard_all_roots else args.keyboard_extra_height
                for es in extra_semis:
                    elbl = SEMI_TO_LABEL[es]
                    ex_svg = make_keyboard_svg(
                        pcs, eff_on, eff_off, theme_cfg["black_key_off"],
                        theme_cfg["stroke"], theme_cfg["stroke_width"],
                        theme_cfg["text_main"], theme_cfg["text_muted"],
                        root_semi=es, root_label=elbl,
                        extra_keys=args.extra_frets, show_root_dot=False,
                        show_numbers=not args.no_numbers,
                        root_shade_mode=s_shade, root_shade_amount=args.root_shade_amount,
                        white_h=extra_h, soft_tint=True
                    )
                    kb_imgs.append(
                        f'<div class="kb-row">{svg_to_img(ex_svg, alt=f"{name} Keyboard ({elbl})", style="max-width:100%; height:auto; display:block;")}</div>'
                    )
                right_visual = "".join(kb_imgs)
                if extra_semis:
                    shifted_names = ", ".join(SEMI_TO_LABEL[s] for s in extra_semis)
                    right_label = f"Unrolled Keyboard Loops (Primary: {primary_lbl} | Shifted Black-Key / Alt Roots: {shifted_names})"
                else:
                    right_label = f"Unrolled Keyboard Loop (Root: {primary_lbl} = 0, 1–11 = Octave Keys, 12+ = Octave Loop)"
                sec_prefix = f"Keyboard Edition — {section}"

            torus_svg = make_torus_svg(
                pcs, eff_on, eff_off, theme_cfg["stroke"], theme_cfg["stroke_width"], theme_cfg["text_muted"],
                rotate_steps=rot, show_root_dot=not args.no_root_dot,
                torus_labels=t_labels, rotate_labels=not args.no_rotate_torus_labels,
                show_nut=t_nut, nut_color=t_nut_col,
                root_shade_mode=t_shade, root_shade_amount=args.root_shade_amount,
                shape=t_shape, r_outer=78, r_inner=t_inner, size=196
            )
            torus_img = svg_to_img(torus_svg, alt=f"{name} 12-Tone Torus")

            cards_html.append(f"""
            <div class="card" style="{card_extra_style}">
                <div class="torus-box">{torus_img}</div>
                <div class="info-box">
                    <div class="section-row">
                        <span class="section-tag">{sec_prefix}</span>
                        {badge_html}
                    </div>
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


def build_html(scales, theme_cfg, cover_theme_cfg, back_theme_cfg, args, torus_labels):
    per_page = args.per_page
    guitar_pages_cnt = math.ceil(len(scales) / per_page)
    kb_per_page = 1 if args.keyboard_all_roots else per_page
    kb_pages_cnt = math.ceil(len(scales) / kb_per_page)

    if args.instrument == "both":
        total_content_pages = guitar_pages_cnt + kb_pages_cnt
    elif args.instrument == "guitar":
        total_content_pages = guitar_pages_cnt
    else:
        total_content_pages = kb_pages_cnt

    pages = []
    if args.cover or args.book:
        pages.append(build_front_cover_html(cover_theme_cfg, args, torus_labels))

    if args.instrument == "both":
        pages.extend(render_instrument_pages(scales, theme_cfg, args, torus_labels, "guitar", 1, total_content_pages))
        pages.extend(render_instrument_pages(scales, theme_cfg, args, torus_labels, "keyboard", guitar_pages_cnt + 1, total_content_pages))
    elif args.instrument == "guitar":
        pages.extend(render_instrument_pages(scales, theme_cfg, args, torus_labels, "guitar", 1, total_content_pages))
    else:
        pages.extend(render_instrument_pages(scales, theme_cfg, args, torus_labels, "keyboard", 1, total_content_pages))

    if args.back_cover or args.book:
        pages.append(build_back_cover_html(back_theme_cfg, args, torus_labels))

    has_extra_kb = (args.instrument in ("both", "keyboard")) and (not args.no_keyboard_extra_roots) and len(args.keyboard_extra_roots) >= 2
    if per_page >= 4:
        pad, gap = "9px 13px", "10px"
    elif has_extra_kb:
        pad, gap = "8px 13px", "9px"
    else:
        pad, gap = "12px 15px", "14px"

    cover_font_css = COVER_FONTS.get(args.cover_font, COVER_FONTS["metal"])
    if args.cover_font_family:
        cover_font_css = f'"{args.cover_font_family}", {cover_font_css}'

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
    border-bottom: 2px solid {theme_cfg['card_border']}; padding-bottom: 4px; margin-bottom: 10px;
    font-size: 10.5px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em;
    color: {theme_cfg['text_muted']};
  }}
  .card {{
    border: 1.5px solid {theme_cfg['card_border']}; border-radius: 10px;
    padding: {pad}; margin-bottom: {gap}; background: {theme_cfg['card_bg']};
    display: flex; align-items: center; gap: 15px; break-inside: avoid;
  }}
  .torus-box {{ flex: 0 0 196px; display: flex; justify-content: center; align-items: center; }}
  .info-box {{ flex: 1; min-width: 0; }}
  .section-row {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; }}
  .section-tag {{ font-size: 8.8px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; color: {theme_cfg['text_muted']}; }}
  .core-badge {{
    font-size: 7.8px; font-weight: 800; letter-spacing: 0.06em;
    padding: 1px 6px; border: 1px solid; border-radius: 4px; text-transform: uppercase;
  }}
  .scale-title {{ font-size: 18.5px; font-weight: 800; color: {theme_cfg['text_main']}; line-height: 1.15; }}
  .scale-sub {{ font-size: 11px; color: {theme_cfg['text_sub']}; margin-bottom: 5px; }}
  .strip-label {{ font-size: 8.8px; font-weight: 600; color: {theme_cfg['text_muted']}; margin-bottom: 3px; }}
  .strip-box {{ margin-bottom: 5px; }}
  .kb-row {{ margin-bottom: 3px; }}
  .kb-row:last-child {{ margin-bottom: 0; }}
  .meta-row {{ display: flex; flex-direction: column; gap: 1.5px; font-size: 10.8px; color: {theme_cfg['text_main']}; }}

  /* Block-Flow Print Cover & Back Cover (WeasyPrint Safe) */
  .cover-page {{ padding: 0; }}
  .cover-frame {{
    display: block; height: 9.75in; box-sizing: border-box;
    border: 2.5px solid; border-radius: 14px; padding: 0.55in 0.5in;
    text-align: center;
  }}
  /* Minimalist Guitar Grimoire Front Cover */
  .grimoire-top {{ margin-top: 0.25in; margin-bottom: 0.75in; }}
  .grimoire-title {{
    font-family: {cover_font_css};
    font-size: 36px; font-weight: 900; text-transform: uppercase;
    letter-spacing: 0.14em; line-height: 1.25; margin-bottom: 16px;
  }}
  .grimoire-rule {{ width: 55%; height: 2px; margin: 0 auto 14px auto; }}
  .grimoire-sub {{
    font-family: {cover_font_css};
    font-size: 13px; font-weight: 700; text-transform: uppercase;
    letter-spacing: 0.18em;
  }}
  .grimoire-emblem {{ margin: 0.35in auto 0.95in auto; }}
  .grimoire-bottom {{
    font-size: 9.5px; font-weight: 700; text-transform: uppercase;
    letter-spacing: 0.16em; margin-top: 0.4in;
  }}

  /* Detailed Front Cover */
  .cover-top {{ margin-top: 0.15in; margin-bottom: 0.55in; }}
  .cover-kicker {{ font-size: 10px; font-weight: 800; letter-spacing: 0.14em; margin-bottom: 18px; }}
  .cover-title {{
    font-family: {cover_font_css};
    font-size: 32px; font-weight: 900; line-height: 1.25; margin-bottom: 14px;
    letter-spacing: 0.06em;
  }}
  .cover-sub {{ font-size: 14px; font-weight: 500; line-height: 1.4; }}
  .cover-center {{ margin: 0.25in auto 0.55in auto; }}
  .cover-emblem-caption {{ font-size: 11px; margin-top: 14px; }}
  .cover-bottom {{ border-top: 1.5px solid; padding-top: 16px; margin-top: 0.35in; }}
  .cover-stats {{ font-size: 11.5px; font-weight: 700; margin-bottom: 6px; }}
  .cover-stats span {{ margin: 0 5px; }}
  .cover-edition {{ font-size: 9.5px; font-weight: 700; letter-spacing: 0.08em; }}

  /* Back Cover (Block Flow) */
  .back-frame {{
    display: block; height: 9.75in; box-sizing: border-box;
    border: 2.5px solid; border-radius: 14px; padding: 0.45in 0.45in;
  }}
  .back-grimoire-top {{ text-align: center; margin-top: 0.15in; }}
  .back-grimoire-heading {{
    font-family: {cover_font_css};
    font-size: 20px; font-weight: 900; text-transform: uppercase;
    letter-spacing: 0.14em; margin-bottom: 12px;
  }}
  .back-toc-table {{
    width: 100%; border-collapse: collapse; margin-top: 18px;
    font-size: 10.5px; line-height: 1.85; text-align: left;
  }}
  .back-toc-table td {{ width: 50%; padding: 2px 10px; }}
  .back-heading {{
    font-family: {cover_font_css};
    font-size: 18px; font-weight: 800; margin-bottom: 6px; letter-spacing: 0.05em;
  }}
  .back-copy {{ font-size: 10.8px; line-height: 1.45; margin: 0 0 12px 0; }}
  .back-grid-table {{ width: 100%; border-collapse: collapse; table-layout: fixed; }}
  .back-box-cell {{ width: 50%; vertical-align: top; }}
  .back-box {{ border: 1.2px solid; border-radius: 10px; padding: 10px 12px; height: 188px; box-sizing: border-box; }}
  .back-box-title {{ font-size: 10.5px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 6px; }}
  .back-list {{ margin: 0; padding-left: 15px; font-size: 9.5px; line-height: 1.5; }}
  .back-cli {{ margin-top: 8px; padding-top: 6px; border-top: 1px dashed; font-size: 8.8px; line-height: 1.4; }}
  .back-graphic-card {{ border: 1.5px solid; border-radius: 10px; padding: 12px 14px; }}
  .back-graphic-head {{ font-size: 12px; margin-bottom: 8px; }}
  .back-graphic-table {{ width: 100%; border-collapse: collapse; }}
  .back-torus-cell {{ width: 152px; vertical-align: middle; text-align: center; padding-right: 10px; }}
  .back-strip-cell {{ vertical-align: middle; }}
</style>
</head>
<body>{"".join(pages)}</body>
</html>"""


CLI_EPILOG = """
EXAMPLES ON DEVUAN LINUX:
  1. Default Dual-Instrument Compendium (Pages 1-16 Guitar, Pages 17-32 Keyboard):
     python3 generate_12_tone_torus-v24-cc0.py

  2. Ink-Saving White Pages Inside + Pitch-Black "Guitar Grimoire" Front & Back Covers:
     python3 generate_12_tone_torus-v24-cc0.py --book --theme light --covers-theme grimoire -o grimoire_book.pdf

  3. Full Pitch-Black "Guitar Grimoire" Edition Cover-to-Cover:
     python3 generate_12_tone_torus-v24-cc0.py --book --theme grimoire -o full_grimoire.pdf

  4. Detailed Front/Back Covers + Gothic Stained-Glass Theme:
     python3 generate_12_tone_torus-v24-cc0.py --book --cover-style detailed --back-style detailed --theme stained-glass -o stained_glass.pdf

  5. Keyboard-Only Edition with All 5 Black-Key Transpositions (C#, Eb, F#, Ab, Bb):
     python3 generate_12_tone_torus-v24-cc0.py --instrument keyboard --keyboard-extra-roots C# Eb F# Ab Bb -o black_keys.pdf

  6. Full 12-Key Chromatic Atlas (1 Scale Per Page Across All 12 Roots):
     python3 generate_12_tone_torus-v24-cc0.py --instrument keyboard --keyboard-all-roots -o keyboard_12key_atlas.pdf

  7. Only Your Highlighted Recording Session Scales & Baroque Arpeggios:
     python3 generate_12_tone_torus-v24-cc0.py --only-highlighted --book --covers-theme grimoire -o session_core.pdf
"""


def main():
    parser = argparse.ArgumentParser(
        prog="generate_12_tone_torus-v24-cc0.py",
        description="12-Tone Torus & Dual-Instrument Loop Compendium Generator (CC0 1.0 Public Domain)",
        epilog=CLI_EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    g_out = parser.add_argument_group("Output & Instrument Mode")
    g_out.add_argument("-o", "--out", default="12_tone_torus_comprehensive_guide.pdf", help="Output PDF path")
    g_out.add_argument("--instrument", default="both", choices=["both", "guitar", "keyboard"],
                       help="Sections to generate: both (default), guitar, or keyboard")
    g_out.add_argument("--per-page", type=int, default=3, help="Scale cards per page (default: 3)")
    g_out.add_argument("--svg", action="store_true", help="Also export standalone SVG files")
    g_out.add_argument("--svg-dir", default="torus_svgs", help="Directory for standalone SVGs (default: torus_svgs)")

    g_book = parser.add_argument_group("Front & Back Book Covers")
    g_book.add_argument("--book", action="store_true", help="Include both front cover and back cover")
    g_book.add_argument("--cover", action="store_true", help="Include front cover page")
    g_book.add_argument("--back-cover", action="store_true", help="Include back cover page")
    g_book.add_argument("--cover-style", default="grimoire", choices=["grimoire", "detailed"],
                        help="Front cover layout: minimalist grimoire (default) or detailed")
    g_book.add_argument("--back-style", default="grimoire", choices=["grimoire", "detailed"],
                        help="Back cover layout: minimalist grimoire (default) or detailed")
    g_book.add_argument("--covers-theme", choices=sorted(THEMES.keys()),
                        help="Theme for BOTH front & back covers (independent of interior --theme, e.g. grimoire)")
    g_book.add_argument("--cover-theme", choices=sorted(THEMES.keys()),
                        help="Override front cover theme alone")
    g_book.add_argument("--back-theme", choices=sorted(THEMES.keys()),
                        help="Override back cover theme alone")
    g_book.add_argument("--cover-font", default="metal", choices=sorted(COVER_FONTS.keys()),
                        help="Cover title typography preset: metal (default), gothic, classic, modern")
    g_book.add_argument("--cover-font-family", help="Custom font family name installed on your system")
    g_book.add_argument("--title", default="The 12-Tone Torus Compendium", help="Front cover title text")
    g_book.add_argument("--subtitle", default="Guitar Single-String & Keyboard Loop Reference", help="Front cover subtitle")
    g_book.add_argument("--cover-scale", default="Diminished 7th Arpeggio",
                        help="Scale/arpeggio emblem on front cover (default: 'Diminished 7th Arpeggio')")
    g_book.add_argument("--cover-rotate", type=int, default=0, help="Front cover torus step rotation (default: 0)")
    g_book.add_argument("--cover-shape", default="round", choices=["round", "faceted"],
                        help="Front cover torus shape: round (default) or faceted")
    g_book.add_argument("--cover-color", help="Override front cover ACTIVE[:INACTIVE] hex colors")
    g_book.add_argument("--back-scale", default="Harmonic Minor",
                        help="Scale/arpeggio diagram on back cover (default: 'Harmonic Minor')")
    g_book.add_argument("--back-layout", default="faceted-piano",
                        choices=["faceted-piano", "faceted", "piano", "round-strip"],
                        help="Back cover graphic style (default: faceted-piano)")
    g_book.add_argument("--back-rotate", type=int, default=0, help="Back cover torus step rotation (default: 0)")
    g_book.add_argument("--back-color", help="Override back cover ACTIVE[:INACTIVE] hex colors")
    g_book.add_argument("--back-keyboard-root", default="C", help="Back cover piano root note (default: C)")
    g_book.add_argument("--back-graphic-pos", default="bottom", choices=["bottom", "middle", "top"],
                        help="Vertical position of back cover diagram (default: bottom)")

    g_theme = parser.add_argument_group("Interior Themes & Colors")
    g_theme.add_argument("--theme", default="light", choices=sorted(THEMES.keys()),
                         help="Interior visual theme preset (default: light)")
    g_theme.add_argument("--list-themes", action="store_true", help="List all 14 themes and exit")
    g_theme.add_argument("--page-bg", help="Override interior page background hex")
    g_theme.add_argument("--card-bg", help="Override interior card background hex")
    g_theme.add_argument("--card-border", help="Override interior card border hex")
    g_theme.add_argument("--text-color", help="Override interior primary text hex")
    g_theme.add_argument("--color", help="Override ACTIVE[:INACTIVE] hex colors across all scales")

    g_filter = parser.add_argument_group("Scale Selection & Session Highlights")
    g_filter.add_argument("--scale", nargs="+", help="Filter scales by partial name (e.g. --scale Harmonic Phrygian)")
    g_filter.add_argument("--list-scales", action="store_true", help="List all 48 scales/arpeggios and exit")
    g_filter.add_argument("--highlight", nargs="*", default=DEFAULT_SESSION_HIGHLIGHTS,
                          help="Exact scale names to mark with a subtle thumb tab (default: session core)")
    g_filter.add_argument("--no-highlight", action="store_true", help="Disable session highlight markers")
    g_filter.add_argument("--only-highlighted", action="store_true", help="Render only highlighted scales")
    g_filter.add_argument("--highlight-side", default="right", choices=["right", "left", "none"],
                          help="Card edge for highlight tab: right (default), left, or none")
    g_filter.add_argument("--highlight-color", default="auto",
                          help="Highlight tab color: auto (subtle theme grey, default), scale, or #HEX")
    g_filter.add_argument("--highlight-badge", action="store_true", help="Also show text badge on highlighted cards")
    g_filter.add_argument("--blank", action="store_true", help="Generate blank practice worksheets")
    g_filter.add_argument("--blank-pages", type=int, default=1, help="Number of blank worksheet pages")

    g_kb = parser.add_argument_group("Keyboard / Synth Edition Options")
    g_kb.add_argument("--keyboard-root", default="C",
                      help="Primary root note for keyboard strip (C, C#, Db, D, Eb, F#, Bb, etc.; default: C)")
    g_kb.add_argument("--keyboard-extra-roots", nargs="*", default=["F#", "Bb"],
                      help="Additional shifted keyboard rolls stacked below primary roll (default: F# Bb)")
    g_kb.add_argument("--no-keyboard-extra-roots", action="store_true",
                      help="Show only the primary keyboard roll per card")
    g_kb.add_argument("--keyboard-extra-height", type=float, default=32.0,
                      help="Key height in px for extra shifted keyboard rolls (default: 32.0)")
    g_kb.add_argument("--keyboard-all-roots", action="store_true",
                      help="1-card-per-page atlas mode showing all 12 chromatic keyboard roots")
    g_kb.add_argument("--keyboard-torus-shape", default="faceted", choices=["faceted", "round"],
                      help="Keyboard torus geometry: faceted dodecagon (default) or round")
    g_kb.add_argument("--keyboard-torus-inner", type=float, default=45.0,
                      help="Keyboard torus inner radius (default: 45.0)")
    g_kb.add_argument("--keyboard-rotate-torus", type=int, default=0,
                      help="Keyboard torus step rotation (default: 0)")
    g_kb.add_argument("--no-keyboard-torus-labels", action="store_true",
                      help="Hide external labels on keyboard torus")

    g_gtr = parser.add_argument_group("Guitar Torus, Fret Strip, Nut & Root Shading")
    g_gtr.add_argument("--rotate-torus", type=int, default=-1, help="Guitar torus step rotation (default: -1)")
    g_gtr.add_argument("--guitar-torus-inner", type=float, default=34.0, help="Guitar torus inner radius (default: 34.0)")
    g_gtr.add_argument("--keep-unrotated", nargs="*", default=["Diminished 7th Arpeggio"],
                       help="Scales kept unrotated on guitar torus")
    g_gtr.add_argument("--rotate-all", action="store_true", help="Rotate all guitar scales including exceptions")
    g_gtr.add_argument("--no-root-dot", action="store_true", help="Hide root indicator dot")
    g_gtr.add_argument("--torus-labels", nargs="*", default=["1"],
                       help="Torus external labels (e.g. 1, inlays, all, none)")
    g_gtr.add_argument("--no-rotate-torus-labels", action="store_true", help="Keep torus numbers upright")
    g_gtr.add_argument("--fret-width", type=float, default=30.0, help="Guitar strip fret width in px (default: 30.0)")
    g_gtr.add_argument("--extra-frets", type=int, default=4, help="Ghosted octave continuation steps (default: 4)")
    g_gtr.add_argument("--no-numbers", action="store_true", help="Hide step numbers beneath strip/keyboard")
    g_gtr.add_argument("--no-inlays", action="store_true", help="Hide fretboard inlay dots")
    g_gtr.add_argument("--zero-marker", default="dots", choices=["dots", "bar", "none"], help="Open-string 0 marker")
    g_gtr.add_argument("--nut-target", default="strip", choices=["none", "torus", "strip", "both"], help="Where to show nut")
    g_gtr.add_argument("--nut-style", default="outside", choices=["outside", "over"], help="Strip nut style")
    g_gtr.add_argument("--nut-preset", default=None, choices=sorted(NUT_PRESETS.keys()), help="Nut color preset")
    g_gtr.add_argument("--list-nut-presets", action="store_true", help="List all nut color presets and exit")
    g_gtr.add_argument("--nut-color", help="Shared custom nut hex color")
    g_gtr.add_argument("--torus-nut-color", help="Custom nut hex color for torus only")
    g_gtr.add_argument("--strip-nut-color", help="Custom nut hex color for strip only")
    g_gtr.add_argument("--root-shade-target", default="strip", choices=["none", "strip", "torus", "both"],
                       help="Where to shade root 0 (default: strip)")
    g_gtr.add_argument("--root-shade-mode", default="darker", choices=["darker", "lighter"],
                       help="Root 0 shading direction (default: darker)")
    g_gtr.add_argument("--root-shade-amount", type=float, default=0.24,
                       help="Root 0 shading intensity 0.0-0.85 (default: 0.24)")
    g_gtr.add_argument("--torus-root-shade", choices=["none", "darker", "lighter"],
                       help="Independent root 0 shade override for torus")
    g_gtr.add_argument("--strip-root-shade", choices=["none", "darker", "lighter"],
                       help="Independent root 0 shade override for strip")

    args = parser.parse_args()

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
            hl = " [CORE]" if is_scale_highlighted(name, args.highlight) else ""
            print(f"{i:2d}. {name:28s} {pcs}{hl}")
        return

    theme_cfg = dict(THEMES[args.theme])
    theme_cfg["name"] = args.theme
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

    c_theme_name = args.cover_theme or args.covers_theme or args.theme
    b_theme_name = args.back_theme or args.covers_theme or args.theme
    cover_theme_cfg = dict(THEMES[c_theme_name])
    cover_theme_cfg["name"] = c_theme_name
    back_theme_cfg = dict(THEMES[b_theme_name])
    back_theme_cfg["name"] = b_theme_name

    if args.blank:
        selected = [
            ("Custom Scale / Mode Worksheet", "________________________________________",
             "Notes / Tuning: ________________________", "_____________________", "_____________________",
             theme_cfg["off_default"], theme_cfg["off_default"], [])
        ] * (args.per_page * args.blank_pages)
    else:
        selected = list(SCALES)
        if args.scale:
            queries = [q.lower() for q in args.scale]
            selected = [s for s in selected if any(q in s[1].lower() for q in queries)]
        if args.only_highlighted:
            selected = [s for s in selected if is_scale_highlighted(s[1], args.highlight)]
        if not selected:
            print("No matching scales found.")
            return

    torus_labels = parse_torus_labels(args.torus_labels)

    if args.svg:
        os.makedirs(args.svg_dir, exist_ok=True)
        nut_palette = NUT_PRESETS.get(args.nut_preset, NUT_PRESETS["grey"])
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
                p_semi = parse_note_to_semi(args.keyboard_root)
                ks_svg = make_keyboard_svg(
                    pcs, eff_on, eff_off, theme_cfg["black_key_off"],
                    theme_cfg["stroke"], theme_cfg["stroke_width"],
                    theme_cfg["text_main"], theme_cfg["text_muted"],
                    root_semi=p_semi, root_label=SEMI_TO_LABEL[p_semi],
                    extra_keys=args.extra_frets, show_root_dot=not args.no_root_dot,
                    show_numbers=not args.no_numbers,
                    root_shade_mode=s_shade, root_shade_amount=args.root_shade_amount
                )
                with open(os.path.join(args.svg_dir, f"{slug}_keyboard_torus.svg"), "w") as f:
                    f.write(kt_svg)
                with open(os.path.join(args.svg_dir, f"{slug}_keyboard_strip.svg"), "w") as f:
                    f.write(ks_svg)
        print(f"Exported SVGs to {args.svg_dir}/")

    html_str = build_html(selected, theme_cfg, cover_theme_cfg, back_theme_cfg, args, torus_labels)
    HTML(string=html_str).write_pdf(args.out)
    print(f"Generated {args.out} (instrument={args.instrument}, theme={args.theme}, covers={c_theme_name}/{b_theme_name})")


if __name__ == "__main__":
    main()
