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
    if lang == "kmt":
        t_bleed = '𓈙𓂝𓂧 / 𓇋𓈖𓈎 𓋴𓈙𓏞 (0.125" PB &#8226; 0.591" KDP HC &#8226; 0.750" LULU HC)'
        t_back = '𓋴𓈙𓏞 𓊃𓄿 (8.50" &#215; 11.00")'
        t_back_sub = '𓋴𓈙𓏞 𓌷𓂝𓏏𓆄 + 𓃀𓈖𓏏𓏯'
        t_isbn = 'ISBN / 𓋴𓈙𓏞 𓌰𓅓𓅱'
        t_spine = '𓊃𓄿 𓋴𓈙𓏞 (N &#215; 𓏏𓄿𓆇)'
        t_front = '𓋴𓈙𓏞 𓁷𓂋 (8.50" &#215; 11.00")'
        t_front_sub = '𓋴𓈙𓏞 𓎢𓅓 / 𓅓𓂧𓅱𓊹 + .pk3/.otf'
        t_gutter = '𓅓𓄿𓃀: 0.375" (&le;150p) &#8594; 0.875" (&gt;700p)'
        t_caliper = '𓏏𓄿𓆇: 𓌉 0.002252" &#8226; 𓏠𓈖𓎛 0.002500" &#8226; 𓇋𓅱𓈖 0.002347"'
        t_out = '𓉐: &lt;out&gt;_interior.pdf + &lt;out&gt;_cover.pdf'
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
        f'<text x="270" y="15" font-family="DejaVu Sans, Noto Sans Egyptian Hieroglyphs, Noto Sans CJK JP, sans-serif" font-size="6.8" font-weight="800" fill="#FCA5A5" text-anchor="middle">{t_bleed}</text>'
        '<rect x="30" y="19" width="224" height="71" fill="#09090B" stroke="#94A3B8" stroke-width="1"/>'
        f'<text x="142" y="33" font-family="DejaVu Sans, Noto Sans Egyptian Hieroglyphs, Noto Sans CJK JP, sans-serif" font-size="8" font-weight="800" fill="#F8FAFC" text-anchor="middle">{t_back}</text>'
        f'<text x="142" y="45" font-family="DejaVu Sans, Noto Sans Egyptian Hieroglyphs, Noto Sans CJK JP, sans-serif" font-size="6.5" fill="#CBD5E1" text-anchor="middle">{t_back_sub}</text>'
        '<rect x="186" y="62" width="60" height="22" fill="#18181B" stroke="#EAB308" stroke-width="0.9" stroke-dasharray="2,2"/>'
        f'<text x="216" y="75" font-family="DejaVu Sans, Noto Sans Egyptian Hieroglyphs, Noto Sans CJK JP, sans-serif" font-size="5.8" font-weight="800" fill="#FDE047" text-anchor="middle">{t_isbn}</text>'
        '<rect x="254" y="19" width="32" height="71" fill="#172554" stroke="#EAB308" stroke-width="1.1"/>'
        f'<text x="270" y="55" font-family="DejaVu Sans, Noto Sans Egyptian Hieroglyphs, Noto Sans CJK JP, sans-serif" font-size="6.8" font-weight="900" fill="#FDE047" text-anchor="middle" transform="rotate(90 270 55)">{t_spine}</text>'
        '<rect x="286" y="19" width="224" height="71" fill="#09090B" stroke="#94A3B8" stroke-width="1"/>'
        f'<text x="398" y="33" font-family="DejaVu Sans, Noto Sans Egyptian Hieroglyphs, Noto Sans CJK JP, sans-serif" font-size="8" font-weight="800" fill="#F8FAFC" text-anchor="middle">{t_front}</text>'
        f'<text x="398" y="45" font-family="DejaVu Sans, Noto Sans Egyptian Hieroglyphs, Noto Sans CJK JP, sans-serif" font-size="6.5" fill="#CBD5E1" text-anchor="middle">{t_front_sub}</text>'
        f'<text x="398" y="58" font-family="DejaVu Sans, Noto Sans Egyptian Hieroglyphs, Noto Sans CJK JP, sans-serif" font-size="6.5" font-weight="700" fill="#38BDF8" text-anchor="middle">{t_gutter}</text>'
        f'<text x="398" y="70" font-family="DejaVu Sans, Noto Sans Egyptian Hieroglyphs, Noto Sans CJK JP, sans-serif" font-size="6.2" fill="#94A3B8" text-anchor="middle">{t_caliper}</text>'
        f'<text x="398" y="82" font-family="DejaVu Sans, Noto Sans Egyptian Hieroglyphs, Noto Sans CJK JP, sans-serif" font-size="6.2" fill="#A7F3D0" text-anchor="middle">{t_out}</text>'
        '</svg>'
    )


def make_rom_memory_map_svg(lang="en"):
    ns = "http://www.w3.org" + "/2000/svg"
    if lang == "kmt":
        t_title = '𓆎𓅓𓏏𓊖 𓅓𓂧𓅱𓊹 • 𓉐 𓃀𓇋𓄿 SEGA GENESIS 68000 / Z80 / SSF2 / XTE (generate_12_tone_torus-v429-cc0.py)'
        b0_h = 'BANK 0 𓏠𓈖 (&lt;$008000)'
        b0_1 = '𓆓𓂧𓅓𓂧𓅱𓊹 68k + DAC Z80'
        b0_2 = '𓁷𓂋 808 + WAV 00..16'
        b0_3 = '(𓂜 𓂞 𓂝𓎛𓂝 Z80 $6000)'
        s1_h = 'SLOTS 1..5 ($080000-$2FFFFF)'
        s1_1 = 'CC0 0..39 + WOPN 128..255'
        s1_2 = 'DetScaleLUT (4,096&#215;4w)'
        s1_3 = '60 𓃀𓈖𓏏𓏯 + 80 𓋴𓈙𓏞 + 𓎛𓊃𓇋𓀁'
        s6_h = 'SLOT 6 FM32 ($300000-$37FFFF)'
        s6_1 = '𓉐 $A130FD ($A130FC XTE)'
        s6_2 = '9,709 𓎛𓊃𓇋𓀁 / 512 KiB'
        s6_3 = '26B YM + 28B HUD'
        s7_h = 'SLOT 7 PCM ($380000-$3FFFFF)'
        s7_1 = '𓉐 $A130FF ($A130FE XTE)'
        s7_2 = '512 𓈗 / 512 KiB'
        s7_3 = '𓉔𓄿𓃀 1KB &#8594; Z80 $A00B00'
        ram_1 = '𓉐 𓎢𓄿𓅓 RAM 68K ($FF0000-$FFFFFF): USR FM 000..127 ($FF0300-$FF1DFF) &#8226; USR WAV 00..30 ($FF2000-$FF9FFF) &#8226; 𓌷𓂝𓏏𓆄 ($FFAC20) &#8226; 𓂝𓈎 ($FFAD70)'
        ram_2 = '𓃀𓇋𓄿 𓉐: 6.94 MiB = Mega EverDrive X3 &#8226; 31.94 MiB = Pro &#8226; 47.94..128 MiB = 8-Bit SSF2 &#8226; 255.94..4095.94 MiB = XTE 16-Bit'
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
        f'<text x="270" y="13" font-family="DejaVu Sans, Noto Sans Egyptian Hieroglyphs, Noto Sans CJK JP, sans-serif" font-size="7.4" font-weight="800" fill="#FDE047" text-anchor="middle">{t_title}</text>'
        '<rect x="10" y="19" width="122" height="50" fill="#1E3A8A" stroke="#60A5FA" stroke-width="1"/>'
        f'<text x="71" y="31" font-family="DejaVu Sans, Noto Sans Egyptian Hieroglyphs, Noto Sans CJK JP, sans-serif" font-size="7" font-weight="800" fill="#FFFFFF" text-anchor="middle">{b0_h}</text>'
        f'<text x="71" y="42" font-family="DejaVu Sans, Noto Sans Egyptian Hieroglyphs, Noto Sans CJK JP, sans-serif" font-size="6.2" fill="#DBEAFE" text-anchor="middle">{b0_1}</text>'
        f'<text x="71" y="53" font-family="DejaVu Sans, Noto Sans Egyptian Hieroglyphs, Noto Sans CJK JP, sans-serif" font-size="6.2" fill="#DBEAFE" text-anchor="middle">{b0_2}</text>'
        f'<text x="71" y="64" font-family="DejaVu Sans, Noto Sans Egyptian Hieroglyphs, Noto Sans CJK JP, sans-serif" font-size="6" fill="#93C5FD" text-anchor="middle">{b0_3}</text>'

        '<rect x="138" y="19" width="126" height="50" fill="#1E293B" stroke="#94A3B8" stroke-width="1"/>'
        f'<text x="201" y="31" font-family="DejaVu Sans, Noto Sans Egyptian Hieroglyphs, Noto Sans CJK JP, sans-serif" font-size="7" font-weight="800" fill="#F8FAFC" text-anchor="middle">{s1_h}</text>'
        f'<text x="201" y="42" font-family="DejaVu Sans, Noto Sans Egyptian Hieroglyphs, Noto Sans CJK JP, sans-serif" font-size="6.2" fill="#CBD5E1" text-anchor="middle">{s1_1}</text>'
        f'<text x="201" y="53" font-family="DejaVu Sans, Noto Sans Egyptian Hieroglyphs, Noto Sans CJK JP, sans-serif" font-size="6.2" fill="#CBD5E1" text-anchor="middle">{s1_2}</text>'
        f'<text x="201" y="64" font-family="DejaVu Sans, Noto Sans Egyptian Hieroglyphs, Noto Sans CJK JP, sans-serif" font-size="6" fill="#94A3B8" text-anchor="middle">{s1_3}</text>'

        '<rect x="270" y="19" width="128" height="50" fill="#311042" stroke="#C084FC" stroke-width="1"/>'
        f'<text x="334" y="31" font-family="DejaVu Sans, Noto Sans Egyptian Hieroglyphs, Noto Sans CJK JP, sans-serif" font-size="7" font-weight="800" fill="#F3E8FF" text-anchor="middle">{s6_h}</text>'
        f'<text x="334" y="42" font-family="DejaVu Sans, Noto Sans Egyptian Hieroglyphs, Noto Sans CJK JP, sans-serif" font-size="6.2" fill="#E9D5FF" text-anchor="middle">{s6_1}</text>'
        f'<text x="334" y="53" font-family="DejaVu Sans, Noto Sans Egyptian Hieroglyphs, Noto Sans CJK JP, sans-serif" font-size="6.2" fill="#E9D5FF" text-anchor="middle">{s6_2}</text>'
        f'<text x="334" y="64" font-family="DejaVu Sans, Noto Sans Egyptian Hieroglyphs, Noto Sans CJK JP, sans-serif" font-size="6" fill="#D8B4FE" text-anchor="middle">{s6_3}</text>'

        '<rect x="404" y="19" width="126" height="50" fill="#064E3B" stroke="#34D399" stroke-width="1"/>'
        f'<text x="467" y="31" font-family="DejaVu Sans, Noto Sans Egyptian Hieroglyphs, Noto Sans CJK JP, sans-serif" font-size="7" font-weight="800" fill="#ECFDF5" text-anchor="middle">{s7_h}</text>'
        f'<text x="467" y="42" font-family="DejaVu Sans, Noto Sans Egyptian Hieroglyphs, Noto Sans CJK JP, sans-serif" font-size="6.2" fill="#A7F3D0" text-anchor="middle">{s7_1}</text>'
        f'<text x="467" y="53" font-family="DejaVu Sans, Noto Sans Egyptian Hieroglyphs, Noto Sans CJK JP, sans-serif" font-size="6.2" fill="#A7F3D0" text-anchor="middle">{s7_2}</text>'
        f'<text x="467" y="64" font-family="DejaVu Sans, Noto Sans Egyptian Hieroglyphs, Noto Sans CJK JP, sans-serif" font-size="6" fill="#6EE7B7" text-anchor="middle">{s7_3}</text>'

        '<rect x="10" y="74" width="520" height="24" fill="#0F172A" stroke="#475569" stroke-width="0.9"/>'
        f'<text x="270" y="84.5" font-family="DejaVu Sans, Noto Sans Egyptian Hieroglyphs, Noto Sans CJK JP, sans-serif" font-size="6.2" font-weight="700" fill="#E2E8F0" text-anchor="middle">{ram_1}</text>'
        f'<text x="270" y="94.5" font-family="DejaVu Sans, Noto Sans Egyptian Hieroglyphs, Noto Sans CJK JP, sans-serif" font-size="6.1" font-weight="700" fill="#7DD3FC" text-anchor="middle">{ram_2}</text>'
        '</svg>'
    )


CSS = """
@page { size: letter portrait; margin: 0.24in 0.30in; }
* { box-sizing: border-box; }
body { margin: 0; padding: 0; font-family: "Noto Sans CJK JP", "Liberation Sans", "DejaVu Sans", Arial, sans-serif; color: #0F172A; font-size: 7.45pt; line-height: 1.24; }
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
    if lang == "kmt":
        return f"""<!DOCTYPE html>
<html lang="ja">
<head><meta charset="utf-8"><style>{CSS}</style></head>
<body>

<!-- ==================== PAGE 1: PDF COMPENDIUM, THEMES & POD PUBLISHING ==================== -->
<div class="page">
  <table class="hdr">
    <tr>
      <td>
        <div class="hdr-title">𓆎𓅓𓏏𓊖 𓋴𓈙𓏞 𓂝𓄿 • 𓇋𓅱𓈖 𓎛𓈖𓂝 𓁹𓏏 𓋴𓈙𓏞 POD</div>
        <div class="hdr-sub">generate_12_tone_torus-v429-cc0.py &bull; 60 𓃀𓈖𓏏𓏯, 12 𓎛𓊃𓇋𓀁 24 𓏏𓊪, 20 𓈙𓈖𓂝 𓎛𓈖𓂝 𓋴𓈙𓏞 POD</div>
      </td>
      <td style="text-align:right; vertical-align:middle;"><span class="hdr-badge">WEASYPRINT + DEVUAN LINUX</span></td>
    </tr>
  </table>

  <div class="card">
    <table class="card-hdr"><tr><td class="card-title">1. 𓋴𓏏𓊪 𓋴𓈙𓏞 𓂝𓄿 𓎛𓈖𓂝 𓅱𓊪𓏏 𓋴𓈙𓏞</td><td style="text-align:right;"><span class="card-tag">𓎟 60 𓃀𓈖𓏏𓏯 &bull; 8 𓅱𓊪𓏏</span></td></tr></table>
    <table class="tbl">
      <tr><th style="width:28%;">𓏏𓊪 CLI 𓎛𓈖𓂝 𓋴𓈙𓏞</th><th style="width:72%;">𓁹𓏏 𓅓 𓋴𓈙𓏞 𓎛𓈖𓂝 𓇋𓈖𓈎</th></tr>
      <tr><td><code>--instrument {{both,guitar,keyboard}}</code></td><td>𓋴𓈙𓏞 𓃀𓈖𓏏𓏯 (0&ndash;15) 𓅓 𓏏𓄿𓆇 𓎛𓊃𓇋𓀁 (<code>--keyboard-root</code> + <code>--keyboard-extra-roots</code> 𓅓 <code>--keyboard-all-roots</code>) 𓅓 𓇿𓇿 (<code>both</code>)</td></tr>
      <tr><td><code>--per-page N</code> 𓎛𓈖𓂝 <code>--page-fill</code></td><td>𓋴𓏏𓊪 𓋴𓈙𓏞 𓅓 𓌡𓂝 𓏏𓄿𓆇 (<code>3</code>) <code>--page-fill</code> 𓋴𓏏𓊪 𓅓𓂋: <code>default</code>, <code>spread</code>, <code>notes</code>, <code>interleaved</code>, 𓅓 <code>&lt;scales&gt;:&lt;transitions&gt;</code></td></tr>
      <tr><td><code>--atlas</code> 𓎛𓈖𓂝 <code>--atlas-per-page 1..5</code></td><td>𓂞 𓋴𓈙𓏞 12 𓎛𓊃𓇋𓀁 24 𓏏𓊪 (6-str, 8-str, 5-str, 4-str + 3-oktávu) <code>1</code> = 𓋴𓈙𓏞 𓂝𓄿 (<code>787pp</code>), <code>5</code> = 5 𓅓 𓌡𓂝 (<code>140pp</code>) <code>--atlas-keys E A D</code></td></tr>
      <tr><td><code>--transitions</code> / <code>--transitions-only</code></td><td>𓋴𓅓𓄿 20 𓋴𓈙𓏞 𓈙𓈖𓂝 𓈖 𓎛𓊃𓇋𓀁 (4/p) + 60 𓋴𓈙𓏞 𓅱𓄿𓏏 𓈙𓈖𓂝 (3/p)</td></tr>
      <tr><td><code>--piano-uniform-off</code></td><td>𓈖 𓅱𓂧𓄿 𓇋𓅱𓈖 𓎢𓅓 𓋴𓈙𓏞 𓏏𓊪 𓎢𓅓 𓅓 𓌉: <code>none</code>, <code>interior</code>, <code>all</code>, 𓅓 <code>back</code></td></tr>
      <tr><td><code>--flyleaves [duplex|saddle]</code></td><td>𓂞 𓏏𓄿𓆇 𓌉 𓈖 𓁹𓏏 𓅓 𓉐 (<code>duplex</code>, <code>saddle</code>) <strong>𓅱𓊪𓏏 𓅓 KDP/Lulu POD:</strong> POD 𓋴𓅓𓄿 𓏏𓄿𓆇 𓂜 𓈖𓆑𓂋 𓏏𓄿𓆇 𓌉 𓅓 𓏏𓊪𓏭𓅱 (<code>--pod</code> 𓅱𓊪𓏏 𓋴𓅱)</td></tr>
      <tr><td><code>--section-breaks [recto|page]</code></td><td>𓂞 𓏏𓄿𓆇 𓅱𓊪𓏏 𓅓𓄿𓃀 𓋴𓈙𓏞 (𓃀𓈖𓏏𓏯, 𓏏𓄿𓆇, 𓈙𓈖𓂝): <code>recto</code> 𓏏𓊪𓏭𓅱 𓅓 𓇋𓏠𓈖, <code>page</code> 𓂞 1 𓏏𓄿𓆇</td></tr>
      <tr><td><code>--scale</code> / <code>--part</code> / <code>--only-highlighted</code></td><td>𓋴𓏏𓊪 𓃀𓈖𓏏𓏯 𓅓 𓂋𓈖 𓅓 <code>Part 1..8</code> 𓅓 11 𓃀𓈖𓏏𓏯 𓂝𓄿 <code>--svg --svg-dir DIR</code> 𓋴𓈙𓏞 SVG</td></tr>
    </table>
  </div>

  <table class="two-col">
    <tr>
      <td class="col-l">
        <div class="card">
          <table class="card-hdr"><tr><td class="card-title">2. 𓎟 14 𓇋𓅱𓈖 𓈖 𓆎𓅓𓏏𓊖</td><td style="text-align:right;"><span class="card-tag">--theme / --covers-theme</span></td></tr></table>
          <div style="margin-bottom:3px;">
            <span class="pill">light (𓌉)</span>
            <span class="pill" style="background:#09090B;color:#FFF;">grimoire (𓎢𓅓)</span>
            <span class="pill" style="background:#0B0F19;color:#F8FAFC;">dark (𓈖𓂋)</span>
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
            <tr><th style="width:36%;">𓏏𓊪 𓇋𓅱𓈖 / 𓏏𓊪𓏭𓅱</th><th style="width:64%;">𓈙𓈖𓂝 𓇋𓅱𓈖</th></tr>
            <tr><td><code>--color #ON:#OFF</code></td><td>𓈙𓈖𓂝 𓇋𓅱𓈖 𓈖 𓎛𓊃𓇋𓀁 𓅓 𓃀𓈖𓏏𓏯 (<code>--cover-color</code>, <code>--back-color</code>)</td></tr>
            <tr><td><code>--root-shade-target</code></td><td>𓋴𓏏𓊪 𓃀𓅱 𓈖 𓏏𓊪𓏭𓅱 (0): <code>strip</code>, <code>torus</code>, 𓅓 <code>both</code> (<code>--root-shade darker|lighter|none</code>)</td></tr>
            <tr><td><code>--nut-preset NAME</code></td><td>12 𓏏𓊪 𓎛𓅓𓏏𓌎: <code>grey</code>, <code>grey-alt</code>, <code>gold</code>, <code>brass</code>, <code>bone</code>, <code>priest</code>, <code>jp86</code>, <code>amber</code>, <code>genesis</code>, <code>doom</code>, <code>emerald</code></td></tr>
          </table>
        </div>
      </td>
      <td class="col-r">
        <div class="card">
          <table class="card-hdr"><tr><td class="card-title">3. 𓋴𓈙𓏞 𓁷𓂋 𓎛𓈖𓂝 𓅓𓂧𓅱𓊹</td><td style="text-align:right;"><span class="card-tag">--book &bull; .pk3/.zip/.otf</span></td></tr></table>
          <table class="tbl">
            <tr><th style="width:37%;">𓏏𓊪 𓋴𓈙𓏞 / 𓅓𓂧𓅱𓊹</th><th style="width:63%;">𓁹𓏏 𓅓 𓋴𓈙𓏞</th></tr>
            <tr><td><code>--book</code> / <code>--covers-theme</code></td><td>𓂞 𓋴𓈙𓏞 𓁷𓂋 𓎛𓈖𓂝 𓊃𓄿 𓋴𓅓𓄿 𓏏𓄿𓆇 𓌉 (<code>--theme light</code>) 𓎛𓈖𓂝 𓋴𓈙𓏞 𓎢𓅓 (<code>--covers-theme grimoire</code>)</td></tr>
            <tr><td><code>--cover-style</code> / <code>--back-style</code></td><td><code>grimoire</code> (𓅓𓂧𓅱𓊹 + 𓋴𓈙𓏞) 𓅓 <code>detailed</code> (𓆓𓂧𓅓𓂧𓅱𓊹 𓎟 + CLI)</td></tr>
            <tr><td><code>--cover-font-file PATH</code></td><td>𓂞 𓅓𓂧𓅱𓊹 <code>.otf</code>, <code>.ttf</code>, <code>.woff</code>, <code>.woff2</code> 𓅓 𓅠𓅓 𓅓 <code>.pk3</code> / <code>.zip</code> (<code>--cover-font-scan-depth 5</code>, <code>./fonts/</code>)</td></tr>
            <tr><td><code>--cover-font PRESET</code></td><td>𓅓𓂧𓅱𓊹 CSS: <code>metal</code>, <code>gothic</code>, <code>classic</code>, 𓅓 <code>modern</code></td></tr>
            <tr><td><code>--cover-scale</code> / <code>--back-scale</code></td><td>𓋴𓏏𓊪 𓃀𓈖𓏏𓏯 𓁷𓂋 (<code>Diminished 7th Arpeggio</code>) 𓎛𓈖𓂝 𓊃𓄿 (<code>Harmonic Minor</code>, <code>--back-layout faceted-piano</code>)</td></tr>
          </table>
        </div>
      </td>
    </tr>
  </table>

  <div class="card" style="margin-bottom:0;">
    <table class="card-hdr"><tr><td class="card-title">4. 𓁹𓏏 𓋴𓈙𓏞 POD (--pod)</td><td style="text-align:right;"><span class="card-tag">𓋴𓈙𓏞 𓎟 + 𓊃𓄿 KDP &amp; LULU</span></td></tr></table>
    <div class="svg-box">{svg_img(make_pod_spread_svg(lang), "width:100%; height:auto; display:block;")}</div>
    <table class="tbl">
      <tr><th style="width:27%;">𓋴𓏏𓊪 --pod</th><th style="width:21%;">𓂝𓄿 𓎛𓈖𓂝 𓈙𓂝𓂧</th><th style="width:52%;">𓊃𓄿 𓋴𓈙𓏞, 𓅓𓄿𓃀 𓎛𓈖𓂝 𓋴𓈙𓏞 𓉐</th></tr>
      <tr><td><code>white</code> / <code>cream</code> / <code>color</code></td><td>8.5"&times;11" + <code>0.125"</code> 𓈙𓂝𓂧</td><td>𓋴𓈙𓏞 𓎟 + 𓅓𓄿𓃀 (<code>0.375"</code> &le;150p 𓂋 <code>0.875"</code> &gt;700p) + PDF 𓌷𓂝𓏏𓆄</td></tr>
      <tr><td><code>*-home</code> (<code>color-home</code>)</td><td>8.5"&times;11" + <code>0.125"</code> 𓈙𓂝𓂧</td><td>𓋴𓈙𓏞 𓌡𓂝 𓎛𓈖𓂝 𓅓𓄿𓃀 <code>0.340"</code> 𓈖 𓁹𓏏 𓅓 𓉐</td></tr>
      <tr><td><code>*-kdp-hardcover</code></td><td>8.5"&times;11" + <code>0.591"</code> 𓇋𓈖𓈎</td><td>𓋴𓈙𓏞 𓈖𓂋 Amazon KDP (<code>𓊃𓄿 = p &times; 𓏏𓄿𓆇 + 0.160"</code>, <code>75..550</code> p)</td></tr>
      <tr><td><code>*-lulu-hardcover</code></td><td>8.5"&times;11" + <code>0.750"</code> 𓇋𓈖𓈎</td><td>𓋴𓈙𓏞 𓈖𓂋 Lulu Casewrap (<code>𓊃𓄿 = p &times; 𓏏𓄿𓆇 + 0.250"</code>, <code>24..800</code> p)</td></tr>
    </table>
  </div>
</div>

<!-- ==================== PAGE 2: 68000 ROM BUILDER & REAL-WORLD COMMAND RECIPES ==================== -->
<div class="page">
  <table class="hdr">
    <tr>
      <td>
        <div class="hdr-title">𓋴𓅓𓄿 𓃀𓇋𓄿 SEGA GENESIS 68000 ROM 𓎛𓈖𓂝 𓆓𓂧𓅓𓂧𓅱𓊹 𓌷𓂝𓏏𓆄</div>
        <div class="hdr-sub">generate_12_tone_torus-v429-cc0.py &bull; vasmm68k_mot, 𓉐 𓎛𓊃𓇋𓀁 FM/WAV/Scala 𓎛𓈖𓂝 𓆓𓂧𓅓𓂧𓅱𓊹</div>
      </td>
      <td style="text-align:right; vertical-align:middle;"><span class="hdr-badge">M68K + YM2612 + Z80</span></td>
    </tr>
  </table>

  <div class="card">
    <table class="card-hdr"><tr><td class="card-title">1. 𓉐 𓃀𓇋𓄿 68000 𓎛𓈖𓂝 𓈙𓈖𓂝 SSF2 / XTE</td><td style="text-align:right;"><span class="card-tag">BANK-0 𓏠𓈖 𓈖 Z80</span></td></tr></table>
    <div class="svg-box">{svg_img(make_rom_memory_map_svg(lang), "width:100%; height:auto; display:block;")}</div>
  </div>

  <div class="card">
    <table class="card-hdr"><tr><td class="card-title">2. 𓏏𓊪 𓋴𓅓𓄿 ROM 𓎛𓈖𓂝 𓂝𓈎 𓎛𓊃𓇋𓀁 𓅓 𓃀𓈖𓂋</td><td style="text-align:right;"><span class="card-tag">--genesis-asm FILE.asm</span></td></tr></table>
    <table class="tbl">
      <tr><th style="width:28%;">𓏏𓊪 CLI 𓎛𓈖𓂝 𓋴𓈙𓏞</th><th style="width:72%;">𓋴𓅓𓄿 ROM, 𓈙𓈖𓂝 𓎛𓊃𓇋𓀁 𓎛𓈖𓂝 𓁹𓏏 𓅓 𓎛𓅓𓏏𓌎</th></tr>
      <tr><td><code>--genesis-asm FILE.asm</code></td><td>𓋴𓈙𓏞 𓆓𓂧𓅓𓂧𓅱𓊹 Motorola 68000 (<code>vasmm68k_mot -Fbin -o out.bin file.asm</code>) 𓋴𓅓𓄿 𓎛𓈖𓂝 <code>--scale</code> 𓎛𓈖𓂝 <code>--part</code></td></tr>
      <tr><td><code>--cc0-instruments</code> / <code>--use-wopn</code></td><td><code>--cc0-instruments</code> 𓁹 ROM 𓅱𓊪𓏏 CC0 (<code>INST 00..39</code>) <code>--use-wopn</code> 𓂞 <code>xg.wopn</code> / <code>gm.wopn</code> 𓂋 <code>INST 128..255</code> (<code>--wopn-bank file.wopn</code>)</td></tr>
      <tr><td><code>--tfi-patches PATH [...]</code></td><td>𓂝𓈎 42-byte YM2612 <code>.tfi</code> 𓅓 𓋴𓈙𓏞 𓎛𓈖𓂝 <code>.zip</code> / <code>.pk3</code> 𓂋 <code>INST 512+</code> 𓅱𓊪𓏏 𓎛𓊃𓇋𓀁 𓎢𓅓 𓎛𓈖𓂝 𓌷𓂝𓏏𓆄 TL (<code>--raw-tfi</code>, <code>--tfi-filter WORD</code>)</td></tr>
      <tr><td><code>--ssf2-fm-bank</code> / <code>--max-fm-patches</code></td><td>𓅱𓊪𓏏 32-bit 𓈙𓈖𓂝 FM 𓅓 SSF2 Slot 6 (<code>$A130FD</code>): 9,709 𓎛𓊃𓇋𓀁 / 512 KiB (26B YM2612 + 28B HUD) 𓂝𓄿 32,256 𓂋 2,418,053+ 𓂜 𓅓𓎛 Bank 0</td></tr>
      <tr><td><code>--pcm-waves PATH [...]</code></td><td>𓈙𓈖𓂝 8/16/24-bit <code>.wav</code>, <code>.pcm</code>, <code>.raw</code>, <code>.bin</code>, <code>.zip</code>, <code>.pk3</code> 𓂋 1,024-byte Z80 𓈗 (<code>WAV 017+</code>) 𓎛𓈖𓂝 PPG (<code>--raw-pcm</code>, <code>--max-pcm-waves</code>)</td></tr>
      <tr><td><code>--scl-file FILE.scl</code></td><td>𓈙𓈖𓂝 𓃀𓈖𓏏𓏯 Slot 1 (Rameau 1726) 𓅓 12-tone Scala <code>.scl</code> 𓁹 YM2612 F-Number, SN76489 𓎛𓈖𓂝 Z80 DAC</td></tr>
      <tr><td><code>--no-album</code> 𓎛𓈖𓂝 <code>--slave-stub-asm</code></td><td><code>--no-album</code> 𓅱𓊪𓏏 <code>album_tracks_v39.py</code> (~1.16 MiB) <code>--slave-stub-asm stub.asm</code> 𓋴𓈙𓏞 32 KiB 𓃀𓄿𓎢 ROM 𓈖 Genesis 2</td></tr>
    </table>
  </div>

  <table class="two-col" style="margin-bottom:4px;">
    <tr>
      <td class="col-l">
        <div class="card" style="margin-bottom:0;">
          <table class="card-hdr"><tr><td class="card-title">3. 𓂝𓄿 𓈖 ROM (--max-rom-mb)</td><td style="text-align:right;"><span class="card-tag">LINEAR &rarr; SSF2 &rarr; XTE</span></td></tr></table>
          <table class="tbl">
            <tr><th style="width:27%;">𓏏𓊪 𓉐</th><th style="width:31%;">--max-rom-mb</th><th style="width:42%;">𓎛𓅓𓏏𓌎 𓎛𓈖𓂝 𓇋𓈖𓈎</th></tr>
            <tr><td><strong>𓅱𓄿𓏏 𓌷𓂝𓏏𓆄</strong></td><td><code>0.25..4.0</code></td><td><code>SEGA MEGA DRIVE</code> (&le;4 MiB, 𓂜 𓈙𓈖𓂝)</td></tr>
            <tr><td><strong>8-Bit SSF2</strong></td><td><code>6.0..32.0</code></td><td><code>SEGA SSF</code> (<code>$A130FD/$FF</code>) <code>6.94</code> = X3, <code>31.94</code> = Pro</td></tr>
            <tr><td><strong>8-Bit SSF2 𓂝𓄿</strong></td><td><code>47.94..128.0</code></td><td>𓋴𓈙𓏞 7..255 (127,488 PCM 𓅓 2.41M FM)</td></tr>
            <tr><td><strong>16-Bit XTE 𓂝𓄿</strong></td><td><code>255.94..4095.94</code></td><td><code>--xte-experimental</code> (<code>$A130FC/$FE</code>, 4 GiB)</td></tr>
            <tr><td><span style="color:#64748B;">FEVERDREAM</span></td><td><code>4096..2097151.94</code></td><td>𓇋𓈖𓈎 𓁷𓂋 4 GiB (5 GiB..2 TiB)</td></tr>
          </table>
        </div>
      </td>
      <td class="col-r">
        <div class="card" style="margin-bottom:0;">
          <table class="card-hdr"><tr><td class="card-title">4. 𓆓𓂧𓅓𓂧𓅱𓊹 𓐍𓄿𓐍 VASM 𓎛𓈖𓂝 ROM (v429)</td><td style="text-align:right;"><span class="card-tag">𓋴𓅓𓄿 𓐍𓄿𓐍</span></td></tr></table>
          <div class="cmd-box">
            <div class="cmd-lbl"># A. 𓋴𓅓𓄿 𓐍𓄿𓐍 ROM 𓃀𓈖𓏏𓏯 CC0 + vasm:</div>
            <div class="cmd-hi">python3 generate_12_tone_torus-v429-cc0.py --no-album --genesis-asm 12t429.asm &amp;&amp; /opt/BIN/vasmm68k_mot -Fbin -o 12t429.bin 12t429.asm</div>
            <div class="cmd-lbl" style="margin-top:2.5px;"># B. ROM 𓎟 𓎛𓈖𓂝 𓎛𓊃𓇋𓀁 + WOPN2 GM/XG (128..255):</div>
            <div>python3 generate_12_tone_torus-v429-cc0.py --use-wopn --genesis-asm 12t429_alb.asm &amp;&amp; /opt/BIN/vasmm68k_mot -Fbin -o 12t429_alb.bin 12t429_alb.asm</div>
            <div class="cmd-lbl" style="margin-top:2.5px;"># C. 𓉐 .tfi FM + .wav PCM + Scala .scl:</div>
            <div>python3 generate_12_tone_torus-v429-cc0.py --no-album --tfi-patches ./fm/ --pcm-waves ./wavs/ --scl-file meantone.scl --genesis-asm custom.asm &amp;&amp; /opt/BIN/vasmm68k_mot -Fbin -o custom.bin custom.asm</div>
            <div class="cmd-lbl" style="margin-top:2.5px;"># D. 𓃀𓄿𓎢 ROM 𓈖 Genesis 2 (32 KiB):</div>
            <div>python3 generate_12_tone_torus-v429-cc0.py --slave-stub-asm stub.asm &amp;&amp; /opt/BIN/vasmm68k_mot -Fbin -o stub.bin stub.asm</div>
          </div>
        </div>
      </td>
    </tr>
  </table>

  <div class="card" style="margin-bottom:0;">
    <table class="card-hdr"><tr><td class="card-title">5. 𓆓𓂧𓅓𓂧𓅱𓊹 𓌷𓂝𓏏𓆄 𓋴𓈙𓏞 𓎛𓈖𓂝 POD (v429 &mdash; 140p 𓎛𓈖𓂝 787p)</td><td style="text-align:right;"><span class="card-tag">CLEARKEYS &bull; KDP / LULU POD</span></td></tr></table>
    <div class="cmd-box">
      <div class="cmd-lbl"># 1. 𓋴𓈙𓏞 𓂝𓄿 (𓋴𓈙𓏞 𓎢𓅓 + 𓏏𓄿𓆇 𓌉 + ClearKeys):</div>
      <div class="cmd-hi">python3 generate_12_tone_torus-v429-cc0.py --book --theme light --covers-theme grimoire --atlas --atlas-per-page 5 --transitions --piano-uniform-off all -o 12_tone_torus_master_grimoire_7pp_clearkeys_140pp-v429.pdf</div>
      <div class="cmd-hi">python3 generate_12_tone_torus-v429-cc0.py --book --theme light --covers-theme grimoire --atlas --atlas-per-page 1 --transitions --piano-uniform-off all -o 12_tone_torus_master_grimoire_clearkeys_787pp-v429.pdf</div>
      <div class="cmd-lbl" style="margin-top:2px;"># 2. 𓋴𓈙𓏞 POD 𓌉/𓇋𓅱𓈖 (140p &amp; 785p &mdash; 0.125" 𓈙𓂝𓂧 + 𓊃𓄿):</div>
      <div>python3 generate_12_tone_torus-v429-cc0.py --pod color --theme light --covers-theme grimoire --atlas --atlas-per-page 5 --transitions --piano-uniform-off all -o 12_tone_torus_pod_pb_clearkeys_140pp-v429.pdf</div>
      <div>python3 generate_12_tone_torus-v429-cc0.py --pod color --theme light --covers-theme grimoire --atlas --atlas-per-page 1 --transitions --piano-uniform-off all -o 12_tone_torus_pod_pb_clearkeys_785pp-v429.pdf</div>
      <div class="cmd-lbl" style="margin-top:2px;"># 3. 𓋴𓈙𓏞 𓈖𓂋 POD (Amazon KDP 0.591" [&le;550p] &amp; Lulu 0.750" [140p &amp; 785p]):</div>
      <div>python3 generate_12_tone_torus-v429-cc0.py --pod color-kdp-hardcover --theme light --covers-theme grimoire --atlas --atlas-per-page 5 --transitions --piano-uniform-off all -o 12_tone_torus_pod_kdp_hc_clearkeys_140pp-v429.pdf</div>
      <div>python3 generate_12_tone_torus-v429-cc0.py --pod color-lulu-hardcover --theme light --covers-theme grimoire --atlas --atlas-per-page 5 --transitions --piano-uniform-off all -o 12_tone_torus_pod_lulu_hc_clearkeys_140pp-v429.pdf</div>
      <div>python3 generate_12_tone_torus-v429-cc0.py --pod color-lulu-hardcover --theme light --covers-theme grimoire --atlas --atlas-per-page 1 --transitions --piano-uniform-off all -o 12_tone_torus_pod_lulu_hc_clearkeys_785pp-v429.pdf</div>
      <div class="cmd-lbl" style="margin-top:2px;"># 4. 𓋴𓈙𓏞 𓅓 𓉐 (𓏏𓄿𓆇 𓌉 + 𓇋𓏠𓈖 + .pk3/.otf):</div>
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
        choices=["en", "ja", "kmt"],
        default="kmt",
        help="Output language (en or ja)",
    )
    args = parser.parse_args()

    doc = HTML(string=build_html(lang=args.lang)).render()
    print(f"Rendered pages: {len(doc.pages)}")
    doc.write_pdf(args.output)
    print(f"Saved: {args.output}")


if __name__ == "__main__":
    main()
