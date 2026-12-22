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
    "ja_cirno": {
        "fm_svg_title": 'YM2612 アルゴリズム接続リファレンスだぞ！([括弧] = 音声出力キャリア / 括弧なし = モジュレーター)',
        "algos": [
            ("ALG 0", "1->2->3->[4]", '直列FM (ブラス/リード)'),
            ("ALG 1", "(1+2)->3->[4]", '2重変調 (シンセ/ベース)'),
            ("ALG 2", "(1+(2->3))->[4]", '並列+直列 (プラック)'),
            ("ALG 3", "((1->2)+3)->[4]", '分岐変調 (ベル/エレピ)'),
            ("ALG 4", "(1->[2])+(3->[4])", '2キャリア (デュアル音色)'),
            ("ALG 5", "1->([2]+[3]+[4])", '3キャリア (ストリングス)'),
            ("ALG 6", "(1->[2])+[3]+[4]", '1変調+2サイン (オルガン)'),
            ("ALG 7", "[1]+[2]+[3]+[4]", '4オペ加算合成 (オルガン)'),
        ],
        "pw_svg_title": '4面 128-MIDI ピンホイール鍵盤構造 &amp; リアルタイム判定パイプラインだっ！',
        "pw_top": '上辺鍵盤: MIDI 43..103 (G2..G7)',
        "pw_bot": '下辺鍵盤: MIDI 127..91 (反転配置だぞ！)',
        "pw_box1_t": '直近8打鍵リングバッファ + 8.0秒自動リセット',
        "pw_box1_l1": '直近8音の打鍵ノートと最低ベース音をバッチリ追跡；',
        "pw_box1_l2": '8.0秒無音または C:CLR 押下で自動クリアだっ！',
        "pw_box2_t": 'O(1) 4,096項目 DetScaleLUT 超高速スコアリング',
        "pw_box2_l1": '全60スケール &#215; 12ルートから上位4候補を瞬時に算出！',
        "pw_box2_l2": '(一致+32, 未使用&#8722;12, 外れ&#8722;48 + ベース/5度加点だぞ！)',
        "pw_box3_t": '内蔵20種コードクオリティ判定エンジン (DetChordTable)',
        "pa_title": '内蔵ワークステーション・エディタ &amp; 解析ビューだぞ！',
        "pa_sub": '縦型24フレットギター＆ピアノアトラス &bull; 4オペYM2612 FMシンセエディタ・オペレーター行列 &amp; USR RAMバンクなんだから！',
        "pa_badge": '最強ワークステーション・エディタ A',
        "c1_hdr": '1. 縦型24フレット・ギター＆ピアノアトラスだっ！',
        "c1_tag": '起動: INSTタブ &rarr; GUITAR ATLAS [L/R] だぞ！',
        "c1_intro": '現在のスケールまたはプレイブック段階を、上部の<strong>2オクターブ重複ピアノロール</strong>（1〜2行目）と<strong>縦型24フレット指板</strong>（3〜27行目）へドーンと投影表示するぞ！3段階のオクターブ濃淡フレット番号（<code>0..24</code>）、白蝶貝ポジションマーク（<code>3, 5, 7, 9, 12, 15, 17, 19, 21, 24</code>フレット）、開放弦ナット円、異名同音スペル表記（例：<code>E F Fb G Ab B C</code>）まで全部入りなんだから！',
        "c1_th1": ['操作', '実機ボタン / キー', 'ギターアトラス内の動作だぞ！'],
        "c1_rows1": [
            ('<strong>C</strong> <em>(短押し)</em>', "Pad 1 C (<code>D</code>)", '楽器ネック配列とチューニングをクルクル循環切替：<strong><code>6-STR</code></strong> (E2-A2-D3-G3-B3-E4) &rarr; <strong><code>8-STR</code></strong> (F#1-B1-E2-A2-D3-G3-B3-E4) &rarr; <strong><code>5-BASS</code></strong> (B0-E1-A1-D2-G2) &rarr; <strong><code>4-BASS</code></strong> (E1-A1-D2-G2) だっ！'),
            ('<strong>方向キー &larr;/&rarr; / &uarr;/&darr;</strong>', 'Pad 1 方向キー (<code>矢印</code>)', '全60スケールを順番に切替（<code>&larr;/&rarr;</code>）、または&plusmn;7スケール跳躍／80項目の転調プレイブックへ移行（<code>&uarr;/&darr;</code>）しながら指板をリアルタイム再描画するぞ！'),
            ('<strong>発音 &amp; ベンド操作</strong>', "X/Y/Z + Pad 2 + B/C", 'ピッチベンド（<code>B</code>）やダイブボム（<code>C</code>）付きでスケール度数をライブ演奏して、該当する全フレットとピアノ鍵盤をピカピカ点灯させるんだから！'),
            ('<strong>Start</strong> / <strong>終了</strong>', "<code>Enter</code> / <code>F+Enter</code>", '<strong><code>Start</code></strong> で指板上を走るスケールラン自動演奏を実行！トーラス画面へ戻るには <code>Mode+Start</code> &rarr; <strong><code>INST</code></strong> &rarr; <strong><code>TORUS VIEW [L/R]</code></strong> を選ぶんだぞ！'),
        ],
        "c1_th2": ['アトラス表示オプション (Page 3)', '選択可能なモード &amp; 実践的な用途だっ！'],
        "c1_rows2": [
            ("<strong><code>FRETBOARD</code> / <code>FRET COLOR</code></strong>", '<code>FLAT</code>（標準指板）と <code>SCALLOPED</code>（スキャロップ指板陰影）を切替！<code>AUTO (WOOD)</code>（フラット時はローズウッド／スキャロップ時はエボニー）、<code>ROSEWOOD</code>、<code>EBONY</code>、または <code>SCALE TINT</code>（3オクターブ色分け表示）も選べるぞ！'),
            ("<strong><code>PIANO KEYS</code> &amp; <code>FRET NUMS</code></strong>", 'ピアノ鍵盤は <code>CLASSIC</code>（白鍵/黒鍵）、<code>CLEAR KEYS</code>（均一ライト）、<code>ALL BLACK</code> から選択！フレット番号は <code>OCTAVE SHADE</code>（3段階明度）、<code>ALL WHITE</code>、<code>ALL GREY</code>、<code>HIDDEN</code> に対応してるんだから！'),
            ("<strong><code>NOTE MATCH</code> &amp; <code>SCALE DOTS</code></strong>", '<code>ALL OCTAVES</code> は演奏音の全オクターブを24フレット全体で点灯させて、<code>EXACT PITCH</code> は正確な実音MIDIピッチのみ点灯！<code>SHOW SCALE</code> と <strong><code>BLIND</code></strong>（構成音ドット非表示で耳コピ・指板暗記特訓だぞ！）を切替可能！'),
        ],
        "c2_hdr": '2. 4オペレーター YM2612 FMシンセエディタ &amp; USR RAMバンクだっ！',
        "c2_tag": '起動: INSTタブ &rarr; FM SYNTH ED [L/R] だぞ！',
        "c2_intro": '視覚的な <code>ALGO ROUTING</code> 接続図、全体の <code>ALG / FB / AMS / FMS</code> ロータリーノブ、<code>OP1..OP4</code> パラメーター行列、隣接パッチプレビュー帯（<code>-2 / -1</code> および <code>+1 / +2</code>）を備えたリアルタイム4オペFM音色プログラマーなんだから！',
        "c2_th1": ['作業ステップ', '実機ボタン / キー', '操作手順の詳細だぞ！'],
        "c2_rows1": [
            ('<strong>ブラウズモード (Row 0)</strong>', "<code>&uarr;/&darr;</code> (+<code>A</code>/<code>Mode</code>)", '<code>[GTR]</code>/<code>[PNO]</code> と同期しながら音色番号をスクロール（&plusmn;1、+<code>A</code> = &plusmn;10、+<code>Mode</code> = &plusmn;100、+<code>A+Mode</code> = &plusmn;1,000）して、リアルタイムに試奏できるぞ！', "c1"),
            ('<strong>ロックイン編集モード</strong>', '<strong>A</strong> (<code>A</code>) または <strong>&rarr;</strong>', 'Row 1〜13へガッチリロックイン！<code>&uarr;/&darr;</code> で行選択、<code>&larr;/&rarr;</code> で列選択（<code>ALG..FMS</code> または <code>OP1..OP4</code>）。<strong><code>A + &larr;/&rarr;</code></strong> を押しながら値変更（<code>TL</code> では <code>Mode</code> 併用で&plusmn;10だっ！）。<strong><code>B</code></strong>（<code>S</code>）または上下端を2回超えてスクロールするとロック解除するぞ！', "c1"),
            ('<strong>ゴーストUSRスロット &amp; コピー</strong>', "<code>$FF0300..$FF1DFF</code>", 'ROMプリセットを編集すると、書き込み可能な <strong><code>USR 000..127</code></strong> ワークRAMスロットへ自動複製（非破壊Copy-on-Edit）！Row 12 <strong><code>COPY FROM [GTR]/[PNO]</code></strong>（<code>A + &larr;/&rarr;</code>）で任意音色を取込、Row 13 <strong><code>USR BANK</code></strong> でROM/USR表示を切替えるんだから！', "cb"),
            ('<strong>試奏 &amp; エディタ終了</strong>', '音符ボタン / <code>Mode+Start</code>', '編集中いつでも <code>X/Y/Z</code> + Pad 2 で試奏できて、<strong><code>Start</code></strong>（<code>Enter</code>）でスケールラン再生も可能！<strong><code>Mode + Start</code></strong>（<code>F + Enter</code>）で作成した <code>USR</code> 音色をバッチリ保持したまま終了するぞ！', "c1"),
        ],
        "c2_th2": ['パラメーター', '設定範囲', 'YM2612 合成機能 &amp; 音作りのヒントだっ！'],
        "c2_rows2": [
            ("<strong><code>ALG</code> / <code>FB</code></strong>", "<code>0..7</code> / <code>0..7</code>", '<strong>アルゴリズム:</strong> キャリア／モジュレーター接続構成（下図参照）。<strong>フィードバック:</strong> Op1の自己変調量（<code>0</code> = 純粋なサイン波、<code>5..7</code> = 重厚なノコギリ波・ブラス感だぞ！）。'),
            ("<strong><code>AMS</code> / <code>FMS</code></strong>", "<code>0..3</code> / <code>0..7</code>", '<strong>LFO感度:</strong> <code>LFO VIBRATO</code> や <code>Mode</code> ワウ有効時のYM2612ハードウェアLFOによる振幅変調（トレモロ）と周波数変調（ビブラート）の深さなんだから！'),
            ("<strong><code>MUL</code> / <code>DT</code></strong>", "<code>0..15</code> / <code>-3..+3</code>", '<strong>マルチプライヤー:</strong> 倍音周波数比（<code>0</code> = 0.5倍サブオクターブ、<code>1..15</code> = 1倍..15倍）。<strong>デチューン:</strong> コーラス感や厚みを出す微細ピッチずれ（<code>-3..+3</code>）だっ！'),
            ("<strong><code>TL</code> / <code>RS</code></strong>", "<code>0..127</code> / <code>0..3</code>", '<strong>トータルレベル:</strong> 減衰量（<code>0</code> = 最大出力、<code>127</code> = 無音；キャリアでは音量、モジュレーターでは倍音の鋭さ・明るさ）。<strong>レートスケール:</strong> 高音域でのエンベロープ高速化だぞ！'),
            ("<strong><code>AR/D1R/D2R</code></strong>", "<code>0..31</code> / <code>0..15</code>", '<strong>エンベロープ速度:</strong> <code>AR</code> = アタック立ち上がり速度（<code>31</code> = 即時発音）；<code>D1R</code> = サステインレベルまでの減衰速度；<code>D2R</code> = 二次減衰速度（<code>0</code> = オルガン持続なんだから！）。'),
            ("<strong><code>SL/RR/AM</code></strong>", "<code>0..15</code> / <code>0..1</code>", '<strong><code>SL</code>:</strong> サステインレベル閾値（<code>0</code> = 最大維持、<code>15</code> = 無音）；<strong><code>RR</code>:</strong> キーオフ後のリリース余韻速度；<strong><code>AM</code>:</strong> 該当オペレーターへのハードウェアLFOトレモロ適用だっ！'),
        ],
        "pb_title": 'WAVシンセエディタ・スケール検出器 &amp; Linux MIDIスタジオだぞ！',
        "pb_sub": '1,024サンプル Z80オシロスコープ &bull; 128-MIDIスケール検出器 &bull; start_dual_genesis_studio.py, vkeybd &amp; aconnectgui なんだから！',
        "pb_badge": '最強ワークステーション・エディタ B',
        "c3_hdr": '3. 1,024サンプル WAVシンセ・オシロスコープエディタだっ！',
        "c3_tag": '起動: INSTタブ &rarr; WAV SYNTH ED [L/R] だぞ！',
        "c3_intro": '<strong>304&times;120 オシロスコープ画面</strong>（<code>X: 0..303</code> &rarr; <code>1,024サンプル</code>、<code>Y: 2..253</code>、<code>128 = 0.0中心線</code>）と左右の波形サムネイル（<code>-5..-1</code> / <code>+1..+5</code>）を使ってZ80 DACウェーブテーブルを直接お絵描き＆加工するぞ！初回編集時に <strong><code>USR WAV 00..30</code></strong>（<code>$FF2000</code>）へ自動複製されて、Z80 SRAM（<code>$A00B00</code>）へ即時転送されるんだから！<strong><code>A</code></strong>/<strong><code>&rarr;</code></strong> でロックインして、<strong><code>&uarr;/&darr;</code></strong> でRow 1〜4を切替：',
        "c3_th": ['行 / モード', '実機ボタン / キー', '搭載ツール・シェイパー &amp; DSP演算の詳細だぞ！'],
        "c3_rows": [
            ('<strong>Row 1: 描画 &amp; 直線ツール</strong>', "<code>A+&uarr;/&darr;/&larr;/&rarr;</code>, <code>Mode+A</code>", '<strong><code>&larr;/&rarr;</code>:</strong> Xカーソル移動（<code>Mode</code> 保持で&plusmn;8px列ジャンプ）。<strong><code>A+&uarr;/&darr;</code>:</strong> フリーハンドペン（&plusmn;8）；<strong><code>A+&larr;/&rarr;</code>:</strong> 連続スイープ描画；<strong><code>Mode+A+&uarr;/&darr;</code>:</strong> 5列幅コサインブラシ；<strong><code>Mode+A</code> (2回):</strong> 2点ベクター直線（<code>L:XXX</code> 始点指定 &rarr; 接続だっ！）。'),
            ('<strong>Row 2: 10種シェイパー</strong>', "<code>&larr;/&rarr;</code> + <strong><code>A+&larr;/&rarr;</code></strong>", '10種類の倍音波形を&plusmn;25%単位でブレンド（<code>A+&rarr;</code> で加算、<code>A+&larr;</code> で減算だぞ！）：<em>Sine Wave, Saw Wave, Rev Saw, Square 50%, Pulse 25%, Triangle, Sub Octave, 5th Harmonic, Organ Draw, LFSR Noise</em>。'),
            ('<strong>Row 3: 17種DSP演算</strong>', "<code>&larr;/&rarr;</code> + <strong><code>A+&larr;/&rarr;</code></strong>", '<em>Smooth 3-Tap（平滑化）, Phase Invert（位相反転）, Normalize（正規化）, Half-Fold（半波折り返し）, Octave Up, Bitcrush 4B, Shift Phase（&plusmn;32位相シフト）, <strong>Undo Last Op（2段階アンドゥ）</strong>, Mirror/Sym, Clip/Drive, Time Reverse, Sub-Octave, DC Center, Ring Mod 2X, <strong>Morph &plusmn;1, Morph &plusmn;2, Morph &plusmn;3</strong></em> が全部使えるんだから！'),
            ('<strong>Row 4: 10種ジェネレーター</strong>', "<code>&larr;/&rarr;</code> + <strong><code>A+&larr;/&rarr;</code></strong>", 'バッファを100%クリーンな基本波形テンプレートで一発置換：<em>Clean Sine, Analog Saw, Reverse Saw, Square 50%, Pulse 25%, Pulse 12.5%, Triangle, Organ Draw, LFSR Noise, Silence 0.0</em> だっ！'),
        ],
        "c3_callout": '<strong>内蔵CC0ウェーブテーブル (<code>WAV 00..16</code>):</strong> <code>00</code> Fairlight Choir &bull; <code>01</code> PPG Bell Wave &bull; <code>02</code> Super Saw Stack &bull; <code>03</code> Vox Formant Aah &bull; <code>04</code> Analog PWM Lead &bull; <code>05</code> Orchestra Hit &bull; <code>06</code> FM Metallic Clav &bull; <code>07</code> Sub Octave Sine &bull; <code>08</code> Detuned SuperSaw &bull; <code>09</code> Chorus Pulse PWM &bull; <code>10</code> Crystal Bell Tine &bull; <code>11</code> Additive Organ &bull; <code>12</code> Ensemble Choir II &bull; <code>13</code> Resonant Filter &bull; <code>14</code> Sub Octave Stack &bull; <code>15</code> Analog Brass II &bull; <code>16</code> Chorus PWM Lead だぞ！',
        "c4_hdr": '4. ライブ・リフ &amp; コードスケール検出器だっ！',
        "c4_tag": '起動: PAGE 2 &rarr; [SCALE DETECT] [L/R] だぞ！',
        "c4_intro": '<strong>MIDI IN</strong>、<strong><code>start_dual_genesis_studio.py</code></strong>、または <strong>Pad 1 / Pad 2</strong> からのリアルタイム演奏音を<strong>4面128-MIDI内向きピンホイール鍵盤</strong>へ取り込んで、正確なコード名と一致度の高い上位4スケール（<code>#1 FIT</code> 〜 <code>#4</code>）を瞬時に判定・表示するんだから！',
        "c4_th": ['操作', '実機ボタン / キー', '動作だぞ！'],
        "c4_rows": [
            ('<strong><code>[AUTO]</code> / <code>[LOCK]</code> &amp; クリア</strong>', "<strong>A</strong> (<code>A</code>) / <strong>C</strong> (<code>D</code>)", '<strong><code>A</code>:</strong> <code>[AUTO]</code>（外枠とスケールをリアルタイム自動切替）と <code>[LOCK]</code>（スケール固定のままコードと順位のみ更新）を切替！<strong><code>C</code> (<code>C:CLR</code>):</strong> MIDIパニック＋8音リングバッファ一発消去だっ！'),
            ('<strong>メイントーラスへ戻る</strong>', "<code>Mode+Start</code> &rarr; Page 2", '設定画面（<code>F+Enter</code>）&rarr; <strong><code>PAGE 2</code></strong> を開いて、<strong><code>EXIT DETECT</code></strong> にカーソルを合わせて <code>&larr;/&rarr;</code> を押すと、<code>#1 FIT</code> スケールを読み込んだ状態でトーラス画面へ戻るぞ！'),
        ],
        "c5_hdr": '5. Linux MIDIスタジオ &amp; デュアル・メガドライブ連携だっ！',
        "c5_tag": "start_dual_genesis_studio.py + vkeybd + aconnectgui",
        "c5_sonic": '<strong>アーキテクチャ:</strong> <code>start_dual_genesis_studio.py</code> はLinux上でデュアル・メガドライブ（11音ポリフォニー）またはソロBlastEmインスタンスを起動して、2 ms間隔の <code>/proc/&lt;pid&gt;/mem</code> ポーリングで64バイトWork RAM TX/RX FIFOをブリッジ接続するとともに、ALSA MIDI（<code>aseqdump</code>）を <code>RAM_MIDI_FIFO</code> へ直接注入するんだから！',
        "c5_th": ['コマンド / ツール', 'セットアップ &amp; 使用方法だぞ！'],
        "c5_rows": [
            ("<code>python3 start_dual_genesis_studio.py</code>", '<strong>Slave</strong>（右下）＋ <strong>Master</strong>（左上）の2画面BlastEmを起動（<code>MASTER (TX)</code> + <code>SLAVE (RX)</code>：第1〜5音をMaster、第6〜11音をSlaveで発音だっ！）。'),
            ("<code>--unison</code> / <code>--solo</code> / <code>--link-src all</code>", '<strong><code>--unison</code>:</strong> 全ノートを両コンソールへミラー送信して重厚なステレオ重ねを実現！<strong><code>--solo</code>:</strong> ALSA MIDI対応の単独BlastEmウィンドウ起動。<strong><code>--link-src all</code>:</strong> MIDI入力とPad 1/2演奏の両方をSlaveへオーバーフロー転送するぞ！'),
            ('<strong>USB MIDIキーボード &amp; MIDIギター</strong>', 'USB-MIDIキーボード、シンセ（Roland Boutique JX-03等）、<strong>MIDIギター</strong>（Roland GK / Fishman / JamOrigin）を接続すると <code>aconnect -l</code> 経由で自動配線！ROM側 <strong>PAGE 2</strong> で通常ポリ演奏時は <strong><code>MIDI CHAN: ALL (OMNI)</code></strong>、6弦ギターの各弦（MIDI Ch 1〜6）に独立したFM音色とピッチベンドを割り当てる場合は <strong><code>MIDI MODE: GM MULTI</code></strong> を選ぶんだから！'),
            ("<strong><code>vkeybd</code> &amp; <code>aconnectgui</code></strong>", '<strong><code>vkeybd &amp;</code></strong> で画面上のQWERTY／マウスMIDIピアノを起動して、<strong><code>aconnectgui &amp;</code></strong> で <code>Virtual Keyboard</code>・MIDIギター・DAWから <code>aseqdump</code> クライアントポートへ視覚的にパッチケーブルを接続できるぞ！<em>（実機DE-9アダプタ、チームプレイヤー、3線クロスリンクケーブルの詳細はハードウェアMIDIビルドガイドを見るんだっ！）</em>'),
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
    parser.add_argument("--lang", choices=sorted(TEXT.keys()), default="ja_cirno", help="Language code (en, ja)")
    args = parser.parse_args()

    html = (
        f'<!DOCTYPE html><html lang="{args.lang}"><head><meta charset="utf-8"><style>{CSS_EDITORS}</style></head>'
        f'<body>{build_editors_pages(args.lang)}</body></html>'
    )
    weasyprint.HTML(string=html).write_pdf(args.output)
    print(f"Generated {args.output} ({args.lang})")


if __name__ == "__main__":
    main()
