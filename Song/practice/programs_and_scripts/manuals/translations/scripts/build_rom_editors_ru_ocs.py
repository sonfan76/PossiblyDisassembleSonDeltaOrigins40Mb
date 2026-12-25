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
    "ru_ocs": {
        "fm_svg_title": 'СЪВЪКОУПЛѤНЇѤ YM2612 ([въ скобъкахъ] = несоущїй гласъ / безъ скобъкъ = прѣображатель)',
        "algos": [
            ("ALG 0", "1->2->3->[4]", 'Вѣрига FM (трѫбы / гѫдба)'),
            ("ALG 1", "(1+2)->3->[4]", 'Дъвоито прѣображенїе (басъ)'),
            ("ALG 2", "(1+(2->3))->[4]", 'Сѫпѫть + вѣрига (щипъкъ)'),
            ("ALG 3", "((1->2)+3)->[4]", 'Раздвоѥнїе (звънъ / клавишѧ)'),
            ("ALG 4", "(1->[2])+(3->[4])", 'Дъва несоуща (дъвои гласъ)'),
            ("ALG 5", "1->([2]+[3]+[4])", 'Трїѥ несоущїи (стрѫны)'),
            ("ALG 6", "(1->[2])+[3]+[4]", '1 прѣображ. + 2 чиста (органъ)'),
            ("ALG 7", "[1]+[2]+[3]+[4]", '4 слагаѥма гласа (органъ)'),
        ],
        "pw_svg_title": 'Четырьстраньный крѫгъ 128-MIDI и наглый вѣдьць гласъ въ дѣйствѣ',
        "pw_top": 'Врьхьнїй станъ: MIDI 43..103 (G2..G7)',
        "pw_bot": 'Дольнїй станъ: MIDI 127..91 (вьспѧть)',
        "pw_box1_t": 'Крѫгъ послѣдьниихъ 8 оударъ + очищенїе по 8.0 сек.',
        "pw_box1_l1": 'Блюдетъ послѣдьнѩѧ 8 гласъ и низъчайшїй басъ;',
        "pw_box1_l2": 'по 8.0 сек. тишины или по нажатїи C:CLR очищаѥтъ',
        "pw_box2_t": 'Бъстрое исчисленїе O(1) по 4 096 свитъкъ DetScaleLUT',
        "pw_box2_l1": 'Изъ вьсѣхъ 60 гласъ &#215; 12 оустои извличаѥтъ 4 врьхьнѩѧ',
        "pw_box2_l2": '(съвпадъ +32, поустъ &#8722;12, чюждь &#8722;48 + басъ/квінта)',
        "pw_box3_t": 'Вънѫтрьнїй вѣдьць 20 съзвучїй (DetChordTable)',
        "pa_title": 'ВЪНѪТРЬНѨѦ КОУЗЬНѦ ТВОРЬЦА И ВѢДЬЦЬ ГЛАСЪ',
        "pa_sub": 'Отъвѣсьный свитъкъ гоуслии и клавишь на 24 лада &bull; 4-операторьнаꙗ коузьнѧ YM2612 и хранилище USR RAM',
        "pa_badge": 'КОУЗЬНѦ ТВОРЬЦА А',
        "c1_hdr": '1. Отъвѣсьный свитъкъ гоуслии и клавишь на 24 лада',
        "c1_tag": 'Призывъ: свита INST &rarr; GUITAR ATLAS [L/R]',
        "c1_intro": 'Начьртаѥтъ нынѣшьнїй гласъ или стѫпьнь скрижали на врьхьнїй <strong>дъвооктавьный клавирьный станъ</strong> (строкы 1–2) и <strong>отъвѣсьный грифъ на 24 лада</strong> (строкы 3–27). Имѣѥтъ тристѫпьньное отътѣненїе чиселъ ладъ (<code>0..24</code>), сѣдѣфьныѩ знаменїꙗ ладъ (<code>3, 5, 7, 9, 12, 15, 17, 19, 21, 24</code>), крѫжькы отъврьстыхъ стрѫнъ и равьнозвучьнаꙗ письмена (напр. <code>E F Fb G Ab B C</code>).',
        "c1_th1": ['Дѣйство', 'Кнопка / Клавиша', 'Чьто творитъ въ свитъцѣ гоуслии'],
        "c1_rows1": [
            ('<strong>C</strong> <em>(кратько)</em>', "Pad 1 C (<code>D</code>)", 'Прѣмѣнꙗѥтъ строй и число стрѫнъ грифа: <strong><code>6-STR</code></strong> (E2-A2-D3-G3-B3-E4) &rarr; <strong><code>8-STR</code></strong> (F#1-B1-E2-A2-D3-G3-B3-E4) &rarr; <strong><code>5-BASS</code></strong> (B0-E1-A1-D2-G2) &rarr; <strong><code>4-BASS</code></strong> (E1-A1-D2-G2).'),
            ('<strong>Стрѣлы &larr;/&rarr; / &uarr;/&darr;</strong>', 'Крьстъ Pad 1 (<code>Стрѣлы</code>)', 'Прѣлистоуѥтъ вьсѣхъ 60 гласъ по чиноу (<code>&larr;/&rarr;</code>) или скачеть на &plusmn;7 гласъ и въ 80 скрижалии прѣходъ (<code>&uarr;/&darr;</code>), нагъло обновлꙗѩ вьсь грифъ.'),
            ('<strong>Гѫдба и прѣгибъ</strong>', "X/Y/Z + Pad 2 + B/C", 'Оударꙗѥтъ стѫпьни гласа въ живѣмь дѣйствѣ съ прѣгибъмь стрѫны (<code>B</code>) или низъпаденїѥмь (<code>C</code>), нагъло възжигаѩ вьсѧ съотвѣтьныѩ лады и клавишѧ.'),
            ('<strong>Start</strong> / <strong>Исходъ</strong>', "<code>Enter</code> / <code>F+Enter</code>", '<strong><code>Start</code></strong> посылаѥтъ самочиньный бѣгъ по гласоу вьдоль грифа. Дѣлꙗ възврата къ крѫгоу Тора изберете <code>Mode+Start</code> &rarr; <strong><code>INST</code></strong> &rarr; <strong><code>TORUS VIEW [L/R]</code></strong>.'),
        ],
        "c1_th2": ['Оуставъ свитъка (Page 3)', 'Избираѥмии чини и польза въ дѣлѣ'],
        "c1_rows2": [
            ("<strong><code>FRETBOARD</code> / <code>FRET COLOR</code></strong>", 'Прѣключаѥтъ <code>FLAT</code> (ровьный грифъ) и <code>SCALLOPED</code> (вырѣзаный грифъ съ тѣнїю). <code>AUTO (WOOD)</code> (палисандръ на ровьнѣмь, чьрное дрѣво на вырѣзанѣмь), <code>ROSEWOOD</code>, <code>EBONY</code> или <code>SCALE TINT</code> (трицвѣтьное окрашенїе октавъ).'),
            ("<strong><code>PIANO KEYS</code> &amp; <code>FRET NUMS</code></strong>", 'Клавишѧ стана избираѭтъ сѧ изъ <code>CLASSIC</code> (бѣлы/чьрны), <code>CLEAR KEYS</code> (ѥдиный свѣтъ) или <code>ALL BLACK</code>. Числа ладъ: <code>OCTAVE SHADE</code> (3 стѫпьни свѣта), <code>ALL WHITE</code>, <code>ALL GREY</code> или <code>HIDDEN</code>.'),
            ("<strong><code>NOTE MATCH</code> &amp; <code>SCALE DOTS</code></strong>", '<code>ALL OCTAVES</code> възжигаѥтъ вьсѧ октавы оударенаго гласа по вьсѣмъ 24 ладомъ; <code>EXACT PITCH</code> възжигаѥтъ тъкмо сѫщїй тонъ MIDI. Прѣмѣнꙗѥтъ <code>SHOW SCALE</code> и <strong><code>BLIND</code></strong> (скрытъ знаменїй гласа дѣлꙗ оученїꙗ слоуха и памѧти).'),
        ],
        "c2_hdr": '2. 4-операторьнаꙗ коузьнѧ YM2612 FM и хранилище USR RAM',
        "c2_tag": 'Призывъ: свита INST &rarr; FM SYNTH ED [L/R]',
        "c2_intro": 'Живый коузьньць 4-операторьныхъ гласъ FM съ начьртанїѥмь <code>ALGO ROUTING</code>, общиими оуставьникы <code>ALG / FB / AMS / FMS</code>, таблою операторъ <code>OP1..OP4</code> и полосою съсѣдьниихъ гласъ (<code>-2 / -1</code> и <code>+1 / +2</code>).',
        "c2_th1": ['Стѫпьнь дѣла', 'Кнопка / Клавиша', 'Чинъ ковькы въ коузьни'],
        "c2_rows1": [
            ('<strong>Чинъ обзора (Row 0)</strong>', "<code>&uarr;/&darr;</code> (+<code>A</code>/<code>Mode</code>)", 'Листаѥтъ числа гласъ въ съгласїи съ <code>[GTR]</code>/<code>[PNO]</code> (&plusmn;1, +<code>A</code> = &plusmn;10, +<code>Mode</code> = &plusmn;100, +<code>A+Mode</code> = &plusmn;1,000) съ нагълою пробою звоука.', "c1"),
            ('<strong>Заклѧтый чинъ ковькы</strong>', '<strong>A</strong> (<code>A</code>) или <strong>&rarr;</strong>', 'Въводить въ строки 1–13. <code>&uarr;/&darr;</code> избираѥтъ строкоу, <code>&larr;/&rarr;</code> — стълбьць (<code>ALG..FMS</code> или <code>OP1..OP4</code>). Дрьжите <strong><code>A + &larr;/&rarr;</code></strong> дѣлꙗ измѣненїꙗ числа (въ <code>TL</code> съ <code>Mode</code> = &plusmn;10). <strong><code>B</code></strong> (<code>S</code>) или выходъ за край дъвашьды отъврьзаѥтъ замъкъ.', "c1"),
            ('<strong>Тайныѩ ѥчеи USR и списъкъ</strong>', "<code>$FF0300..$FF1DFF</code>", 'При ковьцѣ гласа изъ ПЗУ онъ самочиньно списоуѥтъ сѧ въ рабочее ОЗУ <strong><code>USR 000..127</code></strong> (неповрѣдимый Copy-on-Edit). Строка 12 <strong><code>COPY FROM [GTR]/[PNO]</code></strong> (<code>A + &larr;/&rarr;</code>) вьбираѥтъ любый гласъ; строка 13 <strong><code>USR BANK</code></strong> прѣключаѥтъ ROM/USR.', "cb"),
            ('<strong>Проба и исходъ</strong>', 'Кнопкы гласа / <code>Mode+Start</code>', 'Въ вьсꙗко врѣмѧ оударꙗйте <code>X/Y/Z</code> + Pad 2 ради пробы или <strong><code>Start</code></strong> (<code>Enter</code>) ради бѣга по гласоу. <strong><code>Mode + Start</code></strong> (<code>F + Enter</code>) исходить, съхранꙗѩ сътворенъ гласъ <code>USR</code>.', "c1"),
        ],
        "c2_th2": ['Оуставьникъ', 'Прѣдѣлъ', 'Свойство YM2612 и совѣтъ коузьньца'],
        "c2_rows2": [
            ("<strong><code>ALG</code> / <code>FB</code></strong>", "<code>0..7</code> / <code>0..7</code>", '<strong>Алгоритмъ:</strong> Оустроенїе вѣриги несоущихъ и прѣображатель (зри образьць нижє). <strong>Възвратъ (FB):</strong> Самопрѣображенїе Op1 (<code>0</code> = чиста вълна, <code>5..7</code> = тѧжька пила и мѣдь).'),
            ("<strong><code>AMS</code> / <code>FMS</code></strong>", "<code>0..3</code> / <code>0..7</code>", '<strong>Чювствїе LFO:</strong> Глѫбина колыханїꙗ силы (тремоло) и высоты (вибрато) отъ аппаратьнаго LFO YM2612 при включенїи <code>LFO VIBRATO</code> или вау <code>Mode</code>.'),
            ("<strong><code>MUL</code> / <code>DT</code></strong>", "<code>0..15</code> / <code>-3..+3</code>", '<strong>Множитель (MUL):</strong> Кратьность обертонъ (<code>0</code> = 0.5&times; подъоктава, <code>1..15</code> = 1&times;..15&times;). <strong>Расстрой (DT):</strong> Тънькое расхожденїе высоты дѣлꙗ гѫстоты лика (<code>-3..+3</code>).'),
            ("<strong><code>TL</code> / <code>RS</code></strong>", "<code>0..127</code> / <code>0..3</code>", '<strong>Обща сила (TL):</strong> Оугашенїе (<code>0</code> = пълна мощь, <code>127</code> = тишина; оу несоущаго править громькостью, оу прѣображателꙗ — яркостью обертонъ). <strong>Скорость по высотѣ (RS):</strong> Оускоренїе огибаѭщѩѧ на высокыихъ тонахъ.'),
            ("<strong><code>AR/D1R/D2R</code></strong>", "<code>0..31</code> / <code>0..15</code>", '<strong>Скорость огибаѭщѩѧ:</strong> <code>AR</code> = бъстрота оудара (<code>31</code> = нагълый оударъ); <code>D1R</code> = първое спаданїе до <code>SL</code>; <code>D2R</code> = второе спаданїе (<code>0</code> = ровьное дрьжанїе органа).'),
            ("<strong><code>SL/RR/AM</code></strong>", "<code>0..15</code> / <code>0..1</code>", '<strong><code>SL</code>:</strong> Порогъ дрьжанїꙗ (<code>0</code> = пълное дрьжанїе, <code>15</code> = тишина); <strong><code>RR</code>:</strong> Скорость затѫханїꙗ по отъпоущенїи клавишѧ; <strong><code>AM</code>:</strong> Подъключенїе тремоло LFO къ семоу оператороу.'),
        ],
        "pb_title": 'КОУЗЬНѦ ВЪЛНЪ WAV, ВѢДЬЦЬ ГЛАСЪ И СТАНЪ LINUX MIDI',
        "pb_sub": 'Зрьцало вълнъ Z80 на 1 024 отъсчьта &bull; Вѣдьць 128-MIDI &bull; start_dual_genesis_studio.py, vkeybd и aconnectgui',
        "pb_badge": 'КОУЗЬНѦ ТВОРЬЦА Б',
        "c3_hdr": '3. Коузьнѧ вълнъ WAV на 1 024 отъсчьта',
        "c3_tag": 'Призывъ: свита INST &rarr; WAV SYNTH ED [L/R]',
        "c3_intro": 'Начьртаѥтъ и правьить свитъкы вълнъ ЦАП Z80 прꙗмо на <strong>зрьцалѣ 304&times;120</strong> (<code>X: 0..303</code> &rarr; <code>1 024 отъсчьта</code>, <code>Y: 2..253</code>, <code>128 = срѣдьнꙗѧ ось 0.0</code>) съ съсѣдьниими малыми образьци (<code>-5..-1</code> / <code>+1..+5</code>). При първѣй правъцѣ самочиньно списоуѥтъ сѧ въ <strong><code>USR WAV 00..30</code></strong> (<code>$FF2000</code>) и нагъло прѣносить сѧ въ ОЗУ Z80 (<code>$A00B00</code>). Нажмите <strong><code>A</code></strong>/<strong><code>&rarr;</code></strong> дѣлꙗ замъка и <strong><code>&uarr;/&darr;</code></strong> дѣлꙗ выбора строкъ 1–4:',
        "c3_th": ['Строка / Чинъ', 'Кнопка / Клавиша', 'Орѫдїꙗ начьртанїꙗ, слагатели и дѣйства DSP'],
        "c3_rows": [
            ('<strong>Row 1: Пєро и чьрта</strong>', "<code>A+&uarr;/&darr;/&larr;/&rarr;</code>, <code>Mode+A</code>", '<strong><code>&larr;/&rarr;</code>:</strong> Ходъ оуказателꙗ X (съ <code>Mode</code> = скачъкъ &plusmn;8px). <strong><code>A+&uarr;/&darr;</code>:</strong> Вольное пєро (&plusmn;8); <strong><code>A+&larr;/&rarr;</code>:</strong> Прѧжаꙗ чьрта; <strong><code>Mode+A+&uarr;/&darr;</code>:</strong> Кисть косиноуса шириною 5 стълбьць; <strong><code>Mode+A</code> (2&times;):</strong> Прѧма чьрта междю дъвѣма точькама (<code>L:XXX</code> начѧло &rarr; съѥдиненїе).'),
            ('<strong>Row 2: 10 слагатель вълнъ</strong>', "<code>&larr;/&rarr;</code> + <strong><code>A+&larr;/&rarr;</code></strong>", 'Примѣшиваѥтъ 10 обертоньныхъ вълнъ шагомь &plusmn;25% (<code>A+&rarr;</code> приложить, <code>A+&larr;</code> отъѧти): <em>Sine Wave, Saw Wave, Rev Saw, Square 50%, Pulse 25%, Triangle, Sub Octave, 5th Harmonic, Organ Draw, LFSR Noise</em>.'),
            ('<strong>Row 3: 17 дѣйствъ DSP</strong>', "<code>&larr;/&rarr;</code> + <strong><code>A+&larr;/&rarr;</code></strong>", '<em>Smooth 3-Tap (Оуглаженїе), Phase Invert (Обращенїе фазы), Normalize (Выравьненїе), Half-Fold (Прѣгибъ полъ-вълны), Octave Up, Bitcrush 4B, Shift Phase (Сдвигъ &plusmn;32), <strong>Undo Last Op (2-кратьный отъмѣнъ)</strong>, Mirror/Sym, Clip/Drive, Time Reverse, Sub-Octave, DC Center, Ring Mod 2X, <strong>Morph &plusmn;1, Morph &plusmn;2, Morph &plusmn;3</strong></em>.'),
            ('<strong>Row 4: 10 чистыхъ вълнъ</strong>', "<code>&larr;/&rarr;</code> + <strong><code>A+&larr;/&rarr;</code></strong>", 'Замѣнꙗѥтъ вьсь свитъкъ 100% чистымь образьцьмь: <em>Clean Sine, Analog Saw, Reverse Saw, Square 50%, Pulse 25%, Pulse 12.5%, Triangle, Organ Draw, LFSR Noise, Silence 0.0</em>.'),
        ],
        "c3_callout": '<strong>Вънѫтрьнїѩ вълны CC0 (<code>WAV 00..16</code>):</strong> <code>00</code> Fairlight Choir &bull; <code>01</code> PPG Bell Wave &bull; <code>02</code> Super Saw Stack &bull; <code>03</code> Vox Formant Aah &bull; <code>04</code> Analog PWM Lead &bull; <code>05</code> Orchestra Hit &bull; <code>06</code> FM Metallic Clav &bull; <code>07</code> Sub Octave Sine &bull; <code>08</code> Detuned SuperSaw &bull; <code>09</code> Chorus Pulse PWM &bull; <code>10</code> Crystal Bell Tine &bull; <code>11</code> Additive Organ &bull; <code>12</code> Ensemble Choir II &bull; <code>13</code> Resonant Filter &bull; <code>14</code> Sub Octave Stack &bull; <code>15</code> Analog Brass II &bull; <code>16</code> Chorus PWM Lead.',
        "c4_hdr": '4. Живый вѣдьць гласъ и съзвучїй',
        "c4_tag": 'Призывъ: PAGE 2 &rarr; [SCALE DETECT] [L/R]',
        "c4_intro": 'Вънимаѥтъ живыѩ оудары изъ <strong>MIDI IN</strong>, <strong><code>start_dual_genesis_studio.py</code></strong> или <strong>Pad 1 / Pad 2</strong> на <strong>четырьстраньный крѫгъ 128-MIDI</strong> и нагъло прорицаѥтъ точьное имѧ съзвучїꙗ и 4 врьхьнѩѧ съвпадаѭщѩѧ гласы (<code>#1 FIT</code> .. <code>#4</code>).',
        "c4_th": ['Дѣйство', 'Кнопка / Клавиша', 'Чьто творитъ'],
        "c4_rows": [
            ('<strong><code>[AUTO]</code> / <code>[LOCK]</code> и очищенїе</strong>', "<strong>A</strong> (<code>A</code>) / <strong>C</strong> (<code>D</code>)", '<strong><code>A</code>:</strong> Прѣключаѥтъ <code>[AUTO]</code> (самочиньнаꙗ смѣна крѫга и гласа) и <code>[LOCK]</code> (гласъ замъкнѫтъ, обновлꙗѭтъ сѧ тъкмо съзвучїꙗ и чинъ). <strong><code>C</code> (<code>C:CLR</code>):</strong> Оутишенїе MIDI и очищенїе 8-гласьнаго крѫга.'),
            ('<strong>Възвратъ къ Тороу</strong>', "<code>Mode+Start</code> &rarr; Page 2", 'Отъврьзите оуставъ (<code>F+Enter</code>) &rarr; <strong><code>PAGE 2</code></strong>, наведите на <strong><code>EXIT DETECT</code></strong> и нажмите <code>&larr;/&rarr;</code>, дабы възвратити сѧ къ Тороу съ загруженымь гласомь <code>#1 FIT</code>.'),
        ],
        "c5_hdr": '5. Станъ Linux MIDI и съпрѧженїе дъвою Mega Drive',
        "c5_tag": "start_dual_genesis_studio.py + vkeybd + aconnectgui",
        "c5_sonic": '<strong>Оустроенїе:</strong> <code>start_dual_genesis_studio.py</code> възбоуждаѥтъ дъва образьца BlastEm (11-гласьный ликъ) или единъ BlastEm въ Linux, съвѧзоуѩ 64-байтьныѩ свитъкы TX/RX въ рабочемь ОЗУ чрѣзъ <code>/proc/&lt;pid&gt;/mem</code> вьсꙗкыѩ 2 мс и вьливая ALSA MIDI (<code>aseqdump</code>) прꙗмо въ <code>RAM_MIDI_FIFO</code>.',
        "c5_th": ['Повелѣнїе / Орѫдїе', 'Оустроенїе и оупотрѣбленїе'],
        "c5_rows": [
            ("<code>python3 start_dual_genesis_studio.py</code>", 'Възбоуждаѥтъ дъва окна BlastEm: <strong>Slave</strong> (справа вьнизъ) и <strong>Master</strong> (слѣва вьврьхъ) (<code>MASTER (TX)</code> + <code>SLAVE (RX)</code>: 1–5 гласы на Master, 6–11 на Slave).'),
            ("<code>--unison</code> / <code>--solo</code> / <code>--link-src all</code>", '<strong><code>--unison</code>:</strong> Оудваꙗѥтъ вьсѧ гласы на обѣ приставы ради мощьнаго съзвучїꙗ. <strong><code>--solo</code>:</strong> Единъ BlastEm съ ALSA MIDI. <strong><code>--link-src all</code>:</strong> Посылаѥтъ и MIDI, и игру съ Pad 1/2 на ведомою приставоу.'),
            ('<strong>Клавирьницѧ USB MIDI и гоусли MIDI</strong>', 'Присоѥдините клавирьницѫ USB-MIDI, синтезаторъ (напр. Roland Boutique JX-03) или <strong>гоусли MIDI</strong> (Roland GK / Fishman / JamOrigin) ради самочиньнаго съвѧзанїꙗ чрѣзъ <code>aconnect -l</code>. На <strong>PAGE 2</strong> ПЗУ изберете <strong><code>MIDI CHAN: ALL (OMNI)</code></strong> дѣлꙗ общѩѧ игры или <strong><code>MIDI MODE: GM MULTI</code></strong>, дабы вьсꙗка стрѫна (MIDI Ch 1..6) имѣла свой гласъ FM и прѣгибъ высоты.'),
            ("<strong><code>vkeybd</code> &amp; <code>aconnectgui</code></strong>", 'Запоустите <strong><code>vkeybd &amp;</code></strong> дѣлꙗ наэкраньныхъ клавишь QWERTY/мыши и <strong><code>aconnectgui &amp;</code></strong> дѣлꙗ зримаго съвѧзанїꙗ <code>Virtual Keyboard</code>, гоуслий MIDI или DAW съ портомь <code>aseqdump</code>. <em>(О подлинномь переходникѣ DE-9, Team Player и 3-жильномь кабелѣ зри Алхимическїй Гримуаръ аппаратьнаго MIDI.)</em>'),
        ],
    },
}


def make_fm_algos_svg(t):
    boxes = []
    for i, (name, route, desc) in enumerate(t["algos"]):
        x = 6 + i * 84
        boxes.append(
            f'<rect x="{x}" y="18" width="80" height="44" rx="4" fill="#F8FAFC" stroke="#94A3B8" stroke-width="1"/>'
            f'<text x="{x+40}" y="29" font-family="DejaVu Sans, Noto Sans CJK JP, DejaVu Sans, sans-serif" font-size="7.2" font-weight="bold" text-anchor="middle" fill="#1E1B4B">{name}</text>'
            f'<text x="{x+40}" y="41" font-family="Liberation Mono, DejaVu Sans Mono, monospace" font-size="6.3" font-weight="bold" text-anchor="middle" fill="#5B21B6">{route}</text>'
            f'<text x="{x+40}" y="53" font-family="DejaVu Sans, Noto Sans CJK JP, DejaVu Sans, sans-serif" font-size="5.3" text-anchor="middle" fill="#475569">{desc}</text>'
        )
    return (
        '<svg width="680" height="67" viewBox="0 0 680 67">'
        '<rect x="1" y="1" width="678" height="65" rx="5" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.1"/>'
        f'<text x="8" y="13" font-family="DejaVu Sans, Noto Sans CJK JP, DejaVu Sans, sans-serif" font-size="7.2" font-weight="bold" fill="#0F172A">{t["fm_svg_title"]}</text>'
        f'{"".join(boxes)}</svg>'
    )


def make_pinwheel_svg(t):
    return (
        '<svg width="680" height="106" viewBox="0 0 680 106" font-family="DejaVu Sans, Noto Sans CJK JP, DejaVu Sans, sans-serif">'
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
body { font-family: "Noto Sans CJK JP", "DejaVu Sans", "DejaVu Sans", DejaVu Sans, sans-serif; color: #0F172A; font-size: 7.9pt; line-height: 1.30; margin: 0; }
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
    parser.add_argument("--lang", choices=sorted(TEXT.keys()), default="ru_ocs", help="Language code (en, ja)")
    args = parser.parse_args()

    html = (
        f'<!DOCTYPE html><html lang="{args.lang}"><head><meta charset="utf-8"><style>{CSS_EDITORS}</style></head>'
        f'<body>{build_editors_pages(args.lang)}</body></html>'
    )
    weasyprint.HTML(string=html).write_pdf(args.output)
    print(f"Generated {args.output} ({args.lang})")


if __name__ == "__main__":
    main()
