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
    "de_arch": {
        "fm_svg_title": 'YM2612 Algorithmen-Tafel ([Klammern] = hörbare Träger / ohne = Modulatoren)',
        "algos": [
            ("ALG 0", "1->2->3->[4]", 'Reihen-FM (Horn/Leitton)'),
            ("ALG 1", "(1+2)->3->[4]", 'Doppelmod (Synth/Baß)'),
            ("ALG 2", "(1+(2->3))->[4]", 'Neben+Reihe (Zupfton)'),
            ("ALG 3", "((1->2)+3)->[4]", 'Gabelmod (Glocke/E-Pno)'),
            ("ALG 4", "(1->[2])+(3->[4])", '2 Träger (Doppelklang)'),
            ("ALG 5", "1->([2]+[3]+[4])", '3 Träger (Streicher)'),
            ("ALG 6", "(1->[2])+[3]+[4]", '1 Mod+2 Sinus (Orgel)'),
            ("ALG 7", "[1]+[2]+[3]+[4]", '4-Op-Summe (Orgel)'),
        ],
        "pw_svg_title": 'Vierseitige 128-MIDI-Kranzclaviatur &amp; lebendiger Erkennungsgang',
        "pw_top": 'Oben: MIDI 43..103 (G2..G7)',
        "pw_bot": 'Unten: MIDI 127..91 (umgekehrt)',
        "pw_box1_t": '8-Anschlag-Ringspeicher + 8,0s Selbstlöschung',
        "pw_box1_l1": 'Verfolgt die letzten 8 Anschläge sambt tiefstem Baßton;',
        "pw_box1_l2": 'Löscht selbsttätig nach 8,0s Stille oder C:CLR',
        "pw_box2_t": 'O(1) 4.096-Einträge DetScaleLUT Schnellwertung',
        "pw_box2_l1": 'Prüft alle 60 Tonleitern &#215; 12 Grundtöne auff die 4 besten Treffer',
        "pw_box2_l2": '(Treffer +32, ungenutzt &#8722;12, fremd &#8722;48 + Baß-/Quint-Zuschlag)',
        "pw_box3_t": 'Eingebauter 20-Akkordarten-Erkenner (DetChordTable)',
        "pa_title": 'Eingebaute Werkstatt-Schreiber &amp; Schautafeln',
        "pa_sub": 'Aufrechte 24-Bund Lauten- &amp; Claviertafel &bull; 4-Op YM2612 FM-Schreiber, Operatoren-Gitter &amp; USR RAM-Bank',
        "pa_badge": 'Werkstatt-Schreiber A',
        "c1_hdr": '1. Aufrechte 24-Bund Lauten- &amp; Claviertafel',
        "c1_tag": 'Auffruf: INST-Reiter &rarr; GUITAR ATLAS [L/R]',
        "c1_intro": 'Zeichnet die gewählte Tonleiter oder Lehrbuch-Stufe zugleich auff eyn <strong>zweyoktaviges Clavierband</strong> (Zeilen 1–2) vnd eyn <strong>auffrechtes 24-Bund-Griffbrett</strong> (Zeilen 3–27). Mit dreystufig getönten Bundziffern (<code>0..24</code>), Perlmutter-Marken (Bünde <code>3, 5, 7, 9, 12, 15, 17, 19, 21, 24</code>), Leersaiten-Ringen vnd enharmonischer Schreybweise (z. B. <code>E F Fb G Ab B C</code>).',
        "c1_th1": ['Handgriff', 'Knopf / Taste', 'Wirckung in der Lautentafel'],
        "c1_rows1": [
            ('<strong>C</strong> <em>(kurz)</em>', "Pad 1 C (<code>D</code>)", 'Wechselt Saitenzahl vnd Stimmung reyhum: <strong><code>6-STR</code></strong> (E2-A2-D3-G3-B3-E4) &rarr; <strong><code>8-STR</code></strong> (F#1-B1-E2-A2-D3-G3-B3-E4) &rarr; <strong><code>5-BASS</code></strong> (B0-E1-A1-D2-G2) &rarr; <strong><code>4-BASS</code></strong> (E1-A1-D2-G2).'),
            ('<strong>Kreuz &larr;/&rarr; / &uarr;/&darr;</strong>', 'Pad 1 Kreuz (<code>Pfeile</code>)', 'Schaltet durch alle 60 Tonleitern (<code>&larr;/&rarr;</code>) oder springt um &plusmn;7 Tonleitern bzw. ins 80-Stücke-Lehrbuch (<code>&uarr;/&darr;</code>), während das Griffbrett sich augenblicklich neu zeichnet.'),
            ('<strong>Anschlagen &amp; Ziehen</strong>', "X/Y/Z + Pad 2 + B/C", 'Spielt Tonstufen lebendig sambt Saitenziehen (<code>B</code>) oder Sturzflug (<code>C</code>) vnd erleuchtet alle passenden Bünde vnd Claviertasten.'),
            ('<strong>Start</strong> / <strong>Verlassen</strong>', "<code>Enter</code> / <code>F+Enter</code>", '<strong><code>Start</code></strong> spielt eynen selbsttätigen Lauf über das Griffbrett. Zurück zum Torusring über <code>Mode+Start</code> &rarr; <strong><code>INST</code></strong> &rarr; <strong><code>TORUS VIEW [L/R]</code></strong>.'),
        ],
        "c1_th2": ['Ansichts-Wahl der Tafel (Page 3)', 'Wählbare Arten &amp; praktischer Nutzen'],
        "c1_rows2": [
            ("<strong><code>FRETBOARD</code> / <code>FRET COLOR</code></strong>", 'Wechselt zwischen <code>FLAT</code> (glatt) vnd <code>SCALLOPED</code> (ausgekehltes Griffbrett). <code>AUTO (WOOD)</code> (Palisander bey glatt / Ebenholz bey ausgekehlt), <code>ROSEWOOD</code>, <code>EBONY</code> oder <code>SCALE TINT</code> (dreyfarbige Oktav-Tönung).'),
            ("<strong><code>PIANO KEYS</code> &amp; <code>FRET NUMS</code></strong>", 'Claviertasten wählen <code>CLASSIC</code> (weiß/schwarz), <code>CLEAR KEYS</code> (hell) oder <code>ALL BLACK</code>. Bundziffern zeigen <code>OCTAVE SHADE</code> (3 Helligkeiten), <code>ALL WHITE</code>, <code>ALL GREY</code> oder <code>HIDDEN</code>.'),
            ("<strong><code>NOTE MATCH</code> &amp; <code>SCALE DOTS</code></strong>", '<code>ALL OCTAVES</code> erleuchtet jede Oktave des gespielten Tons über alle 24 Bünde; <code>EXACT PITCH</code> nur die genaue MIDI-Tonhöhe. Wechselt zwischen <code>SHOW SCALE</code> vnd <strong><code>BLIND</code></strong> (verbirgt Tonpunkte zur Gehör- vnd Griffbrettübung).'),
        ],
        "c2_hdr": '2. Vier-Operator YM2612 FM-Schreiber &amp; USR RAM-Bank',
        "c2_tag": 'Auffruf: INST-Reiter &rarr; FM SYNTH ED [L/R]',
        "c2_intro": 'Lebendiger 4-Operator-FM-Klangschreiber mit anschaulichem <code>ALGO ROUTING</code>-Bild, Hauptreglern für <code>ALG / FB / AMS / FMS</code>, Operatoren-Gitter <code>OP1..OP4</code> vnd Nachbarklang-Leiste (<code>-2 / -1</code> vnd <code>+1 / +2</code>).',
        "c2_th1": ['Arbeitsschritt', 'Knopf / Taste', 'Handhabung im Schreiber'],
        "c2_rows1": [
            ('<strong>Blättern (Zeile 0)</strong>', "<code>&uarr;/&darr;</code> (+<code>A</code>/<code>Mode</code>)", 'Blättert durch die Klangnummern im Gleichklang mit <code>[GTR]</code>/<code>[PNO]</code> (&plusmn;1, +<code>A</code> = &plusmn;10, +<code>Mode</code> = &plusmn;100, +<code>A+Mode</code> = &plusmn;1.000) zum sofortigen Anhören.', "c1"),
            ('<strong>Einrasten &amp; Bearbeiten</strong>', '<strong>A</strong> (<code>A</code>) oder <strong>&rarr;</strong>', 'Rastet in Zeilen 1–13 eyn. <code>&uarr;/&darr;</code> wählt die Zeile, <code>&larr;/&rarr;</code> die Spalte (<code>ALG..FMS</code> oder <code>OP1..OP4</code>). Halte <strong><code>A + &larr;/&rarr;</code></strong> zum Ändern der Werte (<code>Mode</code> macht &plusmn;10 bey <code>TL</code>). <strong><code>B</code></strong> (<code>S</code>) oder zweymaliges Überlaufen oben/unten löst die Sperre.', "c1"),
            ('<strong>Geyster-USR-Fächer &amp; Kopie</strong>', "<code>$FF0300..$FF1DFF</code>", 'Jede Änderung an eynem ROM-Klang kopiert diesen selbsttätig in eyn beschreybbares Arbeitsfach <strong><code>USR 000..127</code></strong> (unversehrtes Kopieren bey Änderung). Zeile 12 <strong><code>COPY FROM [GTR]/[PNO]</code></strong> (<code>A + &larr;/&rarr;</code>) holt jeden Klang herüber; Zeile 13 <strong><code>USR BANK</code></strong> wechselt zwischen ROM vnd USR.', "cb"),
            ('<strong>Anhören &amp; Verlassen</strong>', 'Tonknöpfe / <code>Mode+Start</code>', 'Spiele jederzeit mit <code>X/Y/Z</code> + Pad 2 oder drücke <strong><code>Start</code></strong> (<code>Enter</code>) für eynen Tonleiterlauf. Verlasse den Schreiber mittels <strong><code>Mode + Start</code></strong> (<code>F + Enter</code>), wobei deyn <code>USR</code>-Klang erhalten bleibt.', "c1"),
        ],
        "c2_th2": ['Stellgröße', 'Bereich', 'YM2612-Klangbau &amp; Meister-Ratschläge'],
        "c2_rows2": [
            ("<strong><code>ALG</code> / <code>FB</code></strong>", "<code>0..7</code> / <code>0..7</code>", '<strong>Algorithmus:</strong> Verschaltung von Trägern vnd Modulatoren (siehe Tafel unten). <strong>Rückkopplung:</strong> Selbstmodulation von Op1 (<code>0</code> = reiner Sinus, <code>5..7</code> = kräftiger Sägezahn/Blechbläser).'),
            ("<strong><code>AMS</code> / <code>FMS</code></strong>", "<code>0..3</code> / <code>0..7</code>", '<strong>LFO-Empfindlichkeit:</strong> Tiefe von Lautstärke-Zittern (Tremolo) vnd Tonhöhen-Beben (Vibrato) durch den YM2612-LFO bey <code>LFO VIBRATO</code> oder <code>Mode</code>-Wah.'),
            ("<strong><code>MUL</code> / <code>DT</code></strong>", "<code>0..15</code> / <code>-3..+3</code>", '<strong>Vervielfacher:</strong> Oberton-Verhältnis (<code>0</code> = 0,5&times; Unteroktave, <code>1..15</code> = 1&times;..15&times;). <strong>Verstimmung:</strong> Feyne Schwebung für Fülle vnd Chorwirckung (<code>-3..+3</code>).'),
            ("<strong><code>TL</code> / <code>RS</code></strong>", "<code>0..127</code> / <code>0..3</code>", '<strong>Gesamtpegel:</strong> Dämpfung (<code>0</code> = volle Stärke, <code>127</code> = Stille; steuert Lautstärke bey Trägern oder Obertonschärfe bey Modulatoren). <strong>Tonhöhen-Steilheit:</strong> Beschleunigt Hüllkurven bey hohen Tönen.'),
            ("<strong><code>AR/D1R/D2R</code></strong>", "<code>0..31</code> / <code>0..15</code>", '<strong>Hüllkurven-Zeiten:</strong> <code>AR</code> = Einschwinggeschwindigkeit (<code>31</code> = augenblicklich); <code>D1R</code> = Abfall bis zum Haltepegel; <code>D2R</code> = zweyter Abfall (<code>0</code> = Orgel-Dauerton).'),
            ("<strong><code>SL/RR/AM</code></strong>", "<code>0..15</code> / <code>0..1</code>", '<strong><code>SL</code>:</strong> Haltepegel-Schwelle (<code>0</code> = voll gehalten, <code>15</code> = stumm); <strong><code>RR</code>:</strong> Abklinggeschwindigkeit nach Loslassen; <strong><code>AM</code>:</strong> Schaltet das LFO-Tremolo für diesen Operator eyn.'),
        ],
        "pb_title": 'WAV-Wellenschreiber, Tonleiter-Erkenner &amp; Linux-MIDI-Werkstatt',
        "pb_sub": '1.024-Stufen Z80-Wellenschau &bull; 128-MIDI-Tonleiter-Erkenner &bull; start_dual_genesis_studio.py, vkeybd &amp; aconnectgui',
        "pb_badge": 'Werkstatt-Schreiber B',
        "c3_hdr": '3. 1.024-Stufen WAV-Wellenschreiber',
        "c3_tag": 'Auffruf: INST-Reiter &rarr; WAV SYNTH ED [L/R]',
        "c3_intro": 'Zeichnet vnd formt Z80-DAC-Wellentafeln unmittelbar über eyn <strong>304&times;120 Schaubild</strong> (<code>X: 0..303</code> &rarr; <code>1.024 Stufen</code>, <code>Y: 2..253</code>, <code>128 = 0,0 Mittellinie</code>) sambt 10 Nachbar-Vorschauen (<code>-5..-1</code> / <code>+1..+5</code>). Kopiert Rom-Wellen bey der ersten Änderung selbsttätig nach <strong><code>USR WAV 00..30</code></strong> (<code>$FF2000</code>) vnd lädt sie sofort ins Z80-SRAM (<code>$A00B00</code>). Raste mit <strong><code>A</code></strong>/<strong><code>&rarr;</code></strong> eyn vnd wähle Zeilen 1–4 mit <strong><code>&uarr;/&darr;</code></strong>:',
        "c3_th": ['Zeile / Art', 'Knopf / Taste', 'Zeichenwerkzeuge, Wellenformer &amp; DSP-Künste'],
        "c3_rows": [
            ('<strong>Zeile 1: Zeichen- &amp; Linienwerkzeug</strong>', "<code>A+&uarr;/&darr;/&larr;/&rarr;</code>, <code>Mode+A</code>", '<strong><code>&larr;/&rarr;</code>:</strong> X-Zeiger bewegen (<code>Mode</code> halten springt &plusmn;8 Spalten). <strong><code>A+&uarr;/&darr;</code>:</strong> Freyhand-Stift (&plusmn;8); <strong><code>A+&larr;/&rarr;</code>:</strong> Durchgezogener Strich; <strong><code>Mode+A+&uarr;/&darr;</code>:</strong> 5-Spalten-Cosinuspinsel; <strong><code>Mode+A</code> (2&times;):</strong> Zweypunkt-Gerade (<code>L:XXX</code> Anker setzen &rarr; verbinden).'),
            ('<strong>Zeile 2: 10 Wellenformer</strong>', "<code>&larr;/&rarr;</code> + <strong><code>A+&larr;/&rarr;</code></strong>", 'Mischt 10 Obertonformen in &plusmn;25%-Schritten hinzu (<code>A+&rarr;</code> addiert, <code>A+&larr;</code> subtrahiert): <em>Sine Wave, Saw Wave, Rev Saw, Square 50%, Pulse 25%, Triangle, Sub Octave, 5th Harmonic, Organ Draw, LFSR Noise</em>.'),
            ('<strong>Zeile 3: 17 DSP-Verwandlungen</strong>', "<code>&larr;/&rarr;</code> + <strong><code>A+&larr;/&rarr;</code></strong>", '<em>Smooth 3-Tap, Phase Invert, Normalize, Half-Fold, Octave Up, Bitcrush 4B, Shift Phase (&plusmn;32), <strong>Undo Last Op (zweyfacher Widerruf)</strong>, Mirror/Sym, Clip/Drive, Time Reverse, Sub-Octave, DC Center, Ring Mod 2X, <strong>Morph &plusmn;1, Morph &plusmn;2, Morph &plusmn;3</strong></em>.'),
            ('<strong>Zeile 4: 10 Grundwellen-Erzeuger</strong>', "<code>&larr;/&rarr;</code> + <strong><code>A+&larr;/&rarr;</code></strong>", 'Ersetzt den Speicher durch eyn 100% reines Grundmuster: <em>Clean Sine, Analog Saw, Reverse Saw, Square 50%, Pulse 25%, Pulse 12.5%, Triangle, Organ Draw, LFSR Noise, Silence 0.0</em>.'),
        ],
        "c3_callout": '<strong>Eingebaute CC0-Wellentafeln (<code>WAV 00..16</code>):</strong> <code>00</code> Fairlight Choir &bull; <code>01</code> PPG Bell Wave &bull; <code>02</code> Super Saw Stack &bull; <code>03</code> Vox Formant Aah &bull; <code>04</code> Analog PWM Lead &bull; <code>05</code> Orchestra Hit &bull; <code>06</code> FM Metallic Clav &bull; <code>07</code> Sub Octave Sine &bull; <code>08</code> Detuned SuperSaw &bull; <code>09</code> Chorus Pulse PWM &bull; <code>10</code> Crystal Bell Tine &bull; <code>11</code> Additive Organ &bull; <code>12</code> Ensemble Choir II &bull; <code>13</code> Resonant Filter &bull; <code>14</code> Sub Octave Stack &bull; <code>15</code> Analog Brass II &bull; <code>16</code> Chorus PWM Lead.',
        "c4_hdr": '4. Lebendiger Akkord- &amp; Tonleiter-Erkenner',
        "c4_tag": 'Auffruf: PAGE 2 &rarr; [SCALE DETECT] [L/R]',
        "c4_intro": 'Empfängt Töne von <strong>MIDI IN</strong>, <strong><code>start_dual_genesis_studio.py</code></strong> oder <strong>Pad 1 / Pad 2</strong> auff eyner <strong>vierseitigen 128-MIDI-Kranzclaviatur</strong> vnd erkennt augenblicklich den genauen Akkordnamen sambt den vier passendsten Tonleitern (<code>#1 FIT</code> bis <code>#4</code>).',
        "c4_th": ['Handgriff', 'Knopf / Taste', 'Wirckung'],
        "c4_rows": [
            ('<strong><code>[AUTO]</code> / <code>[LOCK]</code> &amp; Löschen</strong>', "<strong>A</strong> (<code>A</code>) / <strong>C</strong> (<code>D</code>)", '<strong><code>A</code>:</strong> Wechselt zwischen <code>[AUTO]</code> (führt Außenring vnd Tonleiter lebendig nach) vnd <code>[LOCK]</code> (hält die Tonleiter fest, während Akkord vnd Rangfolge weyterlaufen). <strong><code>C</code> (<code>C:CLR</code>):</strong> MIDI-Nothalt + löscht den 8-Ton-Ringspeicher.'),
            ('<strong>Zurück zum Haupt-Torusring</strong>', "<code>Mode+Start</code> &rarr; Page 2", 'Öffne die Einstellungen (<code>F+Enter</code>) &rarr; <strong><code>PAGE 2</code></strong>, wähle <strong><code>EXIT DETECT</code></strong> vnd drücke <code>&larr;/&rarr;</code>, um mit der gefundenen <code>#1 FIT</code>-Tonleiter zum Torusring zurückzukehren.'),
        ],
        "c5_hdr": '5. Linux-MIDI-Werkstatt &amp; Doppel-Mega-Drive-Verbund',
        "c5_tag": "start_dual_genesis_studio.py + vkeybd + aconnectgui",
        "c5_sonic": '<strong>Auffbau:</strong> <code>start_dual_genesis_studio.py</code> startet unter Linux zwey Mega-Drive-Instanzen (11 Stimmen zugleich) oder eyne einzelne BlastEm-Instanz, verbindet 64-Byte Work-RAM TX/RX-FIFOs alle 2 ms über <code>/proc/&lt;pid&gt;/mem</code> vnd speist ALSA-MIDI (<code>aseqdump</code>) unmittelbar in <code>RAM_MIDI_FIFO</code> eyn.',
        "c5_th": ['Befehl / Werkzeug', 'Eyrichtung &amp; Gebrauch'],
        "c5_rows": [
            ("<code>python3 start_dual_genesis_studio.py</code>", 'Startet zwey BlastEm-Fenster: <strong>Slave</strong> (unten rechts) + <strong>Master</strong> (oben links) als <code>MASTER (TX)</code> + <code>SLAVE (RX)</code> für 11-stimmiges Spiel (Stimmen 1–5 auff Master, 6–11 auff Slave).'),
            ("<code>--unison</code> / <code>--solo</code> / <code>--link-src all</code>", '<strong><code>--unison</code>:</strong> Spiegelt alle Töne auff beyde Geräte für gewaltigen Doppelklang. <strong><code>--solo</code>:</strong> Einzelnes BlastEm-Fenster mit ALSA-MIDI. <strong><code>--link-src all</code>:</strong> Leitet sowohl MIDI-Eingang als auch Pad 1/2-Anschläge bey Überlauf an den Slave weyter.'),
            ('<strong>USB-MIDI-Claviere &amp; MIDI-Lauten</strong>', 'Schließe USB-MIDI-Tasten, Synthesizer (z. B. Roland Boutique JX-03) oder <strong>MIDI-Gitarren</strong> (Roland GK / Fishman / JamOrigin) für selbsttätige <code>aconnect -l</code>-Verdrahtung an. Wähle auff ROM <strong>PAGE 2</strong> <strong><code>MIDI CHAN: ALL (OMNI)</code></strong> für mehrstimmiges Spiel oder <strong><code>MIDI MODE: GM MULTI</code></strong> für 6 unabhängige Saitenkanäle (MIDI Ch 1–6) mit eygenen FM-Klängen vnd Tonziehen.'),
            ("<strong><code>vkeybd</code> &amp; <code>aconnectgui</code></strong>", 'Starte <strong><code>vkeybd &amp;</code></strong> für eyn Bildschirm-Clavier vnd <strong><code>aconnectgui &amp;</code></strong>, um <code>Virtual Keyboard</code>, MIDI-Gitarre oder DAW anschaulich mit dem <code>aseqdump</code>-Anschluß zu verbinden. <em>(Siehe Hardware-MIDI-Bauanleitung für DE-9-Adapter, Team Player vnd 3-Draht-Kreuzkabel.)</em>'),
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
    parser.add_argument("--lang", choices=sorted(TEXT.keys()), default="de_arch", help="Language code (en, ja)")
    args = parser.parse_args()

    html = (
        f'<!DOCTYPE html><html lang="{args.lang}"><head><meta charset="utf-8"><style>{CSS_EDITORS}</style></head>'
        f'<body>{build_editors_pages(args.lang)}</body></html>'
    )
    weasyprint.HTML(string=html).write_pdf(args.output)
    print(f"Generated {args.output} ({args.lang})")


if __name__ == "__main__":
    main()
