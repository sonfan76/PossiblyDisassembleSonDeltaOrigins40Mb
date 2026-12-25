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
    "vik_non": {
        "fm_svg_title": 'TENGING YM2612 ([í svigum] = berandi rǫdd / án sviga = breytir)',
        "algos": [
            ("ALG 0", "1->2->3->[4]", 'Bein keðja FM (lúðrar / kveðandi)'),
            ("ALG 1", "(1+2)->3->[4]", 'Tvífǫld breyting (bassatónn)'),
            ("ALG 2", "(1+(2->3))->[4]", 'Samsíða + keðja (hörpusláttur)'),
            ("ALG 3", "((1->2)+3)->[4]", 'Kvísluð breyting (bjalla / hljómborð)'),
            ("ALG 4", "(1->[2])+(3->[4])", 'Tveir berendr (tvíradda tónn)'),
            ("ALG 5", "1->([2]+[3]+[4])", 'Þrír berendr (strengir)'),
            ("ALG 6", "(1->[2])+[3]+[4]", '1 breytir + 2 hreinir (orgel)'),
            ("ALG 7", "[1]+[2]+[3]+[4]", '4 samsettar raddir (orgel)'),
        ],
        "pw_svg_title": 'Fjórveggja 128-MIDI hringr ok Vǫlva braga í orrostu',
        "pw_top": 'Efri stokkr: MIDI 43..103 (G2..G7)',
        "pw_bot": 'Neðri stokkr: MIDI 127..91 (snúit)',
        "pw_box1_t": 'Hringr síðustu 8 slátta + hreinsun eptir 8.0 sek.',
        "pw_box1_l1": 'Geymir síðustu 8 raddir ok lægsta bassatón;',
        "pw_box1_l2": 'eptir 8.0 sek. þǫgn eða við C:CLR hreinsask',
        "pw_box2_t": 'Hraðr reikningr O(1) af 4,096 spjǫldum DetScaleLUT',
        "pw_box2_l1": 'Af ǫllum 60 brǫgum &#215; 12 rótum velr 4 efstu',
        "pw_box2_l2": '(samhljóð +32, tómt &#8722;12, rangt &#8722;48 + rót/fimmt)',
        "pw_box3_t": 'Innbyggð vǫlva 20 hljóma (DetChordTable)',
        "pa_title": 'ᛅᛋᛅ᛬ᛋᛘᛁᚦᛁᛅ • INNBYGGÐAR SMIÐJUR SKÁLDSINS OK VǪLVA BRAGA',
        "pa_sub": 'Standandi 24-banda harpa ok hljómborð &bull; 4-op YM2612 FM-smiðja ok geymslur USR RAM',
        "pa_badge": 'SMIÐJA SKÁLDSINS A',
        "c1_hdr": '1. ᚼᛅᚱᛒᛅ᛬ᛒᚱᛅᚴᛅ • Standandi 24-banda harpa ok hljómborð',
        "c1_tag": 'Kall: flipi INST &rarr; GUITAR ATLAS [L/R]',
        "c1_intro": 'Ristir núverandi brag eða þrep rúnakeflis á efri <strong>tvíoktávu hljómborðsstokk</strong> (línur 1–2) ok <strong>standandi 24-banda háls</strong> (línur 3–27). Hefr þríþrepa skugga bandatalna (<code>0..24</code>), perlumerki banda (<code>3, 5, 7, 9, 12, 15, 17, 19, 21, 24</code>), hringi opinna strengja ok jafngild rúnanǫfn (t.d. <code>E F Fb G Ab B C</code>).',
        "c1_th1": ['Verk', 'Hnappur / Lykill', 'Hvat gerisk í hǫrpuskránni'],
        "c1_rows1": [
            ('<strong>C</strong> <em>(stutt)</em>', "Pad 1 C (<code>D</code>)", 'Skiptir um strengjafjǫlda ok stillingu hálsins: <strong><code>6-STR</code></strong> (E2-A2-D3-G3-B3-E4) &rarr; <strong><code>8-STR</code></strong> (F#1-B1-E2-A2-D3-G3-B3-E4) &rarr; <strong><code>5-BASS</code></strong> (B0-E1-A1-D2-G2) &rarr; <strong><code>4-BASS</code></strong> (E1-A1-D2-G2).'),
            ('<strong>Ǫrvar &larr;/&rarr; / &uarr;/&darr;</strong>', 'Kross Pad 1 (<code>Ǫrvar</code>)', 'Flettir ǫllum 60 brǫgum í rǫð (<code>&larr;/&rarr;</code>), eða stekkr &plusmn;7 bragir ok í 80 rúnakefli (<code>&uarr;/&darr;</code>), ok endurristir hálsinn jafnskjótt.'),
            ('<strong>Sláttur ok strengjatog</strong>', "X/Y/Z + Pad 2 + B/C", 'Slær þrep bragsins í orrostu með strengjatogi (<code>B</code>) eða niðursteypu (<code>C</code>), ok kveikir jafnskjótt á ǫllum viðeigandi bǫndum ok lyklum.'),
            ('<strong>Start</strong> / <strong>Útganga</strong>', "<code>Enter</code> / <code>F+Enter</code>", '<strong><code>Start</code></strong> hleypir sjálfvirkri rás eptir bragnum upp ok niðr hálsinn. Til at hverfa aptr til Tórus-hringsins vel <code>Mode+Start</code> &rarr; <strong><code>INST</code></strong> &rarr; <strong><code>TORUS VIEW [L/R]</code></strong>.'),
        ],
        "c1_th2": ['Lǫg hǫrpuskrár (Page 3)', 'Valdir hættir ok gagn í verki'],
        "c1_rows2": [
            ("<strong><code>FRETBOARD</code> / <code>FRET COLOR</code></strong>", 'Skiptir milli <code>FLAT</code> (slétts háls) ok <code>SCALLOPED</code> (úthǫggvins háls með skugga). <code>AUTO (WOOD)</code> (rósaviðr á sléttum, íbenholt á úthǫggnum), <code>ROSEWOOD</code>, <code>EBONY</code> eða <code>SCALE TINT</code> (þrílitun eptir oktávum).'),
            ("<strong><code>PIANO KEYS</code> &amp; <code>FRET NUMS</code></strong>", 'Lyklarnir veljask úr <code>CLASSIC</code> (hvítir/svartir), <code>CLEAR KEYS</code> (jafnt ljós) eða <code>ALL BLACK</code>. Bandatǫlur: <code>OCTAVE SHADE</code> (3 ljósþrep), <code>ALL WHITE</code>, <code>ALL GREY</code> eða <code>HIDDEN</code>.'),
            ("<strong><code>NOTE MATCH</code> &amp; <code>SCALE DOTS</code></strong>", '<code>ALL OCTAVES</code> kveikir á ǫllum oktávum slegins tóns yfir ǫll 24 bǫnd; <code>EXACT PITCH</code> kveikir aðeins á sǫmu MIDI-hæð. Skiptir milli <code>SHOW SCALE</code> ok <strong><code>BLIND</code></strong> (felr rúnadoppur til blindrar eyrna- ok handaræfingar).'),
        ],
        "c2_hdr": '2. ᚴᛅᛚᛏᚱᛅ᛬ᛋᛘᛁᚦᛁᛅ • 4-Operator YM2612 FM-smiðja ok geymslur USR RAM',
        "c2_tag": 'Kall: flipi INST &rarr; FM SYNTH ED [L/R]',
        "c2_intro": 'Lifandi smiðja 4-op FM-radda með tengimynd <code>ALGO ROUTING</code>, heildarlǫgum <code>ALG / FB / AMS / FMS</code>, smiðjutaflu <code>OP1..OP4</code> ok ræmu grannradda (<code>-2 / -1</code> ok <code>+1 / +2</code>).',
        "c2_th1": ['Smíðaskref', 'Hnappur / Lykill', 'Hvernig hamarrinn slær í smiðjunni'],
        "c2_rows1": [
            ('<strong>Skoðunarháttr (Row 0)</strong>', "<code>&uarr;/&darr;</code> (+<code>A</code>/<code>Mode</code>)", 'Flettir raddatǫlum í samræmi við <code>[GTR]</code>/<code>[PNO]</code> (&plusmn;1, +<code>A</code> = &plusmn;10, +<code>Mode</code> = &plusmn;100, +<code>A+Mode</code> = &plusmn;1,000) með tafarlausri hljóðprófun.', "c1"),
            ('<strong>Læstr smíðaháttr</strong>', '<strong>A</strong> (<code>A</code>) eða <strong>&rarr;</strong>', 'Læsir inn í línur 1–13. <code>&uarr;/&darr;</code> velr línu, <code>&larr;/&rarr;</code> velr dálk (<code>ALG..FMS</code> eða <code>OP1..OP4</code>). Haltu <strong><code>A + &larr;/&rarr;</code></strong> til at breyta gildi (í <code>TL</code> með <code>Mode</code> = &plusmn;10). <strong><code>B</code></strong> (<code>S</code>) eða skrun tvisvar út yfir endann lýkr upp lásnum.', "c1"),
            ('<strong>Duldar geymur USR ok afritun</strong>', "<code>$FF0300..$FF1DFF</code>", 'Þá er þú smíðar úr ROM-rǫdd, afritask hún sjálfkrafa í skrifanlegt vinnuminni <strong><code>USR 000..127</code></strong> (óskemmandi Copy-on-Edit). Lína 12 <strong><code>COPY FROM [GTR]/[PNO]</code></strong> (<code>A + &larr;/&rarr;</code>) sækir hvaða rǫdd sem er; lína 13 <strong><code>USR BANK</code></strong> skiptir milli ROM/USR.', "cb"),
            ('<strong>Prófun ok útganga</strong>', 'Tónahnappar / <code>Mode+Start</code>', 'Sláðu hvenær sem er <code>X/Y/Z</code> + Pad 2 til prófunar eða <strong><code>Start</code></strong> (<code>Enter</code>) til rásar eptir bragnum. <strong><code>Mode + Start</code></strong> (<code>F + Enter</code>) gengr út ok varðveitir nýsmíðaða <code>USR</code> rǫdd.', "c1"),
        ],
        "c2_th2": ['Lǫg', 'Mǫrk', 'Afl YM2612 ok ráð járnsmiðsins'],
        "c2_rows2": [
            ("<strong><code>ALG</code> / <code>FB</code></strong>", "<code>0..7</code> / <code>0..7</code>", '<strong>Algóriþmi:</strong> Skipan tenginga berenda ok breyta (sjá mynd at neðan). <strong>Aptrkast (FB):</strong> Sjálfsbreyting Op1 (<code>0</code> = hrein bára, <code>5..7</code> = hvasst sagblað ok eirlúðr).'),
            ("<strong><code>AMS</code> / <code>FMS</code></strong>", "<code>0..3</code> / <code>0..7</code>", '<strong>Næmi LFO:</strong> Dýpt styrkskjálfta (tremolo) ok tónskjálfta (vibrato) frá vélbúnaðar-LFO YM2612 þá er <code>LFO VIBRATO</code> eða <code>Mode</code> sveifla er virk.'),
            ("<strong><code>MUL</code> / <code>DT</code></strong>", "<code>0..15</code> / <code>-3..+3</code>", '<strong>Margfaldari (MUL):</strong> Hlutfall yfirtóna (<code>0</code> = 0.5&times; undiroktáva, <code>1..15</code> = 1&times;..15&times;). <strong>Afstilling (DT):</strong> Fín tónskekkja til kórsþykktar (<code>-3..+3</code>).'),
            ("<strong><code>TL</code> / <code>RS</code></strong>", "<code>0..127</code> / <code>0..3</code>", '<strong>Heildarafl (TL):</strong> Dempun (<code>0</code> = fullt afl, <code>127</code> = þǫgn; á beranda stýrir þetta styrk, á breyti skerpu yfirtóna). <strong>Hraðakvarði (RS):</strong> Hraðari hjúpr á háum tónum.'),
            ("<strong><code>AR/D1R/D2R</code></strong>", "<code>0..31</code> / <code>0..15</code>", '<strong>Hraði hjúpsins:</strong> <code>AR</code> = hversu hart slátturinn ríss (<code>31</code> = snöggt högg); <code>D1R</code> = fyrsta fall niðr at <code>SL</code>; <code>D2R</code> = annað fall (<code>0</code> = jafn orgel-haldtónn).'),
            ("<strong><code>SL/RR/AM</code></strong>", "<code>0..15</code> / <code>0..1</code>", '<strong><code>SL</code>:</strong> Haldþrep (<code>0</code> = fullt hald, <code>15</code> = þǫgn); <strong><code>RR</code>:</strong> Hraði slokknunar eptir at lykli er sleppt; <strong><code>AM</code>:</strong> Tengir LFO-styrkskjálfta við þenna smið.'),
        ],
        "pb_title": 'ᛒᛅᚱᚢ᛬ᛋᛘᛁᚦᛁᛅ • WAV-SMIÐJA, VǪLVA BRAGA OK LINUX MIDI',
        "pb_sub": '1,024-sýna Z80 bǫrusjá &bull; 128-MIDI Vǫlva braga &bull; start_dual_genesis_studio.py, vkeybd ok aconnectgui',
        "pb_badge": 'SMIÐJA SKÁLDSINS B',
        "c3_hdr": '3. ᛒᛅᚱᚢ᛬ᛋᛁᛅ • WAV-bǫrusmiðja á 1,024 sýnum',
        "c3_tag": 'Kall: flipi INST &rarr; WAV SYNTH ED [L/R]',
        "c3_intro": 'Ristir ok breytir bǫrutǫflum Z80 DAC beint á <strong>304&times;120 bǫrusjá</strong> (<code>X: 0..303</code> &rarr; <code>1,024 sýni</code>, <code>Y: 2..253</code>, <code>128 = miðás 0.0</code>) með smámyndum grannbára (<code>-5..-1</code> / <code>+1..+5</code>). Við fyrstu breytingu afritask hún sjálfkrafa í <strong><code>USR WAV 00..30</code></strong> (<code>$FF2000</code>) ok flyzk jafnskjótt í Z80 SRAM (<code>$A00B00</code>). Þrýst <strong><code>A</code></strong>/<strong><code>&rarr;</code></strong> til at læsa inn ok <strong><code>&uarr;/&darr;</code></strong> til at velja línur 1–4:',
        "c3_th": ['Lína / Háttr', 'Hnappur / Lykill', 'Ristitól, bǫrublandarar ok DSP-galdrar'],
        "c3_rows": [
            ('<strong>Row 1: Ristill ok bein lína</strong>', "<code>A+&uarr;/&darr;/&larr;/&rarr;</code>, <code>Mode+A</code>", '<strong><code>&larr;/&rarr;</code>:</strong> Fœrir X-bendil (með <code>Mode</code> = &plusmn;8px stǫkk). <strong><code>A+&uarr;/&darr;</code>:</strong> Frjáls ristill (&plusmn;8); <strong><code>A+&larr;/&rarr;</code>:</strong> Samfelld dráttarlína; <strong><code>Mode+A+&uarr;/&darr;</code>:</strong> 5-dálka kósínus-pensill; <strong><code>Mode+A</code> (2&times;):</strong> Bein lína milli tveggja punkta (<code>L:XXX</code> upphaf &rarr; tenging).'),
            ('<strong>Row 2: 10 bǫrublandarar</strong>', "<code>&larr;/&rarr;</code> + <strong><code>A+&larr;/&rarr;</code></strong>", 'Blandar 10 yfirtónabǫrum í &plusmn;25% þrepum (<code>A+&rarr;</code> leggur við, <code>A+&larr;</code> dregr frá): <em>Sine Wave, Saw Wave, Rev Saw, Square 50%, Pulse 25%, Triangle, Sub Octave, 5th Harmonic, Organ Draw, LFSR Noise</em>.'),
            ('<strong>Row 3: 17 DSP-galdrar</strong>', "<code>&larr;/&rarr;</code> + <strong><code>A+&larr;/&rarr;</code></strong>", '<em>Smooth 3-Tap (Sléttun), Phase Invert (Fasasnúningr), Normalize (Jafning), Half-Fold (Hálfbǫrubrot), Octave Up, Bitcrush 4B, Shift Phase (Fasafœrsla &plusmn;32), <strong>Undo Last Op (Tvífalt aptrkall)</strong>, Mirror/Sym, Clip/Drive, Time Reverse, Sub-Octave, DC Center, Ring Mod 2X, <strong>Morph &plusmn;1, Morph &plusmn;2, Morph &plusmn;3</strong></em>.'),
            ('<strong>Row 4: 10 hreinar bǫrur</strong>', "<code>&larr;/&rarr;</code> + <strong><code>A+&larr;/&rarr;</code></strong>", 'Skiptir út ǫllu geyminu fyrir 100% hreina grunnbǫru: <em>Clean Sine, Analog Saw, Reverse Saw, Square 50%, Pulse 25%, Pulse 12.5%, Triangle, Organ Draw, LFSR Noise, Silence 0.0</em>.'),
        ],
        "c3_callout": '<strong>Innbyggðar CC0-bǫrur (<code>WAV 00..16</code>):</strong> <code>00</code> Fairlight Choir &bull; <code>01</code> PPG Bell Wave &bull; <code>02</code> Super Saw Stack &bull; <code>03</code> Vox Formant Aah &bull; <code>04</code> Analog PWM Lead &bull; <code>05</code> Orchestra Hit &bull; <code>06</code> FM Metallic Clav &bull; <code>07</code> Sub Octave Sine &bull; <code>08</code> Detuned SuperSaw &bull; <code>09</code> Chorus Pulse PWM &bull; <code>10</code> Crystal Bell Tine &bull; <code>11</code> Additive Organ &bull; <code>12</code> Ensemble Choir II &bull; <code>13</code> Resonant Filter &bull; <code>14</code> Sub Octave Stack &bull; <code>15</code> Analog Brass II &bull; <code>16</code> Chorus PWM Lead.',
        "c4_hdr": '4. ᚢᛅᛚᚢᛅ᛬ᛒᚱᛅᚴᛅ • Lifandi Vǫlva braga ok hljóma',
        "c4_tag": 'Kall: PAGE 2 &rarr; [SCALE DETECT] [L/R]',
        "c4_intro": 'Hlýðir á lifandi slátt frá <strong>MIDI IN</strong>, <strong><code>start_dual_genesis_studio.py</code></strong> eða <strong>Pad 1 / Pad 2</strong> inn í <strong>fjórveggja 128-MIDI hringinn</strong> ok spáir jafnskjótt sǫnnu nafni hljómsins ok 4 efstu brǫgum (<code>#1 FIT</code> .. <code>#4</code>).',
        "c4_th": ['Verk', 'Hnappur / Lykill', 'Hvat gerisk'],
        "c4_rows": [
            ('<strong><code>[AUTO]</code> / <code>[LOCK]</code> ok hreinsun</strong>', "<strong>A</strong> (<code>A</code>) / <strong>C</strong> (<code>D</code>)", '<strong><code>A</code>:</strong> Skiptir milli <code>[AUTO]</code> (sjálfvirk breyting umgjarðar ok brags) ok <code>[LOCK]</code> (bragrinn er læstr, aðeins hljómar ok rǫð uppfærask). <strong><code>C</code> (<code>C:CLR</code>):</strong> MIDI-þǫgn ok hreinsun 8-tóna hringsins.'),
            ('<strong>Aptrhvarf til Tórus-hrings</strong>', "<code>Mode+Start</code> &rarr; Page 2", 'Opnaðu lǫg (<code>F+Enter</code>) &rarr; <strong><code>PAGE 2</code></strong>, fœr bendil á <strong><code>EXIT DETECT</code></strong> ok þrýst <code>&larr;/&rarr;</code> til at hverfa aptr til Tórus-hrings með <code>#1 FIT</code> braginum hlǫðnum.'),
        ],
        "c5_hdr": '5. ᛚᛁᚾᚢᚴᛋ᛬ᛋᛘᛁᚦᛁᛅ • Linux MIDI smiðja ok tvennra Mega Drive bandalag',
        "c5_tag": "start_dual_genesis_studio.py + vkeybd + aconnectgui",
        "c5_sonic": '<strong>Skipan:</strong> <code>start_dual_genesis_studio.py</code> vekr tvær BlastEm-vélar (11-radda fjölrǫddun) eða eina á Linux, tengir 64-bæta TX/RX geymur í vinnuminni um <code>/proc/&lt;pid&gt;/mem</code> á 2 ms fresti ok hellir ALSA MIDI (<code>aseqdump</code>) beint í <code>RAM_MIDI_FIFO</code>.',
        "c5_th": ['Boð / Tól', 'Skipan ok notkun'],
        "c5_rows": [
            ("<code>python3 start_dual_genesis_studio.py</code>", 'Vekr tvá BlastEm-glugga: <strong>Slave</strong> (neðst til hægri) + <strong>Master</strong> (efst til vinstri) (<code>MASTER (TX)</code> + <code>SLAVE (RX)</code>: raddir 1–5 á Master, 6–11 á Slave).'),
            ("<code>--unison</code> / <code>--solo</code> / <code>--link-src all</code>", '<strong><code>--unison</code>:</strong> Tvífaldar alla tóna á báðar vélar til þykks heróps. <strong><code>--solo</code>:</strong> Einn BlastEm-gluggi með ALSA MIDI. <strong><code>--link-src all</code>:</strong> Sendir bæði MIDI ok Pad 1/2 slátt yfir á Slave.'),
            ('<strong>USB MIDI hljómborð ok MIDI-harpa</strong>', 'Tengdu USB-MIDI hljómborð, hljóðgervil (Roland Boutique JX-03) eða <strong>MIDI-hǫrpu</strong> (Roland GK / Fishman / JamOrigin) til sjálfvirkrar tengingar um <code>aconnect -l</code>. Vel á <strong>PAGE 2</strong> í ROM <strong><code>MIDI CHAN: ALL (OMNI)</code></strong> til almennrar fjölrǫddunar eða <strong><code>MIDI MODE: GM MULTI</code></strong> til at gefa hverjum streng (MIDI Ch 1..6) eigin FM-rǫdd ok strengjatog.'),
            ("<strong><code>vkeybd</code> &amp; <code>aconnectgui</code></strong>", 'Keyr <strong><code>vkeybd &amp;</code></strong> fyrir QWERTY/músar-hljómborð á skjá ok <strong><code>aconnectgui &amp;</code></strong> til at tengja sýnilega <code>Virtual Keyboard</code>, MIDI-hǫrpu eða DAW við <code>aseqdump</code>. <em>(Um raunverulegt DE-9 tengi, Team Player ok 3-þráða krossstreng sjá Rúnastein Járn-MIDI.)</em>'),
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
    parser.add_argument("--lang", choices=sorted(TEXT.keys()), default="vik_non", help="Language code (en, ja)")
    args = parser.parse_args()

    html = (
        f'<!DOCTYPE html><html lang="{args.lang}"><head><meta charset="utf-8"><style>{CSS_EDITORS}</style></head>'
        f'<body>{build_editors_pages(args.lang)}</body></html>'
    )
    weasyprint.HTML(string=html).write_pdf(args.output)
    print(f"Generated {args.output} ({args.lang})")


if __name__ == "__main__":
    main()
