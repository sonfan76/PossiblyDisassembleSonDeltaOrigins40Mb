#!/usr/bin/env python3
"""
12-Tone Torus & M68K Synth Workstation (v429)
1-Page Dual 6-Button Controller & Emulator Quickstart Generator
"""

import argparse
import base64
import math
import weasyprint


def svg_img(svg_code):
    ns = "http://www.w3.org" + "/2000/svg"
    if "xmlns=" not in svg_code:
        svg_code = svg_code.replace("<svg ", f'<svg xmlns="{ns}" ', 1)
    b64 = base64.b64encode(svg_code.encode("utf-8")).decode("ascii")
    return f'<img src="data:image/svg+xml;base64,{b64}" style="width:100%; height:auto; display:block;"/>'


def make_torus_svg(size=46):
    cx = cy = size / 2.0
    ro, ri = size * 0.43, size * 0.19
    active = {0, 2, 3, 5, 7, 8, 11}
    elems = []
    for i in range(12):
        c_deg = -90 + (i - 1) * 30
        a1, a2 = math.radians(c_deg - 15), math.radians(c_deg + 15)
        x1o, y1o = cx + ro * math.cos(a1), cy + ro * math.sin(a1)
        x2o, y2o = cx + ro * math.cos(a2), cy + ro * math.sin(a2)
        x2i, y2i = cx + ri * math.cos(a2), cy + ri * math.sin(a2)
        x1i, y1i = cx + ri * math.cos(a1), cy + ri * math.sin(a1)
        fill = "#5B21B6" if i == 0 else ("#7C3AED" if i in active else "#FFFFFF")
        d = (
            f"M {x1o:.2f} {y1o:.2f} A {ro:.2f} {ro:.2f} 0 0 1 {x2o:.2f} {y2o:.2f} "
            f"L {x2i:.2f} {y2i:.2f} A {ri:.2f} {ri:.2f} 0 0 0 {x1i:.2f} {y1i:.2f} Z"
        )
        elems.append(f'<path d="{d}" fill="{fill}" stroke="#0F172A" stroke-width="1.2"/>')
    return f'<svg width="{size}" height="{size}" viewBox="0 0 {size} {size}">{"".join(elems)}</svg>'


def make_dual_controllers_svg():
    def pad_body(ox, oy, label, tint, stroke, btn_col):
        mx, my = ox + 282, oy + 19
        return (
            f'<rect x="{ox}" y="{oy}" width="322" height="128" rx="14" fill="{tint}" stroke="{stroke}" stroke-width="1.6"/>'
            f'<text x="{ox+148}" y="{oy+13}" font-family="sans-serif" font-size="8.2" font-weight="bold" text-anchor="middle" fill="{btn_col}">{label}</text>'
            f'<g transform="translate({mx},{my}) rotate(26)">'
            f'<rect x="-20" y="-4.5" width="40" height="9" rx="4" fill="#1E293B" stroke="#0284C7" stroke-width="1.0"/>'
            f'<text x="0" y="2.0" font-size="5.2" font-weight="bold" text-anchor="middle" fill="#38BDF8">MODE</text>'
            f'</g>'
            f'<circle cx="{ox+48}" cy="{oy+50}" r="21" fill="#1E293B"/>'
            f'<rect x="{ox+43.5}" y="{oy+34}" width="9" height="32" rx="2" fill="#334155" stroke="#94A3B8" stroke-width="0.8"/>'
            f'<rect x="{ox+32}" y="{oy+45.5}" width="32" height="9" rx="2" fill="#334155" stroke="#94A3B8" stroke-width="0.8"/>'
            f'<text x="{ox+48}" y="{oy+41}" font-size="5.8" font-weight="bold" text-anchor="middle" fill="#FFF">&#8593;</text>'
            f'<text x="{ox+48}" y="{oy+64}" font-size="5.8" font-weight="bold" text-anchor="middle" fill="#FFF">&#8595;</text>'
            f'<text x="{ox+36.5}" y="{oy+52.5}" font-size="5.8" font-weight="bold" text-anchor="middle" fill="#FFF">&#8592;</text>'
            f'<text x="{ox+59.5}" y="{oy+52.5}" font-size="5.8" font-weight="bold" text-anchor="middle" fill="#FFF">&#8594;</text>'
            f'<rect x="{ox+98}" y="{oy+46}" width="36" height="10" rx="5" fill="#1E293B"/><text x="{ox+116}" y="{oy+53.2}" font-size="5.5" font-weight="bold" text-anchor="middle" fill="#FDE047">START</text>'
            f'<circle cx="{ox+178}" cy="{oy+41}" r="8.8" fill="#334155" stroke="#0F172A"/><text x="{ox+178}" y="{oy+44}" font-size="6.6" font-weight="bold" text-anchor="middle" fill="#FFF">X</text>'
            f'<circle cx="{ox+212}" cy="{oy+37}" r="8.8" fill="#334155" stroke="#0F172A"/><text x="{ox+212}" y="{oy+40}" font-size="6.6" font-weight="bold" text-anchor="middle" fill="#FFF">Y</text>'
            f'<circle cx="{ox+246}" cy="{oy+33}" r="8.8" fill="#334155" stroke="#0F172A"/><text x="{ox+246}" y="{oy+36}" font-size="6.6" font-weight="bold" text-anchor="middle" fill="#FFF">Z</text>'
            f'<circle cx="{ox+174}" cy="{oy+65}" r="10.2" fill="#0F172A"/><text x="{ox+174}" y="{oy+68}" font-size="7.2" font-weight="bold" text-anchor="middle" fill="#FFF">A</text>'
            f'<circle cx="{ox+210}" cy="{oy+60}" r="10.2" fill="#0F172A"/><text x="{ox+210}" y="{oy+63}" font-size="7.2" font-weight="bold" text-anchor="middle" fill="#FFF">B</text>'
            f'<circle cx="{ox+246}" cy="{oy+55}" r="10.2" fill="#0F172A"/><text x="{ox+246}" y="{oy+58}" font-size="7.2" font-weight="bold" text-anchor="middle" fill="#FFF">C</text>'
        )

    p1 = pad_body(8, 18, "CONTROLLER 1 (PORT 1 / TAP 1A)", "#F5F3FF", "#A78BFA", "#4C1D95")
    p2 = pad_body(350, 18, "CONTROLLER 2 (PORT 2 / TAP 1B)", "#FDF2F4", "#FDA4AF", "#9F1239")
    c1 = (
        '<text x="56" y="102" font-size="5.6" font-weight="bold" text-anchor="middle" fill="#4C1D95">D-PAD: Scale &amp; Chain</text>'
        '<text x="126" y="102" font-size="5.5" font-weight="bold" text-anchor="middle" fill="#1E293B">START: Run Scale</text>'
        '<text x="126" y="111" font-size="5.5" font-weight="bold" text-anchor="middle" fill="#1E293B">MODE+START: Menu</text>'
        '<text x="242" y="102" font-size="5.6" font-weight="bold" text-anchor="middle" fill="#4C1D95">X/Y/Z: Deg 1,2,3 | MODE: Whammy</text>'
        '<text x="242" y="111" font-size="5.5" text-anchor="middle" fill="#334155">A:Slot | B:Key/Bend+ | C:Bend-/Neck</text>'
        '<text x="169" y="135" font-size="5.7" font-weight="bold" text-anchor="middle" fill="#5B21B6">*Page 1 [P1 A/B/C: 3 NOTES (-3)] turns A/B/C into Degrees -3, -2, -1</text>'
    )
    c2 = (
        '<text x="398" y="102" font-size="5.6" font-weight="bold" text-anchor="middle" fill="#9F1239">D-PAD: &#8593;&#8595; Oct | &#8592;&#8594; Mode</text>'
        '<text x="468" y="102" font-size="5.5" font-weight="bold" text-anchor="middle" fill="#1E293B">START: Concert Hz</text>'
        '<text x="468" y="111" font-size="5.5" font-weight="bold" text-anchor="middle" fill="#1E293B">MODE: 808 Groove</text>'
        '<text x="584" y="102" font-size="5.6" font-weight="bold" text-anchor="middle" fill="#9F1239">X/Y/Z: Deg 7,8,9 | A/B/C: Deg 4,5,6</text>'
        '<text x="584" y="111" font-size="5.6" font-weight="bold" text-anchor="middle" fill="#4C1D95">Pad 1 MODE + Pad 2 Dir = PSG / Delay</text>'
        '<text x="511" y="135" font-size="5.7" font-weight="bold" text-anchor="middle" fill="#4C1D95">Use both pads via Port 1+2, Sega Team Player multitap, or keyboard bindings</text>'
    )
    return (
        '<svg width="680" height="152" viewBox="0 0 680 152">'
        '<rect x="1" y="1" width="678" height="150" rx="6" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.2"/>'
        '<text x="10" y="13" font-family="sans-serif" font-size="8.3" font-weight="bold" fill="#0F172A">1. DUAL 6-BUTTON SEGA GENESIS CONTROLLER LAYOUT (2-HANDED INSTRUMENT MAP)</text>'
        f'{p1}{p2}{c1}{c2}</svg>'
    )


def make_compact_keyboard_svg():
    # Retained in script for optional future / compact callout use (keys-only cluster view)
    def keycap(x, y, w, h, top_lbl, sub_lbl, fill, stroke, txt_col="#0F172A"):
        return (
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>'
            f'<text x="{x+w/2:.1f}" y="{y+12}" font-family="sans-serif" font-size="7.8" font-weight="bold" text-anchor="middle" fill="{txt_col}">{top_lbl}</text>'
            f'<text x="{x+w/2:.1f}" y="{y+22}" font-family="sans-serif" font-size="5.6" font-weight="bold" text-anchor="middle" fill="{txt_col}">{sub_lbl}</text>'
        )

    q_keys = [
        keycap(16, 36, 40, 27, "Q", "P1: X (1)", "#EDE9FE", "#7C3AED", "#4C1D95"),
        keycap(60, 36, 40, 27, "W", "P1: Y (2)", "#EDE9FE", "#7C3AED", "#4C1D95"),
        keycap(104, 36, 40, 27, "E", "P1: Z (3)", "#EDE9FE", "#7C3AED", "#4C1D95"),
        keycap(24, 67, 40, 27, "A", "P1: A (Slot)", "#EDE9FE", "#7C3AED", "#4C1D95"),
        keycap(68, 67, 40, 27, "S", "P1: B (Key)", "#EDE9FE", "#7C3AED", "#4C1D95"),
        keycap(112, 67, 40, 27, "D", "P1: C (Bnd)", "#EDE9FE", "#7C3AED", "#4C1D95"),
        keycap(156, 67, 44, 27, "F", "P1: MODE", "#DDD6FE", "#5B21B6", "#3B0764"),
        keycap(206, 51, 56, 30, "ENTER", "P1: START", "#DDD6FE", "#5B21B6", "#3B0764"),
    ]
    a_keys = [
        keycap(326, 45, 42, 26, "&#8593;", "P1 UP", "#EDE9FE", "#7C3AED", "#4C1D95"),
        keycap(280, 75, 42, 26, "&#8592;", "P1 LEFT", "#EDE9FE", "#7C3AED", "#4C1D95"),
        keycap(326, 75, 42, 26, "&#8595;", "P1 DOWN", "#EDE9FE", "#7C3AED", "#4C1D95"),
        keycap(372, 75, 42, 26, "&#8594;", "P1 RIGHT", "#EDE9FE", "#7C3AED", "#4C1D95"),
    ]
    n_keys = [
        keycap(452, 24, 42, 23, "Num /", "P2 UP", "#FFE4E6", "#E11D48", "#881337"),
        keycap(452, 50, 42, 24, "Num 7", "P2 LEFT", "#FFE4E6", "#E11D48", "#881337"),
        keycap(498, 50, 42, 24, "Num 8", "P2 DOWN", "#FFE4E6", "#E11D48", "#881337"),
        keycap(544, 50, 42, 24, "Num 9", "P2 RIGHT", "#FFE4E6", "#E11D48", "#881337"),
        keycap(452, 77, 42, 24, "Num 4", "P2: X (7)", "#FFE4E6", "#E11D48", "#881337"),
        keycap(498, 77, 42, 24, "Num 5", "P2: Y (8)", "#FFE4E6", "#E11D48", "#881337"),
        keycap(544, 77, 42, 24, "Num 6", "P2: Z (9)", "#FFE4E6", "#E11D48", "#881337"),
        keycap(452, 104, 42, 24, "Num 1", "P2: A (4)", "#FFE4E6", "#E11D48", "#881337"),
        keycap(498, 104, 42, 24, "Num 2", "P2: B (5)", "#FFE4E6", "#E11D48", "#881337"),
        keycap(544, 104, 42, 24, "Num 3", "P2: C (6)", "#FFE4E6", "#E11D48", "#881337"),
        keycap(590, 50, 74, 36, "Num +", "P2: MODE (808)", "#FECDD3", "#BE123C", "#881337"),
        keycap(590, 91, 74, 37, "Num Enter", "P2: START (Hz)", "#FECDD3", "#BE123C", "#881337"),
    ]
    return (
        '<svg width="680" height="136" viewBox="0 0 680 136">'
        '<rect x="1" y="1" width="678" height="134" rx="6" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.2"/>'
        f'{"".join(q_keys)}{"".join(a_keys)}{"".join(n_keys)}</svg>'
    )


def make_full_keyboard_svg():
    U = 27.2
    G = 1.8
    S = U + G

    ACTIVE = {
        "Q": ("Q", "P1: X (1)", "#EDE9FE", "#7C3AED", "#4C1D95"),
        "W": ("W", "P1: Y (2)", "#EDE9FE", "#7C3AED", "#4C1D95"),
        "E": ("E", "P1: Z (3)", "#EDE9FE", "#7C3AED", "#4C1D95"),
        "A": ("A", "P1: A", "#EDE9FE", "#7C3AED", "#4C1D95"),
        "S": ("S", "P1: B", "#EDE9FE", "#7C3AED", "#4C1D95"),
        "D": ("D", "P1: C", "#EDE9FE", "#7C3AED", "#4C1D95"),
        "F": ("F", "P1: MODE", "#DDD6FE", "#5B21B6", "#3B0764"),
        "ENTER": ("Enter", "P1: START", "#DDD6FE", "#5B21B6", "#3B0764"),
        "UP": ("&#8593;", "P1 UP", "#EDE9FE", "#7C3AED", "#4C1D95"),
        "DOWN": ("&#8595;", "P1 DN", "#EDE9FE", "#7C3AED", "#4C1D95"),
        "LEFT": ("&#8592;", "P1 L", "#EDE9FE", "#7C3AED", "#4C1D95"),
        "RIGHT": ("&#8594;", "P1 R", "#EDE9FE", "#7C3AED", "#4C1D95"),
        "KP_DIV": ("/", "P2 UP", "#FFE4E6", "#E11D48", "#881337"),
        "KP_7": ("7", "P2 L", "#FFE4E6", "#E11D48", "#881337"),
        "KP_8": ("8", "P2 DN", "#FFE4E6", "#E11D48", "#881337"),
        "KP_9": ("9", "P2 R", "#FFE4E6", "#E11D48", "#881337"),
        "KP_4": ("4", "P2: X (7)", "#FFE4E6", "#E11D48", "#881337"),
        "KP_5": ("5", "P2: Y (8)", "#FFE4E6", "#E11D48", "#881337"),
        "KP_6": ("6", "P2: Z (9)", "#FFE4E6", "#E11D48", "#881337"),
        "KP_1": ("1", "P2: A (4)", "#FFE4E6", "#E11D48", "#881337"),
        "KP_2": ("2", "P2: B (5)", "#FFE4E6", "#E11D48", "#881337"),
        "KP_3": ("3", "P2: C (6)", "#FFE4E6", "#E11D48", "#881337"),
        "KP_PLUS": ("+", "P2: MODE", "#FECDD3", "#BE123C", "#881337"),
        "KP_ENTER": ("Enter", "P2: START", "#FECDD3", "#BE123C", "#881337"),
    }

    elems = []

    def draw_key(x, y, wu, hu, kid, default_lbl):
        w = wu * U + (wu - 1) * G
        h = hu * U + (hu - 1) * G
        if kid in ACTIVE:
            tlbl, slbl, fill, stroke, tcol = ACTIVE[kid]
            elems.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="3" fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>')
            elems.append(f'<text x="{x+w/2:.1f}" y="{y+h*0.44:.1f}" font-family="sans-serif" font-size="6.8" font-weight="bold" text-anchor="middle" fill="{tcol}">{tlbl}</text>')
            elems.append(f'<text x="{x+w/2:.1f}" y="{y+h*0.82:.1f}" font-family="sans-serif" font-size="4.8" font-weight="bold" text-anchor="middle" fill="{tcol}">{slbl}</text>')
        else:
            elems.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="2.5" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="0.9"/>')
            elems.append(f'<text x="{x+w/2:.1f}" y="{y+h*0.58:.1f}" font-family="sans-serif" font-size="5.5" text-anchor="middle" fill="#94A3B8">{default_lbl}</text>')

    ox = 12.0
    fy = 20.0
    draw_key(ox, fy, 1.0, 0.72, "ESC", "Esc")
    for idx, f_lbl in enumerate(["F1", "F2", "F3", "F4"]):
        draw_key(ox + (2 + idx) * S, fy, 1.0, 0.72, f_lbl, f_lbl)
    for idx, f_lbl in enumerate(["F5", "F6", "F7", "F8"]):
        draw_key(ox + (6.5 + idx) * S, fy, 1.0, 0.72, f_lbl, f_lbl)
    for idx, f_lbl in enumerate(["F9", "F10", "F11", "F12"]):
        draw_key(ox + (11 + idx) * S, fy, 1.0, 0.72, f_lbl, f_lbl)
    nav_x = ox + 15.35 * S
    for idx, nl in enumerate(["PrtSc", "ScrLk", "Pause"]):
        draw_key(nav_x + idx * S, fy, 1.0, 0.72, nl, nl)

    my = 43.0
    rows_main = [
        [("`", "~", 1.0), ("1", "1", 1.0), ("2", "2", 1.0), ("3", "3", 1.0), ("4", "4", 1.0), ("5", "5", 1.0), ("6", "6", 1.0), ("7", "7", 1.0), ("8", "8", 1.0), ("9", "9", 1.0), ("0", "0", 1.0), ("-", "-", 1.0), ("=", "=", 1.0), ("BKSP", "Bksp", 2.0)],
        [("TAB", "Tab", 1.5), ("Q", "Q", 1.0), ("W", "W", 1.0), ("E", "E", 1.0), ("R", "R", 1.0), ("T", "T", 1.0), ("Y", "Y", 1.0), ("U", "U", 1.0), ("I", "I", 1.0), ("O", "O", 1.0), ("P", "P", 1.0), ("[", "[", 1.0), ("]", "]", 1.0), ("\\", "\\", 1.5)],
        [("CAPS", "Caps", 1.75), ("A", "A", 1.0), ("S", "S", 1.0), ("D", "D", 1.0), ("F", "F", 1.0), ("G", "G", 1.0), ("H", "H", 1.0), ("J", "J", 1.0), ("K", "K", 1.0), ("L", "L", 1.0), (";", ";", 1.0), ("'", "'", 1.0), ("ENTER", "Enter", 2.25)],
        [("LSHF", "Shift", 2.25), ("Z", "Z", 1.0), ("X", "X", 1.0), ("C", "C", 1.0), ("V", "V", 1.0), ("B", "B", 1.0), ("N", "N", 1.0), ("M", "M", 1.0), (",", ",", 1.0), (".", ".", 1.0), ("/", "/", 1.0), ("RSHF", "Shift", 2.75)],
        [("LCTL", "Ctrl", 1.25), ("LWIN", "Super", 1.25), ("LALT", "Alt", 1.25), ("SPC", "Space", 6.25), ("RALT", "Alt", 1.25), ("RWIN", "Super", 1.25), ("MENU", "Menu", 1.25), ("RCTL", "Ctrl", 1.25)],
    ]
    for r_idx, r_keys in enumerate(rows_main):
        cx = ox
        ry = my + r_idx * S
        for kid, lbl, wu in r_keys:
            draw_key(cx, ry, wu, 1.0, kid, lbl)
            cx += wu * S

    nav_top = [
        [("INS", "Ins", 1.0), ("HOME", "Home", 1.0), ("PGUP", "PgUp", 1.0)],
        [("DEL", "Del", 1.0), ("END", "End", 1.0), ("PGDN", "PgDn", 1.0)],
    ]
    for r_idx, r_keys in enumerate(nav_top):
        for c_idx, (kid, lbl, wu) in enumerate(r_keys):
            draw_key(nav_x + c_idx * S, my + r_idx * S, wu, 1.0, kid, lbl)
    draw_key(nav_x + 1 * S, my + 3 * S, 1.0, 1.0, "UP", "Up")
    draw_key(nav_x + 0 * S, my + 4 * S, 1.0, 1.0, "LEFT", "Left")
    draw_key(nav_x + 1 * S, my + 4 * S, 1.0, 1.0, "DOWN", "Down")
    draw_key(nav_x + 2 * S, my + 4 * S, 1.0, 1.0, "RIGHT", "Right")

    kp_x = nav_x + 3.35 * S
    kp_grid = [
        [("NLCK", "Num", 1.0, 1.0), ("KP_DIV", "/", 1.0, 1.0), ("KP_MUL", "*", 1.0, 1.0), ("KP_MIN", "-", 1.0, 1.0)],
        [("KP_7", "7", 1.0, 1.0), ("KP_8", "8", 1.0, 1.0), ("KP_9", "9", 1.0, 1.0)],
        [("KP_4", "4", 1.0, 1.0), ("KP_5", "5", 1.0, 1.0), ("KP_6", "6", 1.0, 1.0)],
        [("KP_1", "1", 1.0, 1.0), ("KP_2", "2", 1.0, 1.0), ("KP_3", "3", 1.0, 1.0)],
        [("KP_0", "0", 2.0, 1.0), ("KP_DOT", ".", 1.0, 1.0)],
    ]
    for r_idx, r_keys in enumerate(kp_grid):
        cx = kp_x
        for kid, lbl, wu, hu in r_keys:
            draw_key(cx, my + r_idx * S, wu, hu, kid, lbl)
            cx += wu * S
    draw_key(kp_x + 3 * S, my + 1 * S, 1.0, 2.0, "KP_PLUS", "+")
    draw_key(kp_x + 3 * S, my + 3 * S, 1.0, 2.0, "KP_ENTER", "Enter")

    elems.append(f'<text x="{nav_x + 1.5*S:.1f}" y="{my + 2.48*S:.1f}" font-family="sans-serif" font-size="5.6" font-weight="bold" text-anchor="middle" fill="#4C1D95">Menu: F + Enter</text>')
    elems.append(f'<text x="{nav_x + 1.5*S:.1f}" y="{my + 2.82*S:.1f}" font-family="sans-serif" font-size="5.4" font-weight="bold" text-anchor="middle" fill="#3B0764">Combo: F + KP Dir</text>')

    return (
        '<svg width="680" height="196" viewBox="0 0 680 196">'
        '<rect x="1" y="1" width="678" height="194" rx="6" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.2"/>'
        '<text x="10" y="13" font-family="sans-serif" font-size="8.3" font-weight="bold" fill="#0F172A">2. FULL 104-KEY PC KEYBOARD LOCATOR MAP (BLASTEM &amp; KEGA FUSION DEFAULT BINDINGS)</text>'
        f'{"".join(elems)}</svg>'
    )


ROWS = [
    ("c1", "<strong>&#8592; / &#8594;</strong> <span class='dir'>LEFT / RIGHT</span>", "<strong>Pad 1</strong> D-Pad", "<strong>&#8592; / &#8594;</strong> <span class='dir'>ARROWS</span>", "<code>01/60</code> / <code>PB</code> / <code>TR</code>: Step backward/forward through the 60 scales (or Playbook stages)."),
    ("c1", "<strong>&#8593; / &#8595;</strong> <span class='dir'>UP / DOWN</span>", "<strong>Pad 1</strong> D-Pad", "<strong>&#8593; / &#8595;</strong> <span class='dir'>ARROWS</span>", "<code>&#177;7 SCALES</code> / <code>PLAYBOOK</code>: Jump &#177;7 scales &amp; enter the 80-entry Modulation Playbook."),
    ("c1", "<strong>A</strong> <span class='dir'>TAP</span>", "<strong>Pad 1</strong> A", "<strong>A</strong>", "<code>[GTR]</code> <code>[PNO]</code> <code>[PCM]</code> <code>[ALB]</code>: Cycle active sound engine slots."),
    ("c1", "<strong>A + &#8592;/&#8594;</strong> <span class='dir'>HOLD A + L/R</span>", "<strong>Pad 1</strong> A + D-Pad", "<strong>A + &#8592;/&#8594;</strong>", "<code>INST</code> / <code>WAV</code> &#177;1: Step &#177;1 FM instrument patch or Z80 PCM wavetable."),
    ("c1", "<strong>A + &#8593;/&#8595;</strong> <span class='dir'>HOLD A + U/D</span>", "<strong>Pad 1</strong> A + D-Pad", "<strong>A + &#8593;/&#8595;</strong>", "<code>INST</code> / <code>WAV</code> &#177;10: Jump &#177;10 FM instrument patches or Z80 PCM wavetables."),
    ("c1", "<strong>B</strong> <span class='dir'>TAP (IDLE)</span>", "<strong>Pad 1</strong> B", "<strong>S</strong>", "<code>[C]..[B]</code>: Advance active root key (6-key circle or +1/+7/+5 via <code>ROOT STEP</code>)."),
    ("c1", "<strong>B / C</strong> <span class='dir'>HOLD W/ NOTE</span>", "<strong>Pad 1</strong> B / C", "<strong>S / D</strong>", "<code>PITCH BEND</code>: Smooth bend +3 semitones up (<strong>B</strong>) or dive-bomb &#8722;6 semitones down (<strong>C</strong>)."),
    ("c1", "<strong>C</strong> <span class='dir'>TAP (ATLAS)</span>", "<strong>Pad 1</strong> C", "<strong>D</strong>", "<code>6-STR</code> / <code>8-STR</code> / <code>5-BASS</code> / <code>4-BASS</code>: Cycle fretboard neck layouts in Guitar Atlas."),
    ("c1", "<strong>X / Y / Z</strong>", "<strong>Pad 1</strong> X / Y / Z", "<strong>Q / W / E</strong>", "<code>DEGREES 1, 2, 3</code>: Play Scale Degrees 1, 2, 3. <em>(With <code>P1 A/B/C: 3 NOTES (-3)</code>, A/B/C play &#8722;3, &#8722;2, &#8722;1.)</em>"),
    ("c1", "<strong>START</strong>", "<strong>Pad 1</strong> Start", "<strong>Enter</strong>", "<code>ST:PLAY</code>: Launch/stop the Page 3 Scale Run Sequencer on the active scale."),
    ("c1", "<strong>MODE</strong> <span class='dir'>HOLD</span>", "<strong>Pad 1</strong> Mode", "<strong>F</strong>", "<code>WHAMMY LFO</code>: Engage hardware LFO vibrato (+ <strong>&#8593;/&#8595;</strong> for whammy pitch bends)."),
    ("c1", "<strong>MODE + START</strong>", "<strong>Pad 1</strong> Mode + Start", "<strong>F + Enter</strong>", "<code>SETTINGS OVERLAY</code>: Open or close the 4-page Settings Menu (<code>PAGE 1</code>&#8211;<code>INST</code>)."),
    ("cb", "<strong>MODE + &#8592;/&#8594;</strong> <span class='dir'>COMBO</span>", "<strong>Pad 1</strong> Mode + <strong>Pad 2</strong> L/R", "<strong>F + Num 7 / 9</strong>", "<code>PSG:OFF..YNG:3+O</code>: Cycle 11 SN76489 PSG sub-octave, fifth, third, &amp; sixth layers."),
    ("cb", "<strong>MODE + &#8593;/&#8595;</strong> <span class='dir'>COMBO</span>", "<strong>Pad 1</strong> Mode + <strong>Pad 2</strong> U/D", "<strong>F + Num / / 8</strong>", "<code>DLY:OFF/CHOR/SLAP/LONG</code>: Cycle stereo ping-pong delay &amp; chorus modes."),
    ("c2", "<strong>&#8593; / &#8595;</strong> <span class='dir'>UP / DOWN</span>", "<strong>Pad 2</strong> D-Pad", "<strong>Num /</strong> <span class='dir'>UP</span> <strong>Num 8</strong> <span class='dir'>DN</span>", "<code>OCT:1..OCT:7</code>: Shift the active sound engine slot's octave up or down."),
    ("c2", "<strong>&#8592; / &#8594;</strong> <span class='dir'>LEFT / RIGHT</span>", "<strong>Pad 2</strong> D-Pad", "<strong>Num 7</strong> <span class='dir'>L</span> <strong>Num 9</strong> <span class='dir'>R</span>", "<code>[POLY]..[ARP]</code>: Cycle all 14 articulation &amp; arpeggiator modes."),
    ("c2", "<strong>A / B / C</strong>", "<strong>Pad 2</strong> A / B / C", "<strong>Num 1 / 2 / 3</strong>", "<code>DEGREES 4, 5, 6</code>: Play Scale Degrees 4, 5, and 6 in live performance."),
    ("c2", "<strong>X / Y / Z</strong>", "<strong>Pad 2</strong> X / Y / Z", "<strong>Num 4 / 5 / 6</strong>", "<code>DEGREES 7, 8, 9</code>: Play Scale Degrees 7, 8, and 9 in live performance."),
    ("c2", "<strong>START</strong>", "<strong>Pad 2</strong> Start", "<strong>Num Enter</strong>", "<code>440HZ/432HZ/444HZ/415HZ</code>: Cycle master concert pitch (or Arp Speed in Arp modes)."),
    ("c2", "<strong>MODE</strong>", "<strong>Pad 2</strong> Mode", "<strong>Num +</strong>", "<code>[OFF] [ROC]..[HMR]</code>: Cycle 6 live Z80 808 drum grooves (hold 0.5s for <code>[OFF]</code>)."),
]

CSS_STYLE = """
@page { size: letter portrait; margin: 0.21in 0.34in; }
body { font-family: "Liberation Sans", "DejaVu Sans", Arial, sans-serif; color: #0F172A; font-size: 7.4pt; line-height: 1.22; margin: 0; }
.hdr { width: 100%; border-collapse: collapse; border-bottom: 1.8px solid #0F172A; margin-bottom: 3px; }
.hdr td { padding-bottom: 2px; vertical-align: middle; }
.title { font-size: 13pt; font-weight: 900; letter-spacing: 0.02em; }
.sub { font-size: 7.5pt; font-weight: 700; color: #475569; }
.legend { font-size: 7.0pt; margin-bottom: 3px; }
.sw-p1 { background: #F5F3FF; border: 1px solid #C4B5FD; padding: 0.5px 5px; border-radius: 3px; font-weight: 800; color: #4C1D95; }
.sw-cb { background: #E8E2F8; border: 1px solid #A78BFA; padding: 0.5px 5px; border-radius: 3px; font-weight: 800; color: #3B0764; }
.sw-p2 { background: #FDF2F4; border: 1px solid #FECDD3; padding: 0.5px 5px; border-radius: 3px; font-weight: 800; color: #9F1239; }
table.ctrl { width: 100%; border-collapse: collapse; font-size: 7.25pt; margin-bottom: 4px; break-inside: avoid; }
table.ctrl th { border: 1px solid #94A3B8; padding: 2px 5px; text-align: left; font-weight: 800; background: #F1F5F9; }
table.ctrl td { border: 1px solid #CBD5E1; padding: 2.0px 5px; vertical-align: middle; }
td.act { background: #FFFFFF; }
td.c1 { background: #F5F3FF; }
td.cb { background: #E8E2F8; }
td.c2 { background: #FDF2F4; }
td.fn { background: #FFFFFF; }
.dir { color: #64748B; font-size: 6.1pt; font-weight: 700; }
code { font-family: "Liberation Mono", "DejaVu Sans Mono", monospace; font-size: 6.7pt; background: #F1F5F9; border: 1px solid #CBD5E1; padding: 0 2.5px; border-radius: 2px; font-weight: 700; }
.svg-wrap { margin-bottom: 4px; }
"""


def build_quickstart_page():
    trows = "".join(
        f'<tr><td class="act">{c1}</td><td class="{cls}">{c2}</td><td class="{cls}">{c3}</td><td class="fn">{c4}</td></tr>'
        for cls, c1, c2, c3, c4 in ROWS
    )
    return (
        '<table class="hdr"><tr>'
        '<td><div class="title">12-TONE TORUS &amp; M68K SYNTH WORKSTATION (v429)</div>'
        '<div class="sub">Sega Genesis / Mega Drive ROM Manual &bull; Dual 6-Button Controller &amp; Emulator Quickstart</div></td>'
        f'<td style="width:50px; text-align:right;">{svg_img(make_torus_svg(45))}</td>'
        '</tr></table>'
        '<div class="legend"><strong>Color Key (Controller Columns):</strong> '
        '<span class="sw-p1">Controller 1</span> &nbsp; '
        '<span class="sw-cb">Both-Controller Combos</span> &nbsp; '
        '<span class="sw-p2">Controller 2</span> &nbsp; '
        '<em>(Use both pads via Port 1+2, Sega Team Player multitap, or single-keyboard dual-pad bindings.)</em></div>'
        '<table class="ctrl"><thead><tr>'
        '<th style="width:20%;">Control / Combo</th>'
        '<th style="width:17%;">Sega Genesis</th>'
        '<th style="width:18%;">BlastEm / Kega</th>'
        '<th style="width:45%;">HUD Name &amp; What It Does</th>'
        f'</tr></thead><tbody>{trows}</tbody></table>'
        f'<div class="svg-wrap">{svg_img(make_dual_controllers_svg())}</div>'
        f'<div class="svg-wrap">{svg_img(make_full_keyboard_svg())}</div>'
    )


def main():
    parser = argparse.ArgumentParser(description="Generate the 12-Tone Torus ROM Quickstart Guide PDF")
    parser.add_argument("-o", "--output", default="quickstart_12_tone_torus_rom.pdf", help="Output PDF path")
    args = parser.parse_args()

    html = (
        f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS_STYLE}</style></head>'
        f'<body>{build_quickstart_page()}</body></html>'
    )
    weasyprint.HTML(string=html).write_pdf(args.output)
    print(f"Generated {args.output}")


if __name__ == "__main__":
    main()
