#!/usr/bin/env python3
"""
12-Tone Torus & M68K Synth Workstation (v429)
Workstation Editors, Scale Detector & Linux MIDI Studio Pages Generator
Supports --lang (en, ja)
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


TEXT = {
    "en": {
        "fm_svg_title": "YM2612 ALGORITHM ROUTING REFERENCE ([Brackets] = Audio Output Carriers; Unbracketed = Modulators)",
        "algos": [
            ("ALG 0", "1->2->3->[4]", "Serial FM (Brass/Lead)"),
            ("ALG 1", "(1+2)->3->[4]", "Dual Mod (Synth/Bass)"),
            ("ALG 2", "(1+(2->3))->[4]", "Root+Serial (Pluck)"),
            ("ALG 3", "((1->2)+3)->[4]", "Branch+Mod (Bell/EP)"),
            ("ALG 4", "(1->[2])+(3->[4])", "2-Carrier (Dual Voice)"),
            ("ALG 5", "1->([2]+[3]+[4])", "3-Carrier (Strings/Pad)"),
            ("ALG 6", "(1->[2])+[3]+[4]", "1Mod+2Sine (Organ)"),
            ("ALG 7", "[1]+[2]+[3]+[4]", "4-Op Additive (Organ)"),
        ],
        "pw_svg_title": "4-WALL 128-MIDI PINWHEEL PIANO GEOMETRY &amp; REAL-TIME SCORING PIPELINE",
        "pw_top": "TOP WALL: MIDI 43..103 (G2..G7)",
        "pw_bot": "BOTTOM WALL: MIDI 127..91 (INVERTED)",
        "pw_box1_t": "8-ATTACK SLIDING RING + 8.0s IDLE RESET",
        "pw_box1_l1": "Tracks last 8 attacked notes + lowest bass anchor;",
        "pw_box1_l2": "auto-clears after 8.0s silence or C:CLR press",
        "pw_box2_t": "O(1) 4,096-ENTRY DetScaleLUT SCORING",
        "pw_box2_l1": "Instant top-4 ranking across 60 scales &#215; 12 roots",
        "pw_box2_l2": "(+32 hit, &#8722;12 unused, &#8722;48 miss + bass/5th bonus)",
        "pw_box3_t": "BUILT-IN 20-CHORD QUALITY RECOGNIZER (DetChordTable)",
        "pa_title": "BUILT-IN WORKSTATION EDITORS &amp; ANALYTICAL VIEWS",
        "pa_sub": "Vertical 24-Fret Guitar &amp; Piano Atlas &bull; 4-Op YM2612 FM Synth Editor, Operator Matrix &amp; USR RAM Bank",
        "pa_badge": "WORKSTATION EDITORS A",
        "c1_hdr": "1. Vertical 24-Fret Guitar &amp; Piano Atlas",
        "c1_tag": "OPEN: INST TAB &rarr; GUITAR ATLAS [L/R]",
        "c1_intro": "Projects the active scale or Playbook stage onto a <strong>2-octave overlapping piano roll</strong> (top, Rows 1&ndash;2) and a <strong>vertical 24-fret neck</strong> (Rows 3&ndash;27) with 3-tier octave-shaded fret numbers (<code>0..24</code>), mother-of-pearl inlays (frets <code>3, 5, 7, 9, 12, 15, 17, 19, 21, 24</code>), open-nut circles, and enharmonically spelled note badges (e.g., <code>E F Fb G Ab B C</code>).",
        "c1_th1": ["Control", "Hardware / Key", "Action Inside Guitar Atlas"],
        "c1_rows1": [
            ("<strong>C</strong> <em>(Tap)</em>", "Pad 1 C (<code>D</code>)", "Cycles instrument neck &amp; tuning: <strong><code>6-STR</code></strong> (E2-A2-D3-G3-B3-E4) &rarr; <strong><code>8-STR</code></strong> (F#1-B1-E2-A2-D3-G3-B3-E4) &rarr; <strong><code>5-BASS</code></strong> (B0-E1-A1-D2-G2) &rarr; <strong><code>4-BASS</code></strong> (E1-A1-D2-G2)."),
            ("<strong>D-Pad &larr;/&rarr; / &uarr;/&darr;</strong>", "Pad 1 D-Pad (<code>Arrows</code>)", "Steps through all 60 scales (<code>&larr;/&rarr;</code>) or jumps &plusmn;7 scales / enters the 80-entry Modulation Playbook (<code>&uarr;/&darr;</code>) while redrawing the fretboard live."),
            ("<strong>Notes &amp; Bends</strong>", "X/Y/Z + Pad 2 + B/C", "Plays live scale degrees with pitch bend (<code>B</code>) &amp; dive-bomb (<code>C</code>), flashing every matching fret &amp; piano key in real time."),
            ("<strong>Start</strong> / <strong>Exit</strong>", "<code>Enter</code> / <code>F+Enter</code>", "<strong><code>Start</code></strong> runs the Scale Run Sequencer across the neck. To return to the Torus, open <code>Mode+Start</code> &rarr; <strong><code>INST</code></strong> &rarr; <strong><code>TORUS VIEW [L/R]</code></strong>."),
        ],
        "c1_th2": ["Atlas Display Option (Page 3)", "Available Modes &amp; Practical Use"],
        "c1_rows2": [
            ("<strong><code>FRETBOARD</code> / <code>FRET COLOR</code></strong>", "<code>FLAT</code> vs. <code>SCALLOPED</code> scalloped-fret woodgrain shading; <code>AUTO (WOOD)</code> (Rosewood flat / Ebony scalloped), <code>ROSEWOOD</code>, <code>EBONY</code>, or <code>SCALE TINT</code> (3-octave color-shaded neck)."),
            ("<strong><code>PIANO KEYS</code> &amp; <code>FRET NUMS</code></strong>", "<code>CLASSIC</code> (ivory/ebony), <code>CLEAR KEYS</code> (uniform light), or <code>ALL BLACK</code>; fret numbers support <code>OCTAVE SHADE</code> (3-tier brightness), <code>ALL WHITE</code>, <code>ALL GREY</code>, or <code>HIDDEN</code>."),
            ("<strong><code>NOTE MATCH</code> &amp; <code>SCALE DOTS</code></strong>", "<code>ALL OCTAVES</code> lights every octave of a played note across all 24 frets; <code>EXACT PITCH</code> lights only the exact concert MIDI pitch. Toggle <code>SHOW SCALE</code> vs. <strong><code>BLIND</code></strong> (hides scale dots for sight/ear drills)."),
        ],
        "c2_hdr": "2. 4-Operator YM2612 FM Synth Editor &amp; USR RAM Bank",
        "c2_tag": "OPEN: INST TAB &rarr; FM SYNTH ED [L/R]",
        "c2_intro": "Real-time 4-operator FM patch programmer with visual <code>ALGO ROUTING</code> diagrams, global <code>ALG / FB / AMS / FMS</code> rotary knobs, an <code>OP1..OP4</code> parameter matrix, and neighbor patch preview strips (<code>-2 / -1</code> and <code>+1 / +2</code>).",
        "c2_th1": ["Workflow Step", "Hardware / Key", "Step-by-Step Procedure"],
        "c2_rows1": [
            ("<strong>Browse Mode (Row 0)</strong>", "<code>&uarr;/&darr;</code> (+<code>A</code>/<code>Mode</code>)", "Scrolls instruments (&plusmn;1, +<code>A</code> = &plusmn;10, +<code>Mode</code> = &plusmn;100, +<code>A+Mode</code> = &plusmn;1,000) while syncing <code>[GTR]</code>/<code>[PNO]</code> so you can audition live.", "c1"),
            ("<strong>Lock-In Edit Mode</strong>", "<strong>A</strong> (<code>A</code>) or <strong>&rarr;</strong>", "Locks into Rows 1&ndash;13. Use <code>&uarr;/&darr;</code> to select row and <code>&larr;/&rarr;</code> to select column (<code>ALG..FMS</code> or <code>OP1..OP4</code>). Hold <strong><code>A + &larr;/&rarr;</code></strong> to edit the dial (hold <code>Mode</code> for &plusmn;10 on <code>TL</code>). Press <strong><code>B</code></strong> (<code>S</code>) or over-scroll 2&times; past top/bottom to unlock.", "c1"),
            ("<strong>Ghost USR Slots &amp; Copy</strong>", "<code>$FF0300..$FF1DFF</code>", "Editing any ROM preset auto-clones it into a writable <strong><code>USR 000..127</code></strong> Work RAM slot (non-destructive Copy-on-Edit). Use Row 12 <strong><code>COPY FROM [GTR]/[PNO]</code></strong> (<code>A + &larr;/&rarr;</code>) to import any patch or Row 13 <strong><code>USR BANK</code></strong> to toggle ROM/USR browsing.", "cb"),
            ("<strong>Audition &amp; Exit</strong>", "Notes / <code>Mode+Start</code>", "Play notes on <code>X/Y/Z</code> + Pad 2 or press <strong><code>Start</code></strong> (<code>Enter</code>) to run the active scale at any time. Press <strong><code>Mode + Start</code></strong> (<code>F + Enter</code>) to exit with your <code>USR</code> patch active.", "c1"),
        ],
        "c2_th2": ["Parameter", "Range", "YM2612 Synthesis Function &amp; Sound-Design Tips"],
        "c2_rows2": [
            ("<strong><code>ALG</code> / <code>FB</code></strong>", "<code>0..7</code> / <code>0..7</code>", "<strong>Algorithm:</strong> Carrier/modulator routing (see below). <strong>Feedback:</strong> Self-modulation on Op1 (<code>0</code> = pure sine, <code>5..7</code> = rich sawtooth/brass grit)."),
            ("<strong><code>AMS</code> / <code>FMS</code></strong>", "<code>0..3</code> / <code>0..7</code>", "<strong>LFO Sensitivity:</strong> Hardware YM2612 LFO amplitude (tremolo) and frequency (vibrato) depth when <code>LFO VIBRATO</code> or <code>Mode</code> whammy is active."),
            ("<strong><code>MUL</code> / <code>DT</code></strong>", "<code>0..15</code> / <code>-3..+3</code>", "<strong>Multiplier:</strong> Harmonic frequency ratio (<code>0</code> = 0.5&times; sub-octave, <code>1..15</code> = 1&times;..15&times;). <strong>Detune:</strong> Fine pitch offset (<code>-3..+3</code>) for chorus/thickness."),
            ("<strong><code>TL</code> / <code>RS</code></strong>", "<code>0..127</code> / <code>0..3</code>", "<strong>Total Level:</strong> Attenuation (<code>0</code> = loudest, <code>127</code> = silent; volume on Carriers, brightness/harmonic bite on Modulators). <strong>Rate Scale:</strong> Faster envelopes on high notes."),
            ("<strong><code>AR/D1R/D2R</code></strong>", "<code>0..31</code> / <code>0..15</code>", "<strong>Envelope Rates:</strong> <code>AR</code> = Attack speed (<code>31</code> = instant pluck); <code>D1R</code> = Decay to Sustain Level; <code>D2R</code> = Secondary sustain decay (<code>0</code> = organ hold)."),
            ("<strong><code>SL/RR/AM</code></strong>", "<code>0..15</code> / <code>0..1</code>", "<strong><code>SL</code>:</strong> Sustain Level threshold (<code>0</code> = full, <code>15</code> = silent); <strong><code>RR</code>:</strong> Release speed after note-off; <strong><code>AM</code>:</strong> Enables hardware LFO tremolo on that operator."),
        ],
        "pb_title": "WAV SYNTH EDITOR, SCALE DETECTOR &amp; LINUX MIDI STUDIO",
        "pb_sub": "1,024-Sample Z80 Oscilloscope &bull; 128-MIDI Scale Detector &bull; start_dual_genesis_studio.py, vkeybd &amp; aconnectgui",
        "pb_badge": "WORKSTATION EDITORS B",
        "c3_hdr": "3. 1,024-Sample WAV Synth Oscilloscope Editor",
        "c3_tag": "OPEN: INST TAB &rarr; WAV SYNTH ED [L/R]",
        "c3_intro": "Sculpts the Z80 DAC wavetable buffer live on a <strong>304&times;120 oscilloscope canvas</strong> (<code>X: 0..303</code> &rarr; <code>1,024 samples</code>, <code>Y: 2..253</code>, <code>128 = 0.0 center</code>) flanked by rolling wave thumbnails (<code>-5..-1</code> / <code>+1..+5</code>). Clones into <strong><code>USR WAV 00..30</code></strong> (<code>$FF2000</code>) on first edit and streams straight to Z80 SRAM (<code>$A00B00</code>). Press <strong><code>A</code></strong>/<strong><code>&rarr;</code></strong> to lock in and <strong><code>&uarr;/&darr;</code></strong> to switch Rows 1&ndash;4:",
        "c3_th": ["Row / Mode", "Hardware / Key", "Exact Tools, Shapers &amp; DSP Operations"],
        "c3_rows": [
            ("<strong>Row 1: Draw &amp; Line</strong>", "<code>A+&uarr;/&darr;/&larr;/&rarr;</code>, <code>Mode+A</code>", "<strong><code>&larr;/&rarr;</code>:</strong> Move X cursor (hold <code>Mode</code> for &plusmn;8px column jump). <strong><code>A+&uarr;/&darr;</code>:</strong> Freehand pen (&plusmn;8); <strong><code>A+&larr;/&rarr;</code>:</strong> Continuous sweep; <strong><code>Mode+A+&uarr;/&darr;</code>:</strong> 5-col wide cosine brush; <strong><code>Mode+A</code> (x2):</strong> 2-point vector line (<code>L:XXX</code> anchor &rarr; connect)."),
            ("<strong>Row 2: 10 Shapers</strong>", "<code>&larr;/&rarr;</code> + <strong><code>A+&larr;/&rarr;</code></strong>", "Blends &plusmn;25% (<code>A+&rarr;</code> add, <code>A+&larr;</code> carve) of 10 harmonic shapes: <em>Sine Wave, Saw Wave, Rev Saw, Square 50%, Pulse 25%, Triangle, Sub Octave, 5th Harmonic, Organ Draw, LFSR Noise</em>."),
            ("<strong>Row 3: 17 DSP Ops</strong>", "<code>&larr;/&rarr;</code> + <strong><code>A+&larr;/&rarr;</code></strong>", "<em>Smooth 3-Tap, Phase Invert, Normalize, Half-Fold, Octave Up, Bitcrush 4B, Shift Phase (&plusmn;32), <strong>Undo Last Op (2-deep)</strong>, Mirror/Sym, Clip/Drive, Time Reverse, Sub-Octave, DC Center, Ring Mod 2X, <strong>Morph &plusmn;1, Morph &plusmn;2, Morph &plusmn;3</strong></em>."),
            ("<strong>Row 4: 10 Generators</strong>", "<code>&larr;/&rarr;</code> + <strong><code>A+&larr;/&rarr;</code></strong>", "Replaces buffer with 100% clean templates: <em>Clean Sine, Analog Saw, Reverse Saw, Square 50%, Pulse 25%, Pulse 12.5%, Triangle, Organ Draw, LFSR Noise, Silence 0.0</em>."),
        ],
        "c3_callout": "<strong>Built-In CC0 Wavetables (<code>WAV 00..16</code>):</strong> <code>00</code> Fairlight Choir &bull; <code>01</code> PPG Bell Wave &bull; <code>02</code> Super Saw Stack &bull; <code>03</code> Vox Formant Aah &bull; <code>04</code> Analog PWM Lead &bull; <code>05</code> Orchestra Hit &bull; <code>06</code> FM Metallic Clav &bull; <code>07</code> Sub Octave Sine &bull; <code>08</code> Detuned SuperSaw &bull; <code>09</code> Chorus Pulse PWM &bull; <code>10</code> Crystal Bell Tine &bull; <code>11</code> Additive Organ &bull; <code>12</code> Ensemble Choir II &bull; <code>13</code> Resonant Filter &bull; <code>14</code> Sub Octave Stack &bull; <code>15</code> Analog Brass II &bull; <code>16</code> Chorus PWM Lead.",
        "c4_hdr": "4. Live Riff &amp; Chord Scale Detector",
        "c4_tag": "OPEN: PAGE 2 &rarr; [SCALE DETECT] [L/R]",
        "c4_intro": "Captures live notes from <strong>MIDI IN</strong>, <strong><code>start_dual_genesis_studio.py</code></strong>, or <strong>Pad 1 / Pad 2</strong> onto a <strong>4-wall 128-MIDI inward-facing pinwheel piano</strong>, naming the exact chord and ranking the top 4 matching scales (<code>#1 FIT</code> through <code>#4</code>).",
        "c4_th": ["Control", "Hardware / Key", "Action"],
        "c4_rows": [
            ("<strong><code>[AUTO]</code> / <code>[LOCK]</code> &amp; Clear</strong>", "<strong>A</strong> (<code>A</code>) / <strong>C</strong> (<code>D</code>)", "<strong><code>A</code>:</strong> Toggle <code>[AUTO]</code> (live re-morphs border &amp; scale) vs. <code>[LOCK]</code> (freeze scale while still updating chord/ranks). <strong><code>C</code> (<code>C:CLR</code>):</strong> MIDI panic + clear 8-note sliding ring."),
            ("<strong>Exit to Main Torus</strong>", "<code>Mode+Start</code> &rarr; Page 2", "Open Settings (<code>F+Enter</code>) &rarr; <strong><code>PAGE 2</code></strong> &rarr; highlight <strong><code>EXIT DETECT</code></strong> and press <code>&larr;/&rarr;</code> to return to the Torus with <code>#1 FIT</code> loaded."),
        ],
        "c5_hdr": "5. Linux MIDI Studio &amp; Dual-Genesis Linking",
        "c5_tag": "start_dual_genesis_studio.py + vkeybd + aconnectgui",
        "c5_sonic": "<strong>Architecture:</strong> <code>start_dual_genesis_studio.py</code> launches Dual-Genesis (11-voice polyphony) or Solo BlastEm instances on Linux, bridges their 64-byte Work RAM TX/RX FIFOs via <code>/proc/&lt;pid&gt;/mem</code> at 2 ms polling, and injects live ALSA MIDI (<code>aseqdump</code>) straight into <code>RAM_MIDI_FIFO</code>.",
        "c5_th": ["Command / Tool", "Setup &amp; Usage"],
        "c5_rows": [
            ("<code>python3 start_dual_genesis_studio.py</code>", "Launches <strong>Slave</strong> (bottom-right) + <strong>Master</strong> (top-left) BlastEm windows (<code>MASTER (TX)</code> + <code>SLAVE (RX)</code>: Voices 1&ndash;5 on Master, 6&ndash;11 on Slave)."),
            ("<code>--unison</code> / <code>--solo</code> / <code>--link-src all</code>", "<strong><code>--unison</code>:</strong> Mirrors all notes to both consoles for massive stereo stacks. <strong><code>--solo</code>:</strong> Single BlastEm window with live ALSA MIDI. <strong><code>--link-src all</code>:</strong> Overflows both MIDI and Pad 1/2 notes to Slave."),
            ("<strong>USB MIDI Keyboards &amp; MIDI Guitars</strong>", "Plug in any USB-MIDI keyboard, synth (e.g., Roland Boutique JX-03), or <strong>MIDI Guitar</strong> (Roland GK / Fishman / JamOrigin)—auto-wired via <code>aconnect -l</code>. On ROM <strong>PAGE 2</strong>, use <strong><code>MIDI CHAN: ALL (OMNI)</code></strong> for poly play or <strong><code>MIDI MODE: GM MULTI</code></strong> so guitar strings 1&ndash;6 (MIDI Ch 1&ndash;6) each get independent FM voices &amp; pitch bends."),
            ("<strong><code>vkeybd</code> &amp; <code>aconnectgui</code></strong>", "Run <strong><code>vkeybd &amp;</code></strong> for an on-screen QWERTY/mouse MIDI piano, and <strong><code>aconnectgui &amp;</code></strong> to visually drag patch cables from <code>Virtual Keyboard</code>, your MIDI guitar, or a DAW into the <code>aseqdump</code> client port. <em>(For real console DE-9 adapters, Team Player multitap, &amp; 3-wire crossover cables, see the Hardware MIDI Build Guide.)</em>"),
        ],
    },
    "sumerian_uria": {
        "fm_svg_title": 'LA₂-A YM2612 ([giš-hur ša₃-ba] = gu₃-de₂ du-a / bar-bi = kur₂-ru)',
        "algos": [
            ("ALG 0", "1->2->3->[4]", 'Gu-si-sa₂ FM (si-am / en₃-du)'),
            ("ALG 1", "(1+2)->3->[4]", 'Tab-ba kur₂-ru (gu₃-bur₃)'),
            ("ALG 2", "(1+(2->3))->[4]", 'Da-bi + gu-si-sa₂ (ra-ra balag)'),
            ("ALG 3", "((1->2)+3)->[4]", 'Bar-ra kur₂-ru (šen-zabar / kak-gal)'),
            ("ALG 4", "(1->[2])+(3->[4])", 'Min-a-bi du-a (tab gu₃-de₂)'),
            ("ALG 5", "1->([2]+[3]+[4])", 'Eš₅-am₃ du-a (sa-balag)'),
            ("ALG 6", "(1->[2])+[3]+[4]", '1 kur₂-ru + 2 sikil (gi-gid₂)'),
            ("ALG 7", "[1]+[2]+[3]+[4]", '4 dah-a gu₃-de₂ (gi-gid₂)'),
        ],
        "pw_svg_title": 'Niĝin₂ 4-zag 128-MIDI u₃ Nam-tar balag a₂-bi-a',
        "pw_top": 'Kak-gal an-na: MIDI 43..103 (G2..G7)',
        "pw_bot": 'Kak-gal ki-ta: MIDI 127..91 (bal-a)',
        "pw_box1_t": 'Niĝin₂ 8 ra-ra egir-ra + sikil 8.0 sek.-ta',
        "pw_box1_l1": '8 gu₃-de₂ egir-ra u₃ gu₃-bur₃ sig-bi i₃-uru₃-e;',
        "pw_box1_l2": '8.0 sek. niĝ₂-me-gar u₃-lu C:CLR-ta ba-ra-an-sikil',
        "pw_box2_t": 'Šid ul₄-la O(1) 4,096 dub-zu DetScaleLUT-ta',
        "pw_box2_l1": 'Du₃-a-bi 60 balag &#215; 12 sag-bi 4 an-na i₃-pad₃-de₃',
        "pw_box2_l2": '(sa₂-a +32, sud-a &#8722;12, kur₂ &#8722;48 + sag/5-kam-ma)',
        "pw_box3_t": 'Nam-tar ša₃-ba 20 tab-gu₃ (DetChordTable)',
        "pa_title": '𒋛𒈬𒄖᛬𒌓𒊑𒀀 • E₂-SIMUG ŠA₃-BA NAR-RA U₃ NAM-TAR BALAG',
        "pa_sub": 'Giš-hur 24-kak balag u₃ kak-gal &bull; E₂-simug 4-op YM2612 FM u₃ geyma USR RAM',
        "pa_badge": 'E₂-SIMUG NAR-RA A',
        "c1_hdr": '1. 𒁀𒆷𒄖᛬𒌓𒊑𒀀 • Giš-hur 24-kak balag u₃ kak-gal gub-ba',
        "c1_tag": 'Gu₃-de₂: dub INST &rarr; GUITAR ATLAS [L/R]',
        "c1_intro": 'Balag ud-da u₃-lu šu dub-zu an-na <strong>kak-gal 2-oktávu</strong> (gu 1–2) u₃ <strong>gu₂-balag 24-kak gub-ba</strong> (gu 3–27)-a i₃-hur-e. 3-šu gun₃ šid kak-ka (<code>0..24</code>), na₄-za-gin₃ gub-bu (<code>3, 5, 7, 9, 12, 15, 17, 19, 21, 24</code>), niĝin₂ sa šu bar-ra u₃ mu gu₃-de₂ sa₂-a (t.d. <code>E F Fb G Ab B C</code>) i₃-tuku.',
        "c1_th1": ['A₂-bi', 'Kak / Mu-sar', 'A-na-am₃ ša₃ giš-hur balag-ga-ka i₃-ak-e'],
        "c1_rows1": [
            ('<strong>C</strong> <em>(tur-ra)</em>', "Pad 1 C (<code>D</code>)", 'Šid sa u₃ gar-ra gu₂-balag-ga i₃-kur₂-re: <strong><code>6-STR</code></strong> (E2-A2-D3-G3-B3-E4) &rarr; <strong><code>8-STR</code></strong> (F#1-B1-E2-A2-D3-G3-B3-E4) &rarr; <strong><code>5-BASS</code></strong> (B0-E1-A1-D2-G2) &rarr; <strong><code>4-BASS</code></strong> (E1-A1-D2-G2).'),
            ('<strong>Ti &larr;/&rarr; / &uarr;/&darr;</strong>', 'Bar Pad 1 (<code>Ti</code>)', 'Du₃-a-bi 60 balag gu-si-sa₂-ta i₃-bal-e (<code>&larr;/&rarr;</code>), u₃-lu &plusmn;7 balag i₃-gun₅ u₃ 80 dub-zu kur₂-ru-še₃ i₃-ku₄-ku₄ (<code>&uarr;/&darr;</code>), gu₂-balag gibil-bi-a i₃-hur-e.'),
            ('<strong>Ra-ra u₃ gid₂ sa</strong>', "X/Y/Z + Pad 2 + B/C", 'Šu balag-ga a₂-bi-a gid₂ sa (<code>B</code>) u₃-lu šub ki-še₃ (<code>C</code>)-da i₃-ra-ra, kak u₃ kak-gal sa₂-a du₃-a-bi izi i₃-la₂-e.'),
            ('<strong>Start</strong> / <strong>E₃-a</strong>', "<code>Enter</code> / <code>F+Enter</code>", '<strong><code>Start</code></strong> kaš₄ ni₂-bi-ta balag-ta an-na ki-ta gu₂-balag-ga i₃-la₂-e. Niĝin₂ Tórus-še₃ gi₄-gi₄-de₃ <code>Mode+Start</code> &rarr; <strong><code>INST</code></strong> &rarr; <strong><code>TORUS VIEW [L/R]</code></strong> šu ti-ba-ab.'),
        ],
        "c1_th2": ['Me giš-hur balag-ga (Page 3)', 'Gar-ra pad₃-da u₃ nam-mah-bi'],
        "c1_rows2": [
            ("<strong><code>FRETBOARD</code> / <code>FRET COLOR</code></strong>", 'Murub₄ <code>FLAT</code> (gu₂ sa₂-a) u₃ <code>SCALLOPED</code> (gu₂ bur₃-ra gun₃-da) i₃-kur₂-re. <code>AUTO (WOOD)</code> (giš-mes sa₂-a-a, giš-esi bur₃-ra-a), <code>ROSEWOOD</code>, <code>EBONY</code> u₃-lu <code>SCALE TINT</code> (3-gun₃ oktáva-ta).'),
            ("<strong><code>PIANO KEYS</code> &amp; <code>FRET NUMS</code></strong>", 'Kak-gal <code>CLASSIC</code> (babbar/giggi), <code>CLEAR KEYS</code> (izi sa₂-a) u₃-lu <code>ALL BLACK</code>-ta i₃-pad₃-de₃. Šid kak: <code>OCTAVE SHADE</code> (3-šu izi), <code>ALL WHITE</code>, <code>ALL GREY</code> u₃-lu <code>HIDDEN</code>.'),
            ("<strong><code>NOTE MATCH</code> &amp; <code>SCALE DOTS</code></strong>", '<code>ALL OCTAVES</code> oktáva du₃-a-bi gu₃-de₂ ra-ra 24-bi kak-a izi i₃-la₂-e; <code>EXACT PITCH</code> gu₃-de₂ MIDI aš-bi izi i₃-la₂-e. <code>SHOW SCALE</code> u₃ <strong><code>BLIND</code></strong> (gun₃ balag i₃-dul-e ĝiš-tuku u₃ šu zu-zu-de₃) i₃-kur₂-re.'),
        ],
        "c2_hdr": '2. 𒋛𒈬𒄖᛬𒌋𒀸 • E₂-simug 4-Operator YM2612 FM u₃ geyma USR RAM',
        "c2_tag": 'Gu₃-de₂: dub INST &rarr; FM SYNTH ED [L/R]',
        "c2_intro": 'E₂-simug ti-la gu₃-de₂ 4-op FM giš-hur la₂-a <code>ALGO ROUTING</code>, me gal <code>ALG / FB / AMS / FMS</code>, dub simug <code>OP1..OP4</code> u₃ gu gu₃-de₂ da-bi (<code>-2 / -1</code> u₃ <code>+1 / +2</code>)-da.',
        "c2_th1": ['Šu kin-na', 'Kak / Mu-sar', 'Gime urud e₂-simug-ga i₃-ra-ra'],
        "c2_rows1": [
            ('<strong>Igi-bar-ra (Row 0)</strong>', "<code>&uarr;/&darr;</code> (+<code>A</code>/<code>Mode</code>)", 'Šid gu₃-de₂ <code>[GTR]</code>/<code>[PNO]</code>-da sa₂-a i₃-bal-e (&plusmn;1, +<code>A</code> = &plusmn;10, +<code>Mode</code> = &plusmn;100, +<code>A+Mode</code> = &plusmn;1,000) igi-bar-ra gu₃-de₂ ul₄-la-da.', "c1"),
            ('<strong>Simug keš₂-da</strong>', '<strong>A</strong> (<code>A</code>) u₃-lu <strong>&rarr;</strong>', 'Gu 1–13-še₃ i₃-keš₂-de₃. <code>&uarr;/&darr;</code> gu i₃-pad₃-de₃, <code>&larr;/&rarr;</code> bar i₃-pad₃-de₃ (<code>ALG..FMS</code> u₃-lu <code>OP1..OP4</code>). <strong><code>A + &larr;/&rarr;</code></strong> dab₅-ba šid kur₂-ru-da (<code>TL</code>-a <code>Mode</code>-da = &plusmn;10). <strong><code>B</code></strong> (<code>S</code>) u₃-lu zag-bi min-kam-ma bal-e keš₂-bi i₃-bur₂-e.', "c1"),
            ('<strong>Geyma dul-la USR u₃ sar-ra</strong>', "<code>$FF0300..$FF1DFF</code>", 'Ud gu₃-de₂ ROM-ta e-dim₂-e, ni₂-bi-ta e₂-kin sar-ra <strong><code>USR 000..127</code></strong>-še₃ i₃-sar-re (nu-un-gul Copy-on-Edit). Gu 12 <strong><code>COPY FROM [GTR]/[PNO]</code></strong> (<code>A + &larr;/&rarr;</code>) aš-bi gu₃-de₂ i₃-de₆; gu 13 <strong><code>USR BANK</code></strong> ROM/USR i₃-kur₂-re.', "cb"),
            ('<strong>Igi-bar-ra u₃ e₃-a</strong>', 'Kak gu₃-de₂ / <code>Mode+Start</code>', 'Ud du₃-a-bi <code>X/Y/Z</code> + Pad 2 ra-ab igi-bar-ra-še₃ u₃-lu <strong><code>Start</code></strong> (<code>Enter</code>) kaš₄ balag-ga-še₃. <strong><code>Mode + Start</code></strong> (<code>F + Enter</code>) i₃-e₃ u₃ gu₃-de₂ gibil <code>USR</code> i₃-uru₃-e.', "c1"),
        ],
        "c2_th2": ['Me', 'Zag-bi', 'A₂ YM2612 u₃ ad-gi₄-gi₄ simug-ga'],
        "c2_rows2": [
            ("<strong><code>ALG</code> / <code>FB</code></strong>", "<code>0..7</code> / <code>0..7</code>", '<strong>Algóriþmi:</strong> Gar-ra la₂-a du-a u₃ kur₂-ru (giš-hur ki-ta igi-bar-ab). <strong>Gi₄-a (FB):</strong> Ni₂-bi kur₂-ru Op1 (<code>0</code> = a-ĝi₆ sikil, <code>5..7</code> = giš-šum₂ u₃ si-am zabar).'),
            ("<strong><code>AMS</code> / <code>FMS</code></strong>", "<code>0..3</code> / <code>0..7</code>", '<strong>Ša₃-zu LFO:</strong> Bur₃ tuk₄-tuk₄ a₂ (tremolo) u₃ sukud (vibrato) LFO YM2612-ta ud <code>LFO VIBRATO</code> u₃-lu <code>Mode</code> ti-la-am₃.'),
            ("<strong><code>MUL</code> / <code>DT</code></strong>", "<code>0..15</code> / <code>-3..+3</code>", '<strong>Tab-ba (MUL):</strong> Šid gu₃-de₂ an-na (<code>0</code> = 0.5&times; ki-oktáva, <code>1..15</code> = 1&times;..15&times;). <strong>Kur₂ sukud (DT):</strong> Tur-ra kur₂ sukud gu₃-gal-la-še₃ (<code>-3..+3</code>).'),
            ("<strong><code>TL</code> / <code>RS</code></strong>", "<code>0..127</code> / <code>0..3</code>", '<strong>A₂ du₃-a-bi (TL):</strong> Tur-ru (<code>0</code> = a₂ gal, <code>127</code> = niĝ₂-me-gar; du-a-a a₂-bi i₃-si-ge, kur₂-ru-a pa-e₃ gu₃-de₂ an-na). <strong>Šid ul₄-la (RS):</strong> Ul₄-la giš-nu₂ gu₃-de₂ an-na-a.'),
            ("<strong><code>AR/D1R/D2R</code></strong>", "<code>0..31</code> / <code>0..15</code>", '<strong>Ul₄-la giš-nu₂:</strong> <code>AR</code> = ul₄-la sag ra-ra (<code>31</code> = ra ul₄-la); <code>D1R</code> = šub 1-kam-ma <code>SL</code>-še₃; <code>D2R</code> = šub 2-kam-ma (<code>0</code> = dab₅ sa₂-a gi-gid₂).'),
            ("<strong><code>SL/RR/AM</code></strong>", "<code>0..15</code> / <code>0..1</code>", '<strong><code>SL</code>:</strong> Zag dab₅-ba (<code>0</code> = dab₅ gal, <code>15</code> = niĝ₂-me-gar); <strong><code>RR</code>:</strong> Ul₄-la te-en eger kak šu bar-ra; <strong><code>AM</code>:</strong> Tuk₄-tuk₄ LFO simug-bi-še₃ i₃-la₂-e.'),
        ],
        "pb_title": '𒀀𒈪᛬𒋛𒈬𒄖 • E₂-SIMUG A-ĜI₆ WAV, NAM-TAR BALAG U₃ LINUX MIDI',
        "pb_sub": 'Igi-a-ĝi₆ Z80 1,024 šu &bull; Nam-tar 128-MIDI &bull; start_dual_genesis_studio.py, vkeybd u₃ aconnectgui',
        "pb_badge": 'E₂-SIMUG NAR-RA B',
        "c3_hdr": '3. 𒀀𒈪᛬𒌓𒊑𒀀 • E₂-simug a-ĝi₆ WAV 1,024 šu-a',
        "c3_tag": 'Gu₃-de₂: dub INST &rarr; WAV SYNTH ED [L/R]',
        "c3_intro": 'Dub a-ĝi₆ Z80 DAC an-na <strong>igi-a-ĝi₆ 304&times;120</strong> (<code>X: 0..303</code> &rarr; <code>1,024 šu</code>, <code>Y: 2..253</code>, <code>128 = gu murub₄ 0.0</code>) giš-hur tur da-bi (<code>-5..-1</code> / <code>+1..+5</code>)-da i₃-hur-e u₃ i₃-kur₂-re. Kur₂-ru sag-bi-a ni₂-bi-ta <strong><code>USR WAV 00..30</code></strong> (<code>$FF2000</code>)-še₃ i₃-sar-re u₃ ul₄-la Z80 SRAM (<code>$A00B00</code>)-še₃ i₃-de₆. <strong><code>A</code></strong>/<strong><code>&rarr;</code></strong> þrýst keš₂-de₃ u₃ <strong><code>&uarr;/&darr;</code></strong> gu 1–4 pad₃-de₃:',
        "c3_th": ['Gu / Háttr', 'Kak / Mu-sar', 'Gi-dub-ba, hi-a a-ĝi₆ u₃ nam-šub DSP'],
        "c3_rows": [
            ('<strong>Row 1: Gi-dub-ba u₃ gu si-sa₂</strong>', "<code>A+&uarr;/&darr;/&larr;/&rarr;</code>, <code>Mode+A</code>", '<strong><code>&larr;/&rarr;</code>:</strong> Ti X i₃-de₆ (<code>Mode</code>-da = &plusmn;8px gun₅). <strong><code>A+&uarr;/&darr;</code>:</strong> Gi-dub-ba šu bar-ra (&plusmn;8); <strong><code>A+&larr;/&rarr;</code>:</strong> Gu gid₂-da; <strong><code>Mode+A+&uarr;/&darr;</code>:</strong> Šu-gun₃ 5-bar; <strong><code>Mode+A</code> (2&times;):</strong> Gu si-sa₂ min-a-bi zag murub₄-ba (<code>L:XXX</code> sag-bi &rarr; la₂-a).'),
            ('<strong>Row 2: 10 hi-a a-ĝi₆</strong>', "<code>&larr;/&rarr;</code> + <strong><code>A+&larr;/&rarr;</code></strong>", '10 a-ĝi₆ an-na šu &plusmn;25%-ta i₃-hi-e (<code>A+&rarr;</code> i₃-dah-e, <code>A+&larr;</code> ba-ra-an-zi-zi): <em>Sine Wave, Saw Wave, Rev Saw, Square 50%, Pulse 25%, Triangle, Sub Octave, 5th Harmonic, Organ Draw, LFSR Noise</em>.'),
            ('<strong>Row 3: 17 nam-šub DSP</strong>', "<code>&larr;/&rarr;</code> + <strong><code>A+&larr;/&rarr;</code></strong>", '<em>Smooth 3-Tap (Sa₂-a), Phase Invert (Bal-a), Normalize (Si-sa₂), Half-Fold (Maš-tab bal), Octave Up, Bitcrush 4B, Shift Phase (De₆ &plusmn;32), <strong>Undo Last Op (Min-kam-ma gi₄-a)</strong>, Mirror/Sym, Clip/Drive, Time Reverse, Sub-Octave, DC Center, Ring Mod 2X, <strong>Morph &plusmn;1, Morph &plusmn;2, Morph &plusmn;3</strong></em>.'),
            ('<strong>Row 4: 10 a-ĝi₆ sikil</strong>', "<code>&larr;/&rarr;</code> + <strong><code>A+&larr;/&rarr;</code></strong>", 'Geyma du₃-a-bi 100% a-ĝi₆ sag-bi sikil-ta i₃-kur₂-re: <em>Clean Sine, Analog Saw, Reverse Saw, Square 50%, Pulse 25%, Pulse 12.5%, Triangle, Organ Draw, LFSR Noise, Silence 0.0</em>.'),
        ],
        "c3_callout": '<strong>A-ĝi₆ ša₃-ba CC0 (<code>WAV 00..16</code>):</strong> <code>00</code> Fairlight Choir &bull; <code>01</code> PPG Bell Wave &bull; <code>02</code> Super Saw Stack &bull; <code>03</code> Vox Formant Aah &bull; <code>04</code> Analog PWM Lead &bull; <code>05</code> Orchestra Hit &bull; <code>06</code> FM Metallic Clav &bull; <code>07</code> Sub Octave Sine &bull; <code>08</code> Detuned SuperSaw &bull; <code>09</code> Chorus Pulse PWM &bull; <code>10</code> Crystal Bell Tine &bull; <code>11</code> Additive Organ &bull; <code>12</code> Ensemble Choir II &bull; <code>13</code> Resonant Filter &bull; <code>14</code> Sub Octave Stack &bull; <code>15</code> Analog Brass II &bull; <code>16</code> Chorus PWM Lead.',
        "c4_hdr": '4. 𒉆𒋻᛬𒁀𒆷𒄖 • Nam-tar ti-la balag u₃ tab-gu₃',
        "c4_tag": 'Gu₃-de₂: PAGE 2 &rarr; [SCALE DETECT] [L/R]',
        "c4_intro": 'Ra-ra ti-la <strong>MIDI IN</strong>, <strong><code>start_dual_genesis_studio.py</code></strong> u₃-lu <strong>Pad 1 / Pad 2</strong>-ta ša₃ <strong>niĝin₂ 4-zag 128-MIDI</strong>-še₃ i₃-ĝiš-tuku u₃ ul₄-la mu zid tab-gu₃ u₃ 4 balag an-na (<code>#1 FIT</code> .. <code>#4</code>) i₃-tar-re.',
        "c4_th": ['A₂-bi', 'Kak / Mu-sar', 'A-na-am₃ i₃-ak-e'],
        "c4_rows": [
            ('<strong><code>[AUTO]</code> / <code>[LOCK]</code> u₃ sikil</strong>', "<strong>A</strong> (<code>A</code>) / <strong>C</strong> (<code>D</code>)", '<strong><code>A</code>:</strong> Murub₄ <code>[AUTO]</code> (kur₂-ru ni₂-bi-ta zag u₃ balag) u₃ <code>[LOCK]</code> (balag keš₂-da-am₃, tab-gu₃ u₃ šid aš-bi gibil-bi-a) i₃-kur₂-re. <strong><code>C</code> (<code>C:CLR</code>):</strong> Niĝ₂-me-gar MIDI u₃ sikil niĝin₂ 8-gu₃-de₂.'),
            ('<strong>Gi₄-a niĝin₂ Tórus-še₃</strong>', "<code>Mode+Start</code> &rarr; Page 2", 'Me gal₂-la-ab (<code>F+Enter</code>) &rarr; <strong><code>PAGE 2</code></strong>, ti <strong><code>EXIT DETECT</code></strong>-a gar-ab u₃ <code>&larr;/&rarr;</code> þrýst niĝin₂ Tórus-še₃ gi₄-gi₄-de₃ balag <code>#1 FIT</code> la₂-a-da.'),
        ],
        "c5_hdr": '5. 𒌓𒊑𒀀᛬𒁀𒆷𒄖 • E₂-simug Linux MIDI u₃ la₂-a min-a-bi Mega Drive',
        "c5_tag": "start_dual_genesis_studio.py + vkeybd + aconnectgui",
        "c5_sonic": '<strong>Gar-ra:</strong> <code>start_dual_genesis_studio.py</code> min-a-bi BlastEm (11-gu₃-de₂ balag) u₃-lu aš-bi Linux-a i₃-zig₃-ge, 64-bæta geyma TX/RX e₂-kin-na <code>/proc/&lt;pid&gt;/mem</code>-ta 2 ms du₃-a-bi i₃-la₂-e u₃ ALSA MIDI (<code>aseqdump</code>) si-sa₂ <code>RAM_MIDI_FIFO</code>-še₃ i₃-de₂-e.',
        "c5_th": ['Inim / Gi-dub-ba', 'Gar-ra u₃ a₂-bi'],
        "c5_rows": [
            ("<code>python3 start_dual_genesis_studio.py</code>", 'Min-a-bi igi BlastEm i₃-zig₃-ge: <strong>Slave</strong> (ki-ta zag-ga) + <strong>Master</strong> (an-na gabu₂) (<code>MASTER (TX)</code> + <code>SLAVE (RX)</code>: gu₃-de₂ 1–5 Master-a, 6–11 Slave-a).'),
            ("<code>--unison</code> / <code>--solo</code> / <code>--link-src all</code>", '<strong><code>--unison</code>:</strong> Gu₃-de₂ du₃-a-bi min-a-bi-a i₃-tab-e gu₃-gal-la-še₃. <strong><code>--solo</code>:</strong> Aš-bi BlastEm ALSA MIDI-da. <strong><code>--link-src all</code>:</strong> MIDI u₃ ra-ra Pad 1/2 min-a-bi Slave-še₃ i₃-gi₄-gi₄.'),
            ('<strong>Kak-gal USB MIDI u₃ giš-gu₃-di MIDI</strong>', 'Kak-gal USB-MIDI, giš-gu₃-di simug-ga (Roland Boutique JX-03) u₃-lu <strong>giš-gu₃-di MIDI</strong> (Roland GK / Fishman / JamOrigin) la₂-ab ni₂-bi-ta <code>aconnect -l</code>-ta la₂-a-še₃. <strong>PAGE 2</strong> dub-gal-la-ka <strong><code>MIDI CHAN: ALL (OMNI)</code></strong> pad₃-ab balag gal-la-še₃ u₃-lu <strong><code>MIDI MODE: GM MULTI</code></strong> aš-bi sa (MIDI Ch 1..6) gu₃-de₂ FM ni₂-bi u₃ gid₂ sukud tuku-de₃.'),
            ("<strong><code>vkeybd</code> &amp; <code>aconnectgui</code></strong>", '<strong><code>vkeybd &amp;</code></strong> la₂-ab kak-gal QWERTY/muš igi-a u₃ <strong><code>aconnectgui &amp;</code></strong> <code>Virtual Keyboard</code>, giš-gu₃-di MIDI u₃-lu DAW abul <code>aseqdump</code>-da la₂-a-še₃. <em>(Gu-urud zid DE-9, Team Player u₃ 3-gu bar-ra dub-urud Simug MIDI igi-bar-ab.)</em>'),
        ],
    },
}


def make_fm_algos_svg(t):
    boxes = []
    for i, (name, route, desc) in enumerate(t["algos"]):
        x = 6 + i * 84
        boxes.append(
            f'<rect x="{x}" y="18" width="80" height="44" rx="4" fill="#F8FAFC" stroke="#94A3B8" stroke-width="1"/>'
            f'<text x="{x+40}" y="29" font-family="Noto Sans CJK JP, Liberation Sans, DejaVu Sans, sans-serif" font-size="7.2" font-weight="bold" text-anchor="middle" fill="#1E1B4B">{name}</text>'
            f'<text x="{x+40}" y="41" font-family="Liberation Mono, DejaVu Sans Mono, monospace" font-size="6.3" font-weight="bold" text-anchor="middle" fill="#5B21B6">{route}</text>'
            f'<text x="{x+40}" y="53" font-family="Noto Sans CJK JP, Liberation Sans, DejaVu Sans, sans-serif" font-size="5.3" text-anchor="middle" fill="#475569">{desc}</text>'
        )
    return (
        '<svg width="680" height="67" viewBox="0 0 680 67">'
        '<rect x="1" y="1" width="678" height="65" rx="5" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.1"/>'
        f'<text x="8" y="13" font-family="Noto Sans CJK JP, Liberation Sans, DejaVu Sans, sans-serif" font-size="7.2" font-weight="bold" fill="#0F172A">{t["fm_svg_title"]}</text>'
        f'{"".join(boxes)}</svg>'
    )


def make_pinwheel_svg(t):
    return (
        '<svg width="680" height="106" viewBox="0 0 680 106" font-family="Noto Sans CJK JP, Liberation Sans, DejaVu Sans, sans-serif">'
        '<rect x="1" y="1" width="678" height="104" rx="5" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.1"/>'
        f'<text x="8" y="13.5" font-size="7.3" font-weight="bold" fill="#0F172A">{t["pw_svg_title"]}</text>'
        '<rect x="10" y="19" width="188" height="80" rx="4" fill="#0F172A" stroke="#334155"/>'
        f'<rect x="14" y="22" width="180" height="10" fill="#EDE9FE"/><text x="104" y="29" font-size="5.4" font-weight="bold" text-anchor="middle" fill="#1E1B4B">{t["pw_top"]}</text>'
        f'<rect x="14" y="85" width="180" height="10" fill="#EDE9FE"/><text x="104" y="92" font-size="5.4" font-weight="bold" text-anchor="middle" fill="#1E1B4B">{t["pw_bot"]}</text>'
        '<rect x="14" y="33" width="13" height="51" fill="#FFE4E6"/><text x="20.5" y="59" font-size="5.0" font-weight="bold" text-anchor="middle" fill="#881337" transform="rotate(-90 20.5 59)">L: 0..41</text>'
        '<rect x="181" y="33" width="13" height="51" fill="#FFE4E6"/><text x="187.5" y="59" font-size="5.0" font-weight="bold" text-anchor="middle" fill="#881337" transform="rotate(90 187.5 59)">R: 105..127</text>'
        '<text x="104" y="49" font-size="6.4" font-weight="bold" text-anchor="middle" fill="#FDE047">CHORD : [E] MINOR</text>'
        '<text x="104" y="60" font-size="5.8" text-anchor="middle" fill="#E2E8F0">NOTES : E . F# G . A B C D</text>'
        '<text x="104" y="71" font-size="6.2" font-weight="bold" text-anchor="middle" fill="#38BDF8">#1 FIT: [E] HARMONIC MINOR</text>'
        '<rect x="206" y="19" width="228" height="38" rx="4" fill="#EDE9FE" stroke="#7C3AED"/>'
        f'<text x="320" y="32" font-size="6.4" font-weight="bold" text-anchor="middle" fill="#4C1D95">{t["pw_box1_t"]}</text>'
        f'<text x="320" y="43" font-size="5.6" text-anchor="middle" fill="#3B0764">{t["pw_box1_l1"]}</text>'
        f'<text x="320" y="52" font-size="5.6" text-anchor="middle" fill="#3B0764">{t["pw_box1_l2"]}</text>'
        '<rect x="442" y="19" width="228" height="38" rx="4" fill="#DCFCE7" stroke="#16A34A"/>'
        f'<text x="556" y="32" font-size="6.4" font-weight="bold" text-anchor="middle" fill="#166534">{t["pw_box2_t"]}</text>'
        f'<text x="556" y="43" font-size="5.6" text-anchor="middle" fill="#14532D">{t["pw_box2_l1"]}</text>'
        f'<text x="556" y="52" font-size="5.6" text-anchor="middle" fill="#14532D">{t["pw_box2_l2"]}</text>'
        '<rect x="206" y="61" width="464" height="38" rx="4" fill="#FEFCE8" stroke="#CA8A04"/>'
        f'<text x="438" y="74" font-size="6.4" font-weight="bold" text-anchor="middle" fill="#854D0E">{t["pw_box3_t"]}</text>'
        '<text x="438" y="85" font-size="5.8" text-anchor="middle" fill="#713F12">TONIC &#8226; 5 POWER &#8226; MAJOR &#8226; MINOR &#8226; DIM &#8226; AUG &#8226; SUS2 &#8226; SUS4 &#8226; MAJ7 &#8226; DOM7</text>'
        '<text x="438" y="94" font-size="5.8" text-anchor="middle" fill="#713F12">MIN7 &#8226; MIN/MAJ7 &#8226; M7b5 &#8226; DIM7 &#8226; MAJ6 &#8226; MIN6 &#8226; 7SUS4 &#8226; DOM9 &#8226; MIN9 &#8226; MAJ9</text>'
        '</svg>'
    )


CSS_EDITORS = """
@page { size: letter portrait; margin: 0.22in 0.32in; }
body { font-family: "Noto Sans CJK JP", "Liberation Sans", "DejaVu Sans", Arial, sans-serif; color: #0F172A; font-size: 7.9pt; line-height: 1.30; margin: 0; }
.hdr { width: 100%; border-collapse: collapse; border-bottom: 2.2px solid #0F172A; margin-bottom: 6px; }
.hdr td { padding-bottom: 3px; vertical-align: middle; }
.title { font-size: 12.6pt; font-weight: 900; letter-spacing: 0.02em; }
.sub { font-size: 7.7pt; font-weight: 700; color: #475569; }
.badge { background: #1E1B4B; color: #FDE047; font-size: 7.1pt; font-weight: 800; padding: 2.5px 8px; border-radius: 4px; letter-spacing: 0.04em; }
.card { border: 1.3px solid #CBD5E1; border-radius: 6px; padding: 6px 8px; margin-bottom: 6.5px; background: #FFFFFF; break-inside: avoid; }
.card-hdr { font-size: 9.0pt; font-weight: 900; color: #0F172A; border-bottom: 1.3px solid #E2E8F0; padding-bottom: 2px; margin-bottom: 4px; }
.card-hdr span.tag { float: right; font-size: 6.8pt; font-weight: 800; background: #F1F5F9; border: 1px solid #CBD5E1; padding: 1px 6px; border-radius: 3px; color: #334155; }
table.tbl { width: 100%; border-collapse: collapse; font-size: 7.4pt; margin-top: 3px; margin-bottom: 3px; }
table.tbl th { border: 1px solid #94A3B8; padding: 2.5px 5px; text-align: left; font-weight: 800; background: #F1F5F9; }
table.tbl td { border: 1px solid #CBD5E1; padding: 2.2px 5px; vertical-align: top; }
td.c1 { background: #F5F3FF; }
td.c2 { background: #FDF2F4; }
td.cb { background: #E8E2F8; }
.callout { background: #F8FAFC; border-left: 3.5px solid #7C3AED; border-top: 1px solid #E2E8F0; border-right: 1px solid #E2E8F0; border-bottom: 1px solid #E2E8F0; padding: 4px 8px; border-radius: 0 4px 4px 0; font-size: 7.3pt; margin-top: 4px; }
.sonic-box { background: #FEFCE8; border: 1.2px solid #FACC15; border-left: 4px solid #1E1B4B; padding: 4.5px 8px; border-radius: 4px; font-size: 7.35pt; margin-bottom: 5px; }
code { font-family: "Liberation Mono", "DejaVu Sans Mono", monospace; font-size: 6.9pt; background: #F1F5F9; border: 1px solid #CBD5E1; padding: 0 3px; border-radius: 2px; font-weight: 700; }
.pb { page-break-before: always; }
"""


def build_editors_pages(lang="en"):
    t = TEXT[lang]
    c1_trs1 = "".join(f'<tr><td>{a}</td><td class="c1">{b}</td><td>{c}</td></tr>' for a, b, c in t["c1_rows1"])
    c1_trs2 = "".join(f'<tr><td>{a}</td><td>{b}</td></tr>' for a, b in t["c1_rows2"])
    c2_trs1 = "".join(f'<tr><td>{a}</td><td class="{cls}">{b}</td><td>{c}</td></tr>' for a, b, c, cls in t["c2_rows1"])
    c2_trs2 = "".join(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>' for a, b, c in t["c2_rows2"])
    c3_trs = "".join(f'<tr><td>{a}</td><td class="c1">{b}</td><td>{c}</td></tr>' for a, b, c in t["c3_rows"])
    c4_trs = "".join(f'<tr><td>{a}</td><td class="c1">{b}</td><td>{c}</td></tr>' for a, b, c in t["c4_rows"])
    c5_trs = "".join(f'<tr><td>{a}</td><td>{b}</td></tr>' for a, b in t["c5_rows"])

    pa = f"""
    <table class="hdr"><tr>
      <td><div class="title">{t["pa_title"]}</div>
      <div class="sub">{t["pa_sub"]}</div></td>
      <td style="text-align:right; white-space:nowrap;"><span class="badge">{t["pa_badge"]}</span></td>
    </tr></table>

    <div class="card">
      <div class="card-hdr">{t["c1_hdr"]} <span class="tag">{t["c1_tag"]}</span></div>
      <p style="margin:0 0 3px 0;">{t["c1_intro"]}</p>
      <table class="tbl">
        <tr><th style="width:20%;">{t["c1_th1"][0]}</th><th style="width:17%;">{t["c1_th1"][1]}</th><th style="width:63%;">{t["c1_th1"][2]}</th></tr>
        {c1_trs1}
      </table>
      <table class="tbl" style="margin-top:3px;">
        <tr><th style="width:24%;">{t["c1_th2"][0]}</th><th style="width:76%;">{t["c1_th2"][1]}</th></tr>
        {c1_trs2}
      </table>
    </div>

    <div class="card" style="margin-bottom:0;">
      <div class="card-hdr">{t["c2_hdr"]} <span class="tag">{t["c2_tag"]}</span></div>
      <p style="margin:0 0 3px 0;">{t["c2_intro"]}</p>
      <table class="tbl">
        <tr><th style="width:20%;">{t["c2_th1"][0]}</th><th style="width:17%;">{t["c2_th1"][1]}</th><th style="width:63%;">{t["c2_th1"][2]}</th></tr>
        {c2_trs1}
      </table>
      <table class="tbl" style="margin-top:3px;">
        <tr><th style="width:15%;">{t["c2_th2"][0]}</th><th style="width:13%;">{t["c2_th2"][1]}</th><th style="width:72%;">{t["c2_th2"][2]}</th></tr>
        {c2_trs2}
      </table>
      {svg_img(make_fm_algos_svg(t))}
    </div>
    """

    pb = f"""
    <div class="pb"></div>
    <table class="hdr"><tr>
      <td><div class="title">{t["pb_title"]}</div>
      <div class="sub">{t["pb_sub"]}</div></td>
      <td style="text-align:right; white-space:nowrap;"><span class="badge">{t["pb_badge"]}</span></td>
    </tr></table>

    <div class="card">
      <div class="card-hdr">{t["c3_hdr"]} <span class="tag">{t["c3_tag"]}</span></div>
      <p style="margin:0 0 3px 0;">{t["c3_intro"]}</p>
      <table class="tbl">
        <tr><th style="width:21%;">{t["c3_th"][0]}</th><th style="width:19%;">{t["c3_th"][1]}</th><th style="width:60%;">{t["c3_th"][2]}</th></tr>
        {c3_trs}
      </table>
      <div class="callout">{t["c3_callout"]}</div>
    </div>

    <div class="card">
      <div class="card-hdr">{t["c4_hdr"]} <span class="tag">{t["c4_tag"]}</span></div>
      <p style="margin:0 0 3px 0;">{t["c4_intro"]}</p>
      <table class="tbl">
        <tr><th style="width:21%;">{t["c4_th"][0]}</th><th style="width:19%;">{t["c4_th"][1]}</th><th style="width:60%;">{t["c4_th"][2]}</th></tr>
        {c4_trs}
      </table>
      {svg_img(make_pinwheel_svg(t))}
    </div>

    <div class="card" style="margin-bottom:0;">
      <div class="card-hdr">{t["c5_hdr"]} <span class="tag">{t["c5_tag"]}</span></div>
      <div class="sonic-box" style="margin-bottom:4px;">{t["c5_sonic"]}</div>
      <table class="tbl">
        <tr><th style="width:32%;">{t["c5_th"][0]}</th><th style="width:68%;">{t["c5_th"][1]}</th></tr>
        {c5_trs}
      </table>
    </div>
    """

    return pa + pb


def main():
    parser = argparse.ArgumentParser(description="Generate Workstation Editors & Linux Studio Pages PDF")
    parser.add_argument("-o", "--output", default="editors_12_tone_torus_rom.pdf", help="Output PDF path")
    parser.add_argument("--lang", choices=sorted(TEXT.keys()), default="sumerian_uria", help="Language code (en, ja)")
    args = parser.parse_args()

    html = (
        f'<!DOCTYPE html><html lang="{args.lang}"><head><meta charset="utf-8"><style>{CSS_EDITORS}</style></head>'
        f'<body>{build_editors_pages(args.lang)}</body></html>'
    )
    weasyprint.HTML(string=html).write_pdf(args.output)
    print(f"Generated {args.output} ({args.lang})")


if __name__ == "__main__":
    main()
