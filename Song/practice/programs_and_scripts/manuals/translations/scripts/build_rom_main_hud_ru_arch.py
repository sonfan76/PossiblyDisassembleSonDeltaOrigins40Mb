#!/usr/bin/env python3
"""
Main Screen HUD, Sound Engines & Performance Modes Reference Generator
for 12-Tone Torus & M68K Synth Workstation (v429).
Supports --lang (en, ja)
"""

import argparse
import base64
import math
from weasyprint import HTML


def svg_img(svg_code):
    ns = "http://www.w3.org" + "/2000/svg"
    if "xmlns=" not in svg_code:
        svg_code = svg_code.replace("<svg ", f'<svg xmlns="{ns}" ', 1)
    b64 = base64.b64encode(svg_code.encode("utf-8")).decode("ascii")
    return f'<img src="data:image/svg+xml;base64,{b64}" style="width:100%; height:auto; display:block;"/>'


TEXT = {
    "en": {
        "p1_title": "MAIN SCREEN HUD, SOUND ENGINES &amp; PERFORMANCE MODES",
        "p1_sub": "12-Tone Torus Anatomy, Sound Slots, 14 Play/Arp Modes, PSG Layers, Stereo Delay, 808 Grooves &amp; Temperament",
        "p1_badge": "LIVE PERFORMANCE ENGINE",
        "anat_hdr": "MAIN 12-TONE TORUS PERFORMANCE SCREEN &amp; LIVE TELEMETRY HUD ANATOMY",
        "anat_badge": "VISUAL MODE: BOOK LARGE",
        "c1_t": "1. TOP HEADER BAR",
        "c1_b": "Scale # (01/60), Scale Name, Active Slot <code>[GTR]</code>/<code>[PNO]</code>/<code>[PCM]</code>, Root Key <code>[C]..[B]</code>, &amp; W/H Interval Formula.",
        "c2_t": "2. 12-TONE TORUS &amp; 16-CELL STRIP",
        "c2_b": "Torus: uniform purple scale tones (flashes bright on play). Strip: Cell 0 darker root shade + single grey Nut Bar before Fret 1; Frets 12..15 show octave continuation.",
        "c3_t": "3. SYNTH &amp; ENGINE STATUS BLOCK",
        "c3_b": "Active Patch/Wave Name, Octave (1-7), Concert Hz, Play Mode <code>[POLY..ARP]</code>, &amp; 808 Groove <code>[OFF..HMR]</code>.",
        "c4_t": "4. LAYER, TEMPERAMENT &amp; LIVE I/O BAR",
        "c4_b": "PSG Harmony Layer, Stereo Delay, Sustain/Link Tags, Quick Control Legend, &amp; CC0 Public Domain Dedication.",
        "s1_hdr": "1. THE 3 SOUND ENGINE SLOTS (CYCLE WITH PAD 1 A)",
        "s1_badge": "YM2612 FM + Z80 DAC",
        "s1_th": ["HUD Tag", "Engine &amp; Hardware", "Capabilities, Patch Capacity &amp; Real-Time Controls"],
        "s1_rows": [
            ("<code>[GTR]</code>", "<strong>FM Slot 1 (Guitar / Lead)</strong>", "YM2612 4-Operator FM synthesis (Voices 1&ndash;5). Accesses 40 built-in CC0 patches (<code>00..39</code>), 128 WOPN2 GM patches (<code>128..255</code>), up to 2.4M <code>.tfi</code> patches (<code>512+</code>), and 128 RAM <code>USR</code> patches. Independent octave (<code>OCT: 1..7</code>) &amp; <code>GTR WARP</code>."),
            ("<code>[PNO]</code>", "<strong>FM Slot 2 (Piano / Keys)</strong>", "Independent YM2612 FM slot with its own saved patch, octave (<code>OCT:1..7</code>), and <code>PNO WARP</code>. Renders black-key shading on the 16-cell strip and pairs with <code>[GTR]</code> in <code>[DUAL]</code> / <code>[TRIPL]</code> / <code>[ARP]</code> modes."),
            ("<code>[PCM]</code>", "<strong>Z80 ~37.6 kHz Wavetable</strong>", "Cycle-counted Z80 DAC engine playing 1,024-byte 4-cycle wavetables (<code>WAV 00..16</code> CC0 + external <code>.wav</code> banks + 31 RAM <code>USR WAV</code> slots), locked to YM2612/PSG pitch across all 4 concert tunings &amp; Rameau 1726."),
        ],
        "s2_hdr": "2. ALL 14 PLAY &amp; ARP MODES",
        "s2_badge": "PAD 2 &larr;/&rarr;",
        "s2_th": ["Mode Tag", "Voice Architecture &amp; Articulation"],
        "s2_rows": [
            ("[POLY]", "3-voice polyphonic FM chords across Ch 1&ndash;3 (or priority-tracked mono in <code>[PCM]</code>)."),
            ("[LEGA]", "Monophonic portamento glide smoothly bending pitch between overlapping notes."),
            ("[HARM]", "Lead + automatic scale-quantized harmony voice (<code>HARM INT</code>) + sub-octave bass."),
            ("[DUAL]", "Stacks <code>[GTR]</code> + <code>[PNO]</code> simultaneously in detuned stereo unison."),
            ("[DUAL+]", "Staggered bloom: <code>[GTR]</code> attacks first, <code>[PNO]</code> blooms 6 frames (~100 ms) later."),
            ("[TRIPL]", "3-engine unison stack: <code>[GTR]</code> + <code>[PNO]</code> + Z80 <code>[PCM]</code> wavetable together."),
            ("[TRPL+]", "3-stage staggered bloom: <code>[GTR]</code> (0f) &rarr; <code>[PNO]</code> (+6f) &rarr; <code>[PCM]</code> (+12f)."),
            ("[P+ARP]", "Holds 3-voice <code>[GTR]</code> chords while arpeggiating <code>[PNO]</code> across held keys."),
            ("[D+ARP]", "Arpeggiates <code>[GTR]</code> + <code>[PNO]</code> stacked in unison across held chord notes."),
            ("[T+ARP]", "Triple-layer arpeggiator firing <code>[GTR]</code> + <code>[PNO]</code> + <code>[PCM]</code> on every step."),
            ("[T+HRM]", "Triple-engine stack with automatic diatonic harmony interval + sub-bass."),
            ("[TARPH]", "Triple arpeggiator with harmonized interval steps across all 3 engines."),
            ("[ARPH]", "Single-slot arpeggiator adding the active <code>HARM INT</code> interval on every step."),
            ("[ARP]", "Classic single-slot arpeggiator (<code>UP</code>, <code>DOWN</code>, <code>UP-DOWN</code>; speed via Pad 2 Start)."),
        ],
        "s3_hdr": "3. SN76489 PSG &amp; STEREO DELAY",
        "s3_badge": "MODE + PAD 2",
        "s3_th": ["Control", "Modes &amp; Audio Effect"],
        "s3_rows": [
            ("<strong>PSG Harmony</strong><br/><span class='sub-ctrl'>Mode + Pad 2 &larr;/&rarr;</span>", "11 square-wave harmony/sub layers: <code>OFF</code>, <code>-10</code>, <code>-20</code>, <code>DUO (-10/-20)</code>, <code>5TH (+7)</code>, <code>SUB+5TH</code>, <code>3RD:MDN</code>, <code>MDN+SUB</code>, <code>6TH:PRS</code>, <code>OCT:PRS</code>, and <code>YNG:3+0</code>."),
            ("<strong>Stereo Delay</strong><br/><span class='sub-ctrl'>Mode + Pad 2 &uarr;/&darr;</span>", "Uses YM2612 Ch 4 (Hard Left <code>$80</code>) &amp; Ch 5 (Hard Right <code>$40</code>) for 4 modes: <code>DLY:OFF</code>, <code>DLY:CHOR</code> (stereo doubler), <code>DLY:SLAP</code> (115/230 ms), and <code>DLY:LONG</code> (215/430 ms)."),
        ],
        "s4_hdr": "4. 808 DRUM GROOVES &amp; PLAYBOOK",
        "s4_badge": "GROOVE + PB/TR",
        "s4_th": ["Feature", "Live Accompaniment &amp; Modulation"],
        "s4_rows": [
            ("<strong>6 Z80 808 Grooves</strong><br/><span class='sub-ctrl'>Pad 2 Mode (Num +)</span>", "Cycles <code>[OFF]</code>, <code>[ROC]</code> (Rock 4/4), <code>[DOM]</code> (Doom Heavy), <code>[FNK]</code> (Cyber-Funk), <code>[GLP]</code> (Maiden Gallop), <code>[PNK]</code> (Painkiller), &amp; <code>[HMR]</code> (Hammer &amp; Anvil). Hold 0.5s for <code>[OFF]</code>."),
            ("<strong>80-Entry Playbook</strong><br/><span class='sub-ctrl'>Pad 1 D-Pad &uarr;/&darr;</span>", "Enters 20 multi-stage Songwriter Modulation Recipes (<code>PB 01..20</code>) + 60 Scale Transition chains (<code>TR 21..80</code>). Use <code>&larr;/&rarr;</code> to step stages &amp; pivot chords."),
        ],
        "s5_hdr": "5. TEMPERAMENT &amp; CONCERT PITCH",
        "s5_badge": "RAMEAU 1726 + HZ",
        "s5_th": ["Tuning Control", "Pitch &amp; Historical Calibration"],
        "s5_rows": [
            ("<strong>Rameau 1726 vs. 12-TET</strong><br/><span class='sub-ctrl'>Page 1 #12-13</span>", "Synchronizes YM2612 F-Numbers, SN76489 dividers, and Z80 DAC phase steps to Jean-Philippe Rameau's 1726 unequal temperament (pure 5/4 thirds) or standard 12-TET."),
            ("<strong>4 Concert Pitches</strong><br/><span class='sub-ctrl'>Pad 2 Start (Num Ent)</span>", "Instant hardware retuning across all 3 sound chips: <code>440HZ</code> (ISO Standard), <code>432HZ</code> (Verdi / Natural), <code>444HZ</code> (Bright Orchestral), and <code>415HZ</code> (Baroque Pitch; HUD shows <code>R415HZ</code> in Rameau mode)."),
        ],
    },
    "ru_arch": {
        "p1_title": 'Главное Поле Зрения (HUD), Звуковыя Снасти &amp; Образы Игры',
        "p1_sub": 'Устроение 12-тоноваго Тора &bull; Гнезда Снастей &bull; 14 Способов Игры &bull; Слой PSG &bull; Стерео-Отголосок &bull; Ритмы 808 &amp; Строй',
        "p1_badge": 'Снасть Живаго Исполнения',
        "anat_hdr": 'Главный Чертог 12-Тоноваго Тора &amp; Устроение Поля Зрения (HUD)',
        "anat_badge": 'Образ Явления: BOOK LARGE',
        "c1_t": '1. Верхняя Полоса Заголовка',
        "c1_b": 'Число Лада (01/60), Имя Лада, Избранное Гнездо <code>[GTR]</code>/<code>[PNO]</code>/<code>[PCM]</code>, Главный Тон <code>[C]..[B]</code>, Состав Ступеней W/H.',
        "c2_t": '2. Кольцо 12-Тоноваго Тора &amp; Лента 16 Ячеек',
        "c2_b": 'Тор: Ступени лада явлены багряным цветом (вспыхивают при ударе). Лента: 0-я ячейка тёмным тоном + серый порожек пред 1-м ладом; 12..15 продолжают октаву.',
        "c3_t": '3. Свод Синтеза и Состояния Снасти',
        "c3_b": 'Имя избраннаго тембра/волны, Октава (1-7), Опорная Частота Гц, Способ Игры <code>[POLY..ARP]</code>, Ритм 808 <code>[OFF..HMR]</code>.',
        "c4_t": '4. Полоса Слоев, Строя &amp; Живых Входов/Выходов',
        "c4_b": 'Созвучный слой PSG, Стерео-Отголосок, Знак Продления/Связи, Краткая Роспись Клавиш, Указание Общаго Достояния CC0.',
        "s1_hdr": '1. Три Гнезда Звуковых Снастей (Перемена по PAD 1 A)',
        "s1_badge": "YM2612 FM + Z80 DAC",
        "s1_th": ['Знак HUD', 'Снасть &amp; Устройство', 'Свойства, Запас Тембров &amp; Живое Управление'],
        "s1_rows": [
            ("<code>[GTR]</code>", '<strong>Гнездо FM 1 (Гитара / Ведущий Голос)</strong>', '4-операторный FM-синтез YM2612 (голоса 1–5). Доступ к 40 встроенным тембрам CC0 (<code>00..39</code>), 128 голосам WOPN2 GM (<code>128..255</code>), до 2,4 млн тембров <code>.tfi</code> (<code>512+</code>) и 128 ячейкам памяти <code>USR</code>. Независимая октава (<code>OCT: 1..7</code>) &amp; <code>GTR WARP</code>.'),
            ("<code>[PNO]</code>", '<strong>Гнездо FM 2 (Клавир / Фортепиано)</strong>', 'Отдельное гнездо YM2612 FM со своим тембром, октавою (<code>OCT:1..7</code>) и <code>PNO WARP</code>. Отображает оттенок черных клавиш на ленте 16 ячеек и сочетается с <code>[GTR]</code> в образах <code>[DUAL]</code>, <code>[TRIPL]</code> и <code>[ARP]</code>.'),
            ("<code>[PCM]</code>", '<strong>Волновая Таблица Z80 ~37.6 кГц</strong>', 'Потактовый движок ЦАП Z80 воспроизводит 4-периодныя волны по 1 024 байта (<code>WAV 00..16</code> CC0 + внешние собрания <code>.wav</code> + 31 ячейка памяти <code>USR WAV</code>). Согласован с YM2612/PSG во всех 4 опорных строях и темперации Рамо 1726.'),
        ],
        "s2_hdr": '2. Все 14 Способов Игры &amp; Переборов (Арпеджио)',
        "s2_badge": "PAD 2 &larr;/&rarr;",
        "s2_th": ['Знак Образа', 'Распределение Голосов &amp; Характер Звукоизвлечения'],
        "s2_rows": [
            ("[POLY]", '3-голосное многозвучие FM на каналах 1–3 (одноголосный с приоритетом при выборе <code>[PCM]</code>).'),
            ("[LEGA]", 'Одноголосное плавное скольжение (портаменто) между перекрывающимися звуками.'),
            ("[HARM]", 'Ведущий тон + созвучный интервал по ладу (<code>HARM INT</code>) + нижний октавный бас.'),
            ("[DUAL]", 'Совместное звучание <code>[GTR]</code> и <code>[PNO]</code> в расстроенном стерео-унисоне.'),
            ("[DUAL+]", 'Последовательное расцветание: сперва вступает <code>[GTR]</code>, а чрез 6 кадров (~100 мс) присоединяется <code>[PNO]</code>.'),
            ("[TRIPL]", 'Тройной унисон: одновременное звучание <code>[GTR]</code> + <code>[PNO]</code> + волны Z80 <code>[PCM]</code>.'),
            ("[TRPL+]", 'Тройное расцветание: <code>[GTR]</code> (0 к.) &rarr; <code>[PNO]</code> (+6 к.) &rarr; <code>[PCM]</code> (+12 к.).'),
            ("[P+ARP]", '<code>[GTR]</code> держит 3-звучный аккорд, меж тем как <code>[PNO]</code> перебирает удержанныя клавиши.'),
            ("[D+ARP]", 'Перебор (арпеджио) удержанных звуков при совместном унисоне <code>[GTR]</code> + <code>[PNO]</code>.'),
            ("[T+ARP]", 'Тройной перебор, на каждом шаге возбуждающий все 3 снасти: <code>[GTR]</code> + <code>[PNO]</code> + <code>[PCM]</code>.'),
            ("[T+HRM]", 'Тройной унисон всех снастей с диатоническим созвучием и нижним октавным басом.'),
            ("[TARPH]", 'Тройной гармонизованный перебор, исполняющий созвучные шаги всеми тремя снастями.'),
            ("[ARPH]", 'Одиночный перебор с добавлением текущаго интервала <code>HARM INT</code> на каждом шаге.'),
            ("[ARP]", 'Обычный перебор одного гнезда (<code>UP</code>, <code>DOWN</code>, <code>UP-DOWN</code>; скорость по Pad 2 Start).'),
        ],
        "s3_hdr": '3. Созвучия SN76489 PSG &amp; Стерео-Отголосок',
        "s3_badge": "MODE + PAD 2",
        "s3_th": ['Управление', 'Образы &amp; Акустическое Действие'],
        "s3_rows": [
            ("<strong>Созвучия PSG</strong><br/><span class='sub-ctrl'>Mode + Pad 2 &larr;/&rarr;</span>", '11 прямоугольных обертоновых и басовых слоев: <code>OFF</code>, <code>-10</code>, <code>-20</code>, <code>DUO (-10/-20)</code>, <code>5TH (+7)</code>, <code>SUB+5TH</code>, <code>3RD:MDN</code>, <code>MDN+SUB</code>, <code>6TH:PRS</code>, <code>OCT:PRS</code>, <code>YNG:3+0</code>.'),
            ("<strong>Стерео-Отголосок</strong><br/><span class='sub-ctrl'>Mode + Pad 2 &uarr;/&darr;</span>", 'Каналы YM2612 Ch 4 (левый <code>$80</code>) &amp; Ch 5 (правый <code>$40</code>) в 4 образах: <code>DLY:OFF</code>, <code>DLY:CHOR</code> (стерео-удвоение), <code>DLY:SLAP</code> (115/230 мс), <code>DLY:LONG</code> (215/430 мс).'),
        ],
        "s4_hdr": '4. Ударные Ритмы 808 &amp; Книга Модуляций',
        "s4_badge": "GROOVE + PB/TR",
        "s4_th": ['Свойство', 'Живое Сопровождение &amp; Переходы Ладов'],
        "s4_rows": [
            ("<strong>6 Ритмов Z80 808</strong><br/><span class='sub-ctrl'>Pad 2 Mode (Num +)</span>", 'Перемена <code>[OFF]</code>, <code>[ROC]</code> (рок 4/4), <code>[DOM]</code> (тяжелый бас), <code>[FNK]</code> (кибер-фанк), <code>[GLP]</code> (галоп), <code>[PNK]</code> (быстрый бой), <code>[HMR]</code> (молот и наковальня). Удержание 0.5 с выключает <code>[OFF]</code>.'),
            ("<strong>Книга 80 Переходов</strong><br/><span class='sub-ctrl'>Pad 1 Крестовина &uarr;/&darr;</span>", 'Переход к 20 многоступенным композиторским модуляциям (<code>PB 01..20</code>) и 60 цепям смены ладов (<code>TR 21..80</code>). Клавиши <code>&larr;/&rarr;</code> ведут по ступеням и опорным созвучиям.'),
        ],
        "s5_hdr": '5. Темперация &amp; Опорная Высота Строя',
        "s5_badge": "RAMEAU 1726 + HZ",
        "s5_th": ['Управление Строем', 'Калибровка Высоты &amp; Исторических Строев'],
        "s5_rows": [
            ("<strong>Рамо 1726 против 12-РДО</strong><br/><span class='sub-ctrl'>Page 1 #12-13</span>", 'Перестраивает делители F-Number YM2612, периоды SN76489 и шаг фазы ЦАП Z80 между классическою темперацией Жана-Филиппа Рамо 1726 года (чистыя терции 5/4) и 12-ступенным равномерным строем.'),
            ("<strong>4 Опорныя Высоты</strong><br/><span class='sub-ctrl'>Pad 2 Start (Num Ent)</span>", 'Мгновенная перестройка всех трех звуковых чипов: <code>440HZ</code> (стандарт ISO), <code>432HZ</code> (строй Верди / естественный), <code>444HZ</code> (высокий оркестровый) и <code>415HZ</code> (барочный строй; при Рамо зрится <code>R415HZ</code>).'),
        ],
    },
}


def make_vdp_hud_svg():
    # Exact 320x224 Sega Genesis VDP screen replica matching original English Page 2
    cx, cy = 82, 114
    ro, ri = 48, 22
    # Harmonic Minor: 1, 2, b3, 4, 5, b6, 7 -> indices 0, 2, 3, 5, 7, 8, 11
    active = {0, 2, 3, 5, 7, 8, 11}
    notes = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
    wedges = []
    for i in range(12):
        c_deg = -90 + i * 30
        a1, a2 = math.radians(c_deg - 15), math.radians(c_deg + 15)
        x1o, y1o = cx + ro * math.cos(a1), cy + ro * math.sin(a1)
        x2o, y2o = cx + ro * math.cos(a2), cy + ro * math.sin(a2)
        x2i, y2i = cx + ri * math.cos(a2), cy + ri * math.sin(a2)
        x1i, y1i = cx + ri * math.cos(a1), cy + ri * math.sin(a1)
        fill = "#8B5CF6" if i in active else "#1E293B"
        stroke = "#C4B5FD" if i in active else "#334155"
        d = (
            f"M {x1o:.2f} {y1o:.2f} A {ro} {ro} 0 0 1 {x2o:.2f} {y2o:.2f} "
            f"L {x2i:.2f} {y2i:.2f} A {ri} {ri} 0 0 0 {x1i:.2f} {y1i:.2f} Z"
        )
        wedges.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="1.0"/>')

    # 16-cell strip (Cells 0..15)
    cells = []
    sx0, sy0, cw, ch = 152, 92, 15.5, 42
    for c in range(16):
        pc = c % 12
        bx = sx0 + c * cw
        if c == 0:
            bg = "#5B21B6"
        elif pc in active:
            bg = "#8B5CF6"
        else:
            bg = "#1E293B"
        cells.append(f'<rect x="{bx:.1f}" y="{sy0}" width="{cw-1.2:.1f}" height="{ch}" fill="{bg}" stroke="#475569" stroke-width="0.7"/>')
    # Single grey Nut Bar before Fret 1 (between cell 0 and cell 1)
    nut_x = sx0 + cw - 1.2
    cells.append(f'<rect x="{nut_x:.1f}" y="{sy0-2}" width="2.2" height="{ch+4}" fill="#CBD5E1"/>')

    return f"""
    <svg width="420" height="218" viewBox="0 0 420 218" font-family="Liberation Mono, DejaVu Sans Mono, monospace">
      <rect x="1" y="1" width="418" height="216" rx="4" fill="#090D16" stroke="#334155" stroke-width="1.4"/>
      <!-- Top VDP Header -->
      <text x="14" y="19" font-size="8.6" font-weight="bold" fill="#E2E8F0">12-TONE TORUS &amp; M68K SYNTH WORKSTATION CC0</text>
      <text x="406" y="19" font-size="8.6" font-weight="bold" text-anchor="end" fill="#FACC15">[GTR]</text>
      <text x="14" y="32" font-size="8.4" font-weight="bold" fill="#FDE047">01/60 HARMONIC MINOR</text>
      <text x="406" y="32" font-size="8.4" font-weight="bold" text-anchor="end" fill="#FDE047">[C]</text>
      <text x="14" y="45" font-size="8.2" font-weight="bold" fill="#94A3B8">1  2  B3  4  5  B6  7  *  W - H -</text>
      <line x1="12" y1="51" x2="408" y2="51" stroke="#334155" stroke-width="1"/>

      <!-- Left: 12-Tone Torus -->
      {"".join(wedges)}
      <circle cx="{cx}" cy="{cy}" r="{ri-1}" fill="#090D16" stroke="#6366F1" stroke-width="1"/>

      <!-- Right: 16-Cell Strip -->
      {"".join(cells)}

      <!-- Bottom VDP Telemetry Block -->
      <line x1="12" y1="168" x2="408" y2="168" stroke="#334155" stroke-width="1"/>
      <text x="210" y="180" font-size="8.2" font-weight="bold" text-anchor="middle" fill="#F8FAFC">INST 00: SHRED LEAD GTR  OCT:4  440HZ</text>
      <text x="210" y="191" font-size="8.2" font-weight="bold" text-anchor="middle" fill="#38BDF8">[POLY]   <tspan fill="#FB7185">[OFF]</tspan></text>
      <text x="210" y="201" font-size="7.8" font-weight="bold" text-anchor="middle" fill="#CBD5E1">PSG:OFF  DLY:OFF</text>
      <text x="210" y="211" font-size="7.5" font-weight="bold" text-anchor="middle" fill="#94A3B8">DPAD:SC  A:MODE  B:KEY  C:---  ST:PLAY</text>
    </svg>
    """


CSS_MAIN_HUD = """
@page { size: letter portrait; margin: 0.20in 0.28in; }
body { font-family: "Noto Sans CJK JP", "Liberation Sans", "DejaVu Sans", Arial, sans-serif; color: #0F172A; font-size: 7.15pt; line-height: 1.22; margin: 0; }
.hdr { width: 100%; border-collapse: collapse; border-bottom: 2.2px solid #0F172A; margin-bottom: 4.5px; }
.hdr td { padding-bottom: 2px; vertical-align: middle; }
.title { font-size: 12.2pt; font-weight: 900; letter-spacing: 0.01em; }
.sub { font-size: 7.1pt; font-weight: 700; color: #475569; }
.badge { background: #1E1B4B; color: #FDE047; font-size: 6.9pt; font-weight: 800; padding: 2.5px 7px; border-radius: 3px; letter-spacing: 0.04em; }
.card { border: 1.2px solid #CBD5E1; border-radius: 5px; padding: 4px 6px; margin-bottom: 4.5px; background: #FFFFFF; }
.card-hdr-tbl { width: 100%; border-collapse: collapse; background: #1E293B; color: #FFFFFF; border-radius: 3px; margin-bottom: 3.5px; }
.card-hdr-tbl td { padding: 2.2px 6px; font-size: 7.6pt; font-weight: 900; letter-spacing: 0.02em; }
.card-hdr-tag { text-align: right; color: #FDE047; font-size: 6.6pt; font-weight: 800; }
.anat-box { border: 1.2px solid #94A3B8; border-radius: 4px; padding: 4px; margin-bottom: 4.5px; background: #F8FAFC; }
.callout-box { border: 1px solid #CBD5E1; border-left: 3.5px solid #6366F1; border-radius: 3px; padding: 3px 5.5px; margin-bottom: 3.5px; background: #FFFFFF; font-size: 6.75pt; line-height: 1.2; }
.callout-box.gold { border-left-color: #EAB308; background: #FEFCE8; }
.callout-box.blue { border-left-color: #0284C7; }
.callout-box.green { border-left-color: #10B981; }
.callout-t { font-weight: 900; font-size: 6.9pt; color: #0F172A; margin-bottom: 1px; }
table.tbl { width: 100%; border-collapse: collapse; font-size: 6.85pt; line-height: 1.2; }
table.tbl th { background: #E2E8F0; color: #0F172A; border: 1px solid #94A3B8; padding: 2px 4.5px; text-align: left; font-weight: 800; }
table.tbl td { border: 1px solid #CBD5E1; padding: 1.8px 4.5px; vertical-align: top; }
table.tbl tr:nth-child(even) td { background: #F8FAFC; }
.sub-ctrl { display: inline-block; background: #FCE7F3; color: #9D174D; font-size: 6.2pt; font-weight: 800; padding: 0.5px 3.5px; border-radius: 2px; margin-top: 1px; }
code { font-family: "Liberation Mono", "DejaVu Sans Mono", monospace; font-size: 6.45pt; background: #F1F5F9; border: 1px solid #CBD5E1; padding: 0 2px; border-radius: 2px; font-weight: 700; }
"""


def build_main_hud_pages(lang="en"):
    t = TEXT[lang]

    s1_trs = "".join(
        f'<tr><td style="white-space:nowrap;">{tag}</td><td>{eng}</td><td>{cap}</td></tr>'
        for tag, eng, cap in t["s1_rows"]
    )
    s2_trs = "".join(
        f'<tr><td style="white-space:nowrap;"><code>{tag}</code></td><td>{desc}</td></tr>'
        for tag, desc in t["s2_rows"]
    )
    s3_trs = "".join(
        f'<tr><td>{ctrl}</td><td>{eff}</td></tr>'
        for ctrl, eff in t["s3_rows"]
    )
    s4_trs = "".join(
        f'<tr><td>{feat}</td><td>{desc}</td></tr>'
        for feat, desc in t["s4_rows"]
    )
    s5_trs = "".join(
        f'<tr><td>{ctrl}</td><td>{desc}</td></tr>'
        for ctrl, desc in t["s5_rows"]
    )

    return f"""
    <table class="hdr"><tr>
      <td><div class="title">{t["p1_title"]}</div><div class="sub">{t["p1_sub"]}</div></td>
      <td style="text-align:right; white-space:nowrap;"><span class="badge">{t["p1_badge"]}</span></td>
    </tr></table>

    <div class="anat-box">
      <table class="card-hdr-tbl"><tr><td>{t["anat_hdr"]}</td><td class="card-hdr-tag">{t["anat_badge"]}</td></tr></table>
      <table style="width:100%; border-collapse:collapse;">
        <tr>
          <td style="width:57%; vertical-align:top; padding-right:5px;">{svg_img(make_vdp_hud_svg())}</td>
          <td style="width:43%; vertical-align:top;">
            <div class="callout-box gold"><div class="callout-t">{t["c1_t"]}</div>{t["c1_b"]}</div>
            <div class="callout-box"><div class="callout-t">{t["c2_t"]}</div>{t["c2_b"]}</div>
            <div class="callout-box blue"><div class="callout-t">{t["c3_t"]}</div>{t["c3_b"]}</div>
            <div class="callout-box green" style="margin-bottom:0;"><div class="callout-t">{t["c4_t"]}</div>{t["c4_b"]}</div>
          </td>
        </tr>
      </table>
    </div>

    <div class="card">
      <table class="card-hdr-tbl"><tr><td>{t["s1_hdr"]}</td><td class="card-hdr-tag">{t["s1_badge"]}</td></tr></table>
      <table class="tbl">
        <thead><tr><th style="width:9%;">{t["s1_th"][0]}</th><th style="width:24%;">{t["s1_th"][1]}</th><th style="width:67%;">{t["s1_th"][2]}</th></tr></thead>
        <tbody>{s1_trs}</tbody>
      </table>
    </div>

    <table style="width:100%; border-collapse:collapse;">
      <tr>
        <td style="width:53%; vertical-align:top; padding-right:4px;">
          <div class="card" style="margin-bottom:0;">
            <table class="card-hdr-tbl"><tr><td>{t["s2_hdr"]}</td><td class="card-hdr-tag">{t["s2_badge"]}</td></tr></table>
            <table class="tbl">
              <thead><tr><th style="width:18%;">{t["s2_th"][0]}</th><th style="width:82%;">{t["s2_th"][1]}</th></tr></thead>
              <tbody>{s2_trs}</tbody>
            </table>
          </div>
        </td>
        <td style="width:47%; vertical-align:top; padding-left:4px;">
          <div class="card">
            <table class="card-hdr-tbl"><tr><td>{t["s3_hdr"]}</td><td class="card-hdr-tag">{t["s3_badge"]}</td></tr></table>
            <table class="tbl">
              <thead><tr><th style="width:31%;">{t["s3_th"][0]}</th><th style="width:69%;">{t["s3_th"][1]}</th></tr></thead>
              <tbody>{s3_trs}</tbody>
            </table>
          </div>

          <div class="card">
            <table class="card-hdr-tbl"><tr><td>{t["s4_hdr"]}</td><td class="card-hdr-tag">{t["s4_badge"]}</td></tr></table>
            <table class="tbl">
              <thead><tr><th style="width:31%;">{t["s4_th"][0]}</th><th style="width:69%;">{t["s4_th"][1]}</th></tr></thead>
              <tbody>{s4_trs}</tbody>
            </table>
          </div>

          <div class="card" style="margin-bottom:0;">
            <table class="card-hdr-tbl"><tr><td>{t["s5_hdr"]}</td><td class="card-hdr-tag">{t["s5_badge"]}</td></tr></table>
            <table class="tbl">
              <thead><tr><th style="width:31%;">{t["s5_th"][0]}</th><th style="width:69%;">{t["s5_th"][1]}</th></tr></thead>
              <tbody>{s5_trs}</tbody>
            </table>
          </div>
        </td>
      </tr>
    </table>
    """


def main():
    parser = argparse.ArgumentParser(description="Build Main HUD & Engine Reference PDF")
    parser.add_argument("-o", "--output", default="main_hud_12_tone_torus_rom.pdf", help="Output PDF path")
    parser.add_argument("--lang", choices=sorted(TEXT.keys()), default="ru_arch", help="Language code (en, ja)")
    args = parser.parse_args()

    html = (
        f'<!DOCTYPE html><html lang="{args.lang}"><head><meta charset="utf-8">'
        f'<style>{CSS_MAIN_HUD}</style></head>'
        f'<body>{build_main_hud_pages(args.lang)}</body></html>'
    )
    HTML(string=html).write_pdf(args.output)
    print(f"Generated {args.output} ({args.lang})")


if __name__ == "__main__":
    main()
