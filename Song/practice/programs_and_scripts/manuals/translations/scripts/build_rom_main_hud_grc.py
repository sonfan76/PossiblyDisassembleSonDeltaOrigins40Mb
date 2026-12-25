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
    "grc": {
        "p1_title": 'ΚΥΡΙΑ ΟΨΙΣ HUD, ΗΧΗΤΙΚΑ ΟΡΓΑΝΑ ΚΑΙ ΤΡΟΠΟΙ ΜΟΥΣΙΚΗΣ',
        "p1_sub": 'Δωδεκάφθογγος κύκλος Τόρου, τρεῖς θέσεις φθόγγων, 14 τρόποι μελῳδίας καὶ διαμελισμοῦ, στρῶμα PSG, ἠχώ, τύμπανα 808 καὶ ἁρμονία',
        "p1_badge": 'ΟΡΓΑΝΟΝ ΖΩΣΗΣ ΜΟΥΣΙΚΗΣ',
        "anat_hdr": 'Κύριος 12-φθογγος Τόρος καὶ διάγραμμα τοῦ ζῶντος HUD',
        "anat_badge": 'Τάξις ὄψεως· BOOK LARGE',
        "c1_t": '1. Ἡ ἄνω κεφαλίς',
        "c1_b": 'Ἀριθμὸς ἁρμονίας (01/60), ὄνομα ἁρμονίας, αἱρεθεῖσα θέσις <code>[GTR]</code>/<code>[PNO]</code>/<code>[PCM]</code>, μέση <code>[C]..[B]</code>, διαστήματα W/H.',
        "c2_t": '2. Δωδεκάφθογγος κύκλος Τόρου καὶ 16-μερὴς ταινία',
        "c2_b": 'Τόρος· οἱ ἐμμελεῖς φθόγγοι πορφυροῖ φαίνονται (ἐν κρούσει λάμποντες). Ταινία· ἡ 0 θέσις μέλαινα μέση + φαιὸς ζυγὸς πρὸ τοῦ 1ου δεσμοῦ, 12..15 ἡ τῆς ὀκτάβας συνέχεια.',
        "c3_t": '3. Πλαίσιον φθόγγων καὶ καταστάσεως',
        "c3_b": 'Ὄνομα αἱρεθέντος φθόγγου/κύματος, ὀκτάβα (1-7), μέτρον ὕψους Hz, τρόπος μουσικῆς <code>[POLY..ARP]</code>, τύμπανα 808 <code>[OFF..HMR]</code>.',
        "c4_t": '4. Ταινία στρωμάτων, ἁρμονίας καὶ ζώσης εἰσόδου I/O',
        "c4_b": 'Στρῶμα συμφωνίας PSG, ἠχὼ ἑκατέρωθεν, σημεῖον μονῆς/συζεύξεως, ὑπόμνημα κομβίων καὶ ἐπιγραφὴ κοινῆς ἐλευθερίας CC0.',
        "s1_hdr": '1. Τρεῖς θέσεις ἠχητικῶν ὀργάνων (κύκλῳ ἀμειβόμεναι τῷ PAD 1 A)',
        "s1_badge": "YM2612 FM + Z80 DAC",
        "s1_th": ['Σημεῖον HUD', 'Ὄργανον καὶ χαλκεία', 'Δύναμις, πλῆθος φθόγγων καὶ ζῶσα κυβέρνησις'],
        "s1_rows": [
            ("<code>[GTR]</code>", '<strong>1η θέσις FM (Κιθάρα / Μέλος)</strong>', 'Τετραπλοῦν ἠχητικὸν ὄργανον YM2612 FM (φθόγγοι 1–5). Πρόσοδος εἰς 40 ἐγχωρίους φθόγγους CC0 (<code>00..39</code>), 128 WOPN2 GM (<code>128..255</code>), ἕως 2.4 ἑκατ. <code>.tfi</code> (<code>512+</code>) καὶ 128 <code>USR</code> ἐν RAM. Ἰδία ὀκτάβα (<code>OCT: 1..7</code>) καὶ <code>GTR WARP</code>.'),
            ("<code>[PNO]</code>", '<strong>2α θέσις FM (Πλῆκτρα / Ὕδραυλις)</strong>', 'Αὐτόνομος θέσις YM2612 FM ἔχουσα ἴδιον φθόγγον, ὀκτάβαν (<code>OCT:1..7</code>) καὶ <code>PNO WARP</code>. Δείκνυσι τὴν σκιὰν τῶν μελάνων πλήκτρων ἐπὶ τῆς 16-μεροῦς ταινίας καὶ συμπράττει τῷ <code>[GTR]</code> ἐν <code>[DUAL]</code> / <code>[TRIPL]</code> / <code>[ARP]</code>.'),
            ("<code>[PCM]</code>", '<strong>Κυματώσεις Z80 ~37.6 kHz</strong>', 'Κατὰ περίοδον ἀκριβὲς ὄργανον Z80 DAC, ἠχοῦν 1,024-βύτων τετραπεριοδικὰ κύματα (<code>WAV 00..16</code> CC0 + ἔξωθεν ταμιεῖα <code>.wav</code> + 31 θέσεις <code>USR WAV</code> ἐν RAM). Ἀκριβῶς συμφωνεῖ τοῖς YM2612/PSG ἐν πᾶσι τοῖς 4 μέτροις ὕψους καὶ τῇ ἁρμονίᾳ Rameau 1726.'),
        ],
        "s2_hdr": '2. Πάντες 14 τρόποι μελῳδίας καὶ διαμελισμοῦ',
        "s2_badge": "PAD 2 &larr;/&rarr;",
        "s2_th": ['Σημεῖον τρόπου', 'Σύνθεσις φθόγγων καὶ ἐνέργεια ἐν τῇ κρούσει'],
        "s2_rows": [
            ("[POLY]", 'Τρίφωνος συμφωνία FM ἐπὶ ταῖς ὁδοῖς Ch 1–3 (ἐν <code>[PCM]</code> μονόφωνος κατὰ προτίμησιν).'),
            ("[LEGA]", 'Λεία ὀλίσθησις ὕψους ἑνὸς φθόγγου μεταξὺ ἐπαλλήλων κρούσεων (Portamento).'),
            ("[HARM]", 'Κύριον μέλος + σύμφωνος ὑποφθόγγος κατὰ τὴν ἁρμονίαν (<code>HARM INT</code>) + βαθὺς ὑποκτάβιος βαρύτονος.'),
            ("[DUAL]", 'Διπλοῦς χορός· συνάπτει <code>[GTR]</code> καὶ <code>[PNO]</code> ἅμα μετὰ λεπτοῦ παρατονισμοῦ ἑκατέρωθεν.'),
            ("[DUAL+]", 'Χρονικὴ ἄνθησις· πρῶτον ἠχεῖ <code>[GTR]</code>, εἶτα μετὰ 6 περιόδους (~100 ms) ἐπέρχεται <code>[PNO]</code>.'),
            ("[TRIPL]", 'Τριπλοῦς χορός· <code>[GTR]</code> + <code>[PNO]</code> + κῦμα Z80 <code>[PCM]</code> ἅμα πάντα συνηχεῖ.'),
            ("[TRPL+]", 'Τριβάθμιος ἄνθησις· <code>[GTR]</code> (0f) &rarr; <code>[PNO]</code> (+6f) &rarr; <code>[PCM]</code> (+12f).'),
            ("[P+ARP]", 'Κρατεῖ τρίφωνον συμφωνίαν ἐν <code>[GTR]</code>, διαμελίζον τὰ πιεζόμενα πλῆκτρα ἐν <code>[PNO]</code>.'),
            ("[D+ARP]", 'Διαμελίζει τοὺς κρουομένους φθόγγους διπλῷ ἤχῳ <code>[GTR]</code> + <code>[PNO]</code>.'),
            ("[T+ARP]", "Τριπλοῦς διαμελισμὸς κρούων πάσας τὰς τρεῖς θέσεις <code>[GTR]</code> + <code>[PNO]</code> + <code>[PCM]</code> καθ' ἕκαστον βῆμα."),
            ("[T+HRM]", 'Τριπλοῦς χορὸς πασῶν τῶν τριῶν θέσεων + αὐτόματος σύμφωνος φθόγγος + βαθὺς ὑποβαρύτονος.'),
            ("[TARPH]", 'Τριπλοῦς σύμφωνος διαμελισμὸς ἄγων τὰ βήματα μετὰ συμφωνίας ἐν πάσαις ταῖς τρισὶ θέσεσιν.'),
            ("[ARPH]", "Διαμελισμὸς μιᾶς θέσεως προστιθεὶς τὸ παρὸν διάστημα <code>HARM INT</code> καθ' ἕκαστον βῆμα."),
            ("[ARP]", 'Κοινὸς διαμελισμὸς μιᾶς θέσεως (<code>UP</code>, <code>DOWN</code>, <code>UP-DOWN</code>· ἡ ταχύτης ὁρίζεται τῷ Pad 2 Start).'),
        ],
        "s3_hdr": '3. Ὄργανον SN76489 PSG καὶ ἠχὼ ἑκατέρωθεν',
        "s3_badge": "MODE + PAD 2",
        "s3_th": ['Κυβέρνησις', 'Τρόποι καὶ ἠχητικοὶ κόσμοι'],
        "s3_rows": [
            ("<strong>Συμφωνία PSG</strong><br/><span class='sub-ctrl'>Mode + Pad 2 &larr;/&rarr;</span>", '11 στρώματα ἁρμονικῶν καὶ βαρέων· <code>OFF</code>, <code>-10</code>, <code>-20</code>, <code>DUO (-10/-20)</code>, <code>5TH (+7)</code>, <code>SUB+5TH</code>, <code>3RD:MDN</code>, <code>MDN+SUB</code>, <code>6TH:PRS</code>, <code>OCT:PRS</code>, <code>YNG:3+0</code>.'),
            ("<strong>Ἠχὼ ἑκατέρωθεν</strong><br/><span class='sub-ctrl'>Mode + Pad 2 &uarr;/&darr;</span>", '4 τρόποι ἐν ταῖς ὁδοῖς YM2612 Ch 4 (ἀριστερὰ <code>$80</code>) καὶ Ch 5 (δεξιὰ <code>$40</code>)· <code>DLY:OFF</code>, <code>DLY:CHOR</code> (διπλασιασμὸς ἑκατέρωθεν), <code>DLY:SLAP</code> (115/230 ms), <code>DLY:LONG</code> (215/430 ms).'),
        ],
        "s4_hdr": '4. Ῥυθμοὶ τυμπάνων 808 καὶ 80 διδασκαλίαι μεταβολῶν',
        "s4_badge": "GROOVE + PB/TR",
        "s4_th": ['Δύναμις', 'Ζῶσα συνοδεία καὶ ἀκολουθίαι μεταβάσεων'],
        "s4_rows": [
            ("<strong>6 ῥυθμοὶ Z80 808</strong><br/><span class='sub-ctrl'>Pad 2 Mode (Num +)</span>", 'Μεταβάλλει <code>[OFF]</code>, <code>[ROC]</code> (ῥυθμὸς 4/4), <code>[DOM]</code> (βαρὺς παλμός), <code>[FNK]</code> (φάνκ), <code>[GLP]</code> (καλπασμός), <code>[PNK]</code> (στρόβιλος), <code>[HMR]</code> (σφῦρα καὶ ἄκμων). Κράτησις 0.5 δευτ. σβέννυσιν εἰς <code>[OFF]</code>.'),
            ("<strong>80 διδασκαλίαι μελοποιοῦ</strong><br/><span class='sub-ctrl'>Pad 1 Σταυρὸς &uarr;/&darr;</span>", 'Εἰσάγει εἰς 20 πολυβαθμίους διδασκαλίας μεταβολῶν (<code>PB 01..20</code>) + 60 ἀλύσεις μεταβάσεων ἁρμονιῶν (<code>TR 21..80</code>). Τὰ <code>&larr;/&rarr;</code> προάγει κατὰ βαθμίδας καὶ συνδετικὰς συμφωνίας.'),
        ],
        "s5_hdr": '5. Ἁρμονία (Τεμπεραμέντον) καὶ μέτρον ὕψους',
        "s5_badge": "RAMEAU 1726 + HZ",
        "s5_th": ['Ὅροι ἁρμογῆς', 'Μέτρον ὕψους καὶ ἀρχαία διάταξις'],
        "s5_rows": [
            ("<strong>Rameau 1726 πρὸς 12-TET</strong><br/><span class='sub-ctrl'>Page 1 #12-13</span>", 'Συναρμόττει τοὺς ἀριθμοὺς F-Number YM2612, τοὺς διαιρέτας SN76489 καὶ τὰ βήματα Z80 DAC πρὸς τὴν κλασικὴν ἁρμονίαν τοῦ J.-Ph. Rameau 1726 (καθαρὰ δίτονα 5/4) ἢ τὴν νεωτέραν ἰσότονον διαίρεσιν.'),
            ("<strong>4 μέτρα ὕψους</strong><br/><span class='sub-ctrl'>Pad 2 Start (Num Ent)</span>", 'Παραχρῆμα ἀναρμόττει πάντα τὰ τρία ὄργανα· <code>440HZ</code> (κοινόν), <code>432HZ</code> (φυσικόν), <code>444HZ</code> (λαμπρόν) καὶ <code>415HZ</code> (ἀρχαῖον ὕψος· ἐν τῷ Rameau φαίνεται <code>R415HZ</code>).'),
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
    parser.add_argument("--lang", choices=sorted(TEXT.keys()), default="grc", help="Language code (en, ja)")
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
