#!/usr/bin/env python3
import argparse
import base64
from weasyprint import HTML

def svg_img(svg_code):
    ns = "http://www.w3.org" + "/2000/svg"
    if 'xmlns=' not in svg_code:
        svg_code = svg_code.replace('<svg ', f'<svg xmlns="{ns}" ', 1)
    b64 = base64.b64encode(svg_code.encode("utf-8")).decode("ascii")
    return f'<img src="data:image/svg+xml;base64,{b64}" style="width:100%; height:auto; display:block;"/>'

def svg_de9():
    top = [(82,1,"#FFEDD5","#C2410C"),(121,2,"#FEF9C3","#A16207"),(160,3,"#DCFCE7","#15803D"),(199,4,"#DBEAFE","#1D4ED8"),(238,5,"#FEE2E2","#B91C1C")]
    bot = [(101,6,"#F3E8FF","#7E22CE"),(140,7,"#CFFAFE","#0E7490"),(179,8,"#E2E8F0","#0F172A"),(218,9,"#FCE7F3","#BE185D")]
    pins = "".join(f'<circle cx="{x}" cy="78" r="10.5" fill="{bg}" stroke="#0F172A" stroke-width="1.5"/><text x="{x}" y="82" font-family="DejaVu Sans, sans-serif" font-size="10" font-weight="bold" text-anchor="middle" fill="{fg}">{n}</text>' for x,n,bg,fg in top)
    pins += "".join(f'<circle cx="{x}" cy="108" r="10.5" fill="{bg}" stroke="#0F172A" stroke-width="1.5"/><text x="{x}" y="112" font-family="DejaVu Sans, sans-serif" font-size="10" font-weight="bold" text-anchor="middle" fill="{fg}">{n}</text>' for x,n,bg,fg in bot)
    leg = [
        ("Pin 1 (Up)   : [ORG] D0 Data Bit 0 / Bit 4", "#C2410C"),
        ("Pin 2 (Down) : [YEL] D1 Data Bit 1 / Bit 5", "#A16207"),
        ("Pin 3 (Left) : [GRN] D2 Data Bit 2 / Bit 6", "#15803D"),
        ("Pin 4 (Right): [BLU] D3 Data Bit 3 / Bit 7", "#1D4ED8"),
        ("Pin 5 (+5V)  : [RED] Power Out (100-150mA max)", "#B91C1C"),
        ("Pin 6 (TL)   : [PRP] Tie LOW (GND / Bit 4)", "#7E22CE"),
        ("Pin 7 (TH)   : [CYN] Clock FROM Genesis (5V)", "#0E7490"),
        ("Pin 8: [BLK] GND | Pin 9: [PNK] TR (0=Ready)", "#0F172A"),
    ]
    ltxt = "".join(f'<text x="310" y="{58+i*15}" font-family="monospace" font-size="9" font-weight="bold" fill="{col}">{t}</text>' for i,(t,col) in enumerate(leg))
    return (
        '<svg width="680" height="184" viewBox="0 0 680 184">'
        '<rect x="2" y="2" width="676" height="180" rx="8" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.5"/>'
        '<text x="18" y="22" font-family="DejaVu Sans, sans-serif" font-size="11" font-weight="bold" fill="#0F172A">1. SEGA GENESIS PORT 2 (DE-9 FEMALE - LOOKING INTO PLUG HOLES)</text>'
        '<polygon points="45,48 275,48 255,130 65,130" fill="#1E293B" stroke="#0F172A" stroke-width="2"/>'
        '<polygon points="55,56 265,56 247,122 73,122" fill="#334155"/>'
        f'{pins}'
        '<text x="160" y="149" font-family="DejaVu Sans, sans-serif" font-size="9" font-weight="bold" text-anchor="middle" fill="#334155">Wire colors vary by cable brand! Always test</text>'
        '<text x="160" y="162" font-family="DejaVu Sans, sans-serif" font-size="9" text-anchor="middle" fill="#475569">cut extension wires with a multimeter first.</text>'
        f'<rect x="298" y="38" width="366" height="134" rx="6" fill="#FFF" stroke="#CBD5E1"/>{ltxt}</svg>'
    )

def svg_chart():
    return (
        '<svg width="680" height="104" viewBox="0 0 680 104">'
        '<rect x="2" y="2" width="676" height="100" rx="8" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.5"/>'
        '<text x="18" y="20" font-family="DejaVu Sans, sans-serif" font-size="10.5" font-weight="bold" fill="#0F172A">4. TOTAL HARDWARE COST COMPARISON (BUDGET DIY VS. COMMERCIAL ADAPTERS)</text>'
        '<text x="18" y="43" font-family="DejaVu Sans, sans-serif" font-size="9" font-weight="bold">Option A: 5V Pro Micro (DIN)</text>'
        '<rect x="200" y="32" width="46" height="14" rx="3" fill="#16A34A"/><text x="254" y="43" font-family="DejaVu Sans, sans-serif" font-size="9" font-weight="bold" fill="#15803D">$12 - $16 (Cheapest 5V Native)</text>'
        '<text x="18" y="66" font-family="DejaVu Sans, sans-serif" font-size="9" font-weight="bold">Option B: Pi Pico Combo (USB+DIN)</text>'
        '<rect x="200" y="55" width="62" height="14" rx="3" fill="#0284C7"/><text x="270" y="66" font-family="DejaVu Sans, sans-serif" font-size="9" font-weight="bold" fill="#0369A1">$15 - $22 (No PC Needed for USB!)</text>'
        '<text x="18" y="89" font-family="DejaVu Sans, sans-serif" font-size="9" font-weight="bold" fill="#64748B">Used GenMDM (Wrong Firmware)</text>'
        '<rect x="200" y="78" width="395" height="14" rx="3" fill="#DC2626"/><text x="602" y="89" font-family="DejaVu Sans, sans-serif" font-size="9" font-weight="bold" fill="#DC2626">$170 - $230</text>'
        '</svg>'
    )
def svg_opt_a():
    wires = [
        (82,  "VCC (+5V)",   "Pin 5 (+5V)", "#DC2626", "RED"),
        (98,  "A3  (D0)",    "Pin 1 (D0)",  "#EA580C", "ORG"),
        (114, "A2  (D1)",    "Pin 2 (D1)",  "#CA8A04", "YEL"),
        (130, "A1  (D2)",    "Pin 3 (D2)",  "#16A34A", "GRN"),
        (146, "A0  (D3)",    "Pin 4 (D3)",  "#2563EB", "BLU"),
        (162, "Pin 6 (TL)",  "Pin 6 (TL)",  "#9333EA", "PRP"),
        (178, "Pin 7 (TH)",  "Pin 7 (TH)",  "#0891B2", "CYN"),
        (194, "GND",         "Pin 8 (GND)", "#1E293B", "BLK"),
        (210, "Pin 8 (TR)",  "Pin 9 (TR)",  "#DB2777", "PNK"),
    ]
    w_svg = "".join(
        f'<text x="488" y="{y+3}" font-family="monospace" font-size="8.2" font-weight="bold" text-anchor="end" fill="#F8FAFC">{pm}</text>'
        f'<circle cx="494" cy="{y}" r="3" fill="{c}"/><line x1="494" y1="{y}" x2="574" y2="{y}" stroke="{c}" stroke-width="2.2"/>'
        f'<rect x="521" y="{y-6}" width="26" height="11" rx="2" fill="#FFF" stroke="{c}" stroke-width="1"/>'
        f'<text x="534" y="{y+2.5}" font-family="monospace" font-size="7" font-weight="bold" text-anchor="middle" fill="{c}">{cn}</text>'
        f'<circle cx="574" cy="{y}" r="3" fill="{c}"/><text x="580" y="{y+3}" font-family="monospace" font-size="8.2" font-weight="bold" fill="#0F172A">{de}</text>'
        for y, pm, de, c, cn in wires
    )
    return (
        '<svg width="680" height="238" viewBox="0 0 680 238">'
        '<rect x="2" y="2" width="676" height="234" rx="8" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.5"/>'
        '<text x="16" y="20" font-family="DejaVu Sans, sans-serif" font-size="10.8" font-weight="bold" fill="#0F172A">2. OPTION A COLOR WIRING DIAGRAM: 5V PRO MICRO (5-PIN DIN MIDI - NO LEVEL SHIFTERS)</text>'
        '<circle cx="52" cy="105" r="30" fill="#FFF" stroke="#0F172A" stroke-width="2"/>'
        '<text x="52" y="62" font-family="DejaVu Sans, sans-serif" font-size="8.8" font-weight="bold" text-anchor="middle">5-PIN DIN IN</text>'
        '<text x="52" y="71" font-family="DejaVu Sans, sans-serif" font-size="7.2" text-anchor="middle" fill="#64748B">(Solder Side)</text>'
        '<circle cx="38" cy="94" r="3.8" fill="#2563EB"/><text x="29" y="92" font-family="DejaVu Sans, sans-serif" font-size="8.5" font-weight="bold" fill="#2563EB">5</text>'
        '<circle cx="66" cy="94" r="3.8" fill="#EA580C"/><text x="74" y="92" font-family="DejaVu Sans, sans-serif" font-size="8.5" font-weight="bold" fill="#EA580C">4</text>'
        '<circle cx="34" cy="113" r="2.8" fill="#94A3B8"/><text x="26" y="116" font-family="DejaVu Sans, sans-serif" font-size="7.5">1</text>'
        '<circle cx="52" cy="122" r="2.8" fill="#94A3B8"/><text x="52" y="131" font-family="DejaVu Sans, sans-serif" font-size="7" text-anchor="middle">2 NC</text>'
        '<circle cx="70" cy="113" r="2.8" fill="#94A3B8"/><text x="78" y="116" font-family="DejaVu Sans, sans-serif" font-size="7.5">3</text>'
        '<line x1="66" y1="94" x2="98" y2="94" stroke="#EA580C" stroke-width="2"/>'
        '<rect x="98" y="88" width="34" height="12" fill="#FEF3C7" stroke="#D97706"/><text x="115" y="97" font-family="DejaVu Sans, sans-serif" font-size="7.8" font-weight="bold" text-anchor="middle">220Ω</text>'
        '<line x1="132" y1="94" x2="168" y2="94" stroke="#EA580C" stroke-width="2"/>'
        '<polyline points="38,94 88,94 88,124 168,124" fill="none" stroke="#2563EB" stroke-width="2"/>'
        '<line x1="150" y1="94" x2="150" y2="124" stroke="#DC2626" stroke-width="1.6"/>'
        '<polygon points="145,113 155,113 150,104" fill="#DC2626"/><line x1="144" y1="104" x2="156" y2="104" stroke="#DC2626" stroke-width="1.6"/>'
        '<text x="118" y="116" font-family="DejaVu Sans, sans-serif" font-size="7.2" font-weight="bold" fill="#DC2626">1N4148</text>'
        '<rect x="168" y="74" width="84" height="82" rx="4" fill="#1E293B"/>'
        '<text x="210" y="116" font-family="DejaVu Sans, sans-serif" font-size="10" font-weight="bold" text-anchor="middle" fill="#FFF">6N138</text>'
        '<text x="210" y="132" font-family="DejaVu Sans, sans-serif" font-size="7.2" text-anchor="middle" fill="#94A3B8">Optocoupler</text>'
        '<text x="173" y="97" font-family="monospace" font-size="8" fill="#FDBA74">2:Anode</text>'
        '<text x="173" y="127" font-family="monospace" font-size="8" fill="#93C5FD">3:Cath</text>'
        '<text x="247" y="92" font-family="monospace" font-size="8" text-anchor="end" fill="#FCA5A5">8:+5V</text>'
        '<text x="247" y="118" font-family="monospace" font-size="8" text-anchor="end" fill="#86EFAC">6:Out</text>'
        '<text x="247" y="144" font-family="monospace" font-size="8" text-anchor="end" fill="#CBD5E1">5:GND</text>'
        '<line x1="252" y1="89" x2="342" y2="89" stroke="#DC2626" stroke-width="2"/>'
        '<rect x="282" y="96" width="28" height="11" fill="#FEF3C7" stroke="#D97706"/><text x="296" y="104" font-family="DejaVu Sans, sans-serif" font-size="7.2" font-weight="bold" text-anchor="middle">4.7kΩ</text>'
        '<line x1="296" y1="89" x2="296" y2="96" stroke="#DC2626" stroke-width="1.5"/><line x1="296" y1="107" x2="296" y2="115" stroke="#16A34A" stroke-width="1.5"/>'
        '<line x1="252" y1="115" x2="342" y2="115" stroke="#16A34A" stroke-width="2"/>'
        '<line x1="252" y1="141" x2="342" y2="141" stroke="#1E293B" stroke-width="2"/>'
        '<rect x="342" y="42" width="152" height="180" rx="6" fill="#0F172A" stroke="#0284C7" stroke-width="2"/>'
        '<text x="418" y="58" font-family="DejaVu Sans, sans-serif" font-size="9.5" font-weight="bold" text-anchor="middle" fill="#38BDF8">5V PRO MICRO</text>'
        '<text x="418" y="68" font-family="DejaVu Sans, sans-serif" font-size="7.2" text-anchor="middle" fill="#94A3B8">(ATmega32U4 16MHz)</text>'
        '<text x="349" y="92" font-family="monospace" font-size="8.2" fill="#FCA5A5">VCC (+5V)</text>'
        '<text x="349" y="118" font-family="monospace" font-size="8.2" fill="#86EFAC">Pin 0 (RX1)</text>'
        '<text x="349" y="144" font-family="monospace" font-size="8.2" fill="#CBD5E1">GND</text>'
        '<rect x="574" y="42" width="92" height="180" rx="6" fill="#FFF" stroke="#1E293B" stroke-width="2"/>'
        '<text x="620" y="58" font-family="DejaVu Sans, sans-serif" font-size="9" font-weight="bold" text-anchor="middle">GENESIS DE-9</text>'
        '<text x="620" y="68" font-family="DejaVu Sans, sans-serif" font-size="7.2" text-anchor="middle" fill="#64748B">(Port 2 Plug)</text>'
        f'{w_svg}'
        '<text x="340" y="232" font-family="DejaVu Sans, sans-serif" font-size="7.6" font-weight="bold" text-anchor="middle" fill="#DC2626">WARNING: Unplug RED Pin 5 (+5V) before connecting PC USB to flash firmware!</text>'
        '</svg>'
    )
def svg_opt_b():
    p_wires = [
        (60,  "VBUS (Pin 40)", "Pin 5 (+5V)", "#DC2626", "1N5817 >|"),
        (77,  "GP2  (Pin 4)",  "Pin 1 (D0)",  "#EA580C", "ORG"),
        (93,  "GP3  (Pin 5)",  "Pin 2 (D1)",  "#CA8A04", "YEL"),
        (109, "GP4  (Pin 6)",  "Pin 3 (D2)",  "#16A34A", "GRN"),
        (125, "GP5  (Pin 7)",  "Pin 4 (D3)",  "#2563EB", "BLU"),
        (141, "GP6  (Pin 9)",  "Pin 6 (TL)",  "#9333EA", "PRP"),
        (157, "GP7  (Pin 10)", "Pin 7 (TH)",  "#0891B2", "1.8k/3.3k"),
        (173, "GND  (Pin 38)", "Pin 8 (GND)", "#1E293B", "BLK"),
        (189, "GP8  (Pin 11)", "Pin 9 (TR)",  "#DB2777", "PNK"),
    ]
    pw_svg = "".join(
        f'<text x="366" y="{y+3}" font-family="monospace" font-size="8.2" font-weight="bold" text-anchor="end" fill="#F8FAFC">{pl}</text>'
        f'<circle cx="372" cy="{y}" r="3" fill="{c}"/><line x1="372" y1="{y}" x2="556" y2="{y}" stroke="{c}" stroke-width="2.2"/>'
        f'<rect x="436" y="{y-6}" width="56" height="11" rx="2" fill="#FFF" stroke="{c}" stroke-width="1"/>'
        f'<text x="464" y="{y+2.5}" font-family="monospace" font-size="7.2" font-weight="bold" text-anchor="middle" fill="{c}">{tg}</text>'
        f'<circle cx="556" cy="{y}" r="3" fill="{c}"/><text x="562" y="{y+3}" font-family="monospace" font-size="8.2" font-weight="bold" fill="#0F172A">{de}</text>'
        for y, pl, de, c, tg in p_wires
    )
    return (
        '<svg width="680" height="212" viewBox="0 0 680 212">'
        '<rect x="2" y="2" width="676" height="208" rx="8" fill="#FFFBEB" stroke="#F59E0B" stroke-width="1.5"/>'
        '<text x="16" y="20" font-family="DejaVu Sans, sans-serif" font-size="10.8" font-weight="bold" fill="#92400E">3. OPTION B COLOR WIRING DIAGRAM: RASPBERRY PI PICO (3.3V SAFE - USB HOST + 5-PIN DIN COMBO)</text>'
        '<rect x="14" y="34" width="210" height="164" rx="6" fill="#FFF" stroke="#FCD34D" stroke-width="1.5"/>'
        '<text x="24" y="50" font-family="DejaVu Sans, sans-serif" font-size="9" font-weight="bold" fill="#92400E">MANDATORY 3.3V PROTECTION:</text>'
        '<text x="24" y="66" font-family="monospace" font-size="8" font-weight="bold" fill="#0891B2">1. GP7 Voltage Divider (CYN):</text>'
        '<text x="24" y="79" font-family="monospace" font-size="7.8">DE-9 Pin 7 -[1.8kΩ]-+-&gt; GP7</text>'
        '<text x="24" y="91" font-family="monospace" font-size="7.8">                    +-[3.3kΩ]-GND</text>'
        '<text x="24" y="110" font-family="monospace" font-size="8" font-weight="bold" fill="#DC2626">2. VBUS Diode (RED):</text>'
        '<text x="24" y="122" font-family="monospace" font-size="7.8">DE-9 Pin 5 -[1N5817 &gt;|]-&gt; VBUS</text>'
        '<text x="24" y="141" font-family="monospace" font-size="8" font-weight="bold" fill="#16A34A">3. Optional 5-Pin DIN MIDI:</text>'
        '<text x="24" y="153" font-family="monospace" font-size="7.8">6N138 Pin 8 -&gt; Pico 3V3 (Pin 36)</text>'
        '<text x="24" y="165" font-family="monospace" font-size="7.8">6N138 Pin 6 -&gt; GP1 (Pin 2) + 4.7k</text>'
        '<text x="24" y="185" font-family="DejaVu Sans, sans-serif" font-size="7.6" font-weight="bold" fill="#78350F">Plug USB keyboard into Pico OTG!</text>'
        '<rect x="236" y="34" width="136" height="164" rx="6" fill="#0F172A" stroke="#16A34A" stroke-width="2"/>'
        '<text x="304" y="49" font-family="DejaVu Sans, sans-serif" font-size="9.5" font-weight="bold" text-anchor="middle" fill="#4ADE80">PI PICO (RP2040)</text>'
        '<rect x="556" y="34" width="108" height="164" rx="6" fill="#FFF" stroke="#1E293B" stroke-width="2"/>'
        '<text x="610" y="49" font-family="DejaVu Sans, sans-serif" font-size="9" font-weight="bold" text-anchor="middle">GENESIS DE-9</text>'
        f'{pw_svg}</svg>'
    )
def build_page2(lang="ja"):
    rows = ""
    for tag, part, cost, where, notes in (PARTS_LIST_JA if lang == "ru_ocs" else PARTS_LIST):
        cls = "badge-a" if tag == "OPT A" else ("badge-b" if tag == "OPT B" else "badge-all")
        rows += f'<tr><td><span class="{cls}">{tag}</span></td><td><strong>{part}</strong></td><td>{cost}</td><td>{where}</td><td>{notes}</td></tr>'

    if lang == "ru_ocs":
        return (
            '<div class="pb"></div><h2>5. Скѫпое исчисленїе снадобїи и тайныѩ кѫплѧ дѣлѧ обрѣтенїѧ ихъ</h2><p style="margin:0 0 4px 0;">Никакихъ же кѫзньныхъ пєчатныхъ дъскъ или драгыхъ талїсманъ GenMDM свыше 170 сребрьникъ (иже вьсѧко чюждь и несъгласьнъ уставъ творѧтъ) <strong>не трѣбѣ ѥстъ</strong>. Аще убо повелиши по сѣти управляѫщїи крїсталлъ и продължєньнѫѩ ужищѫ, скоуѥши сїѥ орѫдїѥ мьнѣѥ 22 сребрьникъ:</p><table><thead><tr><th style="width:9%;">Чинъ</th><th style="width:28%;">Снадобь и оуставъ ѥго</th><th style="width:10%;">Цѣна</th><th style="width:23%;">Къдѣ оубожѣѥ обрѣсти</th><th style="width:30%;">На что зьрѣти при кѫпли и сѣти вражїѩ</th></tr></thead><tbody>'
            f'</tr></thead><tbody>{rows}</tbody></table>'
            f'<div class="svg-wrap">{svg_img(svg_chart())}</div>'
            '</div><h2>6. Родъ заклѧтїи: дрєвьнѧѩ начьртанїѧ v0/v1 противѫ очищєныхъ v2/v3</h2><div class="warn-box"><strong>Вєлїѥ прѣдостєрєжєнїѥ, аще обрѧщєши дрєвьнѧѩ начьртанїѧ v0/v1:</strong><br/>Прьвїи образьци съвѧзаахѫ жилы <code>D0..D3</code> съ гвоздїи <code>2, 3, 4, 5</code>, а <code>TR</code> съ гвоздємь <code>8</code>, творѧщє чєтыри раздѣльныя зъванїѧ <code>digitalWrite()</code>. <strong>Прѣмѣнѧти ПЗУ-Книгѫ Sega Genesis 68000 дѣлѧ v2/v3 не трѣбѣ ѥстъ</strong>, нъ обновлѥнїѥ крїсталла на <strong>v2/v3</strong> изгонитъ три тѧжькыѩ нєдѫгы:<ol><li><strong>Ѥдинотактноѥ въписанїѥ въ врата противѫ мѫдьльнаго <code>digitalWrite()</code>:</strong> Въ чинѣ <code>ReadPort2AutoMIDI</code> воѥвода Genesis 68000 чьтєтъ мьньшїи полѫбайтъ тъкмо по <strong>~1.5 мїкросєкоундѣ</strong> (<code>nop; nop</code>) по съврьжєнїи жилы <code>TH</code> въ низъ. Чєтыри зъванїѧ <code>digitalWrite()</code> на 16 МГц Arduino тѧгнѫтъ ~20 &mu;s, отънѫдѫжє на истїньнѣмь орѫдїи гласи пропадаѭтъ и строи сѧ развращаѥтъ. Начьртанїѧ v2/v3 събираѭтъ <code>D0..D3</code> въ ѥдинъ желѣзьнъ съставъ (<code>PORTF</code> на Pro Micro, <code>PORTD</code> на Nano, <code>SIO</code> на Pico), обновлѧѭщє вьсѧ 4 чрьты въкоупѣ за <strong>1 оударъ сърьдьца ЦП (62.5 нс)</strong>.</li><li><strong>Ограждєноѥ отъ прѣрꙑванїи окъно полѫбайта:</strong> Начьртанїѧ v2/v3 заключаѭтъ рѫкоданїѥ мьньшаго полѫбайта <code>TH</code> въ запрѣтъ прѣрꙑванїи <code>noInterrupts()</code>, да нє мѫдѧтъ слоужьбы USB и UART посрѣдѣ байта.</li><li><strong>Сълиꙗтєль тєкѫщаго чина (v3 Combo):</strong> Въкоупѣ пріѥмлѧ 5-гвоздєвыи DIN и USB MIDI, съжатꙑи «тєкѫщїи чинъ» DIN можетъ сѧ сърѣсти съ вѧзками USB. Заклѧтїѥ <code>genesis_midi_pico_combo_v3.ino</code> разврьзаѥтъ тєкѫщїи чинъ DIN въ исплънєныя 2/3-байтовыѩ посылкы въ 128-байтовѣ хранилищи FIFO.</li></ol></div>'
        )
    return (
        '<div class="pb"></div>'
        '<h2>5. Budget Parts Shopping List &amp; Where to Buy Cheap</h2>'
        '<p style="margin:0 0 4px 0;">You do <strong>not</strong> need a custom PCB or a $170+ GenMDM cartridge (which uses an incompatible protocol anyway). Order the board and extension cable online and keep the whole build under $22:</p>'
        '<table><thead><tr>'
        '<th style="width:9%;">Build</th><th style="width:28%;">Part Name &amp; Exact Spec</th><th style="width:10%;">Cost</th>'
        '<th style="width:23%;">Where to Buy Cheap</th><th style="width:30%;">Buyer Notes &amp; Pitfalls to Avoid</th>'
        f'</tr></thead><tbody>{rows}</tbody></table>'
        f'<div class="svg-wrap">{svg_img(svg_chart())}</div>'
        '<h2>6. Firmware Versions: Legacy v0/v1 Sketches vs. Upgraded v2/v3 Firmware</h2>'
        '<div class="warn-box">'
        '<strong>Important Note If You Stumble Upon the Older v0/v1 Sketches:</strong><br/>'
        'The original prototype sketches wired <code>D0..D3</code> to Pins <code>2, 3, 4, 5</code> and <code>TR</code> to Pin <code>8</code> using four separate <code>digitalWrite()</code> calls. '
        '<strong>Your Sega Genesis 68000 ROM does NOT need to be changed to use v2/v3</strong>, but upgrading your microcontroller firmware to <strong>v2/v3</strong> fixes three major hardware issues:'
        '<ol>'
        '<li><strong>1-Cycle Port Writes vs. Slow <code>digitalWrite()</code>:</strong> In <code>ReadPort2AutoMIDI</code>, the Genesis 68000 reads the low nibble only <strong>~1.5 microseconds</strong> (<code>nop; nop</code>) after pulling <code>TH</code> low. Four <code>digitalWrite()</code> calls on a 16 MHz Arduino take ~20 &mu;s, causing dropped notes or wrong pitches on real hardware. The v2/v3 sketches group <code>D0..D3</code> onto one hardware register (<code>PORTF</code> on Pro Micro, <code>PORTD</code> on Nano, <code>SIO</code> on Pico) so all 4 bits update simultaneously in <strong>1 CPU cycle (62.5 ns)</strong>.</li>'
        '<li><strong>Interrupt-Safe Low-Nibble Window:</strong> v2/v3 wraps the <code>TH</code> low-nibble handshake in <code>noInterrupts()</code> so incoming USB or UART interrupts never stall mid-byte.</li>'
        '<li><strong>Running-Status Merger (v3 Combo):</strong> When merging 5-Pin DIN and USB MIDI together, compressed DIN "Running Status" streams can collide with USB packets. <code>genesis_midi_pico_combo_v3.ino</code> expands DIN running status into atomic 2/3-byte packets inside a 128-byte FIFO.</li>'
        '</ol></div>'
    )

def build_checklist(lang="ja"):
    if lang == "ru_ocs":
        return (
            '<h2>7. Чинъ кованїѧ и оустроѥнїѧ Genesis по стєпєньмъ</h2><ol><li><strong>Прьвѣѥ въдъхни заклѧтїѥ (прѣждє сьваркы жилъ):</strong> Въложи <code>genesis_midi_din_promicro_v2.ino</code> (Чинъ А) или <code>genesis_midi_pico_combo_v3.ino</code> (Чинъ Б) чрѣзъ Arduino IDE. На дъскѣ Raspberry Pi Pico избєри <strong>CPU Speed: 120 MHz</strong> и <strong>USB Stack: Adafruit TinyUSB Host (native)</strong>.</li><li><strong>Испытанїѥ отъсѣчєныѩ ужища:</strong> Отъсѣци мѫжьскъ коусъ ужища Sega Genesis и мѣрилъмь зъванїѧ испытаи съгласїѥ цвѣтъ жилъ съ гвоздїи 1–9 жєньскаго гнѣзда DE-9.</li><li><strong>Сьварка и стража огнѧ:</strong> Съвѧжи оптопарѫ 6N138, съпротивлѥнїѧ и ужищє DE-9 по начьртанїю на прьвѣи страницѣ. <strong>Николижє нє привѧзꙑваи гвоздь 5 (+5V) отъ Genesis, доньдєжє крїсталлъ привѧзанъ ѥстъ къ вратомъ USB</strong> (развѣ аще поставиши стражьнъ дїодъ 1N5817 на жилу Pico VBUS).</li><li><strong>Освѧщєнїѥ Книгы 12-Tone Torus:</strong> Вънъзи прѣходьникъ въ <strong>2-ѧ врата</strong> (гѫсли или раздѣлитєль Team Player вънъзаѭтъ сѧ въ <strong>Врата 1</strong>). Оудари <strong>Mode + Start</strong> &rarr; <strong>PAGE 2</strong> и оустави <strong>PORT 2 MODE</strong> въ <code>MIDI LOCKED</code>, <strong>MIDI MODE</strong> въ <code>5-VOICE POLY</code> (или <code>SYNTH (14)</code>) и <strong>MIDI CHAN</strong> въ <code>ALL (OMNI)</code>.</li></ol>'
        )
    return (
        '<h2>7. Step-by-Step Assembly &amp; Genesis Setup Checklist</h2>'
        '<ol>'
        '<li><strong>Flash Firmware First (Before Wiring):</strong> Upload <code>genesis_midi_din_promicro_v2.ino</code> (Option A) or <code>genesis_midi_pico_combo_v3.ino</code> (Option B) via Arduino IDE. On Raspberry Pi Pico, set <strong>CPU Speed: 120 MHz</strong> and <strong>USB Stack: Adafruit TinyUSB Host (native)</strong>.</li>'
        '<li><strong>Beep Out Your Cut Extension Cable:</strong> Cut off the male end of the Sega Genesis extension cable. Use a multimeter in continuity mode to map each wire color to female DE-9 Pins 1-9.</li>'
        '<li><strong>Wire &amp; Check Power Safety:</strong> Connect the 6N138 optocoupler, resistors, and DE-9 wires per Page 1. <strong>Never connect Genesis Pin 5 (+5V) while your microcontroller is plugged into a PC USB port</strong> (unless using the 1N5817 diode on Pico VBUS).</li>'
        '<li><strong>Configure the 12-Tone Torus ROM:</strong> Plug your adapter into <strong>Controller Port 2</strong> (keep your pad or Team Player multitap in <strong>Port 1</strong>). Press <strong>Mode + Start</strong> &rarr; <strong>PAGE 2</strong> &rarr; set <strong>PORT 2 MODE</strong> to <code>MIDI LOCKED</code>, <strong>MIDI MODE</strong> to <code>5-VOICE POLY</code> (or <code>SYNTH (14)</code>), and <strong>MIDI CHAN</strong> to <code>ALL (OMNI)</code>.</li>'
        '</ol>'
    )

def svg_dual_link():
    return (
        '<svg width="680" height="198" viewBox="0 0 680 198">'
        '<rect x="2" y="2" width="676" height="194" rx="8" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.5"/>'
        '<text x="16" y="20" font-family="DejaVu Sans, sans-serif" font-size="10.8" font-weight="bold" fill="#0F172A">8. DUAL-GENESIS 11-VOICE LINKING &amp; TEAM PLAYER 4-PORT COLOR WIRING</text>'
        '<rect x="14" y="32" width="320" height="154" rx="6" fill="#FFFFFF" stroke="#94A3B8"/>'
        '<text x="24" y="48" font-family="DejaVu Sans, sans-serif" font-size="9.5" font-weight="bold" fill="#0F172A">A. Direct Port 2 Crossover Cable (2 Consoles)</text>'
        '<text x="24" y="61" font-family="DejaVu Sans, sans-serif" font-size="7.8" fill="#475569">Cut two Genesis extension cables &amp; cross Pins 1 &amp; 2:</text>'
        '<rect x="24" y="70" width="114" height="84" rx="4" fill="#0F172A"/>'
        '<text x="81" y="85" font-family="DejaVu Sans, sans-serif" font-size="8.2" font-weight="bold" text-anchor="middle" fill="#38BDF8">GENESIS 1 (MASTER)</text>'
        '<text x="81" y="103" font-family="monospace" font-size="8.2" text-anchor="middle" fill="#FDBA74">Pin 1 (TX) [ORG]</text>'
        '<text x="81" y="121" font-family="monospace" font-size="8.2" text-anchor="middle" fill="#FDE047">Pin 2 (CTS)[YEL]</text>'
        '<text x="81" y="139" font-family="monospace" font-size="8.2" text-anchor="middle" fill="#CBD5E1">Pin 8 (GND)[BLK]</text>'
        '<rect x="210" y="70" width="114" height="84" rx="4" fill="#0F172A"/>'
        '<text x="267" y="85" font-family="DejaVu Sans, sans-serif" font-size="8.2" font-weight="bold" text-anchor="middle" fill="#F472B6">GENESIS 2 (SLAVE)</text>'
        '<text x="267" y="103" font-family="monospace" font-size="8.2" text-anchor="middle" fill="#FDE047">Pin 1 (RDY)[YEL]</text>'
        '<text x="267" y="121" font-family="monospace" font-size="8.2" text-anchor="middle" fill="#FDBA74">Pin 2 (RX) [ORG]</text>'
        '<text x="267" y="139" font-family="monospace" font-size="8.2" text-anchor="middle" fill="#CBD5E1">Pin 8 (GND)[BLK]</text>'
        '<line x1="138" y1="100" x2="210" y2="118" stroke="#EA580C" stroke-width="2.2"/>'
        '<line x1="138" y1="118" x2="210" y2="100" stroke="#CA8A04" stroke-width="2.2"/>'
        '<line x1="138" y1="136" x2="210" y2="136" stroke="#1E293B" stroke-width="2.2"/>'
        '<text x="174" y="170" font-family="DejaVu Sans, sans-serif" font-size="7.8" font-weight="bold" text-anchor="middle" fill="#DC2626">NEVER connect Pin 5 (+5V RED) between consoles!</text>'
        '<rect x="346" y="32" width="320" height="154" rx="6" fill="#FFFFFF" stroke="#94A3B8"/>'
        '<text x="356" y="48" font-family="DejaVu Sans, sans-serif" font-size="9.5" font-weight="bold" fill="#0F172A">B. Team Player + MIDI + Dual-Link Topology</text>'
        '<text x="356" y="65" font-family="monospace" font-size="8.2" font-weight="bold" fill="#0369A1">[Genesis 1 Port 1] &lt;-- Sega Team Player (4-Port)</text>'
        '<text x="356" y="79" font-family="monospace" font-size="8" fill="#334155">  |- Sub-Port 1A : Pad 1 (Scale Deg 1-3, Mode)</text>'
        '<text x="356" y="92" font-family="monospace" font-size="8" fill="#334155">  |- Sub-Port 1B : Pad 2 (Scale Deg 4-9, Drums)</text>'
        '<text x="356" y="109" font-family="monospace" font-size="8.2" font-weight="bold" fill="#15803D">[Genesis 1 Port 2] &lt;-- MIDI Adapter (Nibble IN)</text>'
        '<text x="356" y="123" font-family="monospace" font-size="8" fill="#334155">  |- Plays Voices 1-5 on Genesis 1 YM2612</text>'
        '<text x="356" y="137" font-family="monospace" font-size="8" fill="#334155">  |- Overflow Voices 6-11 -&gt; Genesis 2 (Slave)</text>'
        '<text x="356" y="154" font-family="DejaVu Sans, sans-serif" font-size="7.8" fill="#475569">Use a microcontroller with 2x DE-9 plugs to feed</text>'
        '<text x="356" y="166" font-family="DejaVu Sans, sans-serif" font-size="7.8" fill="#475569">MIDI to Master &amp; relay serial TX to Slave Port 2.</text>'
        '</svg>'
    )

def build_page3(lang="ja"):
    if lang == "ru_ocs":
        return (
            '<div class="pb"></div><h2>8. Съборъ мъногыхъ гѫслии и съпрѧжєнїѥ дъвою Genesis на 11 гласъ</h2><p style="margin:0 0 5px 0;">Книга 12-Tone Torus даѥтъ съковати дъвѣ истїньнѣи орѫдїи Sega Genesis въ <strong>11-гласьнъ хоръ FM</strong>, съхранѧѧ обѣма рѫкама дъва 6-гвоздєва талїсмана на раздѣлитєли Sega Team Player въ Вратѣхъ 1:</p><div class="svg-wrap">'
            f'<div class="svg-wrap">{svg_img(svg_dual_link())}</div>'
            '</div><h2>9. Оустроѥнїѥ трєтїѩ скрижали (PAGE 3: Мъногогнѣздїѥ и съпрѧжєнїѥ дъвою Genesis)</h2><table><thead><tr><th style="width:22%;">Оуставъ (PAGE 3)</th><th style="width:24%;">Подобаѫщїи чинъ</th><th style="width:54%;">Тайноѥ дѣиство</th></tr></thead><tbody><tr><td><strong>PORT 1 MODE</strong></td><td><code>AUTO (TAP)</code> или <code>TEAM PLAYER</code></td><td>Самъ вѣсть раздѣлитєль Sega Team Player въ Вратѣхъ 1, оуставлѧѧ <strong>Sub-Port 1A &rarr; Pad 1</strong> и <strong>Sub-Port 1B &rarr; Pad 2</strong>, оставлѧѧ Врата 2 свободьна.</td></tr><tr><td><strong>LINK ROLE (Master)</strong></td><td><code>MASTER (TX)</code> или <code>MASTER UNISON</code></td><td><strong>MASTER (TX):</strong> Поѥтъ гласи 1–5 на прьвѣмь орѫдїи, а гласи 6–11 посꙑлаѥтъ на Genesis 2 (11-гласьнъ хоръ).<br/><strong>MASTER UNISON:</strong> Посꙑлаѥтъ вьсѧ гласи на обѣ орѫдїи въкоупѣ дѣлѧ гѫстаго ѥдиногласїѧ.</td></tr><tr><td><strong>LINK ROLE (Slave)</strong></td><td><code>SLAVE (RX)</code></td><td>Оуставлѧѥтъ сѧ на <strong>Genesis 2</strong>. Самъ прѣводитъ вътороѥ орѫдїѥ въ чинъ <code>5-VOICE POLY</code> и вънємлєтъ гвоздю 2 Вратъ 2 на брьзости 4800 бодъ.</td></tr><tr><td><strong>LINK SOURCE</strong></td><td><code>MIDI ONLY</code> или <code>ALL(MIDI+PAD)</code></td><td>Оуказѫѥтъ, посꙑлати ли на Genesis 2 тъкмо вънѣшьнѧѩ гласи MIDI или и игрѫ отъ гѫслии.</td></tr><tr><td><strong>EXP PORT LINK</strong></td><td><code>OFF (DEFAULT)</code></td><td>Оставлѧи въ чинѣ <code>OFF</code>, єгда дѣиствѫѥши ужищємь Вратъ 2 DE-9. Прѣмѣнѧи на <code>LATCH $400000</code> или <code>BUS HOLD (YM)</code> тъкмо аще коуѥши мостъ на 28-гвоздєвыи боковꙑи разъѥмъ.</td></tr></tbody></table><div class="box"><strong>Клѧтва о прѣкрьстьнѣи ужищи (Николижє нє съвѧзꙑваи гвоздь 5 междю орѫдїи!):</strong><br/>Аще съвѧзѫѥши прѧмо Genesis 1 и Genesis 2 прѣкрьстьноѭ ужищєѭ Вратъ 2 (начьртанїѥ А вꙑшє), <strong>съвѧжи тъкмо три жилы:</strong> <code>Pin 1 &harr; Pin 2 [ORG]</code>, <code>Pin 2 &harr; Pin 1 [YEL]</code> и <code>Pin 8 (GND) &harr; Pin 8 (GND) [BLK]</code>. Николижє нє съвѧзꙑваи <code>Pin 5 (+5V RED)</code> междю дъвѣма въждьжєнома орѫдїѥма Sega Genesis.</div>'
        )
    return (
        '<div class="pb"></div>'
        '<h2>8. Multi-Controller &amp; Dual-Genesis 11-Voice Polyphony Setup</h2>'
        '<p style="margin:0 0 5px 0;">The 12-Tone Torus ROM supports up to <strong>11 simultaneous FM voices</strong> across two linked Sega Genesis consoles while keeping two 6-button controllers active via a Sega Team Player multitap on Port 1:</p>'
        f'<div class="svg-wrap">{svg_img(svg_dual_link())}</div>'
        '<h2>9. Settings Page 3 Configuration (Multitap &amp; Dual-Genesis Link)</h2>'
        '<table><thead><tr>'
        '<th style="width:22%;">Setting (PAGE 3)</th><th style="width:24%;">Recommended Value</th><th style="width:54%;">What It Does</th>'
        '</tr></thead><tbody>'
        '<tr><td><strong>PORT 1 MODE</strong></td><td><code>AUTO (TAP)</code> or <code>TEAM PLAYER</code></td><td>Detects the Sega Team Player on Port 1 automatically and maps <strong>Sub-Port 1A &rarr; Pad 1</strong> and <strong>Sub-Port 1B &rarr; Pad 2</strong>, freeing Port 2 completely.</td></tr>'
        '<tr><td><strong>LINK ROLE (Master)</strong></td><td><code>MASTER (TX)</code> or <code>MASTER UNISON</code></td><td><strong>MASTER (TX):</strong> Plays notes 1-5 locally and sends notes 6-11 to Genesis 2 (11-voice polyphony).<br/><strong>MASTER UNISON:</strong> Mirrors every note to both consoles for massive stacked layers.</td></tr>'
        '<tr><td><strong>LINK ROLE (Slave)</strong></td><td><code>SLAVE (RX)</code></td><td>Set on <strong>Genesis 2</strong>. Automatically switches Genesis 2 into <code>5-VOICE POLY</code> expander mode and listens at 4800 baud on Port 2 Pin 2.</td></tr>'
        '<tr><td><strong>LINK SOURCE</strong></td><td><code>MIDI ONLY</code> or <code>ALL(MIDI+PAD)</code></td><td>Choose whether only external MIDI notes overflow to Genesis 2, or both MIDI and controller button presses overflow together.</td></tr>'
        '<tr><td><strong>EXP PORT LINK</strong></td><td><code>OFF (DEFAULT)</code></td><td>Leave <code>OFF</code> when using Port 2 DE-9 cables. Only change to <code>LATCH $400000</code> or <code>BUS HOLD (YM)</code> if building a 28-pin side expansion-port bridge.</td></tr>'
        '</tbody></table>'
        '<div class="box"><strong>Crossover Cable Warning (Never Wire Pin 5 Across Consoles!):</strong><br/>'
        'When building the direct Port 2 crossover cable between Genesis 1 and Genesis 2 (Diagram A above), <strong>only connect 3 wires:</strong> <code>Pin 1 &harr; Pin 2 [ORG]</code>, <code>Pin 2 &harr; Pin 1 [YEL]</code>, and <code>Pin 8 (GND) &harr; Pin 8 (GND) [BLK]</code>. Never connect <code>Pin 5 (+5V RED)</code> between two powered-on Sega Genesis consoles.</div>'
    )

PARTS_LIST_JA = [
    ("OPT A", "Pro Micro ATmega32U4 (5V / 16MHz)", "$5 - $8", "AliExpress, Amazon, eBay",
     'Истїньно избєри родъ на 5V / 16 МГц (3.3V / 8 МГц нє ключитъ сѧ). Родьнъ огнь 5 вольтъ избавлѧѥтъ отъ дѣлитєль силꙑ.'),
    ("OPT B", "Raspberry Pi Pico + Micro-USB OTG Cable", "$6 - $8", "Micro Center, PiShop.us, DigiKey, Amazon",
     'Оудобьнѣиша дъска Pico H съ въкованꙑими гвоздїи. Даѥтъ привѧзꙑвати USB MIDI гѫсли безъ вєликаго сьчитатєлѧ.'),
    ("BOTH", "Sega Genesis 9-Pin Extension Cable (6 ft)", "$5 - $7", 'Amazon, eBay, AliExpress, тържища дрєвьнихъ рѣдъкостии',
     'Отъсѣци мѫжьскъ коусъ и обнажи жилы. Желѣзьнїи разъѥми DB9 нє въходѧтъ въ гнѣздо Genesis.'),
    ("DIN ONLY", "6N138 Optocoupler + 8-Pin DIP IC Socket", "$1 - $2", "Tayda Electronics, DigiKey, Mouser, Amazon",
     'Прьвѣѥ въвари 8-гвоздєвоѥ ложє, а самъ крїсталлъ 6N138 въложи послѣди, да нє пожєжєши ѥго паꙗльникомь.'),
    ("DIN ONLY", "5-Pin DIN Female MIDI Jack (180 deg)", "$1 - $2", "Tayda Electronics, Amazon, SynthCube",
     'Или разсѣци наполы дєшєвѫѩ 5-гвоздєвѫѩ ужищѫ MIDI и привари прѧмо гвоздїи 4 и 5.'),
    ("BOTH", "1/4W Resistors: 220Ω, 4.7kΩ (+1.8k, 3.3k B)", "$1 - $4", 'Tayda ($0.02 за ѥдинъ) или събори съпротивлѥнїи съ Amazon',
     '220 Омъ и 4.7 кОмъ слоужатъ вратомъ MIDI. Дѣлитєль 1.8 кОмъ + 3.3 кОмъ нѫждьнъ дѣлѧ сънижєнїѧ 5V до 3.2V на гвозди Pico GP7.'),
    ("BOTH", "Diodes: 1x 1N4148 (+1x 1N5817 for Opt B)", "$1", "Tayda Electronics, DigiKey, Amazon",
     'Чрьта 1N4148 зьритъ къ гвоздю 2 6N138. Чрьта 1N5817 зьритъ къ Pico VBUS (Pin 40), заградѧѭщи възвратьнъ токъ въ USB.'),
    ("BOTH", "Perfboard (5x7 cm) or Mini Breadboard", "$2 - $3", "Amazon, AliExpress, Tayda Electronics",
     'Прьвѣѥ испытаи сїѥ на протыкаємѣи дъскѣ, послѣди жє прѣнєси на сьваръчнѫѩ дъскѫ въ сьжимаѥмѣи трѫбѣ.'),
]

PARTS_LIST = [
    ("OPT A", "Pro Micro ATmega32U4 (5V / 16MHz)", "$5 - $8", "AliExpress, Amazon, eBay",
     "MUST be 5V / 16MHz (not 3.3V / 8MHz). Native 5V logic needs zero voltage dividers."),
    ("OPT B", "Raspberry Pi Pico + Micro-USB OTG Cable", "$6 - $8", "Micro Center, PiShop.us, DigiKey, Amazon",
     "Get Pico H for pre-soldered headers. Lets you plug USB keyboards/guitars directly in with no PC."),
    ("BOTH", "Sega Genesis 9-Pin Extension Cable (6 ft)", "$5 - $7", "Amazon, eBay, AliExpress, retro shops",
     "Cut off male plug & strip wires. Do NOT use a PC metal-shell DB9 (shroud won't fit Genesis port)."),
    ("DIN ONLY", "6N138 Optocoupler + 8-Pin DIP IC Socket", "$1 - $2", "Tayda Electronics, DigiKey, Mouser, Amazon",
     "Always solder the 8-pin socket first, then insert the 6N138 chip so soldering heat never damages it."),
    ("DIN ONLY", "5-Pin DIN Female MIDI Jack (180 deg)", "$1 - $2", "Tayda Electronics, Amazon, SynthCube",
     "Or cut a cheap $3 5-pin MIDI cable in half and wire Pin 4 & Pin 5 directly without a panel jack."),
    ("BOTH", "1/4W Resistors: 220Ω, 4.7kΩ (+1.8k, 3.3k B)", "$1 - $4", "Tayda ($0.02 each) or Amazon resistor kit",
     "220Ω & 4.7kΩ are for MIDI IN. 1.8kΩ + 3.3kΩ are mandatory on Pico GP7 to step 5V down to 3.2V."),
    ("BOTH", "Diodes: 1x 1N4148 (+1x 1N5817 for Opt B)", "$1", "Tayda Electronics, DigiKey, Amazon",
     "1N4148 stripe faces 6N138 Pin 2. 1N5817 stripe faces Pico VBUS (Pin 40) to prevent USB back-feeding."),
    ("BOTH", "Perfboard (5x7 cm) or Mini Breadboard", "$2 - $3", "Amazon, AliExpress, Tayda Electronics",
     "Prototype on a solderless breadboard first, then transfer to perfboard + heat-shrink tubing."),
]

CSS_STYLE = (
    '@page { size: letter portrait; margin: 0.34in 0.40in; }'
    'body { font-family: -apple-system, BlinkMacSystemFont, "Noto Sans CJK JP", "DejaVu Sans", "DejaVu Sans", DejaVu Sans, sans-serif; color: #0F172A; font-size: 8.2pt; line-height: 1.26; margin: 0; }'
    '.hdr { background: #0F172A; color: #FFF; padding: 10px 14px; border-radius: 7px; margin-bottom: 5px; }'
    '.hdr h1 { font-size: 13.5pt; margin: 0 0 2px 0; } .hdr p { font-size: 8.4pt; color: #94A3B8; margin: 0; }'
    '.box { background: #F8FAFC; border: 1px solid #CBD5E1; border-left: 4px solid #0284C7; padding: 6px 10px; border-radius: 5px; margin-bottom: 6px; }'
    '.warn-box { background: #FEF2F2; border: 1px solid #FECACA; border-left: 4px solid #DC2626; padding: 6px 10px; border-radius: 5px; margin: 6px 0; }'
    '.svg-wrap { text-align: center; margin: 4px 0; } .pb { page-break-before: always; }'
    'h2 { font-size: 10.2pt; border-bottom: 1.5px solid #CBD5E1; padding-bottom: 2px; margin: 6px 0 4px 0; }'
    'table { width: 100%; border-collapse: collapse; font-size: 7.7pt; margin-bottom: 4px; }'
    'th, td { border: 1px solid #CBD5E1; padding: 2.5px 5px; text-align: left; vertical-align: top; } th { background: #F1F5F9; font-weight: 800; }'
    '.badge-a { background: #DCFCE7; color: #166534; font-weight: 800; padding: 1px 4px; border-radius: 3px; font-size: 7.4pt; }'
    '.badge-b { background: #E0F2FE; color: #075985; font-weight: 800; padding: 1px 4px; border-radius: 3px; font-size: 7.4pt; }'
    '.badge-all { background: #F1F5F9; color: #334155; font-weight: 800; padding: 1px 4px; border-radius: 3px; font-size: 7.4pt; }'
    'ol { margin: 4px 0; padding-left: 18px; } li { margin-bottom: 2px; }'
    'code { font-family: monospace; background: #F1F5F9; padding: 1px 3px; border-radius: 3px; font-size: 8pt; }'
)

def build_page1(lang="ja"):
    if lang == "ru_ocs":
        return (
            '<div class="hdr"><h1>12-TONE TORUS SEGA GENESIS: ДРЄВЬНѦ СКРИЖАЛЬ ЖЕЛѢЗЬНАГО MIDI</h1><p>Начьртанїѧ потайнаго прѣходьника Вратъ 2 &bull; Цвѣтьныѩ сьваркы &bull; Скѫпоѥ исчисленїѥ снадобїи ($12–$22 вьсєго)</p></div><div class="box"><strong>Кꙑи чинъ избрати?</strong><br/>&bull; <span class="badge-a">OPTION A ($12-$16)</span> <strong>5V Arduino Pro Micro (5-Pin DIN MIDI):</strong> Прьстѣишаѧ 5-вольтоваѧ коузьнѧ безъ ѥдинаго дѣлитєлѧ силꙑ. Привѧзѫѥтъ сѧ безъ сьчитатєлѧ къ 5-гвоздєвꙑимъ гѫслѧмъ MIDI, стрѫньнꙑимъ орѫдїѥмъ и USB-MIDI.<br/>&bull; <span class="badge-b">OPTION B ($15-$22)</span> <strong>Raspberry Pi Pico (тъкмо USB $12 или USB+DIN $18):</strong> Пріѥмлєтъ <strong>USB MIDI гѫсли</strong> прѧмо въ Pico чрѣзъ прѣходьникъ OTG (сьчитатєль нє трѣбѣ!). Аще трѣбѣ ѥстъ тъкмо USB MIDI, <strong>оптопарѫ 6N138 и гнѣздо DIN мощьно отъставити</strong>, съковавъ вьсє на ѥдиномь Pico, дъвою съпротивлѥнїю и дїодѣ!</div><div class="svg-wrap">'
            f'<div class="svg-wrap">{svg_img(svg_de9())}</div>'
            f'<div class="svg-wrap">{svg_img(svg_opt_a())}</div>'
            f'<div class="svg-wrap">{svg_img(svg_opt_b())}</div>'
        )
    return (
        '<div class="hdr"><h1>12-TONE TORUS SEGA GENESIS HARDWARE MIDI BUILD GUIDE</h1>'
        '<p>Low-Cost DIY Port 2 Adapter Blueprint • Color-Coded Wiring Schematics • Budget Shopping List ($12-$22 Total)</p></div>'
        '<div class="box"><strong>Which Build Should You Choose?</strong><br/>'
        '• <span class="badge-a">OPTION A ($12-$16)</span> <strong>5V Arduino Pro Micro (5-Pin DIN MIDI):</strong> Easiest 5V native build (zero voltage dividers). Plugs directly into any 5-pin MIDI keyboard, guitar synth pedal, or USB-MIDI interface with no computer needed.<br/>'
        '• <span class="badge-b">OPTION B ($15-$22)</span> <strong>Raspberry Pi Pico (USB-Only $12 OR USB+DIN Combo $18):</strong> Plug a <strong>USB MIDI keyboard or guitar</strong> directly into the Pico via an OTG adapter (no PC needed!). If you only use USB MIDI, <strong>skip the 6N138 optocoupler &amp; DIN jack completely</strong>—just wire the Pico, 2 resistors, and 1 diode!</div>'
        f'<div class="svg-wrap">{svg_img(svg_de9())}</div>'
        f'<div class="svg-wrap">{svg_img(svg_opt_a())}</div>'
        f'<div class="svg-wrap">{svg_img(svg_opt_b())}</div>'
    )


def build_page4(lang="ja"):
    pico_wires = [
        ("VBUS (Pin 40)", "Pin 5 (+5V)", "#DC2626", "1N5817 >|"),
        ("GP2  (Pin 4)",  "Pin 1 (D0)",  "#EA580C", "ORG"),
        ("GP3  (Pin 5)",  "Pin 2 (D1)",  "#CA8A04", "YEL"),
        ("GP4  (Pin 6)",  "Pin 3 (D2)",  "#16A34A", "GRN"),
        ("GP5  (Pin 7)",  "Pin 4 (D3)",  "#2563EB", "BLU"),
        ("GP6  (Pin 9)",  "Pin 6 (TL)",  "#9333EA", "PRP"),
        ("GP7  (Pin 10)", "Pin 7 (TH)",  "#0891B2", "1.8k/3.3k"),
        ("GND  (Pin 38)", "Pin 8 (GND)", "#1E293B", "BLK"),
        ("GP8  (Pin 11)", "Pin 9 (TR)",  "#DB2777", "PNK"),
    ]
    s_usb = make_full_schematic(
        "10A. MINIMAL USB-ONLY PI PICO ($12 BUILD — NO 6N138 OPTOCOUPLER OR DIN JACK NEEDED!)",
        "PI PICO (RP2040)", "genesis_midi_pico_usbhost_v2.ino", "#4ADE80",
        pico_wires, mode="usb_only",
        usb_note="USB Keyboard/Guitar + OTG Cable",
        warn_txt="Arduino IDE: Board = Raspberry Pi Pico | CPU Speed = 120 MHz | USB Stack = Adafruit TinyUSB Host (native)"
    )
    s_combo = make_full_schematic(
        "10B. FULL PI PICO COMBO (STANDALONE USB HOST + 5-PIN DIN MIDI IN MERGED TOGETHER)",
        "PI PICO (RP2040)", "genesis_midi_pico_combo_v3.ino", "#38BDF8",
        pico_wires, mode="combo3v3",
        usb_note="GP1 (Pin 2 RX0)|USB Keyboard/Guitar + OTG Cable",
        warn_txt="CRITICAL: Power 6N138 Pin 8 from Pico 3V3 (Pin 36) & use 1.8k/3.3k divider on GP7 (Pin 10)!"
    )
    if lang == "ru_ocs":
        return (
            '<div class="pb"></div><h2>10. Исходьнаѧ начьртанїѧ Raspberry Pi Pico (тъкмо USB и съвокоупьнъ USB + DIN)</h2><p style="margin:0 0 5px 0;">Избєри <strong>Начьртанїѥ 10A</strong> дѣлѧ прѧмаго привѧзанїѧ USB MIDI гѫслии (безъ оптопарꙑ 6N138), или <strong>Начьртанїѥ 10B</strong> дѣлѧ ѥдиноврѣмєньнаго пріѥма USB Host и 5-гвоздєваго DIN MIDI:</p><div class="svg-wrap">'
            f'<div class="svg-wrap">{svg_img(s_usb)}</div>'
            f'<div class="svg-wrap">{svg_img(s_combo)}</div>'
        )
    return (
        '<div class="pb"></div>'
        '<h2>10. Raspberry Pi Pico Full Visual Wiring Schematics (USB-Only &amp; Combo)</h2>'
        '<p style="margin:0 0 5px 0;">Choose <strong>Diagram 10A</strong> if you only use a USB MIDI keyboard/guitar (skipping the 6N138 optocoupler completely), or <strong>Diagram 10B</strong> to merge both USB Host and 5-Pin DIN MIDI simultaneously:</p>'
        f'<div class="svg-wrap">{svg_img(s_usb)}</div>'
        f'<div class="svg-wrap">{svg_img(s_combo)}</div>'
    )

def build_page5(lang="ja"):
    nano_wires = [
        ("5V Pin",     "Pin 5 (+5V)", "#DC2626", "RED"),
        ("Pin 2 (D0)", "Pin 1 (D0)",  "#EA580C", "ORG"),
        ("Pin 3 (D1)", "Pin 2 (D1)",  "#CA8A04", "YEL"),
        ("Pin 4 (D2)", "Pin 3 (D2)",  "#16A34A", "GRN"),
        ("Pin 5 (D3)", "Pin 4 (D3)",  "#2563EB", "BLU"),
        ("Pin 6 (TL)", "Pin 6 (TL)",  "#9333EA", "PRP"),
        ("Pin 7 (TH)", "Pin 7 (TH)",  "#0891B2", "CYN"),
        ("GND",        "Pin 8 (GND)", "#1E293B", "BLK"),
        ("Pin 8 (TR)", "Pin 9 (TR)",  "#DB2777", "PNK"),
    ]
    t2_wires = [
        ("5V Pin",     "Pin 5 (+5V)", "#DC2626", "RED"),
        ("Pin 0 (D0)", "Pin 1 (D0)",  "#EA580C", "ORG"),
        ("Pin 1 (D1)", "Pin 2 (D1)",  "#CA8A04", "YEL"),
        ("Pin 2 (D2)", "Pin 3 (D2)",  "#16A34A", "GRN"),
        ("Pin 3 (D3)", "Pin 4 (D3)",  "#2563EB", "BLU"),
        ("Pin 4 (TL)", "Pin 6 (TL)",  "#9333EA", "PRP"),
        ("Pin 5 (TH)", "Pin 7 (TH)",  "#0891B2", "CYN"),
        ("GND",        "Pin 8 (GND)", "#1E293B", "BLK"),
        ("Pin 6 (TR)", "Pin 9 (TR)",  "#DB2777", "PNK"),
    ]
    s_nano = make_full_schematic(
        "11A. ARDUINO NANO / UNO (5V NATIVE — KEEPS ORIGINAL PINS 2..8 LAYOUT)",
        "NANO / UNO (5V)", "genesis_midi_din_nano_v2.ino", "#38BDF8",
        nano_wires, mode="din5",
        usb_note="Pin 0 (RX)",
        warn_txt="WARNING: Unplug Pin 0 (RX) and RED Pin 5 (+5V) before connecting PC USB to upload firmware!"
    )
    s_t2 = make_full_schematic(
        "11B. PJRC TEENSY 2.0 (5V NATIVE — PC USB DEVICE MIDI + 5-PIN DIN MIDI IN)",
        "TEENSY 2.0 (5V)", "genesis_midi_teensy2_v2.ino", "#4ADE80",
        t2_wires, mode="combo5v",
        usb_note="Pin 7 (RX1)|PC / Pi USB MIDI Cable",
        warn_txt="Arduino IDE: Tools -> Board: Teensy 2.0 | USB Type: MIDI. Disconnect RED Pin 5 (+5V) when plugged into PC USB!"
    )
    if lang == "ru_ocs":
        return (
            '<div class="pb"></div><h2>11. Исходьнаѧ начьртанїѧ Arduino Nano / Uno и PJRC Teensy 2.0</h2><p style="margin:0 0 5px 0;">Обѣ дъскѣ дѣиствѫѥтє на <strong>родьнꙑихъ мѣрахъ 5V TTL</strong> (безъ дѣлитєль силꙑ) и творѧтє ѥдинотактноѥ въписанїѥ въ врата (<code>PORTD</code> на Nano/Uno и <code>PORTB</code> на Teensy 2.0):</p><div class="svg-wrap">'
            f'<div class="svg-wrap">{svg_img(s_nano)}</div>'
            f'<div class="svg-wrap">{svg_img(s_t2)}</div>'
        )
    return (
        '<div class="pb"></div>'
        '<h2>11. Arduino Nano / Uno &amp; PJRC Teensy 2.0 Full Wiring Schematics</h2>'
        '<p style="margin:0 0 5px 0;">Both boards run at <strong>5V native TTL</strong> (zero voltage dividers required) and use 1-cycle port writes (<code>PORTD</code> on Nano/Uno, <code>PORTB</code> on Teensy 2.0):</p>'
        f'<div class="svg-wrap">{svg_img(s_nano)}</div>'
        f'<div class="svg-wrap">{svg_img(s_t2)}</div>'
    )

def make_full_schematic(title, board_title, board_sub, board_col, wires, mode="din5", usb_note="", warn_txt="", legacy=False):
    w_svg = ""
    for idx, (b_lbl, de_lbl, col, tag) in enumerate(wires):
        y = 67 + idx * 16
        w_svg += (
            f'<text x="488" y="{y+3}" font-family="monospace" font-size="8" font-weight="bold" text-anchor="end" fill="#F8FAFC">{b_lbl}</text>'
            f'<circle cx="494" cy="{y}" r="3" fill="{col}"/>'
            f'<line x1="494" y1="{y}" x2="574" y2="{y}" stroke="{col}" stroke-width="2.1"/>'
            f'<rect x="512" y="{y-5.5}" width="44" height="10.5" rx="2" fill="#FFF" stroke="{col}" stroke-width="1"/>'
            f'<text x="534" y="{y+2.5}" font-family="monospace" font-size="6.8" font-weight="bold" text-anchor="middle" fill="{col}">{tag}</text>'
            f'<circle cx="574" cy="{y}" r="3" fill="{col}"/>'
            f'<text x="580" y="{y+3}" font-family="monospace" font-size="8" font-weight="bold" fill="#0F172A">{de_lbl}</text>'
        )

    left_svg = ""
    if mode in ("din5", "combo3v3", "combo5v"):
        v_str = "3.3V" if mode == "combo3v3" else "+5V"
        v_col = "#38BDF8" if mode == "combo3v3" else "#FCA5A5"
        rx_lbl = usb_note.split("|")[0] if "|" in usb_note else "RX Pin"
        left_svg += (
            '<circle cx="48" cy="96" r="27" fill="#FFF" stroke="#0F172A" stroke-width="2"/>'
            '<text x="48" y="57" font-family="DejaVu Sans, sans-serif" font-size="8.2" font-weight="bold" text-anchor="middle">5-PIN DIN IN</text>'
            '<text x="48" y="65" font-family="DejaVu Sans, sans-serif" font-size="6.8" text-anchor="middle" fill="#64748B">(Solder Side)</text>'
            '<circle cx="35" cy="86" r="3.5" fill="#2563EB"/><text x="27" y="84" font-size="8" font-weight="bold" fill="#2563EB">5</text>'
            '<circle cx="61" cy="86" r="3.5" fill="#EA580C"/><text x="69" y="84" font-size="8" font-weight="bold" fill="#EA580C">4</text>'
            '<circle cx="32" cy="103" r="2.5" fill="#94A3B8"/><circle cx="48" cy="111" r="2.5" fill="#94A3B8"/><circle cx="64" cy="103" r="2.5" fill="#94A3B8"/>'
            '<line x1="61" y1="86" x2="92" y2="86" stroke="#EA580C" stroke-width="1.8"/>'
            '<rect x="92" y="80" width="32" height="11" fill="#FEF3C7" stroke="#D97706"/><text x="108" y="88.5" font-size="7.4" font-weight="bold" text-anchor="middle">220Ω</text>'
            '<line x1="124" y1="86" x2="160" y2="86" stroke="#EA580C" stroke-width="1.8"/>'
            '<polyline points="35,86 84,86 84,114 160,114" fill="none" stroke="#2563EB" stroke-width="1.8"/>'
            '<line x1="142" y1="86" x2="142" y2="114" stroke="#DC2626" stroke-width="1.5"/>'
            '<text x="114" y="106" font-size="6.8" font-weight="bold" fill="#DC2626">1N4148</text>'
            '<rect x="160" y="66" width="80" height="76" rx="4" fill="#1E293B"/>'
            '<text x="200" y="106" font-size="9.5" font-weight="bold" text-anchor="middle" fill="#FFF">6N138</text>'
            '<text x="200" y="124" font-size="6.8" text-anchor="middle" fill="#94A3B8">Optocoupler</text>'
            '<text x="165" y="89" font-family="monospace" font-size="7.5" fill="#FDBA74">2:Anode</text>'
            '<text x="165" y="117" font-family="monospace" font-size="7.5" fill="#93C5FD">3:Cath</text>'
            f'<text x="235" y="84" font-family="monospace" font-size="7.5" text-anchor="end" fill="{v_col}">8:{v_str}</text>'
            '<text x="235" y="108" font-family="monospace" font-size="7.5" text-anchor="end" fill="#86EFAC">6:Out</text>'
            '<text x="235" y="132" font-family="monospace" font-size="7.5" text-anchor="end" fill="#CBD5E1">5:GND</text>'
            '<line x1="240" y1="81" x2="342" y2="81" stroke="#DC2626" stroke-width="1.8"/>'
            '<rect x="276" y="88" width="28" height="10.5" fill="#FEF3C7" stroke="#D97706"/><text x="290" y="96" font-size="7" font-weight="bold" text-anchor="middle">4.7kΩ</text>'
            '<line x1="290" y1="81" x2="290" y2="88" stroke="#DC2626" stroke-width="1.4"/><line x1="290" y1="98.5" x2="290" y2="105" stroke="#16A34A" stroke-width="1.4"/>'
            '<line x1="240" y1="105" x2="342" y2="105" stroke="#16A34A" stroke-width="1.8"/>'
            '<line x1="240" y1="129" x2="342" y2="129" stroke="#1E293B" stroke-width="1.8"/>'
            f'<text x="349" y="84" font-family="monospace" font-size="7.8" fill="{v_col}">{v_str} Power</text>'
            f'<text x="349" y="108" font-family="monospace" font-size="7.8" fill="#86EFAC">{rx_lbl}</text>'
            '<text x="349" y="132" font-family="monospace" font-size="7.8" fill="#CBD5E1">GND</text>'
        )
    if mode in ("usb_only", "combo3v3", "combo5v"):
        by = 152 if mode != "usb_only" else 76
        bh = 56 if mode != "usb_only" else 110
        u_txt = usb_note.split("|")[1] if "|" in usb_note else usb_note
        left_svg += (
            f'<rect x="18" y="{by}" width="222" height="{bh}" rx="5" fill="#ECFDF5" stroke="#10B981" stroke-width="1.5"/>'
            f'<text x="129" y="{by+16}" font-family="DejaVu Sans, sans-serif" font-size="8.5" font-weight="bold" text-anchor="middle" fill="#065F46">USB MIDI CONNECTION</text>'
            f'<text x="129" y="{by+30}" font-family="monospace" font-size="7.5" text-anchor="middle" fill="#0F172A">{u_txt}</text>'
            f'<line x1="240" y1="{by+26}" x2="342" y2="{by+26}" stroke="#10B981" stroke-width="2.4"/>'
            f'<text x="291" y="{by+21}" font-family="monospace" font-size="7.5" font-weight="bold" text-anchor="middle" fill="#065F46">USB CABLE</text>'
            f'<text x="349" y="{by+29}" font-family="monospace" font-size="7.8" fill="#34D399">USB Port</text>'
        )
        if mode == "usb_only":
            left_svg += f'<text x="129" y="{by+48}" font-family="DejaVu Sans, sans-serif" font-size="7.5" font-weight="bold" text-anchor="middle" fill="#047857">No 6N138 optocoupler needed!</text>'
            if "PICO" in board_title:
                left_svg += (
                    f'<text x="129" y="{by+64}" font-family="monospace" font-size="7.2" text-anchor="middle" fill="#0E7490">GP7 Divider: Pin7-[1.8k]-+-GP7</text>'
                    f'<text x="129" y="{by+76}" font-family="monospace" font-size="7.2" text-anchor="middle" fill="#0E7490">                       +-[3.3k]-GND</text>'
                    f'<text x="129" y="{by+92}" font-family="monospace" font-size="7.2" text-anchor="middle" fill="#B91C1C">VBUS Diode: Pin5-[1N5817 >|]-VBUS</text>'
                )
            else:
                left_svg += f'<text x="129" y="{by+68}" font-family="DejaVu Sans, sans-serif" font-size="7.3" text-anchor="middle" fill="#334155">Direct USB MIDI -> Pro Micro -> DE-9</text>'

    return (
        '<svg width="680" height="232" viewBox="0 0 680 232">'
        f'<rect x="2" y="2" width="676" height="228" rx="8" fill="{"#FFF1F2" if legacy else "#F8FAFC"}" stroke="{"#FDA4AF" if legacy else "#CBD5E1"}" stroke-width="1.5"/>'
        f'<text x="16" y="19" font-family="DejaVu Sans, sans-serif" font-size="10.4" font-weight="bold" fill="#0F172A">{title}</text>'
        f'{left_svg}'
        f'<rect x="342" y="32" width="152" height="180" rx="6" fill="#0F172A" stroke="{board_col}" stroke-width="2"/>'
        f'<text x="418" y="47" font-family="DejaVu Sans, sans-serif" font-size="9.2" font-weight="bold" text-anchor="middle" fill="{board_col}">{board_title}</text>'
        f'<text x="418" y="57" font-family="DejaVu Sans, sans-serif" font-size="7" text-anchor="middle" fill="#94A3B8">{board_sub}</text>'
        '<rect x="574" y="32" width="92" height="180" rx="6" fill="#FFF" stroke="#1E293B" stroke-width="2"/>'
        '<text x="620" y="47" font-family="DejaVu Sans, sans-serif" font-size="8.8" font-weight="bold" text-anchor="middle">GENESIS DE-9</text>'
        '<text x="620" y="57" font-family="DejaVu Sans, sans-serif" font-size="7" text-anchor="middle" fill="#64748B">(Port 2 Plug)</text>'
        f'{w_svg}'
        f'<text x="340" y="224" font-family="DejaVu Sans, sans-serif" font-size="7.5" font-weight="bold" text-anchor="middle" fill="#DC2626">{warn_txt}</text>'
        '</svg>'
    )


def svg_smart_hub():
    g1_wires = [
        (58,  "VCC (+5V)",   "G1 Pin 5 (+5V)", "#DC2626", "RED"),
        (75,  "A3 (D0/TX)",  "G1 Pin 1 (D0)",  "#EA580C", "ORG"),
        (92,  "A2 (D1)",     "G1 Pin 2 (D1)",  "#CA8A04", "YEL"),
        (109, "A1 (D2)",     "G1 Pin 3 (D2)",  "#16A34A", "GRN"),
        (126, "A0 (D3)",     "G1 Pin 4 (D3)",  "#2563EB", "BLU"),
        (143, "Pin 6 (TL)",  "G1 Pin 6 (TL)",  "#9333EA", "PRP"),
        (160, "Pin 7 (TH)",  "G1 Pin 7 (TH)",  "#0891B2", "CYN"),
        (177, "GND",         "G1 Pin 8 (GND)", "#1E293B", "BLK"),
        (194, "Pin 8 (TR)",  "G1 Pin 9 (TR)",  "#DB2777", "PNK"),
    ]
    w_svg = "".join(
        f'<text x="352" y="{y+3}" font-family="monospace" font-size="7.8" font-weight="bold" text-anchor="end" fill="#F8FAFC">{pm}</text>'
        f'<circle cx="358" cy="{y}" r="2.8" fill="{c}"/><line x1="358" y1="{y}" x2="434" y2="{y}" stroke="{c}" stroke-width="2"/>'
        f'<rect x="383" y="{y-5}" width="26" height="10" rx="2" fill="#FFF" stroke="{c}" stroke-width="0.9"/>'
        f'<text x="396" y="{y+2.5}" font-family="monospace" font-size="6.5" font-weight="bold" text-anchor="middle" fill="{c}">{cn}</text>'
        f'<circle cx="434" cy="{y}" r="2.8" fill="{c}"/><text x="440" y="{y+3}" font-family="monospace" font-size="7.8" font-weight="bold" fill="#0F172A">{de}</text>'
        for y, pm, de, c, cn in g1_wires
    )
    return (
        '<svg width="680" height="232" viewBox="0 0 680 232">'
        f'<rect x="2" y="2" width="676" height="228" rx="8" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.5"/>'
        '<text x="16" y="19" font-family="DejaVu Sans, sans-serif" font-size="10.4" font-weight="bold" fill="#0F172A">12B. DUAL-GENESIS SMART MIDI + 11-VOICE LINK HUB (genesis_midi_hub_promicro_din_v1.ino)</text>'
        '<circle cx="44" cy="96" r="24" fill="#FFF" stroke="#0F172A" stroke-width="1.8"/>'
        '<text x="44" y="62" font-size="8" font-weight="bold" text-anchor="middle">5-PIN DIN IN</text>'
        '<circle cx="33" cy="88" r="3.2" fill="#2563EB"/><text x="25" y="86" font-size="7.5" font-weight="bold" fill="#2563EB">5</text>'
        '<circle cx="55" cy="88" r="3.2" fill="#EA580C"/><text x="63" y="86" font-size="7.5" font-weight="bold" fill="#EA580C">4</text>'
        '<line x1="55" y1="88" x2="78" y2="88" stroke="#EA580C" stroke-width="1.6"/>'
        '<rect x="78" y="83" width="26" height="10" fill="#FEF3C7" stroke="#D97706"/><text x="91" y="90.5" font-size="6.8" font-weight="bold" text-anchor="middle">220Ω</text>'
        '<line x1="104" y1="88" x2="128" y2="88" stroke="#EA580C" stroke-width="1.6"/>'
        '<polyline points="33,88 72,88 72,112 128,112" fill="none" stroke="#2563EB" stroke-width="1.6"/>'
        '<rect x="128" y="68" width="64" height="68" rx="4" fill="#1E293B"/>'
        '<text x="160" y="104" font-size="9" font-weight="bold" text-anchor="middle" fill="#FFF">6N138</text>'
        '<line x1="192" y1="82" x2="226" y2="82" stroke="#DC2626" stroke-width="1.6"/>'
        '<rect x="197" y="88" width="22" height="9" fill="#FEF3C7" stroke="#D97706"/><text x="208" y="95" font-size="6.2" font-weight="bold" text-anchor="middle">4.7k</text>'
        '<line x1="208" y1="82" x2="208" y2="88" stroke="#DC2626" stroke-width="1.2"/><line x1="208" y1="97" x2="208" y2="104" stroke="#16A34A" stroke-width="1.2"/>'
        '<line x1="192" y1="104" x2="226" y2="104" stroke="#16A34A" stroke-width="1.6"/>'
        '<line x1="192" y1="126" x2="226" y2="126" stroke="#1E293B" stroke-width="1.6"/>'
        '<text x="120" y="158" font-size="7.4" font-weight="bold" text-anchor="middle" fill="#0369A1">Feeds MIDI to Genesis 1</text>'
        '<text x="120" y="170" font-size="7.4" font-weight="bold" text-anchor="middle" fill="#0369A1">&amp; relays Voices 6-11 to</text>'
        '<text x="120" y="182" font-size="7.4" font-weight="bold" text-anchor="middle" fill="#0369A1">Genesis 2 at 4800 baud!</text>'
        '<rect x="226" y="32" width="132" height="178" rx="6" fill="#0F172A" stroke="#0284C7" stroke-width="2"/>'
        '<text x="292" y="46" font-size="8.8" font-weight="bold" text-anchor="middle" fill="#38BDF8">5V PRO MICRO HUB</text>'
        '<text x="232" y="84" font-family="monospace" font-size="7.5" fill="#FCA5A5">VCC (+5V)</text>'
        '<text x="232" y="106" font-family="monospace" font-size="7.5" fill="#86EFAC">Pin 0 (RX1)</text>'
        '<text x="232" y="128" font-family="monospace" font-size="7.5" fill="#CBD5E1">GND</text>'
        '<text x="232" y="166" font-family="monospace" font-size="7.5" fill="#FDE047">Pin 14 (G2 RDY)</text>'
        '<text x="232" y="184" font-family="monospace" font-size="7.5" fill="#FDBA74">Pin 15 (G2 RX)</text>'
        '<text x="232" y="200" font-family="monospace" font-size="7.5" fill="#CBD5E1">GND    (G2 GND)</text>'
        '<rect x="434" y="32" width="96" height="178" rx="6" fill="#FFF" stroke="#0284C7" stroke-width="1.8"/>'
        '<text x="482" y="46" font-size="8.2" font-weight="bold" text-anchor="middle" fill="#0369A1">GENESIS 1 (MSTR)</text>'
        f'{w_svg}'
        '<rect x="542" y="32" width="124" height="178" rx="6" fill="#FFF" stroke="#DB2777" stroke-width="1.8"/>'
        '<text x="604" y="46" font-size="8.2" font-weight="bold" text-anchor="middle" fill="#BE185D">GENESIS 2 (SLAVE)</text>'
        '<text x="604" y="58" font-size="7" text-anchor="middle" fill="#64748B">(Port 2 DE-9 Plug)</text>'
        '<text x="550" y="82" font-family="monospace" font-size="7.6" font-weight="bold" fill="#CA8A04">Pin 1 (RDY) &lt;- Pin 14</text>'
        '<text x="550" y="99" font-family="monospace" font-size="7.6" font-weight="bold" fill="#EA580C">Pin 2 (RX)  &lt;- Pin 15</text>'
        '<text x="550" y="116" font-family="monospace" font-size="7.6" font-weight="bold" fill="#1E293B">Pin 8 (GND) -- GND</text>'
        '<text x="550" y="136" font-family="monospace" font-size="7.4" font-weight="bold" fill="#DC2626">Pin 5 (+5V): DO NOT</text>'
        '<text x="550" y="147" font-family="monospace" font-size="7.4" font-weight="bold" fill="#DC2626">CONNECT TO G2!</text>'
        '<text x="550" y="168" font-size="7.2" fill="#334155">G1 Page 3: MASTER (TX)</text>'
        '<text x="550" y="180" font-size="7.2" fill="#334155">G2 Page 3: SLAVE (RX)</text>'
        '<text x="550" y="192" font-size="7.2" fill="#334155">G1 Port 1: Team Player</text>'
        '<text x="340" y="224" font-family="DejaVu Sans, sans-serif" font-size="7.5" font-weight="bold" text-anchor="middle" fill="#DC2626">Connects 2x Controllers (Port 1 Team Player) + MIDI IN + Dual-Genesis 11-Voice Link simultaneously!</text>'
        '</svg>'
    )

def build_page6(lang="ja"):
    t4_wires = [
        ("VIN (5V)",    "Pin 5 (+5V)", "#DC2626", "RED"),
        ("Pin 19 (D0)", "Pin 1 (D0)",  "#EA580C", "ORG"),
        ("Pin 18 (D1)", "Pin 2 (D1)",  "#CA8A04", "YEL"),
        ("Pin 14 (D2)", "Pin 3 (D2)",  "#16A34A", "GRN"),
        ("Pin 15 (D3)", "Pin 4 (D3)",  "#2563EB", "BLU"),
        ("Pin 4  (TL)", "Pin 6 (TL)",  "#9333EA", "PRP"),
        ("Pin 5  (TH)", "Pin 7 (TH)",  "#0891B2", "1.8k/3.3k"),
        ("GND",         "Pin 8 (GND)", "#1E293B", "BLK"),
        ("Pin 6  (TR)", "Pin 9 (TR)",  "#DB2777", "PNK"),
    ]
    s_t4 = make_full_schematic(
        "12A. PJRC TEENSY 4.0 / 4.1 COMBO (3.3V SAFE — USB HOST HEADER + 5-PIN DIN MIDI IN)",
        "TEENSY 4.0 / 4.1", "genesis_midi_teensy4_combo_v3.ino", "#FBBF24",
        t4_wires, mode="combo3v3",
        usb_note="Pin 0 (RX1)|5-Pin USB Host Header",
        warn_txt="CRITICAL: Teensy 4.x is strictly 3.3V! Power 6N138 from 3.3V pin & use 1.8k/3.3k divider on Pin 5 (TH)!"
    )
    if lang == "ru_ocs":
        return (
            '<div class="pb"></div><h2>12. Начьртанїѧ Teensy 4.0 / 4.1 Combo и мѫдраго съвѧзатєлѧ дъвою Genesis</h2><p style="margin:0 0 5px 0;"><strong>Начьртанїѥ 12A</strong> ꙗвлѧѥтъ 600-мєгагєрцовѫѩ коузьнѭ Teensy 4.0/4.1 USB Host + 5-Pin DIN Combo; <strong>Начьртанїѥ 12B</strong> оуказѫѥтъ ѥдинокрїстальнъ ѫзєлъ дѣлѧ съпрѧжєнїѧ дъвою орѫдїи Genesis:</p><div class="svg-wrap">'
            f'<div class="svg-wrap">{svg_img(s_t4)}</div>'
            f'<div class="svg-wrap">{svg_img(svg_smart_hub())}</div>'
        )
    return (
        '<div class="pb"></div>'
        '<h2>12. Teensy 4.0 / 4.1 Combo &amp; Dual-Genesis Smart Hub Schematics</h2>'
        '<p style="margin:0 0 5px 0;"><strong>Diagram 12A</strong> covers the 600 MHz Teensy 4.0/4.1 USB Host + 5-Pin DIN Combo build, and <strong>Diagram 12B</strong> shows the single-chip Dual-Genesis Smart Hub:</p>'
        f'<div class="svg-wrap">{svg_img(s_t4)}</div>'
        f'<div class="svg-wrap">{svg_img(svg_smart_hub())}</div>'
    )


def build_page7(lang="ja"):
    pm_wires = [
        ("Pin 5: NC!",   "Pin 5 (NO CONN)", "#94A3B8", "DO NOT WIRE"),
        ("A3  (D0)",     "Pin 1 (D0)",      "#EA580C", "ORG"),
        ("A2  (D1)",     "Pin 2 (D1)",      "#CA8A04", "YEL"),
        ("A1  (D2)",     "Pin 3 (D2)",      "#16A34A", "GRN"),
        ("A0  (D3)",     "Pin 4 (D3)",      "#2563EB", "BLU"),
        ("Pin 6 (TL)",   "Pin 6 (TL)",      "#9333EA", "PRP"),
        ("Pin 7 (TH)",   "Pin 7 (TH)",      "#0891B2", "CYN"),
        ("GND",          "Pin 8 (GND)",     "#1E293B", "BLK"),
        ("Pin 8 (TR)",   "Pin 9 (TR)",      "#DB2777", "PNK"),
    ]
    leo_wires = [
        ("5V Pin*",      "Pin 5 (+5V)*",    "#DC2626", "RED (DIN*)"),
        ("Pin 8  (D0)",  "Pin 1 (D0)",      "#EA580C", "ORG"),
        ("Pin 9  (D1)",  "Pin 2 (D1)",      "#CA8A04", "YEL"),
        ("Pin 10 (D2)",  "Pin 3 (D2)",      "#16A34A", "GRN"),
        ("Pin 11 (D3)",  "Pin 4 (D3)",      "#2563EB", "BLU"),
        ("Pin 6  (TL)",  "Pin 6 (TL)",      "#9333EA", "PRP"),
        ("Pin 7  (TH)",  "Pin 7 (TH)",      "#0891B2", "CYN"),
        ("GND",          "Pin 8 (GND)",     "#1E293B", "BLK"),
        ("Pin 12 (TR)",  "Pin 9 (TR)",      "#DB2777", "PNK"),
    ]
    s_pm_usb = make_full_schematic(
        "13A. 5V PRO MICRO — PC / PI USB DEVICE MIDI (genesis_midi_usb_promicro_v2.ino — NO DIN PARTS)",
        "5V PRO MICRO", "genesis_midi_usb_promicro_v2.ino", "#38BDF8",
        pm_wires, mode="usb_only",
        usb_note="PC / Mac / Pi USB MIDI Cable",
        warn_txt="LEAVE PIN 5 (+5V) DISCONNECTED! The PC/Pi USB cable powers the Pro Micro; only connect Pin 8 (GND)."
    )
    s_leo = make_full_schematic(
        "13B. FULL-SIZE ARDUINO LEONARDO (genesis_midi_din_bridge_v2.ino & genesis_midi_usb_bridge_v2.ino)",
        "LEONARDO (5V)", "Pins 8..11 + 12 (PORTB/D)", "#4ADE80",
        leo_wires, mode="combo5v",
        usb_note="Pin 0 (RX1)|PC / Pi USB MIDI Cable",
        warn_txt="*For DIN-only (no USB), wire DE-9 Pin 5 (+5V) -> 5V. For USB MIDI, leave DE-9 Pin 5 disconnected!"
    )
    if lang == "ru_ocs":
        return (
            '<div class="pb"></div><h2>13. Начьртанїѧ Pro Micro USB-Device и вєликꙑѩ Arduino Leonardo</h2><p style="margin:0 0 5px 0;"><strong>Начьртанїѥ 13A</strong> оупотрѣблѧѥтъ малѫѩ дъскѫ Pro Micro ꙗко врата USB MIDI дѣлѧ ПК/Pi (оптопара нє трѣбѣ); <strong>Начьртанїѥ 13B</strong> дѣиствѫѥтъ гвоздїи вєликꙑѩ дъскꙑ Leonardo (<code>Pins 8..12</code>):</p><div class="svg-wrap">'
            f'<div class="svg-wrap">{svg_img(s_pm_usb)}</div>'
            f'<div class="svg-wrap">{svg_img(s_leo)}</div>'
        )
    return (
        '<div class="pb"></div>'
        '<h2>13. Pro Micro USB-Device &amp; Full-Size Arduino Leonardo Schematics</h2>'
        '<p style="margin:0 0 5px 0;"><strong>Diagram 13A</strong> uses a compact Pro Micro as a PC/Pi USB MIDI interface (zero optocoupler parts), while <strong>Diagram 13B</strong> uses the full-size Leonardo headers (<code>Pins 8..12</code>):</p>'
        f'<div class="svg-wrap">{svg_img(s_pm_usb)}</div>'
        f'<div class="svg-wrap">{svg_img(s_leo)}</div>'
    )

def build_page8(lang="ja"):
    pico_dev_wires = [
        ("VBUS (Pin 40)*", "Pin 5 (+5V)*", "#DC2626", "1N5817*"),
        ("GP2  (Pin 4)",   "Pin 1 (D0)",   "#EA580C", "ORG"),
        ("GP3  (Pin 5)",   "Pin 2 (D1)",   "#CA8A04", "YEL"),
        ("GP4  (Pin 6)",   "Pin 3 (D2)",   "#16A34A", "GRN"),
        ("GP5  (Pin 7)",   "Pin 4 (D3)",   "#2563EB", "BLU"),
        ("GP6  (Pin 9)",   "Pin 6 (TL)",   "#9333EA", "PRP"),
        ("GP7  (Pin 10)",  "Pin 7 (TH)",   "#0891B2", "1.8k/3.3k"),
        ("GND  (Pin 38)",  "Pin 8 (GND)",  "#1E293B", "BLK"),
        ("GP8  (Pin 11)",  "Pin 9 (TR)",   "#DB2777", "PNK"),
    ]
    t4_usb_wires = [
        ("VIN (5V)",    "Pin 5 (+5V)", "#DC2626", "RED"),
        ("Pin 19 (D0)", "Pin 1 (D0)",  "#EA580C", "ORG"),
        ("Pin 18 (D1)", "Pin 2 (D1)",  "#CA8A04", "YEL"),
        ("Pin 14 (D2)", "Pin 3 (D2)",  "#16A34A", "GRN"),
        ("Pin 15 (D3)", "Pin 4 (D3)",  "#2563EB", "BLU"),
        ("Pin 4  (TL)", "Pin 6 (TL)",  "#9333EA", "PRP"),
        ("Pin 5  (TH)", "Pin 7 (TH)",  "#0891B2", "1.8k/3.3k"),
        ("GND",         "Pin 8 (GND)", "#1E293B", "BLK"),
        ("Pin 6  (TR)", "Pin 9 (TR)",  "#DB2777", "PNK"),
    ]
    s_pico_dev = make_full_schematic(
        "14A. PI PICO — PC USB DEVICE MIDI + 5-PIN DIN IN (genesis_midi_pico_v2.ino — TinyUSB Device)",
        "PI PICO (3.3V)", "genesis_midi_pico_v2.ino", "#38BDF8",
        pico_dev_wires, mode="combo3v3",
        usb_note="GP1 (Pin 2 RX0)|PC / Mac / Pi USB Cable",
        warn_txt="*Disconnect Pin 5 (+5V) when plugged into PC USB! Power 6N138 from Pico 3V3 & use 1.8k/3.3k on GP7."
    )
    s_t4_usb = make_full_schematic(
        "14B. TEENSY 4.0 / 4.1 — MINIMAL USB-HOST-ONLY (genesis_midi_teensy4_usbhost_v2.ino — NO DIN PARTS)",
        "TEENSY 4.0 / 4.1", "genesis_midi_teensy4_usbhost_v2.ino", "#FBBF24",
        t4_usb_wires, mode="usb_only",
        usb_note="5-Pin USB Host Header + OTG",
        warn_txt="No 6N138 needed! Still MUST use 1.8k/3.3k voltage divider on Pin 5 (TH) from 5V Genesis!"
    )
    if lang == "ru_ocs":
        return (
            '<div class="pb"></div><h2>14. Начьртанїѧ Pi Pico USB-Device/DIN и Teensy 4.x тъкмо USB-Host</h2><p style="margin:0 0 5px 0;"><strong>Начьртанїѥ 14A</strong> прѣвращаѥтъ Pi Pico въ врата USB MIDI + DIN IN дѣлѧ ПК/Pi; <strong>Начьртанїѥ 14B</strong> ꙗвлѧѥтъ прьстѣишѫѩ коузьнѭ Teensy 4.x тъкмо дѣлѧ USB-Host:</p><div class="svg-wrap">'
            f'<div class="svg-wrap">{svg_img(s_pico_dev)}</div>'
            f'<div class="svg-wrap">{svg_img(s_t4_usb)}</div>'
        )
    return (
        '<div class="pb"></div>'
        '<h2>14. Pi Pico USB-Device/DIN &amp; Teensy 4.x USB-Host-Only Schematics</h2>'
        '<p style="margin:0 0 5px 0;"><strong>Diagram 14A</strong> runs the Pi Pico as a PC/Pi USB MIDI interface + DIN IN, while <strong>Diagram 14B</strong> is the minimal USB-Host-Only Teensy 4.x build:</p>'
        f'<div class="svg-wrap">{svg_img(s_pico_dev)}</div>'
        f'<div class="svg-wrap">{svg_img(s_t4_usb)}</div>'
    )


def build_page9(lang="ja"):
    leg_wires = [
        ("5V / VIN*",  "Pin 5 (+5V)*", "#DC2626", "RED*"),
        ("Pin 2 (D0)", "Pin 1 (D0)",   "#EA580C", "ORG"),
        ("Pin 3 (D1)", "Pin 2 (D1)",   "#CA8A04", "YEL"),
        ("Pin 4 (D2)", "Pin 3 (D2)",   "#16A34A", "GRN"),
        ("Pin 5 (D3)", "Pin 4 (D3)",   "#2563EB", "BLU"),
        ("Pin 6 (TL)", "Pin 6 (TL)",   "#9333EA", "PRP"),
        ("Pin 7 (TH)", "Pin 7 (TH)",   "#0891B2", "CYN"),
        ("GND",        "Pin 8 (GND)",  "#1E293B", "BLK"),
        ("Pin 8 (TR)", "Pin 9 (TR)",   "#DB2777", "PNK"),
    ]
    s_leg_din = make_full_schematic(
        "15A. LEGACY v0/v1: 5-PIN DIN BRIDGE (genesis_din_midi_bridge.ino — SUPERSEDED BY v2)",
        "LEGACY v0/v1", "genesis_din_midi_bridge.ino", "#F87171",
        leg_wires, mode="din5",
        usb_note="Pin 0 (RX1)",
        warn_txt="LEGACY REFERENCE ONLY: Uses slow digitalWrite() calls—prefer Page 1 (Pro Micro v2) or Page 5 (Nano v2)!",
        legacy=True
    )
    s_leg_usb = make_full_schematic(
        "15B. LEGACY v0/v1: USB MIDI BRIDGE (genesis_midi_bridge.ino — SUPERSEDED BY v2)",
        "LEGACY v0/v1", "genesis_midi_bridge.ino", "#F87171",
        leg_wires, mode="usb_only",
        usb_note="PC / Mac USB MIDI Cable",
        warn_txt="LEGACY REFERENCE ONLY: Prefer Page 7 Diagram 13A (genesis_midi_usb_promicro_v2.ino) for 1-cycle port writes!",
        legacy=True
    )
    if lang == "ru_ocs":
        return (
            '<div class="pb"></div><h2>15. Приложєнїѥ: дрєвьнѧѩ испытаньнаѧ начьртанїѧ v0 / v1 (тъкмо въ памѧть)</h2><div class="warn-box"><strong>По чєсомоу заклѧтїѧ v2 / v3 мъного лоучьша сѫтъ дрєвьнихъ v0 / v1:</strong><br/>Прьвїи образьци (<code>genesis_din_midi_bridge.ino</code> или <code>genesis_midi_bridge.ino</code>) дрьжаахѫ тъижє уставъ ПЗУ Sega Genesis 68000 (<strong>прѣмѣнѧти ПЗУ нє трѣбѣ</strong>), нъ обновлѧахѫ гвоздїи <code>2, 3, 4, 5</code> ѥдинъ по ѥдиномоу чрѣзъ <code>digitalWrite()</code>, тратѧщє ~20 &mu;s. Понєжє Genesis чьтєтъ мьньшїи полѫбайтъ по тъкмо <strong>~1.5 &mu;s</strong> по паденїи <code>TH</code>, дрєвьнѧѩ начьртанїѧ v0/v1 могѫтъ гоубити гласи на истїньнѣмь орѫдїи. Вълагаи заклѧтїѧ <strong>v2 или v3</strong> отъ страницъ 1–8 съ <strong>ѥдинотактнꙑимь (62.5 нс)</strong> въписанїѥмь въ врата.</div><div class="svg-wrap">'
            f'<div class="svg-wrap">{svg_img(s_leg_din)}</div>'
            f'<div class="svg-wrap">{svg_img(s_leg_usb)}</div>'
        )
    return (
        '<div class="pb"></div>'
        '<h2>15. Appendix: Original v0 / v1 Prototype Schematics (Legacy Reference Only)</h2>'
        '<div class="warn-box">'
        '<strong>Why v2 / v3 Firmware Is Strongly Preferred Over These Original v0 / v1 Sketches:</strong><br/>'
        'If you come across the original prototype files (<code>genesis_din_midi_bridge.ino</code> or <code>genesis_midi_bridge.ino</code>), they use the exact same Sega Genesis 68000 ROM protocol (<strong>no ROM changes needed</strong>), '
        'but they update <code>Pins 2, 3, 4, 5</code> one bit at a time via <code>digitalWrite()</code> (~20 &mu;s total). Because the Genesis reads the low nibble only <strong>~1.5 &mu;s</strong> after pulling <code>TH</code> low, '
        'those v0/v1 sketches can drop notes on real hardware. Always flash the <strong>v2 or v3</strong> sketches on Pages 1–8 for <strong>1-cycle (62.5 ns)</strong> simultaneous port writes.'
        '</div>'
        f'<div class="svg-wrap">{svg_img(s_leg_din)}</div>'
        f'<div class="svg-wrap">{svg_img(s_leg_usb)}</div>'
    )


def svg_howto_assembly():
    return (
        '<svg width="680" height="335" viewBox="0 0 680 420">'
        '<rect x="2" y="2" width="676" height="416" rx="8" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.5"/>'
        '<text x="16" y="21" font-family="DejaVu Sans, sans-serif" font-size="11" font-weight="bold" fill="#0F172A">16. BEGINNER VISUAL HOW-TO: COMPONENT POLARITY, BREADBOARD &amp; CABLE PREP</text>'

        # Box A: 6N138 Pin 1 Notch & Diode Stripes
        '<rect x="14" y="32" width="320" height="175" rx="6" fill="#FFFFFF" stroke="#94A3B8" stroke-width="1.5"/>'
        '<text x="24" y="48" font-family="DejaVu Sans, sans-serif" font-size="9.5" font-weight="bold" fill="#0F172A">A. Chip Notch &amp; Diode Stripe Orientation</text>'
        '<rect x="64" y="64" width="72" height="96" rx="4" fill="#1E293B" stroke="#0F172A" stroke-width="2"/>'
        '<path d="M 90 64 A 10 10 0 0 0 110 64" fill="#F8FAFC"/>'
        '<circle cx="75" cy="76" r="3.5" fill="#38BDF8"/>'
        '<text x="100" y="114" font-size="9.5" font-weight="bold" text-anchor="middle" fill="#FFF">6N138</text>'
        '<text x="100" y="125" font-size="7" text-anchor="middle" fill="#94A3B8">(Top View)</text>'
        '<text x="58" y="79" font-family="monospace" font-size="8" font-weight="bold" text-anchor="end">1 (NC)</text>'
        '<text x="58" y="99" font-family="monospace" font-size="8" font-weight="bold" text-anchor="end" fill="#EA580C">2 (Anode)</text>'
        '<text x="58" y="119" font-family="monospace" font-size="8" font-weight="bold" text-anchor="end" fill="#2563EB">3 (Cath)</text>'
        '<text x="58" y="139" font-family="monospace" font-size="8" font-weight="bold" text-anchor="end">4 (NC)</text>'
        '<text x="142" y="79" font-family="monospace" font-size="8" font-weight="bold" fill="#DC2626">8 (+5V/3V3)</text>'
        '<text x="142" y="99" font-family="monospace" font-size="8" font-weight="bold">7 (NC)</text>'
        '<text x="142" y="119" font-family="monospace" font-size="8" font-weight="bold" fill="#16A34A">6 (MIDI Out)</text>'
        '<text x="142" y="139" font-family="monospace" font-size="8" font-weight="bold" fill="#1E293B">5 (GND)</text>'
        '<text x="24" y="176" font-size="7.5" fill="#334155">Match U-notch on chip to U-notch on 8-pin socket!</text>'
        '<text x="24" y="191" font-family="monospace" font-size="7.6" font-weight="bold" fill="#DC2626">Diodes: [ |=== ] Stripe = Cathode (Pin 2 / VBUS)</text>'

        # Box B: Solderless Breadboard Layout
        '<rect x="346" y="32" width="320" height="175" rx="6" fill="#FFFFFF" stroke="#94A3B8" stroke-width="1.5"/>'
        '<text x="356" y="48" font-family="DejaVu Sans, sans-serif" font-size="9.5" font-weight="bold" fill="#0F172A">B. Breadboard / Perfboard Straddle Layout</text>'
        '<rect x="362" y="58" width="288" height="106" rx="4" fill="#FEFCE8" stroke="#CA8A04"/>'
        '<rect x="362" y="106" width="288" height="10" fill="#E2E8F0"/>'
        '<text x="506" y="113.5" font-size="6.8" font-weight="bold" text-anchor="middle" fill="#475569">CENTER TRENCH (STRADDLE 6N138 ACROSS HERE)</text>'
        '<rect x="462" y="84" width="88" height="54" rx="3" fill="#1E293B"/>'
        '<text x="506" y="114" font-size="8.5" font-weight="bold" text-anchor="middle" fill="#FFF">6N138 SOCKET</text>'
        '<text x="372" y="74" font-family="monospace" font-size="7.4" fill="#DC2626">Top Rail (+): +5V (or 3V3 on Pico/Teensy 4)</text>'
        '<text x="372" y="156" font-family="monospace" font-size="7.4" fill="#1E293B">Bot Rail (-): Common GND (Genesis Pin 8)</text>'
        '<text x="356" y="178" font-size="7.5" fill="#334155">1. Push 8-pin socket across center trench.</text>'
        '<text x="356" y="191" font-size="7.5" fill="#334155">2. Jump Pin 8 to (+) rail &amp; Pin 5 to (-) rail.</text>'

        # Box C: Step-by-Step Genesis Extension Cable Prep
        '<rect x="14" y="218" width="652" height="188" rx="6" fill="#FFFFFF" stroke="#0284C7" stroke-width="1.5"/>'
        '<text x="24" y="235" font-family="DejaVu Sans, sans-serif" font-size="9.8" font-weight="bold" fill="#0369A1">C. STEP-BY-STEP SEGA GENESIS EXTENSION CABLE PREP &amp; MULTIMETER BEEP TEST</text>'

        '<rect x="26" y="246" width="196" height="146" rx="5" fill="#F8FAFC" stroke="#CBD5E1"/>'
        '<text x="124" y="262" font-size="8.8" font-weight="bold" text-anchor="middle" fill="#0F172A">STEP 1: Cut &amp; Strip Jacket</text>'
        '<rect x="42" y="276" width="70" height="22" rx="3" fill="#1E293B"/>'
        '<text x="77" y="290" font-size="7.5" font-weight="bold" text-anchor="middle" fill="#FFF">Outer Jacket</text>'
        '<line x1="112" y1="280" x2="188" y2="274" stroke="#EA580C" stroke-width="2"/>'
        '<line x1="112" y1="285" x2="188" y2="283" stroke="#16A34A" stroke-width="2"/>'
        '<line x1="112" y1="290" x2="188" y2="292" stroke="#2563EB" stroke-width="2"/>'
        '<line x1="112" y1="295" x2="188" y2="301" stroke="#DC2626" stroke-width="2"/>'
        '<text x="124" y="320" font-size="7.6" text-anchor="middle" fill="#334155">Keep the FEMALE end (plugs into</text>'
        '<text x="124" y="332" font-size="7.6" text-anchor="middle" fill="#334155">Genesis). Cut off male end, strip</text>'
        '<text x="124" y="344" font-size="7.6" text-anchor="middle" fill="#334155">1.5" of outer black jacket, and</text>'
        '<text x="124" y="356" font-size="7.6" text-anchor="middle" fill="#334155">strip 1/4" insulation off all 9</text>'
        '<text x="124" y="368" font-size="7.6" text-anchor="middle" fill="#334155">inner wires. Tin tips with solder.</text>'

        '<rect x="242" y="246" width="196" height="146" rx="5" fill="#F8FAFC" stroke="#CBD5E1"/>'
        '<text x="340" y="262" font-size="8.8" font-weight="bold" text-anchor="middle" fill="#0F172A">STEP 2: Continuity Beep Test</text>'
        '<rect x="295" y="272" width="90" height="36" rx="4" fill="#FEF08A" stroke="#CA8A04" stroke-width="1.5"/>'
        '<text x="340" y="288" font-size="8" font-weight="bold" text-anchor="middle" fill="#854D0E">MULTIMETER</text>'
        '<text x="340" y="300" font-family="monospace" font-size="7.2" text-anchor="middle" fill="#854D0E">MODE: ))) BEEP</text>'
        '<text x="340" y="324" font-size="7.6" text-anchor="middle" fill="#334155">1. Touch Red probe to DE-9 hole #1</text>'
        '<text x="340" y="336" font-size="7.6" text-anchor="middle" fill="#334155">   (use a paperclip if probe is thick).</text>'
        '<text x="340" y="348" font-size="7.6" text-anchor="middle" fill="#334155">2. Touch Black probe to stripped wires</text>'
        '<text x="340" y="360" font-size="7.6" text-anchor="middle" fill="#334155">   until meter beeps. Write down color!</text>'
        '<text x="340" y="372" font-size="7.6" font-weight="bold" text-anchor="middle" fill="#0369A1">3. Repeat for all 9 holes (Pins 1-9).</text>'

        '<rect x="458" y="246" width="196" height="146" rx="5" fill="#F8FAFC" stroke="#CBD5E1"/>'
        '<text x="556" y="262" font-size="8.8" font-weight="bold" text-anchor="middle" fill="#0F172A">STEP 3: Strain Relief &amp; Test</text>'
        '<text x="556" y="284" font-size="7.6" text-anchor="middle" fill="#334155">1. Slide heat-shrink tubing over each</text>'
        '<text x="556" y="296" font-size="7.6" text-anchor="middle" fill="#334155">   wire BEFORE soldering to board.</text>'
        '<text x="556" y="312" font-size="7.6" text-anchor="middle" fill="#334155">2. Zip-tie cable to perfboard hole</text>'
        '<text x="556" y="324" font-size="7.6" text-anchor="middle" fill="#334155">   so tugging never rips pads off.</text>'
        '<text x="556" y="340" font-size="7.6" text-anchor="middle" fill="#334155">3. Verify Pin 5 (+5V) &amp; Pin 8 (GND)</text>'
        '<text x="556" y="352" font-size="7.6" text-anchor="middle" fill="#334155">   do NOT beep together (no short!).</text>'
        '<text x="556" y="368" font-size="7.6" font-weight="bold" text-anchor="middle" fill="#15803D">4. Plug into Port 2 &amp; play MIDI!</text>'
        '</svg>'
    )


def svg_full_breadboard():
    # Generate 28 columns of breadboard tie-point dots
    dots = ""
    for col in range(28):
        x = 58 + col * 14
        for row_y in (74, 83, 92, 110, 119, 128):
            dots += f'<circle cx="{x}" cy="{row_y}" r="1.3" fill="#94A3B8"/>'

    return (
        '<svg width="680" height="275" viewBox="0 0 680 275">'
        '<rect x="2" y="2" width="676" height="271" rx="8" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.5"/>'
        '<text x="16" y="20" font-family="DejaVu Sans, sans-serif" font-size="10.8" font-weight="bold" fill="#0F172A">17. REAL-WORLD LAYOUTS: FULL BREADBOARD VIEW &amp; SAFE POINT-TO-POINT BUILD</text>'

        # Top Half: Full End-to-End Breadboard Layout
        '<rect x="14" y="29" width="652" height="122" rx="6" fill="#FFFFFF" stroke="#94A3B8" stroke-width="1.5"/>'
        '<text x="24" y="44" font-family="DejaVu Sans, sans-serif" font-size="9.2" font-weight="bold" fill="#0F172A">A. Full End-to-End Solderless Breadboard Layout (5V Pro Micro + 6N138 + Genesis Cable)</text>'
        '<rect x="44" y="52" width="415" height="90" rx="4" fill="#FEFCE8" stroke="#CA8A04" stroke-width="1.5"/>'
        '<line x1="50" y1="60" x2="452" y2="60" stroke="#DC2626" stroke-width="1.5"/>'
        '<text x="34" y="63" font-family="monospace" font-size="7.5" font-weight="bold" fill="#DC2626">+5V</text>'
        '<line x1="50" y1="136" x2="452" y2="136" stroke="#2563EB" stroke-width="1.5"/>'
        '<text x="34" y="139" font-family="monospace" font-size="7.5" font-weight="bold" fill="#2563EB">GND</text>'
        '<rect x="48" y="98" width="406" height="6" fill="#E2E8F0"/>'
        f'{dots}'

        # Pro Micro straddling columns 2..13
        '<rect x="68" y="71" width="166" height="60" rx="4" fill="#0F172A" stroke="#0284C7" stroke-width="1.8"/>'
        '<rect x="58" y="88" width="14" height="26" rx="2" fill="#94A3B8"/>'
        '<text x="152" y="99" font-size="9.5" font-weight="bold" text-anchor="middle" fill="#38BDF8">5V PRO MICRO</text>'
        '<text x="152" y="110" font-size="7" text-anchor="middle" fill="#94A3B8">(USB Left | Pins A3..A0 Bottom-Right)</text>'

        # 6N138 straddling columns 18..21
        '<rect x="292" y="80" width="52" height="42" rx="3" fill="#1E293B" stroke="#0F172A" stroke-width="1.5"/>'
        '<text x="318" y="104" font-size="8" font-weight="bold" text-anchor="middle" fill="#FFF">6N138</text>'
        # Resistors and jumper wires
        '<rect x="356" y="71" width="26" height="8" fill="#FEF3C7" stroke="#D97706"/><text x="369" y="77.5" font-size="6.2" font-weight="bold" text-anchor="middle">220Ω</text>'
        '<rect x="256" y="71" width="26" height="8" fill="#FEF3C7" stroke="#D97706"/><text x="269" y="77.5" font-size="6.2" font-weight="bold" text-anchor="middle">4.7k</text>'
        '<line x1="234" y1="83" x2="292" y2="83" stroke="#16A34A" stroke-width="1.8"/>'
        '<line x1="338" y1="60" x2="338" y2="80" stroke="#DC2626" stroke-width="1.6"/>'
        '<line x1="296" y1="122" x2="296" y2="136" stroke="#1E293B" stroke-width="1.6"/>'

        # Right callout: Cable exits to Genesis DE-9
        '<line x1="382" y1="75" x2="478" y2="66" stroke="#EA580C" stroke-width="2"/>'
        '<line x1="382" y1="92" x2="478" y2="78" stroke="#2563EB" stroke-width="2"/>'
        '<text x="484" y="69" font-family="monospace" font-size="7.5" font-weight="bold" fill="#EA580C">5-Pin DIN Pin 4 (ORG)</text>'
        '<text x="484" y="81" font-family="monospace" font-size="7.5" font-weight="bold" fill="#2563EB">5-Pin DIN Pin 5 (BLU)</text>'
        '<line x1="234" y1="119" x2="478" y2="108" stroke="#16A34A" stroke-width="2.2"/>'
        '<line x1="234" y1="128" x2="478" y2="120" stroke="#9333EA" stroke-width="2.2"/>'
        '<text x="484" y="111" font-family="monospace" font-size="7.5" font-weight="bold" fill="#0F172A">9x Colored Wires -&gt;</text>'
        '<text x="484" y="123" font-family="monospace" font-size="7.5" font-weight="bold" fill="#0369A1">Genesis Port 2 DE-9</text>'
        '<text x="484" y="137" font-size="7.2" fill="#475569">Test here first, then solder!</text>'

        # Bottom Left: Safe Point-to-Point "Dead-Bug" Build
        '<rect x="14" y="159" width="320" height="106" rx="6" fill="#ECFDF5" stroke="#10B981" stroke-width="1.5"/>'
        '<text x="24" y="175" font-family="DejaVu Sans, sans-serif" font-size="9" font-weight="bold" fill="#065F46">B. SAFE Point-to-Point Build (No PCB Needed)</text>'
        '<text x="24" y="190" font-size="7.5" fill="#064E3B">1. Solder resistors directly to 8-pin socket legs.</text>'
        '<text x="24" y="203" font-size="7.5" fill="#064E3B">2. Slide HEAT-SHRINK TUBING over every bare</text>'
        '<text x="24" y="214" font-size="7.5" fill="#064E3B">   metal leg &amp; solder joint, then shrink with lighter/gun.</text>'
        '<text x="24" y="227" font-size="7.5" fill="#064E3B">3. Hot-glue the assembly inside a small plastic tic-tac</text>'
        '<text x="24" y="238" font-size="7.5" fill="#064E3B">   or project box so wires cannot flex or touch.</text>'
        '<text x="24" y="254" font-size="7.5" font-weight="bold" fill="#047857">Result: Zero shorts, rock-solid gig-ready adapter!</text>'

        # Bottom Right: Unsafe Electrical Tape Hazard
        '<rect x="346" y="159" width="320" height="106" rx="6" fill="#FEF2F2" stroke="#DC2626" stroke-width="1.5"/>'
        '<text x="356" y="175" font-family="DejaVu Sans, sans-serif" font-size="9" font-weight="bold" fill="#991B1B">C. DANGER: Do NOT Twist &amp; Wrap in Electrical Tape!</text>'
        '<text x="356" y="190" font-size="7.5" fill="#7F1D1D">• Loose twisted wires come undone when tugged.</text>'
        '<text x="356" y="203" font-size="7.5" fill="#7F1D1D">• Sharp resistor leads poke straight through vinyl</text>'
        '<text x="356" y="214" font-size="7.5" fill="#7F1D1D">  electrical tape, shorting Pin 5 (+5V) to Pin 8 (GND).</text>'
        '<text x="356" y="227" font-size="7.5" fill="#7F1D1D">• Shorting +5V on Port 2 can blow your Sega Genesis</text>'
        '<text x="356" y="238" font-size="7.5" fill="#7F1D1D">  7805 voltage regulator or damage your MIDI gear!</text>'
        '<text x="356" y="254" font-size="7.5" font-weight="bold" fill="#DC2626">Always solder + heat-shrink (or use a breadboard).</text>'
        '</svg>'
    )

def build_page10(lang="ja"):
    if lang == "ru_ocs":
        return (
            '<div class="pb"></div><h2>16. Хѫдожьство кованїѧ: положєнїѥ крїсталла, протыкаѥмаѧ дъска и раздѣланїѥ ужища</h2><p style="margin:0 0 6px 0;">Аще прьвоѥ бєрєши паꙗльникъ въ рѫцѣ, сътвори си три испытаньѧ очима прѣждє вълїѧнїѧ огнѧ въ Sega Genesis:</p><div class="svg-wrap">'
            f'<div class="svg-wrap">{svg_img(svg_howto_assembly())}</div><div class="svg-wrap">{svg_img(svg_full_breadboard())}</div>'
        )
    return (
        '<div class="pb"></div>'
        '<h2>16. Hands-On Assembly Guide: Chip Polarity, Breadboard &amp; Cable Prep</h2>'
        '<p style="margin:0 0 6px 0;">New to soldering or DIY electronics? Follow these three visual checks before powering on your Sega Genesis:</p>'
        f'<div class="svg-wrap">{svg_img(svg_howto_assembly())}</div><div class="svg-wrap">{svg_img(svg_full_breadboard())}</div>'
    )

def svg_end_to_end_blueprint():
    def cx(c): return 154 + (c - 1) * 15
    top_y = [94, 105, 116, 127, 138]
    bot_y = [166, 177, 188, 199, 210]
    grid = ""
    for c in range(1, 25):
        x = cx(c)
        grid += f'<rect x="{x-4}" y="90" width="8" height="52" rx="2" fill="#FEF08A" opacity="0.55"/>'
        grid += f'<rect x="{x-4}" y="162" width="8" height="52" rx="2" fill="#FEF08A" opacity="0.55"/>'
        if c in (1, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24):
            grid += f'<text x="{x}" y="87" font-family="monospace" font-size="5.5" font-weight="bold" text-anchor="middle" fill="#64748B">{c}</text>'
        for y in top_y + bot_y:
            grid += f'<circle cx="{x}" cy="{y}" r="1.7" fill="#475569"/>'
        grid += f'<circle cx="{x}" cy="73" r="1.7" fill="#DC2626"/><circle cx="{x}" cy="231" r="1.7" fill="#1E293B"/>'

    de9_links = [
        (cx(16), 210, 562, 114, "#EA580C", 1),
        (cx(17), 210, 585, 114, "#CA8A04", 2),
        (cx(18), 210, 608, 114, "#16A34A", 3),
        (cx(19), 210, 631, 114, "#2563EB", 4),
        (cx(24), 73,  654, 114, "#DC2626", 5),
        (cx(20), 94,  573, 146, "#9333EA", 6),
        (cx(21), 94,  596, 146, "#0891B2", 7),
        (cx(24), 231, 619, 146, "#1E293B", 8),
        (cx(22), 94,  642, 146, "#DB2777", 9),
    ]
    w_svg = ""
    top_i, bot_i = 0, 0
    for hx, hy, dx, dy, col, pnum in de9_links:
        if hy <= 94:
            ry = 44 + top_i * 4.5
            top_i += 1
            path = f"{hx},{hy} {hx},{ry} {dx},{ry} {dx},{dy}"
        else:
            ry = 240 + bot_i * 4.5
            bot_i += 1
            path = f"{hx},{hy} {hx},{ry} {dx},{ry} {dx},{dy}"
        w_svg += f'<polyline points="{path}" fill="none" stroke="{col}" stroke-width="1.8"/><circle cx="{hx}" cy="{hy}" r="3.1" fill="{col}" stroke="#FFF" stroke-width="0.8"/>'
    hole_bg = {1:("#FFEDD5","#C2410C"),2:("#FEF9C3","#A16207"),3:("#DCFCE7","#15803D"),4:("#DBEAFE","#1D4ED8"),
               5:("#FEE2E2","#B91C1C"),6:("#F3E8FF","#7E22CE"),7:("#CFFAFE","#0E7490"),8:("#E2E8F0","#0F172A"),9:("#FCE7F3","#BE185D")}
    holes_svg = "".join(
        f'<circle cx="{dx}" cy="{dy}" r="7.5" fill="{hole_bg[pnum][0]}" stroke="{col}" stroke-width="1.6"/>'
        f'<text x="{dx}" y="{dy+3}" font-size="8" font-weight="bold" text-anchor="middle" fill="{hole_bg[pnum][1]}">{pnum}</text>'
        for _, _, dx, dy, col, pnum in de9_links
    )
    pm_pins = "".join(f'<rect x="{cx(c)-2.5}" y="135.5" width="5" height="5" fill="#FACC15" stroke="#854D0E" stroke-width="0.6"/><rect x="{cx(c)-2.5}" y="163.5" width="5" height="5" fill="#FACC15" stroke="#854D0E" stroke-width="0.6"/>' for c in range(12, 24))
    ic_pins = "".join(f'<rect x="{cx(c)-2.5}" y="135.5" width="5" height="5" fill="#CBD5E1" stroke="#475569" stroke-width="0.6"/><rect x="{cx(c)-2.5}" y="163.5" width="5" height="5" fill="#CBD5E1" stroke="#475569" stroke-width="0.6"/>' for c in range(4, 8))

    return (
        '<svg width="680" height="295" viewBox="0 0 680 335">'
        '<rect x="2" y="2" width="676" height="331" rx="8" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.5"/>'
        '<text x="14" y="19" font-family="DejaVu Sans, sans-serif" font-size="10.6" font-weight="bold" fill="#0F172A">18. TRUE HOLE-BY-HOLE BREADBOARD BLUEPRINT (UNTESTED PROTOTYPE — 6N138, PRO MICRO &amp; 5-PIN DIN)</text>'
        '<rect x="10" y="34" width="112" height="236" rx="6" fill="#FFFFFF" stroke="#94A3B8" stroke-width="1.5"/>'
        '<text x="66" y="49" font-size="8.5" font-weight="bold" text-anchor="middle" fill="#0F172A">5-PIN DIN JACK</text>'
        '<text x="66" y="58" font-size="6.8" text-anchor="middle" fill="#64748B">(Rear Solder Lugs)</text>'
        '<circle cx="66" cy="108" r="33" fill="#F1F5F9" stroke="#0F172A" stroke-width="2"/>'
        '<circle cx="66" cy="108" r="26" fill="#FFF" stroke="#64748B"/>'
        '<rect x="60" y="135" width="12" height="5" fill="#0F172A"/>'
        '<circle cx="42" cy="104" r="2.8" fill="#94A3B8"/><text x="34" y="107" font-size="7.2" fill="#64748B">3</text>'
        '<circle cx="51" cy="92" r="4.2" fill="#2563EB"/><text x="44" y="87" font-size="8.2" font-weight="bold" fill="#2563EB">5</text>'
        '<circle cx="66" cy="88" r="2.8" fill="#94A3B8"/><text x="66" y="82" font-size="7.2" text-anchor="middle" fill="#64748B">2</text>'
        '<circle cx="81" cy="92" r="4.2" fill="#EA580C"/><text x="88" y="87" font-size="8.2" font-weight="bold" fill="#EA580C">4</text>'
        '<circle cx="90" cy="104" r="2.8" fill="#94A3B8"/><text x="97" y="107" font-size="7.2" fill="#64748B">1</text>'
        '<text x="66" y="160" font-family="monospace" font-size="7.2" font-weight="bold" text-anchor="middle" fill="#EA580C">Pin 4 (ORG) → Col 1,j</text>'
        '<text x="66" y="172" font-family="monospace" font-size="7.2" font-weight="bold" text-anchor="middle" fill="#2563EB">Pin 5 (BLU) → Col 6,j</text>'
        '<text x="66" y="190" font-size="6.8" text-anchor="middle" fill="#475569">Pins 4 &amp; 5 are the two</text>'
        '<text x="66" y="200" font-size="6.8" text-anchor="middle" fill="#475569">INNER lugs flanking</text>'
        '<text x="66" y="210" font-size="6.8" text-anchor="middle" fill="#475569">center Pin 2 (NC).</text>'
        '<rect x="132" y="34" width="388" height="236" rx="6" fill="#FFFFFF" stroke="#94A3B8" stroke-width="1.5"/>'
        '<rect x="142" y="65" width="368" height="174" rx="5" fill="#FEFCE8" stroke="#CA8A04" stroke-width="1.5"/>'
        '<line x1="148" y1="73" x2="504" y2="73" stroke="#DC2626" stroke-width="1.5"/>'
        '<text x="148" y="61" font-family="monospace" font-size="6.8" font-weight="bold" fill="#DC2626">TOP +5V RAIL (All red holes connected horizontally)</text>'
        '<line x1="148" y1="231" x2="504" y2="231" stroke="#1E293B" stroke-width="1.5"/>'
        '<text x="148" y="224" font-family="monospace" font-size="6.8" font-weight="bold" fill="#1E293B">BOTTOM GND RAIL (All black holes connected horizontally)</text>'
        '<rect x="146" y="147" width="360" height="10" fill="#E2E8F0"/>'
        '<text x="326" y="154.5" font-size="6.5" font-weight="bold" text-anchor="middle" fill="#64748B">CENTER TRENCH (ISOLATES TOP PINS FROM BOTTOM PINS)</text>'
        f'{grid}'
        f'<polyline points="81,92 127,92 127,210 {cx(1)},210" fill="none" stroke="#EA580C" stroke-width="2.0"/>'
        f'<circle cx="{cx(1)}" cy="210" r="3.1" fill="#EA580C" stroke="#FFF" stroke-width="0.8"/>'
        f'<polyline points="51,92 51,256 {cx(6)},256 {cx(6)},210" fill="none" stroke="#2563EB" stroke-width="2.0"/>'
        f'<circle cx="{cx(6)}" cy="210" r="3.1" fill="#2563EB" stroke="#FFF" stroke-width="0.8"/>'
        f'<line x1="{cx(1)}" y1="199" x2="{cx(5)}" y2="199" stroke="#D97706" stroke-width="2"/>'
        f'<rect x="{cx(1)+8}" y="194" width="29" height="10" fill="#FEF3C7" stroke="#D97706"/><text x="{cx(1)+22.5}" y="201.5" font-size="6.5" font-weight="bold" text-anchor="middle">220Ω</text>'
        f'<circle cx="{cx(1)}" cy="199" r="2.6" fill="#D97706"/><circle cx="{cx(5)}" cy="199" r="2.6" fill="#D97706"/>'
        f'<line x1="{cx(5)}" y1="188" x2="{cx(6)}" y2="188" stroke="#DC2626" stroke-width="2.2"/>'
        f'<rect x="{cx(5)+3}" y="185" width="9" height="6" fill="#FCA5A5" stroke="#991B1B" stroke-width="0.8"/>'
        f'<line x1="{cx(5)+4.5}" y1="185" x2="{cx(5)+4.5}" y2="191" stroke="#0F172A" stroke-width="1.3"/>'
        f'<text x="{cx(5)+7.5}" y="179" font-size="5.8" font-weight="bold" text-anchor="middle" fill="#DC2626">1N4148</text>'
        f'{ic_pins}{pm_pins}'
        f'<rect x="{cx(4)-5}" y="139" width="55" height="26" rx="3" fill="#1E293B" stroke="#0F172A" stroke-width="1.5"/>'
        f'<path d="M {cx(4)-5} 147 A 5 5 0 0 1 {cx(4)-5} 157" fill="#E2E8F0"/>'
        f'<text x="{cx(4)+23}" y="155" font-size="8" font-weight="bold" text-anchor="middle" fill="#FFF">6N138</text>'
        f'<line x1="{cx(4)}" y1="94" x2="{cx(4)}" y2="73" stroke="#DC2626" stroke-width="1.8"/>'
        f'<circle cx="{cx(4)}" cy="94" r="2.8" fill="#DC2626"/><circle cx="{cx(4)}" cy="73" r="2.8" fill="#DC2626"/>'
        f'<polyline points="{cx(7)},94 {cx(7)},81 {cx(7)+7.5},81 {cx(7)+7.5},220 {cx(8)},220 {cx(8)},231" fill="none" stroke="#1E293B" stroke-width="1.8"/>'
        f'<circle cx="{cx(7)}" cy="94" r="2.8" fill="#1E293B"/><circle cx="{cx(8)}" cy="231" r="2.8" fill="#1E293B"/>'
        f'<line x1="{cx(6)}" y1="116" x2="{cx(9)}" y2="116" stroke="#D97706" stroke-width="1.8"/>'
        f'<rect x="{cx(6)+11}" y="111" width="23" height="9.5" fill="#FEF3C7" stroke="#D97706"/><text x="{cx(6)+22.5}" y="118" font-size="6" font-weight="bold" text-anchor="middle">4.7k</text>'
        f'<circle cx="{cx(6)}" cy="116" r="2.6" fill="#D97706"/><circle cx="{cx(9)}" cy="116" r="2.6" fill="#D97706"/>'
        f'<line x1="{cx(9)}" y1="94" x2="{cx(9)}" y2="73" stroke="#DC2626" stroke-width="1.6"/>'
        f'<circle cx="{cx(9)}" cy="94" r="2.6" fill="#DC2626"/><circle cx="{cx(9)}" cy="73" r="2.6" fill="#DC2626"/>'
        f'<line x1="{cx(6)}" y1="127" x2="{cx(13)}" y2="127" stroke="#16A34A" stroke-width="2"/>'
        f'<circle cx="{cx(6)}" cy="127" r="2.8" fill="#16A34A"/><circle cx="{cx(13)}" cy="127" r="2.8" fill="#16A34A"/>'
        f'<rect x="{cx(12)-5}" y="139" width="175" height="26" rx="3" fill="#0F172A" stroke="#0284C7" stroke-width="1.8"/>'
        f'<rect x="{cx(12)-13}" y="143" width="10" height="18" rx="2" fill="#94A3B8"/>'
        f'<text x="{cx(12)+82}" y="149.5" font-size="7.6" font-weight="bold" text-anchor="middle" fill="#38BDF8">5V PRO MICRO (24-PIN)</text>'
        f'<text x="{cx(12)+82}" y="159.5" font-family="monospace" font-size="4.9" text-anchor="middle" fill="#94A3B8">Top: RX1(13) GND(14) 6..8(20..22) | Bot: VCC(15) A3..A0(16..19)</text>'
        f'<polyline points="{cx(14)},94 {cx(14)},81 {cx(10)+7.5},81 {cx(10)+7.5},220 {cx(11)},220 {cx(11)},231" fill="none" stroke="#1E293B" stroke-width="1.8"/>'
        f'<circle cx="{cx(14)}" cy="94" r="2.8" fill="#1E293B"/><circle cx="{cx(11)}" cy="231" r="2.8" fill="#1E293B"/>'
        f'<polyline points="{cx(15)},210 {cx(15)},220 {cx(11)+7.5},220 {cx(11)+7.5},77 {cx(12)},77 {cx(12)},73" fill="none" stroke="#DC2626" stroke-width="1.8"/>'
        f'<circle cx="{cx(15)}" cy="210" r="2.8" fill="#DC2626"/><circle cx="{cx(12)}" cy="73" r="2.8" fill="#DC2626"/>'
        '<rect x="530" y="34" width="140" height="236" rx="6" fill="#FFFFFF" stroke="#94A3B8" stroke-width="1.5"/>'
        '<polygon points="542,96 672,96 662,164 552,164" fill="#1E293B" stroke="#0F172A" stroke-width="2"/>'
        '<polygon points="548,101 666,101 657,159 557,159" fill="#334155"/>'
        f'{w_svg}{holes_svg}'
        '<text x="600" y="182" font-size="8.5" font-weight="bold" text-anchor="middle" fill="#0F172A">GENESIS DE-9</text>'
        '<text x="600" y="191" font-size="6.8" text-anchor="middle" fill="#64748B">(Port 2 Female Plug)</text>'
        '<text x="600" y="205" font-size="6.6" font-weight="bold" text-anchor="middle" fill="#0F172A">Pins 1..4 → Bot A3..A0 (16..19)</text>'
        '<text x="600" y="215" font-size="6.6" text-anchor="middle" fill="#475569">Pins 6,7,9 → Top 6..8 (20..22)</text>'
        '<rect x="10" y="278" width="660" height="48" rx="5" fill="#EFF6FF" stroke="#3B82F6" stroke-width="1.2"/>'
        '<text x="20" y="294" font-family="DejaVu Sans, sans-serif" font-size="8" font-weight="bold" fill="#1E40AF">HOW TO READ THIS BREADBOARD MAP:</text>'
        '<text x="20" y="306" font-family="DejaVu Sans, sans-serif" font-size="7.1" fill="#1E3A8A">1. Mounting the Board: Solder the 2x12 gold male header pins pointing DOWNWARD, then press the Pro Micro straight into Row e &amp; Row f across Cols 12–23.</text>'
        '<text x="20" y="318" font-family="DejaVu Sans, sans-serif" font-size="7.1" fill="#1E3A8A">2. Vertical Strips: Top half (Rows a–e) and bottom half (Rows f–j) are isolated by the center trench—6N138 Pins 1–4 are on the bottom, Pins 5–8 on the top.</text>'
        '</svg>'
    )

def build_page11(lang="ja"):
    if lang == "ru_ocs":
        return (
            '<div class="pb"></div><h2>18. Исплънєноѥ сквозьноѥ начьртанїѥ постанъвкꙑ на протыкаѥмѣи дъсцѣ</h2><p style="margin:0 0 4px 0;">Вьсѧка прѣмꙑчька нижє вънъзаѥтъ сѧ истїньно въ оуказанꙑѩ ꙗмкꙑ дъскꙑ (Стлъпи 1–24, Рѧди a–j), съгласьно съ истїньнꙑимь положєнїѥмь ногъ 6N138, 24-ножъныѩ Pro Micro и 180&deg; гнѣзда 5-Pin DIN:</p><div class="svg-wrap">'
            f'<div class="svg-wrap">{svg_img(svg_end_to_end_blueprint())}</div>'
            '</div><table style="font-size:7.3pt; margin-top:4px;"><thead><tr><th style="width:6%;">Стєпєнь</th><th style="width:24%;">Снадобь / Жила</th><th style="width:42%;">Ѩмкꙑ протыкаѥмꙑѩ дъскꙑ</th><th style="width:28%;">Камо тєчєтъ вѣсть</th></tr></thead><tbody><tr><td><strong>1</strong></td><td><strong>Оптопара 6N138</strong></td><td>Прѣзъ срѣдьнѭѩ браздѫ: Стлъпи 4–7 (Рѧдъ e и Рѧдъ f)</td><td>Ключь-вꙑѥмка ошюѭ (ногы 1–4 низоу, 5–8 врьхоу).</td></tr><tr><td><strong>2</strong></td><td><strong>5V Pro Micro (24 ногы)</strong></td><td>Прѣзъ срѣдьнѭѩ браздѫ: Стлъпи 12–23 (Рѧдъ e и Рѧдъ f)</td><td>Врата USB зьрѧтъ ошюѭ (Стлъпъ 12).</td></tr><tr><td><strong>3</strong></td><td><strong>Снадобїи вратъ MIDI</strong></td><td>220 Омъ: Col 1,i &rarr; Col 5,i | 1N4148: Col 5,h &rarr; Col 6,h</td><td>Чрьта дїода 1N4148 зьритъ къ Col 5 (Анодъ ногы 2).</td></tr><tr><td><strong>4</strong></td><td><strong>Жилы 5-Pin DIN MIDI</strong></td><td>Вънѫтрь. Pin 4 [ORG] &rarr; Col 1,j | Вънѫтрь. Pin 5 [BLU] &rarr; Col 6,j</td><td>Подаѥтъ ограждєнѫѩ пєтлю MIDI на нижьнѧѩ ногы 2 и 3.</td></tr><tr><td><strong>5</strong></td><td><strong>Прѣмꙑчькꙑ огнѧ и RX</strong></td><td>RED: +5V(4)&rarr;4,a, +5V(9)&rarr;9,a, +5V(12)&rarr;15,j | BLK: 7,a&rarr;GND(8), 14,a&rarr;GND(11) | 4.7 кОмъ: 6,c&rarr;9,c | GRN: 6,d&rarr;13,d (RX1)</td><td>Питаѥтъ врьхьнѧѩ ногы 8 и 5 и прѣдаѥтъ исходъ ногы 6 на RX1.</td></tr><tr><td><strong>6</strong></td><td><strong>Ужищє Genesis DE-9</strong></td><td>1[ORG]&rarr;16,j | 2[YEL]&rarr;17,j | 3[GRN]&rarr;18,j | 4[BLU]&rarr;19,j | 5[RED]&rarr;+5V(24) | 6[PRP]&rarr;20,a | 7[CYN]&rarr;21,a | 8[BLK]&rarr;GND(24) | 9[PNK]&rarr;22,a</td><td>Съвазѫѥтъ вьсѧ 9 гвоздїи Вратъ 2 Genesis!</td></tr></tbody></table>'
        )
    return (
        '<div class="pb"></div>'
        '<h2>18. Complete End-to-End Physical Wiring Blueprint (Pass-Through Build)</h2>'
        '<p style="margin:0 0 4px 0;">Every wire below plugs directly into its exact physical breadboard hole (Cols 1–24, Rows a–j) matching the real 6N138, 24-pin Pro Micro, and 180° 5-Pin DIN pinouts:</p>'
        f'<div class="svg-wrap">{svg_img(svg_end_to_end_blueprint())}</div>'
        '<table style="font-size:7.3pt; margin-top:4px;"><thead><tr>'
        '<th style="width:6%;">Step</th><th style="width:24%;">Part or Wire</th><th style="width:42%;">Plug Into Breadboard Hole(s)</th><th style="width:28%;">What It Connects To</th>'
        '</tr></thead><tbody>'
        '<tr><td><strong>1</strong></td><td><strong>6N138 Optocoupler</strong></td><td>Straddle trench: Cols 4–7 (Row e &amp; Row f)</td><td>U-notch facing LEFT (Pins 1–4 bottom, 5–8 top).</td></tr>'
        '<tr><td><strong>2</strong></td><td><strong>5V Pro Micro (24-Pin)</strong></td><td>Straddle trench: Cols 12–23 (Row e &amp; Row f)</td><td>USB port facing LEFT (Col 12).</td></tr>'
        '<tr><td><strong>3</strong></td><td><strong>MIDI Input Parts</strong></td><td>220Ω: Col 1,i &rarr; Col 5,i | 1N4148: Col 5,h &rarr; Col 6,h</td><td>Stripe on 1N4148 faces Col 5 (Pin 2 Anode).</td></tr>'
        '<tr><td><strong>4</strong></td><td><strong>5-Pin DIN MIDI Wires</strong></td><td>Inner Pin 4 [ORG] &rarr; Col 1,j | Inner Pin 5 [BLU] &rarr; Col 6,j</td><td>Feeds isolated MIDI loop into bottom Pins 2 &amp; 3.</td></tr>'
        '<tr><td><strong>5</strong></td><td><strong>Power &amp; RX Jumpers</strong></td><td>RED: +5V(4)&rarr;4,a, +5V(9)&rarr;9,a, +5V(12)&rarr;15,j | BLK: 7,a&rarr;GND(8), 14,a&rarr;GND(11) | 4.7kΩ: 6,c&rarr;9,c | GRN: 6,d&rarr;13,d (RX1)</td><td>Powers top Pins 8 &amp; 5; sends MIDI out Pin 6 to RX1.</td></tr>'
        '<tr><td><strong>6</strong></td><td><strong>Genesis DE-9 Cable</strong></td><td>1[ORG]&rarr;16,j | 2[YEL]&rarr;17,j | 3[GRN]&rarr;18,j | 4[BLU]&rarr;19,j | 5[RED]&rarr;+5V(24) | 6[PRP]&rarr;20,a | 7[CYN]&rarr;21,a | 8[BLK]&rarr;GND(24) | 9[PNK]&rarr;22,a</td><td>Connects all 9 Genesis Port 2 pins!</td></tr>'
        '</tbody></table>'
    )

def svg_scrap_salvage():
    return (
        '<svg width="680" height="205" viewBox="0 0 680 205">'
        '<rect x="2" y="2" width="676" height="201" rx="8" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.5"/>'
        '<text x="16" y="20" font-family="DejaVu Sans, sans-serif" font-size="10.6" font-weight="bold" fill="#0F172A">19. SCRAP-BIN SALVAGE GUIDE: RESISTOR BANDS, OPTOCOUPLERS &amp; CAT5 JUMPER WIRE</text>'
        '<rect x="14" y="30" width="212" height="162" rx="6" fill="#FFFFFF" stroke="#94A3B8" stroke-width="1.4"/>'
        '<text x="24" y="46" font-size="9" font-weight="bold" fill="#0F172A">A. Scrap Resistor Color Codes</text>'
        '<text x="24" y="64" font-family="monospace" font-size="7.6" font-weight="bold" fill="#EA580C">220Ω (MIDI Loop):</text>'
        '<text x="24" y="75" font-size="7.4" fill="#334155">Red - Red - Brown - Gold</text>'
        '<text x="24" y="94" font-family="monospace" font-size="7.6" font-weight="bold" fill="#D97706">4.7kΩ (6N138 Pull-up):</text>'
        '<text x="24" y="105" font-size="7.4" fill="#334155">Yellow - Violet - Red - Gold</text>'
        '<text x="24" y="124" font-family="monospace" font-size="7.6" font-weight="bold" fill="#0891B2">1.8kΩ / 3.3kΩ (3.3V Div):</text>'
        '<text x="24" y="135" font-size="7.2" fill="#334155">Brn-Gry-Red / Org-Org-Red</text>'
        '<text x="24" y="156" font-size="7.1" font-weight="bold" fill="#0369A1">Tip: Always verify salvaged</text>'
        '<text x="24" y="167" font-size="7.1" fill="#0369A1">resistors with a multimeter</text>'
        '<text x="24" y="178" font-size="7.1" fill="#0369A1">before soldering!</text>'
        '<rect x="234" y="30" width="212" height="162" rx="6" fill="#FFFFFF" stroke="#94A3B8" stroke-width="1.4"/>'
        '<text x="244" y="46" font-size="9" font-weight="bold" fill="#0F172A">B. Salvaging Fast Optocouplers</text>'
        '<text x="244" y="64" font-size="7.4" font-weight="bold" fill="#15803D">GOOD (High-Speed 8-Pin):</text>'
        '<text x="244" y="75" font-family="monospace" font-size="7.3" fill="#0F172A">6N137, 6N138, 6N139, H11L1</text>'
        '<text x="244" y="88" font-size="7.2" fill="#334155">Found in ATX PSUs, laser</text>'
        '<text x="244" y="98" font-size="7.2" fill="#334155">printers, &amp; industrial boards.</text>'
        '<text x="244" y="118" font-size="7.4" font-weight="bold" fill="#B91C1C">AVOID (Slow 4-Pin PSU):</text>'
        '<text x="244" y="129" font-family="monospace" font-size="7.3" fill="#7F1D1D">PC817, LTV-817, 4N25, 4N35</text>'
        '<text x="244" y="142" font-size="7.1" fill="#334155">Too slow for 31,250 baud MIDI</text>'
        '<text x="244" y="152" font-size="7.1" fill="#334155">(smears square waves unless</text>'
        '<text x="244" y="162" font-size="7.1" fill="#334155">pull-up is lowered to ~1kΩ).</text>'
        '<text x="244" y="178" font-size="7.1" font-weight="bold" fill="#0F172A">Harvest 8-pin sockets too!</text>'
        '<rect x="454" y="30" width="212" height="162" rx="6" fill="#FFFFFF" stroke="#94A3B8" stroke-width="1.4"/>'
        '<text x="464" y="46" font-size="9" font-weight="bold" fill="#0F172A">C. Free Wire &amp; Tin-Lead Prep</text>'
        '<text x="464" y="64" font-size="7.4" font-weight="bold" fill="#0369A1">1. Scrap CAT5 / Ethernet Cable:</text>'
        '<text x="464" y="75" font-size="7.2" fill="#334155">Contains 8x color-coded 24 AWG</text>'
        '<text x="464" y="85" font-size="7.2" fill="#334155">solid-core copper wires—exact</text>'
        '<text x="464" y="95" font-size="7.2" fill="#334155">fit for breadboards &amp; perfboard!</text>'
        '<text x="464" y="114" font-size="7.4" font-weight="bold" fill="#0369A1">2. Oxidized Scrap Tin Leads:</text>'
        '<text x="464" y="125" font-size="7.2" fill="#334155">Scrape dull gray oxide off old</text>'
        '<text x="464" y="135" font-size="7.2" fill="#334155">leads with a knife edge, apply</text>'
        '<text x="464" y="145" font-size="7.2" fill="#334155">rosin flux, and pre-tin with fresh</text>'
        '<text x="464" y="155" font-size="7.2" fill="#334155">solder before inserting.</text>'
        '<text x="464" y="176" font-size="7.1" font-weight="bold" fill="#15803D">Zero proprietary parts needed!</text>'
        '</svg>'
    )

def svg_deadbug_bunker():
    # 12 pads per edge on 5V Pro Micro (x = 304 + i*14, i=0..11)
    def px(i): return 304 + i * 14
    top_labels = ["TX0", "RX1", "GND", "GND", "2", "3", "4", "5", "6", "7", "8", "9"]
    bot_labels = ["RAW", "GND", "RST", "VCC", "A3", "A2", "A1", "A0", "15", "14", "16", "10"]
    pads = ""
    for i in range(12):
        x = px(i)
        t_act = i in (1, 2, 8, 9, 10)
        b_act = i in (3, 4, 5, 6, 7)
        pads += f'<circle cx="{x}" cy="134" r="3.2" fill="{"#FACC15" if t_act else "#475569"}" stroke="#FFF" stroke-width="0.6"/>'
        pads += f'<text x="{x}" y="143" font-family="monospace" font-size="4.6" font-weight="bold" text-anchor="middle" fill="{"#FDE047" if t_act else "#64748B"}">{top_labels[i]}</text>'
        pads += f'<circle cx="{x}" cy="166" r="3.2" fill="{"#FACC15" if b_act else "#475569"}" stroke="#FFF" stroke-width="0.6"/>'
        pads += f'<text x="{x}" y="160" font-family="monospace" font-size="4.6" font-weight="bold" text-anchor="middle" fill="{"#FDE047" if b_act else "#64748B"}">{bot_labels[i]}</text>'
    # All 9 individual DE-9 wires from Pro Micro / Power Splices -> Trapezoidal DE-9 Plug
    de9_links = [
        (px(4),  166, 562, 114, "#EA580C", 1),  # Pin 1 ORG -> A3 (D0)
        (px(5),  166, 585, 114, "#CA8A04", 2),  # Pin 2 YEL -> A2 (D1)
        (px(6),  166, 608, 114, "#16A34A", 3),  # Pin 3 GRN -> A1 (D2)
        (px(7),  166, 631, 114, "#2563EB", 4),  # Pin 4 BLU -> A0 (D3)
        (175,    220, 654, 114, "#DC2626", 5),  # Pin 5 RED -> +5V Splice (6N138 Leg 8 + VCC)
        (px(8),  134, 573, 146, "#9333EA", 6),  # Pin 6 PRP -> D6 (TL)
        (px(9),  134, 596, 146, "#0891B2", 7),  # Pin 7 CYN -> D7 (TH)
        (262,    180, 619, 146, "#1E293B", 8),  # Pin 8 BLK -> GND Splice (6N138 Leg 5 + GND)
        (px(10), 134, 642, 146, "#DB2777", 9),  # Pin 9 PNK -> D8 (TR)
    ]
    w_svg = ""
    top_i, bot_i = 0, 0
    for hx, hy, dx, dy, col, pnum in de9_links:
        if hy <= 134:
            ry = 44 + top_i * 5
            top_i += 1
            path = f"{hx},{hy} {hx},{ry} {dx},{ry} {dx},{dy}"
        else:
            ry = 232 + bot_i * 4.5
            bot_i += 1
            path = f"{hx},{hy} {hx},{ry} {dx},{ry} {dx},{dy}"
        w_svg += f'<polyline points="{path}" fill="none" stroke="{col}" stroke-width="1.8"/><circle cx="{hx}" cy="{hy}" r="2.8" fill="{col}" stroke="#FFF" stroke-width="0.7"/>'
    hole_bg = {1:("#FFEDD5","#C2410C"),2:("#FEF9C3","#A16207"),3:("#DCFCE7","#15803D"),4:("#DBEAFE","#1D4ED8"),
               5:("#FEE2E2","#B91C1C"),6:("#F3E8FF","#7E22CE"),7:("#CFFAFE","#0E7490"),8:("#E2E8F0","#0F172A"),9:("#FCE7F3","#BE185D")}
    holes_svg = "".join(
        f'<circle cx="{dx}" cy="{dy}" r="7.5" fill="{hole_bg[pnum][0]}" stroke="{col}" stroke-width="1.6"/>'
        f'<text x="{dx}" y="{dy+3}" font-size="8" font-weight="bold" text-anchor="middle" fill="{hole_bg[pnum][1]}">{pnum}</text>'
        for _, _, dx, dy, col, pnum in de9_links
    )
    return (
        '<svg width="680" height="295" viewBox="0 0 680 335">'
        '<rect x="2" y="2" width="676" height="331" rx="8" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.5"/>'
        '<text x="14" y="19" font-family="DejaVu Sans, sans-serif" font-size="10.6" font-weight="bold" fill="#0F172A">20. PIN-BY-PIN "DEAD-BUG" POINT-TO-POINT BLUEPRINT (ZERO BREADBOARD OR PCB)</text>'
        '<rect x="10" y="34" width="110" height="236" rx="6" fill="#FFFFFF" stroke="#94A3B8" stroke-width="1.5"/>'
        '<text x="65" y="49" font-size="8.5" font-weight="bold" text-anchor="middle" fill="#0F172A">5-PIN DIN JACK</text>'
        '<text x="65" y="58" font-size="6.8" text-anchor="middle" fill="#64748B">(Rear Solder Lugs)</text>'
        '<circle cx="65" cy="108" r="32" fill="#F1F5F9" stroke="#0F172A" stroke-width="2"/>'
        '<circle cx="65" cy="108" r="25" fill="#FFF" stroke="#64748B"/>'
        '<rect x="59" y="134" width="12" height="5" fill="#0F172A"/>'
        '<circle cx="42" cy="104" r="2.6" fill="#94A3B8"/><text x="34" y="107" font-size="7" fill="#64748B">3</text>'
        '<circle cx="51" cy="92" r="4.2" fill="#2563EB"/><text x="44" y="87" font-size="8.2" font-weight="bold" fill="#2563EB">5</text>'
        '<circle cx="65" cy="88" r="2.6" fill="#94A3B8"/><text x="65" y="82" font-size="7" text-anchor="middle" fill="#64748B">2</text>'
        '<circle cx="79" cy="92" r="4.2" fill="#EA580C"/><text x="86" y="87" font-size="8.2" font-weight="bold" fill="#EA580C">4</text>'
        '<circle cx="88" cy="104" r="2.6" fill="#94A3B8"/><text x="95" y="107" font-size="7" fill="#64748B">1</text>'
        '<text x="65" y="162" font-family="monospace" font-size="7.1" font-weight="bold" text-anchor="middle" fill="#EA580C">Pin 4 (ORG) → 220Ω</text>'
        '<text x="65" y="174" font-family="monospace" font-size="7.1" font-weight="bold" text-anchor="middle" fill="#2563EB">Pin 5 (BLU) → Leg 3</text>'
        '<text x="65" y="194" font-size="6.8" font-weight="bold" text-anchor="middle" fill="#0369A1">CAT5 SLEEVE TIP:</text>'
        '<text x="65" y="205" font-size="6.6" text-anchor="middle" fill="#475569">Strip 1/2" insulation</text>'
        '<text x="65" y="215" font-size="6.6" text-anchor="middle" fill="#475569">tubes from scrap CAT5</text>'
        '<text x="65" y="225" font-size="6.6" text-anchor="middle" fill="#475569">wire to sleeve bare</text>'
        '<text x="65" y="235" font-size="6.6" text-anchor="middle" fill="#475569">resistor &amp; diode legs!</text>'
        '<rect x="130" y="34" width="390" height="236" rx="6" fill="#FFFFFF" stroke="#94A3B8" stroke-width="1.5"/>'
        '<text x="210" y="49" font-size="8" font-weight="bold" text-anchor="middle" fill="#0F172A">6N138 UPSIDE-DOWN</text>'
        '<text x="210" y="58" font-size="6.6" text-anchor="middle" fill="#DC2626">(Belly Up / Legs Facing You)</text>'
        '<rect x="164" y="128" width="84" height="44" rx="4" fill="#1E293B" stroke="#0F172A" stroke-width="1.8"/>'
        '<path d="M 164 143 A 7 7 0 0 1 164 157" fill="#FFFFFF"/>'
        '<text x="208" y="149" font-size="8.2" font-weight="bold" text-anchor="middle" fill="#FFF">6N138</text>'
        '<text x="208" y="160" font-size="6.2" text-anchor="middle" fill="#FDE047">U-Notch Left</text>'
        '<rect x="172" y="118" width="5.5" height="10" fill="#CBD5E1" stroke="#475569"/><text x="175" y="114" font-size="6.5" font-weight="bold" text-anchor="middle" fill="#64748B">1</text>'
        '<rect x="192" y="118" width="5.5" height="10" fill="#EA580C" stroke="#9A3412"/><text x="195" y="114" font-size="7" font-weight="bold" text-anchor="middle" fill="#EA580C">2</text>'
        '<rect x="212" y="118" width="5.5" height="10" fill="#2563EB" stroke="#1E40AF"/><text x="215" y="114" font-size="7" font-weight="bold" text-anchor="middle" fill="#2563EB">3</text>'
        '<rect x="232" y="118" width="5.5" height="10" fill="#CBD5E1" stroke="#475569"/><text x="235" y="114" font-size="6.5" font-weight="bold" text-anchor="middle" fill="#64748B">4</text>'
        '<rect x="172" y="172" width="5.5" height="10" fill="#DC2626" stroke="#991B1B"/><text x="175" y="191" font-size="7" font-weight="bold" text-anchor="middle" fill="#DC2626">8</text>'
        '<rect x="192" y="172" width="5.5" height="10" fill="#CBD5E1" stroke="#475569"/><text x="195" y="191" font-size="6.5" font-weight="bold" text-anchor="middle" fill="#64748B">7</text>'
        '<rect x="212" y="172" width="5.5" height="10" fill="#16A34A" stroke="#166534"/><text x="215" y="191" font-size="7" font-weight="bold" text-anchor="middle" fill="#16A34A">6</text>'
        '<rect x="232" y="172" width="5.5" height="10" fill="#1E293B" stroke="#0F172A"/><text x="235" y="191" font-size="7" font-weight="bold" text-anchor="middle" fill="#1E293B">5</text>'
        '<polyline points="79,92 138,92 138,76 195,76 195,118" fill="none" stroke="#EA580C" stroke-width="1.9"/>'
        '<rect x="148" y="71" width="28" height="10" fill="#FEF3C7" stroke="#D97706"/><text x="162" y="78.5" font-size="6.2" font-weight="bold" text-anchor="middle">220Ω</text>'
        '<polyline points="51,92 51,64 215,64 215,118" fill="none" stroke="#2563EB" stroke-width="1.9"/>'
        '<line x1="195" y1="90" x2="215" y2="90" stroke="#DC2626" stroke-width="2"/>'
        '<rect x="200" y="87" width="9" height="6" fill="#FCA5A5" stroke="#991B1B" stroke-width="0.8"/>'
        '<line x1="201.5" y1="87" x2="201.5" y2="93" stroke="#0F172A" stroke-width="1.3"/>'
        '<text x="205" y="101" font-size="5.8" font-weight="bold" text-anchor="middle" fill="#DC2626">1N4148</text>'
        '<polyline points="175,182 175,194 215,194 215,182" fill="none" stroke="#D97706" stroke-width="1.8"/>'
        '<rect x="183" y="189" width="24" height="9.5" fill="#FEF3C7" stroke="#D97706"/><text x="195" y="196" font-size="6" font-weight="bold" text-anchor="middle">4.7kΩ</text>'
        '<rect x="294" y="128" width="176" height="44" rx="4" fill="#0F172A" stroke="#0284C7" stroke-width="1.8"/>'
        '<rect x="285" y="141" width="11" height="18" rx="2" fill="#94A3B8"/>'
        '<text x="382" y="153" font-size="7.8" font-weight="bold" text-anchor="middle" fill="#38BDF8">5V PRO MICRO (24 PADS)</text>'
        f'{pads}'
        f'<polyline points="175,182 175,220 {px(3)},220 {px(3)},166" fill="none" stroke="#DC2626" stroke-width="1.8"/>'
        f'<circle cx="{px(3)}" cy="166" r="2.8" fill="#DC2626"/>'
        f'<polyline points="215,184 274,184 274,116 {px(1)},116 {px(1)},134" fill="none" stroke="#16A34A" stroke-width="1.9"/>'
        f'<circle cx="{px(1)}" cy="134" r="2.8" fill="#16A34A"/>'
        f'<polyline points="235,180 262,180 262,106 {px(2)},106 {px(2)},134" fill="none" stroke="#1E293B" stroke-width="1.8"/>'
        f'<circle cx="{px(2)}" cy="134" r="2.8" fill="#1E293B"/>'
        '<rect x="530" y="34" width="140" height="236" rx="6" fill="#FFFFFF" stroke="#94A3B8" stroke-width="1.5"/>'
        '<polygon points="542,96 672,96 662,164 552,164" fill="#1E293B" stroke="#0F172A" stroke-width="2"/>'
        '<polygon points="548,101 666,101 657,159 557,159" fill="#334155"/>'
        f'{w_svg}{holes_svg}'
        '<text x="600" y="182" font-size="8.5" font-weight="bold" text-anchor="middle" fill="#0F172A">GENESIS DE-9</text>'
        '<text x="600" y="191" font-size="6.8" text-anchor="middle" fill="#64748B">(Port 2 Female Plug)</text>'
        '<text x="600" y="205" font-size="6.6" font-weight="bold" text-anchor="middle" fill="#0F172A">All 9 wires solder directly</text>'
        '<text x="600" y="215" font-size="6.6" text-anchor="middle" fill="#475569">to Pro Micro through-holes!</text>'
        '<rect x="10" y="278" width="660" height="48" rx="5" fill="#ECFDF5" stroke="#10B981" stroke-width="1.2"/>'
        '<text x="20" y="294" font-family="DejaVu Sans, sans-serif" font-size="8" font-weight="bold" fill="#065F46">BUNKER POINT-TO-POINT SOLDERING RULES (NO BREADBOARD / NO HEAT-SHRINK NEEDED):</text>'
        '<text x="20" y="306" font-family="DejaVu Sans, sans-serif" font-size="7.1" fill="#064E3B">1. Upside-Down Orientation: Lay the 6N138 flat on its back with the U-notch facing LEFT. Top legs are Pins 1–4 (left-to-right); bottom legs are Pins 8–5 (left-to-right).</text>'
        '<text x="20" y="318" font-family="DejaVu Sans, sans-serif" font-size="7.1" fill="#064E3B">2. Sleeving &amp; Potting: Slide stripped CAT5 wire jackets over bare resistor leads before soldering, then pot the finished chip in candle wax, hot-glue, or epoxy.</text>'
        '</svg>'
    )

def build_page12(lang="ja"):
    if lang == "ru_ocs":
        return (
            '<div class="pb"></div><h2>19. Пооучєнїѥ о събиранїи снадобїи изъ вєтъхъ машинъ (безъ злата)</h2><p style="margin:0 0 6px 0;">Аще близъ нѣстъ кѫплѧ снадобїи, почти вьсѧ чѧсти дѣлѧ сєго прѣходьника мощьно тоуне извлѣщи изъ вєтъхъ сьчитатєль, пєчатаѫщихъ орѫдїи и сѣтьнꙑихъ ужищъ:</p><div class="svg-wrap">'
            f'<div class="svg-wrap">{svg_img(svg_scrap_salvage())}</div>'
            '</div><table style="font-size:7.8pt; margin-top:8px;"><thead><tr><th style="width:22%;">Трѣбьнаѧ чѧсть</th><th style="width:38%;">Отъкѫдѫ тоуне извлѣщи</th><th style="width:40%;">Совѣтъ о вꙑваркѣ и испытанїи</th></tr></thead><tbody><tr><td><strong>Оптопара 6N138 / 6N137</strong></td><td>Разбитꙑѩ питатєли ATX, лазєрьнꙑѩ пєчататєли, дъскꙑ оуправлєнїѧ и звѫчьнаѧ орѫдїѧ.</td><td>Твори оплєтъкоѭ или оловоотъсосомь, да нє прѣжєжєши ногы крїсталла.</td></tr><tr><td><strong>Гнѣздо / ужищє 5-Pin DIN</strong></td><td>Вєтъхꙑѩ матєрьнꙑѩ дъскꙑ AT 1980–90-хъ лѣтъ, дрєвьнѧѩ гѫсли и ужища гласа.</td><td>Испытаи мѣрилъмь гвоздїи 4 и 5 (дъва вънѫтрьнѧѩ гвоздѧ обаполъ срѣдьнѧго гвоздѧ 2).</td></tr><tr><td><strong>Дїодъ 1N4148</strong></td><td>Отъложєнаѧ орѫдїѧ сѣти, чьтьци DVD, дъскꙑ сьчитатєль и гѫсли.</td><td>Малъ стъкльнъ дїодъ рꙑжа цвѣта съ чрьноѭ чрьтоѭ катода оу краꙗ.</td></tr><tr><td><strong>Дїодъ Шоттки 1N5817</strong></td><td>Стражьнꙑѩ цѣпи +5V питатєль ATX, раздѣлитєли USB и прѣобразитєли силꙑ.</td><td>Ключитъ сѧ вьсѧкъ дїодъ Шоттки 1N5817/1N5819 дѣлѧ стражи Pico VBUS (падєнїѥ ~0.2 В).</td></tr><tr><td><strong>Ѥдиножильнꙑѩ прѣмꙑчькꙑ</strong></td><td>Отърѣзъци сѣтьнаго ужища CAT5 / CAT5e / CAT6 или гласьнаѧ ѥдиножильнаѧ нить.</td><td>Вънѫтрь ѥдиного ужища CAT5 сѫтъ 8 цвѣтьнꙑихъ жилъ 24 AWG, съгласьнꙑихъ съ нашимъ начьртанїѥмь!</td></tr><tr><td><strong>Коусъ Genesis DE-9</strong></td><td>Разбитꙑѩ рѫкоꙗти и ужища дѣлѧ Genesis / Atari / Master System.</td><td>Желѣзьнъ коусъ DB9 прѣширокъ ѥстъ и нє вънидєтъ въ гнѣздо; бєри тъкмо игрѧщїи литꙑи коусъ.</td></tr></tbody></table><div class="box" style="margin-top:8px;"><strong>Завѣтъ свободьнаго желѣза («Вьсѧко заклѧтїѥ и начьртанїѥ да бѫдєтъ свободьно»):</strong><br/>Вьсѧ сьваркы, начьртанїѧ и воѥводи 68000 въ сєи Скрижали отъкрꙑти сѫтъ до глѫбинꙑ безъ запрѣта, да вьсѧкъ коузьньць можетъ съковати, исправити и прѣдати сїѥ орѫдїѥ, имꙑи тъкмо паꙗльникъ и вєтъхꙑѩ чѧсти.</div>'
        )
    return (
        '<div class="pb"></div>'
        '<h2>19. Scrap-Bin / Zero-Budget Salvage Guide (Building From E-Waste)</h2>'
        '<p style="margin:0 0 6px 0;">No electronics parts store nearby? Almost every passive component in this adapter can be salvaged for free from discarded PCs, printers, and network cables:</p>'
        f'<div class="svg-wrap">{svg_img(svg_scrap_salvage())}</div>'
        '<table style="font-size:7.8pt; margin-top:8px;"><thead><tr>'
        '<th style="width:22%;">Needed Part</th><th style="width:38%;">Where to Salvage It Free</th><th style="width:40%;">Salvage &amp; Testing Tips</th>'
        '</tr></thead><tbody>'
        '<tr><td><strong>6N138 / 6N137 Opto</strong></td><td>Dead ATX PC power supplies, laser printers, CNC/motor controllers, broken audio gear.</td><td>Use braid or a solder sucker—never overheat the chip legs while desoldering.</td></tr>'
        '<tr><td><strong>5-Pin DIN Jack / Cord</strong></td><td>1980s/90s AT PC motherboards, old keyboards, vintage stereo tape/turntable cables.</td><td>Beep out Pins 4 &amp; 5 (the two inner pins flanking center Pin 2) with a multimeter.</td></tr>'
        '<tr><td><strong>1N4148 Switching Diode</strong></td><td>Any discarded router, DVD player, PC motherboard, or keyboard matrix PCB.</td><td>Tiny orange/clear glass cylinder with a black cathode band on one end.</td></tr>'
        '<tr><td><strong>1N5817 Schottky Diode</strong></td><td>5V standby rail of ATX power supplies, USB hubs, or DC-DC buck converter boards.</td><td>Any 1N5817/1N5819 Schottky diode works on Pico VBUS (forward drop ~0.2V).</td></tr>'
        '<tr><td><strong>Solid-Core Hookup Wire</strong></td><td>Scrapped CAT5 / CAT5e / CAT6 Ethernet patch cables or solid telephone station wire.</td><td>8 pre-colored 24 AWG wires per cable—matches the color codes in this manual!</td></tr>'
        '<tr><td><strong>Genesis DE-9 Plug</strong></td><td>Broken third-party Genesis/Atari/Master System controller cord or extension cable.</td><td>Standard PC serial DB9 shells are too wide—always use a molded console plug.</td></tr>'
        '</tbody></table>'
        '<div class="box" style="margin-top:8px;"><strong>Open Hardware Philosophy ("All Software &amp; Schematics Ought to Be Free"):</strong><br/>'
        'Every schematic, firmware sketch, and 68000 driver in this guide is unencumbered and documented down to the bare register level so anyone with salvaged parts and a soldering iron can build, repair, and share it freely.</div>'
    )

def build_page13(lang="ja"):
    if lang == "ru_ocs":
        return (
            '<div class="pb"></div><h2>20. Навѣсьнаѧ сьварка «Мрьтвꙑи жѫкъ» безъ дъскꙑ (подъзємьнꙑи чинъ)</h2><p style="margin:0 0 4px 0;">Аще подъ рѫкоѭ нѣстъ ни протыкаѥмꙑѩ, ни сьваръчнꙑѩ дъскꙑ, съвари ногы снадобїи прѧмо междю собоѭ и съ ꙗмками крїсталла по симъ 6 стєпєньмъ:</p><div class="svg-wrap">'
            f'<div class="svg-wrap">{svg_img(svg_deadbug_bunker())}</div>'
            '</div><table style="font-size:7.3pt; margin-top:4px;"><thead><tr><th style="width:6%;">Стєпєнь</th><th style="width:24%;">Снадобь / Жила</th><th style="width:42%;">Сьварка нога-къ-нозѣ и въ ꙗмкꙑ дъскꙑ</th><th style="width:28%;">Ограждєнїѥ и испытанїѥ положєнїѧ</th></tr></thead><tbody><tr><td><strong>1</strong></td><td><strong>Опроврьзи 6N138 на хрьбътъ</strong></td><td>Положи крїсталлъ хрьбътомь низоу (ногами горѣ), обративъ ключь-вꙑѥмкѫ ошюѭ.</td><td>Врьхьнїи рѧдъ = ногы 1–4, нижьнїи рѧдъ = ногы 8–5.</td></tr><tr><td><strong>2</strong></td><td><strong>Привари 1N4148 и 4.7 кОмъ къ ногамъ</strong></td><td>Въвари 1N4148 междю врьхьнѧма ногама 2 и 3; въвари 4.7 кОмъ междю нижьнѧма ногама 8 и 6.</td><td>Чрьта 1N4148 къ нозѣ 2. Надѣни одѣꙗнїѥ на ногѫ съпротивлѥнїѧ 4.7 кОмъ!</td></tr><tr><td><strong>3</strong></td><td><strong>Врата 5-Pin DIN MIDI</strong></td><td>Вънѫтрь. Pin 4 [ORG] &rarr; 220 Омъ &rarr; врьхьнѧѧ нога 2 | Вънѫтрь. Pin 5 [BLU] &rarr; врьхьнѧѧ нога 3.</td><td>Надѣни одѣꙗнїѥ отъ ужища CAT5 на тѣло съпротивлѥнїѧ 220 Омъ.</td></tr><tr><td><strong>4</strong></td><td><strong>6N138 &rarr; Pro Micro (3 жилы)</strong></td><td>RED: нога 8 &rarr; Pro Micro VCC | GRN: нога 6 &rarr; RX1 (Pin 0) | BLK: нога 5 &rarr; GND.</td><td>Облоуди коньци жилъ и въвари въ ꙗмкꙑ дъскꙑ Pro Micro.</td></tr><tr><td><strong>5</strong></td><td><strong>Жилы вѣсти Genesis DE-9 (7 жилъ)</strong></td><td>1[ORG]&rarr;A3 | 2[YEL]&rarr;A2 | 3[GRN]&rarr;A1 | 4[BLU]&rarr;A0 | 6[PRP]&rarr;D6 | 7[CYN]&rarr;D7 | 9[PNK]&rarr;D8</td><td>A3..A0 лежѧтъ по нижьнюмоу краю, D6..D8 — по врьхьнюмоу краю дъскꙑ.</td></tr><tr><td><strong>6</strong></td><td><strong>Огнь Genesis и залїѧнїѥ воскъмь</strong></td><td>DE-9 Pin 5 [RED] &rarr; нога 8 (отъводъ +5V) | DE-9 Pin 8 [BLK] &rarr; нога 5 (отъводъ зємлѧ GND).</td><td>Испытаи, да нє съвѧжѫтъ сѧ жилы, послѣди жє залѣи воскъмь или смолоѭ!</td></tr></tbody></table>'
        )
    return (
        '<div class="pb"></div>'
        '<h2>20. Zero-Breadboard "Dead-Bug" Point-to-Point Build Blueprint (Bunker Method)</h2>'
        '<p style="margin:0 0 4px 0;">No breadboard or perfboard? Solder every part and wire directly leg-to-leg and pad-to-hole using this 6-step point-to-point map:</p>'
        f'<div class="svg-wrap">{svg_img(svg_deadbug_bunker())}</div>'
        '<table style="font-size:7.3pt; margin-top:4px;"><thead><tr>'
        '<th style="width:6%;">Step</th><th style="width:24%;">Component / Wire</th><th style="width:42%;">Exact Leg-to-Leg / Pad-to-Hole Solder Joint</th><th style="width:28%;">Insulation &amp; Orientation Check</th>'
        '</tr></thead><tbody>'
        '<tr><td><strong>1</strong></td><td><strong>Flip 6N138 Upside-Down</strong></td><td>Lay chip on its back (legs up), U-notch facing LEFT.</td><td>Top row = Pins 1–4; Bottom row = Pins 8–5.</td></tr>'
        '<tr><td><strong>2</strong></td><td><strong>1N4148 &amp; 4.7kΩ on Legs</strong></td><td>Solder 1N4148 across Top Legs 2 &amp; 3; solder 4.7kΩ across Bottom Legs 8 &amp; 6.</td><td>1N4148 stripe faces Leg 2. Sleeve 4.7kΩ leads!</td></tr>'
        '<tr><td><strong>3</strong></td><td><strong>5-Pin DIN MIDI Input</strong></td><td>Inner Pin 4 [ORG] &rarr; 220Ω &rarr; Top Leg 2 | Inner Pin 5 [BLU] &rarr; Top Leg 3.</td><td>Slide CAT5 jacket tube over 220Ω resistor body.</td></tr>'
        '<tr><td><strong>4</strong></td><td><strong>6N138 &rarr; Pro Micro (3 Wires)</strong></td><td>RED: Leg 8 &rarr; Pro Micro VCC | GRN: Leg 6 &rarr; RX1 (Pin 0) | BLK: Leg 5 &rarr; GND.</td><td>Tin wire tips first &amp; poke into Pro Micro holes.</td></tr>'
        '<tr><td><strong>5</strong></td><td><strong>Genesis DE-9 Data (7 Wires)</strong></td><td>1[ORG]&rarr;A3 | 2[YEL]&rarr;A2 | 3[GRN]&rarr;A1 | 4[BLU]&rarr;A0 | 6[PRP]&rarr;D6 | 7[CYN]&rarr;D7 | 9[PNK]&rarr;D8</td><td>A3..A0 on bottom edge; D6..D8 on top edge.</td></tr>'
        '<tr><td><strong>6</strong></td><td><strong>Genesis Power &amp; Potting</strong></td><td>DE-9 Pin 5 [RED] &rarr; Leg 8 (+5V splice) | DE-9 Pin 8 [BLK] &rarr; Leg 5 (GND splice).</td><td>Verify no short, then pot in wax / hot-glue!</td></tr>'
        '</tbody></table>'
    )

def main():
    parser = argparse.ArgumentParser(description="Generate the 12-Tone Torus Genesis Hardware MIDI Build Guide PDF")
    parser.add_argument("-o", "--output", default="genesis_midi_diy_build_guide_ru_ocs.pdf", help="Output PDF path")
    parser.add_argument("--lang", choices=["en", "ja", "ru_ocs"], default="ru_ocs", help="Manual language (default: ja)")
    args = parser.parse_args()

    full_html = (
        f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS_STYLE}</style></head>'
        f'<body>{build_page1(args.lang)}{build_page2(args.lang)}{build_checklist(args.lang)}{build_page3(args.lang)}{build_page4(args.lang)}{build_page5(args.lang)}{build_page6(args.lang)}{build_page7(args.lang)}{build_page8(args.lang)}{build_page9(args.lang)}{build_page10(args.lang)}{build_page11(args.lang)}{build_page12(args.lang)}{build_page13(args.lang)}</body></html>'
    )
    HTML(string=full_html).write_pdf(args.output)
    print(f"Generated {args.output}")

if __name__ == "__main__":
    main()
