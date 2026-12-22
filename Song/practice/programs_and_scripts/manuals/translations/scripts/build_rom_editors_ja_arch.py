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
    "ja_arch": {
        "fm_svg_title": 'YM2612 算法結線図鑑 ([括弧] = 音声出力担体 / 括弧なし = 変調器)',
        "algos": [
            ("ALG 0", "1->2->3->[4]", '直列FM (金管/主旋律)'),
            ("ALG 1", "(1+2)->3->[4]", '二重変調 (合成/低音)'),
            ("ALG 2", "(1+(2->3))->[4]", '並列＋直列 (撥弦)'),
            ("ALG 3", "((1->2)+3)->[4]", '分岐変調 (鐘/電琴)'),
            ("ALG 4", "(1->[2])+(3->[4])", '二担体 (重層音色)'),
            ("ALG 5", "1->([2]+[3]+[4])", '三担体 (弦楽合奏)'),
            ("ALG 6", "(1->[2])+[3]+[4]", '一変調＋二正弦 (風琴)'),
            ("ALG 7", "[1]+[2]+[3]+[4]", '四演算子加算合成 (風琴)'),
        ],
        "pw_svg_title": '四面 128-MIDI 風車鍵盤構造 &amp; 実時間判定管路',
        "pw_top": '上辺鍵盤: MIDI 43..103 (G2..G7)',
        "pw_bot": '下辺鍵盤: MIDI 127..91 (反転配置)',
        "pw_box1_t": '直近八打鍵環状緩衝器 + 八・〇秒自動初期化',
        "pw_box1_l1": '直近八音の打鍵音符と最低低音を追跡す；',
        "pw_box1_l2": '八・〇秒無音または C:CLR 押下にて自動消去す',
        "pw_box2_t": 'O(1) 四千九十六項目 DetScaleLUT 高速採点',
        "pw_box2_l1": '全六十音階 &#215; 十二主音より上位四候補を即時算出す',
        "pw_box2_l2": '(一致+32, 未使用&#8722;12, 外れ&#8722;48 + 低音/五度加点)',
        "pw_box3_t": '内蔵二十種和声品質判定機構 (DetChordTable)',
        "pa_title": '内蔵製作卓編集器 &amp; 解析画面',
        "pa_sub": '縦型二十四フレットギター＆ピアノ図鑑 &bull; 四演算子YM2612 FM合成編集器・演算子行列 &amp; USR RAM庫',
        "pa_badge": '製作卓編集器 甲',
        "c1_hdr": '一、縦型二十四フレット・ギター＆ピアノ図鑑',
        "c1_tag": '起動: INST附箋 &rarr; GUITAR ATLAS [L/R]',
        "c1_intro": '現在の音階または教本段階を、上部の<strong>二オクターブ重複ピアノロール</strong>（一〜二行目）と<strong>縦型二十四フレット指板</strong>（三〜二十七行目）へ投影表示す。三段階のオクターブ濃淡フレット番号（<code>0..24</code>）、白蝶貝位置標（<code>3, 5, 7, 9, 12, 15, 17, 19, 21, 24</code>フレット）、開放弦枕円、異名同音綴り表記（例：<code>E F Fb G Ab B C</code>）を備へたり。',
        "c1_th1": ['操作', '実機釦 / 鍵', 'ギター図鑑内の動作'],
        "c1_rows1": [
            ('<strong>C</strong> <em>(短押し)</em>', "Pad 1 C (<code>D</code>)", '楽器棹配列と調弦を循環切替す：<strong><code>6-STR</code></strong> (E2-A2-D3-G3-B3-E4) &rarr; <strong><code>8-STR</code></strong> (F#1-B1-E2-A2-D3-G3-B3-E4) &rarr; <strong><code>5-BASS</code></strong> (B0-E1-A1-D2-G2) &rarr; <strong><code>4-BASS</code></strong> (E1-A1-D2-G2)。'),
            ('<strong>方向鍵 &larr;/&rarr; / &uarr;/&darr;</strong>', 'Pad 1 方向鍵 (<code>矢印</code>)', '全六十音階を順次切替（<code>&larr;/&rarr;</code>）、または&plusmn;七音階跳躍／八十項目の転調教本へ移行（<code>&uarr;/&darr;</code>）しつつ指板を実時間再描画す。'),
            ('<strong>発音 &amp; 音高屈曲操作</strong>', "X/Y/Z + Pad 2 + B/C", '音高ベンド（<code>B</code>）や急降下（<code>C</code>）付きにて音階度数を実演演奏し、該当する全フレットとピアノ鍵盤を実時間点灯す。'),
            ('<strong>Start</strong> / <strong>終了</strong>', "<code>Enter</code> / <code>F+Enter</code>", '<strong><code>Start</code></strong> にて指板上を走る音階走破自動演奏を実行す。環状画面へ帰還するには <code>Mode+Start</code> &rarr; <strong><code>INST</code></strong> &rarr; <strong><code>TORUS VIEW [L/R]</code></strong> を選択すべし。'),
        ],
        "c1_th2": ['図鑑表示設定 (Page 3)', '選択可能諸態 &amp; 実践的用途'],
        "c1_rows2": [
            ("<strong><code>FRETBOARD</code> / <code>FRET COLOR</code></strong>", '<code>FLAT</code>（標準指板）と <code>SCALLOPED</code>（抉り指板陰影）を切替ふ。<code>AUTO (WOOD)</code>（平坦時は紫檀／抉り時は黒檀）、<code>ROSEWOOD</code>、<code>EBONY</code>、または <code>SCALE TINT</code>（三オクターブ色分け表示）。'),
            ("<strong><code>PIANO KEYS</code> &amp; <code>FRET NUMS</code></strong>", 'ピアノ鍵盤は <code>CLASSIC</code>（白鍵/黒鍵）、<code>CLEAR KEYS</code>（均一明色）、<code>ALL BLACK</code> より選択す。フレット番号は <code>OCTAVE SHADE</code>（三段階明度）、<code>ALL WHITE</code>、<code>ALL GREY</code>、<code>HIDDEN</code> に対応せり。'),
            ("<strong><code>NOTE MATCH</code> &amp; <code>SCALE DOTS</code></strong>", '<code>ALL OCTAVES</code> は演奏音の全オクターブを二十四フレット全体にて点灯させ、<code>EXACT PITCH</code> は正確なる実音MIDI音高のみ点灯す。<code>SHOW SCALE</code> と <strong><code>BLIND</code></strong>（構成音点非表示にて耳コピ・指板暗記訓練）を切替可能なり。'),
        ],
        "c2_hdr": '二、四演算子 YM2612 FM合成編集器 &amp; USR RAM庫',
        "c2_tag": '起動: INST附箋 &rarr; FM SYNTH ED [L/R]',
        "c2_intro": '視覚的 <code>ALGO ROUTING</code> 結線図、全体の <code>ALG / FB / AMS / FMS</code> 回転つまみ、<code>OP1..OP4</code> 変数行列、隣接音色試聴帯（<code>-2 / -1</code> 及び <code>+1 / +2</code>）を備へし実時間四演算子FM音色編纂器なり。',
        "c2_th1": ['作業段階', '実機釦 / 鍵', '操作手順之詳説'],
        "c2_rows1": [
            ('<strong>閲覧諸態 (Row 0)</strong>', "<code>&uarr;/&darr;</code> (+<code>A</code>/<code>Mode</code>)", '<code>[GTR]</code>/<code>[PNO]</code> と同期しつつ音色番号を捲り（&plusmn;1、+<code>A</code> = &plusmn;10、+<code>Mode</code> = &plusmn;100、+<code>A+Mode</code> = &plusmn;1,000）、実時間にて試奏可能なり。', "c1"),
            ('<strong>固定編集諸態</strong>', '<strong>A</strong> (<code>A</code>) または <strong>&rarr;</strong>', 'Row 1〜13へ固定す。<code>&uarr;/&darr;</code> にて行選択、<code>&larr;/&rarr;</code> にて列選択（<code>ALG..FMS</code> または <code>OP1..OP4</code>）。<strong><code>A + &larr;/&rarr;</code></strong> を押せし儘値変更（<code>TL</code> にては <code>Mode</code> 併用で&plusmn;10）。<strong><code>B</code></strong>（<code>S</code>）または上下端を二回超えて捲れば固定解除す。', "c1"),
            ('<strong>幽霊USR槽 &amp; 複製</strong>', "<code>$FF0300..$FF1DFF</code>", 'ROM既定音色を編集せば、書込可能なる <strong><code>USR 000..127</code></strong> ワークRAM槽へ自動複製さる（非破壊編集時複製）。Row 12 <strong><code>COPY FROM [GTR]/[PNO]</code></strong>（<code>A + &larr;/&rarr;</code>）にて任意音色を取込み、Row 13 <strong><code>USR BANK</code></strong> にてROM/USR表示を切替ふ。', "cb"),
            ('<strong>試奏 &amp; 編集器終了</strong>', '音符釦 / <code>Mode+Start</code>', '編集中いつでも <code>X/Y/Z</code> + Pad 2 にて試奏し得、<strong><code>Start</code></strong>（<code>Enter</code>）にて音階走破再生も可能なり。<strong><code>Mode + Start</code></strong>（<code>F + Enter</code>）にて作成せし <code>USR</code> 音色を保持せし儘終了す。', "c1"),
        ],
        "c2_th2": ['変数', '設定範囲', 'YM2612 合成機能 &amp; 音作りの秘訣'],
        "c2_rows2": [
            ("<strong><code>ALG</code> / <code>FB</code></strong>", "<code>0..7</code> / <code>0..7</code>", '<strong>算法:</strong> 担体／変調器結線構成（下図参照）。<strong>帰還:</strong> Op1の自己変調量（<code>0</code> = 純粋なる正弦波、<code>5..7</code> = 重厚なる鋸歯状波・金管感）。'),
            ("<strong><code>AMS</code> / <code>FMS</code></strong>", "<code>0..3</code> / <code>0..7</code>", '<strong>LFO感度:</strong> <code>LFO VIBRATO</code> や <code>Mode</code> ワウ有効時のYM2612硬体LFOによる振幅変調（トレモロ）と周波数変調（ビブラート）の深さなり。'),
            ("<strong><code>MUL</code> / <code>DT</code></strong>", "<code>0..15</code> / <code>-3..+3</code>", '<strong>倍率:</strong> 倍音周波数比（<code>0</code> = 0.5倍下位オクターブ、<code>1..15</code> = 1倍..15倍）。<strong>微差調律:</strong> 合唱感や厚みを出す微細音高ずれ（<code>-3..+3</code>）。'),
            ("<strong><code>TL</code> / <code>RS</code></strong>", "<code>0..127</code> / <code>0..3</code>", '<strong>総減衰量:</strong> 減衰量（<code>0</code> = 最大出力、<code>127</code> = 無音；担体にては音量、変調器にては倍音の鋭さ・明瞭さ）。<strong>速度尺度:</strong> 高音域に於ける包絡線高速化。'),
            ("<strong><code>AR/D1R/D2R</code></strong>", "<code>0..31</code> / <code>0..15</code>", '<strong>包絡線速度:</strong> <code>AR</code> = 立上り速度（<code>31</code> = 即時発音）；<code>D1R</code> = 持続水準までの減衰速度；<code>D2R</code> = 二次減衰速度（<code>0</code> = 風琴持続）。'),
            ("<strong><code>SL/RR/AM</code></strong>", "<code>0..15</code> / <code>0..1</code>", '<strong><code>SL</code>:</strong> 持続水準閾値（<code>0</code> = 最大維持、<code>15</code> = 無音）；<strong><code>RR</code>:</strong> 離鍵後の余韻減衰速度；<strong><code>AM</code>:</strong> 該当演算子への硬体LFOトレモロ適用。'),
        ],
        "pb_title": 'WAV合成編集器・音階検出器 &amp; Linux MIDI製作所',
        "pb_sub": '千二十四標本 Z80オシロスコープ &bull; 128-MIDI音階検出器 &bull; start_dual_genesis_studio.py, vkeybd &amp; aconnectgui',
        "pb_badge": '製作卓編集器 乙',
        "c3_hdr": '三、千二十四標本 WAV合成・オシロスコープ編集器',
        "c3_tag": '起動: INST附箋 &rarr; WAV SYNTH ED [L/R]',
        "c3_intro": '<strong>304&times;120 オシロスコープ画面</strong>（<code>X: 0..303</code> &rarr; <code>千二十四標本</code>、<code>Y: 2..253</code>、<code>128 = 0.0中心線</code>）と左右の波形縮図（<code>-5..-1</code> / <code>+1..+5</code>）を用ひてZ80 DAC波形表を直接描画・加工す。初回編集時に <strong><code>USR WAV 00..30</code></strong>（<code>$FF2000</code>）へ自動複製され、Z80 SRAM（<code>$A00B00</code>）へ即時転送さる。<strong><code>A</code></strong>/<strong><code>&rarr;</code></strong> にて固定し、<strong><code>&uarr;/&darr;</code></strong> にてRow 1〜4を切替ふ：',
        "c3_th": ['行 / 諸態', '実機釦 / 鍵', '搭載道具・整形器 &amp; DSP演算之詳説'],
        "c3_rows": [
            ('<strong>Row 1: 描画 &amp; 直線道具</strong>', "<code>A+&uarr;/&darr;/&larr;/&rarr;</code>, <code>Mode+A</code>", '<strong><code>&larr;/&rarr;</code>:</strong> X指針移動（<code>Mode</code> 保持にて&plusmn;8px列跳躍）。<strong><code>A+&uarr;/&darr;</code>:</strong> 自由描画筆（&plusmn;8）；<strong><code>A+&larr;/&rarr;</code>:</strong> 連続掃引描画；<strong><code>Mode+A+&uarr;/&darr;</code>:</strong> 五列幅余弦刷毛；<strong><code>Mode+A</code> (二回):</strong> 二点直線（<code>L:XXX</code> 始点指定 &rarr; 接続）。'),
            ('<strong>Row 2: 十種整形器</strong>', "<code>&larr;/&rarr;</code> + <strong><code>A+&larr;/&rarr;</code></strong>", '十種類の倍音波形を&plusmn;25%単位にて混成す（<code>A+&rarr;</code> にて加算、<code>A+&larr;</code> にて減算）：<em>Sine Wave, Saw Wave, Rev Saw, Square 50%, Pulse 25%, Triangle, Sub Octave, 5th Harmonic, Organ Draw, LFSR Noise</em>。'),
            ('<strong>Row 3: 十七種DSP演算</strong>', "<code>&larr;/&rarr;</code> + <strong><code>A+&larr;/&rarr;</code></strong>", '<em>Smooth 3-Tap（平滑化）, Phase Invert（位相反転）, Normalize（正規化）, Half-Fold（半波折返）, Octave Up, Bitcrush 4B, Shift Phase（&plusmn;32位相移動）, <strong>Undo Last Op（二段階戻し）</strong>, Mirror/Sym, Clip/Drive, Time Reverse, Sub-Octave, DC Center, Ring Mod 2X, <strong>Morph &plusmn;1, Morph &plusmn;2, Morph &plusmn;3</strong></em>。'),
            ('<strong>Row 4: 十種生成器</strong>', "<code>&larr;/&rarr;</code> + <strong><code>A+&larr;/&rarr;</code></strong>", '緩衝器を百％純粋なる基本波形雛形にて置換す：<em>Clean Sine, Analog Saw, Reverse Saw, Square 50%, Pulse 25%, Pulse 12.5%, Triangle, Organ Draw, LFSR Noise, Silence 0.0</em>。'),
        ],
        "c3_callout": '<strong>内蔵CC0波形表 (<code>WAV 00..16</code>):</strong> <code>00</code> Fairlight Choir &bull; <code>01</code> PPG Bell Wave &bull; <code>02</code> Super Saw Stack &bull; <code>03</code> Vox Formant Aah &bull; <code>04</code> Analog PWM Lead &bull; <code>05</code> Orchestra Hit &bull; <code>06</code> FM Metallic Clav &bull; <code>07</code> Sub Octave Sine &bull; <code>08</code> Detuned SuperSaw &bull; <code>09</code> Chorus Pulse PWM &bull; <code>10</code> Crystal Bell Tine &bull; <code>11</code> Additive Organ &bull; <code>12</code> Ensemble Choir II &bull; <code>13</code> Resonant Filter &bull; <code>14</code> Sub Octave Stack &bull; <code>15</code> Analog Brass II &bull; <code>16</code> Chorus PWM Lead。',
        "c4_hdr": '四、実演リフ &amp; 和声音階検出器',
        "c4_tag": '起動: PAGE 2 &rarr; [SCALE DETECT] [L/R]',
        "c4_intro": '<strong>MIDI IN</strong>、<strong><code>start_dual_genesis_studio.py</code></strong>、または <strong>Pad 1 / Pad 2</strong> よりの実時間演奏音を<strong>四面128-MIDI内向風車鍵盤</strong>へ取込み、正確なる和声名と一致度高き上位四音階（<code>#1 FIT</code> 〜 <code>#4</code>）を即座に判定・表示す。',
        "c4_th": ['操作', '実機釦 / 鍵', '動作'],
        "c4_rows": [
            ('<strong><code>[AUTO]</code> / <code>[LOCK]</code> &amp; 消去</strong>', "<strong>A</strong> (<code>A</code>) / <strong>C</strong> (<code>D</code>)", '<strong><code>A</code>:</strong> <code>[AUTO]</code>（外枠と音階を実時間自動切替）と <code>[LOCK]</code>（音階固定の儘和声と順位のみ更新）を切替ふ。<strong><code>C</code> (<code>C:CLR</code>):</strong> MIDI全音停止＋八音環状緩衝器消去。'),
            ('<strong>主環状画面へ帰還</strong>', "<code>Mode+Start</code> &rarr; Page 2", '設定画面（<code>F+Enter</code>）&rarr; <strong><code>PAGE 2</code></strong> を開き、<strong><code>EXIT DETECT</code></strong> に指針を合はせて <code>&larr;/&rarr;</code> を押せば、<code>#1 FIT</code> 音階を読込みし状態にて環状画面へ帰還す。'),
        ],
        "c5_hdr": '五、Linux MIDI製作所 &amp; 二台メガドライブ連携',
        "c5_tag": "start_dual_genesis_studio.py + vkeybd + aconnectgui",
        "c5_sonic": '<strong>構造:</strong> <code>start_dual_genesis_studio.py</code> はLinux上にて二台メガドライブ（十一音多声）または単独BlastEm実例を起動し、二ミリ秒間隔の <code>/proc/&lt;pid&gt;/mem</code> 監視にて六十四バイトWork RAM TX/RX FIFOを架橋接続すると共に、ALSA MIDI（<code>aseqdump</code>）を <code>RAM_MIDI_FIFO</code> へ直接注入す。',
        "c5_th": ['指令 / 道具', '設定 &amp; 使用法'],
        "c5_rows": [
            ("<code>python3 start_dual_genesis_studio.py</code>", '<strong>Slave</strong>（右下）＋ <strong>Master</strong>（左上）の二画面BlastEmを起動す（<code>MASTER (TX)</code> + <code>SLAVE (RX)</code>：第一〜五音をMaster、第六〜十一音をSlaveにて発音）。'),
            ("<code>--unison</code> / <code>--solo</code> / <code>--link-src all</code>", '<strong><code>--unison</code>:</strong> 全音符を両機へ鏡像送信し重厚なる立体重ねを実現す。<strong><code>--solo</code>:</strong> ALSA MIDI対応の単独BlastEm窓起動。<strong><code>--link-src all</code>:</strong> MIDI入力とPad 1/2演奏の双方をSlaveへ溢流転送す。'),
            ('<strong>USB MIDI鍵盤 &amp; MIDIギター</strong>', 'USB-MIDI鍵盤、合成器（Roland Boutique JX-03等）、<strong>MIDIギター</strong>（Roland GK / Fishman / JamOrigin）を接続せば <code>aconnect -l</code> 経由にて自動配線さる。ROM側 <strong>PAGE 2</strong> にて通常多声演奏時は <strong><code>MIDI CHAN: ALL (OMNI)</code></strong>、六弦ギターの各弦（MIDI Ch 1〜6）に独立せしFM音色と音高ベンドを割当つる場合は <strong><code>MIDI MODE: GM MULTI</code></strong> を選択すべし。'),
            ("<strong><code>vkeybd</code> &amp; <code>aconnectgui</code></strong>", '<strong><code>vkeybd &amp;</code></strong> にて画面上のQWERTY／マウスMIDI鍵盤を起動し、<strong><code>aconnectgui &amp;</code></strong> にて <code>Virtual Keyboard</code>・MIDIギター・DAWより <code>aseqdump</code> 顧客口へ視覚的に結線し得べし。<em>（実機DE-9変換器、チームプレイヤー、三線交差結線鋼索の詳細は硬体MIDI製作手引を参照すべし。）</em>'),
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
    parser.add_argument("--lang", choices=sorted(TEXT.keys()), default="ja_arch", help="Language code (en, ja)")
    args = parser.parse_args()

    html = (
        f'<!DOCTYPE html><html lang="{args.lang}"><head><meta charset="utf-8"><style>{CSS_EDITORS}</style></head>'
        f'<body>{build_editors_pages(args.lang)}</body></html>'
    )
    weasyprint.HTML(string=html).write_pdf(args.output)
    print(f"Generated {args.output} ({args.lang})")


if __name__ == "__main__":
    main()
