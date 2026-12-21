#!/usr/bin/env python3
"""
12-Tone Torus & M68K Synth Workstation (v429)
Workstation Editors, Scale Detector & Linux MIDI Studio Pages Generator
"""

import argparse
import base64
import weasyprint


def svg_img(svg_code):
    ns = "http://www.w3.org" + "/2000/svg"
    if "xmlns=" not in svg_code:
        svg_code = svg_code.replace("<svg ", f'<svg xmlns="{ns}" ', 1)
    # Standalone XML SVG data URIs only support the 5 built-in XML entities
    xml_safe = (
        svg_code.replace("&times;", "&#215;")
        .replace("&minus;", "&#8722;")
        .replace("&bull;", "&#8226;")
        .replace("&rarr;", "&#8594;")
        .replace("&larr;", "&#8592;")
        .replace("&uarr;", "&#8593;")
        .replace("&darr;", "&#8595;")
        .replace("&plusmn;", "&#177;")
    )
    b64 = base64.b64encode(xml_safe.encode("utf-8")).decode("ascii")
    return f'<img src="data:image/svg+xml;base64,{b64}" style="width:100%; height:auto; display:block; margin-top:4px;"/>'


def make_fm_algos_svg():
    algos = [
        ("ALG 0", "1->2->3->[4]", "Serial FM (Brass/Lead)"),
        ("ALG 1", "(1+2)->3->[4]", "Dual Mod (Synth/Bass)"),
        ("ALG 2", "(1+(2->3))->[4]", "Root+Serial (Pluck)"),
        ("ALG 3", "((1->2)+3)->[4]", "Branch+Mod (Bell/EP)"),
        ("ALG 4", "(1->[2])+(3->[4])", "2-Carrier (Dual Voice)"),
        ("ALG 5", "1->([2]+[3]+[4])", "3-Carrier (Strings/Pad)"),
        ("ALG 6", "(1->[2])+[3]+[4]", "1Mod+2Sine (Organ)"),
        ("ALG 7", "[1]+[2]+[3]+[4]", "4-Op Additive (Organ)"),
    ]
    boxes = []
    for i, (name, route, desc) in enumerate(algos):
        x = 6 + i * 84
        boxes.append(
            f'<rect x="{x}" y="18" width="80" height="44" rx="4" fill="#F8FAFC" stroke="#94A3B8" stroke-width="1"/>'
            f'<text x="{x+40}" y="29" font-family="sans-serif" font-size="7.2" font-weight="bold" text-anchor="middle" fill="#1E1B4B">{name}</text>'
            f'<text x="{x+40}" y="41" font-family="monospace" font-size="6.3" font-weight="bold" text-anchor="middle" fill="#5B21B6">{route}</text>'
            f'<text x="{x+40}" y="53" font-family="sans-serif" font-size="5.6" text-anchor="middle" fill="#475569">{desc}</text>'
        )
    return (
        '<svg width="680" height="67" viewBox="0 0 680 67">'
        '<rect x="1" y="1" width="678" height="65" rx="5" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.1"/>'
        '<text x="8" y="13" font-family="sans-serif" font-size="7.4" font-weight="bold" fill="#0F172A">YM2612 ALGORITHM ROUTING REFERENCE ([Brackets] = Audio Output Carriers; Unbracketed = Modulators)</text>'
        f'{"".join(boxes)}</svg>'
    )


def make_pinwheel_svg():
    return (
        '<svg width="680" height="106" viewBox="0 0 680 106">'
        '<rect x="1" y="1" width="678" height="104" rx="5" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.1"/>'
        '<text x="8" y="13.5" font-family="sans-serif" font-size="7.5" font-weight="bold" fill="#0F172A">4-WALL 128-MIDI PINWHEEL PIANO GEOMETRY &amp; REAL-TIME SCORING PIPELINE</text>'
        '<rect x="10" y="19" width="188" height="80" rx="4" fill="#0F172A" stroke="#334155"/>'
        '<rect x="14" y="22" width="180" height="10" fill="#EDE9FE"/><text x="104" y="29" font-family="sans-serif" font-size="5.6" font-weight="bold" text-anchor="middle" fill="#1E1B4B">TOP WALL: MIDI 43..103 (G2..G7)</text>'
        '<rect x="14" y="85" width="180" height="10" fill="#EDE9FE"/><text x="104" y="92" font-family="sans-serif" font-size="5.6" font-weight="bold" text-anchor="middle" fill="#1E1B4B">BOTTOM WALL: MIDI 127..91 (INVERTED)</text>'
        '<rect x="14" y="33" width="13" height="51" fill="#FFE4E6"/><text x="20.5" y="59" font-family="sans-serif" font-size="5.0" font-weight="bold" text-anchor="middle" fill="#881337" transform="rotate(-90 20.5 59)">L: 0..41</text>'
        '<rect x="181" y="33" width="13" height="51" fill="#FFE4E6"/><text x="187.5" y="59" font-family="sans-serif" font-size="5.0" font-weight="bold" text-anchor="middle" fill="#881337" transform="rotate(90 187.5 59)">R: 105..127</text>'
        '<text x="104" y="49" font-family="sans-serif" font-size="6.4" font-weight="bold" text-anchor="middle" fill="#FDE047">CHORD : [E] MINOR</text>'
        '<text x="104" y="60" font-family="sans-serif" font-size="5.8" text-anchor="middle" fill="#E2E8F0">NOTES : E . F# G . A B C D</text>'
        '<text x="104" y="71" font-family="sans-serif" font-size="6.2" font-weight="bold" text-anchor="middle" fill="#38BDF8">#1 FIT: [E] HARMONIC MINOR</text>'
        '<rect x="206" y="19" width="228" height="38" rx="4" fill="#EDE9FE" stroke="#7C3AED"/>'
        '<text x="320" y="32" font-family="sans-serif" font-size="6.8" font-weight="bold" text-anchor="middle" fill="#4C1D95">8-ATTACK SLIDING RING + 8.0s IDLE RESET</text>'
        '<text x="320" y="43" font-family="sans-serif" font-size="5.9" text-anchor="middle" fill="#3B0764">Tracks last 8 attacked notes + lowest bass anchor;</text>'
        '<text x="320" y="52" font-family="sans-serif" font-size="5.9" text-anchor="middle" fill="#3B0764">auto-clears after 8.0s silence or C:CLR press</text>'
        '<rect x="442" y="19" width="228" height="38" rx="4" fill="#DCFCE7" stroke="#16A34A"/>'
        '<text x="556" y="32" font-family="sans-serif" font-size="6.8" font-weight="bold" text-anchor="middle" fill="#166534">O(1) 4,096-ENTRY DetScaleLUT SCORING</text>'
        '<text x="556" y="43" font-family="sans-serif" font-size="5.9" text-anchor="middle" fill="#14532D">Instant top-4 ranking across 60 scales &#215; 12 roots</text>'
        '<text x="556" y="52" font-family="sans-serif" font-size="5.9" text-anchor="middle" fill="#14532D">(+32 hit, &#8722;12 unused, &#8722;48 miss + bass/5th bonus)</text>'
        '<rect x="206" y="61" width="464" height="38" rx="4" fill="#FEFCE8" stroke="#CA8A04"/>'
        '<text x="438" y="74" font-family="sans-serif" font-size="6.7" font-weight="bold" text-anchor="middle" fill="#854D0E">BUILT-IN 20-CHORD QUALITY RECOGNIZER (DetChordTable)</text>'
        '<text x="438" y="85" font-family="sans-serif" font-size="5.8" text-anchor="middle" fill="#713F12">TONIC &#8226; 5 POWER &#8226; MAJOR &#8226; MINOR &#8226; DIM &#8226; AUG &#8226; SUS2 &#8226; SUS4 &#8226; MAJ7 &#8226; DOM7</text>'
        '<text x="438" y="94" font-family="sans-serif" font-size="5.8" text-anchor="middle" fill="#713F12">MIN7 &#8226; MIN/MAJ7 &#8226; M7b5 &#8226; DIM7 &#8226; MAJ6 &#8226; MIN6 &#8226; 7SUS4 &#8226; DOM9 &#8226; MIN9 &#8226; MAJ9</text>'
        '</svg>'
    )


CSS_EDITORS = """
@page { size: letter portrait; margin: 0.22in 0.32in; }
body { font-family: "Liberation Sans", "DejaVu Sans", Arial, sans-serif; color: #0F172A; font-size: 8.1pt; line-height: 1.32; margin: 0; }
.hdr { width: 100%; border-collapse: collapse; border-bottom: 2.2px solid #0F172A; margin-bottom: 6px; }
.hdr td { padding-bottom: 3px; vertical-align: middle; }
.title { font-size: 13pt; font-weight: 900; letter-spacing: 0.02em; }
.sub { font-size: 7.9pt; font-weight: 700; color: #475569; }
.badge { background: #1E1B4B; color: #FDE047; font-size: 7.2pt; font-weight: 800; padding: 2.5px 8px; border-radius: 4px; letter-spacing: 0.04em; }
.card { border: 1.3px solid #CBD5E1; border-radius: 6px; padding: 6.5px 8.5px; margin-bottom: 7px; background: #FFFFFF; break-inside: avoid; }
.card-hdr { font-size: 9.2pt; font-weight: 900; color: #0F172A; border-bottom: 1.3px solid #E2E8F0; padding-bottom: 2px; margin-bottom: 4px; }
.card-hdr span.tag { float: right; font-size: 6.9pt; font-weight: 800; background: #F1F5F9; border: 1px solid #CBD5E1; padding: 1px 6px; border-radius: 3px; color: #334155; }
table.tbl { width: 100%; border-collapse: collapse; font-size: 7.6pt; margin-top: 3px; margin-bottom: 3px; }
table.tbl th { border: 1px solid #94A3B8; padding: 2.6px 5.5px; text-align: left; font-weight: 800; background: #F1F5F9; }
table.tbl td { border: 1px solid #CBD5E1; padding: 2.4px 5.5px; vertical-align: top; }
td.c1 { background: #F5F3FF; }
td.c2 { background: #FDF2F4; }
td.cb { background: #E8E2F8; }
.callout { background: #F8FAFC; border-left: 3.5px solid #7C3AED; border-top: 1px solid #E2E8F0; border-right: 1px solid #E2E8F0; border-bottom: 1px solid #E2E8F0; padding: 4px 8px; border-radius: 0 4px 4px 0; font-size: 7.5pt; margin-top: 4px; }
.sonic-box { background: #FEFCE8; border: 1.2px solid #FACC15; border-left: 4px solid #1E1B4B; padding: 4.5px 8px; border-radius: 4px; font-size: 7.55pt; margin-bottom: 5px; }
code { font-family: "Liberation Mono", "DejaVu Sans Mono", monospace; font-size: 7.1pt; background: #F1F5F9; border: 1px solid #CBD5E1; padding: 0 3px; border-radius: 2px; font-weight: 700; }
.pb { page-break-before: always; }
"""


def build_editors_pages():
    pa = f"""
    <table class="hdr"><tr>
      <td><div class="title">BUILT-IN WORKSTATION EDITORS &amp; ANALYTICAL VIEWS</div>
      <div class="sub">Vertical 24-Fret Guitar &amp; Piano Atlas &bull; 4-Op YM2612 FM Synth Editor, Operator Matrix &amp; USR RAM Bank</div></td>
      <td style="text-align:right;"><span class="badge">WORKSTATION EDITORS A</span></td>
    </tr></table>

    <div class="card">
      <div class="card-hdr">1. Vertical 24-Fret Guitar &amp; Piano Atlas <span class="tag">OPEN: INST TAB &rarr; GUITAR ATLAS [L/R]</span></div>
      <p style="margin:0 0 3px 0;">Projects the active scale or Playbook stage onto a <strong>2-octave overlapping piano roll</strong> (top, Rows 1&ndash;2) and a <strong>vertical 24-fret neck</strong> (Rows 3&ndash;27) with 3-tier octave-shaded fret numbers (<code>0..24</code>), mother-of-pearl inlays (frets <code>3, 5, 7, 9, 12, 15, 17, 19, 21, 24</code>), open-nut circles, and enharmonically spelled note badges (e.g., <code>E F Fb G Ab B C</code>).</p>
      <table class="tbl">
        <tr><th style="width:20%;">Control</th><th style="width:17%;">Hardware / Key</th><th style="width:63%;">Action Inside Guitar Atlas</th></tr>
        <tr><td><strong>C</strong> <em>(Tap)</em></td><td class="c1">Pad 1 C (<code>D</code>)</td><td>Cycles instrument neck &amp; tuning: <strong><code>6-STR</code></strong> (E2-A2-D3-G3-B3-E4) &rarr; <strong><code>8-STR</code></strong> (F#1-B1-E2-A2-D3-G3-B3-E4) &rarr; <strong><code>5-BASS</code></strong> (B0-E1-A1-D2-G2) &rarr; <strong><code>4-BASS</code></strong> (E1-A1-D2-G2).</td></tr>
        <tr><td><strong>D-Pad &larr;/&rarr; / &uarr;/&darr;</strong></td><td class="c1">Pad 1 D-Pad (<code>Arrows</code>)</td><td>Steps through all 60 scales (<code>&larr;/&rarr;</code>) or jumps &plusmn;7 scales / enters the 80-entry Modulation Playbook (<code>&uarr;/&darr;</code>) while redrawing the fretboard live.</td></tr>
        <tr><td><strong>Notes &amp; Bends</strong></td><td class="c1">X/Y/Z + Pad 2 + B/C</td><td>Plays live scale degrees with pitch bend (<code>B</code>) &amp; dive-bomb (<code>C</code>), flashing every matching fret &amp; piano key in real time.</td></tr>
        <tr><td><strong>Start</strong> / <strong>Exit</strong></td><td class="c1"><code>Enter</code> / <code>F+Enter</code></td><td><strong><code>Start</code></strong> runs the Scale Run Sequencer across the neck. To return to the Torus, open <code>Mode+Start</code> &rarr; <strong><code>INST</code></strong> &rarr; <strong><code>TORUS VIEW [L/R]</code></strong>.</td></tr>
      </table>
      <table class="tbl" style="margin-top:3px;">
        <tr><th style="width:24%;">Atlas Display Option (Page 3)</th><th style="width:76%;">Available Modes &amp; Practical Use</th></tr>
        <tr><td><strong><code>FRETBOARD</code> / <code>FRET COLOR</code></strong></td><td><code>FLAT</code> vs. <code>SCALLOPED</code> scalloped-fret woodgrain shading; <code>AUTO (WOOD)</code> (Rosewood flat / Ebony scalloped), <code>ROSEWOOD</code>, <code>EBONY</code>, or <code>SCALE TINT</code> (3-octave color-shaded neck).</td></tr>
        <tr><td><strong><code>PIANO KEYS</code> &amp; <code>FRET NUMS</code></strong></td><td><code>CLASSIC</code> (ivory/ebony), <code>CLEAR KEYS</code> (uniform light), or <code>ALL BLACK</code>; fret numbers support <code>OCTAVE SHADE</code> (3-tier brightness), <code>ALL WHITE</code>, <code>ALL GREY</code>, or <code>HIDDEN</code>.</td></tr>
        <tr><td><strong><code>NOTE MATCH</code> &amp; <code>SCALE DOTS</code></strong></td><td><code>ALL OCTAVES</code> lights every octave of a played note across all 24 frets; <code>EXACT PITCH</code> lights only the exact concert MIDI pitch. Toggle <code>SHOW SCALE</code> vs. <strong><code>BLIND</code></strong> (hides scale dots for sight/ear drills).</td></tr>
      </table>
    </div>

    <div class="card" style="margin-bottom:0;">
      <div class="card-hdr">2. 4-Operator YM2612 FM Synth Editor &amp; USR RAM Bank <span class="tag">OPEN: INST TAB &rarr; FM SYNTH ED [L/R]</span></div>
      <p style="margin:0 0 3px 0;">Real-time 4-operator FM patch programmer with visual <code>ALGO ROUTING</code> diagrams, global <code>ALG / FB / AMS / FMS</code> rotary knobs, an <code>OP1..OP4</code> parameter matrix, and neighbor patch preview strips (<code>-2 / -1</code> and <code>+1 / +2</code>).</p>
      <table class="tbl">
        <tr><th style="width:20%;">Workflow Step</th><th style="width:17%;">Hardware / Key</th><th style="width:63%;">Step-by-Step Procedure</th></tr>
        <tr><td><strong>Browse Mode (Row 0)</strong></td><td class="c1"><code>&uarr;/&darr;</code> (+<code>A</code>/<code>Mode</code>)</td><td>Scrolls instruments (&plusmn;1, +<code>A</code> = &plusmn;10, +<code>Mode</code> = &plusmn;100, +<code>A+Mode</code> = &plusmn;1,000) while syncing <code>[GTR]</code>/<code>[PNO]</code> so you can audition live.</td></tr>
        <tr><td><strong>Lock-In Edit Mode</strong></td><td class="c1"><strong>A</strong> (<code>A</code>) or <strong>&rarr;</strong></td><td>Locks into Rows 1&ndash;13. Use <code>&uarr;/&darr;</code> to select row and <code>&larr;/&rarr;</code> to select column (<code>ALG..FMS</code> or <code>OP1..OP4</code>). Hold <strong><code>A + &larr;/&rarr;</code></strong> to edit the dial (hold <code>Mode</code> for &plusmn;10 on <code>TL</code>). Press <strong><code>B</code></strong> (<code>S</code>) or over-scroll 2&times; past top/bottom to unlock.</td></tr>
        <tr><td><strong>Ghost USR Slots &amp; Copy</strong></td><td class="cb"><code>$FF0300..$FF1DFF</code></td><td>Editing any ROM preset auto-clones it into a writable <strong><code>USR 000..127</code></strong> Work RAM slot (non-destructive Copy-on-Edit). Use Row 12 <strong><code>COPY FROM [GTR]/[PNO]</code></strong> (<code>A + &larr;/&rarr;</code>) to import any patch or Row 13 <strong><code>USR BANK</code></strong> to toggle ROM/USR browsing.</td></tr>
        <tr><td><strong>Audition &amp; Exit</strong></td><td class="c1">Notes / <code>Mode+Start</code></td><td>Play notes on <code>X/Y/Z</code> + Pad 2 or press <strong><code>Start</code></strong> (<code>Enter</code>) to run the active scale at any time. Press <strong><code>Mode + Start</code></strong> (<code>F + Enter</code>) to exit with your <code>USR</code> patch active.</td></tr>
      </table>
      <table class="tbl" style="margin-top:3px;">
        <tr><th style="width:15%;">Parameter</th><th style="width:13%;">Range</th><th style="width:72%;">YM2612 Synthesis Function &amp; Sound-Design Tips</th></tr>
        <tr><td><strong><code>ALG</code> / <code>FB</code></strong></td><td><code>0..7</code> / <code>0..7</code></td><td><strong>Algorithm:</strong> Carrier/modulator routing (see below). <strong>Feedback:</strong> Self-modulation on Op1 (<code>0</code> = pure sine, <code>5..7</code> = rich sawtooth/brass grit).</td></tr>
        <tr><td><strong><code>AMS</code> / <code>FMS</code></strong></td><td><code>0..3</code> / <code>0..7</code></td><td><strong>LFO Sensitivity:</strong> Hardware YM2612 LFO amplitude (tremolo) and frequency (vibrato) depth when <code>LFO VIBRATO</code> or <code>Mode</code> whammy is active.</td></tr>
        <tr><td><strong><code>MUL</code> / <code>DT</code></strong></td><td><code>0..15</code> / <code>-3..+3</code></td><td><strong>Multiplier:</strong> Harmonic frequency ratio (<code>0</code> = 0.5&times; sub-octave, <code>1..15</code> = 1&times;..15&times;). <strong>Detune:</strong> Fine pitch offset (<code>-3..+3</code>) for chorus/thickness.</td></tr>
        <tr><td><strong><code>TL</code> / <code>RS</code></strong></td><td><code>0..127</code> / <code>0..3</code></td><td><strong>Total Level:</strong> Attenuation (<code>0</code> = loudest, <code>127</code> = silent; volume on Carriers, brightness/harmonic bite on Modulators). <strong>Rate Scale:</strong> Faster envelopes on high notes.</td></tr>
        <tr><td><strong><code>AR/D1R/D2R</code></strong></td><td><code>0..31</code> / <code>0..15</code></td><td><strong>Envelope Rates:</strong> <code>AR</code> = Attack speed (<code>31</code> = instant pluck); <code>D1R</code> = Decay to Sustain Level; <code>D2R</code> = Secondary sustain decay (<code>0</code> = organ hold).</td></tr>
        <tr><td><strong><code>SL/RR/AM</code></strong></td><td><code>0..15</code> / <code>0..1</code></td><td><strong><code>SL</code>:</strong> Sustain Level threshold (<code>0</code> = full, <code>15</code> = silent); <strong><code>RR</code>:</strong> Release speed after note-off; <strong><code>AM</code>:</strong> Enables hardware LFO tremolo on that operator.</td></tr>
      </table>
      {svg_img(make_fm_algos_svg())}
    </div>
    """

    pb = f"""
    <div class="pb"></div>
    <table class="hdr"><tr>
      <td><div class="title">WAV SYNTH EDITOR, SCALE DETECTOR &amp; LINUX MIDI STUDIO</div>
      <div class="sub">1,024-Sample Z80 Oscilloscope &bull; 128-MIDI Scale Detector &bull; start_dual_genesis_studio.py, vkeybd &amp; aconnectgui</div></td>
      <td style="text-align:right;"><span class="badge">WORKSTATION EDITORS B</span></td>
    </tr></table>

    <div class="card">
      <div class="card-hdr">3. 1,024-Sample WAV Synth Oscilloscope Editor <span class="tag">OPEN: INST TAB &rarr; WAV SYNTH ED [L/R]</span></div>
      <p style="margin:0 0 3px 0;">Sculpts the Z80 DAC wavetable buffer live on a <strong>304&times;120 oscilloscope canvas</strong> (<code>X: 0..303</code> &rarr; <code>1,024 samples</code>, <code>Y: 2..253</code>, <code>128 = 0.0 center</code>) flanked by rolling wave thumbnails (<code>-5..-1</code> / <code>+1..+5</code>). Clones into <strong><code>USR WAV 00..30</code></strong> (<code>$FF2000</code>) on first edit and streams straight to Z80 SRAM (<code>$A00B00</code>). Press <strong><code>A</code></strong>/<strong><code>&rarr;</code></strong> to lock in and <strong><code>&uarr;/&darr;</code></strong> to switch Rows 1&ndash;4:</p>
      <table class="tbl">
        <tr><th style="width:21%;">Row / Mode</th><th style="width:19%;">Hardware / Key</th><th style="width:60%;">Exact Tools, Shapers &amp; DSP Operations</th></tr>
        <tr><td><strong>Row 1: Draw &amp; Line</strong></td><td class="c1"><code>A+&uarr;/&darr;/&larr;/&rarr;</code>, <code>Mode+A</code></td><td><strong><code>&larr;/&rarr;</code>:</strong> Move X cursor (hold <code>Mode</code> for &plusmn;8px column jump). <strong><code>A+&uarr;/&darr;</code>:</strong> Freehand pen (&plusmn;8); <strong><code>A+&larr;/&rarr;</code>:</strong> Continuous sweep; <strong><code>Mode+A+&uarr;/&darr;</code>:</strong> 5-col wide cosine brush; <strong><code>Mode+A</code> (x2):</strong> 2-point vector line (<code>L:XXX</code> anchor &rarr; connect).</td></tr>
        <tr><td><strong>Row 2: 10 Shapers</strong></td><td class="c1"><code>&larr;/&rarr;</code> + <strong><code>A+&larr;/&rarr;</code></strong></td><td>Blends &plusmn;25% (<code>A+&rarr;</code> add, <code>A+&larr;</code> carve) of 10 harmonic shapes: <em>Sine Wave, Saw Wave, Rev Saw, Square 50%, Pulse 25%, Triangle, Sub Octave, 5th Harmonic, Organ Draw, LFSR Noise</em>.</td></tr>
        <tr><td><strong>Row 3: 17 DSP Ops</strong></td><td class="c1"><code>&larr;/&rarr;</code> + <strong><code>A+&larr;/&rarr;</code></strong></td><td><em>Smooth 3-Tap, Phase Invert, Normalize, Half-Fold, Octave Up, Bitcrush 4B, Shift Phase (&plusmn;32), <strong>Undo Last Op (2-deep)</strong>, Mirror/Sym, Clip/Drive, Time Reverse, Sub-Octave, DC Center, Ring Mod 2X, <strong>Morph &plusmn;1, Morph &plusmn;2, Morph &plusmn;3</strong></em>.</td></tr>
        <tr><td><strong>Row 4: 10 Generators</strong></td><td class="c1"><code>&larr;/&rarr;</code> + <strong><code>A+&larr;/&rarr;</code></strong></td><td>Replaces buffer with 100% clean templates: <em>Clean Sine, Analog Saw, Reverse Saw, Square 50%, Pulse 25%, Pulse 12.5%, Triangle, Organ Draw, LFSR Noise, Silence 0.0</em>.</td></tr>
      </table>
      <div class="callout"><strong>Built-In CC0 Wavetables (<code>WAV 00..16</code>):</strong> <code>00</code> Fairlight Choir &bull; <code>01</code> PPG Bell Wave &bull; <code>02</code> Super Saw Stack &bull; <code>03</code> Vox Formant Aah &bull; <code>04</code> Analog PWM Lead &bull; <code>05</code> Orchestra Hit &bull; <code>06</code> FM Metallic Clav &bull; <code>07</code> Sub Octave Sine &bull; <code>08</code> Detuned SuperSaw &bull; <code>09</code> Chorus Pulse PWM &bull; <code>10</code> Crystal Bell Tine &bull; <code>11</code> Additive Organ &bull; <code>12</code> Ensemble Choir II &bull; <code>13</code> Resonant Filter &bull; <code>14</code> Sub Octave Stack &bull; <code>15</code> Analog Brass II &bull; <code>16</code> Chorus PWM Lead.</div>
    </div>

    <div class="card">
      <div class="card-hdr">4. Live Riff &amp; Chord Scale Detector <span class="tag">OPEN: PAGE 2 &rarr; [SCALE DETECT] [L/R]</span></div>
      <p style="margin:0 0 3px 0;">Captures live notes from <strong>MIDI IN</strong>, <strong><code>start_dual_genesis_studio.py</code></strong>, or <strong>Pad 1 / Pad 2</strong> onto a <strong>4-wall 128-MIDI inward-facing pinwheel piano</strong>, naming the exact chord and ranking the top 4 matching scales (<code>#1 FIT</code> through <code>#4</code>).</p>
      <table class="tbl">
        <tr><th style="width:21%;">Control</th><th style="width:19%;">Hardware / Key</th><th style="width:60%;">Action</th></tr>
        <tr><td><strong><code>[AUTO]</code> / <code>[LOCK]</code> &amp; Clear</strong></td><td class="c1"><strong>A</strong> (<code>A</code>) / <strong>C</strong> (<code>D</code>)</td><td><strong><code>A</code>:</strong> Toggle <code>[AUTO]</code> (live re-morphs border &amp; scale) vs. <code>[LOCK]</code> (freeze scale while still updating chord/ranks). <strong><code>C</code> (<code>C:CLR</code>):</strong> MIDI panic + clear 8-note sliding ring.</td></tr>
        <tr><td><strong>Exit to Main Torus</strong></td><td class="c1"><code>Mode+Start</code> &rarr; Page 2</td><td>Open Settings (<code>F+Enter</code>) &rarr; <strong><code>PAGE 2</code></strong> &rarr; highlight <strong><code>EXIT DETECT</code></strong> and press <code>&larr;/&rarr;</code> to return to the Torus with <code>#1 FIT</code> loaded.</td></tr>
      </table>
      {svg_img(make_pinwheel_svg())}
    </div>

    <div class="card" style="margin-bottom:0;">
      <div class="card-hdr">5. Linux MIDI Studio &amp; Dual-Genesis Linking <span class="tag">start_dual_genesis_studio.py + vkeybd + aconnectgui</span></div>
      <div class="sonic-box" style="margin-bottom:4px;">
        <strong>Architecture:</strong> <code>start_dual_genesis_studio.py</code> launches Dual-Genesis (11-voice polyphony) or Solo BlastEm instances on Linux, bridges their 64-byte Work RAM TX/RX FIFOs via <code>/proc/&lt;pid&gt;/mem</code> at 2 ms polling, and injects live ALSA MIDI (<code>aseqdump</code>) straight into <code>RAM_MIDI_FIFO</code>.
      </div>
      <table class="tbl">
        <tr><th style="width:32%;">Command / Tool</th><th style="width:68%;">Setup &amp; Usage</th></tr>
        <tr><td><code>python3 start_dual_genesis_studio.py</code></td><td>Launches <strong>Slave</strong> (bottom-right) + <strong>Master</strong> (top-left) BlastEm windows (<code>MASTER (TX)</code> + <code>SLAVE (RX)</code>: Voices 1&ndash;5 on Master, 6&ndash;11 on Slave).</td></tr>
        <tr><td><code>--unison</code> / <code>--solo</code> / <code>--link-src all</code></td><td><strong><code>--unison</code>:</strong> Mirrors all notes to both consoles for massive stereo stacks. <strong><code>--solo</code>:</strong> Single BlastEm window with live ALSA MIDI. <strong><code>--link-src all</code>:</strong> Overflows both MIDI and Pad 1/2 notes to Slave.</td></tr>
        <tr><td><strong>USB MIDI Keyboards &amp; MIDI Guitars</strong></td><td>Plug in any USB-MIDI keyboard, synth (e.g., Roland Boutique JX-03), or <strong>MIDI Guitar</strong> (Roland GK / Fishman / JamOrigin)—auto-wired via <code>aconnect -l</code>. On ROM <strong>PAGE 2</strong>, use <strong><code>MIDI CHAN: ALL (OMNI)</code></strong> for poly play or <strong><code>MIDI MODE: GM MULTI</code></strong> so guitar strings 1&ndash;6 (MIDI Ch 1&ndash;6) each get independent FM voices &amp; pitch bends.</td></tr>
        <tr><td><strong><code>vkeybd</code> &amp; <code>aconnectgui</code></strong></td><td>Run <strong><code>vkeybd &amp;</code></strong> for an on-screen QWERTY/mouse MIDI piano, and <strong><code>aconnectgui &amp;</code></strong> to visually drag patch cables from <code>Virtual Keyboard</code>, your MIDI guitar, or a DAW into the <code>aseqdump</code> client port. <em>(For real console DE-9 adapters, Team Player multitap, &amp; 3-wire crossover cables, see the Hardware MIDI Build Guide.)</em></td></tr>
      </table>
    </div>
    """

    return pa + pb


def main():
    parser = argparse.ArgumentParser(description="Generate Workstation Editors & Linux Studio Pages PDF")
    parser.add_argument("-o", "--output", default="editors_12_tone_torus_rom.pdf", help="Output PDF path")
    args = parser.parse_args()

    html = (
        f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS_EDITORS}</style></head>'
        f'<body>{build_editors_pages()}</body></html>'
    )
    weasyprint.HTML(string=html).write_pdf(args.output)
    print(f"Generated {args.output}")


if __name__ == "__main__":
    main()
