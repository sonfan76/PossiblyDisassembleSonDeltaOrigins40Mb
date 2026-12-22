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
    "ja_arch": {
        "p1_title": '設定目録 及び 製作卓構成 (PAGES 1&ndash;4)',
        "p1_sub": 'PAGE 1（音響・合成）、PAGE 2（MIDI）、PAGE 3（連結・自動演奏）及び INST',
        "p1_badge": '設定典拠 甲',
        "sonic_bar": 'ソニック風設定重畳画面 &mdash; 開閉・操作・終了之法',
        "nav_th": ['目録操作', 'メガドライブ実機 (Pad 1)', 'BlastEm / Kega 鍵', '操作挙動'],
        "nav_rows": [
            ('<strong>目録開閉</strong>', "<strong>Mode + Start</strong>", "<strong>F + Enter</strong>", '<strong>先に Mode を押せし儘 Start</strong>（<code>F</code> の後に <code>Enter</code>）を押せば、音階再生を起動せず設定画面を開閉し得べし。'),
            ('<strong>即時終了</strong>', '<strong>B</strong> または <strong>C</strong> <em>(または EXIT MENU)</em>', '<strong>S</strong> または <strong>D</strong>', '設定重畳画面を即座に閉ぢ、元の画面へ帰還す（副編集器内を除く）。'),
            ('<strong>行 / 附箋移動</strong>', '<strong>&uarr; / &darr;</strong> <em>(方向鍵上下)</em>', '<strong>&uarr; / &darr;</strong> <em>(矢印鍵)</em>', '<code>&gt;</code> 指針を行間にて上下移動す。零一行目より <strong>&uarr;</strong> を押せば上部の<strong>附箋欄</strong>（<code>PAGE 1..INST</code>）を選択す。'),
            ('<strong>附箋切替 / 値変更</strong>', '<strong>&larr; / &rarr;</strong> <em>(方向鍵左右)</em>', '<strong>&larr; / &rarr;</strong> <em>(矢印鍵)</em>', '上部<strong>附箋欄</strong>選択中は <code>PAGE 1</code>・<code>PAGE 2</code>・<code>PAGE 3</code>・<code>INST</code> を切替ふ。各項目行にては設定値を循環変更す。'),
            ('<strong>槽即時切替</strong>', '<strong>A</strong> <em>(短押し)</em>', "<strong>A</strong>", '設定画面を開きし儘 <code>[GTR]</code> &rarr; <code>[PNO]</code> &rarr; <code>[PCM]</code> を循環切替ふ（<code>MENU A BTN: SLOT CYCLE</code> 時）。'),
        ],
        "p1_card_hdr": 'PAGE 1 &mdash; 和声・分散和音・時律・音律・表示・操作設定 (全二十二項目)',
        "p1_th": ["#", '設定標目', '選択可能値 及び 初期値 [def]', '音楽的・硬体的機能'],
        "p1_rows": [
            ("01", "HARM INT", "3RD (+2) [def], 2ND (+1), 4TH (+3), 5TH (+4), 6TH (+5), 7TH (+6), OCTAVE (+7), SUB OCT (-7)", '[HARM]・[T+HRM]・[ARPH]・[TARPH] 諸態にて主音の上に重ねる音階度数音程なり。', False),
            ("02", "ARP PATTERN", "UP (1-2-3) [def], DOWN (3-2-1), UP-DOWN, RANDOM", '分散和音奏法にて和音を押下せし際の分散発音順なり。', False),
            ("03", "VOICE DETUNE", "OFF [def], SUBTLE (+1), CHORUS (+2), WIDE (+4), THICK (+6), DETUNE (+8), FAT (+12)", '[DUAL]/[TRIPL] 重畳発音時のF-Number音高微調整幅（類推合唱的厚み）なり。', False),
            ("04", "AUTO VIBRATO", "OFF [def], LIGHT (1), MEDIUM (2), DEEP (3), WHAMMY (4)", 'Pad 1 Mode を押さずとも持続音に自動適用さるる音高顫動の深さなり。', False),
            ("05", "LFO VIBRATO", "NORM (5.5HZ) [def], OFF, SLOW (3.98HZ), MED (6.02HZ), FAST (8.06HZ), TREMOLO", 'Pad 1 Mode ワウ及び音色の AMS/FMS が用ふるYM2612硬体LFO周波数・深度なり。', False),
            ("06", "RING CHIME", "OFF [def], 5TH (+7), OCT (+12), 4TH (+5), MAJ3 (+4), MIN3 (+3), SUB (-12)", '多声道奏法時に演奏音の上下へ倍音FM鐘声を付加す。', False),
            ("07", "PCM DELAY", "OFF [def], SHORT (4F), MED (8F), LONG (14F), SLAP (20F)", '[PCM] 波形表発音に対するZ80 DAC反響遅延時間（60Hzフレーム単位）なり。', False),
            ("08", "PCM PRIO", "LAST-NOTE [def], HIGH-NOTE, LOW-NOTE", '単声Z80 DAC [PCM] 声道にて複数鍵が重なりし際の優先発音規律なり。', False),
            ("09", "PCM TUNE K", "206 (NTSC) [def] .. 204 (PAL) (190..225)", 'Z80 DAC標本速度をYM2612/PSG音程に同期せしむる微調整刻時定数 (K) なり。', False),
            ("10", "PAL 60HZ", "AUTO (60HZ) [def], FORCE 60HZ, NATIVE 50HZ", '50Hz PAL版メガドライブ実機に於けるVBlank計時器及び音高表補正なり。', False),
            ("11", "STEREO PAN", "CENTER (L+R) [def], WIDE (L/R), PING-PONG, AUTO-PAN", '多声声部及び立体遅延のYM2612左右定位配置なり。', False),
            ("12", "TEMPERAMENT", "EQUAL 12-TET [def], RAMEAU 1726", '現代の十二平均律（12-TET）とジャン＝フィリップ・ラモーの一七二六年古典音律を切替ふ。', True),
            ("13", "TEMP KEY", "FIXED C [def], FOLLOW ROOT", 'ラモー一七二六音律の純正三度をハ長調/ハ短調に固定するか、現在の主音（Root Key）に追従せしむ。', False),
            ("14", "ROOT COLOR", "STRIP [def], TORUS+STRIP, OFF", '現在の主音（トニック）を環状輪及び下部帯上にて強調表示する範囲なり。', False),
            ("15", "VISUAL MODE", "BOOK LARGE [def], BOOK MEDIUM, BOOK SMALL, CLASSIC BLKS", '主画面の環状輪＆帯形状配置（大型環表示／簡潔表示）なり。', False),
            ("16", "NUT BAR", "SIDES+ACROSS [def], ACROSS ONLY, SIDES ONLY, OFF", '環状帯及び指板表示に於ける零フレット（枕線）の枠線描画なり。', False),
            ("17", "GTR WARP", "OFF (CLEAN) [def], MYST (OP2), ALIEN (OP4), DRIFT (LFO)", '[GTR] FM音色へ即時に適用さるるYM2612演算子変調歪曲なり。', True),
            ("18", "PNO WARP", "OFF (CLEAN) [def], MYST (OP2), ALIEN (OP4), DRIFT (LFO)", '[PNO] FM音色へ即時に適用さるるYM2612演算子変調歪曲なり。', False),
            ("19", "SCALE ORDER", "BOOK (DEFAULT) [def], BURIED (MID), BRIGHT-&gt;DARK", '全六十音階の並び順を変更す（教本順／埋没順／明→暗旋法輝度順）。', False),
            ("20", "MENU A BTN", "SLOT CYCLE [def], PLAY NOTE", '設定画面内にてPad 1 Aを短押しせし際、[GTR]/[PNO]/[PCM]切替とするか度数 -3 試奏とするかを選択す。', False),
            ("21", "P1 A/B/C", "CONTROL [def], 3 NOTES (-3)", 'Pad 1 A/B/Cを補助操作（槽/主音/ベンド）とするか、Xより下の度数 -3, -2, -1 演奏とするか切替ふ。', True),
            ("22", "EXT INST", "N/A (CC0) [def] / ROM / WOPN / TFI", '拡張ROM階梯に収録されし外部WOPN2またはTFI音色庫を選択す。', False),
        ],
        "p1_callout": '<strong>一括初期化 及び 終了脚註:</strong> Page 1最下部の二十三〜二十四行目には <strong><code>[RESET ALL]</code></strong>（<code>&larr;/&rarr;</code> にてPage 1〜3の全設定を工場出荷状態へ初期化）と <strong><code>[EXIT MENU]</code></strong> 存す。',
        "p2_title": '設定目録 &mdash; PAGE 2 (MIDI・持続・GM多重 及び 音階検出)',
        "p2_sub": 'MIDI経路制御・GM多重音色制御 及び 実演音階検出器起動',
        "p2_badge": '設定典拠 乙',
        "p2_card1_hdr": 'PAGE 2 &mdash; 色彩主題・MIDI経路・持続・GM多重 及び 音階検出 (全十五行)',
        "p2_th1": ["#", '設定標目', '選択可能値 及び 初期値 [def]', 'MIDI 及び 画面表示挙動'],
        "p2_rows": [
            ("01", "COLOR THEME", "STUDIO [def], GRIMOIRE, MIDNIGHT, EMERALD, AMBER, CYBER, MONO, INVERT", '全画面及びHUD枠線の八種VDP CRAM色彩調色板を切替ふ。', False),
            ("02", "MIDI MODE", "SYNTH (14) [def], 5-VOICE POLY, GM MULTI", 'SYNTH (14): 現在の奏法諸態経由にて発音 / 5-VOICE: 五音多声FM固定 / GM MULTI: 十六ch独立音色・ベンド（MIDIギターに最適）。', True),
            ("03", "MIDI KEYS", "CHROMATIC [def], SCALE LOCK, WHITE-&gt;SCALE", 'CHROMATIC: 一対一半音階 / SCALE LOCK: 入力音を現在の音階へ自動補正 / WHITE-&gt;SCALE: 白鍵C..Bを度数1..7へ割当。', False),
            ("04", "PORT 2 MODE", "AUTO [def], MIDI LOCKED, JOYPAD ONLY", 'Port 2にDE-9 MIDI変換器接続時は MIDI LOCKED に設定し、待機信号による操作器誤入力を防ぐべし。', True),
            ("05", "MIDI SUSTAIN", "OFF [def], HOLD (CC64), SOSTENUTO, LATCH 1-NOTE, LATCH CHORD, LATCH ADD, TOGGLE", 'MIDI CC64踏板（または踏板不要の自動保持）にて制御する七種類の持続／保持機構なり。', False),
            ("06", "LATCH CAP", "125 (720F) [def] .. 15 (90F) / INF", '保持されしMIDI音符の安全自動解放時間（60Hzフレーム単位；720F = 十二秒）なり。', False),
            ("07", "SUS HUD", "AUTO (MIDI) [def], ALWAYS SHOW, HIDDEN", '主HUD上に持続／保持状態標章と計時棒を表示す。', False),
            ("08", "MIDI CHAN", "ALL (OMNI) [def], CH 01 .. CH 16", '受信MIDI声道を濾過す（全十六chを受信する GM MULTI 諸態にては無効）。', False),
            ("09", "GM PATCH SRC", "AUTO WOPN/CC0 [def], WOPN BANK, CC0 BUILT-IN", 'MIDI音色変更受信時にWOPN2 GM音色と内蔵CC0 FM既定音色のいづれを読込むか選択す。', False),
            ("10", "GM BANK", "WOPN (128) [def], XG / GS EXTENDED", '音色変更にて使用するGeneral MIDI庫地図を選択す。', False),
            ("11", "GM DRUMS 10", "ON (808/PSG) [def], OFF (MELODIC)", 'MIDI声道十の打楽器音符をZ80 808 PCM + SN76489雑音太鼓一式へ誘導す。', False),
            ("12", "GM CC7/CC10", "ON (VOL+PAN) [def], VOL ONLY, PAN ONLY, OFF", 'MIDI CC7（声道音量TL尺度）及び CC10（立体L/C/R定位）の即時制御を有効化す。', False),
            ("13", "MIDI VELOCITY", "ON (DYNAMIC) [def], FIXED (MAX 127)", '受信MIDI打鍵強弱に応じてYM2612搬送波TL減衰量を動的に変化せしむ。', False),
            ("14", "SECRET ROW 23", "` (OFF) [def] / [*] / [+] / [-]", 'Page 2最下部の隠し機能：Pad 1 X/Y/Zにて30Hz/15Hzマンドリン顫音連打を有効化す！', True),
            ("15", "[SCALE DETECT]", "[PRESS L/R]", '四面128-MIDI風車型の実演・リフ＆和声音階検出画面を起動す。', True),
        ],
        "p2_card2_hdr": 'MIDI持続諸態 及び GM多重音色誘導解説 (PAGE 2 詳説)',
        "p2_th2": ['MIDI機能', '実演に於ける動作詳説'],
        "p2_deep_rows": [
            ("<strong><code>HOLD (CC64)</code> &amp; <code>SOSTENUTO</code></strong>", '<code>HOLD</code> はCC64踏板を離すまで全音を持続せしむ。<code>SOSTENUTO</code> はCC64を踏みし瞬間に押さへをりし音のみを持続させ、後より弾く旋律音には影響せず。', False),
            ("<strong><code>LATCH 1-NOTE</code> / <code>CHORD</code> / <code>ADD</code></strong>", '持続踏板なくして手放し持続す：<code>1-NOTE</code> は単音持続低音を固定し、<code>CHORD</code> は新しき打鍵毎に和音を入替へ、<code>ADD</code> は最大五音まで重ね、<code>TOGGLE</code> は打鍵毎に個別開閉す。', True),
            ('<strong><code>GM MULTI</code> (十六声道)</strong>', 'MIDI声道一乃至十六に独立せしYM2612/PSG/PCM声部・音高ベンド・CC7音量・CC10定位を割当つ。六弦MIDIギター（Ch 1〜6）や多軌跡自動演奏器に最適なり。', False),
            ('<strong>隠し二十三行目マンドリン</strong>', 'Page 2の十三行目より下へ捲りて二十三行目（<code>` / [*] / [+] / [-]</code>）を選べば、Pad 1 <code>X/Y/Z</code> にて30Hz/15Hzの高速マンドリン顫音弾奏発動す！', True),
        ],
        "p3_title": '設定目録 &mdash; PAGE 3 (連結・指板図鑑・自動演奏) 及び PAGE 4 (INST附箋)',
        "p3_sub": '実機連結通信・ギター指板図鑑表示・音階走破自動演奏 及び 回転音源車輪',
        "p3_badge": '設定典拠 丙',
        "p3_card1_hdr": 'PAGE 3 &mdash; 硬体連結・ギター指板図鑑表示 及び 音階走破設定 (全十九行)',
        "p3_th1": ["#", '設定標目', '選択可能値 及び 初期値 [def]', '連結・指板・順次演奏機能'],
        "p3_rows": [
            ("01", "NUT COLOR", "GREY [def], WHITE, GOLD, BONE, BLACK", '環状帯及び縦型ギター指板図鑑の零フレット（枕棒）色を設定す。', False),
            ("02", "ROOT STEP", "DEFAULT (6/1) [def], +1 SEMITONE, +7 FIFTH, +5 FOURTH", 'Pad 1 B を押せし際の主音（ルート鍵）進行幅を設定す（六音環／半音／五度圏／四度圏）。', False),
            ("03", "LINK ROLE", "OFF (SOLO) [def], MASTER (TX), MASTER UNISON, SLAVE (RX)", 'メガドライブ二台接続による十一音多声（主機 1〜5音 / 従機 6〜11音）または斉奏立体動作を設定す。', True),
            ("04", "LINK SOURCE", "MIDI ONLY [def], ALL (MIDI+PAD)", '従機側メガドライブへ送出する対象をMIDI IN入力のみとするか、MIDI＋Pad 1/2演奏の双方とするか選択す。', False),
            ("05", "PORT 1 MODE", "AUTO (TAP) [def], STANDARD, TEAM PLAYER", 'Port 1接続のセガ・チームプレイヤー四口分岐器を有効化す（副口 1A = Pad 1、1B = Pad 2）。', False),
            ("06", "EXP PORT LINK", "OFF (DEFAULT) [def], ON (EXT SERIAL)", '初期型メガドライブ（Model 1）背面のDE-9 EXT口経由の直列連結送受信を有効化す。', False),
            ("07", "FRETBOARD", "FLAT [def], SCALLOPED", 'ギター指板図鑑の指板表示を標準平坦木目とイングヴェイ風抉り指板陰影にて切替ふ。', False),
            ("08", "PIANO KEYS", "CLASSIC [def], CLEAR KEYS, ALL BLACK", '縦型ギター指板図鑑上部にある二オクターブ・ピアノロール鍵盤の配色様式を設定す。', False),
            ("09", "FRET COLOR", "AUTO (WOOD) [def], ROSEWOOD, EBONY, SCALE TINT", '指板の木目調色板（紫檀／黒檀）または三オクターブ色分け音階表示を選択す。', False),
            ("10", "PLAY HILITE", "WHITE FLASH [def], GOLD GLOW, INVERT", '実演時に指板及びピアノロール上にて発音音符が光る強調演出を選択す。', False),
            ("11", "NOTE MATCH", "ALL OCTAVES [def], EXACT PITCH", '全二十四フレットの同名オクターブ全てを点灯せしむるか、正確なる実音MIDI音高のみ点灯せしむるか切替ふ。', False),
            ("12", "SCALE DOTS", "SHOW SCALE [def], BLIND (HIDDEN)", 'ギター指板図鑑の音階構成音点を非表示となし、盲目指板把握＆聴音訓練に対応す。', False),
            ("13", "FRET NUMS", "OCTAVE SHADE [def], ALL WHITE, ALL GREY, HIDDEN", '棹横の三段階オクターブ濃淡フレット番号列（0..24）の表示様式を制御す。', False),
            ("14", "SCALE RUN", "UP-DOWN (1-8) [def], UP (1-8), DOWN (8-1), 3-NOTE SEQ, 4-NOTE SEQ, PEDAL TONE, ARPEGGIO, RANDOM", 'Pad 1 Start（Enter）押下または音階走破起動時に演奏さるる旋律型なり。', True),
            ("15", "RUN SPEED", "NORMAL (11F) [def], FAST (6F), SHRED (4F), MED (15F), SLOW (22F)", '音階走破順次演奏器の歩度速度（一音あたりの60Hzフレーム数）なり。', False),
            ("16", "RUN OCTAVES", "1 OCT (+1) [def], 2 OCT (+2), 3 OCT (+3), ROOT ONLY", '音階走破順次演奏器が走査するオクターブ範囲なり。', False),
            ("17", "RUN LOOP", "ONCE (1X) [def], LOOP (INF), PING-PONG", '音階走破を一度のみ再生するか、再度Startを押すまで連続循環再生するか選択す。', False),
            ("18", "RUN GATE", "LEGATO (100) [def], FULL (90%), MED (70%), STACCATO (45%)", '連続する音階走破歩度間の音符発音長（門限時間比率）なり。', False),
            ("19", "RUN START", "FOLLOW (LOCK) [def], C FIXED, MIDI TRIGGER", 'LINK ROLE が OFF の時に表示：音階走破開始音高を現在の主音に追従せしむるか、C固定／MIDI起動とするか選択す。', False),
        ],
        "p3_card2_hdr": 'PAGE 4 (INST附箋) &mdash; 三連回転音源車輪 及び 副画面起動器',
        "p3_card2_intro": '<strong><code>GTR</code></strong>（FM槽壱）・<strong><code>PNO</code></strong>（FM槽弐）・<strong><code>PCM</code></strong>（Z80 DAC波形表・槽参）の独立回転太鼓車輪三基と、下部の全画面諸態起動二項目を表示す：',
        "p3_th2": ['操作 / 行', '実機釦 / 鍵', 'INST附箋内の挙動'],
        "p3_inst_rows": [
            ('<strong>車輪 / 起動器選択</strong>', '<code>&uarr; / &darr;</code> (矢印鍵)', '<strong><code>GTR</code></strong>・<strong><code>PNO</code></strong>・<strong><code>PCM</code></strong>・<strong><code>GUITAR ATLAS</code></strong>・<strong><code>FM SYNTH ED / WAV SYNTH ED</code></strong> 間にて焦点を移動す。', False),
            ('<strong>音色 / 波形捲り</strong>', "<code>&larr;/&rarr;</code> (+<code>A</code> / <code>Mode</code>)", '<strong><code>&larr;/&rarr;</code>:</strong> &plusmn;1音色/波形 &bull; <strong><code>A+&larr;/&rarr;</code>:</strong> &plusmn;10 &bull; <strong><code>Mode+&larr;/&rarr;</code>:</strong> &plusmn;100 &bull; <strong><code>A+Mode+&larr;/&rarr;</code>:</strong> &plusmn;1,000（即時試聴）。', True),
            ('<strong>槽別オクターブ</strong>', "Pad 2 <code>&uarr;/&darr;</code> (<code>Num / / 8</code>)", '選択中の <code>GTR</code>・<code>PNO</code>・<code>PCM</code> 槽毎に独立せし初期オクターブ（<code>OCT:1</code>&ndash;<code>OCT:7</code>）を設定す。', False),
            ('<strong>副画面の起動</strong>', '最下部二行にて <code>&larr;/&rarr;</code>', '<strong><code>GUITAR ATLAS [PRESS L/R]</code></strong> にて二十四フレット指板図鑑と環状輪表示を切替ふ。<strong><code>FM SYNTH ED / WAV SYNTH ED</code></strong> にて四演算子FM編集器（<code>GTR</code>/<code>PNO</code>選択時）または千二十四標本WAV編集器（<code>PCM</code>選択時）を起動す。', True),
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
    parser.add_argument("--lang", choices=sorted(TEXT.keys()), default="ja_arch", help="Language code (en, ja)")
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
