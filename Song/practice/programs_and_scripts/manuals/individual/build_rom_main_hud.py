#!/usr/bin/env python3
import argparse
import base64
import math
from weasyprint import HTML

def svg_img(svg_code):
    ns = "http://www.w3.org" + "/2000/svg"
    if "xmlns=" not in svg_code:
        svg_code = svg_code.replace("<svg ", f'<svg xmlns="{ns}" ', 1)
    for ent, num in [("&times;", "&#215;"), ("&minus;", "&#8722;"), ("&bull;", "&#8226;"), ("&ndash;", "&#8211;"), ("&mdash;", "&#8212;")]:
        svg_code = svg_code.replace(ent, num)
    b64 = base64.b64encode(svg_code.encode("utf-8")).decode("ascii")
    return f'<img src="data:image/svg+xml;base64,{b64}" style="width:100%; height:auto; display:block;"/>'

def make_main_screen_svg(include_dedication=False):
    cx, cy, ro, ri = 86, 86, 46, 20
    active = {0, 2, 3, 5, 7, 8, 11}
    elems = []
    for i in range(12):
        c_deg = -90 + (i - 1) * 30
        a1, a2 = math.radians(c_deg - 15), math.radians(c_deg + 15)
        x1o, y1o = cx + ro * math.cos(a1), cy + ro * math.sin(a1)
        x2o, y2o = cx + ro * math.cos(a2), cy + ro * math.sin(a2)
        x2i, y2i = cx + ri * math.cos(a2), cy + ri * math.sin(a2)
        x1i, y1i = cx + ri * math.cos(a1), cy + ri * math.sin(a1)
        fill = "#7C3AED" if i in active else "#111827"
        d = (
            f"M {x1o:.2f} {y1o:.2f} A {ro:.2f} {ro:.2f} 0 0 1 {x2o:.2f} {y2o:.2f} "
            f"L {x2i:.2f} {y2i:.2f} A {ri:.2f} {ri:.2f} 0 0 0 {x1i:.2f} {y1i:.2f} Z"
        )
        elems.append(f'<path d="{d}" fill="{fill}" stroke="#94A3B8" stroke-width="0.9"/>')

    strip_x0, strip_y0, cw, ch = 152, 72, 13.8, 26
    for idx in range(16):
        note = idx % 12
        sx = strip_x0 + idx * cw
        if idx == 0:
            sfill = "#5B21B6"
        elif note in active:
            sfill = "#7C3AED"
        else:
            sfill = "#111827"
        elems.append(f'<rect x="{sx:.1f}" y="{strip_y0}" width="{cw:.1f}" height="{ch}" fill="{sfill}" stroke="#94A3B8" stroke-width="0.9"/>')

    nut_x = strip_x0 + cw - 1.15
    elems.append(f'<rect x="{nut_x:.2f}" y="{strip_y0 - 4}" width="2.3" height="{ch + 8}" fill="#CBD5E1"/>')
    end_x = strip_x0 + 16 * cw
    elems.append(f'<line x1="{end_x:.1f}" y1="{strip_y0 + 3}" x2="{end_x + 7:.1f}" y2="{strip_y0 - 5}" stroke="#7C3AED" stroke-width="1.3"/>')

    ded_line = '<text x="198" y="166" font-family="monospace" font-size="6.4" font-weight="bold" text-anchor="middle" fill="#A78BFA">DEDICATED TO MIRCEA KITSUNE &amp; MJ CC0</text>' if include_dedication else ""
    sb_h = 172 if include_dedication else 164
    vb_h = 176 if include_dedication else 168

    screen_box = (
        f'<rect x="4" y="2" width="388" height="{sb_h}" rx="10" fill="#050811" stroke="#334155" stroke-width="1.5"/>'
        '<text x="14" y="15" font-family="monospace" font-size="7.3" font-weight="bold" fill="#F8FAFC">12-TONE TORUS &amp; M68K SYNTH WORKSTATION CC0</text>'
        '<text x="14" y="26" font-family="monospace" font-size="7.1" font-weight="bold" fill="#FACC15">01/60 HARMONIC MINOR</text>'
        '<text x="14" y="36" font-family="monospace" font-size="6.9" fill="#CBD5E1">1 2 B3 4 5 B6 7 * W - H -</text>'
        '<text x="372" y="16" font-family="monospace" font-size="7.3" font-weight="bold" text-anchor="end" fill="#38BDF8">[GTR]</text>'
        '<text x="372" y="27" font-family="monospace" font-size="7.3" font-weight="bold" text-anchor="end" fill="#FACC15">[C]</text>'
        f'{"".join(elems)}'
        '<text x="198" y="131" font-family="monospace" font-size="7.0" font-weight="bold" text-anchor="middle" fill="#F8FAFC">INST 00: SHRED LEAD GTR OCT:4 440HZ</text>'
        '<text x="198" y="140" font-family="monospace" font-size="6.9" font-weight="bold" text-anchor="middle" fill="#38BDF8">[POLY]  <tspan fill="#FB7185">[OFF]</tspan></text>'
        '<text x="198" y="149" font-family="monospace" font-size="6.7" text-anchor="middle" fill="#94A3B8">PSG:OFF  DLY:OFF</text>'
        '<text x="198" y="158" font-family="monospace" font-size="6.5" text-anchor="middle" fill="#CBD5E1">DPAD:SC  A:MODE  B:KEY  C:---  ST:PLAY</text>'
        f'{ded_line}'
    )

    callouts = (
        '<rect x="400" y="2" width="276" height="37" rx="4" fill="#FFFBEB" stroke="#EAB308" stroke-width="1.1"/>'
        '<text x="407" y="13" font-family="sans-serif" font-size="6.8" font-weight="bold" fill="#854D0E">1. TOP HEADER BAR</text>'
        '<text x="407" y="22" font-family="sans-serif" font-size="6.1" fill="#1E293B">Scale # (01/60), Scale Name, Active Slot [GTR]/[PNO]/</text>'
        '<text x="407" y="30" font-family="sans-serif" font-size="6.1" fill="#1E293B">[PCM], Root Key [C]..[B], &amp; W/H Interval Formula.</text>'

        '<rect x="400" y="43" width="276" height="43" rx="4" fill="#F5F3FF" stroke="#7C3AED" stroke-width="1.1"/>'
        '<text x="407" y="54" font-family="sans-serif" font-size="6.8" font-weight="bold" fill="#4C1D95">2. 12-TONE TORUS &amp; 16-CELL STRIP</text>'
        '<text x="407" y="63" font-family="sans-serif" font-size="6.1" fill="#1E293B">Torus: uniform purple scale tones (flashes bright on play).</text>'
        '<text x="407" y="71" font-family="sans-serif" font-size="6.1" fill="#1E293B">Strip: Cell 0 darker root shade + single grey Nut Bar</text>'
        '<text x="407" y="79" font-family="sans-serif" font-size="6.1" fill="#1E293B">before Fret 1; Frets 12..15 show octave continuation.</text>'

        '<rect x="400" y="90" width="276" height="37" rx="4" fill="#F0F9FF" stroke="#0284C7" stroke-width="1.1"/>'
        '<text x="407" y="101" font-family="sans-serif" font-size="6.8" font-weight="bold" fill="#075985">3. SYNTH &amp; ENGINE STATUS BLOCK</text>'
        '<text x="407" y="110" font-family="sans-serif" font-size="6.1" fill="#1E293B">Active Patch/Wave Name, Octave (1-7), Concert Hz,</text>'
        '<text x="407" y="118" font-family="sans-serif" font-size="6.1" fill="#1E293B">Play Mode [POLY..ARP], &amp; 808 Groove [OFF..HMR].</text>'

        '<rect x="400" y="131" width="276" height="37" rx="4" fill="#F8FAFC" stroke="#64748B" stroke-width="1.1"/>'
        '<text x="407" y="142" font-family="sans-serif" font-size="6.8" font-weight="bold" fill="#334155">4. LAYER, TEMPERAMENT &amp; LIVE I/O BAR</text>'
        '<text x="407" y="151" font-family="sans-serif" font-size="6.1" fill="#1E293B">PSG Harmony Layer, Stereo Delay, Sustain/Link Tags,</text>'
        f'<text x="407" y="159" font-family="sans-serif" font-size="6.1" fill="#1E293B">{"Quick Control Legend, &amp; CC0 Dedication." if include_dedication else "Quick Control Legend, &amp; CC0 Public Domain Dedication."}</text>'
    )
    return f'<svg width="680" height="{vb_h}" viewBox="0 0 680 {vb_h}">{screen_box}{callouts}</svg>'

CSS_HUD = (
    '@page { size: letter portrait; margin: 0.22in 0.30in; }'
    'body { font-family: -apple-system, BlinkMacSystemFont, "Liberation Sans", "DejaVu Sans", Arial, sans-serif; color: #0F172A; font-size: 7.5pt; line-height: 1.25; margin: 0; }'
    '.hdr { width: 100%; border-collapse: collapse; border-bottom: 2px solid #0F172A; margin-bottom: 5px; }'
    '.hdr td { padding-bottom: 3px; vertical-align: middle; }'
    '.title { font-size: 13.5pt; font-weight: 900; letter-spacing: 0.01em; }'
    '.sub { font-size: 7.8pt; font-weight: 700; color: #475569; }'
    '.badge-top { background: #1E1B4B; color: #FDE047; border: 1.5px solid #CA8A04; padding: 2px 7px; border-radius: 4px; font-weight: 900; font-size: 7.3pt; }'
    '.card { border: 1.2px solid #94A3B8; border-radius: 5px; margin-bottom: 5px; overflow: hidden; break-inside: avoid; }'
    '.card-hd { background: #1E293B; color: #FFFFFF; padding: 2.5px 7px; font-weight: 800; font-size: 7.7pt; }'
    '.card-tag { float: right; background: #E0E7FF; color: #1E1B4B; padding: 0 5px; border-radius: 3px; font-size: 6.7pt; font-family: monospace; }'
    '.card-bd { padding: 4px 6px; background: #FFFFFF; }'
    'table.tbl { width: 100%; border-collapse: collapse; font-size: 7.15pt; }'
    'table.tbl th { background: #F1F5F9; border: 1px solid #94A3B8; padding: 2.2px 5px; text-align: left; font-weight: 800; }'
    'table.tbl td { border: 1px solid #CBD5E1; padding: 2.15px 5px; vertical-align: top; }'
    'table.tbl-top td { padding: 2.2px 5px; }'
    'table.tbl-right td { padding: 3.15px 5px; }'
    'code { font-family: "Liberation Mono", "DejaVu Sans Mono", monospace; font-size: 6.75pt; background: #F1F5F9; border: 1px solid #CBD5E1; padding: 0 3px; border-radius: 2px; font-weight: 700; }'
    '.p1 { background: #F5F3FF; border: 1px solid #C4B5FD; color: #4C1D95; padding: 0 3px; border-radius: 2px; font-size: 6.5pt; font-weight: 800; }'
    '.p2 { background: #FDF2F4; border: 1px solid #FECDD3; color: #9F1239; padding: 0 3px; border-radius: 2px; font-size: 6.5pt; font-weight: 800; }'
    '.grid { width: 100%; border-collapse: collapse; }'
    '.grid td.col-l { width: 49%; vertical-align: top; padding-right: 4px; }'
    '.grid td.col-r { width: 51%; vertical-align: top; padding-left: 4px; }'
)

SLOTS_BASE = [
    ("<code>[GTR]</code>", "<strong>FM Slot 1 (Guitar / Lead)</strong>", "YM2612 4-Operator FM synthesis (Voices 1\u20135). Accesses 40 built-in CC0 patches (<code>00..39</code>), 128 WOPN2 GM patches (<code>128..255</code>), up to 2.4M <code>.tfi</code> patches (<code>512+</code>), and 128 RAM <code>USR</code> patches. Independent octave (<code>OCT:1..7</code>) &amp; <code>GTR WARP</code>."),
    ("<code>[PNO]</code>", "<strong>FM Slot 2 (Piano / Keys)</strong>", "Independent YM2612 FM slot with its own saved patch, octave (<code>OCT:1..7</code>), and <code>PNO WARP</code>. Renders black-key shading on the 16-cell strip and pairs with <code>[GTR]</code> in <code>[DUAL]</code> / <code>[TRIPL]</code> / <code>[ARP]</code> modes."),
    ("<code>[PCM]</code>", "<strong>Z80 ~37.6 kHz Wavetable</strong>", "Cycle-counted Z80 DAC engine playing 1,024-byte 4-cycle wavetables (<code>WAV 00..16</code> CC0 + external <code>.wav</code> banks + 31 RAM <code>USR WAV</code> slots), locked to YM2612/PSG pitch across all 4 concert tunings &amp; Rameau 1726."),
]

SLOT_ALBUM = (
    "<code>[ALB]</code>",
    "<strong>CC0 Chiptune Jukebox</strong>",
    "Hardware VGM / tracker song player streaming bundled public-domain tracks (<code>01/12..12/12</code>) with live visualizer feedback.",
)

MODES_14 = [
    ("<code>[POLY]</code>", "3-voice polyphonic FM chords across Ch 1\u20133 (or priority-tracked mono in <code>[PCM]</code>)."),
    ("<code>[LEGA]</code>", "Monophonic portamento glide smoothly bending pitch between overlapping notes."),
    ("<code>[HARM]</code>", "Lead + automatic scale-quantized harmony voice (<code>HARM INT</code>) + sub-octave bass."),
    ("<code>[DUAL]</code>", "Stacks <code>[GTR]</code> + <code>[PNO]</code> simultaneously in detuned stereo unison."),
    ("<code>[DUAL+]</code>", "Staggered bloom: <code>[GTR]</code> attacks first, <code>[PNO]</code> blooms 6 frames (~100 ms) later."),
    ("<code>[TRIPL]</code>", "3-engine unison stack: <code>[GTR]</code> + <code>[PNO]</code> + Z80 <code>[PCM]</code> wavetable together."),
    ("<code>[TRPL+]</code>", "3-stage staggered bloom: <code>[GTR]</code> (0f) &rarr; <code>[PNO]</code> (+6f) &rarr; <code>[PCM]</code> (+12f)."),
    ("<code>[P+ARP]</code>", "Holds 3-voice <code>[GTR]</code> chords while arpeggiating <code>[PNO]</code> across held keys."),
    ("<code>[D+ARP]</code>", "Arpeggiates <code>[GTR]</code> + <code>[PNO]</code> stacked in unison across held chord notes."),
    ("<code>[T+ARP]</code>", "Triple-layer arpeggiator firing <code>[GTR]</code> + <code>[PNO]</code> + <code>[PCM]</code> on every step."),
    ("<code>[T+HRM]</code>", "Triple-engine stack with automatic diatonic harmony interval + sub-bass."),
    ("<code>[TARPH]</code>", "Triple arpeggiator with harmonized interval steps across all 3 engines."),
    ("<code>[ARPH]</code>", "Single-slot arpeggiator adding the active <code>HARM INT</code> interval on every step."),
    ("<code>[ARP]</code>", "Classic single-slot arpeggiator (<code>UP</code>, <code>DOWN</code>, <code>UP-DOWN</code>; speed via Pad 2 Start)."),
]

def build_main_hud_html(include_dedication=False, include_album=False):
    slots = SLOTS_BASE + ([SLOT_ALBUM] if include_album else [])
    slot_count = "4" if include_album else "3"
    slots_rows = "".join(f"<tr><td>{t}</td><td>{e}</td><td>{d}</td></tr>" for t, e, d in slots)
    modes_rows = "".join(f"<tr><td>{t}</td><td>{d}</td></tr>" for t, d in MODES_14)

    return (
        f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS_HUD}</style></head><body>'
        '<table class="hdr"><tr>'
        '<td><div class="title">MAIN SCREEN HUD, SOUND ENGINES &amp; PERFORMANCE MODES</div>'
        '<div class="sub">12-Tone Torus Anatomy, Sound Slots, 14 Play/Arp Modes, PSG Layers, Stereo Delay, 808 Grooves &amp; Temperament</div></td>'
        '<td style="text-align:right;"><span class="badge-top">LIVE PERFORMANCE ENGINE</span></td>'
        '</tr></table>'

        '<div class="card">'
        '<div class="card-hd">MAIN 12-TONE TORUS PERFORMANCE SCREEN &amp; LIVE TELEMETRY HUD ANATOMY <span class="card-tag">VISUAL MODE: BOOK LARGE</span></div>'
        f'<div class="card-bd">{svg_img(make_main_screen_svg(include_dedication=include_dedication))}</div>'
        '</div>'

        '<div class="card">'
        f'<div class="card-hd">1. THE {slot_count} SOUND ENGINE SLOTS (CYCLE WITH PAD 1 A) <span class="card-tag">YM2612 FM + Z80 DAC</span></div>'
        '<div class="card-bd" style="padding:0;">'
        '<table class="tbl tbl-top"><thead><tr>'
        '<th style="width:9%;">HUD Tag</th><th style="width:24%;">Engine &amp; Hardware</th><th style="width:67%;">Capabilities, Patch Capacity &amp; Real-Time Controls</th>'
        f'</tr></thead><tbody>{slots_rows}</tbody></table></div></div>'

        '<table class="grid"><tr>'
        '<td class="col-l">'
        '<div class="card" style="margin-bottom:0;">'
        '<div class="card-hd">2. ALL 14 PLAY &amp; ARP MODES <span class="card-tag">PAD 2 &larr;/&rarr;</span></div>'
        '<div class="card-bd" style="padding:0;">'
        '<table class="tbl"><thead><tr>'
        '<th style="width:20%;">Mode Tag</th><th style="width:80%;">Voice Architecture &amp; Articulation</th>'
        f'</tr></thead><tbody>{modes_rows}</tbody></table></div></div>'
        '</td>'

        '<td class="col-r">'
        '<div class="card">'
        '<div class="card-hd">3. SN76489 PSG &amp; STEREO DELAY <span class="card-tag">MODE + PAD 2</span></div>'
        '<div class="card-bd" style="padding:0;">'
        '<table class="tbl tbl-right"><thead><tr>'
        '<th style="width:29%;">Control</th><th style="width:71%;">Modes &amp; Audio Effect</th>'
        '</tr></thead><tbody>'
        '<tr><td><strong>PSG Harmony</strong><br/><span class="p1">Mode + Pad 2 &larr;/&rarr;</span></td>'
        '<td>11 square-wave harmony/sub layers: <code>OFF</code>, <code>-10</code>, <code>-20</code>, <code>DUO</code> (-10/-20), <code>5TH</code> (+7), <code>SUB+5TH</code>, <code>3RD:MDN</code>, <code>MDN+SUB</code>, <code>6TH:PRS</code>, <code>OCT:PRS</code>, and <code>YNG:3+0</code>.</td></tr>'
        '<tr><td><strong>Stereo Delay</strong><br/><span class="p1">Mode + Pad 2 &uarr;/&darr;</span></td>'
        '<td>Uses YM2612 Ch 4 (Hard Left <code>$80</code>) &amp; Ch 5 (Hard Right <code>$40</code>) for 4 modes: <code>DLY:OFF</code>, <code>DLY:CHOR</code> (stereo doubler), <code>DLY:SLAP</code> (115/230 ms), and <code>DLY:LONG</code> (215/430 ms).</td></tr>'
        '</tbody></table></div></div>'

        '<div class="card">'
        '<div class="card-hd">4. 808 DRUM GROOVES &amp; PLAYBOOK <span class="card-tag">GROOVE + PB/TR</span></div>'
        '<div class="card-bd" style="padding:0;">'
        '<table class="tbl tbl-right"><thead><tr>'
        '<th style="width:29%;">Feature</th><th style="width:71%;">Live Accompaniment &amp; Modulation</th>'
        '</tr></thead><tbody>'
        '<tr><td><strong>6 Z80 808 Grooves</strong><br/><span class="p2">Pad 2 Mode (Num +)</span></td>'
        '<td>Cycles <code>[OFF]</code>, <code>[ROC]</code> (Rock 4/4), <code>[DOM]</code> (Doom Heavy), <code>[FNK]</code> (Cyber-Funk), <code>[GLP]</code> (Maiden Gallop), <code>[PNK]</code> (Painkiller), &amp; <code>[HMR]</code> (Hammer &amp; Anvil). Hold 0.5s for <code>[OFF]</code>.</td></tr>'
        '<tr><td><strong>80-Entry Playbook</strong><br/><span class="p1">Pad 1 D-Pad &uarr;/&darr;</span></td>'
        '<td>Enters 20 multi-stage Songwriter Modulation Recipes (<code>PB 01..20</code>) + 60 Scale Transition chains (<code>TR 21..80</code>). Use <code>&larr;/&rarr;</code> to step stages &amp; pivot chords.</td></tr>'
        '</tbody></table></div></div>'

        '<div class="card" style="margin-bottom:0;">'
        '<div class="card-hd">5. TEMPERAMENT &amp; CONCERT PITCH <span class="card-tag">RAMEAU 1726 + HZ</span></div>'
        '<div class="card-bd" style="padding:0;">'
        '<table class="tbl tbl-right"><thead><tr>'
        '<th style="width:29%;">Tuning Control</th><th style="width:71%;">Pitch &amp; Historical Calibration</th>'
        '</tr></thead><tbody>'
        '<tr><td><strong>Rameau 1726 vs. 12-TET</strong><br/><span class="p1">Page 1 #12-13</span></td>'
        '<td>Synchronizes YM2612 F-Numbers, SN76489 dividers, and Z80 DAC phase steps to Jean-Philippe Rameau\'s 1726 unequal temperament (pure 5/4 thirds) or standard 12-TET.</td></tr>'
        '<tr><td><strong>4 Concert Pitches</strong><br/><span class="p2">Pad 2 Start (Num Ent)</span></td>'
        '<td>Instant hardware retuning across all 3 sound chips: <code>440HZ</code> (ISO Standard), <code>432HZ</code> (Verdi / Natural), <code>444HZ</code> (Bright Orchestral), and <code>415HZ</code> (Baroque Pitch; HUD shows <code>R415HZ</code> in Rameau mode).</td></tr>'
        '</tbody></table></div></div>'
        '</td></tr></table>'
        '</body></html>'
    )

def main():
    parser = argparse.ArgumentParser(description="Main Screen HUD & Sound Engines Page for 12-Tone Torus ROM Manual")
    parser.add_argument("-o", "--output", default="main_hud_12_tone_torus_rom.pdf", help="Output PDF path")
    parser.add_argument("--include-dedication", action="store_true", help="Include Mircea Kitsune & MJ CC0 dedication line inside CRT screen SVG")
    parser.add_argument("--include-album", action="store_true", help="Include optional [ALB] CC0 jukebox slot")
    args = parser.parse_args()

    html = build_main_hud_html(include_dedication=args.include_dedication, include_album=args.include_album)
    HTML(string=html).write_pdf(args.output)
    print(f"Generated {args.output}")

if __name__ == "__main__":
    main()
