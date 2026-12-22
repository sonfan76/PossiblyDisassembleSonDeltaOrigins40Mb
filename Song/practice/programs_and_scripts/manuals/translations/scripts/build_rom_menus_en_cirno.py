#!/usr/bin/env python3
"""
Settings Menu Reference Generator (Pages 1-4) for 12-Tone Torus Sega Genesis ROM
Generates menus_12_tone_torus_rom.pdf using WeasyPrint.
Supports --lang (en, ja)
"""

import argparse
from weasyprint import HTML

CSS_MENUS = """
@page { size: letter portrait; margin: 0.20in 0.30in; }
body { font-family: "Noto Sans CJK JP", "Liberation Sans", "DejaVu Sans", Arial, sans-serif; color: #0F172A; font-size: 7.7pt; line-height: 1.26; margin: 0; }
.hdr { width: 100%; border-collapse: collapse; border-bottom: 2.2px solid #0F172A; margin-bottom: 5px; }
.hdr td { padding-bottom: 2.5px; vertical-align: middle; }
.title { font-size: 12.2pt; font-weight: 900; letter-spacing: 0.02em; }
.sub-row { width: 100%; border-collapse: collapse; margin-top: 2px; }
.sub-row td { padding: 0; vertical-align: middle; }
.sub { font-size: 7.4pt; font-weight: 700; color: #475569; }
.badge { background: #1E1B4B; color: #FDE047; font-size: 7.1pt; font-weight: 800; padding: 2.5px 8px; border-radius: 4px; letter-spacing: 0.04em; border: 1px solid #FACC15; }
.pill-gold { background: #FACC15; color: #0F172A; font-family: "Liberation Mono", "DejaVu Sans Mono", monospace; font-size: 7.2pt; font-weight: 900; padding: 1.5px 6px; border-radius: 3px; border: 1px solid #854D0E; letter-spacing: 0.03em; }
.pill-silver { background: #E2E8F0; color: #1E293B; font-family: "Liberation Mono", "DejaVu Sans Mono", monospace; font-size: 7.0pt; font-weight: 800; padding: 1.5px 5px; border-radius: 3px; border: 1px solid #94A3B8; margin-left: 3px; }

/* Sonic Gold-and-Navy Menu Access Header Box */
.sonic-nav {
  background: #FEFCE8;
  border: 1.6px solid #EAB308;
  border-radius: 6px;
  padding: 5px 8px;
  margin-bottom: 6px;
}
.sonic-nav-bar {
  background: #1E1B4B;
  color: #FDE047;
  font-weight: 900;
  font-size: 8.2pt;
  letter-spacing: 0.04em;
  padding: 3px 7px;
  border-radius: 4px;
  margin-bottom: 4px;
  border-bottom: 1.5px solid #FACC15;
}
.sonic-nav-bar span.tabs {
  float: right;
  font-family: "Liberation Mono", "DejaVu Sans Mono", monospace;
  font-size: 7.2pt;
  color: #FFFFFF;
}
table.nav-tbl { width: 100%; border-collapse: collapse; font-size: 7.3pt; }
table.nav-tbl th { background: #FEF08A; color: #1E1B4B; border: 1px solid #CA8A04; padding: 2px 5px; text-align: left; font-weight: 800; }
table.nav-tbl td { background: #FFFFFF; border: 1px solid #E2E8F0; padding: 2px 5px; vertical-align: middle; }
table.nav-tbl td.c1 { background: #F5F3FF; }

/* Settings Page Cards */
.menu-card {
  border: 1.4px solid #CA8A04;
  border-radius: 6px;
  padding: 5.5px 7.5px;
  margin-bottom: 6px;
  background: #FFFFFF;
}
.menu-hdr {
  background: #1E1B4B;
  color: #FDE047;
  font-size: 8.4pt;
  font-weight: 900;
  letter-spacing: 0.03em;
  padding: 2.5px 7px;
  border-radius: 4px;
  margin-bottom: 4px;
}
.menu-hdr span.tag {
  float: right;
  font-family: "Liberation Mono", "DejaVu Sans Mono", monospace;
  font-size: 6.9pt;
  font-weight: 900;
  background: #FDE047;
  color: #1E1B4B;
  padding: 0.5px 6px;
  border-radius: 3px;
}
table.set-tbl { width: 100%; border-collapse: collapse; font-size: 7.15pt; }
table.set-tbl th { background: #FEF9C3; color: #1E1B4B; border: 1px solid #CA8A04; padding: 2.3px 4.5px; text-align: left; font-weight: 800; }
table.set-tbl td { border: 1px solid #CBD5E1; padding: 1.85px 4.5px; vertical-align: top; }
table.set-tbl tr:nth-child(even) td { background: #FAFAFA; }
table.set-tbl tr.hi td { background: #F5F3FF; }

/* Page 2 (MIDI + Deep Dive) tuned to ~98% fill */
table.set-tbl-p2 { width: 100%; border-collapse: collapse; font-size: 8.1pt; line-height: 1.35; }
table.set-tbl-p2 th { background: #FEF9C3; color: #1E1B4B; border: 1px solid #CA8A04; padding: 3.8px 6px; text-align: left; font-weight: 800; }
table.set-tbl-p2 td { border: 1px solid #CBD5E1; padding: 3.4px 6px; vertical-align: top; }
table.set-tbl-p2 tr:nth-child(even) td { background: #FAFAFA; }
table.set-tbl-p2 tr.hi td { background: #F5F3FF; }

/* Page 3 (PAGE 3 + INST TAB) calibrated to exact ~99% 1-page fill */
table.set-tbl-p3 { width: 100%; border-collapse: collapse; font-size: 7.65pt; line-height: 1.29; }
table.set-tbl-p3 th { background: #FEF9C3; color: #1E1B4B; border: 1px solid #CA8A04; padding: 2.9px 5.5px; text-align: left; font-weight: 800; }
table.set-tbl-p3 td { border: 1px solid #CBD5E1; padding: 2.65px 5.5px; vertical-align: top; }
table.set-tbl-p3 tr:nth-child(even) td { background: #FAFAFA; }
table.set-tbl-p3 tr.hi td { background: #F5F3FF; }

code { font-family: "Liberation Mono", "DejaVu Sans Mono", monospace; font-size: 6.7pt; background: #F1F5F9; border: 1px solid #CBD5E1; padding: 0 2.5px; border-radius: 2px; font-weight: 700; }
.pb { page-break-before: always; }
.callout { background: #F8FAFC; border-left: 3.5px solid #1E1B4B; border-top: 1px solid #CBD5E1; border-right: 1px solid #CBD5E1; border-bottom: 1px solid #CBD5E1; padding: 4.5px 8px; border-radius: 0 4px 4px 0; font-size: 7.35pt; margin-top: 5px; }
"""

TEXT = {
    "en": {
        "p1_title": "SETTINGS MENU &amp; WORKSTATION CONFIGURATION (PAGES 1&ndash;4)",
        "p1_sub": "PAGE 1 (Audio &amp; Synthesis), PAGE 2 (MIDI), PAGE 3 (Links &amp; Run) &amp; INST",
        "p1_badge": "SETTINGS REFERENCE A",
        "sonic_bar": "SONIC-STYLE SETTINGS OVERLAY &mdash; HOW TO OPEN, NAVIGATE &amp; EXIT",
        "nav_th": ["Menu Action", "Sega Genesis (Pad 1)", "BlastEm / Kega Key", "Navigation Behavior"],
        "nav_rows": [
            ("<strong>Open / Close Menu</strong>", "<strong>Mode + Start</strong>", "<strong>F + Enter</strong>", "<strong>Hold Mode first, then press Start</strong> (<code>F</code> then <code>Enter</code>) to toggle the Settings Overlay without triggering a Scale Run."),
            ("<strong>Quick Exit Menu</strong>", "<strong>B</strong> or <strong>C</strong> <em>(or EXIT MENU)</em>", "<strong>S</strong> or <strong>D</strong>", "Immediately closes the Settings Overlay and returns to your active screen (unless inside a sub-editor)."),
            ("<strong>Move Row / Tab Bar</strong>", "<strong>&uarr; / &darr;</strong> <em>(D-Pad Up/Down)</em>", "<strong>&uarr; / &darr;</strong> <em>(Arrow Keys)</em>", "Moves the <code>&gt;</code> cursor up/down through rows; pressing <strong>&uarr;</strong> from Row 01 highlights the top <strong>Tab Bar</strong> (<code>PAGE 1..INST</code>)."),
            ("<strong>Switch Tab / Edit</strong>", "<strong>&larr; / &rarr;</strong> <em>(D-Pad L/R)</em>", "<strong>&larr; / &rarr;</strong> <em>(Arrow Keys)</em>", "On the top <strong>Tab Bar</strong>, switches between <code>PAGE 1</code>, <code>PAGE 2</code>, <code>PAGE 3</code>, and <code>INST</code>. On any row, cycles parameter values."),
            ("<strong>Live Slot Cycle</strong>", "<strong>A</strong> <em>(Tap)</em>", "<strong>A</strong>", "Cycles <code>[GTR]</code> &rarr; <code>[PNO]</code> &rarr; <code>[PCM]</code> live while keeping Settings open (when <code>MENU A BTN: SLOT CYCLE</code>)."),
        ],
        "p1_card_hdr": "PAGE 1 &mdash; HARMONY, ARP, TIMING, TEMPERAMENT, VISUALS &amp; CONTROLS (22 SETTINGS)",
        "p1_th": ["#", "Setting Label", "Selectable Values &amp; Default", "Musical &amp; Hardware Function"],
        "p1_rows": [
            ("01", "HARM INT", "3RD (+2) [def], 2ND (+1), 4TH (+3), 5TH (+4), 6TH (+5), 7TH (+6), OCTAVE (+7), SUB OCT (-7)", "Scale-degree interval added above root in [HARM], [T+HRM], [ARPH], and [TARPH] modes.", False),
            ("02", "ARP PATTERN", "UP (1-2-3) [def], DOWN (3-2-1), UP-DOWN, RANDOM", "Note sequence order when holding chords in any Arpeggiator play mode.", False),
            ("03", "VOICE DETUNE", "OFF [def], SUBTLE (+1), CHORUS (+2), WIDE (+4), THICK (+6), DETUNE (+8), FAT (+12)", "F-Number pitch spread across doubled voices in [DUAL]/[TRIPL] for analog chorus warmth.", False),
            ("04", "AUTO VIBRATO", "OFF [def], LIGHT (1), MEDIUM (2), DEEP (3), WHAMMY (4)", "Automatic pitch vibrato applied to held notes even without holding Pad 1 Mode.", False),
            ("05", "LFO VIBRATO", "NORM (5.5HZ) [def], OFF, SLOW (3.98HZ), MED (6.02HZ), FAST (8.06HZ), TREMOLO", "Sets YM2612 global hardware LFO clock &amp; depth used by Pad 1 Mode whammy &amp; patch AMS/FMS.", False),
            ("06", "RING CHIME", "OFF [def], 5TH (+7), OCT (+12), 4TH (+5), MAJ3 (+4), MIN3 (+3), SUB (-12)", "Adds a harmonic FM chime voice above/below played notes across multi-channel modes.", False),
            ("07", "PCM DELAY", "OFF [def], SHORT (4F), MED (8F), LONG (14F), SLAP (20F)", "Z80 DAC echo tap feedback delay (in 60Hz frames) on [PCM] wavetable notes.", False),
            ("08", "PCM PRIO", "LAST-NOTE [def], HIGH-NOTE, LOW-NOTE", "Note-stealing rule for monophonic Z80 DAC [PCM] channel when multiple keys overlap.", False),
            ("09", "PCM TUNE K", "206 (NTSC) [def] .. 204 (PAL) (190..225)", "Fine clock calibration constant (K) locking Z80 DAC sample rate to YM2612/PSG pitch.", False),
            ("10", "PAL 60HZ", "AUTO (60HZ) [def], FORCE 60HZ, NATIVE 50HZ", "Compensates VBlank timers &amp; pitch tables on 50Hz PAL Mega Drive consoles.", False),
            ("11", "STEREO PAN", "CENTER (L+R) [def], WIDE (L/R), PING-PONG, AUTO-PAN", "YM2612 hard-L/R/Center channel panning across polyphonic voices &amp; stereo delay.", False),
            ("12", "TEMPERAMENT", "EQUAL 12-TET [def], RAMEAU 1726", "Switches between modern 12-Tone Equal Temperament and Jean-Philippe Rameau's 1726 meantone/well temperament.", True),
            ("13", "TEMP KEY", "FIXED C [def], FOLLOW ROOT", "Locks Rameau 1726 pure thirds to C major/minor or shifts the wolf-fifth tuning center with active Root Key.", False),
            ("14", "ROOT COLOR", "STRIP [def], TORUS+STRIP, OFF", "Controls whether the active tonic root key highlights in gold/accent on the Torus ring &amp; bottom strip.", False),
            ("15", "VISUAL MODE", "BOOK LARGE [def], BOOK MEDIUM, BOOK SMALL, CLASSIC BLKS", "Main screen Torus &amp; strip geometry layout (large compendium ring vs. compact blocks).", False),
            ("16", "NUT BAR", "SIDES+ACROSS [def], ACROSS ONLY, SIDES ONLY, OFF", "Draws the fret-0 nut line borders on the Torus strip and fretboard visualizations.", False),
            ("17", "GTR WARP", "OFF (CLEAN) [def], MYST (OP2), ALIEN (OP4), DRIFT (LFO)", "Live YM2612 operator modulation warp applied to [GTR] FM patches in real time.", True),
            ("18", "PNO WARP", "OFF (CLEAN) [def], MYST (OP2), ALIEN (OP4), DRIFT (LFO)", "Live YM2612 operator modulation warp applied to [PNO] FM patches in real time.", False),
            ("19", "SCALE ORDER", "BOOK (DEFAULT) [def], BURIED (MID), BRIGHT-&gt;DARK", "Reorders the 60 scales (compendium order vs. buried/bright-to-dark modal brightness).", False),
            ("20", "MENU A BTN", "SLOT CYCLE [def], PLAY NOTE", "Sets whether tapping Pad 1 A while inside Settings cycles [GTR]/[PNO]/[PCM] or auditions Degree -3.", False),
            ("21", "P1 A/B/C", "CONTROL [def], 3 NOTES (-3)", "Switches Pad 1 A/B/C between utility shortcuts (Slot/Key/Bend) and Scale Degrees -3, -2, -1 below X.", True),
            ("22", "EXT INST", "N/A (CC0) [def] / ROM / WOPN / TFI", "Selects external WOPN2 or TFI instrument banks compiled into extended ROM tiers.", False),
        ],
        "p1_callout": "<strong>Quick Reset &amp; Exit Footer:</strong> Rows 23&ndash;24 at the bottom of Page 1 provide <strong><code>[RESET ALL]</code></strong> (press <code>&larr;/&rarr;</code> to restore all factory defaults across Pages 1&ndash;3) and <strong><code>[EXIT MENU]</code></strong>.",
        "p2_title": "SETTINGS MENU &mdash; PAGE 2 (MIDI, SUSTAIN, GM MULTI &amp; SCALE DETECT)",
        "p2_sub": "MIDI Routing, General MIDI Multi-Timbral Controls &amp; Scale Detector Launcher",
        "p2_badge": "SETTINGS REFERENCE B",
        "p2_card1_hdr": "PAGE 2 &mdash; THEME, MIDI ROUTING, SUSTAIN, GM MULTI &amp; SCALE DETECTOR (15 ROWS)",
        "p2_th1": ["#", "Setting Label", "Selectable Values &amp; Default", "MIDI &amp; Display Behavior"],
        "p2_rows": [
            ("01", "COLOR THEME", "STUDIO [def], GRIMOIRE, MIDNIGHT, EMERALD, AMBER, CYBER, MONO, INVERT", "Switches the 8-palette VDP CRAM color scheme across all screens &amp; HUD borders.", False),
            ("02", "MIDI MODE", "SYNTH (14) [def], 5-VOICE POLY, GM MULTI", "SYNTH (14): routes MIDI through active Play Mode; 5-VOICE: fixed 5-voice FM; GM MULTI: 16-ch independent patches/bends (ideal for MIDI guitars).", True),
            ("03", "MIDI KEYS", "CHROMATIC [def], SCALE LOCK, WHITE-&gt;SCALE", "CHROMATIC: 1:1 MIDI pitch; SCALE LOCK: quantizes incoming notes to active scale; WHITE-&gt;SCALE: maps white keys C..B to scale degrees 1..7.", False),
            ("04", "PORT 2 MODE", "AUTO [def], MIDI LOCKED, JOYPAD ONLY", "Set MIDI LOCKED when using hardware DE-9 MIDI adapters on Port 2 so resting nibbles never trigger false pad presses.", True),
            ("05", "MIDI SUSTAIN", "OFF [def], HOLD (CC64), SOSTENUTO, LATCH 1-NOTE, LATCH CHORD, LATCH ADD, TOGGLE", "7 sustain/latch engines controlled by MIDI CC64 pedal (or auto-latch without a pedal).", False),
            ("06", "LATCH CAP", "125 (720F) [def] .. 15 (90F) / INF", "Safety auto-release timeout (in 60Hz frames; 720F = 12s) for latched MIDI notes.", False),
            ("07", "SUS HUD", "AUTO (MIDI) [def], ALWAYS SHOW, HIDDEN", "Displays active sustain/latch badge &amp; countdown bar on the main HUD.", False),
            ("08", "MIDI CHAN", "ALL (OMNI) [def], CH 01 .. CH 16", "Filters incoming MIDI channel (ignored in GM MULTI mode, which listens on all 16 channels).", False),
            ("09", "GM PATCH SRC", "AUTO WOPN/CC0 [def], WOPN BANK, CC0 BUILT-IN", "Chooses whether MIDI Program Change messages load WOPN2 GM patches or built-in CC0 FM presets.", False),
            ("10", "GM BANK", "WOPN (128) [def], XG / GS EXTENDED", "Selects the General MIDI bank mapping used for Program Change messages.", False),
            ("11", "GM DRUMS 10", "ON (808/PSG) [def], OFF (MELODIC)", "Routes MIDI Channel 10 percussion notes to the Z80 808 PCM + SN76489 noise drum kit.", False),
            ("12", "GM CC7/CC10", "ON (VOL+PAN) [def], VOL ONLY, PAN ONLY, OFF", "Enables real-time MIDI CC7 (Channel Volume TL scaling) and CC10 (Stereo L/C/R Panning).", False),
            ("13", "MIDI VELOCITY", "ON (DYNAMIC) [def], FIXED (MAX 127)", "Scales YM2612 carrier TL attenuation dynamically from incoming MIDI note-on velocity.", False),
            ("14", "SECRET ROW 23", "` (OFF) [def] / [*] / [+] / [-]", "Hidden Easter egg at bottom of Page 2: enables 30Hz/15Hz Mandolin X-Y-Z tremolo strumming!", True),
            ("15", "[SCALE DETECT]", "[PRESS L/R]", "Launches the 4-Wall 128-MIDI Pinwheel Live Riff &amp; Chord Scale Detector screen.", True),
        ],
        "p2_card2_hdr": "MIDI SUSTAIN MODES &amp; GM MULTI-TIMBRAL ROUTING GUIDE (PAGE 2 DEEP DIVE)",
        "p2_th2": ["MIDI Feature", "How It Works in Live Play"],
        "p2_deep_rows": [
            ("<strong><code>HOLD (CC64)</code> &amp; <code>SOSTENUTO</code></strong>", "<code>HOLD</code> sustains all notes until CC64 pedal release; <code>SOSTENUTO</code> sustains only notes already held when CC64 is pressed, leaving new melody notes dry.", False),
            ("<strong><code>LATCH 1-NOTE</code> / <code>CHORD</code> / <code>ADD</code></strong>", "Holds notes hands-free without a sustain pedal: <code>1-NOTE</code> latches a single drone; <code>CHORD</code> replaces the latched chord on each new attack; <code>ADD</code> stacks up to 5 voices; <code>TOGGLE</code> flips individual notes on/off per press.", True),
            ("<strong><code>GM MULTI</code> (16-Channel)</strong>", "Assigns independent YM2612/PSG/PCM voices, pitch bends, CC7 volume, and CC10 pan across MIDI Channels 1&ndash;16&mdash;built for 6-string MIDI guitars (Ch 1&ndash;6) and multi-track sequencers.", False),
            ("<strong>Secret Row 23 Mandolin</strong>", "Scroll past Row 13 on Page 2 to reach Row 23 (<code>` / [*] / [+] / [-]</code>) to activate rapid 30Hz/15Hz Mandolin tremolo picking on Pad 1 <code>X/Y/Z</code>!", True),
        ],
        "p3_title": "SETTINGS MENU &mdash; PAGE 3 (LINKS, ATLAS &amp; RUN) &amp; PAGE 4 (INST TAB)",
        "p3_sub": "Hardware Console Links, Guitar Atlas Display, Scale Run Sequencer &amp; Rolling Instrument Wheels",
        "p3_badge": "SETTINGS REFERENCE C",
        "p3_card1_hdr": "PAGE 3 &mdash; HARDWARE LINKS, GUITAR ATLAS DISPLAY &amp; SCALE RUN SEQUENCER (19 ROWS)",
        "p3_th1": ["#", "Setting Label", "Selectable Values &amp; Default", "Link, Fretboard &amp; Sequencer Function"],
        "p3_rows": [
            ("01", "NUT COLOR", "GREY [def], WHITE, GOLD, BONE, BLACK", "Sets the fret-0 nut bar color on both the Torus strip and Vertical Guitar Atlas.", False),
            ("02", "ROOT STEP", "DEFAULT (6/1) [def], +1 SEMITONE, +7 FIFTH, +5 FOURTH", "Sets how far Pad 1 B advances the tonic root key (6-key circle vs. chromatic/circle-of-fifths steps).", False),
            ("03", "LINK ROLE", "OFF (SOLO) [def], MASTER (TX), MASTER UNISON, SLAVE (RX)", "Configures Dual-Genesis 11-voice polyphony (Voices 1-5 Master, 6-11 Slave) or Unison stereo mirror.", True),
            ("04", "LINK SOURCE", "MIDI ONLY [def], ALL (MIDI+PAD)", "Chooses whether only MIDI IN notes overflow to the Slave Genesis or both MIDI and Pad 1/2 notes.", False),
            ("05", "PORT 1 MODE", "AUTO (TAP) [def], STANDARD, TEAM PLAYER", "Enables Sega Team Player 4-port multitap on Port 1 (Sub-Port 1A = Pad 1, Sub-Port 1B = Pad 2).", False),
            ("06", "EXP PORT LINK", "OFF (DEFAULT) [def], ON (EXT SERIAL)", "Enables serial link TX/RX over the Genesis Model 1 rear DE-9 EXT port.", False),
            ("07", "FRETBOARD", "FLAT [def], SCALLOPED", "Toggles standard flat woodgrain vs. Yngwie-style scalloped fret shading on Guitar Atlas.", False),
            ("08", "PIANO KEYS", "CLASSIC [def], CLEAR KEYS, ALL BLACK", "Sets the 2-octave top piano roll key color style on the Vertical Guitar Atlas.", False),
            ("09", "FRET COLOR", "AUTO (WOOD) [def], ROSEWOOD, EBONY, SCALE TINT", "Chooses fretboard woodgrain palette or 3-octave color-coded scale tinting.", False),
            ("10", "PLAY HILITE", "WHITE FLASH [def], GOLD GLOW, INVERT", "Highlight style when live played notes flash across the fretboard and piano roll.", False),
            ("11", "NOTE MATCH", "ALL OCTAVES [def], EXACT PITCH", "Lights every octave of a played note across all 24 frets vs. only the exact concert MIDI pitch.", False),
            ("12", "SCALE DOTS", "SHOW SCALE [def], BLIND (HIDDEN)", "Hides scale dots on Guitar Atlas for blind fretboard visualization &amp; ear-training drills.", False),
            ("13", "FRET NUMS", "OCTAVE SHADE [def], ALL WHITE, ALL GREY, HIDDEN", "Controls the 3-tier octave-shaded fret number column (0..24) alongside the neck.", False),
            ("14", "SCALE RUN", "UP-DOWN (1-8) [def], UP (1-8), DOWN (8-1), 3-NOTE SEQ, 4-NOTE SEQ, PEDAL TONE, ARPEGGIO, RANDOM", "Melodic pattern played when pressing Pad 1 Start (Enter) or triggering a Scale Run.", True),
            ("15", "RUN SPEED", "NORMAL (11F) [def], FAST (6F), SHRED (4F), MED (15F), SLOW (22F)", "Step rate (in 60Hz frames per note) for the Scale Run Sequencer.", False),
            ("16", "RUN OCTAVES", "1 OCT (+1) [def], 2 OCT (+2), 3 OCT (+3), ROOT ONLY", "Number of octaves spanned by the Scale Run Sequencer.", False),
            ("17", "RUN LOOP", "ONCE (1X) [def], LOOP (INF), PING-PONG", "Plays the scale run once or loops continuously until Start is pressed again.", False),
            ("18", "RUN GATE", "LEGATO (100) [def], FULL (90%), MED (70%), STACCATO (45%)", "Note gate duration percentage between consecutive Scale Run steps.", False),
            ("19", "RUN START", "FOLLOW (LOCK) [def], C FIXED, MIDI TRIGGER", "Visible when LINK ROLE is OFF: locks Scale Run starting pitch to active Root Key or fixed C.", False),
        ],
        "p3_card2_hdr": "PAGE 4 (INST TAB) &mdash; 3 ROLLING INSTRUMENT WHEELS &amp; SUB-SCREEN LAUNCHERS",
        "p3_card2_intro": "Displays three independent rolling drum wheels for <strong><code>GTR</code></strong> (FM Slot 1), <strong><code>PNO</code></strong> (FM Slot 2), and <strong><code>PCM</code></strong> (Z80 DAC Wavetable Slot 3) plus two full-screen mode launchers at the bottom:",
        "p3_th2": ["Control / Row", "Hardware / Key", "Action Inside INST Tab"],
        "p3_inst_rows": [
            ("<strong>Select Wheel / Launcher</strong>", "<code>&uarr; / &darr;</code> (Arrows)", "Moves focus between <strong><code>GTR</code></strong>, <strong><code>PNO</code></strong>, <strong><code>PCM</code></strong>, <strong><code>GUITAR ATLAS</code></strong>, and <strong><code>FM SYNTH ED / WAV SYNTH ED</code></strong>.", False),
            ("<strong>Scroll Patches / Waves</strong>", "<code>&larr;/&rarr;</code> (+<code>A</code> / <code>Mode</code>)", "<strong><code>&larr;/&rarr;</code>:</strong> &plusmn;1 patch/wave &bull; <strong><code>A+&larr;/&rarr;</code>:</strong> &plusmn;10 &bull; <strong><code>Mode+&larr;/&rarr;</code>:</strong> &plusmn;100 &bull; <strong><code>A+Mode+&larr;/&rarr;</code>:</strong> &plusmn;1,000 (auditions immediately).", True),
            ("<strong>Per-Slot Octave</strong>", "Pad 2 <code>&uarr;/&darr;</code> (<code>Num / / 8</code>)", "Sets independent default octave (<code>OCT:1</code>&ndash;<code>OCT:7</code>) for the highlighted <code>GTR</code>, <code>PNO</code>, or <code>PCM</code> slot.", False),
            ("<strong>Launch Sub-Screens</strong>", "<code>&larr;/&rarr;</code> on Bottom Rows", "<strong><code>GUITAR ATLAS [PRESS L/R]</code></strong> toggles between 24-Fret Guitar Atlas and Torus View; <strong><code>FM SYNTH ED / WAV SYNTH ED</code></strong> opens the 4-Op FM Editor (when <code>GTR</code>/<code>PNO</code> active) or 1,024-Sample WAV Editor (when <code>PCM</code> active).", True),
        ],
    },
    "en_cirno": {
        "p1_title": 'Settings Menus &amp; Workstation Setup (PAGES 1&ndash;4)',
        "p1_sub": 'PAGE 1 (Sound &amp; Synth), PAGE 2 (MIDI), PAGE 3 (Link &amp; Auto-Play) &amp; INST',
        "p1_badge": 'Settings Reference A',
        "sonic_bar": 'Sonic-Style Settings Overlay &mdash; Opening, Navigation &amp; Exiting',
        "nav_th": ['Menu Action', 'Genesis Hardware (Pad 1)', 'BlastEm / Kega Keys', 'How Navigation Works'],
        "nav_rows": [
            ('<strong>Open / Close Menu</strong>', "<strong>Mode + Start</strong>", "<strong>F + Enter</strong>", 'Hold <strong>Mode first, then hit Start</strong> (<code>F</code> then <code>Enter</code>) to pop open or close the Settings overlay without triggering scale playback!'),
            ('<strong>Quick Exit</strong>', '<strong>B</strong> or <strong>C</strong> <em>(or EXIT MENU)</em>', '<strong>S</strong> or <strong>D</strong>', 'Slams the Settings overlay shut immediately and jumps back to your active screen (except while inside sub-editors).'),
            ('<strong>Move Row / Tab</strong>', '<strong>&uarr; / &darr;</strong> <em>(D-Pad Up/Down)</em>', '<strong>&uarr; / &darr;</strong> <em>(Arrow Keys)</em>', 'Zips the <code>&gt;</code> cursor up and down across rows! Pressing <strong>&uarr;</strong> from Row 01 highlights the top <strong>Tab Bar</strong> (<code>PAGE 1..INST</code>).'),
            ('<strong>Switch Tab / Value</strong>', '<strong>&larr; / &rarr;</strong> <em>(D-Pad Left/Right)</em>', '<strong>&larr; / &rarr;</strong> <em>(Arrow Keys)</em>', 'Flips between <code>PAGE 1</code>, <code>PAGE 2</code>, <code>PAGE 3</code>, and <code>INST</code> when the top <strong>Tab Bar</strong> is selected, or cycles option values on any setting row!'),
            ('<strong>Quick Slot Cycle</strong>', '<strong>A</strong> <em>(Tap)</em>', "<strong>A</strong>", 'Cycles <code>[GTR]</code> &rarr; <code>[PNO]</code> &rarr; <code>[PCM]</code> right inside Settings (when <code>MENU A BTN: SLOT CYCLE</code> is active)!'),
        ],
        "p1_card_hdr": 'PAGE 1 &mdash; Harmony, Arpeggio, Timing, Tuning, Display &amp; Controls (All 22 Items)',
        "p1_th": ["#", 'Setting Label', 'Selectable Values &amp; Default [def]', 'Musical &amp; Hardware Function'],
        "p1_rows": [
            ("01", "HARM INT", "3RD (+2) [def], 2ND (+1), 4TH (+3), 5TH (+4), 6TH (+5), 7TH (+6), OCTAVE (+7), SUB OCT (-7)", 'Scale-degree interval stacked above your root note in [HARM], [T+HRM], [ARPH], and [TARPH] modes!', False),
            ("02", "ARP PATTERN", "UP (1-2-3) [def], DOWN (3-2-1), UP-DOWN, RANDOM", 'Note playback order when holding chords in arpeggiator articulations.', False),
            ("03", "VOICE DETUNE", "OFF [def], SUBTLE (+1), CHORUS (+2), WIDE (+4), THICK (+6), DETUNE (+8), FAT (+12)", 'Micro-pitch F-Number offset in [DUAL]/[TRIPL] layered modes for super-thick analog-chorus shimmer!', False),
            ("04", "AUTO VIBRATO", "OFF [def], LIGHT (1), MEDIUM (2), DEEP (3), WHAMMY (4)", 'Automatic pitch vibrato depth applied to sustained notes without holding Pad 1 Mode.', False),
            ("05", "LFO VIBRATO", "NORM (5.5HZ) [def], OFF, SLOW (3.98HZ), MED (6.02HZ), FAST (8.06HZ), TREMOLO", 'YM2612 hardware LFO speed and depth used by Pad 1 Mode wah and patch AMS/FMS settings.', False),
            ("06", "RING CHIME", "OFF [def], 5TH (+7), OCT (+12), 4TH (+5), MAJ3 (+4), MIN3 (+3), SUB (-12)", 'Stacks sparkling harmonic FM chime voices above or below played notes in multi-channel articulations!', False),
            ("07", "PCM DELAY", "OFF [def], SHORT (4F), MED (8F), LONG (14F), SLAP (20F)", 'Z80 DAC echo delay time (measured in 60Hz frames) for [PCM] wavetable playback.', False),
            ("08", "PCM PRIO", "LAST-NOTE [def], HIGH-NOTE, LOW-NOTE", 'Note-priority rule when overlapping keys hit the monophonic Z80 DAC [PCM] channel.', False),
            ("09", "PCM TUNE K", "206 (NTSC) [def] .. 204 (PAL) (190..225)", 'Fine-tuning clock constant (K) that locks the Z80 DAC sample rate dead-on with YM2612/PSG pitch!', False),
            ("10", "PAL 60HZ", "AUTO (60HZ) [def], FORCE 60HZ, NATIVE 50HZ", 'Adjusts VBlank timers and pitch lookup tables for 50Hz PAL Mega Drive consoles.', False),
            ("11", "STEREO PAN", "CENTER (L+R) [def], WIDE (L/R), PING-PONG, AUTO-PAN", 'YM2612 stereo panning spread for polyphonic voices and stereo delay taps!', False),
            ("12", "TEMPERAMENT", "EQUAL 12-TET [def], RAMEAU 1726", "Flips between modern 12-Tone Equal Temperament (12-TET) and Jean-Philippe Rameau's 1726 Baroque tuning!", True),
            ("13", "TEMP KEY", "FIXED C [def], FOLLOW ROOT", "Anchors Rameau 1726's pure thirds to C Major/Minor or tracks your active Root Key.", False),
            ("14", "ROOT COLOR", "STRIP [def], TORUS+STRIP, OFF", 'Controls where the active tonic (root note) lights up on the Torus ring and bottom strip.', False),
            ("15", "VISUAL MODE", "BOOK LARGE [def], BOOK MEDIUM, BOOK SMALL, CLASSIC BLKS", 'Main-screen Torus ring &amp; strip layout geometry (Large Ring view vs. Compact view).', False),
            ("16", "NUT BAR", "SIDES+ACROSS [def], ACROSS ONLY, SIDES ONLY, OFF", 'Draws a crisp border around Fret 0 (the nut bar) on the Torus strip and fingerboard views.', False),
            ("17", "GTR WARP", "OFF (CLEAN) [def], MYST (OP2), ALIEN (OP4), DRIFT (LFO)", 'Real-time YM2612 operator modulation warp applied to the [GTR] FM patch slot!', True),
            ("18", "PNO WARP", "OFF (CLEAN) [def], MYST (OP2), ALIEN (OP4), DRIFT (LFO)", 'Real-time YM2612 operator modulation warp applied to the [PNO] FM patch slot!', False),
            ("19", "SCALE ORDER", "BOOK (DEFAULT) [def], BURIED (MID), BRIGHT-&gt;DARK", 'Reorders all 60 scales (Curriculum order / Embedded order / Bright-to-Dark modal brightness).', False),
            ("20", "MENU A BTN", "SLOT CYCLE [def], PLAY NOTE", 'Picks whether tapping Pad 1 A inside Settings cycles [GTR]/[PNO]/[PCM] or auditions scale degree -3.', False),
            ("21", "P1 A/B/C", "CONTROL [def], 3 NOTES (-3)", 'Flips Pad 1 A/B/C between utility controls (Slot/Root/Bend) or extra scale degrees -3, -2, -1 below X!', True),
            ("22", "EXT INST", "N/A (CC0) [def] / ROM / WOPN / TFI", 'Selects external WOPN2 or TFI soundbanks packed into extended ROM tiers.', False),
        ],
        "p1_callout": '<strong>Master Reset &amp; Exit Footer:</strong> Rows 23–24 at the bottom of Page 1 give you <strong><code>[RESET ALL]</code></strong> (tap <code>&larr;/&rarr;</code> to snap all Page 1–3 settings back to factory defaults!) and <strong><code>[EXIT MENU]</code></strong>.',
        "p2_title": 'Settings Menu &mdash; PAGE 2 (MIDI, Sustain, GM Multi &amp; Scale Detect)',
        "p2_sub": 'MIDI Routing, GM Multi-Timbral Control &amp; Live Scale Detector Launcher',
        "p2_badge": 'Settings Reference B',
        "p2_card1_hdr": 'PAGE 2 &mdash; Color Themes, MIDI Routing, Sustain, GM Multi &amp; Scale Detect (All 15 Rows)',
        "p2_th1": ["#", 'Setting Label', 'Selectable Values &amp; Default [def]', 'MIDI &amp; Display Behavior'],
        "p2_rows": [
            ("01", "COLOR THEME", "STUDIO [def], GRIMOIRE, MIDNIGHT, EMERALD, AMBER, CYBER, MONO, INVERT", 'Cycles through 8 VDP CRAM color palettes for the entire screen and HUD borders!', False),
            ("02", "MIDI MODE", "SYNTH (14) [def], 5-VOICE POLY, GM MULTI", 'SYNTH (14): routes through your active articulation / 5-VOICE: dedicated 5-voice poly FM / GM MULTI: 16 independent channels &amp; bends (unbeatable for MIDI guitars!).', True),
            ("03", "MIDI KEYS", "CHROMATIC [def], SCALE LOCK, WHITE-&gt;SCALE", 'CHROMATIC: 1:1 semitones / SCALE LOCK: snaps incoming notes straight to your active scale / WHITE-&gt;SCALE: maps white keys C..B to scale degrees 1..7.', False),
            ("04", "PORT 2 MODE", "AUTO [def], MIDI LOCKED, JOYPAD ONLY", 'Set to MIDI LOCKED when a DE-9 MIDI adapter is plugged into Port 2 so idle serial lines never trigger phantom button hits!', True),
            ("05", "MIDI SUSTAIN", "OFF [def], HOLD (CC64), SOSTENUTO, LATCH 1-NOTE, LATCH CHORD, LATCH ADD, TOGGLE", '7 sustain and hands-free latch engines controlled by MIDI CC64 pedals (or pedal-free auto-latch)!', False),
            ("06", "LATCH CAP", "125 (720F) [def] .. 15 (90F) / INF", 'Safety auto-release timeout for latched MIDI notes (measured in 60Hz frames; 720F = 12 seconds).', False),
            ("07", "SUS HUD", "AUTO (MIDI) [def], ALWAYS SHOW, HIDDEN", 'Displays a live sustain/latch status badge and countdown bar right on the main HUD.', False),
            ("08", "MIDI CHAN", "ALL (OMNI) [def], CH 01 .. CH 16", 'Filters incoming MIDI channels (automatically bypassed in GM MULTI mode, which listens on all 16 channels!).', False),
            ("09", "GM PATCH SRC", "AUTO WOPN/CC0 [def], WOPN BANK, CC0 BUILT-IN", 'Picks whether incoming MIDI Program Change messages load WOPN2 GM patches or built-in CC0 FM presets.', False),
            ("10", "GM BANK", "WOPN (128) [def], XG / GS EXTENDED", 'Selects the General MIDI bank map used for Program Change lookups.', False),
            ("11", "GM DRUMS 10", "ON (808/PSG) [def], OFF (MELODIC)", 'Blasts MIDI Channel 10 percussion notes straight into the Z80 808 PCM + SN76489 noise drum kit!', False),
            ("12", "GM CC7/CC10", "ON (VOL+PAN) [def], VOL ONLY, PAN ONLY, OFF", 'Unlocks real-time MIDI CC7 (channel volume TL scaling) and CC10 (stereo L/C/R panning)!', False),
            ("13", "MIDI VELOCITY", "ON (DYNAMIC) [def], FIXED (MAX 127)", 'Scales YM2612 carrier TL attenuation dynamically based on incoming MIDI Note-On velocity!', False),
            ("14", "SECRET ROW 23", "` (OFF) [def] / [*] / [+] / [-]", 'Secret bottom row on Page 2: unleashes 30Hz/15Hz mandolin tremolo picking on Pad 1 X/Y/Z!', True),
            ("15", "[SCALE DETECT]", "[PRESS L/R]", 'Launches the 4-sided 128-MIDI pinwheel Live Riff &amp; Chord Scale Detector screen!', True),
        ],
        "p2_card2_hdr": 'MIDI Sustain Modes &amp; GM Multi-Timbral Routing Guide (PAGE 2 Deep Dive)',
        "p2_th2": ['MIDI Feature', 'How It Behaves in Live Performance'],
        "p2_deep_rows": [
            ("<strong><code>HOLD (CC64)</code> &amp; <code>SOSTENUTO</code></strong>", '<code>HOLD</code> sustains every note until you lift your CC64 pedal! <code>SOSTENUTO</code> holds only the notes already pressed when you stomp CC64, leaving later melody notes totally free.', False),
            ("<strong><code>LATCH 1-NOTE</code> / <code>CHORD</code> / <code>ADD</code></strong>", 'Hands-free sustain with zero pedal: <code>1-NOTE</code> drones a single note, <code>CHORD</code> swaps chords cleanly with each new strike, <code>ADD</code> stacks up to 5 notes, and <code>TOGGLE</code> flips individual notes on/off per hit!', True),
            ('<strong><code>GM MULTI</code> (16 Channels)</strong>', 'Gives MIDI Channels 1–16 independent YM2612/PSG/PCM voices, pitch bends, CC7 volume, and CC10 panning—total perfection for 6-string MIDI guitars (Ch 1–6) and multi-track sequencers!', False),
            ('<strong>Hidden Row 23 Mandolin</strong>', 'Scroll past Row 13 on Page 2 down to Row 23 (<code>` / [*] / [+] / [-]</code>) to unleash blazing 30Hz/15Hz mandolin tremolo picking on Pad 1 <code>X/Y/Z</code>!', True),
        ],
        "p3_title": 'Settings Menu &mdash; PAGE 3 (Link, Atlas, Auto-Play) &amp; PAGE 4 (INST Tab)',
        "p3_sub": 'Console Link, Guitar Atlas Styling, Scale-Run Auto-Play &amp; Rolling Instrument Wheels',
        "p3_badge": 'Settings Reference C',
        "p3_card1_hdr": 'PAGE 3 &mdash; Hardware Link, Guitar Atlas Display &amp; Scale-Run Settings (All 19 Rows)',
        "p3_th1": ["#", 'Setting Label', 'Selectable Values &amp; Default [def]', 'Link, Fingerboard &amp; Sequencer Function'],
        "p3_rows": [
            ("01", "NUT COLOR", "GREY [def], WHITE, GOLD, BONE, BLACK", 'Sets the Fret 0 (nut bar) color on both the Torus strip and the vertical Guitar Atlas.', False),
            ("02", "ROOT STEP", "DEFAULT (6/1) [def], +1 SEMITONE, +7 FIFTH, +5 FOURTH", 'Sets how far the Root Key jumps each time you tap Pad 1 B (6-Tone Circle / Semitone / Circle of 5ths / Circle of 4ths).', False),
            ("03", "LINK ROLE", "OFF (SOLO) [def], MASTER (TX), MASTER UNISON, SLAVE (RX)", 'Wires two linked Sega Genesis consoles for 11-voice polyphony (Master voices 1–5 / Slave voices 6–11!) or stereo unison.', True),
            ("04", "LINK SOURCE", "MIDI ONLY [def], ALL (MIDI+PAD)", 'Picks whether the Master console forwards only external MIDI IN notes or both MIDI + Pad 1/2 hits to the Slave.', False),
            ("05", "PORT 1 MODE", "AUTO (TAP) [def], STANDARD, TEAM PLAYER", 'Activates a 4-port Sega Team Player multitap on Port 1 (mapping Sub-Port 1A &rarr; Pad 1 and 1B &rarr; Pad 2)!', False),
            ("06", "EXP PORT LINK", "OFF (DEFAULT) [def], ON (EXT SERIAL)", 'Enables serial link RX/TX over the rear DE-9 EXT port on early Model 1 Sega Genesis consoles.', False),
            ("07", "FRETBOARD", "FLAT [def], SCALLOPED", 'Flips the Guitar Atlas fingerboard between standard flat wood grain and scalloped-fret shading!', False),
            ("08", "PIANO KEYS", "CLASSIC [def], CLEAR KEYS, ALL BLACK", 'Sets the key color style for the 2-octave piano roll up top of the vertical Guitar Atlas.', False),
            ("09", "FRET COLOR", "AUTO (WOOD) [def], ROSEWOOD, EBONY, SCALE TINT", 'Picks the fingerboard wood palette (Rosewood / Ebony) or 3-octave color-coded scale tinting.', False),
            ("10", "PLAY HILITE", "WHITE FLASH [def], GOLD GLOW, INVERT", 'Selects the visual highlight glow shown on the fretboard and piano roll when you shred live notes!', False),
            ("11", "NOTE MATCH", "ALL OCTAVES [def], EXACT PITCH", 'Lights up every matching octave across all 24 frets or only the exact MIDI pitch being played.', False),
            ("12", "SCALE DOTS", "SHOW SCALE [def], BLIND (HIDDEN)", 'Hides scale dots on the Guitar Atlas so you can crush blind fretboard recall and ear training!', False),
            ("13", "FRET NUMS", "OCTAVE SHADE [def], ALL WHITE, ALL GREY, HIDDEN", 'Controls the styling of the 3-tier octave-shaded fret number column (0..24) alongside the neck.', False),
            ("14", "SCALE RUN", "UP-DOWN (1-8) [def], UP (1-8), DOWN (8-1), 3-NOTE SEQ, 4-NOTE SEQ, PEDAL TONE, ARPEGGIO, RANDOM", 'Melodic pattern blasted whenever you hit Pad 1 Start (Enter) to launch a scale run!', True),
            ("15", "RUN SPEED", "NORMAL (11F) [def], FAST (6F), SHRED (4F), MED (15F), SLOW (22F)", 'Step speed of the scale-run sequencer (measured in 60Hz frames per note).', False),
            ("16", "RUN OCTAVES", "1 OCT (+1) [def], 2 OCT (+2), 3 OCT (+3), ROOT ONLY", 'Octave span covered by the scale-run sequencer.', False),
            ("17", "RUN LOOP", "ONCE (1X) [def], LOOP (INF), PING-PONG", 'Plays the scale run once or loops non-stop until you hit Start again!', False),
            ("18", "RUN GATE", "LEGATO (100) [def], FULL (90%), MED (70%), STACCATO (45%)", 'Note duration (gate time ratio) between consecutive scale-run steps.', False),
            ("19", "RUN START", "FOLLOW (LOCK) [def], C FIXED, MIDI TRIGGER", 'Shown when LINK ROLE is OFF: locks scale-run pitch to your active Root Key, fixed C, or incoming MIDI trigger.', False),
        ],
        "p3_card2_hdr": 'PAGE 4 (INST Tab) &mdash; Triple Rolling Sound Wheels &amp; Sub-Screen Launchers',
        "p3_card2_intro": 'Packs three independent rolling drum wheels for <strong><code>GTR</code></strong> (FM Slot 1), <strong><code>PNO</code></strong> (FM Slot 2), and <strong><code>PCM</code></strong> (Z80 DAC Wavetable Slot 3), plus two full-screen mode launchers down at the bottom:',
        "p3_th2": ['Control / Row', 'Hardware Button / Key', 'What It Does Inside the INST Tab'],
        "p3_inst_rows": [
            ('<strong>Select Wheel / Launcher</strong>', '<code>&uarr; / &darr;</code> (Arrow Keys)', 'Zips focus cleanly across <strong><code>GTR</code></strong>, <strong><code>PNO</code></strong>, <strong><code>PCM</code></strong>, <strong><code>GUITAR ATLAS</code></strong>, and <strong><code>FM SYNTH ED / WAV SYNTH ED</code></strong>!', False),
            ('<strong>Scroll Patches / Waves</strong>', "<code>&larr;/&rarr;</code> (+<code>A</code> / <code>Mode</code>)", '<strong><code>&larr;/&rarr;</code>:</strong> &plusmn;1 patch/wave &bull; <strong><code>A+&larr;/&rarr;</code>:</strong> &plusmn;10 &bull; <strong><code>Mode+&larr;/&rarr;</code>:</strong> &plusmn;100 &bull; <strong><code>A+Mode+&larr;/&rarr;</code>:</strong> &plusmn;1,000 (live audition!).', True),
            ('<strong>Per-Slot Octave</strong>', "Pad 2 <code>&uarr;/&darr;</code> (<code>Num / / 8</code>)", 'Sets an independent default octave (<code>OCT:1</code>&ndash;<code>OCT:7</code>) for each <code>GTR</code>, <code>PNO</code>, and <code>PCM</code> slot!', False),
            ('<strong>Launch Sub-Screens</strong>', '<code>&larr;/&rarr;</code> on bottom 2 rows', '<strong><code>GUITAR ATLAS [PRESS L/R]</code></strong> flips between the 24-fret Guitar Atlas and Torus view! <strong><code>FM SYNTH ED / WAV SYNTH ED</code></strong> launches the 4-Op FM Editor (when <code>GTR</code>/<code>PNO</code> is active) or the 1,024-Sample WAV Editor (when <code>PCM</code> is active)!', True),
        ],
    },
}


def make_hdr(title_txt, sub_txt, badge_txt, badge_pos="sub-center"):
    if badge_pos == "inline-top":
        return f"""
        <table class="hdr"><tr>
          <td><div class="title">{title_txt}</div><div class="sub">{sub_txt}</div></td>
          <td style="text-align:center; white-space:nowrap; padding:0 6px;"><span class="pill-gold">MODE+START</span><span class="pill-silver">(F+ENTER)</span></td>
          <td style="text-align:right; white-space:nowrap;"><span class="badge">{badge_txt}</span></td>
        </tr></table>
        """
    return f"""
    <table class="hdr"><tr><td>
      <table style="width:100%; border-collapse:collapse;"><tr>
        <td style="padding:0;"><div class="title">{title_txt}</div></td>
        <td style="padding:0; text-align:right; white-space:nowrap;"><span class="badge">{badge_txt}</span></td>
      </tr></table>
      <table class="sub-row"><tr>
        <td style="width:45%;" class="sub">{sub_txt}</td>
        <td style="width:10%; text-align:center; white-space:nowrap;"><span class="pill-gold">MODE+START</span></td>
        <td style="width:45%; text-align:left; white-space:nowrap;"><span class="pill-silver">(F+ENTER)</span></td>
      </tr></table>
    </td></tr></table>
    """


def build_menus_pages(badge_pos="sub-center", lang="en"):
    t = TEXT[lang]
    nav_trs = "".join(
        f'<tr><td>{a}</td><td class="c1">{b}</td><td class="c1">{c}</td><td>{d}</td></tr>'
        for a, b, c, d in t["nav_rows"]
    )
    p1_trs = "".join(
        f'<tr class="{"hi" if hi else ""}"><td><strong>{n}</strong></td><td><code>{lbl}</code></td><td>{vals}</td><td>{desc}</td></tr>'
        for n, lbl, vals, desc, hi in t["p1_rows"]
    )
    p2_trs = "".join(
        f'<tr class="{"hi" if hi else ""}"><td><strong>{n}</strong></td><td><code>{lbl}</code></td><td>{vals}</td><td>{desc}</td></tr>'
        for n, lbl, vals, desc, hi in t["p2_rows"]
    )
    p2_deep_trs = "".join(
        f'<tr class="{"hi" if hi else ""}"><td>{feat}</td><td>{desc}</td></tr>'
        for feat, desc, hi in t["p2_deep_rows"]
    )
    p3_trs = "".join(
        f'<tr class="{"hi" if hi else ""}"><td><strong>{n}</strong></td><td><code>{lbl}</code></td><td>{vals}</td><td>{desc}</td></tr>'
        for n, lbl, vals, desc, hi in t["p3_rows"]
    )
    p3_inst_trs = "".join(
        f'<tr class="{"hi" if hi else ""}"><td>{ctrl}</td><td>{key}</td><td>{act}</td></tr>'
        for ctrl, key, act, hi in t["p3_inst_rows"]
    )

    page1 = f"""
    {make_hdr(t["p1_title"], t["p1_sub"], t["p1_badge"], badge_pos)}

    <div class="sonic-nav">
      <div class="sonic-nav-bar">{t["sonic_bar"]} <span class="tabs">[ PAGE 1 | PAGE 2 | PAGE 3 | INST ]</span></div>
      <table class="nav-tbl">
        <tr>
          <th style="width:18%;">{t["nav_th"][0]}</th>
          <th style="width:19%;">{t["nav_th"][1]}</th>
          <th style="width:18%;">{t["nav_th"][2]}</th>
          <th style="width:45%;">{t["nav_th"][3]}</th>
        </tr>
        {nav_trs}
      </table>
    </div>

    <div class="menu-card" style="margin-bottom:0;">
      <div class="menu-hdr">{t["p1_card_hdr"]} <span class="tag">[ PAGE 1 ]</span></div>
      <table class="set-tbl">
        <thead><tr><th style="width:4%;">{t["p1_th"][0]}</th><th style="width:16%;">{t["p1_th"][1]}</th><th style="width:33%;">{t["p1_th"][2]}</th><th style="width:47%;">{t["p1_th"][3]}</th></tr></thead>
        <tbody>{p1_trs}</tbody>
      </table>
      <div class="callout">{t["p1_callout"]}</div>
    </div>
    """

    page2 = f"""
    <div class="pb"></div>
    {make_hdr(t["p2_title"], t["p2_sub"], t["p2_badge"], badge_pos)}

    <div class="menu-card" style="margin-bottom:9px;">
      <div class="menu-hdr">{t["p2_card1_hdr"]} <span class="tag">[ PAGE 2 ]</span></div>
      <table class="set-tbl-p2">
        <thead><tr><th style="width:4%;">{t["p2_th1"][0]}</th><th style="width:16%;">{t["p2_th1"][1]}</th><th style="width:33%;">{t["p2_th1"][2]}</th><th style="width:47%;">{t["p2_th1"][3]}</th></tr></thead>
        <tbody>{p2_trs}</tbody>
      </table>
    </div>

    <div class="menu-card" style="margin-bottom:0;">
      <div class="menu-hdr">{t["p2_card2_hdr"]} <span class="tag">[ PAGE 2 &bull; MIDI ]</span></div>
      <table class="set-tbl-p2">
        <thead><tr><th style="width:24%;">{t["p2_th2"][0]}</th><th style="width:76%;">{t["p2_th2"][1]}</th></tr></thead>
        <tbody>{p2_deep_trs}</tbody>
      </table>
    </div>
    """

    page3 = f"""
    <div class="pb"></div>
    {make_hdr(t["p3_title"], t["p3_sub"], t["p3_badge"], badge_pos)}

    <div class="menu-card" style="margin-bottom:7px;">
      <div class="menu-hdr">{t["p3_card1_hdr"]} <span class="tag">[ PAGE 3 ]</span></div>
      <table class="set-tbl-p3">
        <thead><tr><th style="width:4%;">{t["p3_th1"][0]}</th><th style="width:16%;">{t["p3_th1"][1]}</th><th style="width:33%;">{t["p3_th1"][2]}</th><th style="width:47%;">{t["p3_th1"][3]}</th></tr></thead>
        <tbody>{p3_trs}</tbody>
      </table>
    </div>

    <div class="menu-card" style="margin-bottom:0;">
      <div class="menu-hdr">{t["p3_card2_hdr"]} <span class="tag">[ INST ]</span></div>
      <p style="margin:0 0 3.5px 0; font-size:7.45pt;">{t["p3_card2_intro"]}</p>
      <table class="set-tbl-p3">
        <thead><tr><th style="width:22%;">{t["p3_th2"][0]}</th><th style="width:20%;">{t["p3_th2"][1]}</th><th style="width:58%;">{t["p3_th2"][2]}</th></tr></thead>
        <tbody>{p3_inst_trs}</tbody>
      </table>
    </div>
    """

    return page1 + page2 + page3


def main():
    parser = argparse.ArgumentParser(description="Build 12-Tone Torus Settings Menu Reference PDF")
    parser.add_argument("-o", "--output", default="menus_12_tone_torus_rom.pdf", help="Output PDF path")
    parser.add_argument(
        "--menu-badge-pos",
        choices=["sub-center", "inline-top"],
        default="sub-center",
        help="Placement of MODE+START (F+ENTER) pills: centered on line 2 (default) or inline on line 1",
    )
    parser.add_argument("--lang", choices=sorted(TEXT.keys()), default="en_cirno", help="Language code (en, ja)")
    args = parser.parse_args()

    html = (
        f'<!DOCTYPE html><html lang="{args.lang}"><head><meta charset="utf-8">'
        f'<style>{CSS_MENUS}</style></head>'
        f'<body>{build_menus_pages(args.menu_badge_pos, args.lang)}</body></html>'
    )
    HTML(string=html).write_pdf(args.output)
    print(f"Generated {args.output} ({args.lang})")


if __name__ == "__main__":
    main()
