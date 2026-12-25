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
body { font-family: "Noto Sans CJK JP", "DejaVu Sans", "DejaVu Sans", DejaVu Sans, sans-serif; color: #0F172A; font-size: 7.7pt; line-height: 1.26; margin: 0; }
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
    "ru_ocs": {
        "p1_title": 'ОУСТАВЪ ПЗУ И КОУЗЬНѦ ТВОРЬЦА (PAGES 1&ndash;4)',
        "p1_sub": 'PAGE 1 (Звоукъ и ковька), PAGE 2 (MIDI), PAGE 3 (Съпрѧженїе и самоходъ) и INST',
        "p1_badge": 'СВИТЪКЪ ОУСТАВА А',
        "sonic_bar": 'Покровъ Оустава &mdash; отъврьзанїе, ходъ и исходъ',
        "nav_th": ['Дѣйство въ Оуставѣ', 'Sega Genesis (Pad 1)', 'Клавишѧ BlastEm / Kega', 'Ходъ оуказателꙗ'],
        "nav_rows": [
            ('<strong>Отъврьсти / Закрыти</strong>', "<strong>Mode + Start</strong>", "<strong>F + Enter</strong>", '<strong>Прьвѣе дрьжите Mode и нажмите Start</strong> (<code>F</code>, по томь <code>Enter</code>), дабы отъврьсти или закрыти Оуставъ безъ запоуска бѣга по гласоу.'),
            ('<strong>Скорый исходъ</strong>', '<strong>B</strong> или <strong>C</strong> <em>(или EXIT MENU)</em>', '<strong>S</strong> или <strong>D</strong>', 'Нагъло затворꙗѥтъ покровъ Оустава и възвращаѥтъ на прѣдьнїй экранъ (кромѣ вънѫтрьниихъ коузьнь).'),
            ('<strong>Ходъ по строкамъ / свитамъ</strong>', '<strong>&uarr; / &darr;</strong> <em>(Крьстъ вьврьхъ/вьнизъ)</em>', '<strong>&uarr; / &darr;</strong> <em>(Стрѣлы)</em>', 'Движетъ оуказатель <code>&gt;</code> междю строками. Нажавшє <strong>&uarr;</strong> изъ 01-ѩ строкы, избираѥте врьхьнѭѭ <strong>полосѫ свитъ</strong> (<code>PAGE 1..INST</code>).'),
            ('<strong>Прѣмѣна свиты / числа</strong>', '<strong>&larr; / &rarr;</strong> <em>(Крьстъ вълѣво/въдесно)</em>', '<strong>&larr; / &rarr;</strong> <em>(Стрѣлы)</em>', 'На врьхьнѣй <strong>полосѣ свитъ</strong> прѣключаѥтъ <code>PAGE 1</code>, <code>PAGE 2</code>, <code>PAGE 3</code> и <code>INST</code>. На строкахъ оустава прѣмѣнꙗѥтъ значенїꙗ по крѫгоу.'),
            ('<strong>Нагъла смѣна ѥчеѩ</strong>', '<strong>A</strong> <em>(кратько)</em>', "<strong>A</strong>", 'Прѣключаѥтъ <code>[GTR]</code> &rarr; <code>[PNO]</code> &rarr; <code>[PCM]</code>, не затворꙗѩ Оустава (аще <code>MENU A BTN: SLOT CYCLE</code>).'),
        ],
        "p1_card_hdr": 'PAGE 1 &mdash; Съгласїе, переборъ, врѣмѧ, строй, начьртанїе и оуправленїе (22 строкы)',
        "p1_th": ["#", 'Надъпись оустава', 'Значенїꙗ и исходъ [def]', 'Дѣйство въ пѣнїи и въ желѣзѣ'],
        "p1_rows": [
            ("01", "HARM INT", "3RD (+2) [def], 2ND (+1), 4TH (+3), 5TH (+4), 6TH (+5), 7TH (+6), OCTAVE (+7), SUB OCT (-7)", 'Стѫпьнь гласа, налагаѥмый свышє оустоꙗ въ чинѣхъ [HARM], [T+HRM], [ARPH] и [TARPH].', False),
            ("02", "ARP PATTERN", "UP (1-2-3) [def], DOWN (3-2-1), UP-DOWN, RANDOM", 'Чинъ слѣдованїꙗ стѫпьнии при оударѣ съзвучїꙗ въ чинахъ перебора.', False),
            ("03", "VOICE DETUNE", "OFF [def], SUBTLE (+1), CHORUS (+2), WIDE (+4), THICK (+6), DETUNE (+8), FAT (+12)", 'Мѣра тънькаго расхожденїꙗ чиселъ F-Number при оудвоѥнии или оутроѥнии гласа ([DUAL]/[TRIPL]).', False),
            ("04", "AUTO VIBRATO", "OFF [def], LIGHT (1), MEDIUM (2), DEEP (3), WHAMMY (4)", 'Глѫбина самочиньнаго колыханїꙗ высоты на тѧгѫщихъ сѧ гласѣхъ безъ нажатаго Mode.', False),
            ("05", "LFO VIBRATO", "NORM (5.5HZ) [def], OFF, SLOW (3.98HZ), MED (6.02HZ), FAST (8.06HZ), TREMOLO", 'Чѧстота и глѫбина аппаратьнаго LFO YM2612 дѣлꙗ вау Pad 1 Mode и чювствїꙗ AMS/FMS.', False),
            ("06", "RING CHIME", "OFF [def], 5TH (+7), OCT (+12), 4TH (+5), MAJ3 (+4), MIN3 (+3), SUB (-12)", 'Прилагаѥтъ обертоньныѩ звъны FM свышє и снизоу играѥмаго гласа въ многогласьныхъ чинѣхъ.', False),
            ("07", "PCM DELAY", "OFF [def], SHORT (4F), MED (8F), LONG (14F), SLAP (20F)", 'Врѣмѧ отъкликанїꙗ звьна ЦАП Z80 дѣлꙗ вълнъ [PCM] (въ отъсчьтахъ 60 Гц).', False),
            ("08", "PCM PRIO", "LAST-NOTE [def], HIGH-NOTE, LOW-NOTE", 'Правило старшьньства при съвпадѣ дъвою клавишь на ѥдиногласьнѣмь каналѣ ЦАП Z80 [PCM].', False),
            ("09", "PCM TUNE K", "206 (NTSC) [def] .. 204 (PAL) (190..225)", 'Тънькое число часа (K) дѣлꙗ съгласованїꙗ скорости выборкы ЦАП Z80 съ высотою YM2612/PSG.', False),
            ("10", "PAL 60HZ", "AUTO (60HZ) [def], FORCE 60HZ, NATIVE 50HZ", 'Поправка вѣсовъ VBlank и таблиць высоты дѣлꙗ европейскыихъ приставокъ Mega Drive PAL 50 Гц.', False),
            ("11", "STEREO PAN", "CENTER (L+R) [def], WIDE (L/R), PING-PONG, AUTO-PAN", 'Раздѣленїе многогласьныхъ гласъ и отъкликанїꙗ междю лѣвою и десьною стороною YM2612.', False),
            ("12", "TEMPERAMENT", "EQUAL 12-TET [def], RAMEAU 1726", 'Прѣключаѥтъ нынѣшьнїй равьномѣрьный строй (12-TET) и классическїй строй Ж.-Ф. Рамо 1726 лѣта.', True),
            ("13", "TEMP KEY", "FIXED C [def], FOLLOW ROOT", 'Оукрѣплꙗѥтъ чистыѩ терцїи строꙗ Рамо 1726 на C мажоръ/миноръ или слѣдоуѥтъ за нынѣшьнимь оустоѥмь.', False),
            ("14", "ROOT COLOR", "STRIP [def], TORUS+STRIP, OFF", 'Оуказоуѥтъ мѣсто отътѣненїꙗ нынѣшьнꙗго оустоꙗ (тоникы) на крѫгѣ Тора и на дольнѣй полосѣ.', False),
            ("15", "VISUAL MODE", "BOOK LARGE [def], BOOK MEDIUM, BOOK SMALL, CLASSIC BLKS", 'Видъ главьнаго крѫга Тора и полосы: великый крѫгъ (BOOK LARGE) или съжатый видъ.', False),
            ("16", "NUT BAR", "SIDES+ACROSS [def], ACROSS ONLY, SIDES ONLY, OFF", 'Начьртанїе грани порожька (0-й ладъ) на полосѣ Тора и на грифѣ гоуслии.', False),
            ("17", "GTR WARP", "OFF (CLEAN) [def], MYST (OP2), ALIEN (OP4), DRIFT (LFO)", 'Нагълое вълхвованїе надъ операторами YM2612 для гласа FM въ ѥчеи [GTR].', True),
            ("18", "PNO WARP", "OFF (CLEAN) [def], MYST (OP2), ALIEN (OP4), DRIFT (LFO)", 'Нагълое вълхвованїе надъ операторами YM2612 для гласа FM въ ѥчеи [PNO].', False),
            ("19", "SCALE ORDER", "BOOK (DEFAULT) [def], BURIED (MID), BRIGHT-&gt;DARK", 'Измѣнꙗѥтъ порѧдъкъ вьсѣхъ 60 гласъ (по скрижалємъ / скрытый / по свѣтлости лада).', False),
            ("20", "MENU A BTN", "SLOT CYCLE [def], PLAY NOTE", 'Избираѥтъ, чьто творитъ кратькое нажатїе Pad 1 A вънѫтри Оустава: смѣноу ѥчеѩ или пробоу стѫпьни -3.', False),
            ("21", "P1 A/B/C", "CONTROL [def], 3 NOTES (-3)", 'Оуказоуѥтъ, правѧтъ ли кнопкы Pad 1 A/B/C оуставъмь (ѥчеꙗ/оустой/прѣгибъ) или играѭтъ нижьнѩѧ стѫпьни -3, -2, -1.', True),
            ("22", "EXT INST", "N/A (CC0) [def] / ROM / WOPN / TFI", 'Избираѥтъ вънѣшьнее хранилище гласъ WOPN2 или TFI въ расширеныхъ ПЗУ.', False),
        ],
        "p1_callout": '<strong>Общїй събросъ и исходъ:</strong> Вънѫтри Page 1 на строкахъ 23–24 обретаѭтъ сѧ <strong><code>[RESET ALL]</code></strong> (<code>&larr;/&rarr;</code> възвращаѥтъ вьсѧ оуставкы Page 1–3 въ първоначальное състоꙗнїе) и <strong><code>[EXIT MENU]</code></strong>.',
        "p2_title": 'ОУСТАВЪ ПЗУ &mdash; PAGE 2 (MIDI, ДРЬЖАНЇЕ, GM MULTI И ВѢДЬЦЬ ГЛАСЪ)',
        "p2_sub": 'Пѫти MIDI, 16-канальный чинъ GM Multi и призывъ живаго вѣдьца гласъ',
        "p2_badge": 'СВИТЪКЪ ОУСТАВА Б',
        "p2_card1_hdr": 'PAGE 2 &mdash; Цвѣтъ, пѫти MIDI, дрьжанїе, GM Multi и вѣдьць гласъ (15 строкъ)',
        "p2_th1": ["#", 'Надъпись оустава', 'Значенїꙗ и исходъ [def]', 'Дѣйство MIDI и начьртанїꙗ'],
        "p2_rows": [
            ("01", "COLOR THEME", "STUDIO [def], GRIMOIRE, MIDNIGHT, EMERALD, AMBER, CYBER, MONO, INVERT", 'Прѣмѣнꙗѥтъ 8 цвѣтьныхъ палитръ VDP CRAM дѣлꙗ вьсего экрана и рамокъ HUD.', False),
            ("02", "MIDI MODE", "SYNTH (14) [def], 5-VOICE POLY, GM MULTI", 'SYNTH (14): чрѣзъ нынѣшьнїй чинъ / 5-VOICE: 5-гласьный FM / GM MULTI: 16 отъдѣльныхъ каналъ и прѣгибъ (дѣлꙗ гоуслий MIDI).', True),
            ("03", "MIDI KEYS", "CHROMATIC [def], SCALE LOCK, WHITE-&gt;SCALE", 'CHROMATIC: 1:1 по полѫтономъ / SCALE LOCK: приводить вьсѧ ноты въ нынѣшьнїй гласъ / WHITE-&gt;SCALE: бѣлыѩ клавишѧ C..B = стѫпьни 1..7.', False),
            ("04", "PORT 2 MODE", "AUTO [def], MIDI LOCKED, JOYPAD ONLY", 'При присоѥдиненїи переходника DE-9 MIDI въ Port 2 ставите MIDI LOCKED, дабы отъсѣчи ложьныѩ знаменїꙗ джойстика.', True),
            ("05", "MIDI SUSTAIN", "OFF [def], HOLD (CC64), SOSTENUTO, LATCH 1-NOTE, LATCH CHORD, LATCH ADD, TOGGLE", '7 чинъ оудьржанїꙗ гласа педалїю MIDI CC64 или самочиньнымь замъкъмь безъ педали.', False),
            ("06", "LATCH CAP", "125 (720F) [def] .. 15 (90F) / INF", 'Врѣмѧ охраньнаго самочиньнаго отъпоуска заклятыхъ нотъ MIDI (въ отъсчьтахъ 60 Гц; 720F = 12 сек.).', False),
            ("07", "SUS HUD", "AUTO (MIDI) [def], ALWAYS SHOW, HIDDEN", 'Явлꙗѥтъ знаменїе дрьжанїꙗ/замъка и полосѫ отъсчьта врѣмєне на главьнѣмь HUD.', False),
            ("08", "MIDI CHAN", "ALL (OMNI) [def], CH 01 .. CH 16", 'Отъбираѥтъ принимаѥмый каналъ MIDI (не дѣйствоуѥтъ въ чинѣ GM MULTI, иже вьнимаѥтъ вьсѣмъ 16 каналомъ).', False),
            ("09", "GM PATCH SRC", "AUTO WOPN/CC0 [def], WOPN BANK, CC0 BUILT-IN", 'Избираѥтъ, загружати ли по MIDI Program Change гласы WOPN2 GM или вънѫтрьнїѩ гласы CC0 FM.', False),
            ("10", "GM BANK", "WOPN (128) [def], XG / GS EXTENDED", 'Оуказоуѥтъ свитъкъ раскладкы General MIDI дѣлꙗ смѣны программъ.', False),
            ("11", "GM DRUMS 10", "ON (808/PSG) [def], OFF (MELODIC)", 'Направлꙗѥтъ оудары 10-го канала MIDI въ бѫбьни Z80 808 PCM + шѫмъ SN76489.', False),
            ("12", "GM CC7/CC10", "ON (VOL+PAN) [def], VOL ONLY, PAN ONLY, OFF", 'Въключаѥтъ нагълое оуправленїе силою канала (MIDI CC7) и стороною стерео L/C/R (MIDI CC10).', False),
            ("13", "MIDI VELOCITY", "ON (DYNAMIC) [def], FIXED (MAX 127)", 'Измѣнꙗѥтъ силу несоущихъ TL YM2612 сообразно силѣ оудара клавишѧ MIDI Note-On.', False),
            ("14", "SECRET ROW 23", "` (OFF) [def] / [*] / [+] / [-]", 'Тайна строка въ низоу Page 2: възбоуждаѥтъ частый трепетъ мандолины 30 Гц / 15 Гц на Pad 1 X/Y/Z!', True),
            ("15", "[SCALE DETECT]", "[PRESS L/R]", 'Отъврьзаѥтъ четырьстраньный крѫгъ 128-MIDI живаго вѣдьца гласъ и съзвучїй.', True),
        ],
        "p2_card2_hdr": 'Толкованїе чинъ дрьжанїꙗ MIDI и многоканальнаго пѫти GM Multi (подробьно о PAGE 2)',
        "p2_th2": ['Чинъ MIDI', 'Како дѣйствоуѥтъ въ живѣй гѫдбѣ'],
        "p2_deep_rows": [
            ("<strong><code>HOLD (CC64)</code> &amp; <code>SOSTENUTO</code></strong>", '<code>HOLD</code> дрьжитъ вьсѧ ноты, доньдеже нажата педаль CC64. <code>SOSTENUTO</code> оудьрживаѥтъ тъкмо ноты, нажатыѩ въ мгновенїе оудара педали CC64, оставлꙗѩ послѣдоуѭщѩѧ ноты свободными.', False),
            ("<strong><code>LATCH 1-NOTE</code> / <code>CHORD</code> / <code>ADD</code></strong>", 'Дрьжанїе безъ педали и безъ рѫкъ: <code>1-NOTE</code> крѣпитъ ѥдиный басъ-дронъ, <code>CHORD</code> смѣнꙗѥтъ съзвучїе при новѣмь оударѣ, <code>ADD</code> наслаиваѥтъ до 5 нотъ, <code>TOGGLE</code> въключаѥтъ и вымыкаѥтъ кажьдѫ нотоу.', True),
            ('<strong><code>GM MULTI</code> (16 каналъ)</strong>', 'Даѥтъ 16 каналомъ MIDI независимыѩ гласы YM2612/PSG/PCM, прѣгибъ высоты, силу CC7 и расстановкоу CC10. Совьршено дѣлꙗ 6-стрѫньныхъ гоуслий MIDI (Ch 1..6) и многодорожьныхъ пѣснии.', False),
            ('<strong>Тайна 23-ꙗ строка Мандолины</strong>', 'Сойдите ниже 13-ѩ строкы на Page 2 до 23-ѩ строкы (<code>` / [*] / [+] / [-]</code>), дабы пробудити нагълый трепетъ мандолины 30 Гц / 15 Гц на кнопкахъ Pad 1 <code>X/Y/Z</code>!', True),
        ],
        "p3_title": 'ОУСТАВЪ ПЗУ &mdash; PAGE 3 (СЪПРѦЖЕНЇЕ, СВИТЪКЪ И САМОХОДЪ) И PAGE 4 (СВИТА INST)',
        "p3_sub": 'Съпрѧженїе приставокъ, видъ свитъка гоуслии, самоходный бѣгъ и три бѫбьна ѥчеи',
        "p3_badge": 'СВИТЪКЪ ОУСТАВА В',
        "p3_card1_hdr": 'PAGE 3 &mdash; Съпрѧженїе желѣза, видъ свитъка гоуслии и самоходный бѣгъ (19 строкъ)',
        "p3_th1": ["#", 'Надъпись оустава', 'Значенїꙗ и исходъ [def]', 'Дѣйство съпрѧженїꙗ, грифа и самохода'],
        "p3_rows": [
            ("01", "NUT COLOR", "GREY [def], WHITE, GOLD, BONE, BLACK", 'Назначаѥтъ цвѣтъ порожька (0-й ладъ) на полосѣ Тора и въ отъвѣсьнѣмь свитъцѣ гоуслии.', False),
            ("02", "ROOT STEP", "DEFAULT (6/1) [def], +1 SEMITONE, +7 FIFTH, +5 FOURTH", 'Оуказоуѥтъ шагъ движенїꙗ оустоꙗ (Root Key) при нажатїи Pad 1 B (по гласоу / по полѫтономъ / по квінтамъ / по квартамъ).', False),
            ("03", "LINK ROLE", "OFF (SOLO) [def], MASTER (TX), MASTER UNISON, SLAVE (RX)", 'Настраиваѥтъ съпрѧженїе дъвою приставокъ Sega Genesis на 11 гласъ (Master 1–5 / Slave 6–11) или оудвоѥный унисонъ.', True),
            ("04", "LINK SOURCE", "MIDI ONLY [def], ALL (MIDI+PAD)", 'Избираѥтъ, посылати ли на ведомою приставоу Slave тъкмо внѣшьнїй MIDI IN или также игру съ Pad 1/2.', False),
            ("05", "PORT 1 MODE", "AUTO (TAP) [def], STANDARD, TEAM PLAYER", 'Въключаѥтъ развѣтвитель Sega Team Player въ Port 1 (Sub-Port 1A = Pad 1, Sub-Port 1B = Pad 2).', False),
            ("06", "EXP PORT LINK", "OFF (DEFAULT) [def], ON (EXT SERIAL)", 'Въключаѥтъ послѣдовательнѫѭ свѧзь чрѣзъ тыльный 9-штырьковый разъёмъ EXT ранньнихъ приставокъ Model 1.', False),
            ("07", "FRETBOARD", "FLAT [def], SCALLOPED", 'Прѣключаѥтъ грифъ въ свитъцѣ гоуслии междю ровьнымь дрѣвъмь (FLAT) и вырѣзанымь грифъмь съ тѣнїю (SCALLOPED).', False),
            ("08", "PIANO KEYS", "CLASSIC [def], CLEAR KEYS, ALL BLACK", 'Задаѥтъ расцвѣтькоу дъвооктавьнаго клавирьнаго стана надь отъвѣсьнымь грифъмь.', False),
            ("09", "FRET COLOR", "AUTO (WOOD) [def], ROSEWOOD, EBONY, SCALE TINT", 'Избираѥтъ породоу дрѣва грифа (палисандръ / чьрное дрѣво) или трицвѣтьное окрашенїе по октавамъ.', False),
            ("10", "PLAY HILITE", "WHITE FLASH [def], GOLD GLOW, INVERT", 'Назначаѥтъ видъ възжиганїꙗ ладъ и клавишь при живѣй игрѣ.', False),
            ("11", "NOTE MATCH", "ALL OCTAVES [def], EXACT PITCH", 'Възжигаѥтъ ли вьсѧ октавы оударенаго гласа по вьсѣмъ 24 ладомъ или тъкмо сѫщїй тонъ MIDI.', False),
            ("12", "SCALE DOTS", "SHOW SCALE [def], BLIND (HIDDEN)", 'Скрываѥтъ знаменїꙗ гласа на грифѣ дѣлꙗ слѣпого оученїꙗ ладъ и слоуха.', False),
            ("13", "FRET NUMS", "OCTAVE SHADE [def], ALL WHITE, ALL GREY, HIDDEN", 'Правитъ видъмь тристѫпьньнаго отътѣненїꙗ чиселъ ладъ (0..24) събокъ грифа.', False),
            ("14", "SCALE RUN", "UP-DOWN (1-8) [def], UP (1-8), DOWN (8-1), 3-NOTE SEQ, 4-NOTE SEQ, PEDAL TONE, ARPEGGIO, RANDOM", 'Образьць напѣва, исполнꙗѥмый при нажатїи Pad 1 Start (Enter) или запоускѣ самоходьнаго бѣга.', True),
            ("15", "RUN SPEED", "NORMAL (11F) [def], FAST (6F), SHRED (4F), MED (15F), SLOW (22F)", 'Скорость шага самоходьнаго бѣга по гласоу (число отъсчьтъ 60 Гц на ѥдинѫ нотоу).', False),
            ("16", "RUN OCTAVES", "1 OCT (+1) [def], 2 OCT (+2), 3 OCT (+3), ROOT ONLY", 'Ширина октавъ, охватываѥмаꙗ самоходьнымь бѣгъмь.', False),
            ("17", "RUN LOOP", "ONCE (1X) [def], LOOP (INF), PING-PONG", 'Исполнꙗти ли самоходьный бѣгъ ѥдиношьды или въ безконечьнѣмь крѫгѣ до новаго нажатїꙗ Start.', False),
            ("18", "RUN GATE", "LEGATO (100) [def], FULL (90%), MED (70%), STACCATO (45%)", 'Дългота звѫчанїꙗ всякыѩ ноты междю шагами самохода (Gate Time).', False),
            ("19", "RUN START", "FOLLOW (LOCK) [def], C FIXED, MIDI TRIGGER", 'Явлꙗѥтъ сѧ при LINK ROLE = OFF: слѣдоуѥтъ ли начѧло самохода за нынѣшьнимь оустоѥмь, за C или за призывъмь MIDI.', False),
        ],
        "p3_card2_hdr": 'PAGE 4 (СВИТА INST) &mdash; ТРИ ВРАЩАЮЩАЯ СѦ КОЛЕСА ГЛАСЪ И ВРАТА КОУЗЬНЬ',
        "p3_card2_intro": 'Явлꙗѥтъ три независимыѩ колеса выборы гласъ — <strong><code>GTR</code></strong> (1-ꙗ ѥчеꙗ FM), <strong><code>PNO</code></strong> (2-ꙗ ѥчеꙗ FM) и <strong><code>PCM</code></strong> (3-ꙗ ѥчеꙗ вълнъ ЦАП Z80) — съ дъвѣма вратами въ нижьнѣй части:',
        "p3_th2": ['Дѣйство / Строка', 'Кнопка / Клавиша', 'Дѣйство вънѫтри свиты INST'],
        "p3_inst_rows": [
            ('<strong>Изборъ колеса / вратъ</strong>', '<code>&uarr; / &darr;</code> (Стрѣлы)', 'Прѣводить взоръ междю <strong><code>GTR</code></strong>, <strong><code>PNO</code></strong>, <strong><code>PCM</code></strong>, <strong><code>GUITAR ATLAS</code></strong> и <strong><code>FM SYNTH ED / WAV SYNTH ED</code></strong>.', False),
            ('<strong>Листанїе гласъ / вълнъ</strong>', "<code>&larr;/&rarr;</code> (+<code>A</code> / <code>Mode</code>)", '<strong><code>&larr;/&rarr;</code>:</strong> &plusmn;1 гласъ/вълна &bull; <strong><code>A+&larr;/&rarr;</code>:</strong> &plusmn;10 &bull; <strong><code>Mode+&larr;/&rarr;</code>:</strong> &plusmn;100 &bull; <strong><code>A+Mode+&larr;/&rarr;</code>:</strong> &plusmn;1,000 (съ нагълою пробою).', True),
            ('<strong>Октава ѥчеѩ</strong>', "Pad 2 <code>&uarr;/&darr;</code> (<code>Num / / 8</code>)", 'Задаѥтъ отъдѣльнѫѭ начѧльнѫѭ октавоу (<code>OCT:1</code>&ndash;<code>OCT:7</code>) дѣлꙗ кажьдыѩ выбраньныѩ ѥчеѩ <code>GTR</code>, <code>PNO</code> или <code>PCM</code>.', False),
            ('<strong>Отъврьзанїе коузьнь</strong>', '<code>&larr;/&rarr;</code> на 2 нижьнїихъ строкахъ', '<strong><code>GUITAR ATLAS [PRESS L/R]</code></strong> прѣключаѥтъ свитъкъ на 24 лада и видъ Тора. <strong><code>FM SYNTH ED / WAV SYNTH ED</code></strong> отъврьзаѥтъ коузьнѭ 4-Op FM (при <code>GTR</code>/<code>PNO</code>) или зрьцало вълнъ WAV на 1 024 отъсчьта (при <code>PCM</code>).', True),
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
    parser.add_argument("--lang", choices=sorted(TEXT.keys()), default="ru_ocs", help="Language code (en, ja)")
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
