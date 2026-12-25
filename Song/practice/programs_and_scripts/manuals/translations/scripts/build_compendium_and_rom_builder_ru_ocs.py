#!/usr/bin/env python3
"""
Standalone generator for:
PDF Compendium, Themes, POD Book Publishing & 68000 ROM Builder Guide (2 Pages)
Compatible with Python 3.9+ and WeasyPrint.
"""

import argparse
import base64
from weasyprint import HTML


def svg_img(svg_str, style=""):
    svg_xml = (
        svg_str
        .replace("&times;", "&#215;")
        .replace("&minus;", "&#8722;")
        .replace("&bull;", "&#8226;")
        .replace("&ndash;", "&#8211;")
        .replace("&mdash;", "&#8212;")
        .replace("&rarr;", "&#8594;")
        .replace("&le;", "&#8804;")
        .replace("&ge;", "&#8805;")
    )
    b64 = base64.b64encode(svg_xml.encode("utf-8")).decode("ascii")
    st = f' style="{style}"' if style else ""
    return f'<img src="data:image/svg+xml;base64,{b64}"{st}/>'


def make_pod_spread_svg(lang="en"):
    ns = "http://www.w3.org" + "/2000/svg"
    if lang == "ru_ocs":
        t_bleed = 'Ѡбрѣзъ / Загибъ переплѣта (0.125" МѦГК. &#8226; 0.591" KDP ТВ. &#8226; 0.750" LULU ТВ.)'
        t_back = 'Задьнꙗꙗ дъска Скрижалии (8.50" &#215; 11.00")'
        t_back_sub = 'Тайный свитъкъ + образьць гласа'
        t_isbn = 'ISBN / Знаменіе печати'
        t_spine = 'Хрьбьтъ книги (N &#215; тълщина)'
        t_front = 'Прѣдьнꙗꙗ дъска Скрижалии (8.50" &#215; 11.00")'
        t_front_sub = 'Книгы Чьрныѩ / Великаꙗ печать + письмена .pk3/.otf'
        t_gutter = 'Вънѫтрьнѥе поле: 0.375" (&le;150л.) &#8594; 0.875" (&gt;700л.)'
        t_caliper = 'Тълщина хартїѩ: Бѣла 0.002252" &#8226; Пьргаминъ 0.002500" &#8226; Цвѣтьна 0.002347"'
        t_out = 'Исходъ: &lt;out&gt;_interior.pdf + &lt;out&gt;_cover.pdf'
    else:
        t_bleed = 'BLEED / HARDCOVER WRAP (0.125" PB &#8226; 0.591" KDP HC &#8226; 0.750" LULU HC)'
        t_back = 'BACK COVER (8.50" &#215; 11.00")'
        t_back_sub = 'Auto-Indexed TOC + Scale Diagram'
        t_isbn = 'ISBN / BARCODE'
        t_spine = 'SPINE (N &#215; CALIPER)'
        t_front = 'FRONT COVER (8.50" &#215; 11.00")'
        t_front_sub = 'Grimoire / Detailed Emblem + .pk3/.otf Font'
        t_gutter = 'Interior Gutter: 0.375" (&le;150p) &#8594; 0.875" (&gt;700p)'
        t_caliper = 'Paper Caliper: White 0.002252" &#8226; Cream 0.002500" &#8226; Color 0.002347"'
        t_out = 'Outputs: &lt;out&gt;_interior.pdf + &lt;out&gt;_cover.pdf'

    return (
        f'<svg xmlns="{ns}" width="540" height="102" viewBox="0 0 540 102">'
        '<rect x="0" y="0" width="540" height="102" fill="#0B1120"/>'
        '<rect x="14" y="6" width="512" height="90" fill="#1E293B" stroke="#EF4444" stroke-width="1.2" stroke-dasharray="4,2"/>'
        f'<text x="270" y="15" font-family="DejaVu Sans, Noto Sans CJK JP, sans-serif" font-size="6.8" font-weight="800" fill="#FCA5A5" text-anchor="middle">{t_bleed}</text>'
        '<rect x="30" y="19" width="224" height="71" fill="#09090B" stroke="#94A3B8" stroke-width="1"/>'
        f'<text x="142" y="33" font-family="DejaVu Sans, Noto Sans CJK JP, sans-serif" font-size="8" font-weight="800" fill="#F8FAFC" text-anchor="middle">{t_back}</text>'
        f'<text x="142" y="45" font-family="DejaVu Sans, Noto Sans CJK JP, sans-serif" font-size="6.5" fill="#CBD5E1" text-anchor="middle">{t_back_sub}</text>'
        '<rect x="186" y="62" width="60" height="22" fill="#18181B" stroke="#EAB308" stroke-width="0.9" stroke-dasharray="2,2"/>'
        f'<text x="216" y="75" font-family="DejaVu Sans, Noto Sans CJK JP, sans-serif" font-size="5.8" font-weight="800" fill="#FDE047" text-anchor="middle">{t_isbn}</text>'
        '<rect x="254" y="19" width="32" height="71" fill="#172554" stroke="#EAB308" stroke-width="1.1"/>'
        f'<text x="270" y="55" font-family="DejaVu Sans, Noto Sans CJK JP, sans-serif" font-size="6.8" font-weight="900" fill="#FDE047" text-anchor="middle" transform="rotate(90 270 55)">{t_spine}</text>'
        '<rect x="286" y="19" width="224" height="71" fill="#09090B" stroke="#94A3B8" stroke-width="1"/>'
        f'<text x="398" y="33" font-family="DejaVu Sans, Noto Sans CJK JP, sans-serif" font-size="8" font-weight="800" fill="#F8FAFC" text-anchor="middle">{t_front}</text>'
        f'<text x="398" y="45" font-family="DejaVu Sans, Noto Sans CJK JP, sans-serif" font-size="6.5" fill="#CBD5E1" text-anchor="middle">{t_front_sub}</text>'
        f'<text x="398" y="58" font-family="DejaVu Sans, Noto Sans CJK JP, sans-serif" font-size="6.5" font-weight="700" fill="#38BDF8" text-anchor="middle">{t_gutter}</text>'
        f'<text x="398" y="70" font-family="DejaVu Sans, Noto Sans CJK JP, sans-serif" font-size="6.2" fill="#94A3B8" text-anchor="middle">{t_caliper}</text>'
        f'<text x="398" y="82" font-family="DejaVu Sans, Noto Sans CJK JP, sans-serif" font-size="6.2" fill="#A7F3D0" text-anchor="middle">{t_out}</text>'
        '</svg>'
    )


def make_rom_memory_map_svg(lang="en"):
    ns = "http://www.w3.org" + "/2000/svg"
    if lang == "ru_ocs":
        t_title = 'ТАЙНОПИСЬ ПАМѦТИ SEGA GENESIS 68000 / Z80 / SSF2 / XTE (generate_12_tone_torus-v429-cc0.py)'
        b0_h = 'BANK 0 НЕПОКОЛѢБИМЪ (&lt;$008000)'
        b0_1 = 'Заклѧтїꙗ 68k + доухъ ЦАП Z80'
        b0_2 = 'Бѫбьни 808 + WAV 00..16'
        b0_3 = '(Безъ распрѧ шины Z80 $6000)'
        s1_h = 'SLOTS 1..5 ($080000-$2FFFFF)'
        s1_1 = 'CC0 0..39 + WOPN 128..255'
        s1_2 = 'DetScaleLUT (4,096&#215;4w)'
        s1_3 = '60 гласъ + 80 скрижалии + Пѣснь'
        s6_h = 'SLOT 6 FM32 ($300000-$37FFFF)'
        s6_1 = 'Хранилище $A130FD ($A130FC XTE)'
        s6_2 = '9 709 гласовъ / листъ 512 КиБ'
        s6_3 = '26Б сѫти YM + 28Б имѧ HUD'
        s7_h = 'SLOT 7 PCM ($380000-$3FFFFF)'
        s7_1 = 'Хранилище $A130FF ($A130FE XTE)'
        s7_2 = '512 вълнъ / листъ 512 КиБ'
        s7_3 = 'Прѣносъ 1КБ &#8594; Z80 $A00B00'
        ram_1 = 'РАБОЧЕЕ ОЗУ 68K ($FF0000-$FFFFFF): USR FM 000..127 ($FF0300-$FF1DFF) &#8226; USR WAV 00..30 ($FF2000-$FF9FFF) &#8226; Вѣдьць гласа ($FFAC20) &#8226; Ходъ ($FFAD70)'
        ram_2 = 'Картриджъ: 6.94 МиБ = Mega EverDrive X3 &#8226; 31.94 МиБ = Pro &#8226; 47.94..128 МиБ = Расш. 8-битъ SSF2 &#8226; 255.94..4095.94 МиБ = XTE 16-битъ'
    else:
        t_title = 'SEGA GENESIS 68000 / Z80 / SSF2 / XTE MEMORY ARCHITECTURE (generate_12_tone_torus-v429-cc0.py)'
        b0_h = 'BANK 0 PINNED (&lt;$008000)'
        b0_1 = '68k Code + Z80 DAC Driver'
        b0_2 = '808 Drums + WAV 00..16'
        b0_3 = '(Zero Z80 $6000 contention)'
        s1_h = 'SLOTS 1..5 ($080000-$2FFFFF)'
        s1_1 = 'CC0 0..39 + WOPN 128..255'
        s1_2 = 'DetScaleLUT (4,096&#215;4w)'
        s1_3 = '60 Scales + 80 Playbook + Alb'
        s6_h = 'SLOT 6 FM32 ($300000-$37FFFF)'
        s6_1 = 'Reg $A130FD (or $A130FC XTE)'
        s6_2 = '9,709 patches / 512 KiB page'
        s6_3 = '26B YM data + 28B HUD name'
        s7_h = 'SLOT 7 PCM ($380000-$3FFFFF)'
        s7_1 = 'Reg $A130FF (or $A130FE XTE)'
        s7_2 = '512 waves / 512 KiB page'
        s7_3 = 'Staged 1KB &#8594; Z80 $A00B00'
        ram_1 = '68K WORK RAM ($FF0000-$FFFFFF): USR FM 000..127 ($FF0300-$FF1DFF) &#8226; USR WAV 00..30 ($FF2000-$FF9FFF) &#8226; Scale Detect ($FFAC20) &#8226; Scale Run ($FFAD70)'
        ram_2 = 'Flashcarts: 6.94 MiB = Mega EverDrive X3 &#8226; 31.94 MiB = Mega EverDrive Pro &#8226; 47.94..128 MiB = Exp 8-Bit SSF2 &#8226; 255.94..4095.94 MiB = XTE 16-Bit'

    return (
        f'<svg xmlns="{ns}" width="540" height="104" viewBox="0 0 540 104">'
        '<rect x="0" y="0" width="540" height="104" fill="#0B1120"/>'
        f'<text x="270" y="13" font-family="DejaVu Sans, Noto Sans CJK JP, sans-serif" font-size="7.4" font-weight="800" fill="#FDE047" text-anchor="middle">{t_title}</text>'
        '<rect x="10" y="19" width="122" height="50" fill="#1E3A8A" stroke="#60A5FA" stroke-width="1"/>'
        f'<text x="71" y="31" font-family="DejaVu Sans, Noto Sans CJK JP, sans-serif" font-size="7" font-weight="800" fill="#FFFFFF" text-anchor="middle">{b0_h}</text>'
        f'<text x="71" y="42" font-family="DejaVu Sans, Noto Sans CJK JP, sans-serif" font-size="6.2" fill="#DBEAFE" text-anchor="middle">{b0_1}</text>'
        f'<text x="71" y="53" font-family="DejaVu Sans, Noto Sans CJK JP, sans-serif" font-size="6.2" fill="#DBEAFE" text-anchor="middle">{b0_2}</text>'
        f'<text x="71" y="64" font-family="DejaVu Sans, Noto Sans CJK JP, sans-serif" font-size="6" fill="#93C5FD" text-anchor="middle">{b0_3}</text>'

        '<rect x="138" y="19" width="126" height="50" fill="#1E293B" stroke="#94A3B8" stroke-width="1"/>'
        f'<text x="201" y="31" font-family="DejaVu Sans, Noto Sans CJK JP, sans-serif" font-size="7" font-weight="800" fill="#F8FAFC" text-anchor="middle">{s1_h}</text>'
        f'<text x="201" y="42" font-family="DejaVu Sans, Noto Sans CJK JP, sans-serif" font-size="6.2" fill="#CBD5E1" text-anchor="middle">{s1_1}</text>'
        f'<text x="201" y="53" font-family="DejaVu Sans, Noto Sans CJK JP, sans-serif" font-size="6.2" fill="#CBD5E1" text-anchor="middle">{s1_2}</text>'
        f'<text x="201" y="64" font-family="DejaVu Sans, Noto Sans CJK JP, sans-serif" font-size="6" fill="#94A3B8" text-anchor="middle">{s1_3}</text>'

        '<rect x="270" y="19" width="128" height="50" fill="#311042" stroke="#C084FC" stroke-width="1"/>'
        f'<text x="334" y="31" font-family="DejaVu Sans, Noto Sans CJK JP, sans-serif" font-size="7" font-weight="800" fill="#F3E8FF" text-anchor="middle">{s6_h}</text>'
        f'<text x="334" y="42" font-family="DejaVu Sans, Noto Sans CJK JP, sans-serif" font-size="6.2" fill="#E9D5FF" text-anchor="middle">{s6_1}</text>'
        f'<text x="334" y="53" font-family="DejaVu Sans, Noto Sans CJK JP, sans-serif" font-size="6.2" fill="#E9D5FF" text-anchor="middle">{s6_2}</text>'
        f'<text x="334" y="64" font-family="DejaVu Sans, Noto Sans CJK JP, sans-serif" font-size="6" fill="#D8B4FE" text-anchor="middle">{s6_3}</text>'

        '<rect x="404" y="19" width="126" height="50" fill="#064E3B" stroke="#34D399" stroke-width="1"/>'
        f'<text x="467" y="31" font-family="DejaVu Sans, Noto Sans CJK JP, sans-serif" font-size="7" font-weight="800" fill="#ECFDF5" text-anchor="middle">{s7_h}</text>'
        f'<text x="467" y="42" font-family="DejaVu Sans, Noto Sans CJK JP, sans-serif" font-size="6.2" fill="#A7F3D0" text-anchor="middle">{s7_1}</text>'
        f'<text x="467" y="53" font-family="DejaVu Sans, Noto Sans CJK JP, sans-serif" font-size="6.2" fill="#A7F3D0" text-anchor="middle">{s7_2}</text>'
        f'<text x="467" y="64" font-family="DejaVu Sans, Noto Sans CJK JP, sans-serif" font-size="6" fill="#6EE7B7" text-anchor="middle">{s7_3}</text>'

        '<rect x="10" y="74" width="520" height="24" fill="#0F172A" stroke="#475569" stroke-width="0.9"/>'
        f'<text x="270" y="84.5" font-family="DejaVu Sans, Noto Sans CJK JP, sans-serif" font-size="6.2" font-weight="700" fill="#E2E8F0" text-anchor="middle">{ram_1}</text>'
        f'<text x="270" y="94.5" font-family="DejaVu Sans, Noto Sans CJK JP, sans-serif" font-size="6.1" font-weight="700" fill="#7DD3FC" text-anchor="middle">{ram_2}</text>'
        '</svg>'
    )


CSS = """
@page { size: letter portrait; margin: 0.24in 0.30in; }
* { box-sizing: border-box; }
body { margin: 0; padding: 0; font-family: "Noto Sans CJK JP", "DejaVu Sans", "DejaVu Sans", DejaVu Sans, sans-serif; color: #0F172A; font-size: 7.45pt; line-height: 1.24; }
.page { width: 100%; page-break-after: always; break-after: page; }
.page:last-child { page-break-after: auto; break-after: auto; }
.hdr { width: 100%; border-collapse: collapse; margin-bottom: 4.5px; border-bottom: 2px solid #0F172A; padding-bottom: 2.5px; }
.hdr-title { font-size: 13.0pt; font-weight: 900; letter-spacing: 0.03em; color: #0F172A; }
.hdr-sub { font-size: 7.3pt; color: #475569; font-weight: 600; }
.hdr-badge { background: #0F172A; color: #FDE047; font-size: 6.8pt; font-weight: 800; padding: 2.5px 6px; border-radius: 3px; letter-spacing: 0.05em; }
.card { border: 1px solid #CBD5E1; border-radius: 5px; background: #F8FAFC; padding: 4px 6px; margin-bottom: 4.5px; break-inside: avoid; }
.card-hdr { width: 100%; border-collapse: collapse; margin-bottom: 2.5px; border-bottom: 1px solid #E2E8F0; padding-bottom: 2px; }
.card-title { font-size: 8.0pt; font-weight: 900; color: #0F172A; letter-spacing: 0.02em; }
.card-tag { background: #1E293B; color: #F8FAFC; font-size: 6.15pt; font-weight: 800; padding: 1.5px 5px; border-radius: 3px; }
.tbl { width: 100%; border-collapse: collapse; font-size: 7.05pt; }
.tbl th { background: #1E293B; color: #F8FAFC; text-align: left; padding: 1.9px 4.5px; font-weight: 800; font-size: 6.65pt; }
.tbl td { padding: 1.75px 4.5px; border-bottom: 1px solid #E2E8F0; vertical-align: top; }
.tbl tr:nth-child(even) td { background: #FFFFFF; }
.two-col { width: 100%; border-collapse: collapse; table-layout: fixed; }
.col-l { width: 49.3%; vertical-align: top; padding-right: 4px; }
.col-r { width: 50.7%; vertical-align: top; padding-left: 4px; }
code { font-family: "Liberation Mono", "DejaVu Sans Mono", monospace; font-size: 6.55pt; background: #E2E8F0; padding: 0.5px 2.5px; border-radius: 2px; color: #0F172A; }
.cmd-box { background: #0F172A; color: #E2E8F0; font-family: "Liberation Mono", "DejaVu Sans Mono", monospace; font-size: 5.95pt; line-height: 1.21; padding: 3.8px 5.5px; border-radius: 4px; border: 1px solid #334155; }
.cmd-lbl { color: #FDE047; font-weight: 800; }
.cmd-hi { color: #7DD3FC; }
.svg-box { text-align: center; background: #0B1120; border-radius: 4px; padding: 2px; margin-bottom: 3px; }
.pill { display: inline-block; padding: 1px 4px; border-radius: 2px; font-size: 6.3pt; font-weight: 800; margin: 1px 1px; border: 1px solid #94A3B8; background: #FFFFFF; }
"""


def build_html(lang="en"):
    if lang == "ru_ocs":
        return f"""<!DOCTYPE html>
<html lang="ja">
<head><meta charset="utf-8"><style>{CSS}</style></head>
<body>

<!-- ==================== PAGE 1: PDF COMPENDIUM, THEMES & POD PUBLISHING ==================== -->
<div class="page">
  <table class="hdr">
    <tr>
      <td>
        <div class="hdr-title">ДРѤВНѤСЛОВѢНЬСКЫ СКРИЖАЛИ PDF, ЦВѢТЬНИ КРѪЗИ И ПЕЧАТЬ POD</div>
        <div class="hdr-sub">generate_12_tone_torus-v429-cc0.py &bull; 60 гласъ, 12-гласьный свитъкъ на 24 лада, 20 скрижалии прѣходъ и печать POD</div>
      </td>
      <td style="text-align:right; vertical-align:middle;"><span class="hdr-badge">WEASYPRINT + DEVUAN LINUX</span></td>
    </tr>
  </table>

  <div class="card">
    <table class="card-hdr"><tr><td class="card-title">1. Оустроенїе Книгы, испълненїе листъ, чисти листи и главизны</td><td style="text-align:right;"><span class="card-tag">ВЬСИ 60 ГЛАСЪ &bull; 8 ЧАСТИИ</span></td></tr></table>
    <table class="tbl">
      <tr><th style="width:28%;">Ключь CLI и знаменїꙗ</th><th style="width:72%;">Дѣйство на начьртанїе и раздѣленїе листъ</th></tr>
      <tr><td><code>--instrument {{both,guitar,keyboard}}</code></td><td>Начьртаѥтъ стрѫньный крѫгъ гоуслии (0&ndash;15), прѣложѥный клавирьный станъ (<code>--keyboard-root</code> + <code>--keyboard-extra-roots</code> или <code>--keyboard-all-roots</code>), или оба вькоупѣ (исходьно: <code>both</code>).</td></tr>
      <tr><td><code>--per-page N</code> и <code>--page-fill</code></td><td>Назначаѥтъ число таблиць на единъ листъ (исходьно <code>3</code>). Ключь <code>--page-fill</code> правитъ просвѣтъмь по высотѣ: <code>default</code>, <code>spread</code> (равьномѣрьно простѧженїе), <code>notes</code> (дольнѩѧ строки дѣлꙗ тайныхъ замѣтокъ), <code>interleaved</code> (междю таблицами) или <code>&lt;scales&gt;:&lt;transitions&gt;</code> особьно.</td></tr>
      <tr><td><code>--atlas</code> и <code>--atlas-per-page 1..5</code></td><td>Прилагаѥтъ многогоусьльный свитъкъ въ 12 гласѣхъ на 24 лада (6-стр., 8-стр., 5-стр. и 4-стр. баси + 3-октавьный клавирьный станъ). <code>1</code> = пълнолистьный отъвѣсьный грифъ (<code>787pp</code>), <code>5</code> = 5 съжатыхъ попрѣчьныхъ грифъ на листъ (<code>140pp</code>). Ключь <code>--atlas-keys E A D</code> избираѥтъ потрѣбьны гласы.</td></tr>
      <tr><td><code>--transitions</code> / <code>--transitions-only</code></td><td>Въключаѥтъ 20 скрижалии прѣходъ дѣлꙗ пѣвьць (по 4 на листъ) и 60 таблиць съпѫтьныхъ, опорныхъ и съвѧзоуѭщихъ прѣходъ (по 3 на листъ).</td></tr>
      <tr><td><code>--piano-uniform-off</code></td><td>Ради събереженїꙗ чьрнилъ окрашаѥтъ чюждиѩ чьрныѩ клавишѧ въ единъ цвѣтъ съ чюждиими бѣлыими: <code>none</code> (исходьно), <code>interior</code>, <code>all</code> или <code>back</code>.</td></tr>
      <tr><td><code>--flyleaves [duplex|saddle]</code></td><td>Прилагаѥтъ чистыѩ листы дѣлꙗ домашнꙗго двостороньнꙗго тисканїꙗ (<code>duplex</code> = чьтьныѩ тетради, <code>saddle</code> = кратьно 4). <strong>Дѣлꙗ KDP/Lulu POD оставити:</strong> печатнꙗ вьклѣиваѥтъ своѩ чистыѩ листы, и поусти листи въ начѧлѣ или коньци творѧтъ отъказъ пріѩтїꙗ (при <code>--pod</code> отъключаѥтъ сѧ самочиньно съ добивькою до чьтьнаго числа листъ).</td></tr>
      <tr><td><code>--section-breaks [recto|page]</code></td><td>Въставлꙗѥтъ раздѣлительныя листы междю главьныими частьми (гоусли, клавишѧ, свитъкъ, прѣходи): <code>recto</code> отъврьзаѥтъ вьсꙗкѫ главизноу съ нечьтьнаго десьнаго листа, <code>page</code> въставлꙗѥтъ 1 чистъ листъ.</td></tr>
      <tr><td><code>--scale</code> / <code>--part</code> / <code>--only-highlighted</code></td><td>Избираѥтъ гласы по части имєне, по главизнѣ (<code>Part 1</code>..<code>Part 8</code>) или оставлꙗѥтъ тъкмо 11 главьныхъ обиходьныхъ гласъ. Ключь <code>--svg --svg-dir DIR</code> исходить отъдѣльныя крѫгы SVG въ мѣсто PDF.</td></tr>
    </table>
  </div>

  <table class="two-col">
    <tr>
      <td class="col-l">
        <div class="card">
          <table class="card-hdr"><tr><td class="card-title">2. Вьси 14 вълхъвьныхъ цвѣтьныхъ крѫгъ</td><td style="text-align:right;"><span class="card-tag">--theme / --covers-theme</span></td></tr></table>
          <div style="margin-bottom:3px;">
            <span class="pill">light (Бѣлъ листъ)</span>
            <span class="pill" style="background:#09090B;color:#FFF;">grimoire (Чьрныѩ книгы)</span>
            <span class="pill" style="background:#0B0F19;color:#F8FAFC;">dark (Обсидїанъ)</span>
            <span class="pill" style="background:#06080F;color:#FDE68A;">stained-glass</span>
            <span class="pill" style="background:#0D090A;color:#FECACA;">cathedral</span>
            <span class="pill" style="background:#1C140D;color:#FDE68A;">baroque</span>
            <span class="pill" style="background:#09090B;color:#F87171;">warbeast</span>
            <span class="pill" style="background:#FEF9C3;color:#422006;">yngwie</span>
            <span class="pill" style="background:#090414;color:#F5D0FE;">jp86</span>
            <span class="pill" style="background:#0F0D15;color:#D8B4FE;">doom</span>
            <span class="pill" style="background:#F5EFE6;color:#28211B;">parchment</span>
            <span class="pill" style="background:#0A192F;color:#BAE6FD;">blueprint</span>
            <span class="pill" style="background:#09090B;color:#E4E4E7;">ebony</span>
            <span class="pill" style="background:#030D06;color:#86EFAC;">phosphor</span>
          </div>
          <table class="tbl">
            <tr><th style="width:36%;">Ключь цвѣта / оустоꙗ</th><th style="width:64%;">Тънькое прѣображенїе цвѣта</th></tr>
            <tr><td><code>--color #ON:#OFF</code></td><td>Прѣопрѣдѣлꙗѥтъ шестнадцатеричьныѩ цвѣты стѫпьнии гласа и чюждиихъ тонъ (равьно дѣйствоуѭтъ <code>--cover-color</code> и <code>--back-color</code>).</td></tr>
            <tr><td><code>--root-shade-target</code></td><td>Оуказоуѥтъ мѣсто отътѣненїꙗ оустоꙗ (стѫпьнь 0): <code>strip</code> (исходьно), <code>torus</code> или <code>both</code> (съвмѣстьно съ <code>--root-shade darker|lighter|none</code>).</td></tr>
            <tr><td><code>--nut-preset NAME</code></td><td>12 готовыхъ порожькъ: <code>grey</code>, <code>grey-alt</code>, <code>gold</code>, <code>brass</code>, <code>bone</code>, <code>priest</code>, <code>jp86</code>, <code>amber</code>, <code>genesis</code>, <code>doom</code>, <code>emerald</code>.</td></tr>
          </table>
        </div>
      </td>
      <td class="col-r">
        <div class="card">
          <table class="card-hdr"><tr><td class="card-title">3. Дъскы, тайныѩ письмена и разборъ съборникъ</td><td style="text-align:right;"><span class="card-tag">--book &bull; .pk3/.zip/.otf</span></td></tr></table>
          <table class="tbl">
            <tr><th style="width:37%;">Ключь дъскы / письмене</th><th style="width:63%;">Чинъ испълненїꙗ</th></tr>
            <tr><td><code>--book</code> / <code>--covers-theme</code></td><td>Прилагаѥтъ прѣдьнѭѭ и задьнѭѭ дъскы переплѣта. Дозволꙗѥтъ съчетати бѣлъ вънѫтрьній блѡкъ (<code>--theme light</code>) съ чьрныими дъсками (<code>--covers-theme grimoire</code>).</td></tr>
            <tr><td><code>--cover-style</code> / <code>--back-style</code></td><td><code>grimoire</code> (строгаꙗ печать + тайный свитъкъ) или <code>detailed</code> (пълныѩ вѣсти, оусловьныѩ знаменїꙗ и строка вызова).</td></tr>
            <tr><td><code>--cover-font-file PATH</code></td><td>Вънѣдрꙗѥтъ отъдѣльное письмѧ <code>.otf</code>, <code>.ttf</code>, <code>.woff</code>, <code>.woff2</code> или разыскоуѥтъ письмена вънѫтри съборникъ <code>.pk3</code> / <code>.zip</code> (глѫбина <code>--cover-font-scan-depth 5</code>; хранилище <code>./fonts/</code> провѣрꙗѥтъ сѧ само).</td></tr>
            <tr><td><code>--cover-font PRESET</code></td><td>Въстроѥныѩ набори CSS: <code>metal</code> (Cinzel/Trajan), <code>gothic</code>, <code>classic</code> или <code>modern</code>.</td></tr>
            <tr><td><code>--cover-scale</code> / <code>--back-scale</code></td><td>Назначаѥтъ знаменьный крѫгъ прѣдьнѩѧ дъскы (исходьно <code>Diminished 7th Arpeggio</code>) и образьць задьнѩѧ дъскы (<code>Harmonic Minor</code>, <code>--back-layout faceted-piano</code>).</td></tr>
          </table>
        </div>
      </td>
    </tr>
  </table>

  <div class="card" style="margin-bottom:0;">
    <table class="card-hdr"><tr><td class="card-title">4. Типографьскаꙗ печать по требованїю POD (--pod)</td><td style="text-align:right;"><span class="card-tag">РАЗВОРОТЪ ДЪСКЪ + ХРЬБЬТЪ KDP &amp; LULU</span></td></tr></table>
    <div class="svg-box">{svg_img(make_pod_spread_svg(lang), "width:100%; height:auto; display:block;")}</div>
    <table class="tbl">
      <tr><th style="width:27%;">Чинъ --pod</th><th style="width:21%;">Ѡбрѣзъ и вылети</th><th style="width:52%;">Исчисленїе хрьбьта, вънѫтрьнѥе поле и исходьнии свитъци</th></tr>
      <tr><td><code>white</code> / <code>cream</code> / <code>color</code></td><td>8.5"&times;11" + <code>0.125"</code> обрѣзъ</td><td>Разворотъ мѧгкыѩ дъскы + подвижьное вънѫтрьнѥе поле (<code>0.375"</code> при &le;150 л. до <code>0.875"</code> при &gt;700 л.) и книжьный блѡкъ съ выравьненыимь чьтьныимь числомь листъ.</td></tr>
      <tr><td><code>*-home</code> (напр. <code>color-home</code>)</td><td>8.5"&times;11" + <code>0.125"</code> обрѣзъ</td><td>Творитъ тъжде разворотъ дъскы, нъ съхранꙗѥтъ равьное поле <code>0.340"</code> въ книжьнѣмь блѡцѣ дѣлꙗ домашнꙗго двостороньнꙗго тисканїꙗ.</td></tr>
      <tr><td><code>*-kdp-hardcover</code></td><td>8.5"&times;11" + <code>0.591"</code> загибъ</td><td>Разворотъ твьрда переплѣта Amazon KDP (<code>хрьбьтъ = л. &times; тълщина + 0.160"</code>, дѣлꙗ книгъ <code>75..550</code> листъ).</td></tr>
      <tr><td><code>*-lulu-hardcover</code></td><td>8.5"&times;11" + <code>0.750"</code> загибъ</td><td>Разворотъ твьрда переплѣта Lulu Casewrap (<code>хрьбьтъ = л. &times; тълщина + 0.250"</code>, дѣлꙗ книгъ <code>24..800</code> листъ).</td></tr>
    </table>
  </div>
</div>

<!-- ==================== PAGE 2: 68000 ROM BUILDER & REAL-WORLD COMMAND RECIPES ==================== -->
<div class="page">
  <table class="hdr">
    <tr>
      <td>
        <div class="hdr-title">КОУЗЬНѦ ПЗУ SEGA GENESIS 68000 И ИСПЫТАНАѦ ЗАКЛѦТЇѦ СЪБОРКЫ</div>
        <div class="hdr-sub">generate_12_tone_torus-v429-cc0.py &bull; Чинъ ковькы vasmm68k_mot, вънѣшьнꙗꙗ съкровища FM/WAV/Scala и вѣрьныѩ образъци</div>
      </td>
      <td style="text-align:right; vertical-align:middle;"><span class="hdr-badge">M68K + YM2612 + Z80</span></td>
    </tr>
  </table>

  <div class="card">
    <table class="card-hdr"><tr><td class="card-title">1. Тайнопись памѧти 68000 и прѣключенїе хранилищь SSF2 / XTE</td><td style="text-align:right;"><span class="card-tag">НЕПОКОЛѢБИМЫЙ BANK-0 ДѢЛѦ Z80</span></td></tr></table>
    <div class="svg-box">{svg_img(make_rom_memory_map_svg(lang), "width:100%; height:auto; display:block;")}</div>
  </div>

  <div class="card">
    <table class="card-hdr"><tr><td class="card-title">2. Ключи коузьньца ПЗУ и призывъ вънѣшьниихъ звоуковыхъ съкровищь</td><td style="text-align:right;"><span class="card-tag">--genesis-asm FILE.asm</span></td></tr></table>
    <table class="tbl">
      <tr><th style="width:28%;">Ключь CLI и доводъ</th><th style="width:72%;">Выплавька ПЗУ, прѣложенїе гласовъ и дѣйство въ желѣзѣ</th></tr>
      <tr><td><code>--genesis-asm FILE.asm</code></td><td>Исходить пълный исходьный свитокъ ассемблера Motorola 68000 (<code>vasmm68k_mot -Fbin -o out.bin file.asm</code>). Съчетаѥтъ сѧ съ <code>--scale</code> и <code>--part</code> дѣлꙗ выплавькы ПЗУ избраныхъ гласъ.</td></tr>
      <tr><td><code>--cc0-instruments</code> / <code>--use-wopn</code></td><td><code>--cc0-instruments</code> (исходьно) коуѥтъ вольное достоꙗнїе CC0 (<code>INST 00..39</code>). <code>--use-wopn</code> вълагаѥтъ <code>xg.wopn</code> / <code>gm.wopn</code> въ <code>INST 128..255</code> (<code>--wopn-bank file.wopn</code> оуказоуѥтъ свой свитъкъ).</td></tr>
      <tr><td><code>--tfi-patches PATH [...]</code></td><td>Извличаѥтъ 42-байтьныѩ гласы YM2612 <code>.tfi</code> изъ свитъкъ, хранилищь и съборникъ <code>.zip</code> / <code>.pk3</code> въ <code>INST 512+</code>. Отъсѣиваѥтъ нѣмыѩ слѣпькы и выравьниваѥтъ силоу несоущихъ (<code>--raw-tfi</code> отъключаѥтъ правькоу, <code>--tfi-filter WORD</code> избираѥтъ по имєни).</td></tr>
      <tr><td><code>--ssf2-fm-bank</code> / <code>--max-fm-patches</code></td><td>Възбоуждаѥтъ 32-битьное прѣключенїе хранилищь FM въ окънѣ SSF2 Slot 6 (<code>$A130FD</code>): 9 709 гласовъ на листъ 512 КиБ (26Б сѫти YM2612 + 28Б имѧ HUD). Расширꙗѥтъ запасъ отъ 32 256 до 2 418 053+ гласовъ безъ прѣпълненїꙗ Bank 0.</td></tr>
      <tr><td><code>--pcm-waves PATH [...]</code></td><td>Ѡбращаѥтъ 8/16/24-битьныѩ свитъкы <code>.wav</code>, <code>.pcm</code>, <code>.raw</code>, <code>.bin</code>, <code>.zip</code>, <code>.pk3</code> въ 1024-байтьныѩ 4-перїодьныѩ вълны Z80 (<code>WAV 017+</code>) съ оусиленїѥмь главьнаго тона и мьрцанїѥмь лика PPG (<code>--raw-pcm</code> безъ дѣланїꙗ, <code>--max-pcm-waves</code> оуказоуѥтъ прѣдѣлъ).</td></tr>
      <tr><td><code>--scl-file FILE.scl</code></td><td>Замѣнꙗѥтъ строй Ѥчейкы 1 (исходьно: фрѧжьскый строй Рамо 1726 лѣта) произвольнымь 12-стѫпьньнымь строѥмь Scala <code>.scl</code>, заново исчислꙗѩ числа F-Number дѣлꙗ YM2612, дѣлителѧ SN76489 и шагы фазы ЦАП Z80.</td></tr>
      <tr><td><code>--no-album</code> и <code>--slave-stub-asm</code></td><td><code>--no-album</code> исключаѥтъ <code>album_tracks_v39.py</code> (~1.16 МиБ) ради льгькыѩ выплавькы ѥдинѣхъ тъкмо гласъ. <code>--slave-stub-asm stub.asm</code> исходить 32-КиБ заглоушькоу дѣлꙗ вѣрьныѩ ведомыѩ приставы въ вратѣхъ расширенїꙗ (Чинъ 3).</td></tr>
    </table>
  </div>

  <table class="two-col" style="margin-bottom:4px;">
    <tr>
      <td class="col-l">
        <div class="card" style="margin-bottom:0;">
          <table class="card-hdr"><tr><td class="card-title">3. Стѫпьни объѥма ПЗУ (--max-rom-mb)</td><td style="text-align:right;"><span class="card-tag">LINEAR &rarr; SSF2 &rarr; XTE</span></td></tr></table>
          <table class="tbl">
            <tr><th style="width:27%;">Стѫпьнь памѧти</th><th style="width:31%;">--max-rom-mb</th><th style="width:42%;">Подъдрьжька желѣза и прѣдѣли</th></tr>
            <tr><td><strong>Прꙗмаꙗ адресацїꙗ</strong></td><td><code>0.25..4.0</code></td><td>Обычьна <code>SEGA MEGA DRIVE</code> (&le;4 МиБ, безъ хранилищь прѣключенїꙗ).</td></tr>
            <tr><td><strong>8-битъ SSF2 станд.</strong></td><td><code>6.0..32.0</code></td><td><code>SEGA SSF</code> (<code>$A130FD/$FF</code>). <code>6.94</code> = EverDrive X3, <code>31.94</code> = Pro.</td></tr>
            <tr><td><strong>8-битъ SSF2 расш.</strong></td><td><code>47.94..128.0</code></td><td>Листи 7..255 (до 127 488 вълнъ PCM или 2.41 млн гласовъ FM).</td></tr>
            <tr><td><strong>16-битъ XTE расш.</strong></td><td><code>255.94..4095.94</code></td><td><code>--xte-experimental</code> (словесьный распрѣдѣлитель <code>$A130FC/$FE</code>, до 4 ГиБ).</td></tr>
            <tr><td><span style="color:#64748B;">FEVERDREAM</span></td><td><code>4096..2097151.94</code></td><td>Испытательный прѣдѣлъ свышє 4 ГиБ (отъ 5 ГиБ до 2 ТиБ).</td></tr>
          </table>
        </div>
      </td>
      <td class="col-r">
        <div class="card" style="margin-bottom:0;">
          <table class="card-hdr"><tr><td class="card-title">4. Скорыѩ образъци коузьнѧ VASM и ПЗУ (v429)</td><td style="text-align:right;"><span class="card-tag">БЪСТРА ВЫПЛАВЬКА</span></td></tr></table>
          <div class="cmd-box">
            <div class="cmd-lbl"># A. Бъстра выплавька гласоваго ПЗУ CC0 + съборка двоичьнаго образа vasm:</div>
            <div class="cmd-hi">python3 generate_12_tone_torus-v429-cc0.py --no-album --genesis-asm 12t429.asm &amp;&amp; /opt/BIN/vasmm68k_mot -Fbin -o 12t429.bin 12t429.asm</div>
            <div class="cmd-lbl" style="margin-top:2.5px;"># B. Пълное ПЗУ съ пѣсньми + съкровища WOPN2 GM/XG (128..255):</div>
            <div>python3 generate_12_tone_torus-v429-cc0.py --use-wopn --genesis-asm 12t429_alb.asm &amp;&amp; /opt/BIN/vasmm68k_mot -Fbin -o 12t429_alb.bin 12t429_alb.asm</div>
            <div class="cmd-lbl" style="margin-top:2.5px;"># C. Своѩ хранилища .tfi FM + .wav PCM + строй Scala .scl:</div>
            <div>python3 generate_12_tone_torus-v429-cc0.py --no-album --tfi-patches ./fm/ --pcm-waves ./wavs/ --scl-file meantone.scl --genesis-asm custom.asm &amp;&amp; /opt/BIN/vasmm68k_mot -Fbin -o custom.bin custom.asm</div>
            <div class="cmd-lbl" style="margin-top:2.5px;"># D. Заглоушька ПЗУ дѣлꙗ ведомыѩ приставы по Чиноу 3 (32 КиБ):</div>
            <div>python3 generate_12_tone_torus-v429-cc0.py --slave-stub-asm stub.asm &amp;&amp; /opt/BIN/vasmm68k_mot -Fbin -o stub.bin stub.asm</div>
          </div>
        </div>
      </td>
    </tr>
  </table>

  <div class="card" style="margin-bottom:0;">
    <table class="card-hdr"><tr><td class="card-title">5. Испытанаѩ образъци дѣлꙗ Скрижалии и печати POD (v429 &mdash; 140 л. съжато и 787 л. пълный свитъкъ)</td><td style="text-align:right;"><span class="card-tag">CLEARKEYS &bull; KDP / LULU POD</span></td></tr></table>
    <div class="cmd-box">
      <div class="cmd-lbl"># 1. Главьныѩ Чьрныѩ Книгы (чьрныѩ дъскы + бѣли листи дѣлꙗ събереженїꙗ чьрнилъ + ClearKeys):</div>
      <div class="cmd-hi">python3 generate_12_tone_torus-v429-cc0.py --book --theme light --covers-theme grimoire --atlas --atlas-per-page 5 --transitions --piano-uniform-off all -o 12_tone_torus_master_grimoire_7pp_clearkeys_140pp-v429.pdf</div>
      <div class="cmd-hi">python3 generate_12_tone_torus-v429-cc0.py --book --theme light --covers-theme grimoire --atlas --atlas-per-page 1 --transitions --piano-uniform-off all -o 12_tone_torus_master_grimoire_clearkeys_787pp-v429.pdf</div>
      <div class="cmd-lbl" style="margin-top:2px;"># 2. Типографьскаꙗ мѧгкаꙗ дъска POD (140 л. съжато и 785 л. пълный свитъкъ &mdash; обрѣзъ 0.125" + подвижьный хрьбьтъ, безъ чистыхъ листъ):</div>
      <div>python3 generate_12_tone_torus-v429-cc0.py --pod color --theme light --covers-theme grimoire --atlas --atlas-per-page 5 --transitions --piano-uniform-off all -o 12_tone_torus_pod_pb_clearkeys_140pp-v429.pdf</div>
      <div>python3 generate_12_tone_torus-v429-cc0.py --pod color --theme light --covers-theme grimoire --atlas --atlas-per-page 1 --transitions --piano-uniform-off all -o 12_tone_torus_pod_pb_clearkeys_785pp-v429.pdf</div>
      <div class="cmd-lbl" style="margin-top:2px;"># 3. Типографьскый твьрдый переплѣтъ POD (Amazon KDP загибъ 0.591" [&le;550 л.] и Lulu 0.750" [140 л. и 785 л.]):</div>
      <div>python3 generate_12_tone_torus-v429-cc0.py --pod color-kdp-hardcover --theme light --covers-theme grimoire --atlas --atlas-per-page 5 --transitions --piano-uniform-off all -o 12_tone_torus_pod_kdp_hc_clearkeys_140pp-v429.pdf</div>
      <div>python3 generate_12_tone_torus-v429-cc0.py --pod color-lulu-hardcover --theme light --covers-theme grimoire --atlas --atlas-per-page 5 --transitions --piano-uniform-off all -o 12_tone_torus_pod_lulu_hc_clearkeys_140pp-v429.pdf</div>
      <div>python3 generate_12_tone_torus-v429-cc0.py --pod color-lulu-hardcover --theme light --covers-theme grimoire --atlas --atlas-per-page 1 --transitions --piano-uniform-off all -o 12_tone_torus_pod_lulu_hc_clearkeys_785pp-v429.pdf</div>
      <div class="cmd-lbl" style="margin-top:2px;"># 4. Домашьнꙗꙗ двостороньнꙗꙗ Книга (чисти листи + начѧло главизнъ съ нечьтьнаго десьнаго листа + своѥ письмѧ дъскы .pk3/.otf):</div>
      <div>python3 generate_12_tone_torus-v429-cc0.py --book --flyleaves duplex --section-breaks recto --theme light --covers-theme grimoire --cover-font-file font-anatolianmotif.pk3 --atlas --atlas-per-page 5 --transitions -o 12_tone_torus_duplex_book-v429.pdf</div>
    </div>
  </div>
</div>

</body>
</html>
"""
    return f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><style>{CSS}</style></head>
<body>

<!-- ==================== PAGE 1: PDF COMPENDIUM, THEMES & POD PUBLISHING ==================== -->
<div class="page">
  <table class="hdr">
    <tr>
      <td>
        <div class="hdr-title">PDF COMPENDIUM, THEMES &amp; POD BOOK PUBLISHING GUIDE</div>
        <div class="hdr-sub">generate_12_tone_torus-v429-cc0.py &bull; 60 Scales, 12-Key 24-Fret Atlas, 20-Recipe Playbook &amp; Press-Ready POD</div>
      </td>
      <td style="text-align:right; vertical-align:middle;"><span class="hdr-badge">WEASYPRINT + DEVUAN LINUX</span></td>
    </tr>
  </table>

  <div class="card">
    <table class="card-hdr"><tr><td class="card-title">1. COMPENDIUM EDITIONS, PAGE FILL, FLYLEAVES &amp; SECTION FLOW</td><td style="text-align:right;"><span class="card-tag">60 SCALES &bull; 8 PARTS</span></td></tr></table>
    <table class="tbl">
      <tr><th style="width:28%;">CLI Flag &amp; Values</th><th style="width:72%;">Layout Effect &amp; Pagination Behavior</th></tr>
      <tr><td><code>--instrument {{both,guitar,keyboard}}</code></td><td>Renders Guitar single-string loops (0&ndash;15), Transposed Piano rolls (<code>--keyboard-root</code> + <code>--keyboard-extra-roots</code> or <code>--keyboard-all-roots</code>), or both editions (default: <code>both</code>).</td></tr>
      <tr><td><code>--per-page N</code> &amp; <code>--page-fill</code></td><td>Sets cards per page (default <code>3</code>). <code>--page-fill</code> controls vertical spacing on Scales &amp; Transitions: <code>default</code>, <code>spread</code> (even vertical expansion), <code>notes</code> (bottom lined box), or <code>interleaved</code> (lined notes between cards), or split as <code>&lt;scales&gt;:&lt;transitions&gt;</code>.</td></tr>
      <tr><td><code>--atlas</code> &amp; <code>--atlas-per-page 1..5</code></td><td>Appends the 12-Key 24-Fret Multi-Instrument Atlas (6-Str, 8-Str, 5-Bass, 4-Bass + 3-Octave Piano). <code>1</code> = full-page vertical necks (<code>787pp</code>); <code>5</code> = 5 compact horizontal necks/page (<code>140pp</code>). Filter keys with <code>--atlas-keys E A D</code>.</td></tr>
      <tr><td><code>--transitions</code> / <code>--transitions-only</code></td><td>Includes the 20-recipe Songwriter's Modulation Playbook (4/page) + 60-scale Parallel/Pivot/Bridge transition maps (3/page).</td></tr>
      <tr><td><code>--piano-uniform-off</code></td><td>Colors inactive black piano keys identically to inactive white keys for clean ink-saving diagrams: <code>none</code> (default), <code>interior</code>, <code>all</code>, or <code>back</code>.</td></tr>
      <tr><td><code>--flyleaves [duplex|saddle]</code></td><td>Inserts extra blank inside-cover pages for home/local duplex printing (<code>duplex</code> = even signature; <code>saddle</code> = multiple of 4). <strong>Omit for KDP/Lulu POD:</strong> POD books use physical glued endpapers and reject blank front/back interior pages (<code>--pod</code> auto-disables flyleaves and pads odd counts to even).</td></tr>
      <tr><td><code>--section-breaks [recto|page]</code></td><td>Inserts blank separator pages between major book sections (Guitar, Keyboard, Atlas, Transitions): <code>recto</code> starts each section on an odd right-hand page; <code>page</code> always inserts a full blank separator page.</td></tr>
      <tr><td><code>--scale</code> / <code>--part</code> / <code>--only-highlighted</code></td><td>Filters scales by partial name or part (<code>Part 1</code>..<code>Part 8</code>), or restricts output to the 11 Session Core scales. Use <code>--svg --svg-dir DIR</code> to export standalone SVG rings instead of PDF.</td></tr>
    </table>
  </div>

  <table class="two-col">
    <tr>
      <td class="col-l">
        <div class="card">
          <table class="card-hdr"><tr><td class="card-title">2. ALL 14 VISUAL COLOR THEMES</td><td style="text-align:right;"><span class="card-tag">--theme / --covers-theme</span></td></tr></table>
          <div style="margin-bottom:3px;">
            <span class="pill">light (Studio White)</span>
            <span class="pill" style="background:#09090B;color:#FFF;">grimoire (Pitch Black)</span>
            <span class="pill" style="background:#0B0F19;color:#F8FAFC;">dark (Obsidian)</span>
            <span class="pill" style="background:#06080F;color:#FDE68A;">stained-glass</span>
            <span class="pill" style="background:#0D090A;color:#FECACA;">cathedral</span>
            <span class="pill" style="background:#1C140D;color:#FDE68A;">baroque</span>
            <span class="pill" style="background:#09090B;color:#F87171;">warbeast</span>
            <span class="pill" style="background:#FEF9C3;color:#422006;">yngwie</span>
            <span class="pill" style="background:#090414;color:#F5D0FE;">jp86</span>
            <span class="pill" style="background:#0F0D15;color:#D8B4FE;">doom</span>
            <span class="pill" style="background:#F5EFE6;color:#28211B;">parchment</span>
            <span class="pill" style="background:#0A192F;color:#BAE6FD;">blueprint</span>
            <span class="pill" style="background:#09090B;color:#E4E4E7;">ebony</span>
            <span class="pill" style="background:#030D06;color:#86EFAC;">phosphor</span>
          </div>
          <table class="tbl">
            <tr><th style="width:36%;">Color / Root Flag</th><th style="width:64%;">Customization</th></tr>
            <tr><td><code>--color #ON:#OFF</code></td><td>Overrides active/inactive hex colors (also <code>--cover-color</code>, <code>--back-color</code>).</td></tr>
            <tr><td><code>--root-shade-target</code></td><td>Applies root-0 contrast shading to <code>strip</code> (default), <code>torus</code>, or <code>both</code> (<code>--root-shade darker|lighter|none</code>).</td></tr>
            <tr><td><code>--nut-preset NAME</code></td><td>12 presets: <code>grey</code>, <code>grey-alt</code>, <code>gold</code>, <code>brass</code>, <code>bone</code>, <code>priest</code>, <code>jp86</code>, <code>amber</code>, <code>genesis</code>, <code>doom</code>, <code>emerald</code>.</td></tr>
          </table>
        </div>
      </td>
      <td class="col-r">
        <div class="card">
          <table class="card-hdr"><tr><td class="card-title">3. COVERS, CUSTOM FONTS &amp; ARCHIVE SCANNER</td><td style="text-align:right;"><span class="card-tag">--book &bull; .pk3/.zip/.otf</span></td></tr></table>
          <table class="tbl">
            <tr><th style="width:37%;">Cover / Font Flag</th><th style="width:63%;">Behavior</th></tr>
            <tr><td><code>--book</code> / <code>--covers-theme</code></td><td>Adds Front &amp; Back Covers. Mix ink-saving light interiors (<code>--theme light</code>) with pitch-black covers (<code>--covers-theme grimoire</code>).</td></tr>
            <tr><td><code>--cover-style</code> / <code>--back-style</code></td><td><code>grimoire</code> (minimal emblem + auto-indexed TOC) or <code>detailed</code> (full metadata, symbol legend &amp; CLI footer).</td></tr>
            <tr><td><code>--cover-font-file PATH</code></td><td>Embeds a standalone <code>.otf</code>, <code>.ttf</code>, <code>.woff</code>, <code>.woff2</code> or scans inside <code>.pk3</code> / <code>.zip</code> archives recursively (up to <code>--cover-font-scan-depth 5</code>; also auto-detects <code>./fonts/</code>).</td></tr>
            <tr><td><code>--cover-font PRESET</code></td><td>Built-in CSS font stacks: <code>metal</code> (Cinzel/Trajan), <code>gothic</code>, <code>classic</code>, or <code>modern</code>.</td></tr>
            <tr><td><code>--cover-scale</code> / <code>--back-scale</code></td><td>Sets the front emblem ring (default <code>Diminished 7th Arpeggio</code>) and back diagram (<code>Harmonic Minor</code>, <code>--back-layout faceted-piano</code>).</td></tr>
          </table>
        </div>
      </td>
    </tr>
  </table>

  <div class="card" style="margin-bottom:0;">
    <table class="card-hdr"><tr><td class="card-title">4. PRESS-READY PRINT-ON-DEMAND (POD) PUBLISHING (--pod)</td><td style="text-align:right;"><span class="card-tag">KDP &amp; LULU FULL WRAP + SPINE</span></td></tr></table>
    <div class="svg-box">{svg_img(make_pod_spread_svg(lang), "width:100%; height:auto; display:block;")}</div>
    <table class="tbl">
      <tr><th style="width:27%;">--pod Preset</th><th style="width:21%;">Trim &amp; Bleed</th><th style="width:52%;">Dynamic Spine, Gutter &amp; Output Files</th></tr>
      <tr><td><code>white</code> / <code>cream</code> / <code>color</code></td><td>8.5"&times;11" + <code>0.125"</code> bleed</td><td>Paperback full wrap + dynamic interior gutter (<code>0.375"</code> &le;150pp up to <code>0.875"</code> &gt;700pp) &amp; even-padded interior PDF.</td></tr>
      <tr><td><code>*-home</code> (e.g. <code>color-home</code>)</td><td>8.5"&times;11" + <code>0.125"</code> bleed</td><td>Generates the same paperback wrap cover while keeping uniform <code>0.340"</code> interior margins for home duplex laser/inkjet printing.</td></tr>
      <tr><td><code>*-kdp-hardcover</code></td><td>8.5"&times;11" + <code>0.591"</code> wrap</td><td>Amazon KDP Hardcover wrap (<code>spine = pages &times; caliper + 0.160"</code>, validated for <code>75..550</code> interior pages).</td></tr>
      <tr><td><code>*-lulu-hardcover</code></td><td>8.5"&times;11" + <code>0.750"</code> wrap</td><td>Lulu Casewrap Hardcover spread (<code>spine = pages &times; caliper + 0.250"</code>, validated for <code>24..800</code> interior pages).</td></tr>
    </table>
  </div>
</div>

<!-- ==================== PAGE 2: 68000 ROM BUILDER & REAL-WORLD COMMAND RECIPES ==================== -->
<div class="page">
  <table class="hdr">
    <tr>
      <td>
        <div class="hdr-title">SEGA GENESIS 68000 ROM BUILDER &amp; REAL-WORLD COMMAND RECIPES</div>
        <div class="hdr-sub">generate_12_tone_torus-v429-cc0.py &bull; vasmm68k_mot Build Pipeline, External FM/WAV/Scala Banks &amp; Verified Commands</div>
      </td>
      <td style="text-align:right; vertical-align:middle;"><span class="hdr-badge">M68K + YM2612 + Z80</span></td>
    </tr>
  </table>

  <div class="card">
    <table class="card-hdr"><tr><td class="card-title">1. 68000 HARDWARE MEMORY MAP &amp; SSF2 / XTE BANKING ARCHITECTURE</td><td style="text-align:right;"><span class="card-tag">Z80 BANK-0 INVARIANT</span></td></tr></table>
    <div class="svg-box">{svg_img(make_rom_memory_map_svg(lang), "width:100%; height:auto; display:block;")}</div>
  </div>

  <div class="card">
    <table class="card-hdr"><tr><td class="card-title">2. ROM BUILDER CLI FLAGS &amp; EXTERNAL SOUND BANK IMPORTERS</td><td style="text-align:right;"><span class="card-tag">--genesis-asm FILE.asm</span></td></tr></table>
    <table class="tbl">
      <tr><th style="width:28%;">CLI Flag &amp; Arguments</th><th style="width:72%;">ROM Synthesis, Patch Conversion &amp; Hardware Behavior</th></tr>
      <tr><td><code>--genesis-asm FILE.asm</code></td><td>Exports complete Motorola 68000 assembly source (<code>vasmm68k_mot -Fbin -o out.bin file.asm</code>). Combine with <code>--scale</code> or <code>--part</code> to build custom-scale ROMs.</td></tr>
      <tr><td><code>--cc0-instruments</code> / <code>--use-wopn</code></td><td><code>--cc0-instruments</code> (default) builds a 100% public-domain CC0 ROM (<code>INST 00..39</code>). <code>--use-wopn</code> auto-loads <code>xg.wopn</code> / <code>gm.wopn</code> into <code>INST 128..255</code> (or specify <code>--wopn-bank file.wopn</code>).</td></tr>
      <tr><td><code>--tfi-patches PATH [...]</code></td><td>Recursively imports 42-byte YM2612 <code>.tfi</code> files, folders, <code>.zip</code>, and <code>.pk3</code> archives into <code>INST 512+</code>. Auto-rejects silent rips and normalizes carrier TL (disable with <code>--raw-tfi</code>; filter names with <code>--tfi-filter WORD</code>).</td></tr>
      <tr><td><code>--ssf2-fm-bank</code> / <code>--max-fm-patches</code></td><td>Enables SSF2 Slot 6 (<code>$A130FD</code>) 32-bit FM banking (9,709 patches per 512 KiB page = 26B YM2612 data + 28B HUD name). Scales from 32,256 up to 2,418,053+ patches without overflowing Bank 0.</td></tr>
      <tr><td><code>--pcm-waves PATH [...]</code></td><td>Converts 8/16/24-bit <code>.wav</code>, <code>.pcm</code>, <code>.raw</code>, <code>.bin</code>, <code>.zip</code>, and <code>.pk3</code> files into 1,024-byte 4-period Z80 wavetables (<code>WAV 017+</code>) with fundamental reinforcement and PPG chorus shimmer (<code>--raw-pcm</code> disables processing; cap with <code>--max-pcm-waves</code>).</td></tr>
      <tr><td><code>--scl-file FILE.scl</code></td><td>Replaces Slot 1 temperament (default: embedded Rameau 1726 French Baroque) with any 12-tone Scala <code>.scl</code> tuning file, recalculating YM2612 F-Numbers, SN76489 periods, and Z80 DAC phase steps.</td></tr>
      <tr><td><code>--no-album</code> &amp; <code>--slave-stub-asm</code></td><td><code>--no-album</code> strips <code>album_tracks_v39.py</code> (~1.16 MiB) for fast scale-only ROM builds. <code>--slave-stub-asm stub.asm</code> emits the standalone 32 KiB 2nd-Genesis Slave Stub ROM for Expansion Port Option 3.</td></tr>
    </table>
  </div>

  <table class="two-col" style="margin-bottom:4px;">
    <tr>
      <td class="col-l">
        <div class="card" style="margin-bottom:0;">
          <table class="card-hdr"><tr><td class="card-title">3. ROM CAPACITY TIERS (--max-rom-mb)</td><td style="text-align:right;"><span class="card-tag">LINEAR &rarr; SSF2 &rarr; XTE</span></td></tr></table>
          <table class="tbl">
            <tr><th style="width:27%;">Mapper Tier</th><th style="width:31%;">--max-rom-mb</th><th style="width:42%;">Hardware &amp; Limits</th></tr>
            <tr><td><strong>Linear Flat</strong></td><td><code>0.25..4.0</code></td><td>Standard <code>SEGA MEGA DRIVE</code> (&le;4 MiB, zero mapper writes).</td></tr>
            <tr><td><strong>8-Bit SSF2 Std</strong></td><td><code>6.0..32.0</code></td><td><code>SEGA SSF</code> (<code>$A130FD/$FF</code>). <code>6.94</code> = EverDrive X3; <code>31.94</code> = Pro.</td></tr>
            <tr><td><strong>8-Bit SSF2 Exp</strong></td><td><code>47.94..128.0</code></td><td>Pages 7..255 (up to 127,488 PCM waves or 2.41M FM patches).</td></tr>
            <tr><td><strong>16-Bit XTE Exp</strong></td><td><code>255.94..4095.94</code></td><td><code>--xte-experimental</code> (<code>$A130FC/$FE</code> word mapper, up to 4 GiB).</td></tr>
            <tr><td><span style="color:#64748B;">FEVERDREAM</span></td><td><code>4096..2097151.94</code></td><td>Optional &gt;4 GiB sidecar/stress-test ceiling (5 GiB..2 TiB).</td></tr>
          </table>
        </div>
      </td>
      <td class="col-r">
        <div class="card" style="margin-bottom:0;">
          <table class="card-hdr"><tr><td class="card-title">4. VASM &amp; ROM QUICK RECIPES (v429)</td><td style="text-align:right;"><span class="card-tag">FAST COMPILE</span></td></tr></table>
          <div class="cmd-box">
            <div class="cmd-lbl"># A. Fast scale-only CC0 ROM build + vasm binary compile:</div>
            <div class="cmd-hi">python3 generate_12_tone_torus-v429-cc0.py --no-album --genesis-asm 12t429.asm &amp;&amp; /opt/BIN/vasmm68k_mot -Fbin -o 12t429.bin 12t429.asm</div>
            <div class="cmd-lbl" style="margin-top:2.5px;"># B. Full-album ROM + WOPN2 GM/XG bank (128..255):</div>
            <div>python3 generate_12_tone_torus-v429-cc0.py --use-wopn --genesis-asm 12t429_alb.asm &amp;&amp; /opt/BIN/vasmm68k_mot -Fbin -o 12t429_alb.bin 12t429_alb.asm</div>
            <div class="cmd-lbl" style="margin-top:2.5px;"># C. Custom .tfi FM + .wav PCM banks + Scala .scl tuning:</div>
            <div>python3 generate_12_tone_torus-v429-cc0.py --no-album --tfi-patches ./fm/ --pcm-waves ./wavs/ --scl-file meantone.scl --genesis-asm custom.asm &amp;&amp; /opt/BIN/vasmm68k_mot -Fbin -o custom.bin custom.asm</div>
            <div class="cmd-lbl" style="margin-top:2.5px;"># D. 2nd-Genesis Slave Stub ROM (32 KiB) for Option 3 Expansion:</div>
            <div>python3 generate_12_tone_torus-v429-cc0.py --slave-stub-asm stub.asm &amp;&amp; /opt/BIN/vasmm68k_mot -Fbin -o stub.bin stub.asm</div>
          </div>
        </div>
      </td>
    </tr>
  </table>

  <div class="card" style="margin-bottom:0;">
    <table class="card-hdr"><tr><td class="card-title">5. VERIFIED BOOK &amp; POD FULL-COMMAND RECIPES (v429 &mdash; 140pp Compact &amp; 787pp Full Atlas)</td><td style="text-align:right;"><span class="card-tag">CLEARKEYS &bull; KDP / LULU POD</span></td></tr></table>
    <div class="cmd-box">
      <div class="cmd-lbl"># 1. Master Grimoire Book (Pitch-black covers + ink-saving white interior + ClearKeys):</div>
      <div class="cmd-hi">python3 generate_12_tone_torus-v429-cc0.py --book --theme light --covers-theme grimoire --atlas --atlas-per-page 5 --transitions --piano-uniform-off all -o 12_tone_torus_master_grimoire_7pp_clearkeys_140pp-v429.pdf</div>
      <div class="cmd-hi">python3 generate_12_tone_torus-v429-cc0.py --book --theme light --covers-theme grimoire --atlas --atlas-per-page 1 --transitions --piano-uniform-off all -o 12_tone_torus_master_grimoire_clearkeys_787pp-v429.pdf</div>
      <div class="cmd-lbl" style="margin-top:2px;"># 2. Press-Ready POD Paperback (140pp compact &amp; 785pp full atlas &mdash; 0.125" bleed + dynamic spine, no flyleaves):</div>
      <div>python3 generate_12_tone_torus-v429-cc0.py --pod color --theme light --covers-theme grimoire --atlas --atlas-per-page 5 --transitions --piano-uniform-off all -o 12_tone_torus_pod_pb_clearkeys_140pp-v429.pdf</div>
      <div>python3 generate_12_tone_torus-v429-cc0.py --pod color --theme light --covers-theme grimoire --atlas --atlas-per-page 1 --transitions --piano-uniform-off all -o 12_tone_torus_pod_pb_clearkeys_785pp-v429.pdf</div>
      <div class="cmd-lbl" style="margin-top:2px;"># 3. Press-Ready POD Hardcover (Amazon KDP 0.591" wrap [&le;550pp] &amp; Lulu 0.750" casewrap [140pp &amp; 785pp]):</div>
      <div>python3 generate_12_tone_torus-v429-cc0.py --pod color-kdp-hardcover --theme light --covers-theme grimoire --atlas --atlas-per-page 5 --transitions --piano-uniform-off all -o 12_tone_torus_pod_kdp_hc_clearkeys_140pp-v429.pdf</div>
      <div>python3 generate_12_tone_torus-v429-cc0.py --pod color-lulu-hardcover --theme light --covers-theme grimoire --atlas --atlas-per-page 5 --transitions --piano-uniform-off all -o 12_tone_torus_pod_lulu_hc_clearkeys_140pp-v429.pdf</div>
      <div>python3 generate_12_tone_torus-v429-cc0.py --pod color-lulu-hardcover --theme light --covers-theme grimoire --atlas --atlas-per-page 1 --transitions --piano-uniform-off all -o 12_tone_torus_pod_lulu_hc_clearkeys_785pp-v429.pdf</div>
      <div class="cmd-lbl" style="margin-top:2px;"># 4. Home/Local Duplex Book with Blank Flyleaves + Recto Section Breaks + Custom .pk3/.otf Cover Font:</div>
      <div>python3 generate_12_tone_torus-v429-cc0.py --book --flyleaves duplex --section-breaks recto --theme light --covers-theme grimoire --cover-font-file font-anatolianmotif.pk3 --atlas --atlas-per-page 5 --transitions -o 12_tone_torus_duplex_book-v429.pdf</div>
    </div>
  </div>
</div>

</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser(
        description="Build the 2-page PDF Compendium, Themes, POD & 68000 ROM Builder Guide."
    )
    parser.add_argument(
        "-o",
        "--output",
        default="compendium_and_rom_builder_12_tone_torus.pdf",
        help="Output PDF path (default: compendium_and_rom_builder_12_tone_torus.pdf)",
    )
    parser.add_argument(
        "--lang",
        choices=["en", "ja", "ru_ocs"],
        default="ru_ocs",
        help="Output language (en or ja)",
    )
    args = parser.parse_args()

    doc = HTML(string=build_html(lang=args.lang)).render()
    print(f"Rendered pages: {len(doc.pages)}")
    doc.write_pdf(args.output)
    print(f"Saved: {args.output}")


if __name__ == "__main__":
    main()
