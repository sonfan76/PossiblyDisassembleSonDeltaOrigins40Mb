#!/usr/bin/env python3
"""
12-Tone Torus & Dual-Instrument Loop Compendium Generator (Devuan Linux Ready)
Dedicated to the Public Domain under CC0 1.0 Universal:
https://creativecommons.org/publicdomain/zero/1.0/

Dependencies on Devuan Linux:
    sudo apt update && sudo apt install -y weasyprint

Usage Examples:
    python3 generate_12_tone_torus-v25-cc0.py
    python3 generate_12_tone_torus-v25-cc0.py --book --covers-theme grimoire
    python3 generate_12_tone_torus-v25-cc0.py --book --covers-theme grimoire --cover-font-file font-anatolianmotif.pk3
    python3 generate_12_tone_torus-v25-cc0.py --genesis-asm 12_tone_torus_genesis.asm
"""

import argparse
import base64
import html
import math
import os
import re
import zipfile
from weasyprint import HTML

# Tuple format:
# (section_title, scale_name, subtitle, degrees, intervals, on_color, off_color, pitch_classes)
SCALES = [
    # --- PART 1: YOUR RECORDING SESSION CORE ---
    ("Part 1: Your Recording Session Core", "Harmonic Minor", "Neoclassical Shred & Legato Core",
     "1  2  b3  4  5  b6  7", "W - H - W - W - H - Aug2 - H", "#7C3AED", "#FFFFFF", [0, 2, 3, 5, 7, 8, 11]),
    ("Part 1: Your Recording Session Core", "Phrygian Dominant", "5th Mode of Harmonic Minor (V7b9 Sound)",
     "1  b2  3  4  5  b6  b7", "H - Aug2 - H - W - H - W - W", "#D97706", "#FFFFFF", [0, 1, 4, 5, 7, 8, 10]),
    ("Part 1: Your Recording Session Core", "Natural Minor (Aeolian)", "Classic Heavy Metal & Melodic Anchor",
     "1  2  b3  4  5  b6  b7", "W - H - W - W - H - W - W", "#2563EB", "#FFFFFF", [0, 2, 3, 5, 7, 8, 10]),
    ("Part 1: Your Recording Session Core", "Minor Blues", "Doom Metal Riff & Tritone Bend Scale",
     "1  b3  4  b5  5  b7", "m3 - W - H - H - m3 - W", "#0D9488", "#FFFFFF", [0, 3, 5, 6, 7, 10]),
    ("Part 1: Your Recording Session Core", "Phrygian", "Dark Half-Step Doom & Thrash Tension",
     "1  b2  b3  4  5  b6  b7", "H - W - W - W - H - W - W", "#4F46E5", "#FFFFFF", [0, 1, 3, 5, 7, 8, 10]),
    ("Part 1: Your Recording Session Core", "Locrian", "Diminished Half-Step Doom & Tritone Base",
     "1  b2  b3  4  b5  b6  b7", "H - W - W - H - W - W - W", "#475569", "#FFFFFF", [0, 1, 3, 5, 6, 8, 10]),
    ("Part 1: Your Recording Session Core", "Diminished 7th Arpeggio", "Symmetrical Minor-3rd Neoclassical Sweeps",
     "1  b3  b5  bb7", "m3 - m3 - m3 - m3", "#DC2626", "#111827", [0, 3, 6, 9]),

    # --- PART 2: BYZANTINE, ARABIC & EXOTIC SCALES ---
    ("Part 2: Byzantine, Arabic & Exotic Scales", "Hungarian Minor", "Double Harmonic Minor (Gypsy Minor)",
     "1  2  b3  #4  5  b6  7", "W - H - Aug2 - H - H - Aug2 - H", "#9333EA", "#FFFFFF", [0, 2, 3, 6, 7, 8, 11]),
    ("Part 2: Byzantine, Arabic & Exotic Scales", "Double Harmonic Major", "Byzantine Scale / Arabic Maqam Hijaz Kar",
     "1  b2  3  4  5  b6  7", "H - Aug2 - H - W - H - Aug2 - H", "#E11D48", "#FFFFFF", [0, 1, 4, 5, 7, 8, 11]),
    ("Part 2: Byzantine, Arabic & Exotic Scales", "Persian Scale", "Chromatic b5 & Double Augmented-2nd Exotic",
     "1  b2  3  4  b5  b6  7", "H - Aug2 - H - H - W - Aug2 - H", "#C026D3", "#FFFFFF", [0, 1, 4, 5, 6, 8, 11]),
    ("Part 2: Byzantine, Arabic & Exotic Scales", "Neapolitan Minor", "Dark Classical b2 + Raised 7th Minor",
     "1  b2  b3  4  5  b6  7", "H - W - W - W - H - Aug2 - H", "#1D4ED8", "#FFFFFF", [0, 1, 3, 5, 7, 8, 11]),
    ("Part 2: Byzantine, Arabic & Exotic Scales", "Neapolitan Major", "Phrygian Lower Half + Lydian/Major Top",
     "1  b2  b3  4  5  6  7", "H - W - W - W - W - W - H", "#0284C7", "#FFFFFF", [0, 1, 3, 5, 7, 9, 11]),
    ("Part 2: Byzantine, Arabic & Exotic Scales", "Enigmatic Scale", "Verdi's Whole-Tone & Leading-Tone Hybrid",
     "1  b2  3  #4  #5  #6  7", "H - Aug2 - W - W - W - H - H", "#EA580C", "#FFFFFF", [0, 1, 4, 6, 8, 10, 11]),
    ("Part 2: Byzantine, Arabic & Exotic Scales", "Hungarian Major", "Bright #2 + Lydian #4 Dominant Flavor",
     "1  #2  3  #4  5  6  b7", "Aug2 - H - W - H - W - H - W", "#D97706", "#FFFFFF", [0, 3, 4, 6, 7, 9, 10]),
    ("Part 2: Byzantine, Arabic & Exotic Scales", "Ukrainian Dorian", "Mi Sheberach / Dorian #4 Mode",
     "1  2  b3  #4  5  6  b7", "W - H - Aug2 - H - W - H - W", "#059669", "#FFFFFF", [0, 2, 3, 6, 7, 9, 10]),
    ("Part 2: Byzantine, Arabic & Exotic Scales", "Flamenco Mode", "Spanish Phrygian with Dual 3rds",
     "1  b2  b3  3  4  5  b6  b7", "H - W - H - H - W - H - W - W", "#B91C1C", "#FFFFFF", [0, 1, 3, 4, 5, 7, 8, 10]),
    ("Part 2: Byzantine, Arabic & Exotic Scales", "Arabic Maqam Bayati", "12-TET Approximation of Classical Bayati",
     "1  b2  b3  4  5  b6  b7", "H - W - W - W - H - W - W", "#B45309", "#FFFFFF", [0, 1, 3, 5, 7, 8, 10]),

    # --- PART 3: ESSENTIAL DIATONIC MODES & PENTATONICS ---
    ("Part 3: Essential Diatonic Modes & Pentatonics", "Major (Ionian)", "Standard Bright Diatonic Reference",
     "1  2  3  4  5  6  7", "W - W - H - W - W - W - H", "#16A34A", "#FFFFFF", [0, 2, 4, 5, 7, 9, 11]),
    ("Part 3: Essential Diatonic Modes & Pentatonics", "Dorian", "Minor Scale with Natural 6th (Rock/Fusion)",
     "1  2  b3  4  5  6  b7", "W - H - W - W - W - H - W", "#0891B2", "#FFFFFF", [0, 2, 3, 5, 7, 9, 10]),
    ("Part 3: Essential Diatonic Modes & Pentatonics", "Lydian", "Major Scale with Raised #4 (Dreamy/Sci-Fi)",
     "1  2  3  #4  5  6  7", "W - W - W - H - W - W - H", "#65A30D", "#FFFFFF", [0, 2, 4, 6, 7, 9, 11]),
    ("Part 3: Essential Diatonic Modes & Pentatonics", "Mixolydian", "Major Scale with Flat b7 (Classic Rock/Blues)",
     "1  2  3  4  5  6  b7", "W - W - H - W - W - H - W", "#CA8A04", "#FFFFFF", [0, 2, 4, 5, 7, 9, 10]),
    ("Part 3: Essential Diatonic Modes & Pentatonics", "Minor Pentatonic", "5-Note Essential Rock & Metal Box",
     "1  b3  4  5  b7", "m3 - W - W - m3 - W", "#2563EB", "#FFFFFF", [0, 3, 5, 7, 10]),
    ("Part 3: Essential Diatonic Modes & Pentatonics", "Major Pentatonic", "5-Note Open Country & Melodic Rock",
     "1  2  3  5  6", "W - W - m3 - W - m3", "#15803D", "#FFFFFF", [0, 2, 4, 7, 9]),
    ("Part 3: Essential Diatonic Modes & Pentatonics", "Blues Major", "Major Pentatonic with Added b3 Blue Note",
     "1  2  b3  3  5  6", "W - H - H - m3 - W - m3", "#0369A1", "#FFFFFF", [0, 2, 3, 4, 7, 9]),

    # --- PART 4: WORLD & JAPANESE PENTATONICS ---
    ("Part 4: World & Japanese Pentatonics", "Hirajoshi", "Traditional Japanese Koto Pentatonic",
     "1  2  b3  5  b6", "W - H - M3 - H - M3", "#DB2777", "#FFFFFF", [0, 2, 3, 7, 8]),
    ("Part 4: World & Japanese Pentatonics", "Insen", "Dark Japanese Pentatonic (Marty Friedman Style)",
     "1  b2  4  5  b7", "H - M3 - W - m3 - W", "#9D174D", "#FFFFFF", [0, 1, 5, 7, 10]),
    ("Part 4: World & Japanese Pentatonics", "Iwato", "Ultra-Dark Japanese b2 + b5 Pentatonic",
     "1  b2  4  b5  b7", "H - M3 - H - M3 - W", "#6B21A8", "#FFFFFF", [0, 1, 5, 6, 10]),
    ("Part 4: World & Japanese Pentatonics", "Kumoi", "Japanese Dorian-Flavored Pentatonic",
     "1  2  b3  5  6", "W - H - M3 - W - m3", "#BE185D", "#FFFFFF", [0, 2, 3, 7, 9]),
    ("Part 4: World & Japanese Pentatonics", "Pelog (Balinese)", "5-Note Indonesian Gamelan Approximation",
     "1  b2  b3  5  b6", "H - W - M3 - H - M3", "#E11D48", "#FFFFFF", [0, 1, 3, 7, 8]),

    # --- PART 5: COMPLETE MELODIC MINOR FAMILY ---
    ("Part 5: Complete Melodic Minor Family", "Melodic Minor (Jazz Minor)", "Minor 3rd + Major 6th & 7th",
     "1  2  b3  4  5  6  7", "W - H - W - W - W - W - H", "#4F46E5", "#FFFFFF", [0, 2, 3, 5, 7, 9, 11]),
    ("Part 5: Complete Melodic Minor Family", "Altered (Super Locrian)", "7th Mode of Melodic Minor (Maximum V7 Tension)",
     "1  b2  b3  b4  b5  b6  b7", "H - W - H - W - W - W - W", "#DC2626", "#FFFFFF", [0, 1, 3, 4, 6, 8, 10]),
    ("Part 5: Complete Melodic Minor Family", "Lydian Dominant", "4th Mode of Melodic Minor (#4 + b7)",
     "1  2  3  #4  5  6  b7", "W - W - W - H - W - H - W", "#0D9488", "#FFFFFF", [0, 2, 4, 6, 7, 9, 10]),
    ("Part 5: Complete Melodic Minor Family", "Phrygian #6 (Dorian b2)", "2nd Mode of Melodic Minor",
     "1  b2  b3  4  5  6  b7", "H - W - W - W - W - H - W", "#7C3AED", "#FFFFFF", [0, 1, 3, 5, 7, 9, 10]),
    ("Part 5: Complete Melodic Minor Family", "Lydian Augmented", "3rd Mode of Melodic Minor (#4 + #5)",
     "1  2  3  #4  #5  6  7", "W - W - W - W - H - W - H", "#16A34A", "#FFFFFF", [0, 2, 4, 6, 8, 9, 11]),
    ("Part 5: Complete Melodic Minor Family", "Mixolydian b6 (Hindu)", "5th Mode of Melodic Minor (Melodic Major)",
     "1  2  3  4  5  b6  b7", "W - W - H - W - H - W - W", "#EA580C", "#FFFFFF", [0, 2, 4, 5, 7, 8, 10]),
    ("Part 5: Complete Melodic Minor Family", "Locrian #2", "6th Mode of Melodic Minor (Half-Diminished)",
     "1  2  b3  4  b5  b6  b7", "W - H - W - H - W - W - W", "#475569", "#FFFFFF", [0, 2, 3, 5, 6, 8, 10]),

    # --- PART 6: SYMMETRICAL, BEBOP & MYSTIC LOOPS ---
    ("Part 6: Symmetrical, Bebop & Mystic Loops", "Whole-Tone Scale", "Symmetrical 2-Fret Steps (Dreamy/Floating)",
     "1  2  3  #4  #5  b7", "W - W - W - W - W - W", "#0284C7", "#FFFFFF", [0, 2, 4, 6, 8, 10]),
    ("Part 6: Symmetrical, Bebop & Mystic Loops", "Diminished (Half-Whole)", "Symmetrical 8-Note Dominant Octatonic",
     "1  b2  b3  3  #4  5  6  b7", "H - W - H - W - H - W - H - W", "#B91C1C", "#FFFFFF", [0, 1, 3, 4, 6, 7, 9, 10]),
    ("Part 6: Symmetrical, Bebop & Mystic Loops", "Diminished (Whole-Half)", "Symmetrical 8-Note Diminished Octatonic",
     "1  2  b3  4  b5  b6  6  7", "W - H - W - H - W - H - W - H", "#7E22CE", "#FFFFFF", [0, 2, 3, 5, 6, 8, 9, 11]),
    ("Part 6: Symmetrical, Bebop & Mystic Loops", "Augmented (Hexatonic)", "Symmetrical Alternating m3 + Half-Step",
     "1  b3  3  5  #5  7", "m3 - H - m3 - H - m3 - H", "#0F766E", "#FFFFFF", [0, 3, 4, 7, 8, 11]),
    ("Part 6: Symmetrical, Bebop & Mystic Loops", "Prometheus (Mystic)", "Scriabin's Quartal Mystic Chord Scale",
     "1  2  3  #4  6  b7", "W - W - W - m3 - H - W", "#4338CA", "#FFFFFF", [0, 2, 4, 6, 9, 10]),
    ("Part 6: Symmetrical, Bebop & Mystic Loops", "Dominant Bebop", "8-Note Mixolydian with Chromatic Passing 7th",
     "1  2  3  4  5  6  b7  7", "W - W - H - W - W - H - H - H", "#B45309", "#FFFFFF", [0, 2, 4, 5, 7, 9, 10, 11]),

    # --- PART 7: BAROQUE & CATHEDRAL ARPEGGIO RINGS ---
    ("Part 7: Baroque & Cathedral Arpeggio Rings", "Minor Triad", "Core Baroque & Doom Minor Chord Skeleton",
     "1  b3  5", "m3 - M3 - P4", "#6D28D9", "#FFFFFF", [0, 3, 7]),
    ("Part 7: Baroque & Cathedral Arpeggio Rings", "Major Triad", "Picardy Third & Bright Fanfare Chord Skeleton",
     "1  3  5", "M3 - m3 - P4", "#15803D", "#FFFFFF", [0, 4, 7]),
    ("Part 7: Baroque & Cathedral Arpeggio Rings", "Diminished Triad", "Leading-Tone Tension Triad (vii°)",
     "1  b3  b5", "m3 - m3 - Aug4", "#B91C1C", "#FFFFFF", [0, 3, 6]),
    ("Part 7: Baroque & Cathedral Arpeggio Rings", "Augmented Triad", "Symmetrical Major-3rd Organ Suspension",
     "1  3  #5", "M3 - M3 - M3", "#0369A1", "#FFFFFF", [0, 4, 8]),
    ("Part 7: Baroque & Cathedral Arpeggio Rings", "Dominant 7th", "Classical V7 Cadence Arpeggio",
     "1  3  5  b7", "M3 - m3 - m3 - W", "#D97706", "#FFFFFF", [0, 4, 7, 10]),
    ("Part 7: Baroque & Cathedral Arpeggio Rings", "Dominant 7b9", "Neoclassical V7b9 Pedal Arpeggio",
     "1  b2  3  5  b7", "H - Aug2 - m3 - m3 - W", "#9333EA", "#FFFFFF", [0, 1, 4, 7, 10]),

    # --- PART 8: EXTENDED PARENT SCALES & CHROMATIC REFERENCE (EXTRA) ---
    ("Part 8: Extended Parent Scales & Chromatic Reference", "Harmonic Major", "Major Scale with Flat b6 (Ionian b6)",
     "1  2  3  4  5  b6  7", "W - W - H - W - H - Aug2 - H", "#E11D48", "#FFFFFF", [0, 2, 4, 5, 7, 8, 11]),
    ("Part 8: Extended Parent Scales & Chromatic Reference", "Enigmatic Minor", "Dark Minor Counterpart to Verdi's Enigmatic",
     "1  b2  b3  #4  5  #6  7", "H - W - Aug2 - H - Aug2 - H - H", "#EA580C", "#FFFFFF", [0, 1, 3, 6, 7, 10, 11]),
    ("Part 8: Extended Parent Scales & Chromatic Reference", "Composite II", "Phrygian Lower Half + Harmonic Major Top",
     "1  b2  b3  3  5  b6  7", "H - W - H - m3 - H - Aug2 - H", "#C026D3", "#FFFFFF", [0, 1, 3, 4, 7, 8, 11]),
    ("Part 8: Extended Parent Scales & Chromatic Reference", "Ionian b5", "Major Scale with Diminished 5th",
     "1  2  3  4  b5  6  7", "W - W - H - H - Aug2 - W - H", "#0284C7", "#FFFFFF", [0, 2, 4, 5, 6, 9, 11]),
    ("Part 8: Extended Parent Scales & Chromatic Reference", "Locrian Natural 7", "Locrian with Raised Major 7th Leading Tone",
     "1  b2  b3  4  b5  b6  7", "H - W - W - H - W - Aug2 - H", "#475569", "#FFFFFF", [0, 1, 3, 5, 6, 8, 11]),
    ("Part 8: Extended Parent Scales & Chromatic Reference", "Dominant Sus (Hexatonic)", "6-Note Mixolydian Without the 3rd",
     "1  2  4  5  6  b7", "W - m3 - W - W - H - W", "#CA8A04", "#FFFFFF", [0, 2, 5, 7, 9, 10]),
    ("Part 8: Extended Parent Scales & Chromatic Reference", "Tritone Scale", "Symmetrical 6-Note Petrushka / Bi-Triad Scale",
     "1  b2  3  b5  5  b7", "H - M3 - W - H - M3 - W", "#0D9488", "#FFFFFF", [0, 1, 4, 6, 7, 10]),
    ("Part 8: Extended Parent Scales & Chromatic Reference", "8-Tone Spanish", "Phrygian Dominant with Dual 3rds + b5",
     "1  b2  b3  3  4  b5  b6  b7", "H - W - H - H - H - W - W - W", "#B91C1C", "#FFFFFF", [0, 1, 3, 4, 5, 6, 8, 10]),
    ("Part 8: Extended Parent Scales & Chromatic Reference", "Major Bebop", "Major Scale with Chromatic #5/b6 Passing Tone",
     "1  2  3  4  5  #5  6  7", "W - W - H - W - H - H - W - H", "#15803D", "#FFFFFF", [0, 2, 4, 5, 7, 8, 9, 11]),
    ("Part 8: Extended Parent Scales & Chromatic Reference", "Major 7th Arpeggio", "Lydian & Ionian Tonic 7th Chord Skeleton",
     "1  3  5  7", "M3 - m3 - M3 - H", "#16A34A", "#FFFFFF", [0, 4, 7, 11]),
    ("Part 8: Extended Parent Scales & Chromatic Reference", "Minor-Major 7th Arpeggio", "Harmonic & Melodic Minor Tonic 7th Skeleton",
     "1  b3  5  7", "m3 - M3 - M3 - H", "#7C3AED", "#FFFFFF", [0, 3, 7, 11]),
    ("Part 8: Extended Parent Scales & Chromatic Reference", "Chromatic Scale", "All 12 Semitones (Complete Torus Reference)",
     "1 b2 2 b3 3 4 b5 5 b6 6 b7 7", "12 Half-Steps (H x 12)", "#DC2626", "#FFFFFF", [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]),
]

DEFAULT_SESSION_HIGHLIGHTS = [
    "Harmonic Minor",
    "Phrygian Dominant",
    "Natural Minor (Aeolian)",
    "Dorian",
    "Minor Blues",
    "Diminished 7th Arpeggio",
    "Diminished (Whole-Half)",
    "Minor Triad",
    "Diminished Triad",
    "Dominant 7th",
    "Dominant 7b9",
]

NOTE_TO_SEMI = {
    "c": 0, "b#": 0,
    "c#": 1, "db": 1,
    "d": 2,
    "d#": 3, "eb": 3,
    "e": 4, "fb": 4,
    "f": 5, "e#": 5,
    "f#": 6, "gb": 6,
    "g": 7,
    "g#": 8, "ab": 8,
    "a": 9,
    "a#": 10, "bb": 10,
    "b": 11, "cb": 11,
}

SEMI_TO_LABEL = {
    0: "C", 1: "C#", 2: "D", 3: "Eb", 4: "E", 5: "F",
    6: "F#", 7: "G", 8: "Ab", 9: "A", 10: "Bb", 11: "B",
}

SCALES = [
    {
        "section": t[0],
        "part": t[0],
        "name": t[1],
        "subtitle": t[2],
        "sub": t[2],
        "degrees": t[3],
        "steps": t[4],
        "on": t[5],
        "off": t[6],
        "pcs": t[7],
    }
    for t in SCALES
]

COVER_FONTS = {
    "metal": '"Cinzel", "Trajan Pro", "Palatino Linotype", "URW Palladio L", "Liberation Serif", "DejaVu Serif", Georgia, serif',
    "gothic": '"UnifrakturMaguntia", "Old English Text MT", "URW Chancery L", "Liberation Serif", "DejaVu Serif", serif',
    "classic": '"Liberation Serif", "DejaVu Serif", Georgia, "Times New Roman", serif',
    "modern": '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Liberation Sans", "DejaVu Sans", sans-serif',
}

FONT_EXT_MIME = {
    ".otf": ("font/opentype", "opentype"),
    ".ttf": ("font/truetype", "truetype"),
    ".woff": ("font/woff", "woff"),
    ".woff2": ("font/woff2", "woff2"),
}

NUT_PRESETS = {
    "grey": ["#64748B"], "grey-alt": ["#94A3B8", "#334155"], "alternate": ["#EAB308", "#B45309"],
    "gold": ["#EAB308"], "brass": ["#B45309"], "bone": ["#D6C7B2", "#B8A58C"],
    "priest": ["#94A3B8", "#2563EB"], "jp86": ["#FF2A85", "#7A29FF"], "amber": ["#FFAA00", "#DC2626"],
    "genesis": ["#06B6D4", "#1D4ED8"], "doom": ["#9333EA", "#475569"], "emerald": ["#10B981", "#047857"],
}

THEMES = {
    "light": {
        "desc": "Clean Studio White (Ink-Saving Default Master)",
        "page_bg": "#FFFFFF", "card_bg": "#F8FAFC", "card_border": "#CBD5E1",
        "text_main": "#0F172A", "text_sub": "#475569", "text_muted": "#64748B",
        "stroke": "#1E293B", "stroke_width": 1.6, "off_default": "#FFFFFF",
        "black_key_off": "#1E293B", "active_override": None, "nut_preset": "grey",
        "highlight_default": "#94A3B8",
    },
    "grimoire": {
        "desc": "Pitch-Black Guitar Grimoire (Pure Black + Full Vivid Scale Colors)",
        "page_bg": "#000000", "card_bg": "#09090B", "card_border": "#3F3F46",
        "text_main": "#FFFFFF", "text_sub": "#D4D4D8", "text_muted": "#A1A1AA",
        "stroke": "#000000", "stroke_width": 1.8, "off_default": "#18181B",
        "black_key_off": "#09090B", "active_override": None, "nut_preset": "grey-alt",
        "highlight_default": "#71717A",
    },
    "dark": {
        "desc": "Late-Night Obsidian Dark Mode",
        "page_bg": "#0B0F19", "card_bg": "#111827", "card_border": "#334155",
        "text_main": "#F8FAFC", "text_sub": "#CBD5E1", "text_muted": "#94A3B8",
        "stroke": "#020617", "stroke_width": 1.8, "off_default": "#1E293B",
        "black_key_off": "#090D16", "active_override": None, "nut_preset": "grey-alt",
        "highlight_default": "#64748B",
    },
    "stained-glass": {
        "desc": "Gothic Rose Window (Glowing Jewel Tones + Lead Came)",
        "page_bg": "#06080F", "card_bg": "#0C111D", "card_border": "#78350F",
        "text_main": "#FEF3C7", "text_sub": "#FDE68A", "text_muted": "#D97706",
        "stroke": "#020408", "stroke_width": 2.8, "off_default": "#111827",
        "black_key_off": "#05070D", "active_override": None, "nut_preset": "gold",
        "highlight_default": "#B45309",
    },
    "cathedral": {
        "desc": "Stained-Glass Crimson, Gold & Obsidian Stone",
        "page_bg": "#0D090A", "card_bg": "#181113", "card_border": "#7F1D1D",
        "text_main": "#FEF2F2", "text_sub": "#FECACA", "text_muted": "#F59E0B",
        "stroke": "#090506", "stroke_width": 2.0, "off_default": "#26191C",
        "black_key_off": "#0F090B", "active_override": "#DC2626", "nut_preset": "gold",
        "highlight_default": "#991B1B",
    },
    "baroque": {
        "desc": "Pipe-Organ Brass, Mahogany & Warm Ivory",
        "page_bg": "#1C140D", "card_bg": "#291D14", "card_border": "#92400E",
        "text_main": "#FFFBEB", "text_sub": "#FDE68A", "text_muted": "#D97706",
        "stroke": "#140D08", "stroke_width": 1.8, "off_default": "#3B2A1E",
        "black_key_off": "#170F09", "active_override": "#D97706", "nut_preset": "brass",
        "highlight_default": "#B45309",
    },
    "warbeast": {
        "desc": "B.C. Rich Warbeast Crimson Red & Jet Black",
        "page_bg": "#09090B", "card_bg": "#141417", "card_border": "#991B1B",
        "text_main": "#FAFAFA", "text_sub": "#E4E4E7", "text_muted": "#F87171",
        "stroke": "#000000", "stroke_width": 1.8, "off_default": "#1F1F23",
        "black_key_off": "#09090B", "active_override": "#DC2626", "nut_preset": "brass",
        "highlight_default": "#991B1B",
    },
    "yngwie": {
        "desc": "1984 Scalloped Maple, Aged Brass & Ferrari Red",
        "page_bg": "#FEF9C3", "card_bg": "#FEF08A", "card_border": "#CA8A04",
        "text_main": "#422006", "text_sub": "#713F12", "text_muted": "#A16207",
        "stroke": "#422006", "stroke_width": 1.6, "off_default": "#FEFCE8",
        "black_key_off": "#422006", "active_override": "#DC2626", "nut_preset": "brass",
        "highlight_default": "#A16207",
    },
    "jp86": {
        "desc": "1986 Synth-Metal Neon Magenta & Electric Violet",
        "page_bg": "#090414", "card_bg": "#130926", "card_border": "#7A29FF",
        "text_main": "#FDF4FF", "text_sub": "#F5D0FE", "text_muted": "#FF2A85",
        "stroke": "#05020A", "stroke_width": 1.8, "off_default": "#1E103B",
        "black_key_off": "#090414", "active_override": "#FF2A85", "nut_preset": "jp86",
        "highlight_default": "#7A29FF",
    },
    "doom": {
        "desc": "432 Hz Sabbath Violet & Smoked Charcoal",
        "page_bg": "#0F0D15", "card_bg": "#191524", "card_border": "#6B21A8",
        "text_main": "#F3E8FF", "text_sub": "#D8B4FE", "text_muted": "#A855F7",
        "stroke": "#09070D", "stroke_width": 1.8, "off_default": "#251F36",
        "black_key_off": "#0F0D15", "active_override": "#9333EA", "nut_preset": "doom",
        "highlight_default": "#6B21A8",
    },
    "parchment": {
        "desc": "Vintage Sepia Manuscript & Iron-Gall Ink",
        "page_bg": "#F5EFE6", "card_bg": "#EFE6D5", "card_border": "#A89984",
        "text_main": "#28211B", "text_sub": "#504538", "text_muted": "#7C6F64",
        "stroke": "#28211B", "stroke_width": 1.6, "off_default": "#FAF6F0",
        "black_key_off": "#3C3229", "active_override": "#9D2B2B", "nut_preset": "bone",
        "highlight_default": "#A89984",
    },
    "blueprint": {
        "desc": "Luthier CAD Prussian Blue & Cyan Linework",
        "page_bg": "#0A192F", "card_bg": "#112240", "card_border": "#0284C7",
        "text_main": "#E0F2FE", "text_sub": "#BAE6FD", "text_muted": "#38BDF8",
        "stroke": "#06101E", "stroke_width": 1.6, "off_default": "#1D3557",
        "black_key_off": "#0A192F", "active_override": "#06B6D4", "nut_preset": "genesis",
        "highlight_default": "#0284C7",
    },
    "ebony": {
        "desc": "Ebony Fretboard & Mother-of-Pearl Monochrome",
        "page_bg": "#09090B", "card_bg": "#121215", "card_border": "#3F3F46",
        "text_main": "#F4F4F5", "text_sub": "#D4D4D8", "text_muted": "#A1A1AA",
        "stroke": "#000000", "stroke_width": 1.8, "off_default": "#1C1C21",
        "black_key_off": "#09090B", "active_override": "#E4E4E7", "nut_preset": "bone",
        "highlight_default": "#71717A",
    },
    "phosphor": {
        "desc": "Retro Devuan CRT Green Terminal",
        "page_bg": "#030D06", "card_bg": "#071A0D", "card_border": "#15803D",
        "text_main": "#DCFCE7", "text_sub": "#86EFAC", "text_muted": "#22C55E",
        "stroke": "#020804", "stroke_width": 1.8, "off_default": "#0C2915",
        "black_key_off": "#030D06", "active_override": "#10B981", "nut_preset": "emerald",
        "highlight_default": "#15803D",
    },
}
def load_cover_font_css(font_path_arg=None, max_depth=5):
    """Loads a bare .otf/.ttf/.woff/.woff2 font or extracts one from a .pk3/.zip archive up to max_depth."""
    hard_cap = 16
    depth_limit = max(0, min(hard_cap, int(max_depth)))

    def _encode_font_bytes(data, filename):
        ext = os.path.splitext(filename.lower())[1]
        if ext not in FONT_EXT_MIME:
            return None
        mime, fmt = FONT_EXT_MIME[ext]
        b64 = base64.b64encode(data).decode("ascii")
        return (
            f'@font-face {{ font-family: "CustomCoverFont"; '
            f'src: url("data:{mime};base64,{b64}") format("{fmt}"); '
            f'font-weight: normal; font-style: normal; }}'
        )

    def _scan_archive(arc_path, member_hint=None):
        if not os.path.isfile(arc_path) or not zipfile.is_zipfile(arc_path):
            return None
        try:
            with zipfile.ZipFile(arc_path, "r") as zf:
                candidates = []
                for info in zf.infolist():
                    if info.is_dir():
                        continue
                    norm_name = info.filename.replace("\\", "/")
                    if norm_name.startswith("__MACOSX/") or "/." in norm_name:
                        continue
                    depth = norm_name.count("/")
                    if depth > depth_limit:
                        continue
                    ext = os.path.splitext(norm_name.lower())[1]
                    if ext not in FONT_EXT_MIME:
                        continue
                    if member_hint and member_hint.lower() not in norm_name.lower():
                        continue
                    candidates.append((depth, norm_name, info))
                candidates.sort(key=lambda item: (item[0], item[1]))
                if candidates:
                    _, chosen_name, chosen_info = candidates[0]
                    return _encode_font_bytes(zf.read(chosen_info), chosen_name)
        except Exception:
            return None
        return None

    def _load_target(target_spec):
        member_hint = None
        path_part = target_spec
        if ":" in target_spec and not os.path.exists(target_spec):
            left, right = target_spec.split(":", 1)
            if os.path.exists(left):
                path_part, member_hint = left, right
        if not os.path.isfile(path_part):
            return None
        ext = os.path.splitext(path_part.lower())[1]
        if ext in FONT_EXT_MIME:
            try:
                with open(path_part, "rb") as fh:
                    return _encode_font_bytes(fh.read(), path_part)
            except Exception:
                return None
        if ext in (".pk3", ".zip"):
            return _scan_archive(path_part, member_hint=member_hint)
        return None

    if font_path_arg:
        css = _load_target(font_path_arg)
        if css:
            return css, True
        return "", False

    # Auto-discovery next to the script (./ and ./fonts/)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    search_dirs = [script_dir, os.path.join(script_dir, "fonts")]
    for d in search_dirs:
        if not os.path.isdir(d):
            continue
        try:
            entries = sorted(os.listdir(d))
        except Exception:
            continue
        for fname in entries:
            fpath = os.path.join(d, fname)
            if not os.path.isfile(fpath):
                continue
            ext = os.path.splitext(fname.lower())[1]
            if ext in FONT_EXT_MIME or ext in (".pk3", ".zip"):
                css = _load_target(fpath)
                if css:
                    return css, True

    return "", False


def svg_to_img(svg_str, alt="", style=""):
    b64 = base64.b64encode(svg_str.encode("utf-8")).decode("ascii")
    st_attr = f' style="{style}"' if style else ""
    return f'<img src="data:image/svg+xml;base64,{b64}" alt="{alt}"{st_attr}/>'


def shade_hex(hex_color, mode, amount):
    if mode == "none" or amount <= 0:
        return hex_color
    h = hex_color.lstrip("#")
    if len(h) != 6:
        return hex_color
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    amt = max(0.0, min(0.85, amount))
    if mode == "darker":
        r = int(r * (1.0 - amt))
        g = int(g * (1.0 - amt))
        b = int(b * (1.0 - amt))
    elif mode == "lighter":
        eff = amt * 0.65
        r = int(r + (255 - r) * eff)
        g = int(g + (255 - g) * eff)
        b = int(b + (255 - b) * eff)
    return f"#{r:02X}{g:02X}{b:02X}"


def make_torus_svg(
    active_pcs, on_color, off_color, stroke_color, stroke_width, text_muted,
    rotate_steps=-1, show_root_dot=True, torus_labels=None, rotate_labels=True,
    show_nut=False, nut_color="#64748B", root_shade_mode="none", root_shade_amount=0.24,
    shape="round", r_outer=78, r_inner=34, size=196
):
    cx, cy = size / 2, size / 2
    scale_f = size / 196.0
    ro = r_outer * scale_f
    ri = r_inner * scale_f
    active_set = set(active_pcs)
    elems = []

    for i in range(12):
        center_deg = -90 + (i + rotate_steps) * 30
        start_deg = center_deg - 15
        end_deg = center_deg + 15
        a1 = math.radians(start_deg)
        a2 = math.radians(end_deg)

        x1_out = cx + ro * math.cos(a1)
        y1_out = cy + ro * math.sin(a1)
        x2_out = cx + ro * math.cos(a2)
        y2_out = cy + ro * math.sin(a2)

        x2_in = cx + ri * math.cos(a2)
        y2_in = cy + ri * math.sin(a2)
        x1_in = cx + ri * math.cos(a1)
        y1_in = cy + ri * math.sin(a1)

        base_fill = on_color if i in active_set else off_color
        fill = shade_hex(base_fill, root_shade_mode, root_shade_amount) if i == 0 else base_fill

        if shape == "faceted":
            d = (
                f"M {x1_out:.2f} {y1_out:.2f} "
                f"L {x2_out:.2f} {y2_out:.2f} "
                f"L {x2_in:.2f} {y2_in:.2f} "
                f"L {x1_in:.2f} {y1_in:.2f} Z"
            )
        else:
            d = (
                f"M {x1_out:.2f} {y1_out:.2f} "
                f"A {ro:.2f} {ro:.2f} 0 0 1 {x2_out:.2f} {y2_out:.2f} "
                f"L {x2_in:.2f} {y2_in:.2f} "
                f"A {ri:.2f} {ri:.2f} 0 0 0 {x1_in:.2f} {y1_in:.2f} Z"
            )
        elems.append(
            f'<path d="{d}" fill="{fill}" stroke="{stroke_color}" '
            f'stroke-width="{stroke_width}" stroke-linejoin="round"/>'
        )

    if show_nut:
        nut_deg = -90 + rotate_steps * 30 + 15
        an = math.radians(nut_deg)
        nx1 = cx + (ri - 4 * scale_f) * math.cos(an)
        ny1 = cy + (ri - 4 * scale_f) * math.sin(an)
        nx2 = cx + (ro + 5 * scale_f) * math.cos(an)
        ny2 = cy + (ro + 5 * scale_f) * math.sin(an)
        elems.append(
            f'<line x1="{nx1:.2f}" y1="{ny1:.2f}" x2="{nx2:.2f}" y2="{ny2:.2f}" '
            f'stroke="{nut_color}" stroke-width="{3.2 * scale_f:.2f}" stroke-linecap="round"/>'
        )

    if show_root_dot:
        dot_deg = -90 + rotate_steps * 30
        ad = math.radians(dot_deg)
        dx = cx + (ro + 7.5 * scale_f) * math.cos(ad)
        dy = cy + (ro + 7.5 * scale_f) * math.sin(ad)
        elems.append(f'<circle cx="{dx:.2f}" cy="{dy:.2f}" r="{3.4 * scale_f:.2f}" fill="{text_muted}"/>')

    if torus_labels:
        for idx, lbl in torus_labels.items():
            ldeg = -90 + (idx + rotate_steps) * 30
            al = math.radians(ldeg)
            lx = cx + (ro + 11.5 * scale_f) * math.cos(al)
            ly = cy + (ro + 11.5 * scale_f) * math.sin(al)
            rot_attr = f' transform="rotate({ldeg + 90:.1f} {lx:.2f} {ly:.2f})"' if rotate_labels else ""
            elems.append(
                f'<text x="{lx:.2f}" y="{ly:.2f}" font-family="sans-serif" font-size="{9.5 * scale_f:.1f}" '
                f'font-weight="800" fill="{text_muted}" text-anchor="middle" '
                f'dominant-baseline="central"{rot_attr}>{lbl}</text>'
            )

    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">{"".join(elems)}</svg>'


def make_strip_svg(
    active_pcs, on_color, off_color, stroke_color, stroke_width, text_main, text_muted,
    fret_w=30.0, extra_frets=4, show_root_dot=True, show_numbers=True, show_inlays=True,
    zero_marker="dots", show_nut=True, nut_style="outside", nut_color="#64748B",
    root_shade_mode="darker", root_shade_amount=0.24
):
    total_frets = 12 + max(0, extra_frets)
    w = total_frets * fret_w
    top_y = 11 if (show_root_dot or (show_nut and nut_style == "outside")) else 2
    rect_h = 34
    h = top_y + rect_h + (24 if (show_numbers or show_inlays) else 4)
    active_set = set(active_pcs)
    elems = []

    if show_root_dot:
        elems.append(f'<circle cx="{fret_w / 2:.2f}" cy="5" r="3.2" fill="{text_muted}"/>')

    for i in range(total_frets):
        pc = i % 12
        x = i * fret_w
        is_ghost = i >= 12
        base_fill = on_color if pc in active_set else off_color
        fill = shade_hex(base_fill, root_shade_mode, root_shade_amount) if i == 0 else base_fill
        op = ' fill-opacity="0.34" stroke-opacity="0.45"' if is_ghost else ""
        elems.append(
            f'<rect x="{x:.2f}" y="{top_y}" width="{fret_w:.2f}" height="{rect_h}" '
            f'fill="{fill}" stroke="{stroke_color}" stroke-width="{stroke_width}"{op}/>'
        )

        cx = x + fret_w / 2
        if show_numbers:
            ny = top_y + rect_h + 11
            fw = "800" if pc in active_set else "500"
            col = text_main if (pc in active_set and not is_ghost) else text_muted
            elems.append(
                f'<text x="{cx:.2f}" y="{ny}" font-family="sans-serif" font-size="9" '
                f'font-weight="{fw}" fill="{col}" text-anchor="middle">{i}</text>'
            )

        if show_inlays:
            iy = top_y + rect_h + (19 if show_numbers else 9)
            if i == 0:
                if zero_marker == "dots":
                    elems.append(f'<circle cx="{cx - 3.2:.2f}" cy="{iy}" r="2.1" fill="{text_muted}"/>')
                    elems.append(f'<circle cx="{cx + 3.2:.2f}" cy="{iy}" r="2.1" fill="{text_muted}"/>')
                elif zero_marker == "bar":
                    elems.append(
                        f'<rect x="{x + 5:.2f}" y="{iy - 1.5:.2f}" width="{fret_w - 10:.2f}" '
                        f'height="3" rx="1.5" fill="{text_muted}"/>'
                    )
            elif pc in (3, 5, 7, 9):
                elems.append(f'<circle cx="{cx:.2f}" cy="{iy}" r="2.1" fill="{text_muted}"/>')
            elif pc == 0 and i > 0:
                elems.append(f'<circle cx="{cx - 3.2:.2f}" cy="{iy}" r="2.1" fill="{text_muted}"/>')
                elems.append(f'<circle cx="{cx + 3.2:.2f}" cy="{iy}" r="2.1" fill="{text_muted}"/>')

    if extra_frets > 0:
        ox = 12 * fret_w
        elems.append(
            f'<line x1="{ox:.2f}" y1="{top_y - 2}" x2="{ox:.2f}" y2="{top_y + rect_h + 2}" '
            f'stroke="{text_muted}" stroke-width="1.8" stroke-dasharray="3,2"/>'
        )

    if show_nut:
        nx = fret_w
        if nut_style == "outside":
            elems.append(
                f'<line x1="{nx:.2f}" y1="{top_y - 7}" x2="{nx:.2f}" y2="{top_y - 1}" '
                f'stroke="{nut_color}" stroke-width="3.2" stroke-linecap="round"/>'
            )
            elems.append(
                f'<line x1="{nx:.2f}" y1="{top_y + rect_h + 1}" x2="{nx:.2f}" y2="{top_y + rect_h + 7}" '
                f'stroke="{nut_color}" stroke-width="3.2" stroke-linecap="round"/>'
            )
        else:
            elems.append(
                f'<line x1="{nx:.2f}" y1="{top_y - 2}" x2="{nx:.2f}" y2="{top_y + rect_h + 2}" '
                f'stroke="{nut_color}" stroke-width="3.4" stroke-linecap="round"/>'
            )

    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{h:.0f}" viewBox="0 0 {w:.0f} {h:.0f}">{"".join(elems)}</svg>'


def make_keyboard_svg(
    active_pcs, on_color, white_off, black_off, stroke_color, stroke_width, text_main, text_muted,
    root_semi=0, root_label=None, extra_keys=4, show_root_dot=True, show_numbers=True,
    root_shade_mode="darker", root_shade_amount=0.24, white_h=44.0, white_w=46.0, soft_tint=False
):
    total_semis = 12 + max(0, extra_keys)
    white_pcs = {0, 2, 4, 5, 7, 9, 11}

    black_w = white_w * 0.61
    black_h = white_h * 0.62
    left_pad = 24.0 if root_label else 0.0
    top_y = 10.0 if show_root_dot else 2.0

    white_keys = []
    black_keys = []
    w_cursor = 0.0
    for step in range(total_semis):
        abs_semi = (root_semi + step) % 12
        if abs_semi in white_pcs:
            white_keys.append((step, w_cursor))
            w_cursor += white_w
        else:
            bx = w_cursor - (black_w * 0.5)
            black_keys.append((step, bx))

    w = left_pad + max(w_cursor, white_w) + 2.0
    h = top_y + white_h + (14.0 if show_numbers else 3.0)
    active_set = set(active_pcs)
    eff_on = shade_hex(on_color, "lighter", 0.28) if soft_tint else on_color
    elems = []

    if root_label:
        elems.append(
            f'<text x="{left_pad - 5:.1f}" y="{top_y + white_h * 0.55:.1f}" font-family="sans-serif" '
            f'font-size="9.5" font-weight="800" fill="{text_muted}" text-anchor="end">{root_label}</text>'
        )

    if show_root_dot:
        dot_x = left_pad + (white_w * 0.5 if root_semi in white_pcs else 0.0)
        elems.append(f'<circle cx="{dot_x:.2f}" cy="4.5" r="3.0" fill="{text_muted}"/>')

    for step, wx in white_keys:
        pc = step % 12
        x = left_pad + wx
        is_ghost = step >= 12
        base_fill = eff_on if pc in active_set else white_off
        fill = shade_hex(base_fill, root_shade_mode, root_shade_amount) if step == 0 else base_fill
        op = ' fill-opacity="0.34" stroke-opacity="0.45"' if is_ghost else ""
        elems.append(
            f'<rect x="{x:.2f}" y="{top_y:.2f}" width="{white_w:.2f}" height="{white_h:.2f}" '
            f'rx="2" fill="{fill}" stroke="{stroke_color}" stroke-width="{stroke_width}"{op}/>'
        )
        if show_numbers:
            fw = "800" if pc in active_set else "500"
            col = text_main if (pc in active_set and not is_ghost) else text_muted
            elems.append(
                f'<text x="{x + white_w / 2:.2f}" y="{top_y + white_h + 10.5:.2f}" '
                f'font-family="sans-serif" font-size="8" font-weight="{fw}" '
                f'fill="{col}" text-anchor="middle">{step}</text>'
            )

    for step, bx in black_keys:
        pc = step % 12
        x = left_pad + bx
        is_ghost = step >= 12
        base_fill = eff_on if pc in active_set else black_off
        fill = shade_hex(base_fill, root_shade_mode, root_shade_amount) if step == 0 else base_fill
        op = ' fill-opacity="0.38" stroke-opacity="0.5"' if is_ghost else ""
        elems.append(
            f'<rect x="{x:.2f}" y="{top_y:.2f}" width="{black_w:.2f}" height="{black_h:.2f}" '
            f'rx="2" fill="{fill}" stroke="{stroke_color}" stroke-width="{stroke_width}"{op}/>'
        )
        if show_numbers:
            fw = "800" if pc in active_set else "500"
            col = "#FFFFFF" if pc in active_set else "#94A3B8"
            elems.append(
                f'<text x="{x + black_w / 2:.2f}" y="{top_y + black_h - 4.5:.2f}" '
                f'font-family="sans-serif" font-size="7.2" font-weight="{fw}" '
                f'fill="{col}" text-anchor="middle">{step}</text>'
            )

    if extra_keys > 0:
        oct_x = left_pad
        for s in range(12):
            if ((root_semi + s) % 12) in white_pcs:
                oct_x += white_w
        elems.append(
            f'<line x1="{oct_x:.2f}" y1="{top_y - 2:.2f}" x2="{oct_x:.2f}" y2="{top_y + white_h + 2:.2f}" '
            f'stroke="{text_muted}" stroke-width="1.8" stroke-dasharray="3,2"/>'
        )

    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{h:.0f}" viewBox="0 0 {w:.0f} {h:.0f}">{"".join(elems)}</svg>'
def build_front_cover_v25_emblem_html(cover_theme_cfg, args, torus_labels, cover_font_family):
    tc = dict(cover_theme_cfg)
    tc.setdefault("stroke_w", tc.get("stroke_width", 1.6))
    _ov = tc.get("active_override")
    tc.setdefault("override_colors", (_ov, tc.get("off_default", "#FFFFFF")) if _ov else None)
    _sec, _nm, _sub, _deg, _stp, _on, _off, _pcs = find_scale_by_query(args.cover_scale, fallback_idx=6)
    cover_sc = {"name": _nm, "degrees": _deg, "on": _on, "off": _off, "pcs": _pcs}
    on_col, off_col = tc["override_colors"] if tc["override_colors"] else (cover_sc["on"], cover_sc["off"])
    if args.cover_color:
        parts = args.cover_color.split(":")
        on_col = parts[0]
        if len(parts) > 1:
            off_col = parts[1]

    torus_svg = make_torus_svg(
        cover_sc["pcs"], on_col, off_col, tc["stroke"], tc["stroke_w"] * 1.15, tc["text_muted"],
        rotate_steps=args.cover_rotate, show_root_dot=True, torus_labels=torus_labels,
        rotate_labels=args.rotate_labels, show_nut=False,
        root_shade_mode=args.root_shade, root_shade_amount=args.root_shade_amount,
        shape=args.cover_shape, r_outer=118, r_inner=52, size=296
    )
    torus_img = svg_to_img(torus_svg, alt=f"{cover_sc['name']} Cover Torus")

    title_html = html.escape(args.title)
    subtitle_html = html.escape(args.subtitle)

    if args.cover_style == "grimoire":
        return f"""
        <div class="cover-page" style="background:{tc['page_bg']}; color:{tc['text_main']};">
          <div class="cover-frame-grimoire" style="border-color:{tc['card_border']};">
            <div class="grimoire-top-rule" style="border-color:{tc['text_muted']};"></div>
            <div class="grimoire-title" style="font-family:{cover_font_family}; color:{tc['text_main']};">{title_html}</div>
            <div class="grimoire-subtitle" style="color:{tc['text_muted']};">{subtitle_html}</div>
            <div class="grimoire-torus-wrap">{torus_img}</div>
            <div class="grimoire-bottom-imprint" style="color:{tc['text_muted']};">
              GUITAR &amp; KEYBOARD EDITION &bull; 48 SCALES &amp; ARPEGGIO RINGS &bull; CC0 1.0
            </div>
            <div class="grimoire-bottom-rule" style="border-color:{tc['text_muted']};"></div>
          </div>
        </div>
        """

    return f"""
    <div class="cover-page" style="background:{tc['page_bg']}; color:{tc['text_main']};">
      <div class="cover-frame-detailed" style="background:{tc['card_bg']}; border-color:{tc['card_border']};">
        <div class="detailed-kicker" style="color:{tc['text_muted']};">CC0 1.0 PUBLIC DOMAIN EDITION &bull; DUAL-INSTRUMENT VISUAL REFERENCE</div>
        <div class="detailed-title" style="font-family:{cover_font_family}; color:{tc['text_main']};">{title_html}</div>
        <div class="detailed-subtitle" style="color:{tc['text_muted']};">{subtitle_html}</div>
        <div class="detailed-torus-wrap">{torus_img}</div>
        <div class="detailed-emblem-caption" style="color:{tc['text_muted']};">
          COVER EMBLEM: {html.escape(cover_sc['name'].upper())} ({html.escape(cover_sc['degrees'])})
        </div>
        <div class="detailed-footer" style="border-color:{tc['card_border']}; color:{tc['text_muted']};">
          48 SCALES, MODES &amp; BAROQUE ARPEGGIO RINGS &bull; GUITAR LOOPS (0&ndash;15) &amp; KEYBOARD TRANSPOSITIONS
        </div>
      </div>
    </div>
    """




def parse_note_to_semi(token):
    t = token.strip()
    if t.isdigit():
        return int(t) % 12
    key = t.lower()
    if key in NOTE_TO_SEMI:
        return NOTE_TO_SEMI[key]
    raise ValueError(f"Unknown note name: '{token}'. Use C, C#, Db, D, Eb, E, F, F#, Gb, G, Ab, A, Bb, B, or 0-11.")



def find_scale_by_query(query, fallback_idx=0):
    def _to_tuple(d):
        return (d["section"], d["name"], d["subtitle"], d["degrees"], d["steps"], d["on"], d["off"], d["pcs"])
    q = (query or "").strip().lower()
    if q:
        for item in SCALES:
            if item["name"].lower() == q:
                return _to_tuple(item)
        for item in SCALES:
            if q in item["name"].lower():
                return _to_tuple(item)
    return _to_tuple(SCALES[fallback_idx % len(SCALES)])

def is_scale_highlighted(scale_name, highlight_list):
    if not highlight_list:
        return False
    sn = scale_name.strip().lower()
    return any(sn == h.strip().lower() for h in highlight_list)


def resolve_highlight_color(args, theme_cfg, scale_on_color):
    hc = (args.highlight_color or "auto").strip().lower()
    if hc == "auto":
        return theme_cfg.get("highlight_default", "#94A3B8")
    elif hc == "scale":
        return scale_on_color
    return args.highlight_color


def build_front_cover_html(cover_theme_cfg, args, torus_labels, cover_font_family='Georgia, serif'):
    if getattr(args, 'cover_emblem', 'classic') == 'v25':
        return build_front_cover_v25_emblem_html(cover_theme_cfg, args, torus_labels, cover_font_family)
    _, c_name, c_sub, _, _, c_on, c_off, c_pcs = find_scale_by_query(args.cover_scale, fallback_idx=6)
    eff_on = cover_theme_cfg["active_override"] or c_on
    eff_off = cover_theme_cfg["off_default"] if c_off == "#FFFFFF" else c_off
    if args.cover_color:
        if ":" in args.cover_color:
            eff_on, eff_off = args.cover_color.split(":", 1)
        else:
            eff_on = args.cover_color

    r_in = args.keyboard_torus_inner if args.cover_shape == "faceted" else 34.0
    cover_svg = make_torus_svg(
        c_pcs, eff_on, eff_off, cover_theme_cfg["stroke"], cover_theme_cfg["stroke_width"] + 0.5,
        cover_theme_cfg["text_muted"], rotate_steps=args.cover_rotate,
        show_root_dot=not args.no_root_dot,
        torus_labels={},
        rotate_labels=not (not args.rotate_labels),
        show_nut=False, root_shade_mode="none",
        shape=args.cover_shape, r_outer=80, r_inner=r_in, size=310
    )
    cover_img = svg_to_img(cover_svg, alt=f"{c_name} Cover Emblem", style="display:block; margin:0 auto;")

    if args.cover_style == "grimoire":
        return f"""
        <div class="page cover-page" style="background:{cover_theme_cfg['page_bg']}; color:{cover_theme_cfg['text_main']};">
            <div class="cover-frame cover-grimoire" style="border-color:{cover_theme_cfg['card_border']}; background:{cover_theme_cfg['page_bg']};">
                <div class="grimoire-top">
                    <div class="grimoire-title" style="color:{cover_theme_cfg['text_main']};">{args.title}</div>
                    <div class="grimoire-rule" style="background:{cover_theme_cfg['card_border']};"></div>
                    <div class="grimoire-sub" style="color:{cover_theme_cfg['text_sub']};">{args.subtitle}</div>
                </div>
                <div class="grimoire-emblem">{cover_img}</div>
                <div class="grimoire-bottom" style="color:{cover_theme_cfg['text_muted']};">
                    <span>GUITAR &amp; KEYBOARD EDITION &bull; 48 SCALES &amp; ARPEGGIOS &bull; CC0</span>
                </div>
            </div>
        </div>
        """

    return f"""
    <div class="page cover-page" style="background:{cover_theme_cfg['page_bg']}; color:{cover_theme_cfg['text_main']};">
        <div class="cover-frame" style="border-color:{cover_theme_cfg['card_border']}; background:{cover_theme_cfg['card_bg']};">
            <div class="cover-top">
                <div class="cover-kicker" style="color:{cover_theme_cfg['text_muted']};">PUBLIC DOMAIN MUSIC THEORY REFERENCE &bull; CC0 1.0 UNIVERSAL</div>
                <div class="cover-title" style="color:{cover_theme_cfg['text_main']};">{args.title}</div>
                <div class="cover-sub" style="color:{cover_theme_cfg['text_sub']};">{args.subtitle}</div>
            </div>
            <div class="cover-center">
                {cover_img}
                <div class="cover-emblem-caption" style="color:{cover_theme_cfg['text_muted']};">
                    Featured Ring: <strong style="color:{cover_theme_cfg['text_main']};">{c_name}</strong> &mdash; {c_sub}
                </div>
            </div>
            <div class="cover-bottom" style="border-top-color:{cover_theme_cfg['card_border']};">
                <div class="cover-stats" style="color:{cover_theme_cfg['text_main']};">
                    <span>48 Scales, Modes &amp; Baroque Arpeggios</span>
                    <span>&bull;</span>
                    <span>12-Tone Torus + Guitar Fret &amp; Piano Keyboard Loops</span>
                </div>
                <div class="cover-edition" style="color:{cover_theme_cfg['text_muted']};">
                    Edition: {args.instrument.upper()} &bull; Interior Theme: {args.theme.upper()} &bull; Cover Theme: {cover_theme_cfg.get('name', 'grimoire').upper()}
                </div>
            </div>
        </div>
    </div>
    """


def build_back_cover_html(back_theme_cfg, args, torus_labels, cover_font_family='Georgia, serif', toc_info=None):
    _, b_name, b_sub, b_deg, b_int, b_on, b_off, b_pcs = find_scale_by_query(args.back_scale, fallback_idx=0)
    eff_on = back_theme_cfg["active_override"] or b_on
    eff_off = back_theme_cfg["off_default"] if b_off == "#FFFFFF" else b_off
    if args.back_color:
        if ":" in args.back_color:
            eff_on, eff_off = args.back_color.split(":", 1)
        else:
            eff_on = args.back_color

    b_root_semi = parse_note_to_semi(args.back_keyboard_root)
    b_root_lbl = SEMI_TO_LABEL[b_root_semi]

    t_shape = "faceted" if "faceted" in args.back_layout else "round"
    t_inner = args.keyboard_torus_inner if t_shape == "faceted" else 34.0
    torus_svg = make_torus_svg(
        b_pcs, eff_on, eff_off, back_theme_cfg["stroke"], back_theme_cfg["stroke_width"],
        back_theme_cfg["text_muted"], rotate_steps=args.back_rotate,
        show_root_dot=not args.no_root_dot,
        torus_labels={},
        rotate_labels=not (not args.rotate_labels),
        show_nut=False, root_shade_mode="none",
        shape=t_shape, r_outer=78, r_inner=t_inner, size=144
    )
    torus_img = svg_to_img(torus_svg, alt=f"{b_name} Torus", style="display:block; margin:0 auto;")

    s_shade = None if None else (
        args.root_shade if 'strip' in ("strip", "both") else "none"
    )
    if "piano" in args.back_layout:
        strip_svg = make_keyboard_svg(
            b_pcs, eff_on, eff_off, back_theme_cfg["black_key_off"],
            back_theme_cfg["stroke"], back_theme_cfg["stroke_width"],
            back_theme_cfg["text_main"], back_theme_cfg["text_muted"],
            root_semi=b_root_semi, root_label=b_root_lbl, extra_keys=args.extra_frets,
            show_root_dot=not args.no_root_dot, show_numbers=not args.no_numbers,
            root_shade_mode=s_shade, root_shade_amount=args.root_shade_amount,
            white_h=44.0, soft_tint=False
        )
    else:
        strip_svg = make_strip_svg(
            b_pcs, eff_on, eff_off, back_theme_cfg["stroke"], back_theme_cfg["stroke_width"],
            back_theme_cfg["text_main"], back_theme_cfg["text_muted"],
            fret_w=30.0, extra_frets=args.extra_frets,
            show_root_dot=not args.no_root_dot, show_numbers=not args.no_numbers,
            show_inlays=not args.no_inlays, zero_marker=args.zero_marker,
            show_nut=True, nut_style=args.nut_style,
            nut_color=NUT_PRESETS[back_theme_cfg["nut_preset"]][0],
            root_shade_mode=s_shade, root_shade_amount=args.root_shade_amount
        )
    strip_img = svg_to_img(strip_svg, alt=f"{b_name} Back Cover Strip", style="max-width:100%; height:auto; display:block; margin:0 auto;")

    if args.back_layout == "faceted":
        graphic_inner = f'<div style="text-align:center;">{torus_img}</div>'
    elif args.back_layout == "piano":
        graphic_inner = f'<div style="text-align:center;">{strip_img}</div>'
    else:
        graphic_inner = f"""
        <table class="back-graphic-table" cellspacing="0" cellpadding="0">
            <tr>
                <td class="back-torus-cell">{torus_img}</td>
                <td class="back-strip-cell">{strip_img}</td>
            </tr>
        </table>
        """

    graphic_block = f"""
    <div class="back-graphic-card" style="border-color:{back_theme_cfg['card_border']}; background:{back_theme_cfg['card_bg']};">
        <div class="back-graphic-head">
            <span style="color:{back_theme_cfg['text_main']}; font-weight:800;">{b_name}</span>
            <span style="color:{back_theme_cfg['text_muted']}; font-size:9.5px;">&nbsp;&mdash; {b_sub} &bull; Degrees: {b_deg}</span>
        </div>
        {graphic_inner}
    </div>
    """

    ti = toc_info or {}
    g_start, k_start = ti.get("guitar_start"), ti.get("kb_start")
    a_start, t_start = ti.get("atlas_start"), ti.get("trans_start")
    tot_pg = ti.get("total_pages")
    sc_list = ti.get("scales") or SCALES
    pp = max(1, int(getattr(args, "per_page", 3)))

    def _part_pg(prefix):
        if not g_start:
            return ""
        for idx_s, s_item in enumerate(sc_list):
            if s_item["part"].startswith(prefix):
                return f" (p. {g_start + (idx_s // pp)})"
        return ""

    p1_pg, p2_pg, p3_pg, p4_pg = _part_pg("Part 1:"), _part_pg("Part 2:"), _part_pg("Part 3:"), _part_pg("Part 4:")
    p5_pg, p6_pg, p7_pg, p8_pg = _part_pg("Part 5:"), _part_pg("Part 6:"), _part_pg("Part 7:"), _part_pg("Part 8:")
    kb_tag = f" &bull; Keyboard (p. {k_start})" if k_start else ""
    atl_tag = f" (p. {a_start})" if a_start else ""
    trn_tag = f" (p. {t_start})" if t_start else ""
    prog_name = os.path.basename(__file__)
    cli_flags = "--book" + (" --atlas" if a_start else "") + (" --transitions" if t_start else "")

    if args.back_style == "grimoire":
        extra_cells = []
        if k_start:
            extra_cells.append(f"<strong>Synth / Piano Loops:</strong> {len(sc_list)} Scales (p. {k_start})")
        if a_start:
            extra_cells.append(f"<strong>24-Fret Multi-Instrument Atlas:</strong> 12 Keys{atl_tag}")
        if t_start:
            extra_cells.append(f"<strong>Scale Transition Guide:</strong> {len(MODULATION_PLAYBOOK)} Recipes{trn_tag}")
        if not extra_cells:
            extra_cells.append(f'<span style="color:{back_theme_cfg["text_muted"]};">CC0 1.0 Public Domain &bull; Dual-Instrument Edition</span>')
        elif len(extra_cells) % 2 == 1:
            extra_cells.append(f'<span style="color:{back_theme_cfg["text_muted"]};">CC0 1.0 Public Domain &bull; {tot_pg} Interior Pages</span>')

        extra_rows = []
        for i_c in range(0, len(extra_cells), 2):
            c_left = extra_cells[i_c]
            c_right = extra_cells[i_c + 1] if i_c + 1 < len(extra_cells) else ""
            extra_rows.append(f"<tr><td>{c_left}</td><td>{c_right}</td></tr>")

        first_extra = extra_rows[0].replace("<tr><td>", "").replace("</td></tr>", "").split("</td><td>")[0]
        top_block = f"""
        <div class="back-grimoire-top">
            <div class="back-grimoire-heading" style="color:{back_theme_cfg['text_main']};">{args.title}</div>
            <div class="grimoire-rule" style="background:{back_theme_cfg['card_border']};"></div>
            <table class="back-toc-table" style="color:{back_theme_cfg['text_sub']};">
                <tr>
                    <td><strong>Part 1:</strong> Recording Session Core{p1_pg}</td>
                    <td><strong>Part 5:</strong> Complete Melodic Minor Family{p5_pg}</td>
                </tr>
                <tr>
                    <td><strong>Part 2:</strong> Byzantine, Arabic &amp; Exotic Scales{p2_pg}</td>
                    <td><strong>Part 6:</strong> Symmetrical, Bebop &amp; Mystic Loops{p6_pg}</td>
                </tr>
                <tr>
                    <td><strong>Part 3:</strong> Essential Diatonic Modes &amp; Pentatonics{p3_pg}</td>
                    <td><strong>Part 7:</strong> Baroque &amp; Cathedral Arpeggio Rings{p7_pg}</td>
                </tr>
                <tr>
                    <td><strong>Part 4:</strong> World &amp; Japanese Pentatonics{p4_pg}</td>
                    <td><strong>Part 8:</strong> Extended Parent &amp; Chromatic{p8_pg}</td>
                </tr>
                {"".join(extra_rows)}
            </table>
        </div>
        """
    else:
        extra_desc = ""
        if a_start and t_start:
            extra_desc = ", plus a 12-key 24-fret multi-instrument atlas and scale transition playbook"
        elif a_start:
            extra_desc = ", plus a 12-key 24-fret multi-instrument atlas"
        elif t_start:
            extra_desc = ", plus a songwriter's scale transition and modulation guide"

        top_block = f"""
        <div class="back-top">
            <div class="back-heading" style="color:{back_theme_cfg['text_main']};">About This Compendium</div>
            <p class="back-copy" style="color:{back_theme_cfg['text_sub']};">
                A visual geometric reference mapping {len(sc_list)} essential scales, exotic modes, Japanese pentatonics,
                symmetrical octatonic loops, and Baroque arpeggios onto a 12-semitone circular torus alongside
                unrolled single-string guitar fret strips and multi-root piano keyboard layouts{extra_desc}.
            </p>
            <table class="back-grid-table" cellspacing="0" cellpadding="0">
                <tr>
                    <td class="back-box-cell" style="padding-right:6px;">
                        <div class="back-box" style="border-color:{back_theme_cfg['card_border']}; background:{back_theme_cfg['card_bg']};">
                            <div class="back-box-title" style="color:{back_theme_cfg['text_main']};">Compendium Index</div>
                            <ul class="back-list" style="color:{back_theme_cfg['text_sub']};">
                                <li><strong>Part 1:</strong> Recording Session Core (7){p1_pg}</li>
                                <li><strong>Part 2:</strong> Byzantine, Arabic &amp; Exotic (10){p2_pg}</li>
                                <li><strong>Part 3:</strong> Essential Diatonic Modes &amp; Pentatonics (7){p3_pg}</li>
                                <li><strong>Part 4:</strong> World &amp; Japanese Pentatonics (5){p4_pg}</li>
                                <li><strong>Part 5:</strong> Complete Melodic Minor Family (7){p5_pg}</li>
                                <li><strong>Part 6:</strong> Symmetrical, Bebop &amp; Mystic Loops (6){p6_pg}</li>
                                <li><strong>Part 7:</strong> Baroque &amp; Cathedral Arpeggios (6){p7_pg}</li>
                                <li><strong>Part 8:</strong> Extended Parent &amp; Chromatic (12){p8_pg}{kb_tag}</li>
                                {('<li><strong>Part 9:</strong> 12-Key 24-Fret Atlas' + atl_tag + '</li>') if a_start else ""}
                                {('<li><strong>Part 10:</strong> Scale Transition Guide' + trn_tag + '</li>') if t_start else ""}
                            </ul>
                        </div>
                    </td>
                    <td class="back-box-cell" style="padding-left:6px;">
                        <div class="back-box" style="border-color:{back_theme_cfg['card_border']}; background:{back_theme_cfg['card_bg']};">
                            <div class="back-box-title" style="color:{back_theme_cfg['text_main']};">Reading the Loops &amp; Symbols</div>
                            <ul class="back-list" style="color:{back_theme_cfg['text_sub']};">
                                <li><strong>0 / Shaded Cell:</strong> Tonic Root (Open String or Key Root)</li>
                                <li><strong>12+ Ghosted Cells:</strong> Octave Loop Continuation</li>
                                <li><strong>Steps:</strong> H=1, W=2, m3=3, M3=4, Aug2=3 semitones</li>
                                <li><strong>Right Edge Tab:</strong> Highlighted Session Core Scale</li>
                            </ul>
                            <div class="back-cli" style="color:{back_theme_cfg['text_muted']}; border-top-color:{back_theme_cfg['card_border']};">
                                Regenerate on Devuan Linux:<br/>
                                <code>python3 {html.escape(prog_name)} {cli_flags}</code>
                            </div>
                        </div>
                    </td>
                </tr>
            </table>
        </div>
        """
    if args.back_graphic_pos == "top":
        body_sections = f'<div style="margin-bottom:24px;">{graphic_block}</div>{top_block}'
    elif args.back_graphic_pos == "middle":
        body_sections = f'{top_block}<div style="margin-top:48px;">{graphic_block}</div>'
    else:
        spacer = "165px" if args.back_style == "grimoire" else "70px"
        body_sections = f'{top_block}<div style="margin-top:{spacer};">{graphic_block}</div>'

    dedication_html = ""
    if not getattr(args, "no_dedication", False) and getattr(args, "dedication", ""):
        dedication_html = (
            f'<div class="dedication-line" style="color:{back_theme_cfg["text_muted"]};">'
            f'{html.escape(args.dedication)} &bull; CC0 1.0 Public Domain</div>'
        )

    return f"""
    <div class="page cover-page" style="background:{back_theme_cfg['page_bg']}; color:{back_theme_cfg['text_main']};">
        <div class="back-frame" style="border-color:{back_theme_cfg['card_border']}; background:{back_theme_cfg['page_bg']};">
            {body_sections}
            {dedication_html}
        </div>
    </div>
    """




def render_instrument_pages(scales, theme_cfg, args, torus_labels, mode, page_offset, total_pages):
    tc = theme_cfg
    per_page = 1 if (mode == "keyboard" and args.keyboard_all_roots) else args.per_page
    chunks = [scales[i:i + per_page] for i in range(0, len(scales), per_page)]
    pages_html = []

    primary_kb_semi = NOTE_TO_SEMI.get(args.keyboard_root.strip().lower(), 0)
    primary_kb_lbl = SEMI_TO_LABEL[primary_kb_semi]

    if mode == "keyboard":
        if args.keyboard_all_roots:
            extra_roots_list = [SEMI_TO_LABEL[s] for s in range(12) if s != primary_kb_semi]
        elif args.no_keyboard_extra_roots:
            extra_roots_list = []
        else:
            extra_roots_list = args.keyboard_extra_roots
    else:
        extra_roots_list = []

    for p_idx, chunk in enumerate(chunks):
        page_num = page_offset + p_idx
        cards_html = []

        for sc in chunk:
            name = sc["name"]
            on_col, off_col = tc["override_colors"] if tc["override_colors"] else (sc["on"], sc["off"])
            highlighted = is_scale_highlighted(name, args.highlight)

            if highlighted and args.highlight_side != "none":
                if args.highlight_color == "auto":
                    hl_col = tc["highlight_default"]
                elif args.highlight_color == "scale":
                    hl_col = on_col
                else:
                    hl_col = args.highlight_color

                if args.highlight_side == "left":
                    hl_style = f"border-left: 5px solid {hl_col};"
                else:
                    hl_style = f"border-right: 5px solid {hl_col};"
            else:
                hl_style = ""

            badge_html = ""
            if highlighted and args.highlight_badge:
                badge_html = f'<span class="core-badge" style="color:{tc["text_muted"]}; border-color:{tc["card_border"]};">&#9733; CORE</span>'

            if mode == "guitar":
                torus_svg = make_torus_svg(
                    sc["pcs"], on_col, off_col, tc["stroke"], tc["stroke_w"], tc["text_muted"],
                    rotate_steps=(0 if (not args.rotate_all and any(k.lower() in name.lower() for k in args.keep_unrotated)) else args.rotate), show_root_dot=not args.no_root_dot,
                    torus_labels=torus_labels, rotate_labels=args.rotate_labels,
                    show_nut=args.torus_nut, nut_color=tc["nut_color"],
                    root_shade_mode=(args.root_shade if getattr(args, "root_shade_target", "strip") in ("torus", "both") else "none"), root_shade_amount=args.root_shade_amount,
                    shape="round", r_outer=78, r_inner=34, size=184
                )
                right_svg = make_strip_svg(
                    sc["pcs"], on_col, off_col, tc["stroke"], tc["stroke_w"],
                    tc["text_main"], tc["text_muted"],
                    fret_w=29.5, extra_frets=args.extra_frets,
                    show_root_dot=not args.no_root_dot, show_numbers=not args.no_numbers,
                    show_inlays=not args.no_inlays, zero_marker=args.zero_marker,
                    show_nut=not args.no_nut, nut_style=args.nut_style, nut_color=tc["nut_color"],
                    root_shade_mode=args.root_shade, root_shade_amount=args.root_shade_amount
                )
                left_visual = svg_to_img(torus_svg, alt=f"{name} Torus")
                right_visual = svg_to_img(right_svg, alt=f"{name} Guitar Fret Strip", style="max-width:100%; height:auto;")
            else:
                torus_svg = make_torus_svg(
                    sc["pcs"], on_col, off_col, tc["stroke"], tc["stroke_w"], tc["text_muted"],
                    rotate_steps=args.keyboard_rotate_torus, show_root_dot=not args.no_root_dot,
                    torus_labels=torus_labels, rotate_labels=args.rotate_labels,
                    show_nut=False,
                    root_shade_mode=(args.root_shade if getattr(args, "root_shade_target", "strip") in ("torus", "both") else "none"), root_shade_amount=args.root_shade_amount,
                    shape="faceted", r_outer=78, r_inner=args.keyboard_torus_inner, size=176
                )
                left_visual = svg_to_img(torus_svg, alt=f"{name} Faceted Torus")

                kb_rows = []
                show_primary_lbl = bool(extra_roots_list)
                p_svg = make_keyboard_svg(
                    sc["pcs"], on_col, tc["key_white_off"], tc["key_black_off"],
                    tc["stroke"], tc["stroke_w"], tc["text_main"], tc["text_muted"],
                    root_semi=primary_kb_semi,
                    root_label=primary_kb_lbl if show_primary_lbl else None,
                    extra_keys=args.extra_frets,
                    show_root_dot=not args.no_root_dot, show_numbers=not args.no_numbers,
                    root_shade_mode=args.root_shade, root_shade_amount=args.root_shade_amount,
                    white_h=42.0 if not args.keyboard_all_roots else 32.0,
                    soft_tint=False
                )
                kb_rows.append(
                    f'<div class="kb-strip-row">{svg_to_img(p_svg, alt=f"{name} {primary_kb_lbl}", style="max-width:100%; height:auto;")}</div>'
                )

                ex_h = 28.0 if args.keyboard_all_roots else float(args.keyboard_extra_height)
                for r_tok in extra_roots_list:
                    r_semi = NOTE_TO_SEMI.get(r_tok.strip().lower())
                    if r_semi is None:
                        continue
                    r_lbl = SEMI_TO_LABEL[r_semi]
                    ex_svg = make_keyboard_svg(
                        sc["pcs"], on_col, tc["key_white_off"], tc["key_black_off"],
                        tc["stroke"], tc["stroke_w"], tc["text_main"], tc["text_muted"],
                        root_semi=r_semi, root_label=r_lbl,
                        extra_keys=args.extra_frets,
                        show_root_dot=False, show_numbers=not args.no_numbers,
                        root_shade_mode=args.root_shade, root_shade_amount=args.root_shade_amount,
                        white_h=ex_h, soft_tint=True
                    )
                    kb_rows.append(
                        f'<div class="kb-strip-row">{svg_to_img(ex_svg, alt=f"{name} {r_lbl}", style="max-width:100%; height:auto;")}</div>'
                    )
                right_visual = "".join(kb_rows)

            cards_html.append(f"""
            <div class="scale-card" style="background:{tc['card_bg']}; border-color:{tc['card_border']}; {hl_style}">
              <div class="card-header">
                <div class="card-title-row">
                  <span class="scale-name" style="color:{tc['text_main']};">{html.escape(name)}</span>
                  <span class="scale-sub" style="color:{tc['text_muted']};">&mdash; {html.escape(sc['subtitle'])}</span>
                  {badge_html}
                </div>
                <div class="card-meta" style="color:{tc['text_muted']};">
                  {html.escape(sc['section'])} &bull; Degrees: <strong>{html.escape(sc['degrees'])}</strong> &bull; Steps: {html.escape(sc['steps'])}
                </div>
              </div>
              <table class="card-body-table">
                <tr>
                  <td class="torus-cell">{left_visual}</td>
                  <td class="strip-cell">{right_visual}</td>
                </tr>
              </table>
            </div>
            """)

        ed_label = "GUITAR EDITION (SINGLE-STRING LOOPS)" if mode == "guitar" else "SYNTH / PIANO EDITION (TRANSPOSED KEYBOARD LOOPS)"
        pages_html.append(f"""
        <div class="sheet-page" style="background:{tc['page_bg']}; color:{tc['text_main']};">
          <div class="page-topbar" style="border-color:{tc['card_border']}; color:{tc['text_muted']};">
            <span>{html.escape(args.title.upper())} &bull; {ed_label}</span>
            <span>PAGE {page_num} OF {total_pages}</span>
          </div>
          {"".join(cards_html)}
        </div>
        """)

    return pages_html



# ============================================================================
# MULTI-INSTRUMENT 24-FRET ATLAS (6-STR, 8-STR, 5-BASS, 4-BASS + KEYBOARD)
# ============================================================================

ATLAS_ROOT_ORDER = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]

KEY_NOTE_SPELLINGS = {
    0:  ["C", "Db", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"],
    1:  ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"],
    2:  ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "G#", "A", "Bb", "B"],
    3:  ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"],
    4:  ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"],
    5:  ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"],
    6:  ["C", "C#", "D", "D#", "E", "E#", "F#", "G", "G#", "A", "A#", "B"],
    7:  ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"],
    8:  ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"],
    9:  ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "Bb", "B"],
    10: ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"],
    11: ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"],
}

ATLAS_INSTRUMENTS = [
    ("6-STRING GUITAR", "E A D G B E", [4, 9, 2, 7, 11, 4]),
    ("8-STRING GUITAR", "F# B E A D G B E", [6, 11, 4, 9, 2, 7, 11, 4]),
    ("5-STRING BASS", "B E A D G", [11, 4, 9, 2, 7]),
    ("4-STRING BASS", "E A D G", [4, 9, 2, 7]),
]


def _atlas_note_name(abs_semi, root_semi):
    return KEY_NOTE_SPELLINGS.get(root_semi % 12, SEMI_TO_LABEL)[abs_semi % 12]


def _atlas_position_markers(tuning_semis, root_semi, rel_pcs):
    low_open = tuning_semis[0]
    markers = {}
    for pc in sorted(set(rel_pcs)):
        abs_target = (root_semi + pc) % 12
        f = (abs_target - low_open) % 12
        if f == 0:
            markers[12] = f"P{len(markers) + 1}"
            markers[24] = f"P{len(markers) + 1}"
        else:
            markers[f] = f"P{len(markers) + 1}"
            if f + 12 <= 24:
                markers[f + 12] = f"P{len(markers) + 1}"
    return markers


def make_atlas_keyboard_svg(
    rel_pcs, root_semi, on_color, white_off, black_off, stroke_color, stroke_width,
    text_main, text_muted, root_shade_mode="darker", root_shade_amount=0.28,
    total_white_keys=36, white_h=54.0, show_labels=True
):
    white_pcs = {0, 2, 4, 5, 7, 9, 11}
    start_abs = root_semi - 12
    while (start_abs % 12) not in white_pcs:
        start_abs -= 1

    core_start = root_semi
    core_end = root_semi + 24
    white_w = 1000.0 / float(total_white_keys)
    black_w = white_w * 0.62
    black_h = white_h * 0.61
    top_y = 6.0
    h = top_y + white_h + 6.0

    white_keys = []
    black_keys = []
    w_idx = 0
    step_abs = start_abs
    while w_idx < total_white_keys:
        pc_abs = step_abs % 12
        if pc_abs in white_pcs:
            white_keys.append((step_abs, w_idx * white_w))
            w_idx += 1
        else:
            black_keys.append((step_abs, w_idx * white_w - black_w * 0.5))
        step_abs += 1
    if (step_abs % 12) not in white_pcs and w_idx == total_white_keys:
        black_keys.append((step_abs, w_idx * white_w - black_w * 0.5))

    rel_set = set(rel_pcs)
    elems = []

    for abs_s, wx in white_keys:
        rel = (abs_s - root_semi) % 12
        in_scale = rel in rel_set
        is_root = (rel == 0)
        is_core = (core_start <= abs_s < core_end)
        if in_scale:
            fill = shade_hex(on_color, root_shade_mode, root_shade_amount) if is_root else on_color
            op = "" if is_core else ' fill-opacity="0.22" stroke-opacity="0.45"'
        else:
            fill = white_off
            op = "" if is_core else ' fill-opacity="0.45" stroke-opacity="0.45"'
        elems.append(
            f'<rect x="{wx:.2f}" y="{top_y:.2f}" width="{white_w:.2f}" height="{white_h:.2f}" '
            f'rx="2" fill="{fill}" stroke="{stroke_color}" stroke-width="{stroke_width}"{op}/>'
        )
        if show_labels:
            lbl = _atlas_note_name(abs_s, root_semi)
            lbl_col = "#FFFFFF" if (in_scale and is_core) else text_muted
            fw = "800" if in_scale else "500"
            fs = max(7.0, min(10.5, white_w * 0.36))
            elems.append(
                f'<text x="{wx + white_w * 0.5:.2f}" y="{top_y + white_h - 6.0:.2f}" '
                f'font-family="sans-serif" font-size="{fs:.1f}" font-weight="{fw}" '
                f'fill="{lbl_col}" text-anchor="middle">{lbl}</text>'
            )

    for abs_s, bx in black_keys:
        if bx < 0 or bx + black_w > 1000.0:
            continue
        rel = (abs_s - root_semi) % 12
        in_scale = rel in rel_set
        is_root = (rel == 0)
        is_core = (core_start <= abs_s < core_end)
        if in_scale:
            fill = shade_hex(on_color, root_shade_mode, root_shade_amount) if is_root else on_color
            op = "" if is_core else ' fill-opacity="0.34" stroke-opacity="0.55"'
        else:
            fill = black_off
            op = "" if is_core else ' fill-opacity="0.30" stroke-opacity="0.45"'
        elems.append(
            f'<rect x="{bx:.2f}" y="{top_y:.2f}" width="{black_w:.2f}" height="{black_h:.2f}" '
            f'rx="2" fill="{fill}" stroke="{stroke_color}" stroke-width="{stroke_width}"{op}/>'
        )
        if show_labels and in_scale:
            lbl = _atlas_note_name(abs_s, root_semi)
            lbl_col = "#FFFFFF" if is_core else text_muted
            fs = max(6.2, min(8.8, black_w * 0.44))
            elems.append(
                f'<text x="{bx + black_w * 0.5:.2f}" y="{top_y + black_h - 5.0:.2f}" '
                f'font-family="sans-serif" font-size="{fs:.1f}" font-weight="800" '
                f'fill="{lbl_col}" text-anchor="middle">{lbl}</text>'
            )

    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{h:.0f}" viewBox="0 0 1000 {h:.0f}">{"".join(elems)}</svg>'


def make_atlas_vertical_neck_svg(
    tuning_semis, rel_pcs, root_semi, on_color, off_color, stroke_color, stroke_width,
    text_main, text_muted, nut_color="#64748B", root_shade_mode="darker",
    root_shade_amount=0.28, show_numbers=True, show_inlays=True, fret_h=26.2
):
    n_strings = len(tuning_semis)
    str_spacing = 17.0
    left_pad = 22.0
    right_pad = 20.0
    top_y = 14.0
    nut_gap = 6.0
    board_w = (n_strings - 1) * str_spacing
    board_x0 = left_pad
    board_x1 = left_pad + board_w
    board_y0 = top_y + nut_gap
    board_h = 24 * fret_h
    w = left_pad + board_w + right_pad
    h = board_y0 + board_h + 10.0

    rel_set = set(rel_pcs)
    pos_markers = _atlas_position_markers(tuning_semis, root_semi, rel_pcs)
    elems = []

    y_oct2 = board_y0 + 11 * fret_h
    y_oct3 = board_y0 + 23 * fret_h
    elems.append(
        f'<rect x="{board_x0:.2f}" y="{board_y0:.2f}" width="{board_w:.2f}" height="{11 * fret_h:.2f}" '
        f'fill="{off_color}" fill-opacity="0.35"/>'
    )
    elems.append(
        f'<rect x="{board_x0:.2f}" y="{y_oct2:.2f}" width="{board_w:.2f}" height="{12 * fret_h:.2f}" '
        f'fill="{on_color}" fill-opacity="0.11"/>'
    )
    elems.append(
        f'<rect x="{board_x0:.2f}" y="{y_oct3:.2f}" width="{board_w:.2f}" height="{fret_h:.2f}" '
        f'fill="{on_color}" fill-opacity="0.22"/>'
    )

    for f in range(1, 25):
        fy = board_y0 + f * fret_h
        elems.append(
            f'<line x1="{board_x0:.2f}" y1="{fy:.2f}" x2="{board_x1:.2f}" y2="{fy:.2f}" '
            f'stroke="{stroke_color}" stroke-width="0.95" stroke-opacity="0.45"/>'
        )
    elems.append(
        f'<line x1="{board_x0 - 2:.2f}" y1="{y_oct2:.2f}" x2="{board_x1 + 2:.2f}" y2="{y_oct2:.2f}" '
        f'stroke="{on_color}" stroke-width="1.6" stroke-dasharray="3,2"/>'
    )
    elems.append(
        f'<line x1="{board_x0 - 2:.2f}" y1="{y_oct3:.2f}" x2="{board_x1 + 2:.2f}" y2="{y_oct3:.2f}" '
        f'stroke="{on_color}" stroke-width="1.6" stroke-dasharray="3,2"/>'
    )

    if show_inlays:
        mid_x = (board_x0 + board_x1) * 0.5
        for f in range(1, 25):
            cy = board_y0 + (f - 0.5) * fret_h
            pc = f % 12
            if pc in (3, 5, 7, 9):
                elems.append(f'<circle cx="{mid_x:.2f}" cy="{cy:.2f}" r="2.6" fill="{text_muted}" fill-opacity="0.32"/>')
            elif pc == 0:
                elems.append(f'<circle cx="{mid_x - 8.5:.2f}" cy="{cy:.2f}" r="2.6" fill="{text_muted}" fill-opacity="0.38"/>')
                elems.append(f'<circle cx="{mid_x + 8.5:.2f}" cy="{cy:.2f}" r="2.6" fill="{text_muted}" fill-opacity="0.38"/>')

    for s_idx in range(n_strings):
        sx = board_x0 + s_idx * str_spacing
        sw = max(0.85, 1.75 - s_idx * 0.14)
        elems.append(
            f'<line x1="{sx:.2f}" y1="{board_y0:.2f}" x2="{sx:.2f}" y2="{board_y0 + board_h:.2f}" '
            f'stroke="{stroke_color}" stroke-width="{sw:.2f}" stroke-opacity="0.65"/>'
        )

    elems.append(
        f'<rect x="{board_x0 - 2:.2f}" y="{board_y0 - 3.2:.2f}" width="{board_w + 4:.2f}" height="4.2" '
        f'rx="1.5" fill="{nut_color}"/>'
    )

    for f in range(1, 25):
        cy = board_y0 + (f - 0.5) * fret_h
        if show_numbers:
            fw = "800" if (f % 12 in (0, 3, 5, 7, 9)) else "500"
            elems.append(
                f'<text x="{board_x0 - 6.0:.2f}" y="{cy + 2.8:.2f}" font-family="sans-serif" '
                f'font-size="7.4" font-weight="{fw}" fill="{text_muted}" text-anchor="end">{f}</text>'
            )
        if f in pos_markers:
            elems.append(
                f'<text x="{board_x1 + 5.0:.2f}" y="{cy + 2.6:.2f}" font-family="sans-serif" '
                f'font-size="6.8" font-weight="800" fill="{on_color}" text-anchor="start">{pos_markers[f]}</text>'
            )

    for s_idx, open_semi in enumerate(tuning_semis):
        sx = board_x0 + s_idx * str_spacing
        for f in range(0, 25):
            abs_s = open_semi + f
            rel = (abs_s - root_semi) % 12
            if rel not in rel_set:
                continue
            is_root = (rel == 0)
            cy = (top_y - 3.5) if f == 0 else (board_y0 + (f - 0.5) * fret_h)
            r_circ = 6.6 if f == 0 else 6.8
            fill = shade_hex(on_color, root_shade_mode, root_shade_amount) if is_root else on_color
            op = ' fill-opacity="0.78"' if (12 <= f <= 23 and not is_root) else ""
            ring = f' stroke="{text_main}" stroke-width="1.3"' if is_root else f' stroke="{stroke_color}" stroke-width="0.9"'
            elems.append(f'<circle cx="{sx:.2f}" cy="{cy:.2f}" r="{r_circ:.2f}" fill="{fill}"{op}{ring}/>')
            lbl = _atlas_note_name(abs_s, root_semi)
            fs = 6.2 if len(lbl) > 1 else 7.0
            elems.append(
                f'<text x="{sx:.2f}" y="{cy + 2.4:.2f}" font-family="sans-serif" '
                f'font-size="{fs:.1f}" font-weight="800" fill="#FFFFFF" text-anchor="middle">{lbl}</text>'
            )

    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{h:.0f}" viewBox="0 0 {w:.0f} {h:.0f}">{"".join(elems)}</svg>'


def make_atlas_horizontal_neck_svg(
    tuning_semis, rel_pcs, root_semi, on_color, off_color, stroke_color,
    text_main, text_muted, nut_color="#64748B", root_shade_mode="darker",
    root_shade_amount=0.28, show_numbers=True
):
    rev_tunings = list(reversed(tuning_semis))
    n_strings = len(rev_tunings)
    fret_w = 19.0
    str_h = 11.5
    left_pad = 16.0
    top_pad = 11.0 if show_numbers else 4.0
    board_w = 24 * fret_w
    board_h = (n_strings - 1) * str_h
    w = left_pad + board_w + 8.0
    h = top_pad + board_h + 7.0

    rel_set = set(rel_pcs)
    elems = []

    elems.append(f'<rect x="{left_pad:.1f}" y="{top_pad:.1f}" width="{11 * fret_w:.1f}" height="{board_h:.1f}" fill="{off_color}" fill-opacity="0.35"/>')
    elems.append(f'<rect x="{left_pad + 11 * fret_w:.1f}" y="{top_pad:.1f}" width="{12 * fret_w:.1f}" height="{board_h:.1f}" fill="{on_color}" fill-opacity="0.11"/>')
    elems.append(f'<rect x="{left_pad + 23 * fret_w:.1f}" y="{top_pad:.1f}" width="{fret_w:.1f}" height="{board_h:.1f}" fill="{on_color}" fill-opacity="0.22"/>')

    for f in range(1, 25):
        fx = left_pad + f * fret_w
        elems.append(f'<line x1="{fx:.1f}" y1="{top_pad:.1f}" x2="{fx:.1f}" y2="{top_pad + board_h:.1f}" stroke="{stroke_color}" stroke-width="0.8" stroke-opacity="0.45"/>')
        if show_numbers and f in (1, 3, 5, 7, 9, 12, 15, 17, 19, 21, 24):
            cx = fx - fret_w * 0.5
            elems.append(f'<text x="{cx:.1f}" y="{top_pad - 2.5:.1f}" font-family="sans-serif" font-size="6.4" font-weight="700" fill="{text_muted}" text-anchor="middle">{f}</text>')

    for s_idx in range(n_strings):
        sy = top_pad + s_idx * str_h
        elems.append(f'<line x1="{left_pad:.1f}" y1="{sy:.1f}" x2="{left_pad + board_w:.1f}" y2="{sy:.1f}" stroke="{stroke_color}" stroke-width="0.9" stroke-opacity="0.6"/>')

    elems.append(f'<rect x="{left_pad - 2.5:.1f}" y="{top_pad - 1.5:.1f}" width="3.2" height="{board_h + 3.0:.1f}" rx="1" fill="{nut_color}"/>')

    for s_idx, open_semi in enumerate(rev_tunings):
        sy = top_pad + s_idx * str_h
        for f in range(0, 25):
            abs_s = open_semi + f
            rel = (abs_s - root_semi) % 12
            if rel not in rel_set:
                continue
            is_root = (rel == 0)
            cx = (left_pad - 8.5) if f == 0 else (left_pad + (f - 0.5) * fret_w)
            fill = shade_hex(on_color, root_shade_mode, root_shade_amount) if is_root else on_color
            op = ' fill-opacity="0.78"' if (12 <= f <= 23 and not is_root) else ""
            elems.append(f'<circle cx="{cx:.1f}" cy="{sy:.1f}" r="4.8" fill="{fill}"{op}/>')
            lbl = _atlas_note_name(abs_s, root_semi)
            fs = 4.6 if len(lbl) > 1 else 5.3
            elems.append(f'<text x="{cx:.1f}" y="{sy + 1.8:.1f}" font-family="sans-serif" font-size="{fs:.1f}" font-weight="800" fill="#FFFFFF" text-anchor="middle">{lbl}</text>')

    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{h:.0f}" viewBox="0 0 {w:.0f} {h:.0f}">{"".join(elems)}</svg>'


def render_atlas_pages(scales, theme_cfg, args, page_offset, total_pages):
    tc = theme_cfg
    per_page = max(1, min(5, int(getattr(args, "atlas_per_page", 1))))

    if getattr(args, "atlas_keys", None):
        root_semis = [parse_note_to_semi(tok) for tok in args.atlas_keys]
    else:
        root_semis = list(ATLAS_ROOT_ORDER)

    entries = [(sc, r_semi) for sc in scales for r_semi in root_semis]
    chunks = [entries[i:i + per_page] for i in range(0, len(entries), per_page)]
    pages_html = []

    for p_idx, chunk in enumerate(chunks):
        page_num = page_offset + p_idx
        cards_html = []

        for sc, r_semi in chunk:
            root_lbl = _atlas_note_name(r_semi, r_semi)
            scale_title = f"{root_lbl} {sc['name']}"
            on_col, off_col = tc["override_colors"] if tc["override_colors"] else (sc["on"], sc["off"])
            spelled_notes = " - ".join(_atlas_note_name(r_semi + pc, r_semi) for pc in sc["pcs"])

            if per_page == 1:
                kb_svg = make_atlas_keyboard_svg(
                    sc["pcs"], r_semi, on_col, tc["key_white_off"], tc["key_black_off"],
                    tc["stroke"], tc["stroke_w"] * 0.85, tc["text_main"], tc["text_muted"],
                    root_shade_mode=args.root_shade, root_shade_amount=args.root_shade_amount,
                    total_white_keys=36, white_h=54.0, show_labels=not args.no_numbers
                )
                neck_cols = []
                for inst_name, inst_tun, tun_semis in ATLAS_INSTRUMENTS:
                    neck_svg = make_atlas_vertical_neck_svg(
                        tun_semis, sc["pcs"], r_semi, on_col, off_col, tc["stroke"], tc["stroke_w"],
                        tc["text_main"], tc["text_muted"], nut_color=tc["nut_color"],
                        root_shade_mode=args.root_shade, root_shade_amount=args.root_shade_amount,
                        show_numbers=not args.no_numbers, show_inlays=not args.no_inlays, fret_h=26.2
                    )
                    neck_cols.append(f"""
                    <td class="atlas-neck-cell">
                      <div class="atlas-neck-box">
                        <div class="atlas-inst-title">{html.escape(inst_name)}</div>
                        <div class="atlas-inst-tun">{html.escape(inst_tun)}</div>
                        {svg_to_img(neck_svg, style="max-width:100%; height:auto; display:block; margin:0 auto;")}
                      </div>
                    </td>
                    """)

                cards_html.append(f"""
                <div class="atlas-hero-card">
                  <div class="atlas-head">
                    <span class="atlas-title">{html.escape(scale_title)}</span>
                    <span class="atlas-sub">&mdash; {html.escape(sc['subtitle'])}</span>
                    <div class="atlas-notes">Notes: {html.escape(spelled_notes)}</div>
                    <div class="atlas-meta">
                      {html.escape(sc['section'])} &bull; Degrees: <strong>{html.escape(sc['degrees'])}</strong> &bull; Steps: {html.escape(sc['steps'])}
                    </div>
                  </div>
                  <div class="atlas-kb-box">
                    <div class="atlas-kb-lbl">SYNTH / PIANO KEYBOARD (2 CORE OCTAVES FROM {html.escape(root_lbl)} + GHOST OCTAVES)</div>
                    {svg_to_img(kb_svg, style="width:100%; height:auto; display:block;")}
                  </div>
                  <table class="atlas-necks-table" cellspacing="0" cellpadding="0">
                    <tr>{"".join(neck_cols)}</tr>
                  </table>
                </div>
                """)
            else:
                kb_h = {2: 36.0, 3: 28.0, 4: 23.0, 5: 19.5}[per_page]
                kb_svg = make_atlas_keyboard_svg(
                    sc["pcs"], r_semi, on_col, tc["key_white_off"], tc["key_black_off"],
                    tc["stroke"], tc["stroke_w"] * 0.75, tc["text_main"], tc["text_muted"],
                    root_shade_mode=args.root_shade, root_shade_amount=args.root_shade_amount,
                    total_white_keys=29, white_h=kb_h, show_labels=(per_page <= 3 and not args.no_numbers)
                )
                grid_cells = []
                for inst_name, inst_tun, tun_semis in ATLAS_INSTRUMENTS:
                    h_svg = make_atlas_horizontal_neck_svg(
                        tun_semis, sc["pcs"], r_semi, on_col, off_col, tc["stroke"],
                        tc["text_main"], tc["text_muted"], nut_color=tc["nut_color"],
                        root_shade_mode=args.root_shade, root_shade_amount=args.root_shade_amount,
                        show_numbers=(per_page <= 3 and not args.no_numbers)
                    )
                    grid_cells.append(f"""
                    <td class="atlas-compact-cell">
                      <div class="atlas-compact-lbl">{html.escape(inst_name)} <span>({html.escape(inst_tun)})</span></div>
                      {svg_to_img(h_svg, style="width:100%; height:auto; display:block;")}
                    </td>
                    """)
                cards_html.append(f"""
                <div class="atlas-compact-card">
                  <div class="atlas-compact-head">
                    <strong>{html.escape(scale_title)}</strong>
                    <span> &bull; {html.escape(spelled_notes)}</span>
                    <span> &bull; {html.escape(sc['degrees'])}</span>
                  </div>
                  <div>{svg_to_img(kb_svg, style="width:100%; height:auto; display:block;")}</div>
                  <table class="atlas-compact-grid" cellspacing="0" cellpadding="0">
                    <tr>{grid_cells[0]}{grid_cells[1]}</tr>
                    <tr>{grid_cells[2]}{grid_cells[3]}</tr>
                  </table>
                </div>
                """)

        pages_html.append(f"""
        <div class="sheet-page">
          <div class="page-topbar">
            <span>{html.escape(args.title.upper())} &bull; MULTI-INSTRUMENT 24-FRET ATLAS (12-KEY REFERENCE)</span>
            <span>PAGE {page_num} OF {total_pages}</span>
          </div>
          {"".join(cards_html)}
        </div>
        """)

    return pages_html



# ============================================================================
# SCALE TRANSITION & MODULATION GUIDE (PART 2: PLAYBOOK + 48-SCALE ATLAS)
# ============================================================================

MODULATION_PLAYBOOK = [
    ("1. Neoclassical V7b9 Cadence Loop", "Instant Baroque / Yngwie tension-and-release over a V -> i vamp",
     [("Harmonic Minor", "Tonic i (1 2 b3 4 5 b6 7)", 0),
      ("Phrygian Dominant", "V7b9 (+7 st / 5th Mode)", 7),
      ("Diminished 7th Arpeggio", "vii°7 Passing (+11 st)", 11)],
     "Play Harmonic Minor over i, switch to Phrygian Dominant on V (identical notes, shifted root), and sweep Diminished 7th into the octave."),
    ("2. Heavy Metal Chorus Lift & Cadential Snap", "Turn a dark riff into a soaring melodic hook with one note swap",
     [("Natural Minor (Aeolian)", "Verse Riff (b6 + b7)", 0),
      ("Dorian", "Chorus Lift (b6 -> 6)", 0),
      ("Harmonic Minor", "Turnaround (b7 -> 7)", 0)],
     "Raise b6 by 1 semitone to enter Dorian for a heroic chorus; raise b7 by 1 semitone into Harmonic Minor on the final bar to pull back to i."),
    ("3. Doom & Thrash Half-Step Descent", "Progressively darken a pedal-point riff toward maximum tritone dread",
     [("Natural Minor (Aeolian)", "Baseline Minor (2, 5)", 0),
      ("Phrygian", "Darken 2 -> b2 (-1 st)", 0),
      ("Locrian", "Crush 5 -> b5 (-1 st)", 0)],
     "Keep the same root pedal: flatten the 2nd for Phrygian thrash tension, then flatten the 5th for Locrian tritone weight."),
    ("4. Symmetrical Diminished-7th Wormhole", "Modulate seamlessly to keys a minor 3rd (3 frets) apart",
     [("Harmonic Minor", "Origin Key (Root 0)", 0),
      ("Diminished 7th Arpeggio", "Symmetrical Bridge (0-3-6-9)", 0),
      ("Harmonic Minor", "Target Key (+3 st / m3 up)", 3)],
     "Because Diminished 7th repeats every 3 semitones, any chord tone can act as a new leading tone—step up 1 semitone from 0, 3, 6, or 9 into a new key."),
    ("5. Byzantine & Arabic Maqam Hijaz Kar", "Transform a Spanish Phrygian groove into double-harmonic symmetry",
     [("Phrygian Dominant", "Hijaz Base (1 b2 3 4 5 b6 b7)", 0),
      ("Double Harmonic Major", "Raise b7 -> 7 (+1 st)", 0),
      ("Hungarian Minor", "4th Mode Pivot (+5 st)", 5)],
     "Raising the b7 of Phrygian Dominant creates Double Harmonic Major—unlocking two Aug2 leaps and its 4th mode, Hungarian Minor."),
    ("6. Japanese Koto & Dark Metal Fusion", "Strip a 7-note minor scale down to evocative 5-note pentatonic space",
     [("Phrygian", "7-Note Dark Frame", 0),
      ("Insen", "Marty Friedman 5-Note Cut", 0),
      ("Hirajoshi", "Koto Pivot (b2->2, b7->b6)", 0)],
     "Drop b3 and b6 from Phrygian to get Insen (1 b2 4 5 b7), or shift to Hirajoshi (1 2 b3 5 b6) for wide M3 koto intervals."),
    ("7. Jazz-Metal & Fusion Dominant Tension", "Route altered V7 chords into bright Lydian Dominant resolutions",
     [("Melodic Minor (Jazz Minor)", "Minor-Major Anchor", 0),
      ("Altered (Super Locrian)", "V7alt Tension (+11 st)", 11),
      ("Lydian Dominant", "Tritone Sub bII7 (+5 st)", 5)],
     "All three scales share the exact same parent Melodic Minor ring—shift your root by +5 or +11 semitones without changing a single fret."),
    ("8. Baroque Picardy Third & Organ Suspension", "Classical cadence rings from minor lament to bright major triumph",
     [("Minor Triad", "Minor Lament (1 b3 5)", 0),
      ("Diminished Triad", "Leading-Tone vii° (-1 st)", 11),
      ("Major Triad", "Picardy Third (b3 -> 3)", 0)],
     "Resolve a leading-tone Diminished Triad up by 1 semitone into a Major Triad (Picardy Third) instead of Minor for an instant cathedral finale."),
    ("9. DISASSEMBLE (Dethklok Melodic Death & Harpsichord)", "Neoclassical sweep arpeggios into crushing low-tuned chugs",
     [("Diminished 7th Arpeggio", "Harpsichord Sweep Intro", 0),
      ("Phrygian", "Low-Tuned Chug (1 b2 b3 4 5 b6 b7)", 0),
      ("Harmonic Minor", "Melodic Death Chorus (b2->2, b7->7)", 0)],
     "Open with Diminished 7th sweep arpeggios, drop into tight Phrygian palm-mute chugs, and soar into Harmonic Minor twin-lead melodies on the chorus."),
    ("10. Remember the Fire 1983 (Dio & 70s Rainbow Rising)", "Woody 70s/80s minor-mode verse rising into a soaring major lift",
     [("Natural Minor (Aeolian)", "1970s/83 Tower Riff (b6 + b7)", 0),
      ("Harmonic Minor", "Pre-Chorus Tension (b7 -> 7)", 0),
      ("Major (Ionian)", "Arena Chorus Lift (b3->3, b6->6)", 0)],
     "Anchor the verse in warm Aeolian power chords, raise b7 -> 7 in Harmonic Minor on the pre-chorus, and burst into bright Major/Mixolydian for the chorus."),
    ("11. M68K Dawn (Judas Priest '86 Twin-Lead Finale)", "Turbo synth-metal twin leads resolving in a Picardy Third",
     [("Harmonic Minor", "Twin-Guitar 3rds Base", 0),
      ("Augmented Triad", "Synth-Metal Suspension (1 3 #5)", 0),
      ("Major Triad", "Picardy Third Finale (b3 -> 3)", 0)],
     "Run harmonized Harmonic Minor 3rds over driving 16th-note chugs, suspend the turnaround on an Augmented Triad, and resolve to a bright Major Triad."),
    ("12. Smooth Disassembler (MJ Cyber-Funk & Tritone Snap)", "Syncopated 80s synth-funk groove with a harmonic-minor turnaround",
     [("Minor Blues", "Funk-Metal Riff (b5 Tritone)", 0),
      ("Dorian", "Syncopated Synth-Lead (add 2 & 6)", 0),
      ("Harmonic Minor", "Pre-Chorus Snap (b7 -> 7)", 0)],
     "Lock bass and rhythm onto Minor Blues tritone bends, expand into Dorian for funky synth-brass stabs, and raise b7 -> 7 to launch the hook."),
    ("13. No King / ASM For Free (90s West Coast G-Funk)", "Heavy sub-bass pentatonic bounce with high worm-synth glides",
     [("Minor Pentatonic", "G-Funk Sub-Bass Anchor", 0),
      ("Phrygian", "Half-Step Whistle Glide (b2)", 0),
      ("Harmonic Minor", "Dramatic Chorus Turnaround (7)", 0)],
     "Keep the bass locked to Minor Pentatonic root-b3-4-5-b7 while the high sine-lead glides through Phrygian b2 and Harmonic Minor 7th intervals."),
    ("14. Under Blood Red Skies (Hyper-Speed Power-Metal Lift)", "Relentless V7b9 shred escalating into a minor-3rd key jump",
     [("Harmonic Minor", "Origin Shred (Root 0)", 0),
      ("Phrygian Dominant", "V7b9 Tension (+7 st / 5th Mode)", 7),
      ("Harmonic Minor", "Final Chorus Key Jump (+3 st)", 3)],
     "Alternate Harmonic Minor i and Phrygian Dominant V7b9 at high speed, then modulate the entire ring up +3 semitones (m3) for the final chorus."),
    ("15. Break the Vault (NWOBHM Triplet Gallop & Dual Leads)", "Driving triplet bass gallop with harmonized twin-guitar 3rds",
     [("Natural Minor (Aeolian)", "Verse Triplet Gallop", 0),
      ("Dorian", "Twin-Guitar Harmony Lift (b6->6)", 0),
      ("Mixolydian", "Anthemic Bridge Fanfare (b3->3)", 0)],
     "Drive 8th-and-two-16ths gallops in Aeolian, brighten b6 -> 6 into Dorian for dual-lead harmonies, and raise b3 -> 3 into Mixolydian for the bridge."),
    ("16. Clean-to-Heavy Power Ballad & M68K Action Loop", "Slow-burn clean arpeggio intro erupting into a heavy chorus",
     [("Natural Minor (Aeolian)", "Clean Arpeggio Intro", 0),
      ("Diminished (Half-Whole)", "Octatonic Build-Up Bridge", 0),
      ("Harmonic Minor", "Heavy Anthem Chorus (b7 -> 7)", 0)],
     "Start with clean chorus-drenched Aeolian arpeggios, build tension with a Half-Whole Diminished run, and kick in full distortion on Harmonic Minor."),
    ("17. Harmonic Major & Ionian b5 Bittersweet Lift", "Bright major tonic darkened by a single b6 or b5 modal color",
     [("Major (Ionian)", "Bright Ionian Tonic", 0),
      ("Harmonic Major", "Ethiopian / Ionian b6 Swap", 0),
      ("Ionian b5", "Diminished-5th Dream Cadence", 0),
      ("Major 7th Arpeggio", "Luminous Maj7 Resolution", 0)],
     "Flatten the 6th of Major to enter Harmonic Major (unlocking minor iv chords in a major key), shade 5 -> b5 for Ionian b5, and resolve on Major 7th."),
    ("18. Composite II & Enigmatic Minor Shadow Pivot", "Phrygian-to-Harmonic-Major hybrid into Verdi dark chromaticism",
     [("Composite II", "Phrygian + Harmonic Major Top", 0),
      ("Enigmatic Minor", "Chromatic #4 & #6 Tension", 0),
      ("Minor-Major 7th Arpeggio", "Noir Tonic m(Maj7) Ring", 0)],
     "Bridge Phrygian b2 grit with a Harmonic Major top in Composite II, twist into Enigmatic Minor, and resolve to a Minor-Major 7th arpeggio."),
    ("19. 8-Tone Spanish, Dominant Sus & Major Bebop", "Open quartal suspension into chromatic bebop & flamenco cadence",
     [("Dominant Sus (Hexatonic)", "Open 7sus4 Quartal Vamp", 0),
      ("Major Bebop", "Chromatic #5 Passing Swing", 0),
      ("8-Tone Spanish", "Dual-3rd Flamenco V7 Turn", 0)],
     "Float over a 7sus4 groove with Dominant Sus, walk through Major Bebop chromatic passing tones, and snap into 8-Tone Spanish on the turnaround."),
    ("20. Locrian Natural 7 & Symmetrical Tritone Bridge", "Half-diminished leading-tone pull into bi-triad symmetry",
     [("Locrian Natural 7", "Locrian with Major 7th Pull", 0),
      ("Tritone Scale", "Petrushka Bi-Triad (0 + 6)", 0),
      ("Harmonic Minor", "Neoclassical Tonic Snap", 0)],
     "Use Locrian Natural 7 for a sharp leading-tone pull over b5, pivot across the 6-semitone Tritone Scale symmetry, and resolve into Harmonic Minor."),
]


def _compute_scale_transitions(sc, all_scales):
    core_scales = [x for x in all_scales if not x["section"].startswith("Part 8:")]
    if not core_scales:
        core_scales = [x for x in all_scales if x["name"] != "Chromatic Scale"]
    src_pcs = set(sc["pcs"])
    src_name = sc["name"]
    results = []

    best_parallel, best_par_score = None, (-1, 99)
    for cand in core_scales:
        if cand["name"] == src_name:
            continue
        c_pcs = set(cand["pcs"])
        score = (len(src_pcs & c_pcs), -len(src_pcs ^ c_pcs))
        if score > best_par_score:
            best_par_score, best_parallel = score, cand

    if best_parallel:
        c_pcs = set(best_parallel["pcs"])
        shared = len(src_pcs & c_pcs)
        removed, added = sorted(src_pcs - c_pcs), sorted(c_pcs - src_pcs)
        delta_txt = f"Swap {removed[0]}->{added[0]} st" if (removed and added) else (f"Add +{added[0]} st" if added else (f"Drop {removed[0]} st" if removed else "Same root"))
        results.append((best_parallel, 0, f"Parallel Swap • {shared}/{max(len(src_pcs), len(c_pcs))} shared • {delta_txt}"))

    best_rot = None
    for rot in (7, 5, 3, 4, 8, 9, 2, 10, 1, 11, 6):
        rot_pcs = {(p - rot) % 12 for p in src_pcs}
        for cand in core_scales:
            if set(cand["pcs"]) == rot_pcs:
                best_rot = (cand, rot, f"Mode / Pivot • Shift Root +{rot} st (100% shared tones)")
                break
        if best_rot:
            break

    if best_rot:
        results.append(best_rot)
    else:
        best_near, best_sh = None, -1
        for rot in (7, 5, 3, 4):
            rot_pcs = {(p - rot) % 12 for p in src_pcs}
            for cand in core_scales:
                if cand["name"] == src_name:
                    continue
                sh = len(rot_pcs & set(cand["pcs"]))
                if sh > best_sh:
                    best_sh, best_near = sh, (cand, rot, f"Pivot Shift +{rot} st • {sh}/{len(src_pcs)} shared tones")
        if best_near:
            results.append(best_near)

    bridge_map = {
        "Harmonic Minor": ("Diminished 7th Arpeggio", 11, "vii°7 Sweep Bridge (+11 st -> m3 key jumps)"),
        "Phrygian Dominant": ("Double Harmonic Major", 0, "Hijaz Kar Lift (raise b7 -> 7)"),
        "Natural Minor (Aeolian)": ("Harmonic Minor", 0, "Cadential Lift (raise b7 -> 7 for V7)"),
        "Dorian": ("Minor Blues", 0, "Tritone Bend Bridge (add b5, drop 2/6)"),
        "Diminished 7th Arpeggio": ("Harmonic Minor", 1, "Resolve +1 st into 4 Minor Keys (0,3,6,9)"),
        "Augmented Triad": ("Whole-Tone Scale", 0, "Dreamy Expansion (fill M3 gaps with W steps)"),
    }
    if src_name in bridge_map:
        b_name, b_rot, b_desc = bridge_map[src_name]
        b_sc = next((x for x in all_scales if x["name"] == b_name), None)
        if b_sc and all(r[0]["name"] != b_sc["name"] or r[1] != b_rot for r in results):
            results.append((b_sc, b_rot, b_desc))

    for fallback_name, f_rot, f_desc in [
        ("Diminished 7th Arpeggio", 0, "Symmetrical m3 Wormhole Bridge"),
        ("Dominant 7b9", 7, "V7b9 Tension Cadence (+7 st)"),
        ("Minor Triad", 0, "Core Triad Skeleton Reduction"),
    ]:
        if len(results) >= 3:
            break
        f_sc = next((x for x in all_scales if x["name"] == fallback_name), None)
        if f_sc and f_sc["name"] != src_name and all(r[0]["name"] != f_sc["name"] for r in results):
            results.append((f_sc, f_rot, f_desc))

    return results[:3]

def render_transition_pages(scales, all_scales, theme_cfg, args, torus_labels, page_offset, total_pages):
    tc = theme_cfg
    pages_html = []
    cur_page = page_offset
    t_shade = args.root_shade if getattr(args, "root_shade_target", "strip") in ("torus", "both") else "none"

    pb_chunks = [MODULATION_PLAYBOOK[i:i + 4] for i in range(0, len(MODULATION_PLAYBOOK), 4)]
    for pb_chunk in pb_chunks:
        rec_cards = []
        for title, subtitle, chain, tip in pb_chunk:
            chain_cells = []
            for idx, (s_query, role_lbl, rot_st) in enumerate(chain):
                _, nm, _, _, _, s_on, s_off, s_pcs = find_scale_by_query(s_query, fallback_idx=0)
                on_c, off_c = tc["override_colors"] if tc["override_colors"] else (s_on, s_off)
                rot_pcs = [(p + rot_st) % 12 for p in s_pcs]
                mini_svg = make_torus_svg(
                    rot_pcs, on_c, off_c, tc["stroke"], tc["stroke_w"] * 0.9, tc["text_muted"],
                    rotate_steps=0, show_root_dot=not args.no_root_dot, torus_labels=None,
                    show_nut=False, root_shade_mode=t_shade, root_shade_amount=args.root_shade_amount,
                    shape="round", r_outer=74, r_inner=32, size=86
                )
                arrow_td = '<td class="tr-arrow-cell">&rarr;</td>' if idx < len(chain) - 1 else ""
                chain_cells.append(f"""
                <td class="tr-node-cell">
                  {svg_to_img(mini_svg, alt=nm, style="display:block; margin:0 auto;")}
                  <div class="tr-node-name" style="color:{tc['text_main']};">{html.escape(nm)}</div>
                  <div class="tr-node-role" style="color:{tc['text_muted']};">{html.escape(role_lbl)}</div>
                </td>
                {arrow_td}
                """)

            rec_cards.append(f"""
            <div class="tr-playbook-card" style="background:{tc['card_bg']}; border-color:{tc['card_border']};">
              <div class="tr-pb-head">
                <strong style="color:{tc['text_main']};">{html.escape(title)}</strong>
                <span style="color:{tc['text_muted']};"> &mdash; {html.escape(subtitle)}</span>
              </div>
              <table class="tr-chain-table" cellspacing="0" cellpadding="0">
                <tr>{"".join(chain_cells)}</tr>
              </table>
              <div class="tr-pb-tip" style="color:{tc['text_sub']};">{html.escape(tip)}</div>
            </div>
            """)

        pages_html.append(f"""
        <div class="sheet-page" style="background:{tc['page_bg']}; color:{tc['text_main']};">
          <div class="page-topbar" style="border-color:{tc['card_border']}; color:{tc['text_muted']};">
            <span>{html.escape(args.title.upper())} &bull; PART 2: SONGWRITER'S MODULATION PLAYBOOK</span>
            <span>PAGE {cur_page} OF {total_pages}</span>
          </div>
          {"".join(rec_cards)}
        </div>
        """)
        cur_page += 1

    chunks = [scales[i:i + 3] for i in range(0, len(scales), 3)]
    for chunk in chunks:
        cards_html = []
        for sc in chunk:
            on_col, off_col = tc["override_colors"] if tc["override_colors"] else (sc["on"], sc["off"])
            orig_svg = make_torus_svg(
                sc["pcs"], on_col, off_col, tc["stroke"], tc["stroke_w"], tc["text_muted"],
                rotate_steps=0, show_root_dot=not args.no_root_dot, torus_labels=torus_labels,
                rotate_labels=args.rotate_labels, show_nut=False,
                root_shade_mode=t_shade, root_shade_amount=args.root_shade_amount,
                shape="round", r_outer=76, r_inner=34, size=144
            )
            transitions = _compute_scale_transitions(sc, all_scales)
            target_cols = []
            for t_sc, t_rot, t_reason in transitions:
                t_on, t_off = tc["override_colors"] if tc["override_colors"] else (t_sc["on"], t_sc["off"])
                rot_pcs = [(p + t_rot) % 12 for p in t_sc["pcs"]]
                t_svg = make_torus_svg(
                    rot_pcs, t_on, t_off, tc["stroke"], tc["stroke_w"] * 0.9, tc["text_muted"],
                    rotate_steps=0, show_root_dot=not args.no_root_dot, torus_labels=None,
                    show_nut=False, root_shade_mode=t_shade, root_shade_amount=args.root_shade_amount,
                    shape="round", r_outer=74, r_inner=32, size=94
                )
                target_cols.append(f"""
                <td class="tr-target-cell" style="border-color:{tc['card_border']};">
                  {svg_to_img(t_svg, alt=t_sc['name'], style="display:block; margin:0 auto 3px auto;")}
                  <div class="tr-t-name" style="color:{tc['text_main']};">{html.escape(t_sc['name'])}</div>
                  <div class="tr-t-deg" style="color:{tc['text_muted']};">{html.escape(t_sc['degrees'])}</div>
                  <div class="tr-t-reason" style="color:{tc['text_sub']};">{html.escape(t_reason)}</div>
                </td>
                """)

            cards_html.append(f"""
            <div class="scale-card" style="background:{tc['card_bg']}; border-color:{tc['card_border']};">
              <div class="card-header">
                <div class="card-title-row">
                  <span class="scale-name" style="color:{tc['text_main']};">{html.escape(sc['name'])}</span>
                  <span class="scale-sub" style="color:{tc['text_muted']};">&mdash; Transition &amp; Modulation Pathways</span>
                </div>
                <div class="card-meta" style="color:{tc['text_muted']};">
                  Origin Ring: <strong>{html.escape(sc['degrees'])}</strong> &bull; Steps: {html.escape(sc['steps'])}
                </div>
              </div>
              <table class="card-body-table" cellspacing="0" cellpadding="0">
                <tr>
                  <td style="width:156px; text-align:center; vertical-align:middle; padding-right:6px;">
                    {svg_to_img(orig_svg, alt=sc['name'])}
                    <div style="font-size:6.8pt; font-weight:800; color:{tc['text_muted']};">ORIGIN RING</div>
                  </td>
                  <td style="vertical-align:middle;">
                    <table class="tr-targets-table" cellspacing="0" cellpadding="0">
                      <tr>{"".join(target_cols)}</tr>
                    </table>
                  </td>
                </tr>
              </table>
            </div>
            """)

        pages_html.append(f"""
        <div class="sheet-page" style="background:{tc['page_bg']}; color:{tc['text_main']};">
          <div class="page-topbar" style="border-color:{tc['card_border']}; color:{tc['text_muted']};">
            <span>{html.escape(args.title.upper())} &bull; SCALE TRANSITION &amp; MODULATION GUIDE</span>
            <span>PAGE {cur_page} OF {total_pages}</span>
          </div>
          {"".join(cards_html)}
        </div>
        """)
        cur_page += 1

    return pages_html


def build_html(scales, theme_cfg, args, torus_labels):
    cover_font_css, has_custom_font = load_cover_font_css(
        args.cover_font_file,
        args.cover_font_scan_depth,
    )
    base_ff = COVER_FONTS.get(args.cover_font, COVER_FONTS['metal'])
    if getattr(args, 'cover_font_family', None):
        base_ff = f'"{args.cover_font_family}", {base_ff}'
    cover_font_family = f'"CustomCoverFont", {base_ff}' if has_custom_font else base_ff

    base_cov = args.covers_theme if getattr(args, "covers_theme", "match") not in (None, "match") else args.theme
    cover_theme_name = args.cover_theme if getattr(args, "cover_theme", "match") not in (None, "match") else base_cov
    back_theme_name = args.back_theme if getattr(args, "back_theme", "match") not in (None, "match") else base_cov
    cover_tc = THEMES.get(cover_theme_name, theme_cfg)
    back_tc = THEMES.get(back_theme_name, theme_cfg)

    include_front = args.book or args.cover
    include_back = args.book or args.back_cover

    guitar_pages_est = math.ceil(len(scales) / args.per_page) if args.instrument in ("both", "guitar") else 0
    kb_per_page = 1 if args.keyboard_all_roots else args.per_page
    kb_pages_est = math.ceil(len(scales) / kb_per_page) if args.instrument in ("both", "keyboard") else 0
    atlas_enabled = bool(getattr(args, "atlas", False))
    atlas_keys_cnt = len(args.atlas_keys) if getattr(args, "atlas_keys", None) else 12
    atlas_pp = max(1, min(5, int(getattr(args, "atlas_per_page", 1))))
    atlas_pages_est = math.ceil((len(scales) * atlas_keys_cnt) / atlas_pp) if atlas_enabled else 0
    trans_only = bool(getattr(args, "transitions_only", False))
    trans_enabled = bool(getattr(args, "transitions", False)) or trans_only
    if trans_only:
        guitar_pages_est = 0
        kb_pages_est = 0
        atlas_pages_est = 0
    trans_pages_est = (math.ceil(len(MODULATION_PLAYBOOK) / 4) + math.ceil(len(scales) / 3)) if trans_enabled else 0
    total_content_pages = guitar_pages_est + kb_pages_est + atlas_pages_est + trans_pages_est

    pages = []
    if include_front:
        pages.append(build_front_cover_html(cover_tc, args, torus_labels, cover_font_family))

    cur_page = 1
    if not trans_only and args.instrument in ("both", "guitar"):
        pages.extend(render_instrument_pages(scales, theme_cfg, args, torus_labels, "guitar", cur_page, total_content_pages))
        cur_page += guitar_pages_est

    if not trans_only and args.instrument in ("both", "keyboard"):
        pages.extend(render_instrument_pages(scales, theme_cfg, args, torus_labels, "keyboard", cur_page, total_content_pages))
        cur_page += kb_pages_est

    if not trans_only and atlas_enabled:
        pages.extend(render_atlas_pages(scales, theme_cfg, args, cur_page, total_content_pages))
        cur_page += atlas_pages_est

    if trans_enabled:
        pages.extend(render_transition_pages(scales, SCALES, theme_cfg, args, torus_labels, cur_page, total_content_pages))

    if include_back:
        toc_info = {
            "scales": scales,
            "guitar_start": 1 if (not trans_only and args.instrument in ("both", "guitar") and guitar_pages_est > 0) else None,
            "kb_start": (1 + guitar_pages_est) if (not trans_only and args.instrument in ("both", "keyboard") and kb_pages_est > 0) else None,
            "atlas_start": (1 + guitar_pages_est + kb_pages_est) if (not trans_only and atlas_enabled and atlas_pages_est > 0) else None,
            "trans_start": (1 + guitar_pages_est + kb_pages_est + atlas_pages_est) if (trans_enabled and trans_pages_est > 0) else None,
            "total_pages": total_content_pages,
        }
        pages.append(build_back_cover_html(back_tc, args, torus_labels, cover_font_family, toc_info=toc_info))

    css = f"""
    @page {{
      size: letter portrait;
      margin: 0.34in;
    }}
    * {{
      box-sizing: border-box;
    }}
    body {{
      margin: 0;
      padding: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Liberation Sans", "DejaVu Sans", Arial, sans-serif;
    }}
    {cover_font_css}
    .sheet-page, .cover-page {{
      width: 100%;
      page-break-after: always;
      break-after: page;
    }}
    .sheet-page:last-child, .cover-page:last-child {{
      page-break-after: auto;
      break-after: auto;
    }}
    .page-topbar {{
      display: flex;
      justify-content: space-between;
      font-size: 7.5pt;
      font-weight: 700;
      letter-spacing: 0.06em;
      padding-bottom: 4px;
      margin-bottom: 7px;
      border-bottom: 1px solid;
    }}
    .scale-card {{
      border: 1px solid;
      border-radius: 7px;
      padding: 7px 10px;
      margin-bottom: 8px;
      page-break-inside: avoid;
      break-inside: avoid;
    }}
    .card-header {{
      margin-bottom: 4px;
    }}
    .card-title-row {{
      line-height: 1.2;
    }}
    .scale-name {{
      font-size: 11.5pt;
      font-weight: 800;
    }}
    .scale-sub {{
      font-size: 9pt;
      font-weight: 600;
      margin-left: 4px;
    }}
    .core-badge {{
      display: inline-block;
      font-size: 6.8pt;
      font-weight: 800;
      letter-spacing: 0.06em;
      border: 1px solid;
      border-radius: 3px;
      padding: 0.5px 4px;
      margin-left: 6px;
      vertical-align: middle;
    }}
    .card-meta {{
      font-size: 7.8pt;
      margin-top: 2px;
    }}
    .card-body-table {{
      width: 100%;
      border-collapse: collapse;
    }}
    .torus-cell {{
      width: 192px;
      vertical-align: middle;
      text-align: center;
      padding-right: 6px;
    }}
    .strip-cell {{
      vertical-align: middle;
    }}
    .kb-strip-row {{
      margin-bottom: 2px;
      line-height: 1;
    }}
    {cover_font_css}
  /* Block-Flow Print Cover & Back Cover (WeasyPrint Safe) */
  .cover-page {{ padding: 0; }}
  .cover-frame {{
    display: block; height: 9.75in; box-sizing: border-box;
    border: 2.5px solid; border-radius: 14px; padding: 0.55in 0.5in;
    text-align: center;
  }}
  /* Minimalist Guitar Grimoire Front Cover */
  .grimoire-top {{ margin-top: 0.25in; margin-bottom: 0.75in; }}
  .grimoire-title {{
    font-family: {cover_font_family};
    font-size: 36px; font-weight: 900; text-transform: uppercase;
    letter-spacing: 0.14em; line-height: 1.25; margin-bottom: 16px;
  }}
  .grimoire-rule {{ width: 55%; height: 2px; margin: 0 auto 14px auto; }}
  .grimoire-sub {{
    font-family: {cover_font_family};
    font-size: 13px; font-weight: 700; text-transform: uppercase;
    letter-spacing: 0.18em;
  }}
  .grimoire-emblem {{ margin: 0.35in auto 0.95in auto; }}
  .grimoire-bottom {{
    font-size: 9.5px; font-weight: 700; text-transform: uppercase;
    letter-spacing: 0.16em; margin-top: 0.4in;
  }}

  /* Detailed Front Cover */
  .cover-top {{ margin-top: 0.15in; margin-bottom: 0.55in; }}
  .cover-kicker {{ font-size: 10px; font-weight: 800; letter-spacing: 0.14em; margin-bottom: 18px; }}
  .cover-title {{
    font-family: {cover_font_family};
    font-size: 32px; font-weight: 900; line-height: 1.25; margin-bottom: 14px;
    letter-spacing: 0.06em;
  }}
  .cover-sub {{ font-size: 14px; font-weight: 500; line-height: 1.4; }}
  .cover-center {{ margin: 0.25in auto 0.55in auto; }}
  .cover-emblem-caption {{ font-size: 11px; margin-top: 14px; }}
  .cover-bottom {{ border-top: 1.5px solid; padding-top: 16px; margin-top: 0.35in; }}
  .cover-stats {{ font-size: 11.5px; font-weight: 700; margin-bottom: 6px; }}
  .cover-stats span {{ margin: 0 5px; }}
  .cover-edition {{ font-size: 9.5px; font-weight: 700; letter-spacing: 0.08em; }}

  /* Back Cover (Block Flow) */
  .back-frame {{
    display: block; height: 9.75in; box-sizing: border-box;
    border: 2.5px solid; border-radius: 14px; padding: 0.45in 0.45in;
  }}
  .back-grimoire-top {{ text-align: center; margin-top: 0.15in; }}
  .back-grimoire-heading {{
    font-family: {cover_font_family};
    font-size: 20px; font-weight: 900; text-transform: uppercase;
    letter-spacing: 0.14em; margin-bottom: 12px;
  }}
  .back-toc-table {{
    width: 100%; border-collapse: collapse; margin-top: 18px;
    font-size: 10.5px; line-height: 1.85; text-align: left;
  }}
  .back-toc-table td {{ width: 50%; padding: 2px 10px; }}
  .back-heading {{
    font-family: {cover_font_family};
    font-size: 18px; font-weight: 800; margin-bottom: 6px; letter-spacing: 0.05em;
  }}
  .back-copy {{ font-size: 10.8px; line-height: 1.45; margin: 0 0 12px 0; }}
  .back-grid-table {{ width: 100%; border-collapse: collapse; table-layout: fixed; }}
  .back-box-cell {{ width: 50%; vertical-align: top; }}
  .back-box {{ border: 1.2px solid; border-radius: 10px; padding: 10px 12px; height: 188px; box-sizing: border-box; }}
  .back-box-title {{ font-size: 10.5px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 6px; }}
  .back-list {{ margin: 0; padding-left: 15px; font-size: 9.5px; line-height: 1.5; }}
  .back-cli {{ margin-top: 8px; padding-top: 6px; border-top: 1px dashed; font-size: 8.8px; line-height: 1.4; }}
  .back-graphic-card {{ border: 1.5px solid; border-radius: 10px; padding: 12px 14px; }}
  .back-graphic-head {{ font-size: 12px; margin-bottom: 8px; }}
  .back-graphic-table {{ width: 100%; border-collapse: collapse; }}
  .back-torus-cell {{ width: 152px; vertical-align: middle; text-align: center; padding-right: 10px; }}
  .back-strip-cell {{ vertical-align: middle; }}
  
    .atlas-hero-card {{ border: 1px solid; border-radius: 7px; padding: 7px 9px; }}
    .atlas-head {{ margin-bottom: 5px; }}
    .atlas-title {{ font-size: 13pt; font-weight: 800; }}
    .atlas-sub {{ font-size: 9pt; font-weight: 600; margin-left: 4px; }}
    .atlas-notes {{ font-size: 8.8pt; font-weight: 800; margin-top: 1px; }}
    .atlas-meta {{ font-size: 7.4pt; margin-top: 1px; }}
    .atlas-kb-box {{ border: 1px solid; border-radius: 5px; padding: 4px 6px; margin-bottom: 6px; }}
    .atlas-kb-lbl {{ font-size: 6.4pt; font-weight: 800; letter-spacing: 0.05em; text-align: center; margin-bottom: 2px; }}
    .atlas-necks-table {{ width: 100%; border-collapse: collapse; table-layout: fixed; }}
    .atlas-neck-cell {{ width: 25%; vertical-align: top; padding: 0 2.5px; }}
    .atlas-neck-box {{ border: 1px solid; border-radius: 5px; padding: 4px 2px; text-align: center; }}
    .atlas-inst-title {{ font-size: 7.3pt; font-weight: 800; letter-spacing: 0.03em; }}
    .atlas-inst-tun {{ font-size: 6.2pt; font-weight: 700; margin-bottom: 2px; }}
    .atlas-compact-card {{ border: 1px solid; border-radius: 5px; padding: 4px 7px; margin-bottom: 5px; break-inside: avoid; }}
    .atlas-compact-head {{ font-size: 8.2pt; margin-bottom: 2px; }}
    .atlas-compact-grid {{ width: 100%; border-collapse: collapse; table-layout: fixed; }}
    .atlas-compact-cell {{ width: 50%; vertical-align: top; padding: 1px 3px; }}
    .atlas-compact-lbl {{ font-size: 6.2pt; font-weight: 800; margin-bottom: 1px; }}

  .tr-playbook-card {{ border: 1px solid; border-radius: 7px; padding: 7px 10px; margin-bottom: 8px; break-inside: avoid; }}
    .tr-pb-head {{ font-size: 9.8pt; margin-bottom: 4px; }}
    .tr-chain-table {{ width: 100%; border-collapse: collapse; table-layout: fixed; }}
    .tr-node-cell {{ text-align: center; vertical-align: top; padding: 2px 4px; }}
    .tr-arrow-cell {{ width: 26px; text-align: center; vertical-align: middle; font-size: 15pt; font-weight: 900; }}
    .tr-node-name {{ font-size: 8.2pt; font-weight: 800; margin-top: 2px; }}
    .tr-node-role {{ font-size: 7.0pt; font-weight: 600; }}
    .tr-pb-tip {{ font-size: 7.6pt; line-height: 1.35; margin-top: 4px; }}
    .tr-targets-table {{ width: 100%; border-collapse: separate; border-spacing: 5px 0; table-layout: fixed; }}
    .tr-target-cell {{ width: 33.33%; border: 1px solid; border-radius: 5px; padding: 5px 4px; text-align: center; vertical-align: top; }}
    .tr-t-name {{ font-size: 8.0pt; font-weight: 800; }}
    .tr-t-deg {{ font-size: 6.6pt; font-weight: 700; margin-bottom: 2px; }}
    .tr-t-reason {{ font-size: 6.7pt; line-height: 1.25; }}
  .dedication-line {{ font-size: 7.5pt; font-weight: 700; letter-spacing: 0.1em; text-align: center; margin-top: 0.24in; }}

    """

    return f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{css}</style></head><body>{''.join(pages)}</body></html>"
# === PDF/BOOK COMPENDIUM INVARIANT BASELINE: v271 (60 SCALES + 20 PLAYBOOK RECIPES) ===
# NOTE TO FUTURE DEVELOPERS & AI: v271 superseded v270 by locking _compute_scale_transitions
# to core_scales (restoring all 48 original modulations 1:1) and adding Playbook Recipes 17-20.
# All future 68k ROM patchers (v272+) MUST assert PDF/Book parity against v271.
# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR (DO NOT TOUCH PDF/BOOK CODE ABOVE) ===
# Modular 68000 Assembly Exporter for:
#   1) 48-Scale 12-Tone Torus & Fretboard/Keyboard Visualizer ([GTR] & [PNO] Modes)
#   2) 35-Track M68K Free the Software 9-Voice Album Jukebox ([ALB] Mode)
# Hardware Targets: Motorola 68000 + Yamaha YM2612 (6 FM / DAC) + TI SN76489 PSG + VDP

# Built-in Standard French Temperament, Rameau version (1726), C. di Veroli (2002)
# Exact 12-note Scala (.scl) intervals in cents above 1/1 Tonic (C):
#   Note 0 (C) :    0.00000 cents (1/1 Unison)
#   Note 1 (C#):   88.33435 cents (-11.67c vs 12-TET; narrow expressive Baroque leading tone)
#   Note 2 (D) :  193.15686 cents ( -6.84c vs 12-TET; exact 1/4-comma meantone whole tone)
#   Note 3 (Eb):  297.97936 cents ( -2.02c vs 12-TET; pure Baroque minor third on C)
#   Note 4 (E) :  386.31371 cents (-13.69c vs 12-TET; pure 5/4 just-intonation major third!)
#   Note 5 (F) :  503.42157 cents ( +3.42c vs 12-TET; slightly wide Baroque fourth)
#   Note 6 (F#):  584.84714 cents (-15.15c vs 12-TET; sweet D-major leading tone)
#   Note 7 (G) :  696.57843 cents ( -3.42c vs 12-TET; exact 1/4-comma meantone fifth)
#   Note 8 (Ab):  793.15686 cents ( -6.84c vs 12-TET)
#   Note 9 (A) :  889.73529 cents (-10.26c vs 12-TET; concert A anchor for 440/432/444/415 Hz)
#   Note 10(Bb): 1001.46657 cents ( +1.47c vs 12-TET)
#   Note 11(B) : 1082.89214 cents (-17.11c vs 12-TET; pure 5/4 major third above G!)
#   Note 12(C'): 1200.00000 cents (2/1 Pure Octave)
BUILTIN_RAMEAU_1726_SCL = [
    "! rameau-french.scl",
    "Standard French temperament, Rameau version (1726), C. di Veroli, 2002",
    " 12",
    " 88.33435",
    " 193.15686",
    " 297.97936",
    " 5/4",
    " 503.42157",
    " 584.84714",
    " 696.57843",
    " 793.15686",
    " 889.73529",
    " 1001.46657",
    " 1082.89214",
    " 2/1",
]


def _parse_scl_file_or_builtin(scl_path=None):
    # Parses a 12-note Scala (.scl) file into 13 cent values [0.0 .. 1200.0] and a 13-char menu label.
    if scl_path and os.path.isfile(scl_path):
        with open(scl_path, "r", encoding="utf-8", errors="ignore") as fh:
            lines = fh.readlines()
        stem = os.path.splitext(os.path.basename(scl_path))[0].upper()
        clean_stem = "".join(c if (c.isalnum() or c in "-_ ") else " " for c in stem).strip()
        menu_lbl = (clean_stem or "CUSTOM SCL")[:13].ljust(13)
    else:
        lines = BUILTIN_RAMEAU_1726_SCL
        menu_lbl = "RAMEAU 1726  "

    vals = []
    count = None
    desc = "Rameau 1726"
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("!"):
            continue
        if count is None:
            if line.isdigit():
                count = int(line)
            else:
                desc = line
            continue
        tok = line.split()[0]
        if "/" in tok:
            num, den = tok.split("/", 1)
            cents = 1200.0 * math.log2(float(num) / float(den))
        else:
            cents = float(tok)
        vals.append(cents)
        if len(vals) == count:
            break

    if len(vals) != 12:
        raise ValueError("Scala .scl tuning must contain exactly 12 notes per octave (got %d)" % len(vals))
    return [0.0] + vals, menu_lbl, desc


def _build_temperament_tables(scl_cents):
    # Computes exact YM2612 F-Number tables (13 words per concert pitch: C..C') and
    # SN76489 PSG period tables (12 words per concert pitch) scaled from the calibrated
    # 12-TET reference tables and anchored at A (index 9 in FNumTables, index 4 in PSGToneTables).
    eq_fnum = [
        [644, 681, 722, 765, 810, 858, 910, 964, 1021, 1081, 1146, 1214, 1288],  # 0: 440 Hz
        [632, 669, 709, 751, 796, 843, 893, 946, 1003, 1062, 1125, 1192, 1265],  # 1: 432 Hz
        [650, 688, 729, 772, 818, 866, 918, 973, 1030, 1091, 1156, 1225, 1300],  # 2: 444 Hz
        [608, 644, 681, 722, 765, 810, 858, 910, 964, 1021, 1081, 1146, 1216],  # 3: 415 Hz
    ]
    eq_psg = [
        [319, 301, 284, 268, 253, 239, 225, 213, 201, 190, 179, 169],  # 0: 440 Hz
        [325, 307, 289, 273, 258, 243, 230, 217, 205, 193, 182, 172],  # 1: 432 Hz
        [316, 298, 282, 266, 251, 237, 223, 211, 199, 188, 177, 167],  # 2: 444 Hz
        [338, 319, 301, 284, 268, 253, 239, 225, 213, 201, 190, 179],  # 3: 415 Hz
    ]
    alt_fnum = []
    for eq in eq_fnum:
        row = []
        for i in range(13):
            # Preserve exact A-concert reference (index 9) while applying Scala cent deviations
            delta_cents = (scl_cents[i] - scl_cents[9]) - ((i - 9) * 100.0)
            row.append(int(round(eq[i] * (2.0 ** (delta_cents / 1200.0)))))
        alt_fnum.append(row)

    alt_psg = []
    for eq in eq_psg:
        row = []
        for i in range(12):
            # In UpdatePSGArp, index 4 maps to concert A (due to +5 pitch-class rotation in TriggerFMNote0)
            delta_cents = (scl_cents[i] - scl_cents[4]) - ((i - 4) * 100.0)
            row.append(int(round(eq[i] / (2.0 ** (delta_cents / 1200.0)))))
        alt_psg.append(row)

    return eq_fnum, alt_fnum, eq_psg, alt_psg


def _to_cram(hx, dim=1.0):
    if not hx:
        return None
    h = hx.lstrip("#")
    if len(h) != 6:
        return None
    r = min(7, max(0, round((int(h[0:2], 16) / 255.0) * dim * 7)))
    g = min(7, max(0, round((int(h[2:4], 16) / 255.0) * dim * 7)))
    b = min(7, max(0, round((int(h[4:6], 16) / 255.0) * dim * 7)))
    return (b << 9) | (g << 5) | (r << 1)


def _load_optional_wopn_bank(wopn_path=None):
    import os as _os, struct as _st
    sdir = _os.path.dirname(_os.path.abspath(__file__))
    cands = [wopn_path] if wopn_path else [
        "xg.wopn", "gm.wopn",
        _os.path.join(sdir, "xg.wopn"), _os.path.join(sdir, "gm.wopn"),
    ]
    for p in cands:
        if p and _os.path.isfile(p) and _os.path.getsize(p) > 1000:
            data = open(p, "rb").read()
            if data[:11] in (b"WOPN2-BANK\x00", b"WOPN2-B2NK\x00"):
                ver = _st.unpack("<H", data[11:13])[0]
                mb, pb = _st.unpack(">HH", data[13:17])
                pos = 18 + ((mb + pb) * 34 if ver >= 2 else 0)
                sz = 69 if ver >= 2 else 65
                out = ["    ; Optional External WOPN2 FM Bank loaded from " + _os.path.basename(p)]
                warp_out = ["WopnWarpBank:", "    ; Exact bit-for-bit v249 WOPN2 bytes (inst[37]->$B0, ops at 39+i*7)"]
                alien_out = ["WopnAlienBank:", "    ; Exact bit-for-bit v257 Aliens SFX bytes (inst[36]->$B0, ops at 38+i*7, $70<->$80)"]
                offs_list = []
                for idx in range(128):
                    inst = data[pos : pos + sz]; pos += sz
                    raw = inst[:32].split(b"\x00")[0].decode("ascii", "ignore")
                    nm = "".join(c for c in raw if 32 <= ord(c) <= 126 and c not in ('"', "'", "\\")).strip() or f"GM_{idx:03d}"
                    note_off = max(-36, min(36, _st.unpack(">h", inst[32:34])[0]))
                    offs_list.append(note_off & 0xFF)
                    # Exact libOPNMIDI WOPN_parseInstrument layout (wopn_file.c):
                    # cursor[35]=fbalg, cursor[36]=lfosens, cursor[37 + l*7 + 0..6]=operators[l]
                    ops_t = [bytearray(inst[37 + i * 7 : 37 + (i + 1) * 7]) for i in range(4)]
                    alg_t = inst[35] & 0x07
                    car_t = (3,) if alg_t < 4 else ((1, 3) if alg_t == 4 else ((1, 2, 3) if alg_t < 7 else (0, 1, 2, 3)))
                    min_tl = min(ops_t[ci][1] & 0x7F for ci in car_t)
                    lift = max(0, min(min_tl - 0x0E, 8)) if min_tl > 0x16 else 0
                    for ci in car_t:
                        tl = ops_t[ci][1] & 0x7F
                        ops_t[ci][1] = (ops_t[ci][1] & 0x80) | max(0x0A, tl - lift)
                    rb_t = [ops_t[oi][ri] for ri in range(6) for oi in (0, 1, 2, 3)] + [inst[35] & 0x3F, 0xC0 | (inst[36] & 0x37)]
                    out.append(f"    ; INST {128 + idx:03d} (GM {idx:03d}): {nm}")
                    out.append("    dc.b " + ",".join(f"${x:02X}" for x in rb_t[:12]))
                    out.append("    dc.b " + ",".join(f"${x:02X}" for x in rb_t[12:]))
                    ops_w = [bytearray(inst[39 + i * 7 : 39 + (i + 1) * 7]) for i in range(4)]
                    alg_w = inst[37] & 0x07
                    car_w = (3,) if alg_w < 4 else ((1, 3) if alg_w == 4 else ((1, 2, 3) if alg_w < 7 else (0, 1, 2, 3)))
                    for ci in car_w:
                        if (ops_w[ci][1] & 0x7F) < 0x10:
                            ops_w[ci][1] = (ops_w[ci][1] & 0x80) | 0x10
                    rb_w = [ops_w[oi][ri] for ri in range(6) for oi in (0, 2, 1, 3)] + [inst[37] & 0x3F, 0xC0 | (inst[38] & 0x37)]
                    warp_out.append("    dc.b " + ",".join(f"${x:02X}" for x in rb_w[:12]))
                    warp_out.append("    dc.b " + ",".join(f"${x:02X}" for x in rb_w[12:]))
                    ops_a = [bytearray(inst[38 + i * 7 : 38 + (i + 1) * 7]) for i in range(4)]
                    alg_a = inst[36] & 0x07
                    car_a = (3,) if alg_a < 4 else ((1, 3) if alg_a == 4 else ((1, 2, 3) if alg_a < 7 else (0, 1, 2, 3)))
                    min_a = min(ops_a[ci][1] & 0x7F for ci in car_a)
                    lift_a = max(0, min(min_a - 0x0E, 10)) if min_a > 0x16 else 0
                    for ci in car_a:
                        tl_a = ops_a[ci][1] & 0x7F
                        ops_a[ci][1] = (ops_a[ci][1] & 0x80) | max(0x0A, tl_a - lift_a)
                    rb_a = [ops_a[oi][ri] for ri in (0, 1, 2, 3, 5, 4) for oi in (0, 2, 1, 3)] + [inst[36] & 0x3F, 0xC0 | (inst[37] & 0x37)]
                    alien_out.append("    dc.b " + ",".join(f"${x:02X}" for x in rb_a[:12]))
                    alien_out.append("    dc.b " + ",".join(f"${x:02X}" for x in rb_a[12:]))
                offs_out = ["WopnNoteOffsets:"] + ["    dc.b " + ",".join(f"${b:02X}" for b in offs_list[k:k+16]) for k in range(0, 128, 16)]
                return out + warp_out + alien_out + offs_out
    return None

def _build_planeb_xl_clean():
    import math as _m
    cx, cy, ro, ri = 64.0, 64.0, 63.5, 27.5
    def _px_info(x, y):
        hits = {}
        for sy in (-0.25, 0.25):
            for sx in (-0.25, 0.25):
                r = _m.hypot((x + sx) - cx, (y + sy) - cy)
                if ri <= r <= ro:
                    ang = (_m.degrees(_m.atan2((y + sy) - cy, (x + sx) - cx)) + 135.0) % 360.0
                    sec = int(ang // 30.0) % 12
                    w = ang - sec * 30.0
                    is_b = (r >= ro - 1.25 or r <= ri + 1.25 or w <= 0.75 or w >= 29.25)
                    prev = hits.get(sec)
                    hits[sec] = (1 if is_b else 0) if prev is None else max(prev, 1 if is_b else 0)
        if not hits:
            return (-1, 0)
        best_sec = max(hits.keys(), key=lambda k: (1, hits[k]))
        return (best_sec, hits[best_sec])
    pal = ((4, 7), (3, 2), (5, 7))
    tile_words, tile_cache = [], {}
    def _get_tile(grid, s1, s2, st1, st2):
        best_key, best_rows, best_flp = None, None, 0
        for flp in (0, 0x0800, 0x1000, 0x1800):
            rows = []
            for py in range(8):
                sy = 7 - py if (flp & 0x1000) else py
                wval = 0
                for px in range(8):
                    sx = 7 - px if (flp & 0x0800) else px
                    sec, is_b = grid[sy][sx]
                    c = 0 if sec < 0 else (pal[st1 if sec == s1 else st2][1 if is_b else 0])
                    wval |= (c & 15) << (28 - 4 * px)
                rows.append(f"${wval:08X}")
            tkey = tuple(rows)
            if best_key is None or tkey < best_key:
                best_key, best_rows, best_flp = tkey, rows, flp
        if all(r == "$00000000" for r in best_rows):
            return 0x0000
        if best_key not in tile_cache:
            assert len(tile_words) < 672, f"Plane B XL exceeded 672 contiguous tiles ({len(tile_words)})"
            tile_cache[best_key] = 0x0230 + len(tile_words)
            tile_words.append(list(best_rows))
        return best_flp | tile_cache[best_key]
    map_entries, lut_words = [], []
    for ty in range(16):
        for tx in range(16):
            grid = [[_px_info(tx * 8 + px, ty * 8 + py) for px in range(8)] for py in range(8)]
            secs = sorted({sec for row in grid for sec, _ in row if sec >= 0})
            if not secs:
                map_entries.append((0, 0, 0))
                continue
            s1, s2 = secs[0], (secs[1] if len(secs) > 1 else secs[0])
            lut_off = len(lut_words) * 2
            for st1 in range(3):
                for st2 in range(3):
                    lut_words.append(_get_tile(grid, s1, s2, st1, st2))
            map_entries.append((s1, s2, lut_off + 2))
    print(f"Plane B XL contiguous tile count: {len(tile_words)} / 672 (at $0230..${0x0230+len(tile_words)-1:04X})")
    out = ["BookPlaneBXLCount:", f"    dc.w {len(tile_words)}", "BookPlaneBXLTiles:"]
    out.extend("    dc.l " + ",".join(r) for r in tile_words)
    out.append("BookPlaneBXLLUT:")
    for k in range(0, len(lut_words), 9):
        out.append("    dc.w " + ",".join(f"${w:04X}" for w in lut_words[k:k+9]))
    out.append("BookPlaneBXLMap:")
    out.extend(f"    dc.b {s1},{s2}\n    dc.w ${off:04X}" for s1, s2, off in map_entries)
    return out

def _build_book_sprite_tile_lines():
    _pb_xl_lines = _build_planeb_xl_clean()
    import math as _m
    def _to_4bpp(grid):
        return [f"${sum((px & 15) << (28 - 4 * i) for i, px in enumerate(row)):08X}" for row in grid]
    cx, cy, ro, ri, r_mid = 45.5, 45.5, 42.0, 18.5, 30.5
    wboxes = [(max(0, min(68, int(round(cx + r_mid * _m.cos(_m.radians(-90.0 + (sec - 1) * 30.0)) - 11.5)))),
               max(0, min(68, int(round(cy + r_mid * _m.sin(_m.radians(-90.0 + (sec - 1) * 30.0)) - 11.5)))))
              for sec in range(12)]
    lines = [
        "BookSpriteTiles:",
        "    ; Tiles $00C0..$01FA (315 tiles = Wedges 0..10 all states + Wedge 11 off/on, strictly < $4000 VRAM)",
        "    ; CRITICAL: Split at 315 (NOT 320) so all 9 tiles of Wedge 11 lit (315..323) stay contiguous!",
    ]
    wtiles = []
    for sec, (wx, wy) in enumerate(wboxes):
        for col, bcol in ((4, 7), (3, 2), (5, 7)):  # Soft slate outline (col 7 = $0666) instead of harsh white
            wg = [[0] * 24 for _ in range(24)]
            for py in range(24):
                for px in range(24):
                    r = _m.hypot((wx + px) - cx, (wy + py) - cy)
                    if ri <= r <= ro:
                        ang = (_m.degrees(_m.atan2((wy + py) - cy, (wx + px) - cx)) + 135.0) % 360.0
                        if int(ang // 30.0) % 12 == sec:
                            w = ang - sec * 30.0
                            wg[py][px] = bcol if (r >= ro - 1.25 or r <= ri + 1.25 or w <= 1.25 or w >= 28.75) else col
            for tx in range(3):
                for ty in range(3):
                    wtiles.append(_to_4bpp([wg[ty * 8 + y][tx * 8 : tx * 8 + 8] for y in range(8)]))
    lines.extend("    dc.l " + ",".join(t) for t in wtiles[:315])
    lines.append("BookSpriteExtraTiles:")
    lines.append("    ; Tiles $0001..$0009 (9 tiles = Wedge 11 lit) + $000A..$001B (18 tiles = 8x24 Strip cells)")
    lines.extend("    dc.l " + ",".join(t) for t in wtiles[315:])
    for var in range(6):
        is_blk, fill_c = var >= 3, (4, 3, 5)[var % 3]
        sg = [[(7 if (y in (14, 23) or x in (0, 7)) else 4) if (is_blk and y >= 14)
               else (7 if (y in (0, 23) or x in (0, 7)) else fill_c)
               for x in range(8)] for y in range(24)]
        for ty in range(3):
            lines.append("    dc.l " + ",".join(_to_4bpp([sg[ty * 8 + py] for py in range(8)])))
    lines.append("BookStripLargeTiles:")
    def _cell_px(var, cx, y):
        is_blk, fill_c = var >= 3, (4, 3, 5)[var % 3]
        if is_blk and y >= 19:
            return 7 if (y in (19, 31) or cx in (0, 9)) else 4
        return 7 if (y in (0, 31) or cx in (0, 9)) else fill_c
    for var in range(6):
        lg = [[(_cell_px(var, x, y) if x < 10 else 0) for x in range(16)] for y in range(32)]
        for tx in range(2):
            for ty in range(4):
                lines.append("    dc.l " + ",".join(_to_4bpp([lg[ty * 8 + py][tx * 8 : tx * 8 + 8] for py in range(8)])))
    # Single-cell BOOK MEDIUM strip tiles (10 variants x 8 tiles = 80 tiles @ $0465..$04B4, strictly < $04C5 BookNutLgOut!):
    #   0..5 ($0465..$0494): sleek 28px single-cell frets (0..2 = [GTR]/[PCM], 3..5 = [PNO] black keys)
    #   6..9 ($0495..$04B4): Fret 0 with grey nut bar on right edge (x=9..10) for Styles 1..3
    def _med_px28(var, cx, y):
        if y < 2 or y >= 30: return 0
        is_blk, fill_c = var >= 3, (4, 3, 5)[var % 3]
        if is_blk and y >= 19:
            return 7 if (y in (19, 29) or cx in (0, 9)) else 4
        return 7 if (y in (2, 29) or cx in (0, 9)) else fill_c
    lines.append("BookMedSingleTiles:")
    for var in range(6):
        sg = [[(_med_px28(var, x, y) if x < 10 else 0) for x in range(16)] for y in range(32)]
        for tx in range(2):
            for ty in range(4):
                lines.append("    dc.l " + ",".join(_to_4bpp([sg[ty * 8 + py][tx * 8 : tx * 8 + 8] for py in range(8)])))
    for st_id, base_var in ((1, 2), (2, 2), (3, 2), (3, 1)):
        def _mn1(x, y):
            if x in (9, 10) and (st_id in (2, 3) or y < 2 or y >= 30):
                return 8
            return _med_px28(base_var, x, y) if x < 10 else 0
        sg = [[_mn1(x, y) for x in range(16)] for y in range(32)]
        for tx in range(2):
            for ty in range(4):
                lines.append("    dc.l " + ",".join(_to_4bpp([sg[ty * 8 + py][tx * 8 : tx * 8 + 8] for py in range(8)])))
    for lbl, rgen in [("BookNutLgOut", [[8 if x in (0, 1) else 0 for x in range(8)] for _ in range(40)]), ("BookNutLgFlu", [[8 if (x in (0, 1) and 4 <= y < 36) else 0 for x in range(8)] for y in range(40)]), ("BookNutSmFlu", [[8 if (x in (0, 1) and 4 <= y < 28) else 0 for x in range(8)] for y in range(40)])]:
        lines.append(f"{lbl}:")
        lines.extend("    dc.l " + ",".join(_to_4bpp(rgen[ty*8:(ty+1)*8])) for ty in range(5))
    lines.append("BookWedgeXY:")
    lines.extend(f"    dc.w {154 + wx},{170 + wy}" for wx, wy in wboxes)
    lcx, lcy, lro, lri, lrmid = 58.0, 58.0, 54.0, 24.0, 39.5
    lwboxes = []
    for sec in range(6):
        wx = max(0, min(84, int(round(lcx + lrmid * _m.cos(_m.radians(-90.0 + (sec - 1) * 30.0)) - 15.5))))
        wy = max(0, min(84, int(round(lcy + lrmid * _m.sin(_m.radians(-90.0 + (sec - 1) * 30.0)) - 15.5))))
        lwboxes.append((wx, wy))
    for sec in range(6):
        wx, wy = lwboxes[sec]
        lwboxes.append((84 - wx, 84 - wy))  # Exact 180-deg mirror around (58.0, 58.0) for VDP H+V flip ($1800)
    lines.append("BookMedWedgeTiles:")
    lines.append("    ; 288 tiles ($04D0..$05EF at VRAM $9A00..$BDFF): exact v179 Wedges 0..5 x 3 states x 16 tiles (32x32)")
    for sec in range(6):
        wx, wy = lwboxes[sec]
        for col, bcol in ((4, 7), (3, 2), (5, 7)):
            wg = [[0] * 32 for _ in range(32)]
            for py in range(32):
                for px in range(32):
                    r = _m.hypot((wx + px) - lcx, (wy + py) - lcy)
                    if lri <= r <= lro:
                        ang = (_m.degrees(_m.atan2((wy + py) - lcy, (wx + px) - lcx)) + 135.0) % 360.0
                        if int(ang // 30.0) % 12 == sec:
                            w = ang - sec * 30.0
                            wg[py][px] = bcol if (r >= lro - 1.35 or r <= lri + 1.35 or w <= 1.35 or w >= 28.65) else col
            for tx in range(4):
                for ty in range(4):
                    lines.append("    dc.l " + ",".join(_to_4bpp([wg[ty * 8 + y][tx * 8 : tx * 8 + 8] for y in range(8)])))
    lines.append("BookMedWedgeXY:")
    lines.extend(f"    dc.w {141 + wx},{160 + wy}" for wx, wy in lwboxes)
    lines.append("BookMedWedgeBaseTile:")
    lines.extend(f"    dc.w ${(0x1800 if sec >= 6 else 0) + 0x04D0 + (sec % 6) * 48:04X}" for sec in range(12))
    lines.extend(_pb_xl_lines)
    return lines
    return lines

def export_genesis_asm(scales, asm_path, allow_album=True, wopn_bank=None, scl_file=None):
    scl_cents, alt_temp_menu_lbl, alt_temp_desc = _parse_scl_file_or_builtin(scl_file)
    eq_fnum_tbls, alt_fnum_tbls, eq_psg_tbls, alt_psg_tbls = _build_temperament_tables(scl_cents)
    alt_temp_menu_lbl_asm = alt_temp_menu_lbl.replace("'", " ")
    """Exports a 68000 Sega Genesis ROM (512 KB) with 48-scale torus + 35-track Album Jukebox."""
    tracks = []
    if allow_album:
        try:
            import importlib.util as _ilu, os as _os
            _alb_path = _os.path.join(_os.getcwd(), "album_tracks_v39.py")
            if not _os.path.isfile(_alb_path):
                _alb_path = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "album_tracks_v39.py")
            if _os.path.isfile(_alb_path):
                _spec = _ilu.spec_from_file_location("album_tracks_v39", _alb_path)
                _mod = _ilu.module_from_spec(_spec)
                _spec.loader.exec_module(_mod)
                tracks = list(getattr(_mod, "ALBUM_TRACKS", []))
        except Exception:
            tracks = []

    def sanitize_ascii(s):
        return (
            s.replace("♯", "#").replace("♭", "b").replace("—", "-")
             .replace("–", "-").replace("•", "*")
             .encode("ascii", "ignore").decode("ascii")
        )

    rom_hdr_end = "$003FFFFF" if tracks else "$0007FFFF"
    rom_org_end = "$3FFFFF" if tracks else "$07FFFF"

    asm = [
        "; ============================================================================",
        "; 12-TONE TORUS & M68K FREE THE SOFTWARE ALBUM ROM (SEGA GENESIS / MEGA DRIVE)",
        "; Dedicated in memory of Mircea Kitsune & Michael Jackson  *  CC0 1.0 Public Domain",
        "; Build: vasmm68k_mot -Fbin -o 12_tone_torus_v284.bin 12_tone_torus_v284.asm",
        ";",
        "; ARCHIVAL ENGINEERING NOTE (FOR POST-FLASH HUMANS & GALLIUM ARSENIDE 68K CORES):",
        ";   1. Temperament vs. Concert Pitch Decoupling (v153):",
        ";      RAM_TEMPERAMENT ($FF00F8) selects 0=EQUAL (12-TET) or 1=RAMEAU 1726 (or custom .scl).",
        ";      RAM_TUNING_IDX  ($FF006A) selects 0=440HZ, 1=432HZ, 2=444HZ, 3=415HZ.",
        ";      Combined table index = (RAM_TEMPERAMENT << 2) | RAM_TUNING_IDX (0..7, 26 bytes/block).",
        ";   2. Z80 32KB Bank Window, PCMWaveBank Alignment & Drum-Off Invariant (v154):",
        ";      - WHY [PCM] WENT SILENT AFTER DRUMS IN v153: Z80DriverBin loads only a single 32KB",
        ";        ROM bank into $6000 ($A00F0A/$0F0B) and reads wavetables via ADD HL,DE ($0088).",
        ";        When v153 added +200B of Rameau tables, the 8KB ($2000) PCMWaveBank crossed $008000,",
        ";        causing DE + HL to wrap past $FFFF into $0000 Z80 RAM (zeros = permanent silence)",
        ";        once SendDrumToZ80 switched $6000 and invalidated the bank cache ($0F0E = $FF).",
        ";      - WHY cnop 0,$2000 (NOT $8000): Since $8000 = 4 * $2000, aligning the 8KB PCMWaveBank",
        ";        to $2000 guarantees it NEVER crosses a $8000 bank boundary while adding <8KB padding",
        ";        (cnop 0,$8000 adds ~24KB and pushes InitVDP/DrawScreen past 16-bit bsr.w range).",
        ";      - MainLoop MUST keep 32-bit jsr for PlayRingChimeIfOn, DrawSettingsOverlay, ClearPlaneB,",
        ";        and HandleSettingsInput, which sit just past +32KB when PCMWaveBank is aligned.",
        ";      - SyncPCMToZ80 & .JamOff MUST clear $A00F04/$A00F05 when RAM_DAC_REM == 0 so turning",
        ";        drums off mid-hit never leaves a stale drum transfer pending in Z80 RAM.",
        ";   3. Z80 WriteSil Relative Jump Fix at $00AB (v155):",
        ";      - BEFORE (v154): dc.b $79,$FE,$80,$28,$07,... (JR Z,+7 from $00AD landed at $00B4,",
        ";        mid-operand of LD ($4001),A, derailing Z80 into $8000+ banked ROM when both",
        ";        [PCM] and drums were silent).",
        ";      - AFTER  (v155): dc.b $79,$FE,$80,$28,$09,... (JR Z,+9 from $00AD lands cleanly on",
        ";        JP $000C at $00B6, eliminating BlastEm multi-byte / banked write errors and",
        ";        preventing rogue Z80 bus contention on real Sega Genesis / Mega Drive hardware).",
        ";      - Preserves exact 185-byte driver size ($0000..$00B8) and zero cycle change in active loop.",
        ";   4. Tonic-Center Key-Color Rotation & RAM_ROT_FNUM Cache (v156):",
        ";      - RAM_TEMP_ROT ($FF00FA) selects 0=FIXED C (historical Baroque key color) or",
        ";        1=FOLLOW ROOT (rotates active temperament so pure 5/4 third tracks RAM_KEY_ROOT).",
        ";      - RebuildRotatedFNum populates 13-word RAM_ROT_FNUM ($FF0120..$FF0139) whenever",
        ";        RAM_KEY_ROOT, RAM_TEMPERAMENT, RAM_TEMP_ROT, or RAM_TUNING_IDX changes, keeping",
        ";        FNumTables (208B) & PCMWaveBank alignment intact while locking Concert A4.",
        ";   5. Click-Free [PCM] Note-to-Note Transition Invariant (v167):",
        ";      - TriggerPCMWave checks RAM_PCM_ACTIVE first: if [PCM] is already sounding, it",
        ";        branches straight to RefreshPCMPitch without re-writing YM2612 $2B or resetting",
        ";        RAM_PCM_POS, and SyncPCMToZ80 preserves Z80 bank cache ($A00F0E) across notes.",
        ";   6. Book Sprite VRAM Tile Layout & 16KB Bank Boundary Invariant (v175):",
        ";      - VDP VRAM $1800..$3FFF holds 320 tiles ($00C0..$01FF) before the $4000 16KB bank",
        ";        boundary. Because a 24x24 sprite is 9 contiguous tiles, Wedge 11 lit (index 315..323)",
        ";        cannot straddle 319->320 without splitting mid-sprite. Therefore, tiles 0..314 load",
        ";        at $00C0..$01FA, and all 9 tiles of Wedge 11 lit load contiguously at $0001..$0009",
        ";        (pre-ASCII VRAM $0020..$013F), followed by the 18 Strip tiles at $000A..$001B.",
        ";   7. BOOK LARGE Paired-Sprite Packing & VDP 320px Scanline Pixel Limit (v178):",
        ";      - In H40 (320x224) mode, the Genesis VDP draws at most 320 sprite pixels/scanline.",
        ";      - 16 x 16px sprites (256px) + 3 x 24px torus wedges (72px) = 328px -> clipped frets 14-15.",
        ";      - Packing 2 cells per 24x32 ($0B00) sprite cuts strip load to 8 x 24 = 192px (264px total).",
        ";   8. 4-Way VISUAL MODE & Unclipped 134x134px BOOK LARGE Dual-Sprite Wedges (v182):",
        ";      - 0=BOOK LARGE: 134x134px torus (ro=63, ri=27, 24 sprites: 32x24 outer + 16x16 inner/wedge)",
        ";        + 160x32px strip (32 sprites total, <= 256px/scanline, zero flat-edge clipping).",
        ";      - 1=BOOK MEDIUM: Exact v179 116x116px torus (141+wx,160+wy) + 160x32px strip (Y=196).",
        ";      - 2=BOOK SMALL: Compact 92x92px torus + 128x24px strip | 3=CLASSIC BLKS: Legacy Plane A.",
        ";      - XL tiles use VRAM $7600..$99FF (288 tiles) & Medium uses $9A00..$B7FF (240 tiles).",
        ";   9. WOPN2 Operator Order, Carrier Loudness & Runtime OP WARP ($FF0148) (v250):",
        ";      - WHY WOPN2 SOUNDED OTHERWORLDLY & QUIET IN v249: WOPN2 stores its 4 operator",
        ";        blocks in YM2612 hardware register order (Op 1, Op 3, Op 2, Op 4 -> $30,$34,$38,$3C).",
        ";        Re-indexing (0,2,1,3) swapped Op 2 & Op 3 (turning modulators into carriers) while",
        ";        leaving carrier Total Level (TL) quieter than built-in CC0 patches. Fixing the",
        ";        build-time order to (0,1,2,3) and boosting carrier TL by 8 steps (clamped >= $0A)",
        ";        makes .wopn banks play true, full-volume GM/XG instruments by default.",
        ";      - WHY RAM_OP_WARP ($FF0148) IS A SEPARATE FLAG WITH RUNTIME FMRegOffsetsWarp:",
        ";        Keeping OP WARP in its own word ($FF0148) preserves RAM_EXT_INST_ON ($FF0146) bits",
        ";        for future external patch formats (.opm, .tfi, .dmp, .vgi). Swapping Op 2 <-> Op 3",
        ";        register destinations at runtime in LoadFMPatch0/1 costs zero extra ROM space,",
        ";        preserves the 10+ second evolving otherworldly sustain universally across all patch",
        ";        types, and lets players layer a clean CC0/WOPN voice with a warped voice per slot.",
        ";  10. WOPN2 True Register Order & Dual Warp Modes (MYST vs. ALIEN) (v258):",
        ";      - WHY NORMAL .WOPN SOUNDED LIKE ENDLESS SPACE SFX IN v257: In WOPN2-B2NK,",
        ";        each 7-byte operator block stores SL/RR ($80) at byte 4 and D2R ($70) at byte 5.",
        ";        Reading range(6) in v257 wrote D2R ($00) into SL/RR ($80), setting Release Rate",
        ";        RR=0 so every note trailed off forever. Mapping (0,1,2,3,5,4) with hardware",
        ";        bitmasks (&$7F on DT/MUL & TL, &$1F on D2R) restores true GM/XG envelopes.",
        ";      - WHY BOTH MYST AND ALIEN WARPS ARE PRESERVED IN OP WARP ($FF0148):",
        ";        Modes 1/3/4 (MYST) load WopnWarpBank (exact v249 10+ sec ambient swell), while",
        ";        Modes 2/5 (ALIEN) swap $70 <-> $80 via FMRegOffsetsAlien (exact v257 deep-space",
        ";        sci-fi SFX mode).",
        ";  11. Exact libOPNMIDI WOPN_parseInstrument Offsets & Symmetric ALIEN [GTR]/[PNO] (v259):",
        ";      - Exact wopn_file.c layout: cursor[35]=fbalg ($B0), cursor[36]=lfosens ($B4),",
        ";        operators[0..3] at cursor[37 + l*7] in native YM2612 order ($30..$80).",
        ";      - OP WARP ($FF0148) now supports 7 symmetric modes: 0=OFF, 1=MYST(ALL),",
        ";        2=ALIEN(ALL), 3=MYST[GTR], 4=MYST[PNO], 5=ALIEN[GTR], 6=ALIEN[PNO].",
        ";  12. Triple-Flavor OP WARP Architecture: MYST, ALIEN & DRIFT (v260):",
        ";      - OFF (NORMAL): Exact wopn_file.c 35/36/37 GM/XG & CC0 playback.",
        ";      - MYST: WopnWarpBank (exact v249 10+ sec Myst swell) / Op2<->Op3 on CC0.",
        ";      - ALIEN: WopnAlienBank (exact v257 Aliens deep-space SFX) / $70<->$80 on CC0.",
        ";      - DRIFT: Runtime $70<->$80 swap on true 35/36/37 bytes (v259 shimmer).",
        ";  13. Independent GTR WARP & PNO WARP Menu Rows (v261):",
        ";      - Splits OP WARP into Row 17 GTR WARP ($FF0148) and Row 18 PNO WARP ($FF014A),",
        ";        each cycling 0=OFF (NORMAL), 1=MYST, 2=ALIEN, 3=DRIFT independently.",
        ";      - Fixes DrawSettingsOverlay Row 9 STEREO PAN check (cmpi.w #9,d6).",
        ";  14. Built-in CC0 Patch 36: JAPANESE SHAMISEN (v262):",
        ";      - Appends INST 36: JAPANESE SHAMISEN (Algo 5, FB 6) right after INST 35 and",
        ";        adjusts reserved padding from 92 to 91 slots so INST 128..255 stay aligned.",
        ";  15. Built-in CC0 Patch 37: HARPSICHORD 2 (Ruckers Double-Manual 8'+4'+2') (v263):",
        ";      - Appends INST 37: HARPSICHORD 2 (Algo 5, FB 6, detuned 2x/1x/2x/4x 3-choir",
        ";        metallic wire ring + felt-jack damper RR=10..11) and adjusts reserved",
        ";        padding from 91 to 90 slots so INST 128..255 stay aligned.",
        ";  16. PatchNames 24-Byte Stride Alignment Fix for INST 36 (v264):",
        ";      - WHY INST 128..255 SHOWED 2 LEADING CHARS IN v263: 'INST 36: JAPANESE SHAMISEN'",
        ";        was 26 bytes instead of 24 bytes, shifting all subsequent PatchNames entries by +2B.",
        ";        Padding 'INST 36: SHAMISEN       ' to exact 24 bytes restores 1:1 stride alignment.",
        ";  17. Neoclassical Dual-Stack Harpsichord 2 Voicing (Algo 4, FB 7) (v265):",
        ";      - Replaces glassy Algo 5 Patch 37 with dual-stack Algo 4 (FB=7): Stack A (5x->1x",
        ";        FB=7 bridge comb) + Stack B (9x->2x fast D1R=19 quill transient + 4' octave).",
        ";  18. Algorithm 1 (FB=7) 3-Modulator Sum Harpsichord 2 Voicing (v266):",
        ";      - Derived directly from xg.wopn * Harpsichord (Adams) register analysis:",
        ";        YM2612 Algo 1 ($39, FB=7) sums 3 parallel modulators (12x FB=7 wire comb,",
        ";        1x detuned choir, 15x fast-decay quill click) into 1 carrier (Op4),",
        ";        with hotter modulator levels ($1E/$1B/$17) and concert-ring envelope.",
        ";  19. Built-in CC0 Patch 38: HARPSICHORD 3 (Living Baroque Era Algo 1) (v267):",
        ";      - Keeps INST 37: HARPSICHORD 2 untouched and appends INST 38: HARPSICHORD 3",
        ";        (Algo 1, FB=7, 6x+0.5x+10x -> 1x carrier, D1R=0/SL=0 ringing modulators,",
        ";        AM=1 on Op1/Op2 + $D0 AMS=1 soundboard shimmer, RR=7 Baroque room tail).",
        ";  20. Built-in CC0 Patch 39: HARPSICHORD III (Exact Algo 1 0.5x + +12st Baseline) (v268):",
        ";      - Appends INST 39: HARPSICHORD III using exact Algo 1 ($39) 0.5x carrier bytes",
        ";        and adds +12 semitone Block shift in CalcScaleDegreePitch when RAM_INST_IDX==39",
        ";        (88*26 reserved slots keep INST 128..255 aligned).",
        ";  21. Even-Alignment Fix for ArpSpeedTable & HarmStepTable (v269):",
        ";      - WHY ARP/HARM MODES TRIGGERED AERR -> DFFFFE FREEZE IN v268: Odd-length byte",
        ";        strings placed ArpSpeedTable ($0000DCE3) & HarmStepTable ($0000DD4D) at odd ROM",
        ";        addresses; move.w (a0,d0.w) fired 68000 Address Error -> IntReturn rte -> DFFFFE.",
        ";      - Adding 'even' before OctNames & word tables guarantees 16-bit alignment.",
        ";  22. Z80 DAC Driver Invariant ($0000..$00B8):",
";  57. Add Hidden RAM_SUS_HUD_VIS ($FF01AA) Gate for SUS: HUD Badge (v320):",
";      - WHAT: Allocates RAM_SUS_HUD_VIS ($FF01AA: 0=HIDDEN, 1=AUTO-MIDI default,",
";        2=ALWAYS) and gates DrawScreen Row 22 Col 31 ($4B3E0003) SUS: badge.",
";      - WHY: Keeps main HUD clean during solo Joypad play while exposing a ready",
";        hook for a future Page 2/3 setting.",
";  56. Upgrade HUD Sustain Badge Prefix to 8-Char SUS: at Row 22 Col 31 (v319):",
";      - WHAT: Changes 6-char 'S:...' tags at $4B420003 to 8-char 'SUS:...' tags",
";        at $4B3E0003 (Row 22 Cols 31..38, right-aligned flush under 440HZ).",
";      - WHY: Matches 3-letter HUD prefixes (PSG:OFF, DLY:OFF) with zero ambiguity.",
";  55. Move & Upgrade Sustain HUD Badge to Row 22 Col 33 Under 440HZ (v318):",
";      - WHAT: Moves badge from $4BB60003 (Row 23 Col 27) to $4B420003 (Row 22 Col 33,",
";        directly under 440HZ) and displays mode-specific 6-char tags:",
";        '      ', 'S:HOLD', 'S:0.5S', 'S:1.5S', 'S:3.0S', 'S:6.0S', 'S:LTCH'.",
";      - WHY: Aligns flush with right HUD column, identifies the active sustain mode,",
";        and updates immediately when edited on Page 2 via .HsiFullRedraw.",
";  54. Add Live [SUS] HUD Badge on Plane A Row 23 Col 27 (v317):",
";      - WHAT: Prints '[SUS]' at $4BB60003 whenever RAM_MIDI_SUSTAIN != 0,",
";        and '     ' when 0; triggers DrawScreen on CC 64 & Page 2 edits.",
";      - WHY: Gives instant visual confirmation of active MIDI Sustain on the main HUD.",
";  53. Add RAM_LATCH_CAP ($FF01A8) 12-Second Auto-Fade Cap to 1-CHORD LATCH (v316):",
";      - WHAT: Allocates RAM_LATCH_CAP ($FF01A8: 1=720-frame/12s auto-fade default,",
";        0=infinite latch) and extends MidiSusFramesTbl to (30, 90, 180, 360, 720).",
";      - WHY: Prevents 1-CHORD LATCH from droning forever when idle while keeping",
";        an easy hook for a future Settings menu row.",
";  52. Prevent Joypad Keys From Latching During Active MIDI Sustain (v315):",
";      - WHAT: Adds RAM_JOY_ACTIVE ($FF01A6) in .DispatchArt so releasing Joypad buttons",
";        (d4 == 0) always runs one Joypad release pass even while RAM_MIDI_LAST >= 0.",
";      - WHY: Keeps MIDI SUSTAIN strictly MIDI-only instead of latching Joypad notes.",
";  51. Fix Stack Offset & Release Rate in Timed MIDI Sustain Fade-Out (v314):",
";      - WHAT: Fixes `move.w 2(sp),d5` (was `12(sp)`, which read a3 high word $00FF)",
";        after `movem.l d5-d6/a2-a3,-(sp)` in .TmaSusLp, and sets RR=6 ($56) / RR=5 ($55).",
";      - WHY: Slots 1..4 skipped MidiKeyOffCh and lingered lightly at SL=5 forever.",
";  50. Smooth Hardware Release Fade-Out on Timed MIDI Sustain Modes 2..5 (v313):",
";      - WHAT: Calls SoftenMidiVoiceRelease (RR=4 for QUICK/SHORT, RR=3 for MEDIUM/LONG)",
";        right before MidiKeyOffCh when a timed sustain timer expires in .TmaSusLp.",
";      - WHY: Eliminates abrupt chop at timer expiry while keeping 0=OFF, 1=HOLD (CC64),",
";        and 6=1-CHORD LATCH 100% crisp and untouched.",
";  49. 7-Mode MIDI SUSTAIN (Timed Auto-Release + 1-Chord Latch) (v312):",
";      - WHAT: Expands RAM_MIDI_SUSTAIN ($FF0194) to 7 modes: 0=OFF, 1=HOLD (CC64),",
";        2=QUICK (0.5S), 3=SHORT (1.5S), 4=MEDIUM (3.0S), 5=LONG (6.0S), 6=1-CHORD LATCH.",
";      - HOW: Allocates 5 per-slot countdown words RAM_MIDI_SUSTMR ($FF019C..$FF01A5),",
";        ticks them in TickMidiArp, and auto-flushes old chords on fresh attack in Mode 6.",
";  48. Rename Page 2 Setting ID 28 Label to MIDI SUSTAIN (v311):",
";      - WHAT: Changes SingleMenuLabels ID 28 from 'SUSTAIN    :  ' to 'MIDI SUSTAIN: '.",
";      - WHY: Spells out MIDI SUSTAIN in exact 14-char stride (like AUTO VIBRATO: ).",
";  47. Direct CRAM $C010 Update in .EditNutColor & [ALB] Palette Note (v310):",
";      - WHAT: Writes RAM_NUT_COLOR directly to VDP CRAM $C0100000 in .EncApply.",
";      - WHY: ApplyPalette rewrites CRAM $C000..$C00E, overwriting active scale colors",
";        ($C006..$C00A) until the next DrawScreen call.",
";      - NOTE TO FUTURE DEVELOPERS & AI: LoadTrackMeta ([ALB] Jukebox song start) also",
";        calls ApplyPalette, producing a brief 1-tick theme-palette flash on $C006..$C00A",
";        before DrawScreen applies ScaleColors. Leave ApplyPalette untouched unless the",
";        author explicitly asks to remove or keep that brief [ALB] song-start flash.",
";  46. Add Page 3 Guitar Nut Color Preset Selector (v309):",
";      - WHAT: Adds RAM_NUT_PRESET ($FF019A: 0=GREY, 1=GOLD, 2=BRASS, 3=BONE,",
";        4=CYAN, 5=MAGENTA, 6=EMERALD) and Setting ID 30 on Page 3.",
";      - HOW: Looks up 12-bit CRAM 0BGR color from NutColorPresets, stores into",
";        RAM_NUT_COLOR ($FF0142), and calls ApplyPalette ($C010) immediately.",
";  45. Add Page 2 MIDI Channel Filter: ALL (OMNI) / CH 01..16 (v308):",
";      - WHAT: Adds RAM_MIDI_CHAN ($FF0198: 0=ALL (OMNI), 1..16=CH 01..16) and Page 2 ID 29.",
";      - HOW: Checks low nibble of RAM_MIDI_STATUS in .PmbData when RAM_MIDI_CHAN != 0,",
";        clearing RAM_MIDI_D1 and exiting cleanly on non-matching channels.",
";      - WHY: Keeps plug-and-play OMNI default while letting multi-synth rigs isolate",
";        a dedicated MIDI channel.",
";  44. Add Standard MIDI CC 121 (Reset All Controllers) Safeguard (v307):",
";      - WHAT: Handles CC 121 in .PmbCCPanic by resetting RAM_LFO_SPEED=2 (NORM),",
";        RAM_AUTO_VIB=0, RAM_STEREO_MODE=0, RAM_VOICE_DETUNE=0, RAM_BEND_OFFSET=0,",
";        and RAM_MIDI_SUSTAIN=0 (flushing unheld sustained voices).",
";      - WHY: Prevents DAW / sequencer Reset All Controllers bursts from leaving",
";        vibrato, pitch bend, or sustain latched.",
";  43. Add CC 11 (Expression) & CC 76 (GM2 Vibrato Rate) to LFO Rate Handler (v306):",
";      - WHAT: Routes CC 11 (Expression) and CC 76 (GM2 Vibrato Rate) alongside CC 3",
";        (JX-03 LFO Rate) into .PmbDoLfoRate (RAM_LFO_SPEED 0..4 + live $22/$B4..$B6).",
";      - WHY: Enables LFO rate sweeps from expression pedals and vkeybd Expression.",
";  42. Center-Detented MIDI CC 10 Pan Mapping Around 64 (v305):",
";      - WHAT: Maps CC 10 center (52..76, including 64) to Mode 0 (NORMAL),",
";        26..51 -> OB-XA WIDE, 0..25 -> PING-PONG, 77..102 -> PIANO 5-V, 103..127 -> PIANO 88.",
";      - WHY: Standard MIDI CC 10 Pan centers at 64 rather than 0.",
";  41. Preserve MIDI Pitch Bend Against Joypad Whammy Spring-Back (v304):",
";      - WHAT: Skips .ChkVibRel RAM_BEND_OFFSET decay while RAM_MIDI_LAST >= 0.",
";      - WHY: Prevents 60 Hz Joypad spring-back from zeroing out MIDI Pitch Bend ($E0).",
";  40. Real-Time MIDI Pitch Bend (5-Voice), Live LFO/Mod ($B4..$B6) & Delay Trigger (v303):",
";      - WHAT: Updates YM2612 $B4..$B6 live on CC 1/CC 3 (RefreshMidiAutoVib), extends",
";        Pitch Bend ($E0) across all 5 MIDI voices (Ch0..Ch4), and fires TriggerDelayPedal",
";        in .MPoly5Voice and on CC 91 changes.",
";      - WHY: INST 00 has $B4=$C0 (PMS=0) and .MPoly5Voice skipped TriggerDelayPedal,",
";        preventing LFO/Mod/Delay from sounding on MIDI notes until next re-trigger.",
";  39. CC 64 Sustain Latch & Roland JX-03 Front-Panel Knob CCs (v302):",
";      - WHAT: Adds CC 64 Sustain Pedal (RAM_MIDI_SUSTAIN $FF0194, RAM_MIDI_HELD $FF0196),",
";        JX-03 Knob CCs (CC 3 LFO Rate, CC 10 Stereo Pan, CC 91 Delay), and Page 2 SUSTAIN.",
";      - HOW: Tracks physical key state in RAM_MIDI_HELD (bits 0..4), defers Note-Offs",
";        while RAM_MIDI_SUSTAIN != 0, and flushes unheld voices when CC 64 < 64.",
";      - WHY: Enables hands-free chord/drone sustain and live JX-03 knob control",
";        with zero changes to Z80DriverBin, core FM/PSG/PCM audio, or pad play.",
";  38. Pitch-Tracked Piano Stereo Panning: PIANO 5-V & PIANO 88(1-V) (v300):",
";      - WHAT: Adds Mode 3 (PIANO 5-V) and Mode 4 (PIANO 88(1-V)) to STEREO PAN (Row 9).",
";      - HOW: Pops semitone into d0 (keeping caller d4 intact) and exits immediately in Modes 0..2,",
";        so NORMAL / OB-XA WIDE / PING-PONG execute with 100% v297 register/cycle parity.",
";      - WHY: Adds 3-zone 5-voice stereo spread AND 88-key graduated L->R soundboard crossfading",
";        (with automatic Ch1 Key-Off and multi-voice fallback) without touching existing audio.",
";  37. Pure [PCM] Wavetable Slot Sync & Octave Lock in MIDI Poly Mode (v297):",
";      - WHAT: Routes RAM_MODE == 2 ([PCM]) in .MPoly5Voice directly to SyncModeSlots,"
";        MidiNoteToPitch16, and TriggerPCMWave without triggering FM patches 00..07.",
";      - HOW: Checks `cmpi.w #2,RAM_MODE` at the top of .MPoly5Voice.",
";      - WHY: Previously .MPoly5Voice fired FM voices instead of pure PCM and left",
";        RAM_PCM_WAV unsynced at 1 octave too low.",
";  36. Preserve MIDI Note d1 Across SyncModeSlots in Harm & Dual Voice Triggers (v296):",
";      - WHAT: Saves/restores d1 around `jsr SyncModeSlots` in TriggerMidiHarmVoice",
";        and TriggerMidiDualVoice.",
";      - HOW: Pushes d1 onto the stack before SyncModeSlots and restores it before",
";        MidiNoteToPitch16 reads d1.",
";      - WHY: SyncModeSlots overwrote d1 with RAM_LIVE_OCT (4), locking all MIDI keys",
";        to C1 in HARM/DUAL/TRIPL/ARP modes; regular controller play is untouched.",
";  35. MIDI Octave Lock, Harm Bass Balance & DUAL+/TRPL+ Bloom Timer (v295):",
";      - WHAT: Locks MidiNoteToPitch16 to RAM_LIVE_OCT, sets Harm sub-bass to -192,",
";        and ticks DUAL+/TRPL+ stagger timers ($FF00BC / RAM_DP_T2) for held MIDI keys.",
";      - HOW: Updates MidiNoteToPitch16, TriggerMidiHarmVoice, and TickMidiArp.",
";      - WHY: Eliminates low octave rumbles in HARM/DUAL/TRIPL/ARP modes and enables",
";        staggered layer blooms in DUAL+ and TRPL+ over external MIDI.",
";  34. Joypad-Idle MIDI Voice & Arp Timer Guard (v294):",
";      - WHAT: Skips .DispatchArt when d4 == 0 and RAM_MIDI_LAST >= 0.",
";      - HOW: Checks RAM_MIDI_LAST before .DispatchJoyArt in UpdateLiveScaleSynth.",
";      - WHY: Stops idle Joypad release/timer code from choking MIDI voices or",
";        zeroing RAM_ARP_TIMER in [P+ARP], while keeping regular controller mode 100% identical.",
";  33. Spacious 40-Col Hybrid Settings Grid (Full v291 Text + 5 Paired Rows) (v293):",
";      - WHAT: Restores full-width v291 labels/values on Rows 0..16 & 27, pairs",
";        Rows 17..26 (17|18..25|26) in exact order, and clears title emblems.",
";      - HOW: Updates DrawSettingsOverlay & string tables; 0..27 indices unchanged.",
";      - WHY: Eliminates visual clutter while keeping all 28 items on screen.",
";  32. All-14-Mode Live MIDI Router, 4-Mode MIDI KEYS & 2-Column Settings (v292):",
";      - WHAT: Adds MIDI MODE (SYNTH 14 vs 5-VOICE POLY), MIDI KEYS (CHROMATIC,",
";        SCALE SNAP, WHITE-DEGREE, CHROM-DEGREE), PORT 2 MODE, and 40-col Settings.",
";      - HOW: Adds RAM_MIDI_LAST..RAM_MIDI_KEYS ($FF018A..$FF0190) and hooks",
";        `jsr TickMidiArp ; ADDED FOR MIDI (v292)` in StepSoundEngines.",
";      - WHY: Unlocks all 14 synth modes & 4 keyboard layouts on external MIDI.",
";  31. Concert Pitch (440/432/444/415 Hz) RAM_ROT_FNUM Cache Sync Fix (v291):",
";      - WHAT: Calls RebuildRotatedFNum when cycling concert Hz via Pad 2 Start",
";        (.DoTuneChg) or Album Jukebox (.JCycleTune).",
";      - HOW: Inserts `jsr RebuildRotatedFNum` after `andi.w #3,RAM_TUNING_IDX`.",
";      - WHY: WriteVoicePitch, WritePSGSemi, and SetPCMStepGlobal read cached",
";        RAM_ROT_FNUM ($FF0120); without rebuilding it, pitch stayed at 440 Hz.",
";  30. Free-Running RAM_DRIFT_TICK ($FF0150) Fix for Sustained Analog Drift (v280):",
";      - WHY: WaitVBlankAndPumpDAC executes clr.w RAM_VBL_CNT every frame, so RAM_VBL_CNT",
";        was always 1 during UpdateLiveScaleSynth and (RAM_VBL_CNT & 7) never hit 0.",
";      - HOW: Dedicated word RAM_DRIFT_TICK ($FF0150, keeping $FF0152 even) increments",
";        every frame in .VibDone when RAM_VOICE_DETUNE >= 5, triggering sustained pitch",
";        wander every 8 frames (~7.5 Hz) and advancing the RNG seed on every note.",
";  29. Continuous Time-Varying Drift on Sustained Notes (v279):",
";      - WHY: In v277-v278, ApplyVoiceDetune ran only at Key-On (WriteVoicePitch), so held",
";        notes stayed locked to their initial attack offset instead of slowly wandering.",
";      - HOW: At .VibDone in UpdateLiveScaleSynth, when RAM_VOICE_DETUNE >= 5 (SOFT/WARM/",
";        WILD/LUSH+DRIFT) and RAM_ACTIVE_MASK != 0, every 8 VBlank frames ((RAM_VBL_CNT & 7)",
";        == 0, ~7.5 Hz) active voices in RAM_SLIDE_CUR[0..4] refresh via WriteVoicePitch",
";        using (RAM_VBL_CNT >> 3) in ApplyVoiceDetune for smooth, organic analog wander.",
";  28. Scaled RNG Analog Drift Tiers (SOFT / WARM / WILD / LUSH+DRIFT) (v277):",
";      - WHY: Single -2..+2 F-Num drift (v276) is ultra-subtle (~3 cents). Offering 3 scaled",
";        RNG tiers (5=SOFT DRIFT -2..+2, 6=WARM DRIFT -4..+4, 7=WILD DRIFT -8..+8) plus",
";        8=LUSH+DRIFT at the wrap-around end makes analog VCO drift immediately audible",
";        across all patches and lets Left from 0=OFF wrap straight into 8=LUSH+DRIFT.",
";      - HOW: Scales the signed AnalogDriftRngTbl sample via asl.w (x1, x2, x4) with tight",
";        Ch0 Lead bounds (-1..+1 / -2..+2 / -3..+3) so melody stays anchored.",
";  27. Per-Note RNG Analog VCO Drift in VOICE DETUNE ($FF014E) (v276):",
";      - WHY: Static channel detunes (1..4) always beat at the exact same starting phase.",
";        Vintage analog polysynths (Prophet-5, OB-Xa, CS-80) exhibit slight per-voice thermal",
";        pitch drift on every note strike. Adding 5=ANALOG DRIFT and 6=LUSH+DRIFT avoids",
";        redundant SUBTLE+DRIFT clutter while giving organic living pitch movement.",
";      - HOW: ApplyVoiceDetune mixes RAM_VBL_CNT ($FF0084), current 11-bit F-Num (d3), and FM",
";        channel (d5) via shift-XOR to produce a stateless -2..+2 F-Num jitter (-1..+1 on Ch0)",
";        using 0 extra RAM bytes and 0 Z80 cycles.",
";  26. Opt-In Inter-Voice Chorus Detune ($FF014E) at Settings Row 20 (v275):",
";      - WHY: Even with AUTO VIBRATO, multi-voice chords/drones/poly notes share exact",
";        digital pitch dividers. Adding small symmetrical F-Number offsets across Ch1..Ch4",
";        creates warm analog-style chorus beating without extra FM channels or Z80 load.",
";      - HOW: RAM_VOICE_DETUNE ($FF014E, word, leaving $FF0150 even) selects 0=OFF (default,",
";        100% v274 parity), 1=SUBTLE, 2=LUSH, 3=WIDE, or 4=HONKY-TONK. ApplyVoiceDetune",
";        hooks YMNoteOn0 (Ch0..2) and YMNoteOn1 (Ch3..4) before $A4/$A0 writes, keeping",
";        Ch0 dead-in-tune (0) while spreading Ch1..Ch4 (+/-) and clamping 11-bit F-Num.",
";  25. Poly-Aware Ensemble vs. Uniform Vibrato Tuning (v274):",
";      - WHY: In Poly Mode, simultaneous notes allocate across FM channels Ch0..Ch4.",
";        Giving Ch1..Ch3 nonzero FMS pitch vibrato blurred Ensemble (1..4) into Uniform",
";        (5..8) when holding multi-note chords.",
";      - HOW: AutoVibChordTbl ($00,$10,$20,$30,$31) and AutoVibBassTbl ($00,$00,$10,$20,$30)",
";        use pure AMS amplitude shimmer (FMS=0) on Ch1..Ch4 for SUBTLE..DEEP so poly chords",
";        stay locked in tune while Ch0 sings with full pitch vibrato, whereas UNI modes",
";        (5..8) apply full FMS+AMS across every held voice.",
";  24. 9-Mode Role-Varied & Uniform AUTO VIBRATO ($FF014C) (v273):",
";      - Expands AUTO VIBRATO (0..8) with role-varied ensemble depths (1=SUBTLE,",
";        2=LUSH, 3=DEEP, 4=EXTREME: Lead Ch0 full, Harmony/Chords Ch1-3 gentler,",
";        Bass Ch4 pitch-solid) plus uniform modes (5=UNI SUBTLE..8=UNI EXTREME).",
";  23. Opt-In Hands-Free AUTO VIBRATO ($FF014C) at Settings Row 19 (v272):",
";      - WHY AUTO VIBRATO IS SEPARATE FROM LFO VIBRATO: LFO VIBRATO ($FF00EE) sets the",
";        fast whammy bar (Mode button) vibrato rate, whereas AUTO VIBRATO ($FF014C) adds",
";        continuous hands-free vibrato/shimmer (0=OFF/WHAMMY default, 1=SUBTLE, 2=LUSH,",
";        3=DEEP) without altering whammy press behavior or using extra FM/PSG voices.",
";      - Placed at Row 19 right before RESET ALL (20) & EXIT MENU (21) so Rows 0..18 stay",
";        at their exact v271 indices. RAM_AUTO_VIB ($FF014C) is word-sized so $FF014E",
";        remains even-aligned for future edits, and ApplyAutoVibB4 preserves $C0 stereo.",
        ";      Z80DriverBin is a cycle-counted ~37.6 kHz phase-accumulator loop. NEVER alter its",
        ";      instruction count. SetPCMStepGlobal derives Z80 phase steps directly from FNumTables,",
        ";      so YM2612 FM, SN76489 PSG, and Z80 [PCM] all track Rameau 1726 in lockstep.",
        ";",
        "; ROM ARCHITECTURE OVERVIEW (MODULAR SECTIONS FOR EASY HACKING & EXPANSION):",
        ";   SECTION 1 : Hardware I/O Equates & 68000 Work RAM Map ($FF0000-$FF0200)",
        ";   SECTION 2 : Vector Table, TMSS Init & Dual-Mode Input Loop",
        ";   SECTION 3 : 9-Voice Thunder Force IV-Style YM2612 + DAC + PSG Sequencer",
        ";   SECTION 4 : 12-Patch YM2612 4-Operator Stereo FM Instrument Bank (FMPatchBank)",
        ";   SECTION 5 : 8-Bit PCM Drum Sample Data (DACKickPCM, DACSnarePCM)",
        ";   SECTION 6 : VDP Graphics, Tiles, Palettes & Live 12-Tone Torus Visualizer",
        ";   SECTION 7 : 48-Scale Compendium Data (ScaleTable, ScaleColors)",
        ";   SECTION 8 : 35-Track Transcribed Album Data (AlbumTable, AlbumData)",
        "; ============================================================================",
        "",
        "; ----------------------------------------------------------------------------",
        "; SECTION 1: HARDWARE I/O EQUATES & WORK RAM MAP",
        "; --- USER-TUNABLE LIVE SYNTH CONSTANTS (EDIT HERE TO CUSTOMIZE TIMING) ---",
        "DUAL_PLUS_DELAY equ 6           ; [DUAL+] Layer 2 ([PNO]) stagger in 60Hz VBlank frames (6 = ~100ms bloom)",
        "ARP_SPEED_COUNT equ 8           ; Live arpeggiator speed presets (0..7, editable in ArpSpeedTable)",
        f"HAS_EXT_INST    equ {1 if (_wopn_lines := (None if wopn_bank == '__NONE__' else _load_optional_wopn_bank(wopn_bank))) else 0}           ; 1 if external FM bank compiled in, else 0",
        "; ArpSpeedTable (Section 6): 0:NRM=6, 1:FST=4, 2:SHD=3, 3:HYP=2, 4:60H=1, 5:XSL=18, 6:SLW=12, 7:MED=9",
        "",
        "; ----------------------------------------------------------------------------",
        "VDP_DATA        equ $C00000     ; VDP Data Port (16-bit)",
        "VDP_CTRL        equ $C00004     ; VDP Control / Status Port",
        "PSG_PORT        equ $C00011     ; SN76489 PSG Write Port (Ch0-2 Tone + Ch3 Noise)",
        "YM_A0           equ $A04000     ; YM2612 Bank 0 Address (Global + FM Ch 1, 2, 3)",
        "YM_D0           equ $A04001     ; YM2612 Bank 0 Data",
        "YM_A1           equ $A04002     ; YM2612 Bank 1 Address (FM Ch 4, 5, 6 / DAC)",
        "YM_D1           equ $A04003     ; YM2612 Bank 1 Data",
        "Z80_BUSREQ      equ $A11100     ; Z80 Bus Request ($0100 = request)",
        "Z80_RESET       equ $A11200     ; Z80 Reset ($0100 = release reset)",
        "IO_CTRL1        equ $A10009     ; Controller Port 1 Direction Control",
        "IO_DATA1        equ $A10003     ; Controller Port 1 Data",
        "IO_CTRL2        equ $A1000B     ; Controller Port 2 Direction Control",
        "IO_DATA2        equ $A10005     ; Controller Port 2 Data",
        "",
        "RAM_SCALE_IDX   equ $FF0000     ; word: Active scale index (0..47)",
        "RAM_MODE        equ $FF0002     ; word: 0=Guitar Scale, 1=Piano Scale, 2=Album Jukebox",
        "RAM_KEY_ROOT    equ $FF0004     ; word: Root transpose index (0..5 -> C,F#,Bb,Eb,D,A)",
        "RAM_PAL_IDX     equ $FF0006     ; word: CRAM palette index (0..3)",
        "RAM_PAD_CUR     equ $FF0008     ; word: Current frame joypad buttons",
        "RAM_PAD_OLD     equ $FF000A     ; word: Previous frame joypad buttons",
        "RAM_PAD_NEW     equ $FF000C     ; word: Newly pressed edge bits",
        "RAM_NOTE_CNT    equ $FF000E     ; word: Scale audition note count",
        "RAM_TRACK_IDX   equ $FF0010     ; word: Active album track (0..34)",
        "RAM_PLAYING     equ $FF0012     ; word: 1=Album Jukebox playing, 0=stopped",
        "RAM_SONG_STEP   equ $FF0014     ; word: Current 16th-note step (0..1023)",
        "RAM_TICK_CNT    equ $FF0016     ; word: VBlank countdown to next 16th-note step",
        "RAM_ACTIVE_MASK equ $FF0018     ; word: Live 12-bit pitch mask for torus lighting",
        "RAM_LEAD_PC     equ $FF001A     ; word: Live lead pitch class (0..11, or $FFFF)",
        "RAM_DAC_PTR     equ $FF001C     ; long: Active 8-bit PCM drum sample pointer (0=idle)",
        "RAM_DAC_REM     equ $FF0020     ; word: Remaining PCM bytes in active drum hit",
        "RAM_SLIDE_CUR   equ $FF0030     ; 5 words: current pitch << 4",
        "RAM_SLIDE_TGT   equ $FF003A     ; 5 words: target pitch << 4",
        "RAM_SLIDE_DET   equ $FF0044     ; 5 words: F-Num detune",
        "RAM_INST_IDX    equ $FF0050     ; word: Active Scale Audition FM patch (0..23)",
        "RAM_A_USED      equ $FF0052     ; word: 1 if A+Left/Right used while A held",
        "RAM_PAD1_6CUR   equ $FF0054     ; word: Pad 1 extra 6-btn (0=Z,1=Y,2=X,3=Mode)",
        "RAM_PAD1_6OLD   equ $FF0056     ; word: Pad 1 previous 6-btn",
        "RAM_PAD1_6NEW   equ $FF0058     ; word: Pad 1 newly pressed 6-btn",
        "RAM_PAD2_CUR    equ $FF005A     ; word: Pad 2 3-btn state",
        "RAM_PAD2_OLD    equ $FF005C     ; word: Pad 2 previous 3-btn",
        "RAM_PAD2_NEW    equ $FF005E     ; word: Pad 2 newly pressed 3-btn",
        "RAM_PAD2_6CUR   equ $FF0060     ; word: Pad 2 extra 6-btn (0=Z,1=Y,2=X,3=Mode)",
        "RAM_PAD2_6OLD   equ $FF0062     ; word: Pad 2 previous 6-btn",
        "RAM_PAD2_6NEW   equ $FF0064     ; word: Pad 2 newly pressed 6-btn",
        "RAM_LIVE_OCT    equ $FF0066     ; word: Live playable octave (1..7, default 4)",
        "RAM_ARP_IDX     equ $FF007A     ; word: Live [ARP] step index (0..2)",
        "RAM_ARP_TIMER   equ $FF007C     ; word: Live [ARP] VBlank countdown",
        "RAM_JAM_GROOVE  equ $FF007E     ; word: Live 808 drum groove (0=OFF,1=ROC,2=DOM,3=FNK)",
        "RAM_JAM_STEP    equ $FF0080     ; word: Live 808 drum 16th step (0..15)",
        "RAM_JAM_TIMER   equ $FF0082     ; word: Live 808 drum VBlank countdown",
        "RAM_VBL_CNT     equ $FF0084     ; word: Hardware Level-6 VBlank frame counter",
        "RAM_LIVE_BTN    equ $FF0068     ; word: Active held scale button (0..8, $FFFF=none)",
        "RAM_TUNING_IDX  equ $FF006A     ; word: Master concert tuning (0=440,1=432,2=444,3=415)",
        "RAM_ARTIC_MODE  equ $FF006C     ; word: Live articulation (0=POLY, 1=LEGA, 2=HARM)",
        "RAM_POLY_BTNS   equ $FF006E     ; 3 words ($6E,$70,$72): held btn per voice ($FFFF=free)",
        "RAM_POLY_PCS    equ $FF0074     ; 3 words ($74,$76,$78): active PC per voice ($FFFF=free)",
        "RAM_VIB_HELD    equ $FF0086     ; word: 1 while Pad 1 Mode whammy vibrato is held",
        "RAM_BEND_OFFSET equ $FF008A     ; word: Pitch-bend offset",
        "RAM_PB_IDX      equ $FF008C     ; word: Active Modulation Playbook recipe (0..15, $FFFF=off)",
        "RAM_PB_STAGE    equ $FF008E     ; word: Active stage within Playbook recipe (0..2)",
        "RAM_PB_BASE     equ $FF0090     ; word: Base anchor root (0..11) for Playbook transposition",
        "RAM_SH1_SUB     equ $FF0092     ; word: Master System PSG mode (0..10)",
        "RAM_DLY_MODE    equ $FF0094     ; word: Stereo Delay/Chorus (0=OFF,1=CHOR,2=SLAP,3=LONG)",
        "RAM_DLY_P1      equ $FF0096     ; word: Delay Tap 1 pitch << 4 (Ch4 Left)",
        "RAM_DLY_T1      equ $FF0098     ; word: Delay Tap 1 countdown",
        "RAM_DLY_P2      equ $FF009A     ; word: Delay Tap 2 pitch << 4 (Ch5 Right)",
        "RAM_DLY_T2      equ $FF009C     ; word: Delay Tap 2 countdown",
        "RAM_DLY_R1      equ $FF009E     ; word: Delay Tap 1 auto-release gate countdown",
        "RAM_DLY_R2      equ $FF00A0     ; word: Delay Tap 2 auto-release gate countdown",
        "RAM_DLY_C1      equ $FF00A2     ; word: Active Tap 1 channel ($02=Ch3 or $04=Ch4)",
        "RAM_SONG_PTR    equ $FF00A4     ; long: 32-bit ROM stream pointer for active track",
        "RAM_GTR_INST    equ $FF00A8     ; word: Saved [GTR] FM patch (0..31)",
        "RAM_PNO_INST    equ $FF00AA     ; word: Saved [PNO] FM patch (0..31)",
        "RAM_GTR_OCT     equ $FF00AC     ; word: Saved [GTR] octave (1..7)",
        "RAM_PNO_OCT     equ $FF00AE     ; word: Saved [PNO] octave (1..7)",
        "RAM_ARP_SPEED   equ $FF00C4     ; word: Active Arp speed preset (0..7 -> ArpSpeedTable)",
        "RAM_PCM_WAV     equ $FF00C6     ; word: Saved [PCM] wavetable preset (0..7 -> PCMWaveBank)",
        "RAM_PCM_OCT     equ $FF00C8     ; word: Saved [PCM] octave (1..7, default 4)",
        "RAM_PCM_ACTIVE  equ $FF00CA     ; word: 1 while live PCM wavetable voice is sounding, 0=silent",
        "RAM_PCM_POS     equ $FF00CC     ; long: 16.16 fixed-point phase accumulator (bits 23..16 = idx 0..255)",
        "RAM_PCM_STEP    equ $FF00D0     ; long: 16.16 phase step per 15.7kHz scanline (locked to FNumTables)",
        "RAM_DP_T2       equ $FF00D4     ; word: [TRPL+] Stage 3 ([PCM]) stagger bloom countdown in frames",
        "RAM_PCM_DLY_MODE equ $FF00D6    ; word: [PCM] Delay mode (0=OFF/pure PCM, 1=Matched FM echo, 2=Legacy INST 0..7)",
        "; WHY RAM_PCM_NOTE_PRIO DEFAULTS TO 0 (LAST-NOTE PRIORITY):",
        "; When moving across keys legato-style (pressing a new key before lifting the previous finger),",
        "; [GTR] & [PNO] advance to the new note. First-note priority would leave [PCM] stuck on the old note",
        "; causing harmonic clashes. Mode 0 tracks the newest key and falls back to the held key on release.",
        "RAM_PCM_NOTE_PRIO equ $FF00D8   ; word: [PCM] Note priority (0=Last-Note, 1=High-Note, 2=Low-Note, 3=First-Note)",
        "RAM_PCM_LAST_BTN equ $FF00DA    ; word: Most recently pressed scale button (0..8, $FFFF=none) for Last-Note prio",
        "; WHY RAM_PCM_TUNE_K ($FF00DC) IS A RUNTIME WORD VARIABLE:",
        "; The Z80 DAC wavetable engine runs a software phase-accumulator loop whose sample rate",
        "; depends on the console master clock (NTSC 3.579545 MHz vs. PAL 3.546894 MHz, 0.91% slower).",
        "; Storing K in Work RAM ($FF00DC) lets EntryPoint auto-calibrate for NTSC (K=206) vs. PAL (K=208)",
        "; via VDP status Bit 0, and lets future settings menus fine-tune [PCM] pitch without recompiling.",
        "RAM_PCM_TUNE_K   equ $FF00DC    ; word: Z80 DAC concert-pitch multiplier (NTSC=206, PAL=208 -> (FNum*K)>>8)",
        "; PAL (50Hz) HARDWARE DETECTION & 60HZ TEMPO LOCK VARIABLES:",
        "; On a PAL Mega Drive (50 VBlanks/sec), music timers would run 16.7% slow (5/6 speed).",
        "; Every 5th PAL frame (50/5 = 10 extra ticks/sec), MainLoop runs one extra music tick",
        "; so 50 PAL VBlanks produce 60 exact music ticks/sec without altering audio pitch.",
        "RAM_IS_PAL       equ $FF00DE    ; word: Hardware TV standard (0=NTSC 60Hz, 1=PAL 50Hz from VDP Bit 0)",
        "RAM_PAL_TEMPO_FIX equ $FF00E0   ; word: 1=Auto 60Hz tempo lock on PAL (default), 0=Raw 50Hz speed",
        "RAM_PAL_ACC      equ $FF00E2    ; word: PAL 0..4 frame accumulator (fires extra tick on 5th frame)",
        "; HARMONY INTERVAL SELECTOR (USED BY [HARM], [T+HRM], [TARPH], [ARPH]):",
        "RAM_HARM_INT     equ $FF00E4    ; word: Twin-lead harmony interval (0=3rd, 1=5th, 2=6th, 3=Oct, 4=2nd)",
        "; STATIC ROOT-NOTE HIGHLIGHT TARGET (MATCHES PDF --root-shade-target):",
        "; Controls whether static root 0 uses distinct CRAM color $0065 before any note is played:",
        ";   0 = BOTH  (highlight root 0 on both Torus & Strip)",
        ";   1 = STRIP (default: highlight root 0 on Strip only; Torus stays uniform until played live)",
        ";   2 = OFF   (uniform scale coloring on both Torus & Strip; $0065 lights only on live notes)",
        "RAM_ROOT_HILITE  equ $FF00E6    ; word: Root 0 highlight target (0=BOTH, 1=STRIP default, 2=OFF)",
        "; PLANE B SETTINGS OVERLAY STATE (TOGGLED BY PAD 1 MODE + START):",
        "RAM_MENU_OPEN    equ $FF00E8    ; word: 1 = Plane B Sonic-yellow settings overlay visible, 0 = closed",
        "RAM_MENU_ROW     equ $FF00EA    ; word: Active settings row cursor (0..16: HARM..NUT BAR..RESET..EXIT)",
        "; STEREO RING CHIME, YM2612 GLOBAL LFO VIBRATO SPEED & ARPEGGIATOR DIRECTION:",
        "RAM_RING_CHIME   equ $FF00EC    ; word: Stereo FM Ring Chime on menu open (0=OFF, 1=SONIC, 2=TAILS)",
        "RAM_LFO_SPEED    equ $FF00EE    ; word: YM2612 hardware LFO vibrato rate index (0..4, default 2=NORM)",
        "RAM_ARP_DIR      equ $FF00F0    ; word: Arpeggiator pattern direction (0=UP, 1=DOWN, 2=UP-DOWN)",
        "RAM_ARP_PING     equ $FF00F2    ; word: Internal pendulum direction flag for UP-DOWN arp (0=up, 1=down)",
        "; OBERHEIM OB-XA VOICE-CARD STEREO PANNING MODE ($FF00F4 & $FF00F6):",
        ";   0 = NORMAL     (standard centered YM2612 stereo $C0 across voices)",
        ";   1 = OB-XA WIDE (voice-card spread: Ch1 Left $80, Ch2 Right $40, Ch3 Center $C0)",
        ";   2 = PING-PONG  (alternates each note attack between Hard Left $80 and Hard Right $40)",
        ";   3 = PIANO 5-V  (pitch-tracked L/C/R spread across 5 voices: <C3 L, C3..B4 C, >=C5 R)",
        ";   4 = PIANO 88(1-V) (88-key graduated L->R via Ch0 L + Ch1 R; falls back to P5V in multi)",
        "RAM_STEREO_MODE  equ $FF00F4    ; word: Voice stereo spread (0=NORM, 1=OB-XA, 2=PING-PONG, 3=P5V, 4=P88)",
        "RAM_PAN_FLIP     equ $FF00F6    ; word: Alternating L/R flip flag for Mode 2 PING-PONG",
        "; TEMPERAMENT SYSTEM ($FF00F8 — DECOUPLED FROM CONCERT PITCH 440/432/444/415 HZ):",
        ";   0 = EQUAL 12-TET  (Standard 100-cent equal semitone steps across all 4 concert pitches)",
        ";   1 = RAMEAU 1726   (French Baroque circular/unequal temperament from rameau-french.scl,",
        ";                      or custom 12-note .scl loaded at build time via --scl-file)",
        "RAM_TEMPERAMENT  equ $FF00F8    ; word: Active tuning temperament (0=EQUAL 12-TET, 1=RAMEAU 1726)",
        "; TONIC-CENTER KEY-COLOR ROTATION ($FF00FA & $FF0120..$FF0139):",
        ";   0 = FIXED C     (Historical Baroque key color: pure 5/4 thirds anchored on C/G/D)",
        ";   1 = FOLLOW ROOT (Rotates active temperament so pure 5/4 third tracks RAM_KEY_ROOT 0..11)",
        ";   RAM_ROT_FNUM ($FF0120, 13 words = 26B) caches the rotated FNum row while locking A4.",
        "RAM_TEMP_ROT     equ $FF00FA    ; word: Temperament key anchor (0=FIXED C, 1=FOLLOW ROOT)",
        "; MENU BUTTON-A ACTION SELECTOR ($FF00FC — CONFIGURABLE WITHOUT REWRITING ASM):",
        ";   0 = SLOT CYCLE (Default: Pad 1 A cycles [GTR]->[PNO]->[PCM] live while menu is open)",
        ";   1 = DISABLED   (Legacy v159 behavior: Pad 1 A is ignored while menu is open)",
        "RAM_MENU_A_ACT   equ $FF00FC    ; word: Menu Button-A behavior (0=SLOT CYCLE, 1=DISABLED)",
        "; VISUAL PRESENTATION MODE ($FF00FE — BOOK SPRITES VS. CLASSIC PLANE A BLOCKS):",
        ";   0 = BOOK LARGE   (Default: 134x134px unclipped circular torus + 160x32px 16-cell strip)",
        ";   1 = BOOK MEDIUM  (Exact v179 116x116px circular torus + 160x32px 16-cell strip)",
        ";   2 = BOOK SMALL   (Compact 92x92px circular torus + 128x24px 16-cell strip)",
        ";   3 = CLASSIC BLKS (Legacy v167 Plane A 2x2 torus & 1x3 bar strip with sprites hidden)",
        "RAM_VIS_STYLE    equ $FF00FE    ; word: Visual mode (0=BOOK LARGE, 1=BOOK MEDIUM, 2=BOOK SMALL, 3=CLASSIC BLKS)",
        "RAM_ROT_FNUM     equ $FF0120    ; 13 words (26B): Cached tonic-rotated FNum table (C..C')",
        "; GUITAR NUT BAR ($FF0140 style: 0=NONE, 1=SIDES ONLY, 2=ACROSS ONLY, 3=SIDES+ACROSS; $FF0142 color=$0AAA grey):",
        "; Automatically hidden in [PNO] (RAM_MODE=1), [ALB] (RAM_MODE=3), and CLASSIC BLKS (RAM_VIS_STYLE=3).",
        "RAM_NUT_STYLE    equ $FF0140    ; word: Guitar nut bar style (0=NONE, 1=SIDES, 2=ACROSS, 3=SIDES+ACROSS)",
        "RAM_NUT_COLOR    equ $FF0142    ; word: 12-bit CRAM 0BGR color for Guitar nut bar (default $0AAA grey)",
        "RAM_P1_ABC_NOTES equ $FF0144    ; word: 0=CONTROL (v246), 1=3 NOTES (-3,-2,-1 below Pad 1 X)",
        "RAM_EXT_INST_ON  equ $FF0146    ; word: 0=OFF (CC0 0..35), 1=ON (expose INST 128..255)",
        "; WHY RAM_OP_WARP ($FF0148) IS SEPARATE FROM RAM_EXT_INST_ON ($FF0146):",
        "; Keeping warp in its own RAM word reserves $FF0146 bits for future external bank types",
        "; (.opm, .tfi, .dmp, .vgi) while allowing per-slot Op2<->Op3 swapping across all patches:",
        "RAM_GTR_WARP     equ $FF0148    ; word: [GTR] warp (0=OFF, 1=MYST, 2=ALIEN, 3=DRIFT)",
        "RAM_PNO_WARP     equ $FF014A    ; word: [PNO] warp (0=OFF, 1=MYST, 2=ALIEN, 3=DRIFT)",
        "RAM_AUTO_VIB     equ $FF014C    ; word: Auto vibrato (0=OFF, 1..4=SUBTLE..EXTREME, 5..8=UNI)",
"RAM_VOICE_DETUNE equ $FF014E    ; word: Voice detune (0=OFF, 1..4=static, 5..7=DRIFT, 8=LUSH+DRIFT)",
"RAM_DRIFT_TICK   equ $FF0150    ; word: Free-running frame counter for analog VCO drift RNG",
        "RAM_SCALE_ORDER  equ $FF0152    ; word: Scale cycle order (0=BURIED MID, 1=CORE 48, 2=BOOK END, 3=RANDOM 60)",
        "RAM_RND_SEED     equ $FF0154    ; word: LCG seed for SCALE ORDER = 3 (RANDOM 60), stepped only on L/R",
        "; --- STANDALONE MIDI-v290 WORK RAM ($FF0156..$FF0183) ---               ; [MIDI-v290]",
        "RAM_PORT2_MODE   equ $FF0156    ; word: 0=AUTO, 1=PAD ONLY, 2=MIDI LOCKED  ; [MIDI-v290]",
        "RAM_PORT2_MIDI   equ $FF0158    ; word: 0=Pad 2 active, 1=Port 2 MIDI on   ; [MIDI-v290]",
        "RAM_MIDI_HANDSHK equ $FF015A    ; word: 3-frame alternating pulse count  ; [MIDI-v290]",
        "RAM_MIDI_STATUS  equ $FF015C    ; word: Running MIDI status ($80..$EF)   ; [MIDI-v290]",
        "RAM_MIDI_D1      equ $FF015E    ; word: MIDI Data Byte 1 ($FFFF=empty)   ; [MIDI-v290]",
        "RAM_MIDI_HEAD    equ $FF0160    ; word: ALSA FIFO write index (0..15)    ; [MIDI-v290]",
        "RAM_MIDI_TAIL    equ $FF0162    ; word: ALSA FIFO read index (0..15)     ; [MIDI-v290]",
        "RAM_MIDI_FIFO    equ $FF0164    ; 16B ($FF0164..$FF0173): MIDI byte queue; [MIDI-v290]",
        "RAM_MIDI_NOTES   equ $FF0174    ; 5 words ($74..$7D): MIDI note Ch0..4   ; [MIDI-v290]",
        "RAM_MIDI_AGES    equ $FF017E    ; 5 words ($7E..$87): Voice age Ch0..4   ; [MIDI-v290]",
        "RAM_MIDI_TICK    equ $FF0188    ; word: Monotonic note counter           ; [MIDI-v290]",
        "RAM_MIDI_LAST    equ $FF018A    ; word: Most recent MIDI note ($FFFF=off); ADDED FOR MIDI (v292)",
        "RAM_MIDI_STEP    equ $FF018C    ; word: Active MIDI arpeggiator step idx ; ADDED FOR MIDI (v292)",
        "RAM_MIDI_MODE    equ $FF018E    ; word: 0=SYNTH (14), 1=5-VOICE POLY     ; ADDED FOR MIDI (v292)",
        "RAM_MIDI_KEYS    equ $FF0190    ; word: 0=CHROM,1=SNAP,2=WHT-DEG,3=CHR   ; ADDED FOR MIDI (v292)",
        "RAM_MENU_PAGE    equ $FF0192    ; word: Active settings page (0=Page 1, 1=Page 2, 2=Page 3)",
        "RAM_MIDI_SUSTAIN equ $FF0194    ; word: CC 64 Sustain state (0=OFF, 1=HOLD active) ; [MIDI-v302]",
        "RAM_MIDI_HELD    equ $FF0196    ; word: 5-bit mask of physically held MIDI slots   ; [MIDI-v302]",
        "RAM_MIDI_CHAN    equ $FF0198    ; word: MIDI channel filter (0=OMNI, 1..16=CH 1..16) ; [MIDI-v308]",
        "RAM_NUT_PRESET   equ $FF019A    ; word: Guitar nut color preset index (0..6)         ; [UI-v309]",
        "RAM_MIDI_SUSTMR  equ $FF019C    ; 5 words ($9C..$A5): Per-slot sustain release timers; [MIDI-v312]",
        "RAM_JOY_ACTIVE   equ $FF01A6    ; word: 1 while Joypad note buttons d4 != 0 are held ; [MIDI-v315]",
        "RAM_LATCH_CAP    equ $FF01A8    ; word: 1=12s (720f) 1-CHORD LATCH cap, 0=infinite   ; [MIDI-v316]",
        "RAM_SUS_HUD_VIS  equ $FF01AA    ; word: SUS HUD badge (0=OFF, 1=AUTO-MIDI, 2=ALWAYS) ; [UI-v320]",
        "RAM_JAM_HOLD    equ $FF0088     ; word: VBlank hold counter for Pad 2 Mode direct off",
        "RAM_ARP_PHASE   equ $FF004E     ; word: PSG Ch2 3-voice arpeggiator phase",
        "RAM_NOTE_BUF    equ $FF0100     ; 32-byte buffer for Scale audition notes",
        "",
        "; ----------------------------------------------------------------------------",
        "; SECTION 2: VECTOR TABLE, TMSS BOOT INIT & DUAL-MODE MAIN LOOP",
        "; ----------------------------------------------------------------------------",
        "    org $000000",
        "    dc.l $00FFFE00,EntryPoint,IntReturn,IntReturn,IntReturn,IntReturn,IntReturn,IntReturn",
        "    dcb.l 16,IntReturn",
        "    dc.l IntReturn,IntReturn,IntReturn,IntReturn,VBlankInt,IntReturn,VBlankInt,IntReturn",
        "    dcb.l 32,IntReturn",
        "    org $000100",
        "    dc.b 'SEGA MEGA DRIVE '                 ; 16 bytes ($100-$10F)",
        "    dc.b '(C)CC0  2026.DEC'                 ; 16 bytes ($110-$11F)",
        "    dc.b '12-TONE TORUS & M68K FREE THE SOFTWARE ALBUM    ' ; 48 bytes ($120-$14F)",
        "    dc.b '12-TONE TORUS & M68K FREE THE SOFTWARE ALBUM    ' ; 48 bytes ($150-$17F)",
        "    dc.b 'GM CC0-12TORUS-40'                ; 17 bytes ($180-$190)",
        "    dc.w $0000                            ;  2 bytes ($191-$192)",
        "    dc.b 'J               '                 ; 16 bytes ($193-$1A2)",
        "    dc.l $00000000," + rom_hdr_end + ",$00FF0000,$00FFFFFF ; 16 bytes ($1A3-$1B2)",
        "    dc.b '                     '            ; 21 bytes ($1B3-$1C7)",
        "    dc.b 'DEDICATED TO MIRCEA KITSUNE & MJ  *  CC0' ; 40 bytes ($1C8-$1EF)",
        "    dc.b 'JUE             '                 ; 16 bytes ($1F0-$1FF)",
        "    org $000200",
        "IntReturn:",
        "    rte",
        "VBlankInt:",
        "    addq.w  #1,RAM_VBL_CNT",
        "    rte",
        "",
        "EntryPoint:",
        "    move.w  #$2700,sr",
        "    move.l  $A10008,d0",
        "    or.w    $A1000C,d0",
        "    bne.w   .SkipTMSS",
        "    move.b  $A10001,d0",
        "    andi.b  #$0F,d0",
        "    beq.w   .SkipTMSS",
        "    move.l  #'SEGA',$A14000",
        ".SkipTMSS:",
        "    move.w  #$0100,Z80_BUSREQ",
        "    move.w  #$0100,Z80_RESET",
        ".WaitZ80:",
        "    btst    #0,Z80_BUSREQ",
        "    bne.w   .WaitZ80",
        "    move.b  #$40,IO_CTRL1",
        "    move.b  #$40,IO_DATA1",
        "    move.b  #$40,IO_CTRL2",
        "    move.b  #$40,IO_DATA2",
        "    lea     $FF0000,a0",
        "    move.w  #$01FF,d0",
        ".ClrRAM:",
        "    clr.l   (a0)+",
        "    dbf     d0,.ClrRAM",
        "    move.w  #$FFFF,RAM_LEAD_PC",
        "    move.w  #$FFFF,RAM_PB_IDX",
        "    move.w  #$FFFF,RAM_LIVE_BTN",
        "    move.l  #$FFFFFFFF,RAM_POLY_BTNS",
        "    move.w  #$FFFF,RAM_POLY_BTNS+4",
        "    move.l  #$FFFFFFFF,RAM_POLY_PCS",
        "    move.w  #$FFFF,RAM_POLY_PCS+4",
        "    move.w  #$FFFF,RAM_LIVE_BTN",
        "    move.w  #4,RAM_LIVE_OCT",
        "    move.w  #1,RAM_PNO_INST",
        "    move.w  #4,RAM_GTR_OCT",
        "    move.w  #4,RAM_PNO_OCT",
        "    move.w  #4,RAM_PCM_OCT       ; Default [PCM] slot octave = 4 (exact unison with [GTR]/[PNO] OCT:4)",
        "    move.w  #0,RAM_PCM_DLY_MODE  ; [PCM] Delay behavior: 0=OFF (pure PCM), 1=Matched FM echo, 2=Legacy raw INST 0..7",
        "    move.w  #0,RAM_PCM_NOTE_PRIO ; [PCM] Note priority: 0=Last-Note (newest wins), 1=High, 2=Low, 3=First-Note",
        "    move.w  #$FFFF,RAM_PCM_LAST_BTN",
        "    ; Auto-calibrate Z80 [PCM] unison multiplier for NTSC (60Hz) vs. PAL (50Hz) hardware:",
        "    ; VDP Status Register ($C00004) Bit 0 is 0 on NTSC (3.579545 MHz Z80) and 1 on PAL (3.546894 MHz).",
        "    clr.w   RAM_IS_PAL            ; Default assume NTSC (60Hz)",
        "    move.w  #1,RAM_PAL_TEMPO_FIX  ; Enable automatic 50Hz -> 60Hz tempo lock on PAL consoles",
        "    clr.w   RAM_PAL_ACC           ; Reset 0..4 PAL frame-skip accumulator",
        "    clr.w   RAM_HARM_INT          ; Default harmony interval = 0 (Diatonic 3rd, +2 scale degrees)",
        "    move.w  #1,RAM_ROOT_HILITE    ; Default root highlight = 1 (STRIP only, matching PDF default)",
        "    move.w  #3,RAM_NUT_STYLE      ; Default nut bar style = 3 (SIDES + ACROSS across Large/Med/Small)",
        "    move.w  #$0AAA,RAM_NUT_COLOR  ; Default nut bar color = $0AAA (medium-light neutral grey in CRAM Pal 0 Col 8)",
        "    clr.w   RAM_P1_ABC_NOTES    ; Default P1 A/B/C = 0 (CONTROL)",
        "    clr.w   RAM_EXT_INST_ON     ; Default EXT INST = 0 (OFF, CC0 0..35 only)",
        "    clr.w   RAM_GTR_WARP        ; Default GTR WARP = 0 (OFF / NORMAL)",
        "    clr.w   RAM_PNO_WARP        ; Default PNO WARP = 0 (OFF / NORMAL)",
        "    clr.w   RAM_AUTO_VIB        ; Default AUTO VIBRATO = 0 (OFF / WHAMMY)",
        "    clr.w   RAM_VOICE_DETUNE    ; Default VOICE DETUNE = 0 (OFF)",
        "    clr.w   RAM_SCALE_ORDER     ; Default SCALE ORDER = 0 (BURIED MID)",
        "    move.w  #$5A3C,RAM_RND_SEED ; Non-zero LCG seed for SCALE ORDER = 3 (RANDOM 60)",
        "    move.w  #$FFFF,RAM_MIDI_D1  ; Empty MIDI data byte 1 sentinel        ; [MIDI-v290]",
        "    move.w  #$FFFF,RAM_MIDI_LAST; Empty MIDI last-note sentinel          ; ADDED FOR MIDI (v292)",
        "    clr.w   RAM_MIDI_MODE       ; Default MIDI MODE = 0 (SYNTH 14)       ; ADDED FOR MIDI (v292)",
        "    clr.w   RAM_MIDI_KEYS       ; Default MIDI KEYS = 0 (CHROMATIC)      ; ADDED FOR MIDI (v292)",
        "    move.l  #$FFFFFFFF,RAM_MIDI_NOTES   ; Mark MIDI Ch0..1 free          ; [MIDI-v290]",
        "    move.l  #$FFFFFFFF,RAM_MIDI_NOTES+4 ; Mark MIDI Ch2..3 free          ; [MIDI-v290]",
        "    move.w  #$FFFF,RAM_MIDI_NOTES+8     ; Mark MIDI Ch4 free             ; [MIDI-v290]",
        "    move.w  #1,RAM_LATCH_CAP      ; Default 1-CHORD LATCH auto-fade cap = 1 (12.0s / 720f)",
        "    move.w  #1,RAM_SUS_HUD_VIS    ; Default SUS HUD visibility = 1 (AUTO-MIDI only)",
        "    move.w  #2,RAM_LFO_SPEED      ; Default YM2612 LFO vibrato speed = 2 (NORM 5.56Hz, reg $22=$0B)",
        "    move.w  #206,RAM_PCM_TUNE_K   ; NTSC (60Hz) Lingot-verified C4=262.0Hz unison multiplier (206/256)",
        "    move.w  VDP_CTRL,d0           ; Read 16-bit VDP status word ($C00004)",
        "    btst    #0,d0                 ; Test Bit 0: 0 = NTSC (60Hz), 1 = PAL (50Hz)",
        "    beq.w   .NtscClockOK",
        "    move.w  #1,RAM_IS_PAL         ; Flag PAL 50Hz hardware for MainLoop 5-into-6 tempo pacing",
        "    move.w  #208,RAM_PCM_TUNE_K   ; PAL (50Hz) Z80 clock is 0.91% slower (206 * 1.0092 = 208)",
        ".NtscClockOK:",
        "    move.l  #$FFFFFFFF,RAM_SLIDE_CUR",
        "    move.l  #$FFFFFFFF,RAM_SLIDE_CUR+4",
        "    move.w  #$FFFF,RAM_SLIDE_CUR+8",
        "    move.l  #$FFFFFFFF,RAM_POLY_BTNS",
        "    move.w  #$FFFF,RAM_POLY_BTNS+4",
        "    move.l  #$FFFFFFFF,RAM_POLY_PCS",
        "    move.w  #$FFFF,RAM_POLY_PCS+4",
        "    jsr     InitVDP",
        "    jsr     InitZ80Driver       ; Load & start uninterrupted Z80 22kHz DAC mixer in $A00000",
        "    jsr     InitYM2612",
        "    jsr     SilencePSG",
        "    jsr     LoadTiles",
        "    jsr     RebuildRotatedFNum  ; Populate RAM_ROT_FNUM ($FF0120) cache at boot",
        "    jsr     ApplyPalette",
        "    jsr     DrawScreen          ; 32-bit jsr (crosses >32KB PCMWaveBank boundary)",
        "    clr.w   RAM_VBL_CNT",
        "    move.w  #$2000,sr",
        "",
        "MainLoop:",
        "    jsr     WaitVBlankAndPumpDAC",
        "    jsr     ReadJoypad",
        "    jsr     StepSoundEngines      ; Advance sequencer, slides, 808 drums, delay & live synth (1x)",
        "    ; PAL (50Hz) 60Hz Tempo Lock: every 5th PAL frame, run StepSoundEngines once more (50 + 10 = 60 ticks/sec)",
        "    tst.w   RAM_IS_PAL",
        "    beq.w   .NoPalExtraTick",
        "    tst.w   RAM_PAL_TEMPO_FIX",
        "    beq.w   .NoPalExtraTick",
        "    addq.w  #1,RAM_PAL_ACC",
        "    cmpi.w  #5,RAM_PAL_ACC",
        "    blt.w   .NoPalExtraTick",
        "    clr.w   RAM_PAL_ACC",
        "    clr.w   RAM_PAD_NEW           ; Clear button edge bits so extra tick advances timers only, never UI buttons",
        "    clr.w   RAM_PAD1_6NEW",
        "    clr.w   RAM_PAD2_NEW",
        "    clr.w   RAM_PAD2_6NEW",
        "    jsr     StepSoundEngines",
        ".NoPalExtraTick:",
        "    btst    #3,RAM_PAD1_6CUR+1",
        "    beq.w   .ChkMenuActive",
        "    btst    #7,RAM_PAD_CUR+1",
        "    beq.w   .ChkMenuActive",
        "    move.w  RAM_PAD_NEW,d0",
        "    andi.w  #$0080,d0",
        "    move.w  RAM_PAD1_6NEW,d1",
        "    andi.w  #$0008,d1",
        "    or.w    d1,d0",
        "    beq.w   .ChkMenuActive",
        ".DoMenuToggle:",
        "    eori.w  #1,RAM_MENU_OPEN",
        "    beq.w   .DoMenuClose",
        "    jsr     PlayRingChimeIfOn",
        "    jsr     DrawSettingsOverlay",
        "    bra.w   MainLoop",
        ".DoMenuClose:",
        "    jsr     ClearPlaneB",
        "    bra.w   MainLoop",
        ".ChkMenuActive:",
        "    tst.w   RAM_MENU_OPEN",
        "    beq.w   .MenuNotOpen",
        "    jsr     HandleSettingsInput",
        "    bra.w   MainLoop",
        ".MenuNotOpen:",
        "    cmpi.w  #3,RAM_MODE        ; RAM_MODE 3 = [ALB] Jukebox (0=GTR, 1=PNO, 2=PCM)",
        "    beq.w   .DoJukeChk",
        "    move.w  RAM_PAD_NEW,d2",
        "    bra.w   .ScaleInputStart",
        ".DoJukeChk:",
        "    move.w  RAM_PAD_NEW,d2",
        "    beq.w   MainLoop",
        "    bra.w   .JukeboxInput",
        ".ScaleInputStart:",
        "",
        "    ; When P1 A/B/C = 3 NOTES (-3), skip Pad 1 A actions while keeping Pad 1 D-Pad active.",
        "    tst.w   RAM_P1_ABC_NOTES",
        "    bne.w   .NoACombo",
        "    ; --- SCALE INPUT: Tap A = Mode, Hold A+L/R = 24 FM Patches ---",
        "    btst    #6,d2",
        "    beq.w   .ChkARel",
        "    clr.w   RAM_A_USED",
        ".ChkARel:",
        "    btst    #6,RAM_PAD_OLD+1",
        "    beq.w   .ChkAHold",
        "    btst    #6,RAM_PAD_CUR+1",
        "    bne.w   .ChkAHold",
        "    tst.w   RAM_A_USED",
        "    bne.w   MainLoop",
        "    tst.w   RAM_PB_IDX",
        "    bmi.w   .NormModeStep",
        "    move.w  #$FFFF,RAM_PB_IDX",
        "    bra.w   .SRedraw",
        ".NormModeStep:",
        "    ; Save active slot instrument/wave & octave before stepping [GTR]->[PNO]->[PCM]->[ALB]",
        "    move.w  RAM_INST_IDX,d0",
        "    move.w  RAM_LIVE_OCT,d1",
        "    tst.w   RAM_MODE",
        "    bne.w   .ChkSavePno",
        "    move.w  d0,RAM_GTR_INST",
        "    move.w  d1,RAM_GTR_OCT",
        "    bra.w   .DoModeInc",
        ".ChkSavePno:",
        "    cmpi.w  #1,RAM_MODE",
        "    bne.w   .SavePcmSlot",
        "    move.w  d0,RAM_PNO_INST",
        "    move.w  d1,RAM_PNO_OCT",
        "    bra.w   .DoModeInc",
        ".SavePcmSlot:",
        "    move.w  d0,RAM_PCM_WAV",
        "    move.w  d1,RAM_PCM_OCT",
        ".DoModeInc:",
        "    jsr     ResetLiveVoicesOnSlotSwitch ; 32-bit jsr (crosses >32KB PCMWaveBank boundary)",
        "    clr.w   RAM_DP_T2",
        "    addq.w  #1,RAM_MODE",
        "    cmpi.w  #3,RAM_MODE",
        "    blt.w   .SyncInst",
        "    moveq   #ALBUM_COUNT,d0",
        "    bne.w   .EnterAlb",
        "    clr.w   RAM_MODE             ; Wrap [PCM] -> [GTR] when --no-album is active",
        ".SyncInst:",
        "    tst.w   RAM_MODE",
        "    bne.w   .ChkLoadPno",
        "    move.w  RAM_GTR_INST,RAM_INST_IDX",
        "    move.w  RAM_GTR_OCT,RAM_LIVE_OCT",
        "    bra.w   .SRedraw",
        ".ChkLoadPno:",
        "    cmpi.w  #1,RAM_MODE",
        "    bne.w   .LoadPcmSlot",
        "    move.w  RAM_PNO_INST,RAM_INST_IDX",
        "    move.w  RAM_PNO_OCT,RAM_LIVE_OCT",
        "    bra.w   .SRedraw",
        ".LoadPcmSlot:",
        "    move.w  RAM_PCM_WAV,RAM_INST_IDX",
        "    move.w  RAM_PCM_OCT,RAM_LIVE_OCT",
        "    bra.w   .SRedraw",
        ".EnterAlb:",
        "    jsr     LoadTrackMeta",
        "    bra.w   .SRedraw",
        ".ChkAHold:",
        "    ; Hold Pad 1 A + Left/Right: cycles INST 00..31 in [GTR]/[PNO] or WAV 00..07 in [PCM]",
        "    btst    #6,RAM_PAD_CUR+1",
        "    beq.w   .NoACombo",
        "    btst    #2,d2",
        "    beq.w   .AChkR",
        "    move.w  #1,RAM_A_USED",
        "    subq.w  #1,RAM_INST_IDX",
        "    cmpi.w  #2,RAM_MODE",
        "    beq.w   .AChkLPcm",
        "    cmpi.w  #127,RAM_INST_IDX    ; Stepping down from 128 returns to CC0 patch 39",
        "    bne.w   .AChkLNeg",
        "    move.w  #39,RAM_INST_IDX",
        "    bra.w   .SRedraw",
        ".AChkLNeg:",
        "    tst.w   RAM_INST_IDX",
        "    bpl.w   .SRedraw",
        "    move.w  #39,RAM_INST_IDX",
        "    tst.w   RAM_EXT_INST_ON",
        "    beq.w   .SRedraw",
        "    move.w  #255,RAM_INST_IDX    ; Wrap 0 -> 255 when EXT INST is ON",
        "    bra.w   .SRedraw",
        ".AChkLPcm:",
        "    tst.w   RAM_INST_IDX",
        "    bpl.w   .SRedraw",
        "    move.w  #7,RAM_INST_IDX      ; 8 built-in CC0 PCM wavetables (0..7)",
        "    bra.w   .SRedraw",
        ".AChkR:",
        "    btst    #3,d2",
        "    beq.w   .AChkB",
        "    move.w  #1,RAM_A_USED",
        "    addq.w  #1,RAM_INST_IDX",
        "    cmpi.w  #2,RAM_MODE",
        "    beq.w   .AChkRPcm",
        "    cmpi.w  #40,RAM_INST_IDX     ; Stepping past 39 jumps to 128 if EXT INST is ON",
        "    bne.w   .AChkR256",
        "    tst.w   RAM_EXT_INST_ON",
        "    beq.w   .AChkR0",
        "    move.w  #128,RAM_INST_IDX",
        "    bra.w   .SRedraw",
        ".AChkR256:",
        "    cmpi.w  #256,RAM_INST_IDX",
        "    blt.w   .SRedraw",
        ".AChkR0:",
        "    clr.w   RAM_INST_IDX",
        "    bra.w   .SRedraw",
        ".AChkRPcm:",
        "    cmpi.w  #8,RAM_INST_IDX      ; Wrap at 8 in [PCM] mode",
        "    blt.w   .SRedraw",
        "    clr.w   RAM_INST_IDX",
        "    bra.w   .SRedraw",
        ".AChkB:",
        "    btst    #4,d2",
        "    bne.w   .DoABKey",
        "    btst    #6,d2",
        "    beq.w   MainLoop",
        "    btst    #4,RAM_PAD_CUR+1",
        "    beq.w   MainLoop",
        ".DoABKey:",
        "    move.w  #1,RAM_A_USED",
        "    jsr     AdvanceRootKey12",
        "    bra.w   .SRedraw",
        ".NoACombo:",
        "    tst.w   RAM_PB_IDX",
        "    bpl.w   .PlaybookInput",
        # WHY & HOW Left/Right D-Pad uses StepScaleByOrder (v281):
        # - Why: Linear 0..59 wrapping puts Chromatic Scale (59) immediately behind Harmonic Minor (0).
        # - How: Pass d3 = -1 (Left) or +1 (Right) to StepScaleByOrder.
        "    btst    #2,d2",
        "    beq.w   .SNoLeft",
        "    moveq   #-1,d3",
        "    jsr     StepScaleByOrder",
        "    bra.w   .SRedraw",
        ".SNoLeft:",
        "    btst    #3,d2",
        "    beq.w   .SNoRight",
        "    moveq   #1,d3",
        "    jsr     StepScaleByOrder",
        "    bra.w   .SRedraw",
        ".SNoRight:",
        # WHY & HOW Scale-Mode Up/Down uses JumpScaleUpDown7 (v284):
        # - Why: Keeps Up/Down aligned with RAM_SCALE_ORDER (BURIED MID, CORE 48, BOOK END, RANDOM 60).
        # - How: Pass d3 = -1 (Up) or +1 (Down) to JumpScaleUpDown7.
        "    tst.w   RAM_VIB_HELD",
        "    bne.w   .SNoDown",
        "    btst    #0,d2",
        "    beq.w   .SNoUp",
        "    moveq   #-1,d3",
        "    jsr     JumpScaleUpDown7",
        "    bra.w   .SRedraw",
        ".SNoUp:",
        "    btst    #1,d2",
        "    beq.w   .SNoDown",
        "    moveq   #1,d3",
        "    jsr     JumpScaleUpDown7",
        "    bra.w   .SRedraw",
        ".PlaybookInput:",
        "    move.w  RAM_PB_IDX,d0",
        "    mulu.w  #168,d0",
        "    lea     PlaybookTable,a0",
        "    adda.w  d0,a0",
        "    clr.w   d3",
        "    move.b  30(a0),d3",
        "    btst    #2,d2",
        "    beq.w   .PBNoLeft",
        "    subq.w  #1,RAM_PB_STAGE",
        "    bpl.w   .PBApply",
        "    subq.w  #1,d3",
        "    move.w  d3,RAM_PB_STAGE",
        "    bra.w   .PBApply",
        ".PBNoLeft:",
        "    btst    #3,d2",
        "    beq.w   .PBNoRight",
        "    addq.w  #1,RAM_PB_STAGE",
        "    move.w  RAM_PB_STAGE,d0",
        "    cmp.w   d3,d0",
        "    blt.w   .PBApply",
        "    clr.w   RAM_PB_STAGE",
        "    bra.w   .PBApply",
        ".PBNoRight:",
        # WHY & HOW Playbook/Mode-Chain Up/Down uses StepPlaybookByOrder (v284):
        # - Why: Keeps TR 69..80 buried after TR 49 Pelog in BURIED (MID), skips Part 8 PB/TR in
        #        CORE 48, walks 0..79 in BOOK (END), and does 50/50 random jump in RANDOM (60).
        # - How: Pass d3 = -1 (Up) or +1 (Down) to StepPlaybookByOrder.
        "    tst.w   RAM_VIB_HELD",
        "    bne.w   .SNoDown",
        "    btst    #0,d2               ; Up: Prev Mode Chain per RAM_SCALE_ORDER",
        "    beq.w   .PBNoUp",
        "    moveq   #-1,d3",
        "    jsr     StepPlaybookByOrder",
        "    bra.w   .SRedraw",
        ".PBNoUp:",
        "    btst    #1,d2               ; Down: Next Mode Chain per RAM_SCALE_ORDER",
        "    beq.w   .SNoDown",
        "    moveq   #1,d3",
        "    jsr     StepPlaybookByOrder",
        "    bra.w   .SRedraw",
        ".PBResetStg:",
        "    clr.w   RAM_PB_STAGE",
        ".PBApply:",
        "    jsr     ApplyPlaybookStage",
        "    bra.w   .SRedraw",
        ".SNoDown:",
        ".SNoA:",
        "    tst.w   RAM_P1_ABC_NOTES",
        "    bne.w   .SNoC",
        "    btst    #4,d2               ; Button B: Root Key (or Bend Up when holding notes)",
        "    beq.w   .SNoB",
        "    tst.w   RAM_ACTIVE_MASK",
        "    bne.w   .SNoB",
        "    jsr     AdvanceRootKey12",
        "    bra.w   .SRedraw",
        ".SNoB:",
        # WHAT: Bare idle Pad 1 C is a no-op in Scale/Playbook modes.
        # HOW : Remove RAM_PAL_IDX cycling here; Settings row 22 owns it.
        # WHY : Stops accidental backdrop flips and frees C without breaking
        #       dive-bomb (ACTIVE_MASK!=0), 3-NOTES -1, menu-close, or [ALB] .JNoC.
        ".SNoC:",
        "    btst    #7,d2               ; Start: Audition Scale on YM2612",
        "    beq.w   MainLoop",
        "    jsr     PlayScale",
        ".SRedraw:",
        "    jsr     SyncModeSlots",
        "    jsr     DrawScreen",
        "    bra.w   MainLoop",
        "",
        "    ; --- ALBUM JUKEBOX INPUT (RAM_MODE == 2) ---",
        ".JukeboxInput:",
        "    move.w  RAM_PAD1_6NEW,d0",
        "    btst    #3,d0",
        "    bne.w   .JCycleTune",
        "    move.w  RAM_PAD2_NEW,d0",
        "    btst    #7,d0",
        "    beq.w   .JNoTune",
        ".JCycleTune:",
        "    ; WHAT: Refresh cached RAM_ROT_FNUM ($FF0120) when cycling 440/432/444/415 Hz in [ALB].",
        "    ; HOW : Call RebuildRotatedFNum after wrapping RAM_TUNING_IDX (0..3).",
        "    ; WHY : WriteVoicePitch & WritePSGSemi read RAM_ROT_FNUM rather than FNumTables.",
        "    addq.w  #1,RAM_TUNING_IDX",
        "    andi.w  #3,RAM_TUNING_IDX",
        "    jsr     RebuildRotatedFNum",
        "    jsr     DrawScreen",
        ".JNoTune:",
        "    tst.w   d2",
        "    beq.w   MainLoop",
        "    btst    #2,d2               ; Left: Prev Album Track",
        "    beq.w   .JNoLeft",
        "    subq.w  #1,RAM_TRACK_IDX",
        "    bpl.w   .JSwitchTrk",
        "    move.w  #ALBUM_COUNT-1,RAM_TRACK_IDX",
        "    bra.w   .JSwitchTrk",
        ".JNoLeft:",
        "    btst    #3,d2               ; Right: Next Album Track",
        "    beq.w   .JNoRight",
        "    addq.w  #1,RAM_TRACK_IDX",
        "    cmpi.w  #ALBUM_COUNT,RAM_TRACK_IDX",
        "    blt.w   .JSwitchTrk",
        "    clr.w   RAM_TRACK_IDX",
        "    bra.w   .JSwitchTrk",
        ".JNoRight:",
        "    btst    #0,d2               ; Up: -5 Tracks",
        "    beq.w   .JNoUp",
        "    move.w  RAM_TRACK_IDX,d0",
        "    subq.w  #5,d0",
        "    bpl.w   .JSetU",
        "    addi.w  #ALBUM_COUNT,d0",
        ".JSetU:",
        "    move.w  d0,RAM_TRACK_IDX",
        "    bra.w   .JSwitchTrk",
        ".JNoUp:",
        "    btst    #1,d2               ; Down: +5 Tracks",
        "    beq.w   .JNoDown",
        "    move.w  RAM_TRACK_IDX,d0",
        "    addq.w  #5,d0",
        "    cmpi.w  #ALBUM_COUNT,d0",
        "    blt.w   .JSetD",
        "    subi.w  #ALBUM_COUNT,d0",
        ".JSetD:",
        "    move.w  d0,RAM_TRACK_IDX",
        "    bra.w   .JSwitchTrk",
        ".JNoDown:",
        "    btst    #6,d2               ; Button A: Return to Guitar Scale Mode",
        "    beq.w   .JNoA",
        "    jsr     StopAlbum",
        "    clr.w   RAM_MODE",
        "    move.w  RAM_GTR_INST,RAM_INST_IDX",
        "    move.w  RAM_GTR_OCT,RAM_LIVE_OCT",
        "    move.w  #1,RAM_A_USED       ; Prevent Button A release from double-stepping [GTR]->[PNO]",
        "    jsr     DrawScreen",
        "    bra.w   MainLoop",
        ".JNoA:",
        "    btst    #4,d2               ; Button B: Transpose Song Key (6-Key Musical Cycle)",
        "    beq.w   .JNoB",
        "    lea     SixKeyNext,a0",
        "    move.w  RAM_KEY_ROOT,d0",
        "    clr.w   d1",
        "    move.b  (a0,d0.w),d1",
        "    move.w  d1,RAM_KEY_ROOT",
        "    jsr     RebuildRotatedFNum",
        "    bra.w   .JRedraw",
        ".JNoB:",
        "    btst    #5,d2               ; Button C: Color Palette",
        "    beq.w   .JNoC",
        "    addq.w  #1,RAM_PAL_IDX",
        "    cmpi.w  #5,RAM_PAL_IDX",
        "    blt.w   .PalWrapJkOK",
        "    clr.w   RAM_PAL_IDX",
        ".PalWrapJkOK:",
        "    jsr     ApplyPalette",
        "    bra.w   .JRedraw",
        ".JNoC:",
        "    btst    #7,d2               ; Start: Play / Stop Transcribed Song",
        "    beq.w   MainLoop",
        "    tst.w   RAM_PLAYING",
        "    beq.w   .JStartPlay",
        "    jsr     StopAlbum",
        "    bra.w   .JRedraw",
        ".JStartPlay:",
        "    jsr     StartAlbumTrack",
        "    bra.w   MainLoop",
        ".JSwitchTrk:",
        "    jsr     LoadTrackMeta",
        "    tst.w   RAM_PLAYING",
        "    beq.w   .JRedraw",
        "    jsr     StartAlbumTrack",
        "    bra.w   MainLoop",
        ".JRedraw:",
        "    jsr     DrawScreen",
        "    bra.w   MainLoop",
        "",
        "; StepSoundEngines: Advances all 60Hz time-based music & synth timers by 1 tick.",
        "; Called once per VBlank on NTSC (60Hz), and 6 times per 5 VBlanks on PAL (50Hz).",
        "StepSoundEngines:",
        "    tst.w   RAM_PLAYING",
        "    beq.w   .SseLiveChk",
        "    jsr     UpdatePitchSlides",
        "    jsr     TickAlbumPlayer",
        ".SseLiveChk:",
        "    cmpi.w  #3,RAM_MODE",
        "    beq.w   .SseDone",
        "    cmpi.w  #1,RAM_ARTIC_MODE",
        "    bne.w   .SseNoSlide",
        "    tst.w   RAM_PLAYING",
        "    bne.w   .SseNoSlide",
        "    jsr     UpdatePitchSlides",
        ".SseNoSlide:",
        "    jsr     UpdateLiveJamDrum",
        "    jsr     UpdateDelayPedal",
        "    jsr     TickMidiArp           ; ADDED FOR MIDI (v292): advance MIDI arp if MIDI keys held in ARP modes",
        "    jsr     UpdateLiveScaleSynth",
        ".SseDone:",
        "    rts",
        "",
        "; ----------------------------------------------------------------------------",
        "; SECTION 3: 9-VOICE THUNDER FORCE IV-STYLE YM2612 + DAC + PSG SEQUENCER",
        ";   - YM2612 Bank 0 ($A04000): Ch1 Lead 1, Ch2 Detuned Twin-Lead 2, Ch3 Rhythm",
        ";   - YM2612 Bank 1 ($A04002): Ch4 FM Bass, Ch5 Sub-Octave Bass, Ch6 PCM DAC",
        ";   - SN76489 PSG ($C00011)  : Ch0 Lead Shimmer, Ch1 Fifths, Ch3 Noise Hi-Hat",
        "; ----------------------------------------------------------------------------",
        "; AdvanceRootKey12: Context-sensitive Button B root transposition:",
        ";   - Regular 48 scales (RAM_PB_IDX < 0): jumps the 6-key circle (C->F#->Bb->Eb->D->A->C).",
        ";   - 64 Modulations (RAM_PB_IDX >= 0): steps anchor root RAM_PB_BASE by +1 semitone (all 12 keys).",
        "AdvanceRootKey12:",
        "    tst.w   RAM_PB_IDX",
        "    bpl.w   .AdvPBBase",
        "    lea     SixKeyNext,a0",
        "    move.w  RAM_KEY_ROOT,d0",
        "    clr.w   d1",
        "    move.b  (a0,d0.w),d1",
        "    move.w  d1,RAM_KEY_ROOT",
        "    bra.w   RebuildRotatedFNum  ; Keep RAM_ROT_FNUM synced when Button B or A+B steps 6-key root",
        ".AdvPBBase:",
        "    addq.w  #1,RAM_PB_BASE        ; Step modulation anchor root by +1 semitone (0..11)",
        "    cmpi.w  #12,RAM_PB_BASE",
        "    blt.w   .PBBaseOK",
        "    clr.w   RAM_PB_BASE",
        ".PBBaseOK:",
        "    jsr     ApplyPlaybookStage      ; Recompute active stage scale & transposed RAM_KEY_ROOT",
        "    rts",
        "SixKeyNext:   dc.b 6,6,9,2,6,6,10,6,10,0,3,0 ; C(0)->F#(6)->Bb(10)->Eb(3)->D(2)->A(9)->C(0)",
        "",
        "ApplyPlaybookStage:",
        "    move.w  RAM_PB_IDX,d0",
        "    bmi.w   .PBDone",
        "    mulu.w  #168,d0",
        "    lea     PlaybookTable,a0",
        "    adda.w  d0,a0",
        "    adda.w  #32,a0",
        "    move.w  RAM_PB_STAGE,d1",
        "    mulu.w  #34,d1              ; 34 bytes per stage (scale_idx.b, shift.b, label[32])",
        "    adda.w  d1,a0",
        "    clr.w   d2",
        "    move.b  (a0)+,d2            ; Target scale index (0..47)",
        "    move.w  d2,RAM_SCALE_IDX",
        "    clr.w   d2",
        "    move.b  (a0)+,d2            ; Stage semitone offset (0..11)",
        "    add.w   RAM_PB_BASE,d2",
        ".PBMod12:",
        "    cmpi.w  #12,d2",
        "    blt.w   .PBSetRoot",
        "    subi.w  #12,d2",
        "    bra.w   .PBMod12",
        ".PBSetRoot:",
        "    move.w  d2,RAM_KEY_ROOT",
        ".PBDone:",
        "    bra.w   RebuildRotatedFNum",
        "",
        "; RebuildRotatedFNum: Builds 13-word tonic-rotated FNum table in RAM_ROT_FNUM ($FF0120).",
        "; Formula: raw[i] = FNum[(i-r)%12] (>>1 if i<r); FNum_rot[i] = round(raw[i]*FNum[9]/raw[9]).",
        "; Preserves Concert A (index 9) across 440/432/444/415Hz with zero Z80 cycle overhead.",
        "RebuildRotatedFNum:",
        "    movem.l d0-d6/a0-a1,-(sp)",
        "    lea     FNumTables,a0",
        "    move.w  RAM_TEMPERAMENT,d0",
        "    lsl.w   #2,d0",
        "    or.w    RAM_TUNING_IDX,d0",
        "    mulu.w  #26,d0",
        "    adda.w  d0,a0               ; a0 -> base 13-word FNum row",
        "    lea     RAM_ROT_FNUM,a1",
        "    tst.w   RAM_TEMPERAMENT",
        "    beq.w   .RrfCopyRaw",
        "    tst.w   RAM_TEMP_ROT",
        "    bne.w   .RrfRotate",
        ".RrfCopyRaw:",
        "    moveq   #12,d0",
        ".RrfCpyLp:",
        "    move.w  (a0)+,(a1)+",
        "    dbf     d0,.RrfCpyLp",
        "    bra.w   .RrfDone",
        ".RrfRotate:",
        "    move.w  RAM_KEY_ROOT,d4     ; d4 = tonic root r (0..11)",
        "    moveq   #9,d1",
        "    sub.w   d4,d1",
        "    bpl.w   .RrfAIdxOK",
        "    addi.w  #12,d1",
        ".RrfAIdxOK:",
        "    add.w   d1,d1",
        "    move.w  (a0,d1.w),d5        ; d5 = unscaled FNum at A (index 9)",
        "    cmpi.w  #9,d4",
        "    ble.w   .RrfARawOK",
        "    lsr.w   #1,d5               ; Halve if A wrapped below root octave",
        ".RrfARawOK:",
        "    move.w  18(a0),d6           ; d6 = exact invariant Concert A FNum (index 9)",
        "    moveq   #0,d2               ; i = 0..11",
        ".RrfLp:",
        "    move.w  d2,d1",
        "    sub.w   d4,d1",
        "    bpl.w   .RrfIdxOK",
        "    addi.w  #12,d1",
        ".RrfIdxOK:",
        "    add.w   d1,d1",
        "    move.w  (a0,d1.w),d3        ; raw[i]",
        "    cmp.w   d4,d2",
        "    bge.w   .RrfOctOK",
        "    lsr.w   #1,d3               ; Keep monotonic ascending order below root r",
        ".RrfOctOK:",
        "    mulu.w  d6,d3               ; raw[i] * FNum[9]",
        "    move.w  d5,d0",
        "    lsr.w   #1,d0",
        "    ext.l   d0",
        "    add.l   d0,d3               ; + raw[9]/2 for nearest-integer rounding",
        "    divu.w  d5,d3               ; d3.w = rounded rotated FNum",
        "    move.w  d3,(a1)+",
        "    addq.w  #1,d2",
        "    cmpi.w  #12,d2",
        "    blt.w   .RrfLp",
        "    move.w  RAM_ROT_FNUM,d0",
        "    add.w   d0,d0",
        "    move.w  d0,(a1)             ; Index 12 (C') = 2 * Index 0 (C)",
        ".RrfDone:",
        "    movem.l (sp)+,d0-d6/a0-a1",
        "    rts",
        "",
        "LoadTrackMeta:",
        "    moveq   #ALBUM_COUNT,d0",
        "    beq.w   .NoAlbMeta",
        "    move.w  RAM_TRACK_IDX,d0",
        "    mulu.w  #70,d0              ; 70 bytes per AlbumTable entry (8 hdr + 30 title + 32 sub)",
        "    lea     AlbumTable,a0",
        "    adda.w  d0,a0",
        "    clr.w   d1",
        "    move.b  1(a0),d1            ; Associated 12-tone scale index",
        "    move.w  d1,RAM_SCALE_IDX",
        "    move.b  2(a0),d1            ; Associated CRAM palette index",
        "    move.w  d1,RAM_PAL_IDX",
        "    jsr     ApplyPalette",
        ".NoAlbMeta:",
        "    rts",
        "",
        "StartAlbumTrack:",
        "    moveq   #ALBUM_COUNT,d0",
        "    beq.w   .NoAlbStart",
        "    jsr     StopAlbum",
        "    jsr     LoadTrackMeta",
        "    move.w  RAM_TRACK_IDX,d0",
        "    mulu.w  #70,d0",
        "    lea     AlbumTable,a0",
        "    adda.w  d0,a0",
        "    ; Load Ch1 (Lead 1) & Ch2 (Detuned Twin-Lead) on YM2612 Bank 0",
        "    clr.w   d0",
        "    move.b  3(a0),d0            ; p1 = Lead patch",
        "    moveq   #0,d1               ; Bank 0 Ch 1",
        "    jsr     LoadFMPatch0",
        "    clr.w   d0",
        "    move.b  3(a0),d0            ; p1 = Twin-Lead patch",
        "    moveq   #1,d1               ; Bank 0 Ch 2",
        "    jsr     LoadFMPatch0",
        "    ; Load Ch3 (Rhythm Guitar / Brass / Organ) on YM2612 Bank 0",
        "    clr.w   d0",
        "    move.b  4(a0),d0            ; p2 = Rhythm patch",
        "    moveq   #2,d1               ; Bank 0 Ch 3",
        "    jsr     LoadFMPatch0",
        "    ; Load Ch4 (Slap/Pick Bass) & Ch5 (Sub-Octave Moog) on YM2612 Bank 1",
        "    clr.w   d0",
        "    move.b  5(a0),d0            ; p3 = Bass patch",
        "    moveq   #0,d1               ; Bank 1 Ch 4",
        "    jsr     LoadFMPatch1",
        "    moveq   #9,d0               ; Patch 9 = Sub-Octave Moog Bass",
        "    moveq   #1,d1               ; Bank 1 Ch 5",
        "    jsr     LoadFMPatch1",
        "    ; Enable YM2612 Ch6 8-Bit PCM DAC output ($2B = $80)",
        "    move.b  #$2B,d0",
        "    move.b  #$80,d1",
        "    jsr     YMWrite0",
        "    move.w  RAM_TRACK_IDX,d0",
        "    lsl.w   #2,d0",
        "    lea     AlbumPtrs,a0",
        "    move.l  (a0,d0.w),RAM_SONG_PTR",
        "    clr.w   RAM_SONG_STEP",
        "    move.w  #1,RAM_TICK_CNT",
        "    move.w  #1,RAM_PLAYING",
        ".NoAlbStart:",
        "    rts",
        "",
        "StopAlbum:",
        "    clr.w   RAM_PLAYING",
        "    move.l  #$FFFFFFFF,RAM_SLIDE_CUR",
        "    move.l  #$FFFFFFFF,RAM_SLIDE_CUR+4",
        "    move.w  #$FFFF,RAM_SLIDE_CUR+8",
        "    clr.w   RAM_ACTIVE_MASK",
        "    clr.l   RAM_DAC_PTR",
        "    clr.w   RAM_DAC_REM",
        "    clr.w   RAM_PCM_ACTIVE",
        "    move.w  #$FFFF,RAM_PCM_LAST_BTN",
        "    jsr     SyncPCMToZ80       ; Silence live PCM wavetable voice on stop",
        "    move.w  #$FFFF,RAM_LEAD_PC",
        "    ; Key Off all 5 FM melody/rhythm/bass channels (Bank 0: 0,1,2 | Bank 1: 4,5)",
        "    move.b  #$28,d0",
        "    move.b  #$00,d1",
        "    jsr     YMWrite0",
        "    move.b  #$01,d1",
        "    jsr     YMWrite0",
        "    move.b  #$02,d1",
        "    jsr     YMWrite0",
        "    move.b  #$04,d1",
        "    jsr     YMWrite0",
        "    move.b  #$05,d1",
        "    jsr     YMWrite0",
        "    jsr     SilencePSG",
        "    rts",
        "",
        "TickAlbumPlayer:",
        "    subq.w  #1,RAM_TICK_CNT",
        "    bgt.w   .TickDone",
        "    movea.l RAM_SONG_PTR,a1",
        "    clr.w   d7",
        ".EvLoop:",
        "    clr.w   d0",
        "    move.b  (a1)+,d0",
        "    bpl.w   .EvWait",
        "    cmpi.b  #$FF,d0",
        "    beq.w   .EvEndTrack",
        "    cmpi.b  #$A0,d0",
        "    beq.w   .EvDrum",
        "    cmpi.b  #$90,d0",
        "    bge.w   .EvNoteOff",
        "    andi.w  #$0007,d0",
        "    clr.w   d4",
        "    move.b  (a1)+,d4",
        "    clr.w   d1",
        "    move.b  (a1)+,d1",
        "    cmpi.w  #3,d0",
        "    bge.w   .EvBassOn",
        "    move.w  d0,-(sp)",
        "    move.w  RAM_TRACK_IDX,d0",
        "    mulu.w  #70,d0",
        "    lea     AlbumTable,a0",
        "    adda.w  d0,a0",
        "    move.b  3(a0),d0",
        "    cmpi.w  #2,(sp)",
        "    bne.w   .ChkTLP",
        "    move.b  4(a0),d0",
        ".ChkTLP:",
        "    cmpi.b  #128,d0",
        "    bcc.w   .SkipTLWrite",
        "    move.b  #$4C,d0",
        "    add.b   1(sp),d0",
        "    jsr     YMWrite0",
        "    move.b  #$44,d0",
        "    add.b   1(sp),d0",
        "    jsr     YMWrite0",
        ".SkipTLWrite:",
        "    move.w  (sp)+,d5",
        "    clr.w   d6",
        "    tst.w   d5",
        "    bne.w   .EvFmTr",
        "    moveq   #1,d6",
        ".EvFmTr:",
        "    clr.w   d7",
        "    cmpi.w  #1,d5",
        "    bne.w   .EvFmGo",
        "    moveq   #6,d7",
        ".EvFmGo:",
        "    jsr     TriggerFMNote0",
        "    moveq   #1,d7",
        "    bra.w   .EvLoop",
        ".EvBassOn:",
        "    jsr     TriggerBassPair1",
        "    moveq   #1,d7",
        "    bra.w   .EvLoop",
        ".EvNoteOff:",
        "    andi.w  #$0007,d0",
        "    clr.w   RAM_ACTIVE_MASK",
        "    tst.w   d0",
        "    bne.w   .EvOffKeepLead",
        "    move.w  #$FFFF,RAM_LEAD_PC",
        ".EvOffKeepLead:",
        "    move.b  #255,d4",
        "    cmpi.w  #3,d0",
        "    bge.w   .EvBassOff",
        "    move.w  d0,d5",
        "    clr.w   d6",
        "    tst.w   d5",
        "    bne.w   .EvFmOffGo",
        "    moveq   #1,d6",
        ".EvFmOffGo:",
        "    jsr     TriggerFMNote0",
        "    moveq   #1,d7",
        "    bra.w   .EvLoop",
        ".EvBassOff:",
        "    jsr     TriggerBassPair1",
        "    moveq   #1,d7",
        "    bra.w   .EvLoop",
        ".EvDrum:",
        "    clr.w   d4",
        "    move.b  (a1)+,d4",
        "    jsr     StartDACDrum",
        "    bra.w   .EvLoop",
        ".EvWait:",
        "    bne.w   .EvSaveWait",
        "    moveq   #1,d0",
        ".EvSaveWait:",
        "    move.w  d0,RAM_TICK_CNT",
        "    move.l  a1,RAM_SONG_PTR",
        "    tst.w   d7",
        "    beq.w   .TickDone",
        "    jsr     DrawScreen",
        "    bra.w   .TickDone",
        ".EvEndTrack:",
        "    move.w  RAM_TRACK_IDX,d0",
        "    lsl.w   #2,d0",
        "    lea     AlbumPtrs,a0",
        "    move.l  (a0,d0.w),RAM_SONG_PTR",
        "    move.w  #1,RAM_TICK_CNT",
        "    clr.w   RAM_ACTIVE_MASK",
        "    move.w  #$FFFF,RAM_LEAD_PC",
        "    jsr     DrawScreen",
        ".TickDone:",
        "    rts",
        "",
        "UpdatePSGArp:",
        "    tst.w   RAM_LEAD_PC",
        "    bmi.w   .MuteP2",
        "    move.w  RAM_ARP_PHASE,d0",
        "    addq.w  #1,d0",
        "    cmpi.w  #6,d0",
        "    blt.w   .ArpOK",
        "    clr.w   d0",
        ".ArpOK:",
        "    move.w  d0,RAM_ARP_PHASE",
        "    lsr.w   #1,d0",
        "    add.w   d0,d0",
        "    lea     RAM_SLIDE_CUR,a2",
        "    move.w  (a2,d0.w),d4",
        "    bmi.w   .MuteP2",
        "    lsr.w   #4,d4",
        ".ArpM12:",
        "    cmpi.w  #12,d4",
        "    blt.w   .ArpPC",
        "    subi.w  #12,d4",
        "    bra.w   .ArpM12",
        ".ArpPC:",
        "    lea     PSGToneTables,a5",
        "    move.w  RAM_TEMPERAMENT,d1    ; 0=EQUAL (blocks 0..3), 1=RAMEAU 1726 (blocks 4..7)",
        "    lsl.w   #2,d1",
        "    or.w    RAM_TUNING_IDX,d1     ; Combine temperament (0..1) + concert pitch (0..3) -> 0..7",
        "    mulu.w  #24,d1",
        "    adda.w  d1,a5",
        "    add.w   d4,d4",
        "    move.w  (a5,d4.w),d3",
        "    ; Keep PSG Ch2 in warm mid-high octave",
        "    move.b  d3,d1",
        "    andi.b  #$0F,d1",
        "    ori.b   #$C0,d1",
        "    move.b  d1,PSG_PORT",
        "    lsr.w   #4,d3",
        "    andi.b  #$3F,d3",
        "    move.b  d3,PSG_PORT",
        "    move.b  #$DD,PSG_PORT         ; Subtle PSG Ch2 harmonic sheen",
        "    rts",
        ".MuteP2:",
        "    move.b  #$DF,PSG_PORT",
        "    rts",
        "",
        "UpdatePitchSlides:",
        "    lea     RAM_SLIDE_CUR,a2",
        "    lea     RAM_SLIDE_TGT,a3",
        "    lea     RAM_SLIDE_DET,a4",
        "    moveq   #0,d6",
        ".SlideLoop:",
        "    move.w  (a2,d6.w),d4",
        "    bmi.w   .NextSlide",
        "    move.w  (a3,d6.w),d5",
        "    bmi.w   .NextSlide",
        "    cmp.w   d4,d5",
        "    beq.w   .NextSlide",
        "    sub.w   d4,d5",
        "    move.w  d5,d0",
        "    bpl.w   .AbsOK",
        "    neg.w   d0",
".AbsOK:",
        "    cmpi.w  #48,d0              ; >= 3 semitones: snap cleanly (no siren sweep)",
        "    blt.w   .DoGlide",
        "    move.w  (a3,d6.w),d4",
        "    bra.w   .WritePitch",
".DoGlide:",
        "    asr.w   #2,d5",
        "    bne.w   .ApplyDelta",
        "    move.w  (a3,d6.w),d4",
        "    bra.w   .WritePitch",
        ".ApplyDelta:",
        "    add.w   d5,d4",
        ".WritePitch:",
        "    move.w  d4,(a2,d6.w)",
        "    move.w  (a4,d6.w),d7",
        "    move.w  d6,d5",
        "    lsr.w   #1,d5",
        "    jsr     WriteVoicePitch",
        ".NextSlide:",
        "    addq.w  #2,d6",
        "    cmpi.w  #10,d6",
        "    blt.w   .SlideLoop",
        "    tst.w   RAM_PLAYING",
        "    bne.w   .SlDone",
        "    jsr     UpdateLivePSGLayer    ; Track [LEGA] portamento pitch slides on PSG",
        "    tst.w   RAM_PCM_ACTIVE",
        "    beq.w   .SlDone",
        "    jsr     RefreshPCMPitch       ; Track [LEGA] portamento pitch slides on Z80 [PCM]!",
        ".SlDone:",
        "    rts",
        "",
        "WriteVoicePitch:",
        "    tst.w   RAM_PLAYING         ; Never bend [ALB] Jukebox playback",
        "    bne.w   .WvpNoB",
        "    cmpi.w  #3,d5               ; Is target voice Bank 1 (Ch3 or Ch4)?",
        "    blt.w   .WvpDoBend          ; Bank 0 (Ch0..Ch2): always allow live bend",
        "    tst.w   RAM_MIDI_LAST       ; Bank 1 (Ch3..Ch4): allow bend when MIDI is active",
        "    bmi.w   .WvpNoB             ; Joypad mode: keep Ch3..Ch4 bass/delay unbent",
        ".WvpDoBend:",
        "    add.w   RAM_BEND_OFFSET,d4",
        "    bpl.w   .WvpNoB",
        "    clr.w   d4",
        ".WvpNoB:",
        "    move.w  d4,d0",
        "    lsr.w   #4,d0",
        "    move.w  d0,-(sp)            ; Save integer semitone (0..127) on stack before d0 is divided by 12",
        "    move.w  d4,d1",
        "    andi.w  #$000F,d1",
        "    clr.w   d2",
        ".BlkLp:",
        "    cmpi.w  #12,d0",
        "    blt.w   .GotBlk",
        "    subi.w  #12,d0",
        "    addq.w  #1,d2",
        "    bra.w   .BlkLp",
        ".GotBlk:",
        "    cmpi.w  #7,d2",
        "    ble.w   .BlkMaxOK",
        "    moveq   #7,d2",
        ".BlkMaxOK:",
        "    lea     RAM_ROT_FNUM,a5     ; Cached 13-word FNum table (C..C') for active Hz & rotation",
        "    add.w   d0,d0",
        "    move.w  (a5,d0.w),d3",
        "    move.w  2(a5,d0.w),d0",
        "    sub.w   d3,d0",
        "    mulu.w  d1,d0",
        "    lsr.w   #4,d0",
        "    add.w   d0,d3",
        "    add.w   d7,d3",
        "    jsr     ApplyVoiceDetune    ; Apply symmetrical inter-voice F-Num spread (Ch0..Ch4)",
        "    lsl.w   #3,d2",
        "    move.w  d3,d1",
        "    lsr.w   #8,d1",
        "    or.b    d2,d1",
        "    cmpi.w  #3,d5",
        "    bge.w   .Bank1Pitch",
        "    move.b  #$A4,d0",
        "    add.b   d5,d0",
        "    jsr     YMWrite0",
        "    move.b  #$A0,d0",
        "    add.b   d5,d0",
        "    move.b  d3,d1",
        "    jsr     YMWrite0",
        "    move.w  (sp)+,d0            ; Pop saved semitone into d0 (preserving caller d4 100% intact!)",
        "    jmp     ApplyPianoPan0      ; 32-bit tail-call Bank 0 panner (instant rts when Mode < 3)",
        ".Bank1Pitch:",
        "    subq.w  #3,d5",
        "    move.b  #$A4,d0",
        "    add.b   d5,d0",
        "    jsr     YMWrite1",
        "    move.b  #$A0,d0",
        "    add.b   d5,d0",
        "    move.b  d3,d1",
        "    jsr     YMWrite1",
        "    move.w  (sp)+,d0            ; Pop saved semitone into d0 (preserving caller d4 100% intact!)",
        "    jmp     ApplyPianoPan1      ; 32-bit tail-call Bank 1 panner (instant rts when Mode < 3)",
        "",
        "TriggerFMNote0:",
        "    cmpi.b  #254,d4",
        "    beq.w   .TFM0Done",
        "    move.w  d5,d0",
        "    add.w   d0,d0",
        "    lea     RAM_SLIDE_CUR,a2",
        "    lea     RAM_SLIDE_TGT,a3",
        "    lea     RAM_SLIDE_DET,a4",
        "    cmpi.b  #255,d4",
        "    bne.w   .NotRest0",
        "    move.w  #$FFFF,(a2,d0.w)",
        "    move.w  #$FFFF,(a3,d0.w)",
        "    move.b  #$28,d0",
        "    move.b  d5,d1",
        "    jsr     YMWrite0",
        "    tst.w   d6",
        "    beq.w   .TFM0Done",
        "    move.b  #$9F,PSG_PORT",
        "    bra.w   .TFM0Done",
        ".NotRest0:",
        "    move.w  RAM_KEY_ROOT,d1",
        "    lea     RootShifts,a5",
        "    clr.w   d2",
        "    move.b  (a5,d1.w),d2",
        "    add.w   d2,d4",
        "    move.w  d4,d1",
        "    addi.w  #5,d1",
        ".Mod12_0:",
        "    cmpi.w  #12,d1",
        "    blt.w   .GotPC0",
        "    subi.w  #12,d1",
        "    bra.w   .Mod12_0",
        ".GotPC0:",
        "    move.w  RAM_ACTIVE_MASK,d2",
        "    bset    d1,d2",
        "    move.w  d2,RAM_ACTIVE_MASK",
        "    tst.w   d6",
        "    beq.w   .SetTarget0",
        "    move.w  d1,RAM_LEAD_PC",
        ".SetTarget0:",
        "    move.w  d4,d3",
        "    ; Exact unison pitch mapping (semi = MIDI - 24 -> C1..C8)",
        "    lsl.w   #4,d3",
        "    move.w  d7,(a4,d0.w)",
        "    move.w  d3,(a3,d0.w)",
        "    move.w  d3,(a2,d0.w)",
        "    move.w  d0,-(sp)",
        "    move.b  #$28,d0",
        "    move.b  d5,d1",
        "    jsr     YMWrite0",
        "    move.w  (sp)+,d0",
        "    move.w  d3,d4",
        "    jsr     WriteVoicePitch",
        "    move.b  #$28,d0",
        "    move.b  #$F0,d1",
        "    or.b    d5,d1",
        "    jsr     YMWrite0",
        ".TFM0Done:",
        "    rts",
        "",
        "TriggerBassPair1:",
        "    cmpi.b  #254,d4",
        "    beq.w   .BassDone",
        "    lea     RAM_SLIDE_CUR,a2",
        "    lea     RAM_SLIDE_TGT,a3",
        "    lea     RAM_SLIDE_DET,a4",
        "    cmpi.b  #255,d4",
        "    bne.w   .NotBassRest",
        "    move.w  #$FFFF,6(a2)",
        "    move.w  #$FFFF,6(a3)",
        "    move.w  #$FFFF,8(a2)",
        "    move.w  #$FFFF,8(a3)",
        "    move.b  #$28,d0",
        "    move.b  #$04,d1",
        "    jsr     YMWrite0",
        "    move.b  #$28,d0",
        "    move.b  #$05,d1",
        "    jsr     YMWrite0",
        "    bra.w   .BassDone",
        ".NotBassRest:",
        "    move.w  RAM_KEY_ROOT,d0",
        "    lea     RootShifts,a5",
        "    clr.w   d1",
        "    move.b  (a5,d0.w),d1",
        "    add.w   d1,d4",
        "    move.w  d4,d0",
        "    addi.w  #5,d0",
        ".BMod12:",
        "    cmpi.w  #12,d0",
        "    blt.w   .BGotPC",
        "    subi.w  #12,d0",
        "    bra.w   .BMod12",
        ".BGotPC:",
        "    move.w  RAM_ACTIVE_MASK,d1",
        "    bset    d0,d1",
        "    move.w  d1,RAM_ACTIVE_MASK",
        "    move.w  d4,d3",
        "    addi.w  #0,d3               ; True sub-bass range (C1..C5)",
        "    lsl.w   #4,d3",
        "    move.w  d3,d6",
        "    subi.w  #192,d6",
        "    bpl.w   .SubBlkOK",
        "    clr.w   d6",
        ".SubBlkOK:",
        "    clr.w   6(a4)",
        "    move.w  #2,8(a4)",
        "    move.w  d3,6(a3)",
        "    move.w  d6,8(a3)",
        "    move.b  #$28,d0",
        "    move.b  #$04,d1",
        "    jsr     YMWrite0",
        "    move.b  #$28,d0",
        "    move.b  #$05,d1",
        "    jsr     YMWrite0",
        "    move.w  d3,6(a2)",
        "    move.w  d6,8(a2)",
        "    move.w  d3,d4",
        "    moveq   #3,d5",
        "    clr.w   d7",
        "    jsr     WriteVoicePitch",
        "    move.w  d6,d4",
        "    moveq   #4,d5",
        "    moveq   #2,d7",
        "    jsr     WriteVoicePitch",
        "    move.b  #$28,d0",
        "    move.b  #$F4,d1",
        "    jsr     YMWrite0",
        "    move.b  #$28,d0",
        "    move.b  #$F5,d1",
        "    jsr     YMWrite0",
        ".BassDone:",
        "    rts",
        "",
        "StartDACDrum:",
        "    ; Non-blocking drum trigger: 808 PCM Kick/Snare on Ch6 DAC, subtle crisp hat ONLY on d4==3",
        "    move.b  #$FF,PSG_PORT         ; Always mute PSG noise first so hiss never bleeds",
        "    tst.w   d4",
        "    beq.w   .ArmDone",
        "    cmpi.w  #3,d4",
        "    bne.w   .NotHat",
        "    move.b  #$E4,PSG_PORT         ; Short crisp closed hi-hat tick",
        "    move.b  #$FB,PSG_PORT",
        "    bra.w   .ArmDone",
        ".NotHat:",
        "    lea     DACKickPCM,a2",
        "    cmpi.w  #1,d4",
        "    beq.w   .SetPtr",
        "    move.b  #$E5,PSG_PORT",
        "    move.b  #$F6,PSG_PORT",
        "    lea     DACSnarePCM,a2",
        ".SetPtr:",
        "    move.l  a2,RAM_DAC_PTR",
        "    move.w  #3,RAM_DAC_REM        ; 3 VBlank frames (~50ms) snare noise & Z80 drum gate",
        "    jsr     SendDrumToZ80       ; Stream 808 drum through uninterrupted Z80 DAC engine",
        ".ArmDone:",
        "    rts",
        "",
        "; ----------------------------------------------------------------------------",
        "; SECTION 4: SCALE AUDITIONER, DUAL-BANK YM2612 WRITERS & 12-PATCH FM BANK",
        "; ----------------------------------------------------------------------------",
        "PlayScale:",
        "    jsr     StopAlbum",
        "    move.b  #$2B,d0",
        "    move.b  #$00,d1             ; Disable DAC mode for Scale audition",
        "    jsr     YMWrite0",
        "    move.w  RAM_INST_IDX,d0",
        "    moveq   #0,d1",
        "    jsr     LoadFMPatch0",
        "    move.w  RAM_SCALE_IDX,d0",
        "    lsl.w   #6,d0",
        "    lea     ScaleTable,a0",
        "    adda.w  d0,a0",
        "    move.w  (a0),d5",
        "    lea     RAM_NOTE_BUF,a4",
        "    clr.w   d7",
        "    moveq   #0,d6",
        ".BuildAsc:",
        "    btst    d6,d5",
        "    beq.w   .NextAsc",
        "    move.b  d6,(a4,d7.w)",
        "    addq.w  #1,d7",
        ".NextAsc:",
        "    addq.w  #1,d6",
        "    cmpi.w  #12,d6",
        "    blt.w   .BuildAsc",
        "    move.b  #12,(a4,d7.w)",
        "    addq.w  #1,d7",
        "    move.w  d7,d6",
        "    subq.w  #2,d6",
        ".BuildDesc:",
        "    bmi.w   .BuildDone",
        "    move.b  (a4,d6.w),(a4,d7.w)",
        "    addq.w  #1,d7",
        "    subq.w  #1,d6",
        "    bra.w   .BuildDesc",
        ".BuildDone:",
        "    move.w  d7,RAM_NOTE_CNT",
        "    clr.w   d6",
        ".PlayStep:",
        "    cmp.w   RAM_NOTE_CNT,d6",
        "    bge.w   .PlayFinish",
        "    move.b  #$28,d0",
        "    move.b  #$00,d1",
        "    jsr     YMWrite0",
        "    clr.w   d4",
        "    move.b  (a4,d6.w),d4",
        "    move.w  RAM_KEY_ROOT,d0",
        "    lea     RootShifts,a0",
        "    clr.w   d1",
        "    move.b  (a0,d0.w),d1",
        "    add.w   d1,d4",
        "    move.w  #4,d2",
        "    cmpi.w  #12,d4",
        "    blt.w   .OctOK",
        "    subi.w  #12,d4",
        "    addq.w  #1,d2",
        ".OctOK:",
        "    lea     RAM_ROT_FNUM,a0     ; Cached 13-word FNum table for active Hz & rotation",
        "    add.w   d4,d4",
        "    move.w  (a0,d4.w),d3",
        "    lsl.w   #3,d2",
        "    move.w  d3,d1",
        "    lsr.w   #8,d1",
        "    or.b    d2,d1",
        "    move.b  #$A4,d0",
        "    jsr     YMWrite0",
        "    move.b  #$A0,d0",
        "    move.b  d3,d1",
        "    jsr     YMWrite0",
        "    cmpi.w  #2,RAM_MODE",
        "    bne.w   .PsFmKeyOn",
        "    clr.w   d4",
        "    move.b  (a4,d6.w),d4",
        "    move.w  RAM_KEY_ROOT,d0",
        "    lea     RootShifts,a0",
        "    clr.w   d1",
        "    move.b  (a0,d0.w),d1",
        "    add.w   d1,d4",
        "    move.w  RAM_PCM_OCT,d2",
        "    mulu.w  #12,d2",
        "    add.w   d2,d4",
        "    lsl.w   #4,d4",
        "    move.w  d4,RAM_SLIDE_CUR",
        "    jsr     TriggerPCMWave      ; Audition scale step with active [PCM] wavetable!",
        "    bra.w   .PsLitStep",
        ".PsFmKeyOn:",
        "    move.b  #$28,d0",
        "    move.b  #$F0,d1",
        "    jsr     YMWrite0",
        ".PsLitStep:",
        "    clr.w   d0",
        "    move.b  (a4,d6.w),d0",
        "    cmpi.w  #12,d0",
        "    blt.w   .LitOK",
        "    subi.w  #12,d0",
        ".LitOK:",
        "    move.w  d0,RAM_LEAD_PC",
        "    move.w  d6,-(sp)",
        "    jsr     DrawScreen",
        "    move.w  (sp)+,d6",
        "    lea     RAM_NOTE_BUF,a4",
        "    moveq   #10,d7",
        ".HoldFrame:",
        "    jsr     WaitVBlankAndPumpDAC",
        "    jsr     ReadJoypad",
        "    tst.w   RAM_PAD_NEW",
        "    bne.w   .PlayAbort",
        "    dbf     d7,.HoldFrame",
        "    addq.w  #1,d6",
        "    bra.w   .PlayStep",
        ".PlayAbort:",
        "    clr.w   RAM_PCM_ACTIVE",
        "    jsr     SyncPCMToZ80",
        "    move.b  #$28,d0",
        "    move.b  #$00,d1",
        "    jsr     YMWrite0",
        "    move.w  #$FFFF,RAM_LEAD_PC",
        "    rts",
        ".PlayFinish:",
        "    clr.w   RAM_PCM_ACTIVE",
        "    jsr     SyncPCMToZ80",
        "    move.b  #$28,d0",
        "    move.b  #$00,d1",
        "    jsr     YMWrite0",
        "    move.w  #$FFFF,RAM_LEAD_PC",
        "    rts",
        "",
        "InitYM2612:",
        "    move.b  #$22,d0",
        "    move.b  #$0B,d1             ; Hardware LFO vibrato (~5.5 Hz)",
        "    jsr     YMWrite0",
        "    move.b  #$27,d0",
        "    move.b  #$00,d1",
        "    jsr     YMWrite0",
        "    moveq   #0,d0",
        "    moveq   #0,d1",
        "    jsr     LoadFMPatch0",
        "    rts",
        "",
        "LoadFMPatch0:",
        "    ; WHY RUNTIME FMRegOffsetsWarp SELECTION:",
        "    ; Swapping Op 2 ($34..$84) <-> Op 3 ($38..$88) at register-write time requires zero extra",
        "    ; ROM tables, works across .wopn, CC0, and future patch formats, and lets [GTR] and [PNO]",
        "    ; run independently warped or clean in layered modes ([DUAL], [TRIPL], [TRPL+], etc.).",
        "    move.w  d1,d4",
        "    mulu.w  #26,d0",
        "    lea     FMPatchBank,a0",
        "    adda.w  d0,a0",
        "    lea     FMRegOffsets,a1",
        "    move.w  RAM_GTR_WARP,d0     ; Default to [GTR] warp",
        "    move.w  RAM_ARTIC_MODE,d2",
        "    cmpi.w  #2,d2",
        "    beq.w   .Lfp0ChkLayer",
        "    cmpi.w  #3,d2",
        "    beq.w   .Lfp0ChkLayer",
        "    cmpi.w  #4,d2",
        "    beq.w   .Lfp0ChkLayer",
        "    cmpi.w  #6,d2",
        "    beq.w   .Lfp0ChkLayer",
        "    cmpi.w  #7,d2",
        "    beq.w   .Lfp0ChkLayer",
        "    cmpi.w  #8,d2",
        "    beq.w   .Lfp0ChkLayer",
        "    cmpi.w  #9,d2",
        "    beq.w   .Lfp0ChkLayer",
        "    cmpi.w  #10,d2",
        "    beq.w   .Lfp0ChkLayer",
        "    cmpi.w  #11,d2",
        "    beq.w   .Lfp0ChkLayer",
        "    cmpi.w  #1,RAM_MODE         ; Single-slot modes: RAM_MODE 1 = [PNO]",
        "    bne.w   .Lfp0Dispatch",
        "    move.w  RAM_PNO_WARP,d0",
        "    bra.w   .Lfp0Dispatch",
        ".Lfp0ChkLayer:                  ; Layered modes: Ch2 (d4=1) is [PNO], Ch1/Ch3 (d4!=1) is [GTR]",
        "    cmpi.w  #1,d4",
        "    bne.w   .Lfp0Dispatch",
        "    move.w  RAM_PNO_WARP,d0",
        ".Lfp0Dispatch:",
        "    tst.w   d0",
        "    beq.w   .Lfp0RegOK          ; 0 = OFF (NORMAL)",
        "    cmpi.w  #1,d0",
        "    beq.w   .Lfp0Myst           ; 1 = MYST",
        "    cmpi.w  #2,d0",
        "    beq.w   .Lfp0Alien          ; 2 = ALIEN",
        "    bra.w   .Lfp0Drift          ; 3 = DRIFT",
        ".Lfp0Drift:",
        "    lea     FMRegOffsetsAlien,a1 ; Runtime $70 <-> $80 swap on true 35/36/37 bytes (v259 shimmer)",
        "    bra.w   .Lfp0RegOK",
        ".Lfp0Alien:",
        "    cmpa.l  #(FMPatchBank+128*26),a0",
        "    bcs.w   .Lfp0Drift          ; On CC0 patches, ALIEN uses $70 <-> $80 swap",
        "    adda.w  #256*26,a0          ; On .wopn patches, point directly to exact bit-for-bit v257 WopnAlienBank",
        "    bra.w   .Lfp0RegOK",
        ".Lfp0Myst:",
        "    cmpa.l  #(FMPatchBank+128*26),a0",
        "    bcs.w   .Lfp0MystCC0",
        "    adda.w  #128*26,a0            ; Exact v249 Myst WopnWarpBank",
        "    bra.w   .Lfp0RegOK",
        ".Lfp0MystCC0:",
        "    lea     FMRegOffsetsWarp,a1",
        ".Lfp0RegOK:",
        "    moveq   #23,d2",
        ".Reg0Loop:",
        "    move.b  (a1)+,d0",
        "    add.b   d4,d0",
        "    move.b  (a0)+,d1",
        "    jsr     YMWrite0",
        "    dbf     d2,.Reg0Loop",
        "    move.b  #$B0,d0",
        "    add.b   d4,d0",
        "    move.b  (a0)+,d1",
        "    jsr     YMWrite0",
        "    move.b  #$B4,d0",
        "    add.b   d4,d0",
        "    move.b  (a0)+,d1",
        "    move.w  RAM_STEREO_MODE,d2  ; 0=NORMAL, 1=OB-XA WIDE (L/R/C), 2=PING-PONG (L<->R)",
        "    beq.w   .NormPan0",
        "    andi.b  #$3F,d1             ; Keep AMS/PMS LFO sensitivity bits, clear L/R bits",
        "    cmpi.w  #3,d2               ; Is STEREO PAN set to PIANO 5-V (3) or PIANO 88(1-V) (4)?",
        "    bge.w   .ObCh3              ; Yes: default $B4 to Center ($C0) until WriteVoicePitch pans by pitch",
        "    cmpi.w  #2,d2",
        "    beq.w   .PingPongPan",
        "    tst.b   d4                  ; Mode 1 (OB-XA WIDE): Ch1 Left ($80), Ch2 Right ($40), Ch3 Center ($C0)",
        "    bne.w   .ObChkCh2",
        "    ori.b   #$80,d1",
        "    bra.w   .Pan0OK",
        ".ObChkCh2:",
        "    cmpi.b  #1,d4",
        "    bne.w   .ObCh3",
        "    ori.b   #$40,d1",
        "    bra.w   .Pan0OK",
        ".ObCh3:",
        "    ori.b   #$C0,d1",
        "    bra.w   .Pan0OK",
        ".PingPongPan:                   ; Mode 2 (PING-PONG): alternate Hard Left ($80) / Hard Right ($40)",
        "    eori.w  #1,RAM_PAN_FLIP",
        "    beq.w   .PpRight",
        "    ori.b   #$80,d1",
        "    bra.w   .Pan0OK",
        ".PpRight:",
        "    ori.b   #$40,d1",
        "    bra.w   .Pan0OK",
        ".NormPan0:",
        "    cmpi.b  #1,d4",
        "    bne.w   .Pan0OK",
        "    andi.b  #$7F,d1",
        ".Pan0OK:",
        "    clr.w   d2",
        "    move.b  d4,d2               ; FM channel index 0..2 (Lead / Harmony / Chord)",
        "    jsr     ApplyAutoVibB4      ; Apply role-varied or uniform AUTO VIBRATO bits",
        "    jsr     YMWrite0",
        "    rts",
        "",
        "LoadFMPatch1:",
        "    move.w  d1,d4",
        "    mulu.w  #26,d0",
        "    lea     FMPatchBank,a0",
        "    adda.w  d0,a0",
        "    lea     FMRegOffsets,a1",
        "    move.w  RAM_PNO_WARP,d0     ; Bank 1 Ch4 hosts [PNO] layer in [DUAL+]/[TRPL+]/[P+ARP]",
        "    cmpi.w  #5,RAM_ARTIC_MODE",
        "    bne.w   .Lfp1Dispatch",
        "    tst.w   RAM_MODE            ; In [P+ARP], [PNO] mode arpeggiates [GTR] on Bank 1 Ch4",
        "    beq.w   .Lfp1Dispatch",
        "    move.w  RAM_GTR_WARP,d0",
        ".Lfp1Dispatch:",
        "    tst.w   d0",
        "    beq.w   .Lfp1RegOK",
        "    cmpi.w  #1,d0",
        "    beq.w   .Lfp1Myst",
        "    cmpi.w  #2,d0",
        "    beq.w   .Lfp1Alien",
        "    bra.w   .Lfp1Drift",
        ".Lfp1Drift:",
        "    lea     FMRegOffsetsAlien,a1",
        "    bra.w   .Lfp1RegOK",
        ".Lfp1Alien:",
        "    cmpa.l  #(FMPatchBank+128*26),a0",
        "    bcs.w   .Lfp1Drift",
        "    adda.w  #256*26,a0          ; Exact bit-for-bit v257 WopnAlienBank",
        "    bra.w   .Lfp1RegOK",
        ".Lfp1Myst:",
        "    cmpa.l  #(FMPatchBank+128*26),a0",
        "    bcs.w   .Lfp1MystCC0",
        "    adda.w  #128*26,a0",
        "    bra.w   .Lfp1RegOK",
        ".Lfp1MystCC0:",
        "    lea     FMRegOffsetsWarp,a1",
        ".Lfp1RegOK:",
        "    moveq   #23,d2",
        ".Reg1Loop:",
        "    move.b  (a1)+,d0",
        "    add.b   d4,d0",
        "    move.b  (a0)+,d1",
        "    jsr     YMWrite1",
        "    dbf     d2,.Reg1Loop",
        "    move.b  #$B0,d0",
        "    add.b   d4,d0",
        "    move.b  (a0)+,d1",
        "    jsr     YMWrite1",
        "    move.b  #$B4,d0",
        "    add.b   d4,d0",
        "    move.b  (a0)+,d1",
        "    clr.w   d2",
        "    move.b  d4,d2",
        "    addq.w  #3,d2               ; FM channel index 3..4 (Chord 3 / Bass)",
        "    jsr     ApplyAutoVibB4      ; Apply role-varied or uniform AUTO VIBRATO bits",
        "    jsr     YMWrite1",
        "    rts",
        "",
        "YMWrite0:",
        "    move.w  #$0100,Z80_BUSREQ   ; Pause Z80 DAC loop briefly during 68000 FM register write",
        ".Bus0:",
        "    btst    #0,Z80_BUSREQ",
        "    bne.w   .Bus0",
        ".Busy0:",
        "    btst    #7,YM_A0",
        "    bne.w   .Busy0",
        "    move.b  d0,YM_A0",
        "    nop",
        "    nop",
        "    move.b  d1,YM_D0",
        ".Wait0:",
        "    btst    #7,YM_A0",
        "    bne.w   .Wait0",
        "    tst.w   RAM_PCM_ACTIVE",
        "    beq.w   .Ym0Hold",
        "    move.w  #$0000,Z80_BUSREQ",
        ".Ym0Hold:",
        "    cmpi.b  #$28,d0             ; Was this a YM2612 Key-On/Key-Off ($28) register write?",
        "    bne.w   .Ym0Ret             ; No: return immediately with zero overhead",
        "    tst.b   d1                  ; Was Ch0 ($00) just keyed off (all operator bits 7..4 == 0)?",
        "    bne.w   .Ym0Ret             ; No: return immediately",
        "    cmpi.w  #4,RAM_STEREO_MODE  ; Is STEREO PAN set to PIANO 88(1-V) (Mode 4)?",
        "    bne.w   .Ym0Ret             ; No: return immediately",
        "    moveq   #$01,d1             ; Yes: also Key-Off Ch1 ($01) Right stereo partner in lockstep!",
        "    bra.w   YMWrite0            ; Write $28 = $01 to silence Ch1 cleanly on note release",
        ".Ym0Ret:",
        "    rts                         ; Return to caller",
        "",
        "YMWrite1:",
        "    move.w  #$0100,Z80_BUSREQ",
        ".Bus1:",
        "    btst    #0,Z80_BUSREQ",
        "    bne.w   .Bus1",
        ".Busy1:",
        "    btst    #7,YM_A0",
        "    bne.w   .Busy1",
        "    move.b  d0,YM_A1",
        "    nop",
        "    nop",
        "    move.b  d1,YM_D1",
        ".Wait1:",
        "    btst    #7,YM_A0",
        "    bne.w   .Wait1",
        "    tst.w   RAM_PCM_ACTIVE",
        "    beq.w   .Ym1Hold",
        "    move.w  #$0000,Z80_BUSREQ",
        ".Ym1Hold:",
        "    rts",
        "",
        "SilencePSG:",
        "    move.b  #$9F,PSG_PORT",
        "    move.b  #$BF,PSG_PORT",
        "    move.b  #$DF,PSG_PORT",
        "    move.b  #$FF,PSG_PORT",
        "    rts",
        "",
        "; YM2612 4-Operator Register Map (26 bytes per patch: 24 op regs + $B0 Algo/FB + $B4 Stereo/LFO)",
        "FMRegOffsets:",
        "    dc.b $30,$34,$38,$3C,$40,$44,$48,$4C,$50,$54,$58,$5C",
        "    dc.b $60,$64,$68,$6C,$70,$74,$78,$7C,$80,$84,$88,$8C",
        "; WHY FMRegOffsetsWarp EXISTS:",
        "; Swapping Op 2 ($34,$44,$54,$64,$74,$84) and Op 3 ($38,$48,$58,$68,$78,$88) routes slow",
        "; modulator envelopes onto carrier slots, creating evolving 10+ second otherworldly textures.",
        "FMRegOffsetsWarp:",
        "    dc.b $30,$38,$34,$3C,$40,$48,$44,$4C,$50,$58,$54,$5C",
        "    dc.b $60,$68,$64,$6C,$70,$78,$74,$7C,$80,$88,$84,$8C",
        "; WHY FMRegOffsetsAlien EXISTS:",
        "; Swapping D2R ($70..$7C) and SL/RR ($80..$8C) reproduces the v257 Aliens/Aliens 2",
        "; deep-space sci-fi SFX timbre and long evolving release tail on demand.",
        "FMRegOffsetsAlien:",
        "    dc.b $30,$34,$38,$3C,$40,$44,$48,$4C,$50,$54,$58,$5C",
        "    dc.b $60,$64,$68,$6C,$80,$84,$88,$8C,$70,$74,$78,$7C",
        "",
        'FMPatchBank:',
        '    ; Patch 0: Thunder Force IV High-Gain Shred Lead Guitar (Algo 2, FB 7, Singing Sustain)',
        '    dc.b $71,$32,$01,$01,$16,$0E,$1A,$00,$5F,$5F,$5F,$5F',
        '    dc.b $04,$03,$02,$02,$01,$01,$01,$01,$57,$57,$57,$67,$3A,$C0',
        '    ; Patch 1: Yngwie / Baroque Scalloped Harpsichord Pluck (Algo 4, FB 6)',
        '    dc.b $71,$32,$01,$01,$19,$16,$1D,$00,$5F,$5F,$5F,$5F',
        '    dc.b $08,$07,$05,$06,$03,$02,$02,$03,$47,$47,$47,$57,$34,$C0',
        '    ; Patch 2: 1986 Judas Priest / Outrun Detuned Synth-Brass (Algo 2, FB 6, LFO)',
        '    dc.b $71,$31,$02,$01,$1A,$15,$14,$02,$9A,$96,$94,$98',
        '    dc.b $04,$03,$03,$02,$01,$01,$01,$01,$56,$56,$56,$66,$32,$C9',
        '    ; Patch 3: 1990s West Coast G-Funk Singing Sine-Whistle (Algo 7, FB 2, LFO)',
        '    dc.b $02,$04,$01,$02,$18,$1C,$28,$02,$16,$14,$1F,$18',
        '    dc.b $02,$02,$01,$01,$01,$01,$01,$01,$66,$66,$66,$76,$17,$CA',
        '    ; Patch 4: Slap & Pick Punchy FM Bass (Algo 2, FB 6)',
        '    dc.b $01,$02,$01,$01,$12,$18,$16,$00,$9F,$9F,$9F,$9F',
        '    dc.b $08,$06,$05,$04,$02,$02,$01,$02,$57,$57,$57,$67,$32,$C0',
        '    ; Patch 5: 1988 MJ Moonwalker / Dio Expressive Vox-Clav (Algo 4, FB 5, LFO)',
        '    dc.b $72,$33,$01,$01,$18,$14,$1A,$02,$5F,$5F,$5F,$5F',
        '    dc.b $05,$04,$03,$03,$02,$02,$01,$02,$57,$57,$57,$67,$2C,$C9',
        '    ; Patch 6: Cathedral Pipe Organ / Analog Harmonic Stack (Algo 7, FB 4)',
        '    dc.b $01,$02,$03,$04,$0E,$10,$14,$0A,$15,$15,$15,$15',
        '    dc.b $01,$01,$01,$01,$01,$01,$01,$01,$76,$76,$76,$76,$27,$C0',
        '    ; Patch 7: Clean Chorus Nylon Arpeggio Guitar (Algo 4, FB 3)',
        '    dc.b $71,$32,$01,$01,$20,$22,$1E,$04,$5F,$5F,$5F,$5F',
        '    dc.b $08,$07,$06,$06,$03,$02,$02,$03,$47,$47,$47,$57,$1C,$C0',
        '    ; Patch 8: Palm-Muted Heavy Rhythm Chug Guitar (Algo 3, FB 7)',
        '    dc.b $71,$31,$01,$01,$15,$13,$19,$02,$9F,$9F,$9F,$9F',
        '    dc.b $0A,$09,$08,$08,$04,$03,$03,$04,$47,$47,$47,$57,$3B,$C0',
        '    ; Patch 9: Sub-Octave Moog Bass Weight (Algo 1, FB 5)',
        '    dc.b $01,$01,$01,$01,$16,$1A,$1E,$00,$9F,$9F,$9F,$9F',
        '    dc.b $06,$05,$04,$03,$02,$02,$01,$02,$67,$67,$67,$77,$29,$C0',
        '    ; Patch 10: FM Tubular Bell / Metallic Chime (Algo 5, FB 4)',
        '    dc.b $03,$07,$01,$02,$16,$1A,$1E,$04,$5F,$5F,$5F,$5F',
        '    dc.b $07,$06,$05,$05,$03,$02,$02,$03,$47,$47,$47,$57,$25,$C0',
        '    ; Patch 11: 1980s Poly-Synth Strings Ensemble (Algo 6, FB 4, LFO)',
        '    dc.b $01,$02,$01,$02,$14,$16,$18,$06,$12,$12,$12,$12',
        '    dc.b $02,$02,$02,$02,$01,$01,$01,$01,$66,$66,$66,$66,$26,$C9',
        '',
        "    ; Patch 12: Pinch-Harmonic Metal Squeal Lead",
        "    dc.b $72,$34,$01,$01,$14,$0C,$18,$00,$5F,$5F,$5F,$5F",
        "    dc.b $03,$02,$02,$01,$01,$01,$01,$01,$57,$57,$57,$67,$3A,$C9",
        "    ; Patch 13: Fretless Singing Fusion Bass",
        "    dc.b $01,$02,$01,$01,$18,$1C,$1A,$02,$5F,$5F,$5F,$5F",
        "    dc.b $05,$04,$03,$03,$02,$02,$01,$02,$57,$57,$57,$67,$24,$C9",
        "    ; Patch 14: 12-String Acoustic Steel Guitar",
        "    dc.b $71,$32,$01,$02,$1C,$1E,$1A,$04,$9F,$9F,$9F,$9F",
        "    dc.b $09,$08,$07,$07,$03,$03,$02,$03,$47,$47,$47,$57,$2C,$C0",
        "    ; Patch 15: Gothic Cathedral Choir Pad",
        "    dc.b $01,$02,$01,$02,$16,$18,$1A,$08,$10,$10,$10,$10",
        "    dc.b $02,$02,$02,$02,$01,$01,$01,$01,$66,$66,$66,$66,$1F,$CA",
        "    ; Patch 16: Funk Clavinet Bite",
        "    dc.b $71,$33,$01,$01,$1A,$16,$1E,$02,$9F,$9F,$9F,$9F",
        "    dc.b $0B,$09,$08,$08,$04,$03,$03,$04,$47,$47,$47,$57,$33,$C0",
        "    ; Patch 17: Resonant Acid Synth Lead",
        "    dc.b $71,$31,$02,$01,$12,$10,$16,$02,$9F,$9F,$9F,$9F",
        "    dc.b $06,$05,$04,$04,$02,$02,$01,$02,$57,$57,$57,$67,$3A,$C0",
        "    ; Patch 18: Celesta / Crystal Glockenspiel",
        "    dc.b $04,$08,$01,$02,$1A,$1E,$22,$06,$9F,$9F,$9F,$9F",
        "    dc.b $08,$07,$06,$06,$03,$03,$02,$03,$47,$47,$47,$57,$15,$C0",
        "    ; Patch 19: Orchestral Horn Section Stab",
        "    dc.b $71,$31,$01,$01,$18,$14,$16,$04,$5F,$5F,$5F,$5F",
        "    dc.b $04,$03,$03,$02,$01,$01,$01,$01,$56,$56,$56,$66,$2A,$C0",
        "    ; Patch 20: Heavy Doom Fuzz Guitar",
        "    dc.b $71,$31,$01,$01,$10,$12,$14,$00,$5F,$5F,$5F,$5F",
        "    dc.b $05,$04,$03,$03,$02,$02,$01,$02,$57,$57,$57,$67,$39,$C0",
        "    ; Patch 21: Sharp Metallic Pick Bass",
        "    dc.b $01,$03,$01,$01,$14,$18,$1C,$00,$9F,$9F,$9F,$9F",
        "    dc.b $09,$07,$06,$05,$03,$02,$02,$03,$57,$57,$57,$67,$33,$C0",
        "    ; Patch 22: Warm Analog Electric Piano",
        "    dc.b $01,$02,$01,$01,$1C,$20,$1E,$04,$5F,$5F,$5F,$5F",
        "    dc.b $06,$05,$04,$04,$02,$02,$01,$02,$47,$47,$47,$57,$1C,$C9",
        "    ; Patch 23: Bright Euro-Synth Pluck",
        "    dc.b $71,$32,$02,$01,$18,$1A,$1C,$02,$9F,$9F,$9F,$9F",
        "    dc.b $0A,$08,$07,$07,$04,$03,$03,$04,$47,$47,$47,$57,$2D,$C0",
        "    ; Patch 24: Japanese Koto Pluck (Algo 4, FB 6, Crisp String Snap)",
        "    dc.b $71,$34,$01,$02,$18,$15,$1C,$00,$9F,$9F,$9F,$9F",
        "    dc.b $0A,$08,$06,$07,$04,$03,$02,$04,$47,$47,$47,$57,$34,$C0",
        "    ; Patch 25: 1980s FM Marimba (Algo 5, FB 3, Woody Mallet)",
        "    dc.b $04,$01,$01,$03,$1C,$22,$24,$04,$9F,$9F,$9F,$9F",
        "    dc.b $0C,$0A,$08,$09,$04,$03,$03,$04,$47,$47,$47,$57,$1D,$C0",
        "    ; Patch 26: Oberheim Warm Brass Pad (Algo 6, FB 5, LFO)",
        "    dc.b $71,$31,$01,$02,$16,$18,$18,$04,$14,$14,$14,$14",
        "    dc.b $03,$02,$02,$02,$01,$01,$01,$01,$66,$66,$66,$66,$2E,$C9",
        "    ; Patch 27: Talkbox / Vocal Formant Funk Lead (Algo 3, FB 7, LFO)",
        "    dc.b $72,$33,$02,$01,$14,$12,$18,$00,$5F,$5F,$5F,$5F",
        "    dc.b $05,$04,$03,$02,$01,$01,$01,$01,$57,$57,$57,$67,$3B,$C9",
        "    ; Patch 28: 808 Sub-Bass Pure Sine Weight (Algo 7, FB 2)",
        "    dc.b $01,$01,$02,$01,$24,$28,$2C,$00,$9F,$9F,$9F,$9F",
        "    dc.b $08,$07,$06,$02,$03,$02,$02,$01,$67,$67,$67,$77,$17,$C0",
        "    ; Patch 29: Gated 1980s Synth Stab (Algo 2, FB 6)",
        "    dc.b $71,$32,$02,$01,$16,$14,$18,$00,$9F,$9F,$9F,$9F",
        "    dc.b $08,$07,$06,$05,$02,$02,$01,$02,$57,$57,$57,$67,$32,$C0",
        "    ; Patch 30: Crystal Music Box (Algo 5, FB 3)",
        "    dc.b $08,$04,$01,$02,$1E,$22,$26,$06,$9F,$9F,$9F,$9F",
        "    dc.b $09,$08,$07,$06,$03,$03,$02,$03,$47,$47,$47,$57,$15,$C0",
        "    ; Patch 31: Overdriven Hammond B3 Organ (Algo 7, FB 6, LFO)",
        "    dc.b $01,$02,$03,$06,$10,$12,$14,$06,$1F,$1F,$1F,$1F",
        "    dc.b $01,$01,$01,$01,$01,$01,$01,$01,$77,$77,$77,$77,$37,$C9",
        "    ; Patch 32: 1984 Oberheim OB-Xa Jump Saw-Brass (Algo 5, FB 7, Twin-Detuned Brass Bite)",
        "    dc.b $71,$31,$01,$02,$12,$0E,$10,$00,$9C,$9A,$9B,$9D",
        "    dc.b $03,$02,$02,$01,$01,$01,$01,$01,$56,$56,$56,$66,$35,$C9",
        "    ; Patch 33: 1983 Yamaha DX7 Crystalline Tine Electric Piano (Algo 5, FB 4)",
        "    dc.b $0E,$01,$07,$01,$24,$14,$28,$00,$9F,$9F,$9F,$9F",
        "    dc.b $0B,$06,$0A,$05,$04,$02,$04,$02,$57,$47,$57,$47,$25,$C9",
        "    ; Patch 34: Moog Taurus Floor-Shaking Bass Pedal (Algo 2, FB 7, Sub-Harmonic Growl)",
        "    dc.b $01,$01,$02,$01,$10,$14,$18,$00,$9F,$9F,$9F,$9F",
        "    dc.b $05,$04,$03,$02,$01,$01,$01,$01,$67,$67,$67,$77,$3A,$C0",
        "    ; Patch 35: 1980s Fairlight Orchestral Brass/String Stab (Algo 4, FB 6)",
        "    dc.b $71,$32,$02,$01,$15,$13,$17,$02,$9F,$9F,$9F,$9F",
        "    dc.b $07,$06,$05,$05,$02,$02,$02,$03,$56,$56,$56,$66,$34,$C0",
        "    ; Patch 36: Japanese Shamisen (Algo 5, FB 6, Woody Sawari Plucked String)",
        "    dc.b $32,$01,$02,$74,$18,$0E,$13,$19,$1F,$9F,$9F,$9F",
        "    dc.b $0E,$0B,$0C,$0D,$06,$04,$05,$05,$BB,$CB,$CB,$DB,$35,$C0",
        "    ; Patch 37: Concert Baroque Harpsichord 2 (Algo 1, FB 7, 12x+1x+15x -> 1x Carrier)",
        "    dc.b $1C,$51,$3F,$71,$1E,$1B,$17,$06,$9F,$DF,$DF,$1F",
        "    dc.b $02,$01,$0E,$05,$01,$00,$02,$04,$58,$28,$68,$48,$39,$C0",
        "    ; Patch 38: Baroque Era Harpsichord 3 (Algo 1, FB 7, 6x+0.5x+10x -> 1x, AM Soundboard Shimmer)",
        "    dc.b $16,$50,$3A,$71,$21,$1D,$1D,$05,$9F,$DF,$DF,$1F",
        "    dc.b $80,$80,$00,$06,$01,$00,$01,$06,$05,$02,$06,$47,$39,$D0",
        "    ; Patch 39: Harpsichord III (Algo 1, FB 7, 0.5x Carrier + +12st Block Scaling Baseline)",
        "    dc.b $16,$50,$3A,$70,$26,$23,$21,$06,$9F,$DF,$DF,$1F",
        "    dc.b $80,$80,$00,$06,$01,$00,$01,$06,$05,$02,$06,$47,$39,$C0",
    ] + (["    dcb.b 88*26,$00 ; Reserved CC0 slots INST 40..127"] + _wopn_lines if _wopn_lines else [
        "WopnNoteOffsets: dcb.b 128,$00",
        "    ; No external .wopn bank loaded: INST 128..255 remapped to CC0 bank (0..31)",
    ]) + [
        "; ----------------------------------------------------------------------------",
        "; SECTION 4B: DUAL-TEMPERAMENT YM2612 F-NUMBER & SN76489 PSG PERIOD TABLES",
        ";   Blocks 0..3 : EQUAL 12-TET (440HZ, 432HZ, 444HZ, 415HZ)",
        ";   Blocks 4..7 : %s (440HZ, 432HZ, 444HZ, 415HZ)" % sanitize_ascii(alt_temp_desc),
        ";   Formula: FNum = round(f_note * 2^(20 - Block) / (53693175 / (7 * 144)))",
        ";   All 3 sound engines (YM2612 FM, SN76489 PSG, Z80 PCM) read this single table.",
        "; ----------------------------------------------------------------------------",
        "FNumTables:",
        "    ; 0: EQUAL 12-TET @ A=440 Hz Standard Concert Pitch",
        "    dc.w " + ",".join(str(x) for x in eq_fnum_tbls[0]),
        "    ; 1: EQUAL 12-TET @ A=432 Hz Verdi / Sabbath Warm Pitch (-31.8 cents)",
        "    dc.w " + ",".join(str(x) for x in eq_fnum_tbls[1]),
        "    ; 2: EQUAL 12-TET @ A=444 Hz Bright European Concert Pitch (+15.7 cents)",
        "    dc.w " + ",".join(str(x) for x in eq_fnum_tbls[2]),
        "    ; 3: EQUAL 12-TET @ A=415 Hz Historical Baroque Pitch (-100 cents)",
        "    dc.w " + ",".join(str(x) for x in eq_fnum_tbls[3]),
        "    ; 4: %s @ A=440 Hz (Pure 5/4 Major Thirds + 1/4-Comma Fifths)" % sanitize_ascii(alt_temp_desc),
        "    dc.w " + ",".join(str(x) for x in alt_fnum_tbls[0]),
        "    ; 5: %s @ A=432 Hz" % sanitize_ascii(alt_temp_desc),
        "    dc.w " + ",".join(str(x) for x in alt_fnum_tbls[1]),
        "    ; 6: %s @ A=444 Hz" % sanitize_ascii(alt_temp_desc),
        "    dc.w " + ",".join(str(x) for x in alt_fnum_tbls[2]),
        "    ; 7: %s @ A=415 Hz (Authentic 18th-Century French Baroque Pitch!)" % sanitize_ascii(alt_temp_desc),
        "    dc.w " + ",".join(str(x) for x in alt_fnum_tbls[3]),
        "PSGToneTables:",
        "    ; 0: EQUAL 12-TET @ A=440 Hz",
        "    dc.w " + ",".join(str(x) for x in eq_psg_tbls[0]),
        "    ; 1: EQUAL 12-TET @ A=432 Hz",
        "    dc.w " + ",".join(str(x) for x in eq_psg_tbls[1]),
        "    ; 2: EQUAL 12-TET @ A=444 Hz",
        "    dc.w " + ",".join(str(x) for x in eq_psg_tbls[2]),
        "    ; 3: EQUAL 12-TET @ A=415 Hz",
        "    dc.w " + ",".join(str(x) for x in eq_psg_tbls[3]),
        "    ; 4: %s @ A=440 Hz" % sanitize_ascii(alt_temp_desc),
        "    dc.w " + ",".join(str(x) for x in alt_psg_tbls[0]),
        "    ; 5: %s @ A=432 Hz" % sanitize_ascii(alt_temp_desc),
        "    dc.w " + ",".join(str(x) for x in alt_psg_tbls[1]),
        "    ; 6: %s @ A=444 Hz" % sanitize_ascii(alt_temp_desc),
        "    dc.w " + ",".join(str(x) for x in alt_psg_tbls[2]),
        "    ; 7: %s @ A=415 Hz" % sanitize_ascii(alt_temp_desc),
        "    dc.w " + ",".join(str(x) for x in alt_psg_tbls[3]),
        "",
        "; ----------------------------------------------------------------------------",
        "; SECTION 5: 8-BIT PCM DRUM SAMPLE DATA (256 BYTES EACH -> YM2612 $2A)",
        "; ----------------------------------------------------------------------------",
        "DACKickPCM:",
        "    dc.b $80,$88,$91,$99,$A1,$A9,$B1,$B8,$BF,$C6,$CC,$D2,$D8,$DD,$E1,$E5",
        "    dc.b $E9,$EC,$EF,$F1,$F3,$F4,$F4,$F5,$F4,$F4,$F2,$F1,$EF,$EC,$E9,$E6",
        "    dc.b $E3,$DF,$DB,$D6,$D1,$CC,$C7,$C2,$BC,$B6,$B1,$AB,$A5,$9E,$98,$92",
        "    dc.b $8C,$86,$7F,$79,$73,$6D,$68,$62,$5C,$57,$52,$4C,$48,$43,$3E,$3A",
        "    dc.b $36,$32,$2E,$2B,$28,$25,$22,$20,$1E,$1C,$1A,$19,$18,$17,$16,$16",
        "    dc.b $16,$16,$16,$17,$17,$18,$1A,$1B,$1D,$1E,$20,$22,$25,$27,$2A,$2C",
        "    dc.b $2F,$32,$35,$38,$3C,$3F,$43,$46,$4A,$4E,$51,$55,$59,$5D,$61,$64",
        "    dc.b $68,$6C,$70,$74,$78,$7C,$80,$83,$87,$8B,$8F,$92,$96,$99,$9D,$A0",
        "    dc.b $A3,$A6,$AA,$AD,$B0,$B2,$B5,$B8,$BB,$BD,$BF,$C2,$C4,$C6,$C8,$CA",
        "    dc.b $CC,$CD,$CF,$D1,$D2,$D3,$D4,$D5,$D6,$D7,$D8,$D9,$D9,$DA,$DA,$DA",
        "    dc.b $DB,$DB,$DB,$DB,$DB,$DA,$DA,$DA,$D9,$D9,$D8,$D7,$D7,$D6,$D5,$D4",
        "    dc.b $D3,$D2,$D0,$CF,$CE,$CD,$CB,$CA,$C8,$C7,$C5,$C4,$C2,$C0,$BF,$BD",
        "    dc.b $BB,$B9,$B8,$B6,$B4,$B2,$B0,$AE,$AC,$AA,$A8,$A6,$A4,$A2,$A0,$9E",
        "    dc.b $9C,$9A,$98,$96,$94,$92,$90,$8E,$8C,$8A,$89,$87,$85,$83,$81,$7F",
        "    dc.b $7D,$7B,$79,$77,$76,$74,$72,$70,$6F,$6D,$6B,$6A,$68,$66,$65,$63",
        "    dc.b $62,$60,$5F,$5D,$5C,$5A,$59,$58,$56,$55,$54,$53,$51,$50,$4F,$4E",
        "    dc.b $4D,$4C,$4B,$4A,$49,$48,$47,$46,$45,$44,$44,$43,$42,$41,$41,$40",
        "    dc.b $3F,$3F,$3E,$3E,$3D,$3D,$3C,$3C,$3B,$3B,$3B,$3A,$3A,$3A,$39,$39",
        "    dc.b $39,$39,$39,$38,$38,$38,$38,$38,$38,$38,$38,$38,$38,$38,$38,$38",
        "    dc.b $38,$39,$39,$39,$39,$39,$3A,$3A,$3A,$3A,$3B,$3B,$3B,$3C,$3C,$3C",
        "    dc.b $3D,$3D,$3E,$3E,$3F,$3F,$3F,$40,$40,$41,$41,$42,$43,$43,$44,$44",
        "    dc.b $45,$45,$46,$47,$47,$48,$48,$49,$4A,$4A,$4B,$4C,$4C,$4D,$4E,$4E",
        "    dc.b $4F,$50,$50,$51,$52,$53,$53,$54,$55,$56,$56,$57,$58,$58,$59,$5A",
        "    dc.b $5B,$5B,$5C,$5D,$5E,$5E,$5F,$60,$61,$62,$62,$63,$64,$65,$65,$66",
        "    dc.b $67,$68,$68,$69,$6A,$6B,$6B,$6C,$6D,$6E,$6E,$6F,$70,$71,$71,$72",
        "    dc.b $73,$74,$74,$75,$76,$77,$77,$78,$79,$7A,$7A,$7B,$7C,$7C,$7D,$7E",
        "    dc.b $7E,$7F,$80,$81,$81,$82,$83,$83,$84,$85,$85,$86,$86,$87,$88,$88",
        "    dc.b $89,$8A,$8A,$8B,$8B,$8C,$8D,$8D,$8E,$8E,$8F,$90,$90,$91,$91,$92",
        "    dc.b $92,$93,$93,$94,$94,$95,$96,$96,$97,$97,$98,$98,$99,$99,$99,$9A",
        "    dc.b $9A,$9B,$9B,$9C,$9C,$9D,$9D,$9D,$9E,$9E,$9F,$9F,$9F,$A0,$A0,$A1",
        "    dc.b $A1,$A1,$A2,$A2,$A2,$A3,$A3,$A3,$A4,$A4,$A4,$A5,$A5,$A5,$A6,$A6",
        "    dc.b $A6,$A6,$A7,$A7,$A7,$A7,$A8,$A8,$A8,$A8,$A9,$A9,$A9,$A9,$A9,$AA",
        "    dc.b $AA,$AA,$AA,$AA,$AA,$AB,$AB,$AB,$AB,$AB,$AB,$AB,$AC,$AC,$AC,$AC",
        "    dc.b $AC,$AC,$AC,$AC,$AC,$AC,$AD,$AD,$AD,$AD,$AD,$AD,$AD,$AD,$AD,$AD",
        "    dc.b $AD,$AD,$AD,$AD,$AD,$AD,$AD,$AD,$AD,$AD,$AD,$AD,$AD,$AD,$AD,$AD",
        "    dc.b $AD,$AC,$AC,$AC,$AC,$AC,$AC,$AC,$AC,$AC,$AC,$AC,$AB,$AB,$AB,$AB",
        "    dc.b $AB,$AB,$AB,$AA,$AA,$AA,$AA,$AA,$AA,$AA,$A9,$A9,$A9,$A9,$A9,$A8",
        "    dc.b $A8,$A8,$A8,$A8,$A7,$A7,$A7,$A7,$A6,$A6,$A6,$A6,$A6,$A5,$A5,$A5",
        "    dc.b $A5,$A4,$A4,$A4,$A4,$A3,$A3,$A3,$A2,$A2,$A2,$A2,$A1,$A1,$A1,$A0",
        "    dc.b $A0,$A0,$9F,$9F,$9F,$9F,$9E,$9E,$9E,$9D,$9D,$9D,$9C,$9C,$9C,$9B",
        "    dc.b $9B,$9B,$9A,$9A,$9A,$99,$99,$99,$98,$98,$97,$97,$97,$96,$96,$96",
        "    dc.b $95,$95,$95,$94,$94,$93,$93,$93,$92,$92,$92,$91,$91,$90,$90,$90",
        "    dc.b $8F,$8F,$8F,$8E,$8E,$8D,$8D,$8D,$8C,$8C,$8B,$8B,$8B,$8A,$8A,$89",
        "    dc.b $89,$89,$88,$88,$88,$87,$87,$86,$86,$86,$85,$85,$84,$84,$84,$83",
        "    dc.b $83,$83,$82,$82,$81,$81,$81,$80,$80,$80,$7F,$7F,$7E,$7E,$7E,$7D",
        "    dc.b $7D,$7D,$7C,$7C,$7B,$7B,$7B,$7A,$7A,$7A,$79,$79,$79,$78,$78,$78",
        "    dc.b $77,$77,$77,$76,$76,$76,$75,$75,$75,$74,$74,$74,$73,$73,$73,$72",
        "    dc.b $72,$72,$72,$71,$71,$71,$70,$70,$70,$70,$6F,$6F,$6F,$6E,$6E,$6E",
        "    dc.b $6E,$6D,$6D,$6D,$6D,$6C,$6C,$6C,$6C,$6B,$6B,$6B,$6B,$6B,$6A,$6A",
        "    dc.b $6A,$6A,$6A,$69,$69,$69,$69,$69,$68,$68,$68,$68,$68,$68,$67,$67",
        "    dc.b $67,$67,$67,$67,$67,$66,$66,$66,$66,$66,$66,$66,$66,$65,$65,$65",
        "    dc.b $65,$65,$65,$65,$65,$65,$65,$65,$65,$65,$65,$65,$64,$64,$64,$64",
        "    dc.b $64,$64,$64,$64,$64,$64,$64,$64,$64,$64,$64,$64,$64,$64,$64,$64",
        "    dc.b $65,$65,$65,$65,$65,$65,$65,$65,$65,$65,$65,$65,$65,$65,$65,$66",
        "    dc.b $66,$66,$66,$66,$66,$66,$66,$66,$67,$67,$67,$67,$67,$67,$67,$68",
        "    dc.b $68,$68,$68,$68,$68,$69,$69,$69,$69,$69,$69,$6A,$6A,$6A,$6A,$6A",
        "    dc.b $6B,$6B,$6B,$6B,$6C,$6C,$6C,$6C,$6C,$6D,$6D,$6D,$6D,$6E,$6E,$6E",
        "    dc.b $6E,$6F,$6F,$6F,$6F,$70,$70,$70,$70,$71,$71,$71,$71,$72,$72,$72",
        "    dc.b $72,$73,$73,$73,$74,$74,$74,$74,$75,$75,$75,$76,$76,$76,$76,$77",
        "    dc.b $77,$77,$78,$78,$78,$78,$79,$79,$79,$7A,$7A,$7A,$7A,$7B,$7B,$7B",
        "    dc.b $7C,$7C,$7C,$7D,$7D,$7D,$7D,$7E,$7E,$7E,$7F,$7F,$7F,$7F,$80,$80",
        "    dc.b $80,$81,$81,$81,$81,$82,$82,$82,$82,$83,$83,$83,$84,$84,$84,$84",
        "    dc.b $85,$85,$85,$85,$86,$86,$86,$86,$87,$87,$87,$87,$88,$88,$88,$88",
        "    dc.b $89,$89,$89,$89,$89,$8A,$8A,$8A,$8A,$8B,$8B,$8B,$8B,$8B,$8C,$8C",
        "DACSnarePCM:",
        "    dc.b $BD,$96,$3F,$CB,$43,$53,$D5,$B6,$7C,$56,$CB,$8E,$51,$DF,$B3,$DF",
        "    dc.b $F1,$CD,$84,$A5,$86,$C2,$F3,$94,$C6,$EB,$75,$9A,$F4,$59,$FB,$58",
        "    dc.b $8E,$AB,$77,$DB,$64,$50,$6E,$A7,$7E,$5D,$90,$52,$BD,$BB,$4A,$59",
        "    dc.b $37,$34,$71,$30,$68,$8B,$1A,$A8,$58,$24,$3F,$90,$9E,$62,$2C,$71",
        "    dc.b $2B,$7D,$16,$64,$48,$2B,$86,$A5,$26,$74,$8C,$A9,$8A,$44,$74,$59",
        "    dc.b $7E,$AE,$81,$9C,$5F,$36,$70,$58,$5D,$8D,$48,$A0,$5C,$8F,$7B,$88",
        "    dc.b $D7,$7B,$D8,$67,$CB,$8F,$D4,$7F,$B6,$72,$BD,$C6,$9C,$AA,$A6,$91",
        "    dc.b $72,$64,$D0,$A1,$92,$56,$5A,$C3,$8F,$AB,$A1,$9D,$AE,$85,$C1,$8E",
        "    dc.b $4F,$A6,$89,$A2,$7D,$B1,$75,$3A,$6E,$77,$2A,$35,$25,$5D,$92,$33",
        "    dc.b $50,$37,$56,$43,$35,$5F,$77,$86,$1F,$2C,$34,$46,$36,$2E,$67,$29",
        "    dc.b $7A,$A8,$83,$99,$9B,$6D,$74,$52,$70,$73,$44,$53,$6A,$6B,$54,$98",
        "    dc.b $96,$70,$93,$71,$86,$CF,$92,$89,$C3,$90,$9A,$BE,$B4,$D7,$BB,$B3",
        "    dc.b $A8,$AD,$AB,$B3,$D1,$97,$D1,$C1,$61,$61,$B6,$B9,$AF,$6A,$7D,$6C",
        "    dc.b $68,$9D,$65,$7D,$6A,$73,$7E,$88,$68,$A5,$61,$58,$94,$69,$5B,$3C",
        "    dc.b $7F,$96,$64,$3D,$3D,$46,$82,$7B,$60,$6B,$7A,$4A,$8C,$8B,$52,$86",
        "    dc.b $81,$80,$70,$7C,$75,$4D,$4C,$95,$66,$7A,$64,$86,$A1,$78,$A0,$AF",
        "    dc.b $6A,$A9,$90,$77,$B4,$67,$63,$5E,$8A,$B5,$87,$76,$91,$9F,$AD,$B6",
        "    dc.b $BE,$86,$88,$98,$B1,$7B,$6E,$6A,$95,$AA,$BB,$BE,$B5,$91,$A4,$B5",
        "    dc.b $82,$7A,$6D,$A4,$A0,$5C,$AD,$7E,$75,$6A,$78,$6D,$6B,$7F,$70,$81",
        "    dc.b $96,$98,$54,$57,$67,$7E,$86,$6C,$56,$49,$5D,$42,$75,$8E,$59,$74",
        "    dc.b $64,$5A,$86,$41,$68,$90,$6F,$69,$8B,$5D,$8C,$89,$92,$5D,$99,$9C",
        "    dc.b $81,$A3,$82,$79,$62,$97,$8D,$A5,$A8,$96,$83,$B1,$A5,$70,$6C,$B0",
        "    dc.b $A2,$9C,$8A,$87,$8B,$81,$9C,$B9,$A9,$B9,$A0,$97,$A9,$9F,$81,$AD",
        "    dc.b $92,$A3,$A1,$AC,$8E,$A8,$85,$A6,$A2,$A5,$97,$97,$72,$A3,$86,$63",
        "    dc.b $90,$96,$8A,$80,$8E,$6B,$7D,$55,$8A,$84,$70,$7A,$6B,$84,$5B,$77",
        "    dc.b $7D,$63,$7D,$4E,$72,$59,$63,$83,$8E,$52,$86,$82,$8E,$6F,$7D,$6F",
        "    dc.b $6E,$88,$76,$92,$87,$7D,$6F,$86,$85,$77,$7F,$63,$84,$9B,$85,$93",
        "    dc.b $83,$75,$86,$9A,$A8,$93,$9B,$82,$89,$A5,$8A,$8F,$99,$7D,$94,$8D",
        "    dc.b $78,$9E,$84,$88,$7F,$8F,$8A,$93,$73,$A2,$8C,$8F,$84,$84,$8C,$82",
        "    dc.b $92,$88,$73,$78,$63,$93,$61,$71,$6D,$68,$6B,$64,$96,$5D,$8F,$58",
        "    dc.b $5E,$73,$6D,$69,$70,$89,$7F,$85,$60,$7E,$5F,$6B,$7D,$86,$7D,$6C",
        "    dc.b $61,$6B,$6F,$77,$76,$91,$87,$61,$91,$84,$8B,$6C,$7A,$92,$86,$7F",
        "    dc.b $6A,$79,$9C,$93,$89,$8A,$7E,$77,$80,$6D,$9D,$93,$7B,$7A,$7C,$82",
        "    dc.b $7F,$9A,$8D,$89,$8E,$A2,$72,$7D,$8D,$A1,$77,$9E,$71,$9D,$97,$86",
        "    dc.b $9B,$6E,$8D,$77,$98,$9A,$6A,$6F,$72,$97,$93,$81,$7E,$63,$7E,$76",
        "    dc.b $7D,$64,$63,$69,$61,$66,$7E,$69,$5F,$78,$77,$78,$62,$65,$71,$73",
        "    dc.b $89,$7A,$6D,$88,$72,$68,$7E,$84,$65,$66,$7C,$84,$64,$6C,$74,$6A",
        "    dc.b $71,$6F,$8E,$8B,$87,$97,$8C,$8A,$94,$87,$9A,$76,$75,$72,$9D,$87",
        "    dc.b $9B,$97,$78,$8C,$89,$83,$93,$78,$99,$8D,$8E,$89,$84,$92,$7A,$89",
        "    dc.b $9B,$94,$8A,$85,$82,$86,$7C,$8D,$70,$77,$75,$81,$87,$71,$7B,$6C",
        "    dc.b $8E,$8A,$8D,$7E,$7B,$8D,$6A,$74,$71,$74,$8B,$86,$85,$73,$79,$8B",
        "    dc.b $83,$7A,$81,$7C,$7C,$88,$74,$6F,$73,$80,$67,$7F,$8B,$77,$68,$71",
        "    dc.b $68,$8D,$85,$7E,$78,$6E,$70,$76,$79,$7E,$85,$80,$7B,$71,$81,$8C",
        "    dc.b $92,$8B,$8F,$82,$8E,$93,$97,$8A,$75,$84,$95,$8B,$78,$93,$8B,$8E",
        "    dc.b $7A,$94,$7B,$8C,$92,$89,$8E,$84,$96,$82,$90,$92,$7F,$7E,$72,$7F",
        "    dc.b $71,$91,$84,$89,$85,$72,$8C,$74,$7E,$8A,$88,$83,$77,$83,$84,$7E",
        "    dc.b $7F,$71,$6C,$78,$6E,$7D,$74,$6F,$7F,$72,$89,$6A,$84,$71,$81,$6B",
        "    dc.b $74,$79,$74,$6D,$87,$86,$86,$7B,$86,$75,$74,$83,$81,$77,$73,$80",
        "    dc.b $72,$82,$8F,$91,$92,$7B,$89,$8A,$8D,$8D,$89,$76,$88,$8B,$79,$85",
        "    dc.b $85,$84,$7A,$80,$82,$93,$8F,$91,$8A,$8E,$78,$8B,$7A,$83,$8F,$7C",
        "    dc.b $86,$81,$76,$73,$77,$76,$82,$76,$78,$7B,$8A,$78,$76,$8B,$82,$74",
        "    dc.b $7C,$87,$86,$7E,$86,$89,$72,$7B,$72,$88,$7D,$70,$85,$6E,$86,$87",
        "    dc.b $79,$82,$84,$79,$79,$85,$86,$75,$79,$73,$7B,$7C,$87,$7D,$73,$8A",
        "    dc.b $72,$7B,$88,$7E,$82,$74,$8D,$7C,$85,$7D,$80,$79,$7F,$81,$88,$80",
        "    dc.b $81,$88,$87,$7B,$78,$86,$8B,$90,$89,$89,$7E,$84,$79,$83,$87,$84",
        "    dc.b $7D,$7A,$80,$89,$88,$7C,$84,$79,$7E,$8C,$8C,$75,$76,$77,$7B,$85",
        "    dc.b $7E,$88,$88,$7B,$83,$7F,$7A,$78,$82,$81,$76,$7A,$82,$7C,$77,$71",
        "    dc.b $7A,$84,$7D,$86,$83,$77,$78,$84,$7B,$73,$78,$86,$76,$7B,$7E,$82",
        "    dc.b $74,$87,$7F,$85,$78,$77,$83,$87,$77,$78,$89,$7E,$79,$86,$89,$89",
        "    dc.b $7B,$7E,$87,$7B,$87,$7A,$80,$7F,$7B,$7C,$89,$87,$8A,$80,$7E,$84",
        "    dc.b $88,$8D,$7B,$8A,$7A,$8B,$84,$7C,$86,$83,$7C,$86,$81,$7A,$88,$78",
        "    dc.b $7B,$7C,$7F,$88,$80,$80,$81,$78,$7B,$83,$7B,$7B,$7A,$7B,$85,$84",
        "    dc.b $78,$74,$79,$84,$7A,$76,$7D,$82,$7B,$7D,$85,$83,$7D,$79,$82,$78",
        "    dc.b $7D,$82,$80,$7B,$7E,$7B,$80,$7F,$85,$81,$7B,$86,$83,$7F,$86,$81",
        "",
        "; ----------------------------------------------------------------------------",
        "; SECTION 5B: PITCHED PCM WAVETABLE SYNTH ENGINE & 8 CC0 256-BYTE WAVETABLES",
        ";   NTSC Scanline Sync: Step_4 = FNum[RAM_TUNING_IDX] * 3040 / 7 (440/432/444/415Hz)",
        "; ----------------------------------------------------------------------------",
        "TriggerPCMWave:",
        "    tst.w   RAM_PCM_ACTIVE          ; Already sounding? Update pitch seamlessly without DAC chop!",
        "    bne.w   RefreshPCMPitch",
        "    clr.l   RAM_PCM_POS             ; Reset phase accumulator to 0 on fresh attack from silence",
        "    jsr     RefreshPCMPitch         ; Compute exact 16.16 phase step from RAM_SLIDE_CUR & Hz",
        "    bra.w   EnablePCMDAC            ; Enable YM2612 DAC & sync active=1 to Z80 (no fallthrough!)",
        "",
        "ApplyPCMPrioTriple:",
        "    ; WHY THIS EXISTS: In [TRIPL]/[TRPL+], players overlap keys when moving across a scale.",
        "    ; Releasing Voice 0 while still holding Voice 1 previously muted [PCM] or scanned 0..8 instead",
        "    ; of the newest finger. This routes [TRIPL]/[TRPL+] through RAM_PCM_NOTE_PRIO & RAM_PCM_OCT",
        "    ; so [PCM] stays in unison/octave lock with the active FM voices and falls back cleanly.",
        "    move.w  RAM_LIVE_OCT,-(sp)",
        "    move.w  RAM_PCM_OCT,RAM_LIVE_OCT",
        "    jsr     ApplyPCMPrioPoly",
        "    move.w  (sp)+,RAM_LIVE_OCT",
        "    rts",
        "",
        "ApplyPCMPrioPoly:",
        "    ; Picks active [PCM] note in [POLY] mode using RAM_PCM_NOTE_PRIO (0=Last, 1=High, 2=Low, 3=First)",
        "    move.w  RAM_ACTIVE_MASK,d0",
        "    beq.w   .AppOff",
        "    clr.w   d4",
        "    move.w  RAM_PAD1_6CUR,d0",
        "    btst    #2,d0",
        "    beq.w   .Ap1",
        "    bset    #0,d4",
        ".Ap1:",
        "    btst    #1,d0",
        "    beq.w   .Ap2",
        "    bset    #1,d4",
        ".Ap2:",
        "    btst    #0,d0",
        "    beq.w   .Ap3",
        "    bset    #2,d4",
        ".Ap3:",
        "    move.w  RAM_PAD2_CUR,d0",
        "    btst    #6,d0",
        "    beq.w   .Ap4",
        "    bset    #3,d4",
        ".Ap4:",
        "    btst    #4,d0",
        "    beq.w   .Ap5",
        "    bset    #4,d4",
        ".Ap5:",
        "    btst    #5,d0",
        "    beq.w   .Ap6",
        "    bset    #5,d4",
        ".Ap6:",
        "    move.w  RAM_PAD2_6CUR,d0",
        "    btst    #2,d0",
        "    beq.w   .Ap7",
        "    bset    #6,d4",
        ".Ap7:",
        "    btst    #1,d0",
        "    beq.w   .Ap8",
        "    bset    #7,d4",
        ".Ap8:",
        "    btst    #0,d0",
        "    beq.w   .ApChkP1ABC",
        "    bset    #8,d4",
        ".ApChkP1ABC:",
        "    tst.w   RAM_P1_ABC_NOTES",
        "    beq.w   .ApPick",
        "    move.w  RAM_PAD_CUR,d0",
        "    btst    #6,d0               ; Pad 1 A -> Bit 9",
        "    beq.w   .ApNoA",
        "    bset    #9,d4",
        ".ApNoA:",
        "    btst    #4,d0               ; Pad 1 B -> Bit 10",
        "    beq.w   .ApNoB",
        "    bset    #10,d4",
        ".ApNoB:",
        "    btst    #5,d0               ; Pad 1 C -> Bit 11",
        "    beq.w   .ApPick",
        "    bset    #11,d4",
        ".ApPick:",
        "    clr.w   d5",
        "    jsr     SelectMonoBtnByPrio",
        "    tst.w   d6",
        "    bmi.w   .AppOff",
        "    jsr     CalcScaleDegreePitch",
        "    move.w  d4,RAM_SLIDE_CUR",
        "    bra.w   TriggerPCMWave",
        ".AppOff:",
        "    clr.w   RAM_PCM_ACTIVE",
        "    move.w  #$FFFF,RAM_PCM_LAST_BTN",
        "    bra.w   SyncPCMToZ80",
        "",
        "SelectMonoBtnByPrio:",
        "    ; Inputs: d4 = held 9-bit mask, d5 = newly pressed 9-bit mask; Output: d6 = chosen btn (0..8 or -1)",
        "    move.w  RAM_PCM_NOTE_PRIO,d0",
        "    cmpi.w  #1,d0",
        "    beq.w   .PrioHigh",
        "    cmpi.w  #2,d0",
        "    beq.w   .PrioLow",
        "    cmpi.w  #3,d0",
        "    beq.w   .PrioFirst",
        "    ; Mode 0 (Default): Last-Note Priority (newest pressed wins; falls back to remaining held note on release)",
        "    tst.w   d5",
        "    beq.w   .LastChkHeld",
        "    moveq   #11,d6",
        ".LastNewLp:",
        "    btst    d6,d5",
        "    bne.w   .LastSave",
        "    dbf     d6,.LastNewLp",
        ".LastChkHeld:",
        "    move.w  RAM_PCM_LAST_BTN,d6",
        "    bmi.w   .LastScanFallback",
        "    btst    d6,d4",
        "    bne.w   .PrioRet",
        ".LastScanFallback:",
        "    moveq   #11,d6",
        ".LastFbLp:",
        "    btst    d6,d4",
        "    bne.w   .LastSave",
        "    dbf     d6,.LastFbLp",
        "    move.w  #$FFFF,d6",
        "    rts",
        ".LastSave:",
        "    move.w  d6,RAM_PCM_LAST_BTN",
        "    rts",
        ".PrioHigh:",
        "    lea     PitchRankToBtn,a1",
        "    moveq   #11,d2",
        ".HighLp:",
        "    moveq   #0,d6",
        "    move.b  0(a1,d2.w),d6",
        "    btst    d6,d4",
        "    bne.w   .PrioRet",
        "    dbf     d2,.HighLp",
        "    move.w  #$FFFF,d6",
        "    rts",
        ".PrioLow:",
        "    lea     PitchRankToBtn,a1",
        "    clr.w   d2",
        ".LowLp:",
        "    moveq   #0,d6",
        "    move.b  0(a1,d2.w),d6",
        "    btst    d6,d4",
        "    bne.w   .PrioRet",
        "    addq.w  #1,d2",
        "    cmpi.w  #12,d2",
        "    blt.w   .LowLp",
        "    move.w  #$FFFF,d6",
        "    rts",
        ".PrioFirst:",
        "    move.w  RAM_LIVE_BTN,d6",
        "    bmi.w   .PrioLow",
        "    btst    d6,d4",
        "    bne.w   .PrioRet",
        "    bra.w   .PrioLow",
        ".PrioRet:",
        "    rts",
        "",
        "EnablePCMDAC:",
        "    move.b  #$2B,d0                 ; YM2612 $2B = $80 enables Ch6 8-bit PCM DAC output",
        "    move.b  #$80,d1",
        "    jsr     YMWrite0",
        "    move.w  #1,RAM_PCM_ACTIVE",
        "    jsr     SyncPCMToZ80        ; Push wave ID, 16-bit phase step & active=1 to Z80 SRAM",
        "    rts",
        "TriggerPCMWaveSlot:",
        "    jsr     CalcPCMWaveSlot         ; Compute step using saved RAM_PCM_OCT for Triple modes",
        "    clr.l   RAM_PCM_POS",
        "    bra.w   EnablePCMDAC",
        "CalcPCMWaveSlot:",
        "    move.w  RAM_LIVE_OCT,-(sp)",
        "    move.w  RAM_PCM_OCT,RAM_LIVE_OCT",
        "    jsr     CalcScaleDegreePitch",
        "    move.w  (sp)+,RAM_LIVE_OCT",
        "    move.w  d4,RAM_SLIDE_CUR+4      ; Save [PCM] slot pitch so bends/delays never jump to [GTR] octave!",
        "    bra.w   SetPCMStepGlobal",
        "RefreshPCMPitch:",
        "    cmpi.w  #7,RAM_ARTIC_MODE",
        "    blt.w   .RppSingle",
        "    move.w  RAM_SLIDE_CUR+4,d4      ; In [TRIPL]/[TRPL+]/[T+ARP], read dedicated [PCM] pitch slot",
        "    bpl.w   SetPCMStepGlobal",
        ".RppSingle:",
        "    move.w  RAM_SLIDE_CUR,d4",
        "    bpl.w   SetPCMStepGlobal",
        "    move.w  RAM_SLIDE_CUR+2,d4",
        "    bmi.w   PcmStepDone",
        "SetPCMStepGlobal:",
        "    add.w   RAM_BEND_OFFSET,d4      ; Track live B / C / Mode whammy bends",
        "    bpl.w   .PcmPosOK",
        "    clr.w   d4",
        ".PcmPosOK:",
        "    move.w  d4,d0",
        "    lsr.w   #4,d0                   ; d0 = integer semitone",
        "    move.w  d4,d1",
        "    andi.w  #$000F,d1               ; d1 = fractional 1/16th semitone bend",
        "    clr.w   d2",
        ".PcmBlkLp:",
        "    cmpi.w  #12,d0",
        "    blt.w   .PcmGotBlk",
        "    subi.w  #12,d0",
        "    addq.w  #1,d2",
        "    bra.w   .PcmBlkLp",
        ".PcmGotBlk:",
        "    lea     RAM_ROT_FNUM,a5     ; Cached 13-word FNum table (C..C') for active Hz & rotation",
        "    add.w   d0,d0",
        "    move.w  (a5,d0.w),d3",
        "    move.w  2(a5,d0.w),d0",
        "    sub.w   d3,d0",
        "    mulu.w  d1,d0",
        "    lsr.w   #4,d0",
        "    add.w   d0,d3                   ; d3 = interpolated YM2612 F-Number",
        "    ; ARCHITECTURE NOTE (Z80 WAVETABLE CONCERT-PITCH LOCK):",
        "    ; Each 1,024-byte PCM wavetable stores 4 full cycles (256 samples/cycle = 16,384 6.10 phase ticks).",
        "    ; Multiply YM2612 F-Number by RAM_PCM_TUNE_K (NTSC=206, PAL=208) and shift right 8 bits (/ 256):",
        "    ;   step_Block4 = (FNum * RAM_PCM_TUNE_K) >> 8",
        "    ; Lingot-verified at K=206 on NTSC: C4 (FNum=644) -> 262.02 Hz, locking [PCM] in unison with [GTR]/[PNO]",
        "    ; across all four concert tunings (440HZ, 432HZ, 444HZ, 415HZ) and power-of-2 octave shifts.",
        "    mulu.w  RAM_PCM_TUNE_K,d3       ; Multiply F-Number by runtime K (NTSC=206, PAL=208)",
        "    lsr.l   #8,d3                   ; Divide by 256 for 1/256 sub-cent step precision",
        "    subq.w  #4,d2",
        "    beq.w   .SavePcmStep",
        "    bgt.w   .ShiftPcmUp",
        "    neg.w   d2",
        "    lsr.l   d2,d3                   ; Halve step per octave below Block 4",
        "    bra.w   .SavePcmStep",
        ".ShiftPcmUp:",
        "    lsl.l   d2,d3                   ; Double step per octave above Block 4",
        ".SavePcmStep:",
        "    move.l  d3,RAM_PCM_STEP",
        "    jsr     SyncPCMToZ80        ; Live-update Z80 pitch on bends/whammy/Hz changes",
        "PcmStepDone:",
        "    rts",
        "PCMDlyPatchMap:",
        "    ; Matched FM echo patches for WAV 00..07 when RAM_PCM_DLY_MODE == 1:",
        "    ; 00:Choir->15, 01:Bell->10, 02:SuperSaw->2, 03:Vox->27, 04:PWM->17, 05:OrchHit->19, 06:Clav->16, 07:Sub->28",
        "    dc.b 15,10,2,27,17,19,16,28",
        "    even",
        "PCMWaveNames:",
        "    dc.b 'WAV 00: FAIRLIGHT CHOIR '",
        "    dc.b 'WAV 01: PPG BELL WAVE   '",
        "    dc.b 'WAV 02: SUPER SAW STACK '",
        "    dc.b 'WAV 03: VOX FORMANT AAH '",
        "    dc.b 'WAV 04: ANALOG PWM LEAD '",
        "    dc.b 'WAV 05: ORCHESTRA HIT   '",
        "    dc.b 'WAV 06: FM METALLIC CLAV'",
        "    dc.b 'WAV 07: SUB OCTAVE SINE '",
        "    even",
        "    cnop 0,$2000            ; Align 8KB PCMWaveBank so DE+HL never crosses a $8000 Z80 bank boundary",
        "PCMWaveBank:",
        "    ; WAV 00: FAIRLIGHT CHOIR (1,024-byte 4-cycle full-scale $02..$FD PCM wavetable)",
        "    dc.b $92,$9B,$A3,$AB,$B2,$BA,$C1,$C7,$CD,$D3,$D8,$DD,$E1,$E4,$E7,$EA",
        "    dc.b $EC,$EE,$EF,$F0,$F1,$F1,$F1,$F0,$F0,$EF,$EE,$ED,$EB,$EA,$E9,$E7",
        "    dc.b $E6,$E5,$E3,$E2,$E1,$E0,$DF,$DE,$DD,$DC,$DC,$DB,$DA,$DA,$D9,$D9",
        "    dc.b $D8,$D7,$D6,$D5,$D4,$D3,$D2,$D0,$CF,$CD,$CA,$C8,$C6,$C3,$C0,$BD",
        "    dc.b $BA,$B6,$B3,$B0,$AC,$A9,$A5,$A2,$9E,$9B,$98,$95,$92,$90,$8E,$8C",
        "    dc.b $8B,$89,$89,$88,$88,$88,$89,$8A,$8B,$8D,$8F,$91,$94,$96,$99,$9C",
        "    dc.b $9F,$A2,$A5,$A8,$AB,$AE,$B0,$B3,$B5,$B6,$B8,$B9,$B9,$BA,$B9,$B9",
        "    dc.b $B8,$B6,$B5,$B2,$B0,$AD,$AA,$A6,$A2,$9E,$9A,$95,$91,$8C,$88,$83",
        "    dc.b $7F,$7A,$76,$72,$6F,$6B,$68,$65,$63,$61,$5F,$5D,$5C,$5B,$5B,$5B",
        "    dc.b $5B,$5C,$5D,$5D,$5F,$60,$61,$63,$65,$66,$68,$69,$6A,$6C,$6D,$6E",
        "    dc.b $6E,$6F,$6F,$6F,$6E,$6E,$6D,$6B,$6A,$68,$66,$64,$62,$60,$5D,$5A",
        "    dc.b $57,$55,$52,$4F,$4C,$49,$47,$44,$42,$40,$3E,$3C,$3A,$39,$37,$36",
        "    dc.b $35,$34,$34,$33,$33,$32,$32,$32,$32,$32,$31,$31,$31,$30,$30,$2F",
        "    dc.b $2E,$2D,$2B,$2A,$28,$27,$25,$23,$20,$1E,$1B,$19,$16,$14,$11,$0F",
        "    dc.b $0D,$0B,$09,$07,$06,$05,$04,$04,$04,$05,$06,$08,$0A,$0D,$10,$14",
        "    dc.b $19,$1E,$23,$29,$30,$37,$3E,$46,$4E,$56,$5E,$67,$70,$78,$81,$8A",
        "    dc.b $93,$9B,$A3,$AB,$B3,$BA,$C1,$C7,$CE,$D3,$D8,$DD,$E1,$E5,$E8,$EA",
        "    dc.b $ED,$EE,$F0,$F1,$F1,$F1,$F1,$F1,$F0,$EF,$EE,$ED,$EC,$EA,$E9,$E8",
        "    dc.b $E6,$E5,$E4,$E2,$E1,$E0,$DF,$DE,$DD,$DD,$DC,$DB,$DB,$DA,$D9,$D9",
        "    dc.b $D8,$D7,$D7,$D6,$D5,$D3,$D2,$D0,$CF,$CD,$CA,$C8,$C6,$C3,$C0,$BD",
        "    dc.b $BA,$B6,$B3,$B0,$AC,$A8,$A5,$A2,$9E,$9B,$98,$95,$92,$90,$8E,$8C",
        "    dc.b $8A,$89,$88,$88,$88,$88,$89,$8A,$8B,$8D,$8F,$91,$94,$96,$99,$9C",
        "    dc.b $9F,$A2,$A5,$A8,$AB,$AD,$B0,$B2,$B4,$B6,$B7,$B8,$B9,$B9,$B9,$B9",
        "    dc.b $B8,$B6,$B4,$B2,$AF,$AC,$A9,$A6,$A2,$9E,$99,$95,$90,$8C,$87,$83",
        "    dc.b $7E,$7A,$76,$72,$6E,$6B,$68,$65,$62,$60,$5E,$5D,$5C,$5B,$5B,$5B",
        "    dc.b $5B,$5B,$5C,$5D,$5E,$60,$61,$63,$64,$66,$67,$69,$6A,$6B,$6C,$6D",
        "    dc.b $6E,$6E,$6F,$6E,$6E,$6D,$6C,$6B,$6A,$68,$66,$64,$62,$5F,$5D,$5A",
        "    dc.b $57,$54,$52,$4F,$4C,$49,$47,$44,$42,$40,$3E,$3C,$3A,$39,$37,$36",
        "    dc.b $35,$34,$34,$33,$33,$32,$32,$32,$32,$32,$31,$31,$31,$30,$30,$2F",
        "    dc.b $2E,$2D,$2C,$2A,$29,$27,$25,$23,$20,$1E,$1C,$19,$17,$14,$12,$0F",
        "    dc.b $0D,$0B,$09,$07,$06,$05,$04,$04,$05,$05,$07,$08,$0B,$0D,$11,$15",
        "    dc.b $19,$1E,$24,$2A,$30,$37,$3E,$46,$4E,$56,$5F,$67,$70,$79,$82,$8A",
        "    dc.b $93,$9B,$A4,$AB,$B3,$BA,$C1,$C8,$CE,$D3,$D9,$DD,$E1,$E5,$E8,$EB",
        "    dc.b $ED,$EF,$F0,$F1,$F1,$F2,$F1,$F1,$F0,$EF,$EE,$ED,$EC,$EB,$E9,$E8",
        "    dc.b $E6,$E5,$E4,$E3,$E1,$E0,$DF,$DE,$DE,$DD,$DC,$DB,$DB,$DA,$DA,$D9",
        "    dc.b $D8,$D7,$D7,$D6,$D5,$D3,$D2,$D0,$CF,$CD,$CB,$C8,$C6,$C3,$C0,$BD",
        "    dc.b $BA,$B6,$B3,$B0,$AC,$A8,$A5,$A1,$9E,$9B,$98,$95,$92,$90,$8E,$8C",
        "    dc.b $8A,$89,$88,$88,$88,$88,$89,$8A,$8B,$8D,$8F,$91,$93,$96,$99,$9C",
        "    dc.b $9F,$A2,$A5,$A8,$AA,$AD,$B0,$B2,$B4,$B6,$B7,$B8,$B9,$B9,$B9,$B8",
        "    dc.b $B7,$B6,$B4,$B2,$AF,$AC,$A9,$A5,$A1,$9D,$99,$95,$90,$8C,$87,$82",
        "    dc.b $7E,$7A,$76,$72,$6E,$6A,$67,$64,$62,$60,$5E,$5D,$5C,$5B,$5A,$5A",
        "    dc.b $5B,$5B,$5C,$5D,$5E,$5F,$61,$62,$64,$66,$67,$69,$6A,$6B,$6C,$6D",
        "    dc.b $6E,$6E,$6E,$6E,$6E,$6D,$6C,$6B,$6A,$68,$66,$64,$62,$5F,$5D,$5A",
        "    dc.b $57,$54,$52,$4F,$4C,$49,$47,$44,$42,$40,$3E,$3C,$3A,$39,$37,$36",
        "    dc.b $35,$34,$34,$33,$33,$33,$32,$32,$32,$32,$32,$31,$31,$30,$30,$2F",
        "    dc.b $2E,$2D,$2C,$2A,$29,$27,$25,$23,$21,$1E,$1C,$19,$17,$14,$12,$0F",
        "    dc.b $0D,$0B,$09,$08,$06,$05,$05,$05,$05,$06,$07,$09,$0B,$0E,$11,$15",
        "    dc.b $19,$1E,$24,$2A,$30,$37,$3F,$46,$4E,$57,$5F,$68,$70,$79,$82,$8B",
        "    dc.b $93,$9C,$A4,$AC,$B3,$BB,$C2,$C8,$CE,$D4,$D9,$DE,$E2,$E5,$E8,$EB",
        "    dc.b $ED,$EF,$F0,$F1,$F2,$F2,$F2,$F1,$F1,$F0,$EF,$ED,$EC,$EB,$E9,$E8",
        "    dc.b $E7,$E5,$E4,$E3,$E2,$E0,$DF,$DF,$DE,$DD,$DC,$DC,$DB,$DA,$DA,$D9",
        "    dc.b $D8,$D8,$D7,$D6,$D5,$D3,$D2,$D0,$CF,$CD,$CB,$C8,$C6,$C3,$C0,$BD",
        "    dc.b $BA,$B6,$B3,$AF,$AC,$A8,$A5,$A1,$9E,$9B,$98,$95,$92,$90,$8D,$8C",
        "    dc.b $8A,$89,$88,$88,$88,$88,$88,$89,$8B,$8C,$8E,$91,$93,$96,$98,$9B",
        "    dc.b $9E,$A1,$A4,$A7,$AA,$AD,$AF,$B2,$B4,$B5,$B7,$B8,$B8,$B9,$B8,$B8",
        "    dc.b $B7,$B5,$B4,$B1,$AF,$AC,$A8,$A5,$A1,$9D,$99,$94,$90,$8B,$87,$82",
        "    dc.b $7E,$79,$75,$71,$6E,$6A,$67,$64,$62,$5F,$5E,$5C,$5B,$5A,$5A,$5A",
        "    dc.b $5A,$5B,$5C,$5D,$5E,$5F,$61,$62,$64,$65,$67,$68,$6A,$6B,$6C,$6D",
        "    dc.b $6D,$6E,$6E,$6E,$6E,$6D,$6C,$6B,$6A,$68,$66,$64,$62,$5F,$5D,$5A",
        "    dc.b $57,$54,$51,$4F,$4C,$49,$47,$44,$42,$40,$3E,$3C,$3A,$39,$37,$36",
        "    dc.b $35,$34,$34,$33,$33,$33,$32,$32,$32,$32,$32,$31,$31,$31,$30,$2F",
        "    dc.b $2E,$2D,$2C,$2B,$29,$27,$25,$23,$21,$1F,$1C,$1A,$17,$15,$12,$10",
        "    dc.b $0E,$0B,$0A,$08,$07,$06,$05,$05,$05,$06,$07,$09,$0B,$0E,$11,$15",
        "    dc.b $1A,$1F,$24,$2A,$31,$38,$3F,$47,$4F,$57,$5F,$68,$71,$7A,$82,$8B",
        "    ; WAV 01: PPG BELL WAVE (1,024-byte 4-cycle full-scale $02..$FD PCM wavetable)",
        "    dc.b $80,$8E,$9C,$A9,$B5,$C1,$CC,$D5,$DE,$E5,$EA,$EF,$F1,$F3,$F3,$F2",
        "    dc.b $F1,$EE,$EB,$E8,$E4,$E0,$DC,$D9,$D6,$D4,$D3,$D2,$D2,$D3,$D4,$D7",
        "    dc.b $DA,$DD,$E1,$E6,$EA,$EE,$F2,$F5,$F8,$FA,$FB,$FB,$FA,$F7,$F4,$EF",
        "    dc.b $E9,$E3,$DB,$D2,$C9,$BF,$B6,$AC,$A2,$99,$90,$88,$82,$7C,$77,$74",
        "    dc.b $73,$72,$74,$76,$7A,$7F,$85,$8B,$93,$9B,$A3,$AB,$B3,$BB,$C2,$C8",
        "    dc.b $CD,$D2,$D5,$D7,$D9,$D9,$D8,$D6,$D3,$D0,$CC,$C8,$C3,$BE,$BA,$B6",
        "    dc.b $B2,$AF,$AD,$AC,$AB,$AB,$AD,$AF,$B2,$B5,$BA,$BE,$C3,$C8,$CD,$D1",
        "    dc.b $D5,$D8,$DA,$DB,$DC,$DA,$D8,$D4,$CF,$C8,$C1,$B8,$AE,$A3,$98,$8C",
        "    dc.b $80,$74,$69,$5D,$53,$49,$40,$38,$32,$2C,$29,$26,$25,$25,$26,$28",
        "    dc.b $2C,$2F,$34,$39,$3D,$42,$47,$4B,$4E,$51,$53,$55,$55,$54,$53,$51",
        "    dc.b $4E,$4A,$46,$42,$3D,$38,$34,$30,$2C,$2A,$28,$27,$27,$28,$2A,$2E",
        "    dc.b $32,$38,$3E,$45,$4D,$55,$5D,$65,$6D,$74,$7B,$81,$86,$89,$8C,$8D",
        "    dc.b $8D,$8B,$88,$84,$7E,$77,$6F,$67,$5D,$54,$4A,$40,$36,$2D,$25,$1D",
        "    dc.b $16,$10,$0C,$08,$06,$05,$05,$06,$08,$0B,$0E,$12,$16,$1A,$1F,$23",
        "    dc.b $26,$29,$2C,$2D,$2E,$2E,$2E,$2C,$2A,$27,$24,$20,$1D,$19,$15,$12",
        "    dc.b $10,$0E,$0D,$0E,$0F,$12,$16,$1C,$23,$2B,$35,$3F,$4B,$58,$65,$73",
        "    dc.b $81,$8F,$9C,$A9,$B6,$C2,$CC,$D6,$DE,$E5,$EB,$EF,$F2,$F3,$F4,$F3",
        "    dc.b $F1,$EF,$EB,$E8,$E4,$E0,$DD,$D9,$D7,$D4,$D3,$D2,$D2,$D3,$D5,$D7",
        "    dc.b $DA,$DD,$E1,$E6,$EA,$EE,$F2,$F5,$F8,$FA,$FB,$FB,$F9,$F7,$F3,$EF",
        "    dc.b $E9,$E2,$DA,$D2,$C8,$BF,$B5,$AB,$A1,$98,$90,$88,$81,$7B,$77,$74",
        "    dc.b $72,$72,$73,$75,$79,$7E,$84,$8B,$92,$9A,$A2,$AA,$B2,$BA,$C1,$C7",
        "    dc.b $CD,$D1,$D5,$D7,$D8,$D8,$D8,$D6,$D3,$D0,$CC,$C7,$C3,$BE,$BA,$B6",
        "    dc.b $B2,$AF,$AD,$AC,$AB,$AC,$AD,$AF,$B2,$B6,$BA,$BF,$C3,$C8,$CD,$D1",
        "    dc.b $D5,$D8,$DB,$DC,$DC,$DB,$D8,$D5,$CF,$C9,$C1,$B8,$AF,$A4,$99,$8D",
        "    dc.b $81,$75,$69,$5E,$53,$49,$41,$39,$32,$2D,$29,$27,$25,$25,$27,$29",
        "    dc.b $2C,$30,$34,$39,$3E,$42,$47,$4B,$4F,$52,$54,$55,$55,$55,$53,$51",
        "    dc.b $4E,$4A,$46,$41,$3D,$38,$34,$30,$2C,$29,$28,$27,$27,$28,$2A,$2D",
        "    dc.b $32,$37,$3D,$44,$4C,$54,$5C,$64,$6C,$73,$7A,$80,$85,$89,$8B,$8C",
        "    dc.b $8C,$8A,$87,$83,$7D,$76,$6F,$66,$5D,$53,$49,$40,$36,$2D,$24,$1D",
        "    dc.b $16,$10,$0B,$08,$06,$05,$05,$06,$08,$0A,$0E,$12,$16,$1A,$1E,$23",
        "    dc.b $26,$29,$2C,$2D,$2E,$2E,$2E,$2C,$2A,$27,$24,$21,$1D,$19,$16,$13",
        "    dc.b $10,$0F,$0E,$0E,$10,$13,$17,$1C,$23,$2C,$35,$40,$4C,$58,$66,$73",
        "    dc.b $81,$8F,$9D,$AA,$B7,$C2,$CD,$D7,$DF,$E6,$EB,$F0,$F2,$F4,$F4,$F3",
        "    dc.b $F2,$EF,$EC,$E8,$E4,$E1,$DD,$DA,$D7,$D5,$D3,$D2,$D2,$D3,$D5,$D7",
        "    dc.b $DA,$DD,$E1,$E5,$EA,$EE,$F1,$F5,$F7,$F9,$FA,$FA,$F9,$F7,$F3,$EE",
        "    dc.b $E8,$E2,$DA,$D1,$C8,$BE,$B4,$AB,$A1,$98,$8F,$87,$80,$7B,$76,$73",
        "    dc.b $71,$71,$72,$75,$79,$7E,$83,$8A,$92,$9A,$A2,$AA,$B2,$BA,$C1,$C7",
        "    dc.b $CC,$D1,$D4,$D7,$D8,$D8,$D7,$D5,$D3,$CF,$CC,$C7,$C3,$BE,$BA,$B6",
        "    dc.b $B2,$AF,$AD,$AC,$AB,$AC,$AD,$AF,$B2,$B6,$BA,$BF,$C4,$C9,$CD,$D2",
        "    dc.b $D6,$D9,$DB,$DD,$DD,$DB,$D9,$D5,$D0,$CA,$C2,$B9,$AF,$A5,$99,$8E",
        "    dc.b $82,$76,$6A,$5F,$54,$4A,$41,$39,$33,$2E,$2A,$27,$26,$26,$27,$29",
        "    dc.b $2C,$30,$35,$39,$3E,$43,$47,$4B,$4F,$52,$54,$55,$55,$55,$53,$51",
        "    dc.b $4E,$4A,$46,$41,$3D,$38,$34,$2F,$2C,$29,$27,$26,$26,$27,$2A,$2D",
        "    dc.b $31,$37,$3D,$44,$4B,$53,$5C,$64,$6B,$73,$7A,$7F,$84,$88,$8B,$8C",
        "    dc.b $8C,$8A,$87,$82,$7D,$76,$6E,$65,$5C,$53,$49,$3F,$35,$2C,$24,$1C",
        "    dc.b $15,$10,$0B,$08,$05,$04,$04,$05,$07,$0A,$0E,$12,$16,$1A,$1E,$23",
        "    dc.b $26,$29,$2C,$2E,$2F,$2F,$2E,$2D,$2A,$28,$25,$21,$1D,$1A,$16,$13",
        "    dc.b $11,$0F,$0E,$0F,$10,$13,$17,$1D,$24,$2C,$36,$41,$4C,$59,$66,$74",
        "    dc.b $82,$90,$9D,$AB,$B7,$C3,$CE,$D7,$DF,$E6,$EC,$F0,$F3,$F4,$F5,$F4",
        "    dc.b $F2,$EF,$EC,$E9,$E5,$E1,$DD,$DA,$D7,$D5,$D3,$D2,$D2,$D3,$D5,$D7",
        "    dc.b $DA,$DD,$E1,$E5,$E9,$ED,$F1,$F4,$F7,$F9,$FA,$FA,$F9,$F6,$F3,$EE",
        "    dc.b $E8,$E1,$D9,$D1,$C7,$BE,$B4,$AA,$A0,$97,$8E,$87,$80,$7A,$76,$72",
        "    dc.b $71,$71,$72,$74,$78,$7D,$83,$8A,$91,$99,$A1,$A9,$B1,$B9,$C0,$C7",
        "    dc.b $CC,$D1,$D4,$D6,$D8,$D8,$D7,$D5,$D3,$CF,$CB,$C7,$C3,$BE,$BA,$B6",
        "    dc.b $B2,$AF,$AD,$AC,$AC,$AC,$AD,$B0,$B3,$B6,$BB,$BF,$C4,$C9,$CE,$D2",
        "    dc.b $D6,$D9,$DC,$DD,$DD,$DC,$DA,$D6,$D1,$CA,$C2,$BA,$B0,$A5,$9A,$8E",
        "    dc.b $82,$76,$6A,$5F,$54,$4B,$42,$3A,$33,$2E,$2A,$28,$26,$26,$28,$2A",
        "    dc.b $2D,$31,$35,$3A,$3E,$43,$47,$4C,$4F,$52,$54,$55,$55,$55,$53,$51",
        "    dc.b $4E,$4A,$46,$41,$3C,$38,$33,$2F,$2C,$29,$27,$26,$26,$27,$29,$2C",
        "    dc.b $31,$36,$3C,$43,$4B,$53,$5B,$63,$6B,$72,$79,$7F,$84,$88,$8A,$8B",
        "    dc.b $8B,$89,$86,$82,$7C,$75,$6D,$65,$5C,$52,$48,$3F,$35,$2C,$23,$1C",
        "    dc.b $15,$0F,$0B,$07,$05,$04,$04,$05,$07,$0A,$0E,$12,$16,$1A,$1E,$23",
        "    dc.b $26,$29,$2C,$2E,$2F,$2F,$2E,$2D,$2B,$28,$25,$21,$1E,$1A,$17,$14",
        "    dc.b $11,$10,$0F,$0F,$11,$14,$18,$1E,$25,$2D,$37,$41,$4D,$5A,$67,$75",
        "    ; WAV 02: SUPER SAW STACK (1,024-byte 4-cycle full-scale $02..$FD PCM wavetable)",
        "    dc.b $80,$8B,$96,$A1,$AC,$B6,$C0,$C9,$D2,$DA,$E1,$E7,$ED,$F1,$F5,$F8",
        "    dc.b $FA,$FB,$FC,$FC,$FB,$FA,$F8,$F5,$F2,$EF,$EC,$E8,$E5,$E1,$DE,$DA",
        "    dc.b $D7,$D4,$D1,$CE,$CC,$CA,$C9,$C7,$C6,$C6,$C6,$C6,$C6,$C6,$C7,$C7",
        "    dc.b $C8,$C9,$C9,$CA,$CB,$CB,$CB,$CB,$CB,$CB,$CA,$C9,$C8,$C7,$C6,$C4",
        "    dc.b $C2,$C0,$BE,$BC,$BA,$B8,$B6,$B3,$B1,$AF,$AE,$AC,$AA,$A9,$A8,$A7",
        "    dc.b $A6,$A5,$A5,$A5,$A5,$A4,$A4,$A5,$A5,$A5,$A5,$A5,$A5,$A5,$A5,$A4",
        "    dc.b $A4,$A3,$A2,$A1,$A0,$9F,$9E,$9C,$9A,$99,$97,$95,$93,$91,$8F,$8E",
        "    dc.b $8C,$8A,$89,$87,$86,$85,$84,$83,$82,$81,$81,$80,$80,$80,$80,$80",
        "    dc.b $80,$80,$80,$80,$80,$7F,$7F,$7F,$7E,$7D,$7C,$7B,$7A,$79,$77,$76",
        "    dc.b $74,$72,$71,$6F,$6D,$6B,$69,$67,$66,$64,$62,$61,$60,$5F,$5E,$5D",
        "    dc.b $5C,$5C,$5B,$5B,$5B,$5B,$5B,$5B,$5B,$5B,$5C,$5C,$5B,$5B,$5B,$5A",
        "    dc.b $5A,$59,$58,$57,$56,$54,$52,$50,$4F,$4D,$4A,$48,$46,$44,$42,$40",
        "    dc.b $3E,$3C,$3A,$39,$38,$37,$36,$35,$35,$35,$35,$35,$35,$36,$37,$37",
        "    dc.b $38,$39,$39,$3A,$3A,$3A,$3A,$3A,$39,$38,$37,$36,$34,$32,$2F,$2C",
        "    dc.b $29,$26,$22,$1F,$1B,$18,$14,$11,$0E,$0B,$09,$07,$05,$05,$05,$05",
        "    dc.b $06,$09,$0C,$0F,$14,$1A,$20,$27,$2F,$37,$40,$4A,$54,$5F,$6A,$75",
        "    dc.b $80,$8B,$96,$A1,$AC,$B6,$BF,$C9,$D1,$D9,$E0,$E6,$EC,$F0,$F4,$F7",
        "    dc.b $F9,$FB,$FB,$FB,$FA,$F9,$F7,$F5,$F2,$EF,$EC,$E8,$E5,$E1,$DE,$DA",
        "    dc.b $D7,$D4,$D1,$CF,$CC,$CB,$C9,$C8,$C7,$C6,$C6,$C6,$C6,$C6,$C7,$C7",
        "    dc.b $C8,$C9,$C9,$CA,$CA,$CB,$CB,$CB,$CB,$CB,$CA,$C9,$C8,$C7,$C5,$C4",
        "    dc.b $C2,$C0,$BE,$BC,$BA,$B8,$B6,$B4,$B2,$B0,$AE,$AC,$AB,$A9,$A8,$A7",
        "    dc.b $A6,$A6,$A5,$A5,$A5,$A5,$A5,$A5,$A5,$A5,$A5,$A5,$A5,$A5,$A4,$A4",
        "    dc.b $A4,$A3,$A2,$A1,$A0,$9F,$9D,$9C,$9A,$99,$97,$95,$93,$91,$8F,$8E",
        "    dc.b $8C,$8A,$89,$87,$86,$85,$84,$83,$82,$82,$81,$81,$80,$80,$80,$80",
        "    dc.b $80,$80,$80,$80,$80,$7F,$7F,$7E,$7E,$7D,$7C,$7B,$7A,$79,$77,$76",
        "    dc.b $74,$72,$71,$6F,$6D,$6B,$69,$67,$66,$64,$63,$61,$60,$5F,$5E,$5D",
        "    dc.b $5D,$5C,$5C,$5B,$5B,$5B,$5B,$5B,$5B,$5B,$5B,$5B,$5B,$5B,$5B,$5A",
        "    dc.b $59,$59,$58,$57,$55,$54,$52,$50,$4E,$4C,$4A,$48,$46,$44,$42,$40",
        "    dc.b $3E,$3C,$3B,$39,$38,$37,$36,$36,$35,$35,$35,$35,$36,$36,$37,$37",
        "    dc.b $38,$39,$39,$39,$3A,$3A,$3A,$39,$39,$38,$36,$35,$33,$31,$2E,$2C",
        "    dc.b $29,$25,$22,$1F,$1B,$18,$15,$11,$0F,$0C,$0A,$08,$07,$06,$06,$07",
        "    dc.b $08,$0B,$0E,$11,$16,$1C,$22,$29,$30,$39,$42,$4B,$55,$60,$6A,$75",
        "    dc.b $80,$8B,$96,$A0,$AB,$B5,$BE,$C7,$CF,$D7,$DE,$E4,$EA,$EE,$F2,$F5",
        "    dc.b $F7,$F9,$FA,$FA,$F9,$F8,$F6,$F4,$F1,$EE,$EB,$E8,$E5,$E1,$DE,$DB",
        "    dc.b $D8,$D5,$D2,$CF,$CD,$CB,$CA,$C9,$C8,$C7,$C7,$C6,$C6,$C7,$C7,$C8",
        "    dc.b $C8,$C9,$C9,$CA,$CA,$CA,$CB,$CB,$CA,$CA,$C9,$C9,$C8,$C6,$C5,$C3",
        "    dc.b $C2,$C0,$BE,$BC,$BA,$B8,$B6,$B4,$B2,$B0,$AE,$AD,$AB,$AA,$A9,$A8",
        "    dc.b $A7,$A6,$A6,$A5,$A5,$A5,$A5,$A5,$A5,$A5,$A5,$A5,$A5,$A4,$A4,$A4",
        "    dc.b $A3,$A2,$A2,$A1,$A0,$9E,$9D,$9C,$9A,$98,$97,$95,$93,$91,$90,$8E",
        "    dc.b $8C,$8B,$89,$88,$86,$85,$84,$83,$83,$82,$81,$81,$81,$80,$80,$80",
        "    dc.b $80,$80,$80,$80,$7F,$7F,$7F,$7E,$7D,$7D,$7C,$7B,$7A,$78,$77,$75",
        "    dc.b $74,$72,$70,$6F,$6D,$6B,$69,$68,$66,$64,$63,$62,$60,$5F,$5E,$5E",
        "    dc.b $5D,$5C,$5C,$5C,$5C,$5B,$5B,$5B,$5B,$5B,$5B,$5B,$5B,$5B,$5A,$5A",
        "    dc.b $59,$58,$57,$56,$55,$53,$52,$50,$4E,$4C,$4A,$48,$46,$44,$42,$40",
        "    dc.b $3F,$3D,$3B,$3A,$39,$38,$37,$37,$36,$36,$36,$36,$36,$37,$37,$37",
        "    dc.b $38,$38,$39,$39,$39,$39,$39,$38,$38,$37,$35,$34,$32,$30,$2D,$2B",
        "    dc.b $28,$25,$22,$1F,$1B,$18,$15,$12,$10,$0D,$0C,$0A,$09,$09,$09,$0A",
        "    dc.b $0B,$0E,$11,$15,$19,$1F,$25,$2C,$33,$3B,$44,$4D,$57,$61,$6B,$75",
        "    dc.b $80,$8B,$95,$9F,$A9,$B3,$BC,$C5,$CD,$D4,$DB,$E1,$E6,$EB,$EF,$F2",
        "    dc.b $F4,$F6,$F7,$F7,$F6,$F6,$F4,$F2,$F0,$ED,$EB,$E8,$E5,$E1,$DE,$DB",
        "    dc.b $D8,$D6,$D3,$D1,$CF,$CD,$CB,$CA,$C9,$C8,$C8,$C7,$C7,$C7,$C8,$C8",
        "    dc.b $C8,$C9,$C9,$C9,$CA,$CA,$CA,$CA,$C9,$C9,$C8,$C8,$C7,$C6,$C4,$C3",
        "    dc.b $C1,$BF,$BE,$BC,$BA,$B8,$B6,$B4,$B2,$B0,$AF,$AD,$AC,$AB,$A9,$A8",
        "    dc.b $A8,$A7,$A6,$A6,$A5,$A5,$A5,$A5,$A5,$A5,$A4,$A4,$A4,$A4,$A4,$A3",
        "    dc.b $A2,$A2,$A1,$A0,$9F,$9E,$9D,$9B,$9A,$98,$96,$95,$93,$91,$90,$8E",
        "    dc.b $8D,$8B,$8A,$88,$87,$86,$85,$84,$83,$82,$82,$81,$81,$81,$80,$80",
        "    dc.b $80,$80,$80,$7F,$7F,$7F,$7E,$7D,$7D,$7C,$7B,$7A,$79,$78,$76,$75",
        "    dc.b $73,$72,$70,$6F,$6D,$6B,$6A,$68,$66,$65,$64,$62,$61,$60,$5F,$5E",
        "    dc.b $5E,$5D,$5D,$5C,$5C,$5C,$5C,$5B,$5B,$5B,$5B,$5B,$5A,$5A,$59,$59",
        "    dc.b $58,$57,$56,$55,$54,$52,$51,$4F,$4E,$4C,$4A,$48,$46,$44,$43,$41",
        "    dc.b $3F,$3E,$3C,$3B,$3A,$39,$38,$38,$37,$37,$37,$37,$37,$37,$37,$37",
        "    dc.b $38,$38,$38,$38,$38,$38,$38,$37,$36,$35,$34,$32,$30,$2E,$2C,$2A",
        "    dc.b $27,$24,$21,$1F,$1C,$19,$16,$14,$11,$10,$0E,$0D,$0C,$0C,$0D,$0E",
        "    dc.b $10,$12,$15,$19,$1E,$23,$29,$2F,$37,$3F,$47,$50,$59,$62,$6C,$76",
        "    ; WAV 03: VOX FORMANT AAH (1,024-byte 4-cycle full-scale $02..$FD PCM wavetable)",
        "    dc.b $80,$8C,$97,$A3,$AE,$B9,$C3,$CC,$D5,$DD,$E4,$EA,$EF,$F4,$F7,$FA",
        "    dc.b $FB,$FC,$FC,$FB,$FA,$F8,$F5,$F2,$EF,$EB,$E7,$E3,$DF,$DC,$D8,$D5",
        "    dc.b $D2,$CF,$CD,$CA,$C9,$C8,$C7,$C6,$C6,$C6,$C7,$C7,$C8,$C9,$CA,$CB",
        "    dc.b $CC,$CD,$CE,$CF,$CF,$CF,$CF,$CF,$CF,$CE,$CD,$CC,$CA,$C9,$C7,$C5",
        "    dc.b $C3,$C1,$BF,$BD,$BB,$B9,$B8,$B6,$B5,$B4,$B3,$B2,$B1,$B1,$B0,$B0",
        "    dc.b $B0,$B0,$AF,$AF,$AE,$AD,$AC,$AB,$AA,$A7,$A5,$A2,$9F,$9B,$97,$92",
        "    dc.b $8D,$88,$82,$7C,$76,$6F,$69,$62,$5C,$56,$50,$4B,$46,$41,$3D,$3A",
        "    dc.b $38,$37,$36,$36,$38,$3A,$3D,$41,$45,$4B,$51,$58,$5F,$67,$6F,$77",
        "    dc.b $80,$89,$91,$99,$A1,$A8,$AF,$B5,$BB,$BF,$C3,$C6,$C8,$CA,$CA,$C9",
        "    dc.b $C8,$C6,$C3,$BF,$BA,$B5,$B0,$AA,$A4,$9E,$97,$91,$8A,$84,$7E,$78",
        "    dc.b $73,$6E,$69,$65,$61,$5E,$5B,$59,$56,$55,$54,$53,$52,$51,$51,$50",
        "    dc.b $50,$50,$50,$4F,$4F,$4E,$4D,$4C,$4B,$4A,$48,$47,$45,$43,$41,$3F",
        "    dc.b $3D,$3B,$39,$37,$36,$34,$33,$32,$31,$31,$31,$31,$31,$31,$32,$33",
        "    dc.b $34,$35,$36,$37,$38,$39,$39,$3A,$3A,$3A,$39,$38,$37,$36,$33,$31",
        "    dc.b $2E,$2B,$28,$24,$21,$1D,$19,$15,$11,$0E,$0B,$08,$06,$05,$04,$04",
        "    dc.b $05,$06,$09,$0C,$11,$16,$1C,$23,$2B,$34,$3D,$47,$52,$5D,$69,$74",
        "    dc.b $80,$8C,$97,$A3,$AE,$B9,$C3,$CC,$D5,$DD,$E4,$EA,$EF,$F4,$F7,$FA",
        "    dc.b $FB,$FC,$FC,$FB,$FA,$F8,$F5,$F2,$EF,$EB,$E7,$E3,$DF,$DC,$D8,$D5",
        "    dc.b $D2,$CF,$CD,$CA,$C9,$C8,$C7,$C6,$C6,$C6,$C7,$C7,$C8,$C9,$CA,$CB",
        "    dc.b $CC,$CD,$CE,$CF,$CF,$CF,$CF,$CF,$CF,$CE,$CD,$CC,$CA,$C9,$C7,$C5",
        "    dc.b $C3,$C1,$BF,$BD,$BB,$B9,$B8,$B6,$B5,$B4,$B3,$B2,$B1,$B1,$B0,$B0",
        "    dc.b $B0,$B0,$AF,$AF,$AE,$AD,$AC,$AB,$AA,$A7,$A5,$A2,$9F,$9B,$97,$92",
        "    dc.b $8D,$88,$82,$7C,$76,$6F,$69,$62,$5C,$56,$50,$4B,$46,$41,$3D,$3A",
        "    dc.b $38,$37,$36,$36,$38,$3A,$3D,$41,$45,$4B,$51,$58,$5F,$67,$6F,$77",
        "    dc.b $80,$89,$91,$99,$A1,$A8,$AF,$B5,$BB,$BF,$C3,$C6,$C8,$CA,$CA,$C9",
        "    dc.b $C8,$C6,$C3,$BF,$BA,$B5,$B0,$AA,$A4,$9E,$97,$91,$8A,$84,$7E,$78",
        "    dc.b $73,$6E,$69,$65,$61,$5E,$5B,$59,$56,$55,$54,$53,$52,$51,$51,$50",
        "    dc.b $50,$50,$50,$4F,$4F,$4E,$4D,$4C,$4B,$4A,$48,$47,$45,$43,$41,$3F",
        "    dc.b $3D,$3B,$39,$37,$36,$34,$33,$32,$31,$31,$31,$31,$31,$31,$32,$33",
        "    dc.b $34,$35,$36,$37,$38,$39,$39,$3A,$3A,$3A,$39,$38,$37,$36,$33,$31",
        "    dc.b $2E,$2B,$28,$24,$21,$1D,$19,$15,$11,$0E,$0B,$08,$06,$05,$04,$04",
        "    dc.b $05,$06,$09,$0C,$11,$16,$1C,$23,$2B,$34,$3D,$47,$52,$5D,$69,$74",
        "    dc.b $80,$8C,$97,$A3,$AE,$B9,$C3,$CC,$D5,$DD,$E4,$EA,$EF,$F4,$F7,$FA",
        "    dc.b $FB,$FC,$FC,$FB,$FA,$F8,$F5,$F2,$EF,$EB,$E7,$E3,$DF,$DC,$D8,$D5",
        "    dc.b $D2,$CF,$CD,$CA,$C9,$C8,$C7,$C6,$C6,$C6,$C7,$C7,$C8,$C9,$CA,$CB",
        "    dc.b $CC,$CD,$CE,$CF,$CF,$CF,$CF,$CF,$CF,$CE,$CD,$CC,$CA,$C9,$C7,$C5",
        "    dc.b $C3,$C1,$BF,$BD,$BB,$B9,$B8,$B6,$B5,$B4,$B3,$B2,$B1,$B1,$B0,$B0",
        "    dc.b $B0,$B0,$AF,$AF,$AE,$AD,$AC,$AB,$AA,$A7,$A5,$A2,$9F,$9B,$97,$92",
        "    dc.b $8D,$88,$82,$7C,$76,$6F,$69,$62,$5C,$56,$50,$4B,$46,$41,$3D,$3A",
        "    dc.b $38,$37,$36,$36,$38,$3A,$3D,$41,$45,$4B,$51,$58,$5F,$67,$6F,$77",
        "    dc.b $80,$89,$91,$99,$A1,$A8,$AF,$B5,$BB,$BF,$C3,$C6,$C8,$CA,$CA,$C9",
        "    dc.b $C8,$C6,$C3,$BF,$BA,$B5,$B0,$AA,$A4,$9E,$97,$91,$8A,$84,$7E,$78",
        "    dc.b $73,$6E,$69,$65,$61,$5E,$5B,$59,$56,$55,$54,$53,$52,$51,$51,$50",
        "    dc.b $50,$50,$50,$4F,$4F,$4E,$4D,$4C,$4B,$4A,$48,$47,$45,$43,$41,$3F",
        "    dc.b $3D,$3B,$39,$37,$36,$34,$33,$32,$31,$31,$31,$31,$31,$31,$32,$33",
        "    dc.b $34,$35,$36,$37,$38,$39,$39,$3A,$3A,$3A,$39,$38,$37,$36,$33,$31",
        "    dc.b $2E,$2B,$28,$24,$21,$1D,$19,$15,$11,$0E,$0B,$08,$06,$05,$04,$04",
        "    dc.b $05,$06,$09,$0C,$11,$16,$1C,$23,$2B,$34,$3D,$47,$52,$5D,$69,$74",
        "    dc.b $80,$8C,$97,$A3,$AE,$B9,$C3,$CC,$D5,$DD,$E4,$EA,$EF,$F4,$F7,$FA",
        "    dc.b $FB,$FC,$FC,$FB,$FA,$F8,$F5,$F2,$EF,$EB,$E7,$E3,$DF,$DC,$D8,$D5",
        "    dc.b $D2,$CF,$CD,$CA,$C9,$C8,$C7,$C6,$C6,$C6,$C7,$C7,$C8,$C9,$CA,$CB",
        "    dc.b $CC,$CD,$CE,$CF,$CF,$CF,$CF,$CF,$CF,$CE,$CD,$CC,$CA,$C9,$C7,$C5",
        "    dc.b $C3,$C1,$BF,$BD,$BB,$B9,$B8,$B6,$B5,$B4,$B3,$B2,$B1,$B1,$B0,$B0",
        "    dc.b $B0,$B0,$AF,$AF,$AE,$AD,$AC,$AB,$AA,$A7,$A5,$A2,$9F,$9B,$97,$92",
        "    dc.b $8D,$88,$82,$7C,$76,$6F,$69,$62,$5C,$56,$50,$4B,$46,$41,$3D,$3A",
        "    dc.b $38,$37,$36,$36,$38,$3A,$3D,$41,$45,$4B,$51,$58,$5F,$67,$6F,$77",
        "    dc.b $80,$89,$91,$99,$A1,$A8,$AF,$B5,$BB,$BF,$C3,$C6,$C8,$CA,$CA,$C9",
        "    dc.b $C8,$C6,$C3,$BF,$BA,$B5,$B0,$AA,$A4,$9E,$97,$91,$8A,$84,$7E,$78",
        "    dc.b $73,$6E,$69,$65,$61,$5E,$5B,$59,$56,$55,$54,$53,$52,$51,$51,$50",
        "    dc.b $50,$50,$50,$4F,$4F,$4E,$4D,$4C,$4B,$4A,$48,$47,$45,$43,$41,$3F",
        "    dc.b $3D,$3B,$39,$37,$36,$34,$33,$32,$31,$31,$31,$31,$31,$31,$32,$33",
        "    dc.b $34,$35,$36,$37,$38,$39,$39,$3A,$3A,$3A,$39,$38,$37,$36,$33,$31",
        "    dc.b $2E,$2B,$28,$24,$21,$1D,$19,$15,$11,$0E,$0B,$08,$06,$05,$04,$04",
        "    dc.b $05,$06,$09,$0C,$11,$16,$1C,$23,$2B,$34,$3D,$47,$52,$5D,$69,$74",
        "    ; WAV 04: ANALOG PWM LEAD (1,024-byte 4-cycle full-scale $02..$FD PCM wavetable)",
        "    dc.b $DC,$DD,$DD,$DE,$DF,$E0,$E1,$E1,$E2,$E3,$E4,$E4,$E5,$E6,$E7,$E7",
        "    dc.b $E8,$E9,$EA,$EA,$EB,$EC,$EC,$ED,$EE,$EE,$EF,$F0,$F0,$F1,$F1,$F2",
        "    dc.b $F3,$F3,$F4,$F4,$F5,$F5,$F6,$F6,$F7,$F7,$F7,$F8,$F8,$F9,$F9,$F9",
        "    dc.b $FA,$FA,$FA,$FA,$FB,$FB,$FB,$FB,$FB,$FC,$FC,$FC,$FC,$FC,$FC,$FC",
        "    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FB,$FB,$FB,$FB,$FB,$FA,$FA,$FA",
        "    dc.b $FA,$F9,$F9,$F9,$F8,$F8,$F7,$F7,$F7,$F6,$F6,$F5,$F5,$F4,$F4,$F3",
        "    dc.b $F3,$F2,$F1,$F1,$F0,$F0,$EF,$EE,$EE,$ED,$EC,$EC,$EB,$EA,$EA,$E9",
        "    dc.b $E8,$E7,$2F,$2E,$2D,$2D,$2C,$2B,$2A,$2A,$29,$28,$27,$27,$26,$25",
        "    dc.b $24,$23,$23,$22,$21,$20,$1F,$1F,$1E,$1D,$1C,$1C,$1B,$1A,$19,$19",
        "    dc.b $18,$17,$16,$16,$15,$14,$14,$13,$12,$12,$11,$10,$10,$0F,$0F,$0E",
        "    dc.b $0D,$0D,$0C,$0C,$0B,$0B,$0A,$0A,$09,$09,$09,$08,$08,$07,$07,$07",
        "    dc.b $06,$06,$06,$06,$05,$05,$05,$05,$05,$04,$04,$04,$04,$04,$04,$04",
        "    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$05,$05,$05,$05,$05,$06,$06,$06",
        "    dc.b $06,$07,$07,$07,$08,$08,$09,$09,$09,$0A,$0A,$0B,$0B,$0C,$0C,$0D",
        "    dc.b $0D,$0E,$0F,$0F,$10,$10,$11,$12,$12,$13,$14,$14,$15,$16,$16,$17",
        "    dc.b $18,$19,$19,$1A,$1B,$1C,$1C,$1D,$1E,$1F,$1F,$20,$21,$22,$23,$23",
        "    dc.b $DC,$DD,$DD,$DE,$DF,$E0,$E1,$E1,$E2,$E3,$E4,$E4,$E5,$E6,$E7,$E7",
        "    dc.b $E8,$E9,$EA,$EA,$EB,$EC,$EC,$ED,$EE,$EE,$EF,$F0,$F0,$F1,$F1,$F2",
        "    dc.b $F3,$F3,$F4,$F4,$F5,$F5,$F6,$F6,$F7,$F7,$F7,$F8,$F8,$F9,$F9,$F9",
        "    dc.b $FA,$FA,$FA,$FA,$FB,$FB,$FB,$FB,$FB,$FC,$FC,$FC,$FC,$FC,$FC,$FC",
        "    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FB,$FB,$FB,$FB,$FB,$FA,$FA,$FA",
        "    dc.b $FA,$F9,$F9,$F9,$F8,$F8,$F7,$F7,$F7,$F6,$F6,$F5,$F5,$F4,$F4,$F3",
        "    dc.b $F3,$F2,$F1,$F1,$F0,$F0,$EF,$EE,$EE,$ED,$EC,$EC,$EB,$EA,$EA,$E9",
        "    dc.b $E8,$E7,$E7,$E6,$E5,$2D,$2C,$2B,$2A,$2A,$29,$28,$27,$27,$26,$25",
        "    dc.b $24,$23,$23,$22,$21,$20,$1F,$1F,$1E,$1D,$1C,$1C,$1B,$1A,$19,$19",
        "    dc.b $18,$17,$16,$16,$15,$14,$14,$13,$12,$12,$11,$10,$10,$0F,$0F,$0E",
        "    dc.b $0D,$0D,$0C,$0C,$0B,$0B,$0A,$0A,$09,$09,$09,$08,$08,$07,$07,$07",
        "    dc.b $06,$06,$06,$06,$05,$05,$05,$05,$05,$04,$04,$04,$04,$04,$04,$04",
        "    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$05,$05,$05,$05,$05,$06,$06,$06",
        "    dc.b $06,$07,$07,$07,$08,$08,$09,$09,$09,$0A,$0A,$0B,$0B,$0C,$0C,$0D",
        "    dc.b $0D,$0E,$0F,$0F,$10,$10,$11,$12,$12,$13,$14,$14,$15,$16,$16,$17",
        "    dc.b $18,$19,$19,$1A,$1B,$1C,$1C,$1D,$1E,$1F,$1F,$20,$21,$22,$23,$23",
        "    dc.b $DC,$DD,$DD,$DE,$DF,$E0,$E1,$E1,$E2,$E3,$E4,$E4,$E5,$E6,$E7,$E7",
        "    dc.b $E8,$E9,$EA,$EA,$EB,$EC,$EC,$ED,$EE,$EE,$EF,$F0,$F0,$F1,$F1,$F2",
        "    dc.b $F3,$F3,$F4,$F4,$F5,$F5,$F6,$F6,$F7,$F7,$F7,$F8,$F8,$F9,$F9,$F9",
        "    dc.b $FA,$FA,$FA,$FA,$FB,$FB,$FB,$FB,$FB,$FC,$FC,$FC,$FC,$FC,$FC,$FC",
        "    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FB,$FB,$FB,$FB,$FB,$FA,$FA,$FA",
        "    dc.b $FA,$F9,$F9,$F9,$F8,$F8,$40,$3F,$3F,$3E,$3E,$3D,$3D,$3C,$3C,$3B",
        "    dc.b $3B,$3A,$3A,$39,$39,$38,$37,$37,$36,$35,$35,$34,$33,$33,$32,$31",
        "    dc.b $30,$30,$2F,$2E,$2D,$2D,$2C,$2B,$2A,$2A,$29,$28,$27,$27,$26,$25",
        "    dc.b $24,$23,$23,$22,$21,$20,$1F,$1F,$1E,$1D,$1C,$1C,$1B,$1A,$19,$19",
        "    dc.b $18,$17,$16,$16,$15,$14,$14,$13,$12,$12,$11,$10,$10,$0F,$0F,$0E",
        "    dc.b $0D,$0D,$0C,$0C,$0B,$0B,$0A,$0A,$09,$09,$09,$08,$08,$07,$07,$07",
        "    dc.b $06,$06,$06,$06,$05,$05,$05,$05,$05,$04,$04,$04,$04,$04,$04,$04",
        "    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$05,$05,$05,$05,$05,$06,$06,$06",
        "    dc.b $06,$07,$07,$07,$08,$08,$09,$09,$09,$0A,$0A,$0B,$0B,$0C,$0C,$0D",
        "    dc.b $0D,$0E,$0F,$0F,$10,$10,$11,$12,$12,$13,$14,$14,$15,$16,$16,$17",
        "    dc.b $18,$19,$19,$1A,$1B,$1C,$1C,$1D,$1E,$1F,$1F,$20,$21,$22,$23,$23",
        "    dc.b $DC,$DD,$DD,$DE,$DF,$E0,$E1,$E1,$E2,$E3,$E4,$E4,$E5,$E6,$E7,$E7",
        "    dc.b $E8,$E9,$EA,$EA,$EB,$EC,$EC,$ED,$EE,$EE,$EF,$F0,$F0,$F1,$F1,$F2",
        "    dc.b $F3,$F3,$F4,$F4,$F5,$F5,$F6,$F6,$F7,$F7,$F7,$F8,$F8,$F9,$F9,$F9",
        "    dc.b $FA,$FA,$FA,$FA,$FB,$FB,$FB,$FB,$FB,$FC,$FC,$FC,$FC,$FC,$FC,$FC",
        "    dc.b $FC,$FC,$FC,$FC,$FC,$FC,$FC,$FC,$FB,$FB,$FB,$FB,$43,$43,$42,$42",
        "    dc.b $42,$42,$41,$41,$41,$40,$40,$3F,$3F,$3E,$3E,$3D,$3D,$3C,$3C,$3B",
        "    dc.b $3B,$3A,$3A,$39,$39,$38,$37,$37,$36,$35,$35,$34,$33,$33,$32,$31",
        "    dc.b $30,$30,$2F,$2E,$2D,$2D,$2C,$2B,$2A,$2A,$29,$28,$27,$27,$26,$25",
        "    dc.b $24,$23,$23,$22,$21,$20,$1F,$1F,$1E,$1D,$1C,$1C,$1B,$1A,$19,$19",
        "    dc.b $18,$17,$16,$16,$15,$14,$14,$13,$12,$12,$11,$10,$10,$0F,$0F,$0E",
        "    dc.b $0D,$0D,$0C,$0C,$0B,$0B,$0A,$0A,$09,$09,$09,$08,$08,$07,$07,$07",
        "    dc.b $06,$06,$06,$06,$05,$05,$05,$05,$05,$04,$04,$04,$04,$04,$04,$04",
        "    dc.b $04,$04,$04,$04,$04,$04,$04,$04,$05,$05,$05,$05,$05,$06,$06,$06",
        "    dc.b $06,$07,$07,$07,$08,$08,$09,$09,$09,$0A,$0A,$0B,$0B,$0C,$0C,$0D",
        "    dc.b $0D,$0E,$0F,$0F,$10,$10,$11,$12,$12,$13,$14,$14,$15,$16,$16,$17",
        "    dc.b $18,$19,$19,$1A,$1B,$1C,$1C,$1D,$1E,$1F,$1F,$20,$21,$22,$23,$23",
        "    ; WAV 05: ORCHESTRA HIT (1,024-byte 4-cycle full-scale $02..$FD PCM wavetable)",
        "    dc.b $80,$88,$90,$98,$A0,$A7,$AF,$B6,$BD,$C4,$CA,$D0,$D6,$DC,$E1,$E5",
        "    dc.b $E9,$ED,$F1,$F4,$F6,$F8,$FA,$FB,$FC,$FC,$FC,$FC,$FB,$FA,$F8,$F7",
        "    dc.b $F5,$F2,$F0,$ED,$EA,$E7,$E4,$E1,$DE,$DB,$D7,$D4,$D1,$CE,$CB,$C8",
        "    dc.b $C5,$C2,$C0,$BD,$BB,$B9,$B7,$B5,$B4,$B2,$B1,$B0,$AF,$AE,$AD,$AC",
        "    dc.b $AC,$AB,$AB,$AB,$AA,$AA,$AA,$AA,$A9,$A9,$A9,$A8,$A8,$A7,$A6,$A5",
        "    dc.b $A5,$A3,$A2,$A1,$A0,$9E,$9C,$9A,$99,$97,$94,$92,$90,$8D,$8B,$88",
        "    dc.b $86,$83,$80,$7E,$7B,$79,$76,$74,$71,$6F,$6D,$6A,$68,$66,$65,$63",
        "    dc.b $61,$60,$5F,$5E,$5D,$5C,$5C,$5B,$5B,$5A,$5A,$5A,$5A,$5B,$5B,$5B",
        "    dc.b $5C,$5C,$5D,$5D,$5E,$5E,$5F,$5F,$60,$60,$61,$61,$62,$62,$62,$62",
        "    dc.b $62,$62,$62,$62,$62,$62,$61,$61,$61,$61,$60,$60,$60,$5F,$5F,$5F",
        "    dc.b $5F,$5E,$5E,$5E,$5F,$5F,$5F,$60,$60,$61,$62,$63,$64,$65,$67,$68",
        "    dc.b $6A,$6B,$6D,$6F,$71,$73,$75,$77,$79,$7B,$7D,$7F,$81,$83,$84,$86",
        "    dc.b $88,$89,$8A,$8B,$8C,$8C,$8D,$8D,$8C,$8C,$8B,$8A,$89,$88,$86,$84",
        "    dc.b $82,$80,$7D,$7A,$77,$74,$71,$6E,$6A,$67,$63,$60,$5C,$58,$55,$52",
        "    dc.b $4E,$4B,$49,$46,$43,$41,$3F,$3E,$3C,$3B,$3B,$3B,$3B,$3B,$3C,$3D",
        "    dc.b $3F,$41,$43,$46,$49,$4C,$50,$54,$58,$5C,$61,$66,$6B,$70,$75,$7B",
        "    dc.b $80,$85,$8B,$90,$95,$9A,$9F,$A4,$A8,$AC,$B0,$B4,$B7,$BA,$BD,$BF",
        "    dc.b $C1,$C3,$C4,$C5,$C5,$C5,$C5,$C5,$C4,$C2,$C1,$BF,$BD,$BA,$B7,$B5",
        "    dc.b $B2,$AE,$AB,$A8,$A4,$A0,$9D,$99,$96,$92,$8F,$8C,$89,$86,$83,$80",
        "    dc.b $7E,$7C,$7A,$78,$77,$76,$75,$74,$74,$73,$73,$74,$74,$75,$76,$77",
        "    dc.b $78,$7A,$7C,$7D,$7F,$81,$83,$85,$87,$89,$8B,$8D,$8F,$91,$93,$95",
        "    dc.b $96,$98,$99,$9B,$9C,$9D,$9E,$9F,$A0,$A0,$A1,$A1,$A1,$A2,$A2,$A2",
        "    dc.b $A1,$A1,$A1,$A1,$A0,$A0,$A0,$9F,$9F,$9F,$9F,$9E,$9E,$9E,$9E,$9E",
        "    dc.b $9E,$9E,$9E,$9E,$9E,$9F,$9F,$A0,$A0,$A1,$A1,$A2,$A2,$A3,$A3,$A4",
        "    dc.b $A4,$A5,$A5,$A5,$A6,$A6,$A6,$A6,$A5,$A5,$A4,$A4,$A3,$A2,$A1,$A0",
        "    dc.b $9F,$9D,$9B,$9A,$98,$96,$93,$91,$8F,$8C,$8A,$87,$85,$82,$80,$7D",
        "    dc.b $7A,$78,$75,$73,$70,$6E,$6C,$69,$67,$66,$64,$62,$60,$5F,$5E,$5D",
        "    dc.b $5B,$5B,$5A,$59,$58,$58,$57,$57,$57,$56,$56,$56,$56,$55,$55,$55",
        "    dc.b $54,$54,$53,$52,$51,$50,$4F,$4E,$4C,$4B,$49,$47,$45,$43,$40,$3E",
        "    dc.b $3B,$38,$35,$32,$2F,$2C,$29,$25,$22,$1F,$1C,$19,$16,$13,$10,$0E",
        "    dc.b $0B,$09,$08,$06,$05,$04,$04,$04,$04,$05,$06,$08,$0A,$0C,$0F,$13",
        "    dc.b $17,$1B,$1F,$24,$2A,$30,$36,$3C,$43,$4A,$51,$59,$60,$68,$70,$78",
        "    dc.b $80,$88,$90,$98,$A0,$A7,$AF,$B6,$BD,$C4,$CA,$D0,$D6,$DC,$E1,$E5",
        "    dc.b $E9,$ED,$F1,$F4,$F6,$F8,$FA,$FB,$FC,$FC,$FC,$FC,$FB,$FA,$F8,$F7",
        "    dc.b $F5,$F2,$F0,$ED,$EA,$E7,$E4,$E1,$DE,$DB,$D7,$D4,$D1,$CE,$CB,$C8",
        "    dc.b $C5,$C2,$C0,$BD,$BB,$B9,$B7,$B5,$B4,$B2,$B1,$B0,$AF,$AE,$AD,$AC",
        "    dc.b $AC,$AB,$AB,$AB,$AA,$AA,$AA,$AA,$A9,$A9,$A9,$A8,$A8,$A7,$A6,$A5",
        "    dc.b $A5,$A3,$A2,$A1,$A0,$9E,$9C,$9A,$99,$97,$94,$92,$90,$8D,$8B,$88",
        "    dc.b $86,$83,$80,$7E,$7B,$79,$76,$74,$71,$6F,$6D,$6A,$68,$66,$65,$63",
        "    dc.b $61,$60,$5F,$5E,$5D,$5C,$5C,$5B,$5B,$5A,$5A,$5A,$5A,$5B,$5B,$5B",
        "    dc.b $5C,$5C,$5D,$5D,$5E,$5E,$5F,$5F,$60,$60,$61,$61,$62,$62,$62,$62",
        "    dc.b $62,$62,$62,$62,$62,$62,$61,$61,$61,$61,$60,$60,$60,$5F,$5F,$5F",
        "    dc.b $5F,$5E,$5E,$5E,$5F,$5F,$5F,$60,$60,$61,$62,$63,$64,$65,$67,$68",
        "    dc.b $6A,$6B,$6D,$6F,$71,$73,$75,$77,$79,$7B,$7D,$7F,$81,$83,$84,$86",
        "    dc.b $88,$89,$8A,$8B,$8C,$8C,$8D,$8D,$8C,$8C,$8B,$8A,$89,$88,$86,$84",
        "    dc.b $82,$80,$7D,$7A,$77,$74,$71,$6E,$6A,$67,$63,$60,$5C,$58,$55,$52",
        "    dc.b $4E,$4B,$49,$46,$43,$41,$3F,$3E,$3C,$3B,$3B,$3B,$3B,$3B,$3C,$3D",
        "    dc.b $3F,$41,$43,$46,$49,$4C,$50,$54,$58,$5C,$61,$66,$6B,$70,$75,$7B",
        "    dc.b $80,$85,$8B,$90,$95,$9A,$9F,$A4,$A8,$AC,$B0,$B4,$B7,$BA,$BD,$BF",
        "    dc.b $C1,$C3,$C4,$C5,$C5,$C5,$C5,$C5,$C4,$C2,$C1,$BF,$BD,$BA,$B7,$B5",
        "    dc.b $B2,$AE,$AB,$A8,$A4,$A0,$9D,$99,$96,$92,$8F,$8C,$89,$86,$83,$80",
        "    dc.b $7E,$7C,$7A,$78,$77,$76,$75,$74,$74,$73,$73,$74,$74,$75,$76,$77",
        "    dc.b $78,$7A,$7C,$7D,$7F,$81,$83,$85,$87,$89,$8B,$8D,$8F,$91,$93,$95",
        "    dc.b $96,$98,$99,$9B,$9C,$9D,$9E,$9F,$A0,$A0,$A1,$A1,$A1,$A2,$A2,$A2",
        "    dc.b $A1,$A1,$A1,$A1,$A0,$A0,$A0,$9F,$9F,$9F,$9F,$9E,$9E,$9E,$9E,$9E",
        "    dc.b $9E,$9E,$9E,$9E,$9E,$9F,$9F,$A0,$A0,$A1,$A1,$A2,$A2,$A3,$A3,$A4",
        "    dc.b $A4,$A5,$A5,$A5,$A6,$A6,$A6,$A6,$A5,$A5,$A4,$A4,$A3,$A2,$A1,$A0",
        "    dc.b $9F,$9D,$9B,$9A,$98,$96,$93,$91,$8F,$8C,$8A,$87,$85,$82,$80,$7D",
        "    dc.b $7A,$78,$75,$73,$70,$6E,$6C,$69,$67,$66,$64,$62,$60,$5F,$5E,$5D",
        "    dc.b $5B,$5B,$5A,$59,$58,$58,$57,$57,$57,$56,$56,$56,$56,$55,$55,$55",
        "    dc.b $54,$54,$53,$52,$51,$50,$4F,$4E,$4C,$4B,$49,$47,$45,$43,$40,$3E",
        "    dc.b $3B,$38,$35,$32,$2F,$2C,$29,$25,$22,$1F,$1C,$19,$16,$13,$10,$0E",
        "    dc.b $0B,$09,$08,$06,$05,$04,$04,$04,$04,$05,$06,$08,$0A,$0C,$0F,$13",
        "    dc.b $17,$1B,$1F,$24,$2A,$30,$36,$3C,$43,$4A,$51,$59,$60,$68,$70,$78",
        "    ; WAV 06: FM METALLIC CLAV (1,024-byte 4-cycle full-scale $02..$FD PCM wavetable)",
        "    dc.b $80,$90,$A1,$B0,$BE,$CB,$D6,$DF,$E6,$EB,$EE,$EF,$EE,$EC,$E8,$E2",
        "    dc.b $DC,$D5,$CE,$C7,$C0,$B9,$B3,$AD,$A9,$A5,$A2,$A0,$9E,$9D,$9D,$9C",
        "    dc.b $9C,$9C,$9C,$9B,$9A,$99,$98,$96,$95,$93,$91,$90,$8F,$8F,$90,$91",
        "    dc.b $93,$96,$9A,$9E,$A3,$A9,$B0,$B6,$BD,$C3,$C9,$CE,$D3,$D6,$D9,$DA",
        "    dc.b $DA,$D9,$D7,$D4,$D1,$CD,$C9,$C5,$C1,$BD,$BB,$B9,$B9,$B9,$BB,$BF",
        "    dc.b $C3,$C8,$CE,$D5,$DC,$E3,$EA,$F0,$F5,$F9,$FB,$FC,$FB,$F8,$F3,$EC",
        "    dc.b $E3,$D9,$CE,$C1,$B4,$A6,$99,$8B,$7F,$73,$68,$5F,$57,$51,$4C,$49",
        "    dc.b $48,$47,$49,$4B,$4E,$52,$56,$5B,$5F,$64,$68,$6D,$71,$75,$79,$7C",
        "    dc.b $80,$84,$87,$8B,$8F,$93,$98,$9C,$A1,$A5,$AA,$AE,$B2,$B5,$B7,$B9",
        "    dc.b $B8,$B7,$B4,$AF,$A9,$A1,$98,$8D,$81,$75,$67,$5A,$4C,$3F,$32,$27",
        "    dc.b $1D,$14,$0D,$08,$05,$04,$05,$07,$0B,$10,$16,$1D,$24,$2B,$32,$38",
        "    dc.b $3D,$41,$45,$47,$47,$47,$45,$43,$3F,$3B,$37,$33,$2F,$2C,$29,$27",
        "    dc.b $26,$26,$27,$2A,$2D,$32,$37,$3D,$43,$4A,$50,$57,$5D,$62,$66,$6A",
        "    dc.b $6D,$6F,$70,$71,$71,$70,$6F,$6D,$6B,$6A,$68,$67,$66,$65,$64,$64",
        "    dc.b $64,$64,$63,$63,$62,$60,$5E,$5B,$57,$53,$4D,$47,$40,$39,$32,$2B",
        "    dc.b $24,$1E,$18,$14,$12,$11,$12,$15,$1A,$21,$2A,$35,$42,$50,$5F,$70",
        "    dc.b $80,$90,$A1,$B0,$BE,$CB,$D6,$DF,$E6,$EB,$EE,$EF,$EE,$EC,$E8,$E2",
        "    dc.b $DC,$D5,$CE,$C7,$C0,$B9,$B3,$AD,$A9,$A5,$A2,$A0,$9E,$9D,$9D,$9C",
        "    dc.b $9C,$9C,$9C,$9B,$9A,$99,$98,$96,$95,$93,$91,$90,$8F,$8F,$90,$91",
        "    dc.b $93,$96,$9A,$9E,$A3,$A9,$B0,$B6,$BD,$C3,$C9,$CE,$D3,$D6,$D9,$DA",
        "    dc.b $DA,$D9,$D7,$D4,$D1,$CD,$C9,$C5,$C1,$BD,$BB,$B9,$B9,$B9,$BB,$BF",
        "    dc.b $C3,$C8,$CE,$D5,$DC,$E3,$EA,$F0,$F5,$F9,$FB,$FC,$FB,$F8,$F3,$EC",
        "    dc.b $E3,$D9,$CE,$C1,$B4,$A6,$99,$8B,$7F,$73,$68,$5F,$57,$51,$4C,$49",
        "    dc.b $48,$47,$49,$4B,$4E,$52,$56,$5B,$5F,$64,$68,$6D,$71,$75,$79,$7C",
        "    dc.b $80,$84,$87,$8B,$8F,$93,$98,$9C,$A1,$A5,$AA,$AE,$B2,$B5,$B7,$B9",
        "    dc.b $B8,$B7,$B4,$AF,$A9,$A1,$98,$8D,$81,$75,$67,$5A,$4C,$3F,$32,$27",
        "    dc.b $1D,$14,$0D,$08,$05,$04,$05,$07,$0B,$10,$16,$1D,$24,$2B,$32,$38",
        "    dc.b $3D,$41,$45,$47,$47,$47,$45,$43,$3F,$3B,$37,$33,$2F,$2C,$29,$27",
        "    dc.b $26,$26,$27,$2A,$2D,$32,$37,$3D,$43,$4A,$50,$57,$5D,$62,$66,$6A",
        "    dc.b $6D,$6F,$70,$71,$71,$70,$6F,$6D,$6B,$6A,$68,$67,$66,$65,$64,$64",
        "    dc.b $64,$64,$63,$63,$62,$60,$5E,$5B,$57,$53,$4D,$47,$40,$39,$32,$2B",
        "    dc.b $24,$1E,$18,$14,$12,$11,$12,$15,$1A,$21,$2A,$35,$42,$50,$5F,$70",
        "    dc.b $80,$90,$A1,$B0,$BE,$CB,$D6,$DF,$E6,$EB,$EE,$EF,$EE,$EC,$E8,$E2",
        "    dc.b $DC,$D5,$CE,$C7,$C0,$B9,$B3,$AD,$A9,$A5,$A2,$A0,$9E,$9D,$9D,$9C",
        "    dc.b $9C,$9C,$9C,$9B,$9A,$99,$98,$96,$95,$93,$91,$90,$8F,$8F,$90,$91",
        "    dc.b $93,$96,$9A,$9E,$A3,$A9,$B0,$B6,$BD,$C3,$C9,$CE,$D3,$D6,$D9,$DA",
        "    dc.b $DA,$D9,$D7,$D4,$D1,$CD,$C9,$C5,$C1,$BD,$BB,$B9,$B9,$B9,$BB,$BF",
        "    dc.b $C3,$C8,$CE,$D5,$DC,$E3,$EA,$F0,$F5,$F9,$FB,$FC,$FB,$F8,$F3,$EC",
        "    dc.b $E3,$D9,$CE,$C1,$B4,$A6,$99,$8B,$7F,$73,$68,$5F,$57,$51,$4C,$49",
        "    dc.b $48,$47,$49,$4B,$4E,$52,$56,$5B,$5F,$64,$68,$6D,$71,$75,$79,$7C",
        "    dc.b $80,$84,$87,$8B,$8F,$93,$98,$9C,$A1,$A5,$AA,$AE,$B2,$B5,$B7,$B9",
        "    dc.b $B8,$B7,$B4,$AF,$A9,$A1,$98,$8D,$81,$75,$67,$5A,$4C,$3F,$32,$27",
        "    dc.b $1D,$14,$0D,$08,$05,$04,$05,$07,$0B,$10,$16,$1D,$24,$2B,$32,$38",
        "    dc.b $3D,$41,$45,$47,$47,$47,$45,$43,$3F,$3B,$37,$33,$2F,$2C,$29,$27",
        "    dc.b $26,$26,$27,$2A,$2D,$32,$37,$3D,$43,$4A,$50,$57,$5D,$62,$66,$6A",
        "    dc.b $6D,$6F,$70,$71,$71,$70,$6F,$6D,$6B,$6A,$68,$67,$66,$65,$64,$64",
        "    dc.b $64,$64,$63,$63,$62,$60,$5E,$5B,$57,$53,$4D,$47,$40,$39,$32,$2B",
        "    dc.b $24,$1E,$18,$14,$12,$11,$12,$15,$1A,$21,$2A,$35,$42,$50,$5F,$70",
        "    dc.b $80,$90,$A1,$B0,$BE,$CB,$D6,$DF,$E6,$EB,$EE,$EF,$EE,$EC,$E8,$E2",
        "    dc.b $DC,$D5,$CE,$C7,$C0,$B9,$B3,$AD,$A9,$A5,$A2,$A0,$9E,$9D,$9D,$9C",
        "    dc.b $9C,$9C,$9C,$9B,$9A,$99,$98,$96,$95,$93,$91,$90,$8F,$8F,$90,$91",
        "    dc.b $93,$96,$9A,$9E,$A3,$A9,$B0,$B6,$BD,$C3,$C9,$CE,$D3,$D6,$D9,$DA",
        "    dc.b $DA,$D9,$D7,$D4,$D1,$CD,$C9,$C5,$C1,$BD,$BB,$B9,$B9,$B9,$BB,$BF",
        "    dc.b $C3,$C8,$CE,$D5,$DC,$E3,$EA,$F0,$F5,$F9,$FB,$FC,$FB,$F8,$F3,$EC",
        "    dc.b $E3,$D9,$CE,$C1,$B4,$A6,$99,$8B,$7F,$73,$68,$5F,$57,$51,$4C,$49",
        "    dc.b $48,$47,$49,$4B,$4E,$52,$56,$5B,$5F,$64,$68,$6D,$71,$75,$79,$7C",
        "    dc.b $80,$84,$87,$8B,$8F,$93,$98,$9C,$A1,$A5,$AA,$AE,$B2,$B5,$B7,$B9",
        "    dc.b $B8,$B7,$B4,$AF,$A9,$A1,$98,$8D,$81,$75,$67,$5A,$4C,$3F,$32,$27",
        "    dc.b $1D,$14,$0D,$08,$05,$04,$05,$07,$0B,$10,$16,$1D,$24,$2B,$32,$38",
        "    dc.b $3D,$41,$45,$47,$47,$47,$45,$43,$3F,$3B,$37,$33,$2F,$2C,$29,$27",
        "    dc.b $26,$26,$27,$2A,$2D,$32,$37,$3D,$43,$4A,$50,$57,$5D,$62,$66,$6A",
        "    dc.b $6D,$6F,$70,$71,$71,$70,$6F,$6D,$6B,$6A,$68,$67,$66,$65,$64,$64",
        "    dc.b $64,$64,$63,$63,$62,$60,$5E,$5B,$57,$53,$4D,$47,$40,$39,$32,$2B",
        "    dc.b $24,$1E,$18,$14,$12,$11,$12,$15,$1A,$21,$2A,$35,$42,$50,$5F,$70",
        "    ; WAV 07: SUB OCTAVE SINE (1,024-byte 4-cycle full-scale $02..$FD PCM wavetable)",
        "    dc.b $80,$86,$8B,$91,$97,$9C,$A2,$A7,$AC,$B2,$B7,$BC,$C1,$C5,$CA,$CE",
        "    dc.b $D3,$D7,$DA,$DE,$E2,$E5,$E8,$EB,$ED,$F0,$F2,$F4,$F6,$F7,$F8,$FA",
        "    dc.b $FA,$FB,$FC,$FC,$FC,$FC,$FC,$FB,$FB,$FA,$F9,$F8,$F7,$F5,$F4,$F2",
        "    dc.b $F1,$EF,$ED,$EB,$E9,$E7,$E5,$E3,$E1,$DF,$DD,$DB,$D9,$D7,$D5,$D3",
        "    dc.b $D1,$CF,$CD,$CB,$C9,$C7,$C6,$C4,$C2,$C1,$BF,$BE,$BD,$BB,$BA,$B9",
        "    dc.b $B8,$B7,$B5,$B4,$B3,$B3,$B2,$B1,$B0,$AF,$AE,$AE,$AD,$AC,$AB,$AA",
        "    dc.b $AA,$A9,$A8,$A7,$A6,$A6,$A5,$A4,$A3,$A2,$A1,$A0,$9E,$9D,$9C,$9B",
        "    dc.b $99,$98,$97,$95,$94,$92,$91,$8F,$8E,$8C,$8A,$89,$87,$85,$83,$82",
        "    dc.b $80,$7E,$7D,$7B,$79,$77,$76,$74,$72,$71,$6F,$6E,$6C,$6B,$69,$68",
        "    dc.b $67,$65,$64,$63,$62,$60,$5F,$5E,$5D,$5C,$5B,$5A,$5A,$59,$58,$57",
        "    dc.b $56,$56,$55,$54,$53,$52,$52,$51,$50,$4F,$4E,$4D,$4D,$4C,$4B,$49",
        "    dc.b $48,$47,$46,$45,$43,$42,$41,$3F,$3E,$3C,$3A,$39,$37,$35,$33,$31",
        "    dc.b $2F,$2D,$2B,$29,$27,$25,$23,$21,$1F,$1D,$1B,$19,$17,$15,$13,$11",
        "    dc.b $0F,$0E,$0C,$0B,$09,$08,$07,$06,$05,$05,$04,$04,$04,$04,$04,$05",
        "    dc.b $06,$06,$08,$09,$0A,$0C,$0E,$10,$13,$15,$18,$1B,$1E,$22,$26,$29",
        "    dc.b $2D,$32,$36,$3B,$3F,$44,$49,$4E,$54,$59,$5E,$64,$69,$6F,$75,$7A",
        "    dc.b $80,$86,$8B,$91,$97,$9C,$A2,$A7,$AC,$B2,$B7,$BC,$C1,$C5,$CA,$CE",
        "    dc.b $D3,$D7,$DA,$DE,$E2,$E5,$E8,$EB,$ED,$F0,$F2,$F4,$F6,$F7,$F8,$FA",
        "    dc.b $FA,$FB,$FC,$FC,$FC,$FC,$FC,$FB,$FB,$FA,$F9,$F8,$F7,$F5,$F4,$F2",
        "    dc.b $F1,$EF,$ED,$EB,$E9,$E7,$E5,$E3,$E1,$DF,$DD,$DB,$D9,$D7,$D5,$D3",
        "    dc.b $D1,$CF,$CD,$CB,$C9,$C7,$C6,$C4,$C2,$C1,$BF,$BE,$BD,$BB,$BA,$B9",
        "    dc.b $B8,$B7,$B5,$B4,$B3,$B3,$B2,$B1,$B0,$AF,$AE,$AE,$AD,$AC,$AB,$AA",
        "    dc.b $AA,$A9,$A8,$A7,$A6,$A6,$A5,$A4,$A3,$A2,$A1,$A0,$9E,$9D,$9C,$9B",
        "    dc.b $99,$98,$97,$95,$94,$92,$91,$8F,$8E,$8C,$8A,$89,$87,$85,$83,$82",
        "    dc.b $80,$7E,$7D,$7B,$79,$77,$76,$74,$72,$71,$6F,$6E,$6C,$6B,$69,$68",
        "    dc.b $67,$65,$64,$63,$62,$60,$5F,$5E,$5D,$5C,$5B,$5A,$5A,$59,$58,$57",
        "    dc.b $56,$56,$55,$54,$53,$52,$52,$51,$50,$4F,$4E,$4D,$4D,$4C,$4B,$49",
        "    dc.b $48,$47,$46,$45,$43,$42,$41,$3F,$3E,$3C,$3A,$39,$37,$35,$33,$31",
        "    dc.b $2F,$2D,$2B,$29,$27,$25,$23,$21,$1F,$1D,$1B,$19,$17,$15,$13,$11",
        "    dc.b $0F,$0E,$0C,$0B,$09,$08,$07,$06,$05,$05,$04,$04,$04,$04,$04,$05",
        "    dc.b $06,$06,$08,$09,$0A,$0C,$0E,$10,$13,$15,$18,$1B,$1E,$22,$26,$29",
        "    dc.b $2D,$32,$36,$3B,$3F,$44,$49,$4E,$54,$59,$5E,$64,$69,$6F,$75,$7A",
        "    dc.b $80,$86,$8B,$91,$97,$9C,$A2,$A7,$AC,$B2,$B7,$BC,$C1,$C5,$CA,$CE",
        "    dc.b $D3,$D7,$DA,$DE,$E2,$E5,$E8,$EB,$ED,$F0,$F2,$F4,$F6,$F7,$F8,$FA",
        "    dc.b $FA,$FB,$FC,$FC,$FC,$FC,$FC,$FB,$FB,$FA,$F9,$F8,$F7,$F5,$F4,$F2",
        "    dc.b $F1,$EF,$ED,$EB,$E9,$E7,$E5,$E3,$E1,$DF,$DD,$DB,$D9,$D7,$D5,$D3",
        "    dc.b $D1,$CF,$CD,$CB,$C9,$C7,$C6,$C4,$C2,$C1,$BF,$BE,$BD,$BB,$BA,$B9",
        "    dc.b $B8,$B7,$B5,$B4,$B3,$B3,$B2,$B1,$B0,$AF,$AE,$AE,$AD,$AC,$AB,$AA",
        "    dc.b $AA,$A9,$A8,$A7,$A6,$A6,$A5,$A4,$A3,$A2,$A1,$A0,$9E,$9D,$9C,$9B",
        "    dc.b $99,$98,$97,$95,$94,$92,$91,$8F,$8E,$8C,$8A,$89,$87,$85,$83,$82",
        "    dc.b $80,$7E,$7D,$7B,$79,$77,$76,$74,$72,$71,$6F,$6E,$6C,$6B,$69,$68",
        "    dc.b $67,$65,$64,$63,$62,$60,$5F,$5E,$5D,$5C,$5B,$5A,$5A,$59,$58,$57",
        "    dc.b $56,$56,$55,$54,$53,$52,$52,$51,$50,$4F,$4E,$4D,$4D,$4C,$4B,$49",
        "    dc.b $48,$47,$46,$45,$43,$42,$41,$3F,$3E,$3C,$3A,$39,$37,$35,$33,$31",
        "    dc.b $2F,$2D,$2B,$29,$27,$25,$23,$21,$1F,$1D,$1B,$19,$17,$15,$13,$11",
        "    dc.b $0F,$0E,$0C,$0B,$09,$08,$07,$06,$05,$05,$04,$04,$04,$04,$04,$05",
        "    dc.b $06,$06,$08,$09,$0A,$0C,$0E,$10,$13,$15,$18,$1B,$1E,$22,$26,$29",
        "    dc.b $2D,$32,$36,$3B,$3F,$44,$49,$4E,$54,$59,$5E,$64,$69,$6F,$75,$7A",
        "    dc.b $80,$86,$8B,$91,$97,$9C,$A2,$A7,$AC,$B2,$B7,$BC,$C1,$C5,$CA,$CE",
        "    dc.b $D3,$D7,$DA,$DE,$E2,$E5,$E8,$EB,$ED,$F0,$F2,$F4,$F6,$F7,$F8,$FA",
        "    dc.b $FA,$FB,$FC,$FC,$FC,$FC,$FC,$FB,$FB,$FA,$F9,$F8,$F7,$F5,$F4,$F2",
        "    dc.b $F1,$EF,$ED,$EB,$E9,$E7,$E5,$E3,$E1,$DF,$DD,$DB,$D9,$D7,$D5,$D3",
        "    dc.b $D1,$CF,$CD,$CB,$C9,$C7,$C6,$C4,$C2,$C1,$BF,$BE,$BD,$BB,$BA,$B9",
        "    dc.b $B8,$B7,$B5,$B4,$B3,$B3,$B2,$B1,$B0,$AF,$AE,$AE,$AD,$AC,$AB,$AA",
        "    dc.b $AA,$A9,$A8,$A7,$A6,$A6,$A5,$A4,$A3,$A2,$A1,$A0,$9E,$9D,$9C,$9B",
        "    dc.b $99,$98,$97,$95,$94,$92,$91,$8F,$8E,$8C,$8A,$89,$87,$85,$83,$82",
        "    dc.b $80,$7E,$7D,$7B,$79,$77,$76,$74,$72,$71,$6F,$6E,$6C,$6B,$69,$68",
        "    dc.b $67,$65,$64,$63,$62,$60,$5F,$5E,$5D,$5C,$5B,$5A,$5A,$59,$58,$57",
        "    dc.b $56,$56,$55,$54,$53,$52,$52,$51,$50,$4F,$4E,$4D,$4D,$4C,$4B,$49",
        "    dc.b $48,$47,$46,$45,$43,$42,$41,$3F,$3E,$3C,$3A,$39,$37,$35,$33,$31",
        "    dc.b $2F,$2D,$2B,$29,$27,$25,$23,$21,$1F,$1D,$1B,$19,$17,$15,$13,$11",
        "    dc.b $0F,$0E,$0C,$0B,$09,$08,$07,$06,$05,$05,$04,$04,$04,$04,$04,$05",
        "    dc.b $06,$06,$08,$09,$0A,$0C,$0E,$10,$13,$15,$18,$1B,$1E,$22,$26,$29",
        "    dc.b $2D,$32,$36,$3B,$3F,$44,$49,$4E,$54,$59,$5E,$64,$69,$6F,$75,$7A",
        "; SECTION 6: NON-BLOCKING SCANLINE DAC PUMP, VDP GRAPHICS & TORUS VISUALIZER",
        "; ----------------------------------------------------------------------------",
        "WaitVBlankAndPumpDAC:",
        "    ; Z80 streams 22kHz PCM Wavetable + 808 Drums continuously in $A00000 (zero 60Hz buzz!)",
        "    clr.w   RAM_VBL_CNT",
        ".WaitVbl:",
        "    tst.w   RAM_VBL_CNT",
        "    beq.w   .WaitVbl",
        "    clr.w   RAM_VBL_CNT",
        "    rts",
        "",
        "InitZ80Driver:",
        "    move.w  #$0100,Z80_BUSREQ",
        "    move.w  #$0100,Z80_RESET",
        ".WaitBus:",
        "    btst    #0,Z80_BUSREQ",
        "    bne.w   .WaitBus",
        "    lea     $A00000,a0",
        "    move.w  #$0FFF,d0",
        ".ClrZ80:",
        "    clr.b   (a0)+",
        "    dbf     d0,.ClrZ80",
        "    lea     Z80DriverBin,a0",
        "    lea     $A00000,a1",
        "    move.w  #(Z80DriverEnd-Z80DriverBin)-1,d0",
        ".CopyZ80:",
        "    move.b  (a0)+,(a1)+",
        "    dbf     d0,.CopyZ80",
        "    lea     PCMWaveBank,a0",
        "    move.l  a0,d0",
        "    move.l  d0,d1",
        "    lsr.l   #8,d1",
        "    lsr.l   #7,d1",
        "    move.b  d1,$A00F0A",
        "    lsr.w   #1,d1",
        "    move.b  d1,$A00F0B",
        "    andi.w  #$7FFF,d0",
        "    ori.w   #$8000,d0",
        "    move.b  d0,$A00F0C",
        "    lsr.w   #8,d0",
        "    move.b  d0,$A00F0D",
        "    move.w  #$0000,Z80_RESET",
        "    move.w  #$0000,Z80_BUSREQ   ; Release bus BEFORE releasing reset so Z80 boots at $0000",
        "    nop",
        "    nop",
        "    move.w  #$0100,Z80_RESET",
        "    nop",
        "    nop",
        "    move.w  #$0100,Z80_BUSREQ   ; Hold Z80 paused until [PCM] plays (100% native v105 FM timing!)",
        "    rts",
        "",
        "SyncPCMToZ80:",
        "    move.w  #$0100,Z80_BUSREQ",
        ".Sb:",
        "    btst    #0,Z80_BUSREQ",
        "    bne.w   .Sb",
        "    clr.b   $A00F00                 ; Gate off first so Z80 never reads a half-updated 16-bit step!",
        "    tst.w   RAM_DAC_REM",
        "    bne.w   .SbKeepDrum",
        "    clr.b   $A00F04                 ; Clear stale Z80 drum counter when no drum hit is active",
        "    clr.b   $A00F05",
        ".SbKeepDrum:",
        "    ; Preserve Z80 bank cache ($A00F0E) across [PCM] note changes (invalidated on boot & drums)",
        "    move.b  RAM_PCM_WAV+1,$A00F01",
        "    move.w  RAM_PCM_STEP+2,d0",
        "    move.b  d0,$A00F02",
        "    lsr.w   #8,d0",
        "    move.b  d0,$A00F03",
        "    move.b  RAM_PCM_ACTIVE+1,$A00F00",
        "    tst.w   RAM_PCM_ACTIVE",
        "    beq.w   .SbHold             ; Silent: keep Z80 paused so FM synths run at 100% native speed",
        "    move.w  #$0000,Z80_BUSREQ",
        ".SbHold:",
        "    rts",
        "",
        "SendDrumToZ80:",
        "    move.w  #$0100,Z80_BUSREQ",
        ".Db:",
        "    btst    #0,Z80_BUSREQ",
        "    bne.w   .Db",
        "    move.l  RAM_DAC_PTR,d0",
        "    move.l  d0,d1",
        "    lsr.l   #8,d1",
        "    lsr.l   #7,d1",
        "    move.b  d1,$A00F08",
        "    lsr.w   #1,d1",
        "    move.b  d1,$A00F09",
        "    andi.w  #$7FFF,d0",
        "    ori.w   #$8000,d0",
        "    move.b  d0,$A00F06",
        "    lsr.w   #8,d0",
        "    move.b  d0,$A00F07",
        "    move.b  #$00,$A00F04",
        "    move.b  #$04,$A00F05",
        "    move.w  #$0000,Z80_BUSREQ",
        "    rts",
        "",
        "Z80DriverBin:",
        "    ; Cached-Bank Z80 ~37.6 kHz Full-Wave Wavetable + 808 Drum DAC Engine ($0000..$00B8)",
        "    dc.b $F3,$31,$00,$1F,$11,$00,$00             ; 0000: DI | LD SP,$1F00 | LD DE,$0000",
        "    dc.b $3E,$FF,$32,$0E,$0F                     ; 0007: LD A,$FF | LD ($0F0E),A (invalidate bank cache)",
        "    dc.b $0E,$80,$2A,$04,$0F,$7C,$B5,$28,$23     ; 000C: Loop: LD C,$80 | LD HL,($0F04) | LD A,H | OR L | JR Z,+$23 (0038)",
        "    dc.b $2B,$22,$04,$0F,$3A,$08,$0F,$07,$32,$00,$60 ; 0015: DEC HL | LD ($0F04),HL | set drum bank bit0",
        "    dc.b $3A,$09,$0F,$06,$08,$32,$00,$60,$0F,$10,$FA ; 0020: set drum bank bits 1..8 (DJNZ -6 -> $0025)",
        "    dc.b $2A,$06,$0F,$4E,$23,$22,$06,$0F         ; 002B: LD HL,($0F06) | LD C,(HL) | INC HL | LD ($0F06),HL",
        "    dc.b $3E,$FF,$32,$0E,$0F                     ; 0033: invalidate cache after drum read",
        "    dc.b $3A,$00,$0F,$B7,$28,$6A                 ; 0038: ChkSynth: LD A,($0F00) | OR A | JR Z,+$6A (00A8 WriteSil)",
        "    dc.b $2A,$02,$0F,$EB,$19,$EB                 ; 003E: LD HL,($0F02) | EX DE,HL | ADD HL,DE | EX DE,HL",
        "    dc.b $3A,$0A,$0F,$47,$3A,$0E,$0F,$B8,$28,$15 ; 0044: LD A,($0F0A) | LD B,A | LD A,($0F0E) | CP B | JR Z,+$15 (0063)",
        "    dc.b $78,$32,$0E,$0F,$07,$32,$00,$60         ; 004E: LD A,B | LD ($0F0E),A | RLCA | LD ($6000),A",
        "    dc.b $3A,$0B,$0F,$06,$08,$32,$00,$60,$0F,$10,$FA ; 0056: Set PCMWaveBank bits 1..8 (DJNZ -6 -> $005B)",
        "    dc.b $00,$00                                 ; 0061: NOP | NOP (align $0063)",
        "    dc.b $62,$6B,$CB,$3C,$CB,$1D,$CB,$3C,$CB,$1D ; 0063: LD H,D | LD L,E | SRL H | RR L (>>2)",
        "    dc.b $CB,$3C,$CB,$1D,$CB,$3C,$CB,$1D,$CB,$3C,$CB,$1D ; 006D: >>5",
        "    dc.b $CB,$3C,$CB,$1D,$3E,$03,$A4,$67         ; 0079: >>6 | LD A,$03 | AND H | LD H,A",
        "    dc.b $3A,$01,$0F,$87,$87,$84,$67             ; 0081: LD A,($0F01) | ADD A,A | ADD A,A | ADD A,H | LD H,A",
        "    dc.b $D5,$ED,$5B,$0C,$0F,$19,$7E,$D1         ; 0088: PUSH DE | LD DE,($0F0C) | ADD HL,DE | LD A,(HL) | POP DE",
        "    dc.b $47,$79,$FE,$80,$28,$03,$80,$1F,$47         ; 0090: LD B,A | LD A,C | CP $80 | JR Z,+3 | ADD A,B | RRA | LD B,A",
        "    dc.b $3E,$2A,$32,$00,$40,$78,$32,$01,$40         ; 0099: LD A,$2A->$4000 | LD A,B->$4001 (full-wave $02..$FD!)",
        "    dc.b $C3,$0C,$00                                 ; 00A2: JP Loop ($000C)",
        "    ; BEFORE (v154): dc.b $79,$FE,$80,$28,$07,... (JR Z,+7 landed at $00B4 mid-instruction, derailing Z80)",
        "    ; AFTER  (v155): dc.b $79,$FE,$80,$28,$09,... (JR Z,+9 lands cleanly on JP $000C at $00B6; 0 cycle change)",
        "    dc.b $79,$FE,$80,$28,$09,$3E,$2A,$32,$00,$40,$79,$32,$01,$40,$C3,$0C,$00 ; 00A8: WriteSil: skip $80 idle!",
        "Z80DriverEnd:",
        "    even",
        "",
        "ReadJoypad:",
        "    ; --- Port 1 (Exact 4-cycle Sega 6-button TH handshake) ---",
        "    move.b  #$40,IO_DATA1",
        "    nop",
        "    nop",
        "    move.b  IO_DATA1,d0         ; Cycle 1 TH=1: 0 1 C B R L D U",
        "    andi.b  #$3F,d0",
        "    move.b  #$00,IO_DATA1",
        "    nop",
        "    nop",
        "    move.b  IO_DATA1,d1         ; Cycle 1 TH=0: 0 0 Start A 0 0 D U",
        "    andi.b  #$30,d1",
        "    lsl.b   #2,d1",
        "    or.b    d1,d0",
        "    not.b   d0",
        "    andi.w  #$00FF,d0",
        "    move.w  RAM_PAD_CUR,d1",
        "    move.w  d1,RAM_PAD_OLD",
        "    move.w  d0,RAM_PAD_CUR",
        "    eor.w   d0,d1",
        "    and.w   d0,d1",
        "    move.w  d1,RAM_PAD_NEW",
        "    move.b  #$40,IO_DATA1       ; Cycle 2 TH=1",
        "    nop",
        "    nop",
        "    move.b  #$00,IO_DATA1       ; Cycle 2 TH=0",
        "    nop",
        "    nop",
        "    move.b  #$40,IO_DATA1       ; Cycle 3 TH=1",
        "    nop",
        "    nop",
        "    move.b  #$00,IO_DATA1       ; Cycle 3 TH=0 (low 4 bits = 0000 on 6-btn)",
        "    nop",
        "    nop",
        "    move.b  IO_DATA1,d3",
        "    move.b  #$40,IO_DATA1       ; Cycle 4 TH=1 (low 4 bits = Mode X Y Z)",
        "    nop",
        "    nop",
        "    move.b  IO_DATA1,d2",
        "    andi.b  #$0F,d3",
        "    bne.w   .No6Btn1",
        "    not.b   d2",
        "    andi.w  #$000F,d2",
        "    bra.w   .Save6Btn1",
        ".No6Btn1:",
        "    clr.w   d2",
        ".Save6Btn1:",
        "    move.w  RAM_PAD1_6CUR,d1",
        "    move.w  d1,RAM_PAD1_6OLD",
        "    move.w  d2,RAM_PAD1_6CUR",
        "    eor.w   d2,d1",
        "    and.w   d2,d1",
        "    move.w  d1,RAM_PAD1_6NEW",
        "",
        "    ; --- Port 2 (Exact 4-cycle Sega 6-button TH handshake) ---",
        "    move.b  #$40,IO_DATA2",
        "    nop",
        "    nop",
        "    move.b  IO_DATA2,d0",
        "    andi.b  #$3F,d0",
        "    move.b  #$00,IO_DATA2",
        "    nop",
        "    nop",
        "    move.b  IO_DATA2,d1",
        "    andi.b  #$30,d1",
        "    lsl.b   #2,d1",
        "    or.b    d1,d0",
        "    not.b   d0",
        "    andi.w  #$00FF,d0",
        "    move.w  RAM_PAD2_CUR,d1",
        "    move.w  d1,RAM_PAD2_OLD",
        "    move.w  d0,RAM_PAD2_CUR",
        "    eor.w   d0,d1",
        "    and.w   d0,d1",
        "    move.w  d1,RAM_PAD2_NEW",
        "    move.b  #$40,IO_DATA2",
        "    nop",
        "    nop",
        "    move.b  #$00,IO_DATA2",
        "    nop",
        "    nop",
        "    move.b  #$40,IO_DATA2",
        "    nop",
        "    nop",
        "    move.b  #$00,IO_DATA2",
        "    nop",
        "    nop",
        "    move.b  IO_DATA2,d3",
        "    move.b  #$40,IO_DATA2",
        "    nop",
        "    nop",
        "    move.b  IO_DATA2,d2",
        "    andi.b  #$0F,d3",
        "    bne.w   .No6Btn2",
        "    not.b   d2",
        "    andi.w  #$000F,d2",
        "    bra.w   .Save6Btn2",
        ".No6Btn2:",
        "    clr.w   d2",
        ".Save6Btn2:",
        "    move.w  RAM_PAD2_6CUR,d1",
        "    move.w  d1,RAM_PAD2_6OLD",
        "    move.w  d2,RAM_PAD2_6CUR",
        "    eor.w   d2,d1",
        "    and.w   d2,d1",
        "    move.w  d1,RAM_PAD2_6NEW",
        "    jsr     ReadPort2AutoMIDI   ; Standalone MIDI poll (zero synth edits); [MIDI-v290]",
        "    rts",
        "; ============================================================================ ; [MIDI-v290]",
        "; STANDALONE MIDI-v290 SUBROUTINES (ZERO TOUCH TO EXISTING SYNTH ENGINE) ; [MIDI-v290]",
        "; ============================================================================ ; [MIDI-v290]",
        "ReadPort2AutoMIDI:                                               ; [MIDI-v290]",
        ".DrainAlsaFifo:                                                  ; [MIDI-v290]",
        "    move.w  RAM_MIDI_TAIL,d1                                     ; [MIDI-v290]",
        "    cmp.w   RAM_MIDI_HEAD,d1                                     ; [MIDI-v290]",
        "    beq.w   .ChkPort2Hardware                                    ; [MIDI-v290]",
        "    andi.w  #$000F,d1                                            ; [MIDI-v290]",
        "    lea     RAM_MIDI_FIFO,a0                                     ; [MIDI-v290]",
        "    clr.w   d0                                                   ; [MIDI-v290]",
        "    move.b  (a0,d1.w),d0                                         ; [MIDI-v290]",
        "    addq.w  #1,d1                                                ; [MIDI-v290]",
        "    andi.w  #$000F,d1                                            ; [MIDI-v290]",
        "    move.w  d1,RAM_MIDI_TAIL                                     ; [MIDI-v290]",
        "    jsr     ProcessMIDIByte                                      ; [MIDI-v290]",
        "    bra.w   .DrainAlsaFifo                                       ; [MIDI-v290]",
        ".ChkPort2Hardware:                                               ; [MIDI-v290]",
        "    cmpi.w  #2,RAM_PORT2_MODE                                    ; [MIDI-v290]",
        "    beq.w   .PollPort2Nibbles                                    ; [MIDI-v290]",
        "    tst.w   RAM_PORT2_MIDI                                       ; [MIDI-v290]",
        "    bne.w   .PollPort2Nibbles                                    ; [MIDI-v290]",
        "    cmpi.w  #1,RAM_PORT2_MODE                                    ; [MIDI-v290]",
        "    beq.w   .P2MidiRet                                           ; [MIDI-v290]",
        "    move.w  RAM_MIDI_HANDSHK,d0                                  ; [MIDI-v290]",
        "    cmpi.w  #1,d0                                                ; [MIDI-v290]",
        "    beq.w   .HskExpectZero                                       ; [MIDI-v290]",
        "    cmpi.w  #$00FF,RAM_PAD2_CUR                                  ; [MIDI-v290]",
        "    bne.w   .HskReset                                            ; [MIDI-v290]",
        "    cmpi.w  #$000F,RAM_PAD2_6CUR                                 ; [MIDI-v290]",
        "    bne.w   .HskReset                                            ; [MIDI-v290]",
        "    addq.w  #1,RAM_MIDI_HANDSHK                                  ; [MIDI-v290]",
        "    cmpi.w  #3,RAM_MIDI_HANDSHK                                  ; [MIDI-v290]",
        "    blt.w   .HskSuppressPad                                      ; [MIDI-v290]",
        "    clr.w   RAM_MIDI_HANDSHK                                     ; [MIDI-v290]",
        "    move.w  #1,RAM_PORT2_MIDI                                    ; [MIDI-v290]",
        "    clr.w   RAM_MIDI_STATUS                                      ; [MIDI-v290]",
        "    move.w  #$FFFF,RAM_MIDI_D1                                   ; [MIDI-v290]",
        "    bra.w   .HskSuppressPad                                      ; [MIDI-v290]",
        ".HskExpectZero:                                                  ; [MIDI-v290]",
        "    tst.w   RAM_PAD2_CUR                                         ; [MIDI-v290]",
        "    bne.w   .HskReset                                            ; [MIDI-v290]",
        "    tst.w   RAM_PAD2_6CUR                                        ; [MIDI-v290]",
        "    bne.w   .HskReset                                            ; [MIDI-v290]",
        "    move.w  #2,RAM_MIDI_HANDSHK                                  ; [MIDI-v290]",
        "    bra.w   .HskSuppressPad                                      ; [MIDI-v290]",
        ".HskReset:                                                       ; [MIDI-v290]",
        "    clr.w   RAM_MIDI_HANDSHK                                     ; [MIDI-v290]",
        "    rts                                                          ; [MIDI-v290]",
        ".HskSuppressPad:                                                 ; [MIDI-v290]",
        "    clr.w   RAM_PAD2_CUR                                         ; [MIDI-v290]",
        "    clr.w   RAM_PAD2_NEW                                         ; [MIDI-v290]",
        "    clr.w   RAM_PAD2_6CUR                                        ; [MIDI-v290]",
        "    clr.w   RAM_PAD2_6NEW                                        ; [MIDI-v290]",
        "    rts                                                          ; [MIDI-v290]",
        ".PollPort2Nibbles:                                               ; [MIDI-v290]",
        "    clr.w   RAM_PAD2_CUR                                         ; [MIDI-v290]",
        "    clr.w   RAM_PAD2_NEW                                         ; [MIDI-v290]",
        "    clr.w   RAM_PAD2_6CUR                                        ; [MIDI-v290]",
        "    clr.w   RAM_PAD2_6NEW                                        ; [MIDI-v290]",
        "    moveq   #15,d7                                               ; [MIDI-v290]",
        ".P2NibLp:                                                        ; [MIDI-v290]",
        "    move.b  #$40,IO_DATA2                                        ; [MIDI-v290]",
        "    nop                                                          ; [MIDI-v290]",
        "    nop                                                          ; [MIDI-v290]",
        "    move.b  IO_DATA2,d0                                          ; [MIDI-v290]",
        "    btst    #5,d0                                                ; [MIDI-v290]",
        "    bne.w   .P2MidiRet                                           ; [MIDI-v290]",
        "    andi.w  #$000F,d0                                            ; [MIDI-v290]",
        "    lsl.w   #4,d0                                                ; [MIDI-v290]",
        "    move.b  #$00,IO_DATA2                                        ; [MIDI-v290]",
        "    nop                                                          ; [MIDI-v290]",
        "    nop                                                          ; [MIDI-v290]",
        "    move.b  IO_DATA2,d1                                          ; [MIDI-v290]",
        "    andi.w  #$000F,d1                                            ; [MIDI-v290]",
        "    or.w    d1,d0                                                ; [MIDI-v290]",
        "    move.b  #$40,IO_DATA2                                        ; [MIDI-v290]",
        "    jsr     ProcessMIDIByte                                      ; [MIDI-v290]",
        "    dbf     d7,.P2NibLp                                          ; [MIDI-v290]",
        ".P2MidiRet:                                                      ; [MIDI-v290]",
        "    rts                                                          ; [MIDI-v290]",
        "ProcessMIDIByte:                                                 ; [MIDI-v290]",
        "    cmpi.b  #$FF,d0                                              ; [MIDI-v290]",
        "    bne.w   .PmbChkRt                                            ; [MIDI-v290]",
        "    jsr     MidiAllNotesOff                                      ; [MIDI-v290]",
        "    cmpi.w  #2,RAM_PORT2_MODE                                    ; [MIDI-v290]",
        "    beq.w   PmbDone                                              ; [MIDI-v290]",
        "    clr.w   RAM_PORT2_MIDI                                       ; [MIDI-v290]",
        "    rts                                                          ; [MIDI-v290]",
        ".PmbChkRt:                                                       ; [MIDI-v290]",
        "    cmpi.b  #$F8,d0                                              ; [MIDI-v290]",
        "    bcc.w   PmbDone                                              ; [MIDI-v290]",
        "    btst    #7,d0                                                ; [MIDI-v290]",
        "    beq.w   .PmbData                                             ; [MIDI-v290]",
        "    move.w  d0,RAM_MIDI_STATUS                                   ; [MIDI-v290]",
        "    move.w  #$FFFF,RAM_MIDI_D1                                   ; [MIDI-v290]",
        "    rts                                                          ; [MIDI-v290]",
        ".PmbData:                                                        ; [MIDI-v290]",
        "    move.w  RAM_MIDI_STATUS,d1  ; Load running status byte ($80..$EF)",
        "    beq.w   PmbDone             ; No active running status -> ignore data byte",
        "    move.w  RAM_MIDI_CHAN,d2    ; Load MIDI channel filter (0=ALL/OMNI, 1..16=CH 1..16) ; [MIDI-v308]",
        "    beq.w   .PmbChanOK          ; 0 = OMNI -> accept messages on all 16 MIDI channels",
        "    subq.w  #1,d2               ; Convert 1..16 -> 0..15 zero-based MIDI channel",
        "    move.w  d1,d3               ; Copy running status byte into d3",
        "    andi.w  #$000F,d3           ; Extract incoming MIDI channel nibble (0..15)",
        "    cmp.w   d2,d3               ; Does incoming channel match selected RAM_MIDI_CHAN?",
        "    beq.w   .PmbChanOK          ; Match -> process message normally",
        "    move.w  #$FFFF,RAM_MIDI_D1  ; Non-matching channel -> clear pending data byte 1",
        "    rts                         ; Ignore message on filtered-out MIDI channel",
        ".PmbChanOK:",
        "    move.w  d1,d2                                                ; [MIDI-v290]",
        "    andi.w  #$00F0,d2                                            ; [MIDI-v290]",
        "    cmpi.w  #$C0,d2                                              ; [MIDI-v290]",
        "    beq.w   .PmbProgChg                                          ; [MIDI-v290]",
        "    cmpi.w  #$D0,d2                                              ; [MIDI-v290]",
        "    beq.w   PmbDone                                              ; [MIDI-v290]",
        "    tst.w   RAM_MIDI_D1                                          ; [MIDI-v290]",
        "    bpl.w   .PmbByte2                                            ; [MIDI-v290]",
        "    move.w  d0,RAM_MIDI_D1                                       ; [MIDI-v290]",
        "    rts                                                          ; [MIDI-v290]",
        ".PmbByte2:                                                       ; [MIDI-v290]",
        "    move.w  RAM_MIDI_D1,d1                                       ; [MIDI-v290]",
        "    move.w  #$FFFF,RAM_MIDI_D1                                   ; [MIDI-v290]",
        "    cmpi.w  #$90,d2                                              ; [MIDI-v290]",
        "    beq.w   .PmbNoteOn                                           ; [MIDI-v290]",
        "    cmpi.w  #$80,d2                                              ; [MIDI-v290]",
        "    beq.w   .PmbNoteOff                                          ; [MIDI-v290]",
        "    cmpi.w  #$B0,d2                                              ; [MIDI-v290]",
        "    beq.w   .PmbCC                                               ; [MIDI-v290]",
        "    cmpi.w  #$E0,d2                                              ; [MIDI-v290]",
        "    beq.w   .PmbBend                                             ; [MIDI-v290]",
        "    rts                                                          ; [MIDI-v290]",
        ".PmbProgChg:                                                     ; [MIDI-v290]",
        "    cmpi.w  #40,d0                                               ; [MIDI-v290]",
        "    blt.w   .PmbSetInst                                          ; [MIDI-v290]",
        "    tst.w   RAM_EXT_INST_ON                                      ; [MIDI-v290]",
        "    beq.w   PmbDone                                              ; [MIDI-v290]",
        "    addi.w  #128,d0                                              ; [MIDI-v290]",
        ".PmbSetInst:                                                     ; [MIDI-v290]",
        "    move.w  d0,RAM_INST_IDX                                      ; [MIDI-v290]",
        "    jsr     SyncModeSlots                                        ; [MIDI-v290]",
        "    jmp     DrawScreen                                           ; [MIDI-v290]",
        ".PmbBend:                                                        ; [MIDI-v290]",
        "    subi.w  #64,d0                                               ; [MIDI-v290]",
        "    muls.w  #3,d0                                                ; [MIDI-v290]",
        "    asr.w   #1,d0                                                ; [MIDI-v290]",
        "    move.w  d0,RAM_BEND_OFFSET                                   ; [MIDI-v290]",
        "    jmp     RefreshLiveBend                                      ; [MIDI-v290]",
        ".PmbCC:                                                          ; [MIDI-v290]",
        "    cmpi.w  #1,d1               ; CC 1: Mod Wheel / JX-03 C2 Ribbon -> Auto Vibrato",
        "    bne.w   .PmbCC3             ; Not CC 1 -> check CC 3 (JX-03 LFO Rate knob)",
        "    lsr.w   #4,d0               ; Map 0..127 -> 0..7 Auto Vibrato tier",
        "    move.w  d0,RAM_AUTO_VIB     ; Store Auto Vibrato tier in Work RAM",
        "    jsr     ApplyGlobalLFO      ; Update YM2612 hardware LFO rate register $22",
        "    jmp     RefreshMidiAutoVib  ; Immediately update $B4..$B6 PMS/AMS on held notes!",
        ".PmbCC3:                        ; CC 3 (JX-03), CC 11 (Expression), CC 76 (GM2) -> LFO Rate",
        "    cmpi.w  #3,d1               ; Check CC 3 (Roland JX-03 LFO Rate knob)",
        "    beq.w   .PmbDoLfoRate       ; Match -> update LFO speed (0..4)",
        "    cmpi.w  #11,d1              ; Check CC 11 (Expression pedal / vkeybd Expression)",
        "    beq.w   .PmbDoLfoRate       ; Match -> update LFO speed (0..4)",
        "    cmpi.w  #76,d1              ; Check CC 76 (GM2 standard Vibrato Rate)",
        "    bne.w   .PmbCC10            ; Not LFO Rate -> check CC 10 (Stereo Pan)",
        ".PmbDoLfoRate:",
        "    mulu.w  #5,d0               ; Scale 0..127 -> 0..635 for 5-tier LFO speed",
        "    lsr.w   #7,d0               ; Divide by 128 -> exact 0..4 (OFF..SHRED 9.5HZ)",
        "    move.w  d0,RAM_LFO_SPEED    ; Store LFO speed index (0..4)",
        "    tst.w   d0                  ; Is LFO Rate turned above 0 (OFF)?",
        "    beq.w   .PmbCC3Off          ; Turned to 0 -> clear auto-engaged vibrato if set",
        "    tst.w   RAM_AUTO_VIB        ; Is AUTO VIBRATO currently 0 (OFF, e.g. INST 00)?",
        "    bne.w   .PmbCC3Apply        ; Already > 0 -> keep user depth",
        "    move.w  #2,RAM_AUTO_VIB     ; Auto-engage LUSH vibrato so CC 3 rate is audible!",
        "    bra.w   .PmbCC3Apply",
        ".PmbCC3Off:",
        "    clr.w   RAM_AUTO_VIB        ; Turn off vibrato when CC 3 returns to 0",
        ".PmbCC3Apply:",
        "    move.w  RAM_LFO_SPEED,d0    ; Load 0..4 LFO speed index",
        "    lea     LfoRegTable,a0      ; Point a0 to YM2612 $22 frequency values ($00..$0F)",
        "    clr.w   d1                  ; Clear high byte of d1",
        "    move.b  (a0,d0.w),d1        ; Read exact YM2612 $22 rate byte for CC 3",
        "    move.b  #$22,d0             ; YM2612 global LFO frequency register $22",
        "    jsr     YMWrite0            ; Write LFO speed directly to YM2612",
        "    jmp     RefreshMidiAutoVib  ; Immediately update $B4..$B6 PMS/AMS on held notes!",
        ".PmbCC10:                       ; CC 10: Stereo Pan knob -> STEREO PAN (Center 64 = NORMAL)",
        "    cmpi.w  #10,d1              ; Check if controller number == 10",
        "    bne.w   .PmbCC64            ; Not CC 10 -> check CC 64 (Sustain Pedal)",
        "    mulu.w  #5,d0               ; Scale 0..127 -> 0..635 into 5 zones (0..4)",
        "    lsr.w   #7,d0               ; Divide by 128 -> raw zone 0..4 (2 = center 52..76)",
        "    lea     MidiPanZoneTbl,a0   ; Lookup table centering Mode 0 (NORMAL) at zone 2 (64)",
        "    clr.w   d1                  ; Clear high byte of d1",
        "    move.b  (a0,d0.w),d1        ; Map zone 0..4 -> 2(PP), 1(OBXA), 0(NORM), 3(P5V), 4(P88)",
        "    move.w  d1,RAM_STEREO_MODE  ; Update Stereo Pan mode",
        "    jmp     RefreshLiveBend     ; Re-apply stereo panning immediately on held notes!",
        ".PmbCC64:                       ; CC 64: Sustain / Hold Pedal (>=64 ON, <64 OFF)",
        "    cmpi.w  #64,d1              ; Check if controller number == 64",
        "    bne.w   .PmbCC74            ; Not CC 64 -> check CC 74 (Filter Cutoff / Warp)",
        "    cmpi.w  #64,d0              ; Is CC 64 value >= 64 (pedal pressed)?",
        "    blt.w   .PmbSusOff          ; Value 0..63 -> pedal lifted, release latched notes",
        "    move.w  #1,RAM_MIDI_SUSTAIN ; Latch Sustain Hold ON (defers incoming Note-Offs)",
        "    jmp     DrawScreen          ; Show [SUS] badge on main HUD immediately ; [UI-v317]",
        ".PmbSusOff:                     ; Sustain pedal lifted (< 64): flush unheld voices",
        "    clr.w   RAM_MIDI_SUSTAIN    ; Clear Sustain Hold flag",
        "    jmp     FlushMidiSustain    ; Release any voice slots whose physical key is up",
        ".PmbCC74:                       ; CC 74: Filter Cutoff / JX-03 VCF Cutoff -> OP WARP",
        "    cmpi.w  #74,d1              ; Check if controller number == 74",
        "    bne.w   .PmbCC91            ; Not CC 74 -> check CC 91 (Delay / Reverb)",
        "    lsr.w   #5,d0               ; Map 0..127 -> 0..3 (OFF, MYST, ALIEN, DRIFT)",
        "    move.w  d0,RAM_GTR_WARP     ; Apply warp mode to [GTR] slot",
        "    move.w  d0,RAM_PNO_WARP     ; Apply warp mode to [PNO] slot",
        "    rts                         ; Done handling CC 74",
        ".PmbCC91:                       ; CC 91: JX-03 Delay / Reverb knob -> Stereo Delay Mode",
        "    cmpi.w  #91,d1              ; Check if controller number == 91",
        "    bne.w   .PmbCC93            ; Not CC 91 -> check CC 93 (Chorus / Detune)",
        "    lsr.w   #5,d0               ; Map 0..127 -> 0..3 (OFF, CHOR, SLAP, LONG)",
        "    move.w  d0,RAM_DLY_MODE     ; Update Stereo Delay pedal mode",
        "    jsr     TriggerDelayPedal   ; Immediately arm stereo delay taps on held notes!",
        "    jmp     DrawScreen          ; Update DLY:OFF/CHOR/SLAP/LONG on the HUD!",
        ".PmbCC93:                       ; CC 93: Chorus knob -> Voice Detune / Analog Drift",
        "    cmpi.w  #93,d1              ; Check if controller number == 93",
        "    bne.w   .PmbCCPanic         ; Not CC 93 -> check CC 120/123 All Notes Off",
        "    lsr.w   #4,d0               ; Map 0..127 -> 0..7 Voice Detune tier",
        "    move.w  d0,RAM_VOICE_DETUNE ; Store Voice Detune tier in Work RAM",
        "    rts                         ; Done handling CC 93",
        ".PmbCCPanic:                                                     ; [MIDI-v290]",
        "    cmpi.w  #120,d1             ; CC 120: All Sound Off -> silence all MIDI voices",
        "    beq.w   MidiAllNotesOff                                      ; [MIDI-v290]",
        "    cmpi.w  #121,d1             ; CC 121: Reset All Controllers (GM/DAW standard) ; [MIDI-v307]",
        "    beq.w   .PmbResetCtrls      ; Reset LFO, Vibrato, Pan, Detune, Bend & Sustain",
        "    cmpi.w  #123,d1             ; CC 123: All Notes Off -> silence all MIDI voices",
        "    beq.w   MidiAllNotesOff                                      ; [MIDI-v290]",
        "    rts                         ; Ignore unhandled CC numbers safely",
        ".PmbResetCtrls:                 ; CC 121 handler: restore default MIDI controllers ; [MIDI-v307]",
        "    move.w  #2,RAM_LFO_SPEED    ; Restore LFO VIBRATO to default 2 (NORM 5.5HZ)",
        "    clr.w   RAM_AUTO_VIB        ; Restore AUTO VIBRATO to 0 (OFF / WHAMMY)",
        "    clr.w   RAM_STEREO_MODE     ; Restore STEREO PAN to 0 (NORMAL)",
        "    clr.w   RAM_VOICE_DETUNE    ; Restore VOICE DETUNE to 0 (OFF)",
        "    clr.w   RAM_BEND_OFFSET     ; Center Pitch Bend offset back to 0",
        "    clr.w   RAM_MIDI_SUSTAIN    ; Release CC 64 Sustain Hold latch",
        "    jsr     ApplyGlobalLFO      ; Write default $22 LFO rate to YM2612",
        "    jsr     RefreshMidiAutoVib  ; Restore patch default $B4..$B6 stereo & LFO bits",
        "    jsr     RefreshLiveBend     ; Re-center pitch on any currently held voices",
        "    jmp     FlushMidiSustain    ; Release any sustained notes whose keys are already up",
        ".PmbNoteOn:                                                      ; [MIDI-v290]",
        "    tst.w   d0                                                   ; [MIDI-v290]",
        "    beq.w   .PmbNoteOff                                          ; [MIDI-v290]",
        "    jsr     ApplyMidiKeyMap         ; ADDED FOR MIDI (v292): map d1 by RAM_MIDI_KEYS (0..3)",
        "    tst.w   d1                      ; ADDED FOR MIDI (v292): negative = ignored black key",
        "    bmi.w   PmbDone                 ; ADDED FOR MIDI (v292)",
        "    lea     RAM_MIDI_NOTES,a2                                    ; [MIDI-v290]",
        "    moveq   #0,d5                                                ; [MIDI-v290]",
        ".MFindSame:                                                      ; [MIDI-v290]",
        "    cmp.w   (a2)+,d1                                             ; [MIDI-v290]",
        "    beq.w   .MGotVoice                                           ; [MIDI-v290]",
        "    addq.w  #1,d5                                                ; [MIDI-v290]",
        "    cmpi.w  #5,d5                                                ; [MIDI-v290]",
        "    blt.w   .MFindSame                                           ; [MIDI-v290]",
        "    lea     RAM_MIDI_NOTES,a2                                    ; [MIDI-v290]",
        "    moveq   #0,d5                                                ; [MIDI-v290]",
        ".MFindFree:                                                      ; [MIDI-v290]",
        "    tst.w   (a2)+                                                ; [MIDI-v290]",
        "    bmi.w   .MGotVoice                                           ; [MIDI-v290]",
        "    addq.w  #1,d5                                                ; [MIDI-v290]",
        "    cmpi.w  #5,d5                                                ; [MIDI-v290]",
        "    blt.w   .MFindFree                                           ; [MIDI-v290]",
        "    lea     RAM_MIDI_AGES,a2                                     ; [MIDI-v290]",
        "    moveq   #0,d5                                                ; [MIDI-v290]",
        "    move.w  (a2)+,d3                                             ; [MIDI-v290]",
        "    moveq   #1,d2                                                ; [MIDI-v290]",
        ".MStealLp:                                                       ; [MIDI-v290]",
        "    cmp.w   (a2)+,d3                                             ; [MIDI-v290]",
        "    bls.w   .MStealNx                                            ; [MIDI-v290]",
        "    move.w  -2(a2),d3                                            ; [MIDI-v290]",
        "    move.w  d2,d5                                                ; [MIDI-v290]",
        ".MStealNx:                                                       ; [MIDI-v290]",
        "    addq.w  #1,d2                                                ; [MIDI-v290]",
        "    cmpi.w  #5,d2                                                ; [MIDI-v290]",
        "    blt.w   .MStealLp                                            ; [MIDI-v290]",
        ".MGotVoice:                                                      ; [MIDI-v290]",
        "    cmpi.w  #6,RAM_MIDI_SUSTAIN ; Mode 6 (1-CHORD LATCH): flush old chord when starting new one ; [MIDI-v312]",
        "    bne.w   .MgvNoLatchFlush",
        "    tst.w   RAM_MIDI_HELD       ; Were all previous fingers lifted (sustained chord)?",
        "    bne.w   .MgvNoLatchFlush    ; Still holding notes in same chord -> keep adding voices",
        "    movem.l d1/d5,-(sp)         ; Save new MIDI note d1 & voice slot d5",
        "    jsr     FlushMidiSustain    ; Silence previous latched chord cleanly!",
        "    movem.l (sp)+,d1/d5         ; Restore new MIDI note d1 & voice slot d5",
        ".MgvNoLatchFlush:",
        "    move.w  RAM_MIDI_HELD,d0    ; Load 5-bit mask of physically held MIDI voice slots",
        "    bset    d5,d0               ; Mark voice slot d5 (0..4) as physically held down",
        "    move.w  d0,RAM_MIDI_HELD    ; Save updated physical-held mask for CC 64 Sustain",
        "    lea     RAM_MIDI_SUSTMR,a2  ; Clear any pending sustain countdown on slot d5 ; [MIDI-v312]",
        "    move.w  d5,d0",
        "    add.w   d0,d0",
        "    clr.w   (a2,d0.w)",
        "    lea     RAM_MIDI_NOTES,a2                                    ; [MIDI-v290]",
        "    move.w  d5,d0                                                ; [MIDI-v290]",
        "    add.w   d0,d0                                                ; [MIDI-v290]",
        "    move.w  d1,(a2,d0.w)                                         ; [MIDI-v290]",
        "    addq.w  #1,RAM_MIDI_TICK                                     ; [MIDI-v290]",
        "    lea     RAM_MIDI_AGES,a2                                     ; [MIDI-v290]",
        "    move.w  RAM_MIDI_TICK,(a2,d0.w)                              ; [MIDI-v290]",
        "    move.w  RAM_MIDI_LAST,d7        ; ADDED FOR MIDI (v292): prior MIDI note ($FFFF=fresh)",
        "    move.w  d1,RAM_MIDI_LAST        ; ADDED FOR MIDI (v292): save newest MIDI note",
        "    tst.w   RAM_MIDI_MODE           ; ADDED FOR MIDI (v292): 0=SYNTH 14, 1=5-VOICE POLY",
        "    bne.w   .MPoly5Voice            ; ADDED FOR MIDI (v292)",
        "    move.w  RAM_ARTIC_MODE,d2       ; ADDED FOR MIDI (v292): dispatch all 14 HUD synth modes",
        "    beq.w   .MPoly5Voice            ; ADDED FOR MIDI (v292): 0 = [POLY]",
        "    cmpi.w  #1,d2",
        "    beq.w   .MLegaNoteOn            ; ADDED FOR MIDI (v292): 1 = [LEGA] glide",
        "    cmpi.w  #2,d2",
        "    beq.w   .MHarmNoteOn            ; ADDED FOR MIDI (v292): 2 = [HARM]",
        "    cmpi.w  #10,d2",
        "    beq.w   .MHarmNoteOn            ; ADDED FOR MIDI (v292): 10 = [T+HRM]",
        "    cmpi.w  #3,d2",
        "    beq.w   .MDualNoteOn            ; ADDED FOR MIDI (v292): 3 = [DUAL]",
        "    cmpi.w  #4,d2",
        "    beq.w   .MDualNoteOn            ; ADDED FOR MIDI (v292): 4 = [DUAL+]",
        "    cmpi.w  #7,d2",
        "    beq.w   .MDualNoteOn            ; ADDED FOR MIDI (v292): 7 = [TRIPL]",
        "    cmpi.w  #8,d2",
        "    beq.w   .MDualNoteOn            ; ADDED FOR MIDI (v292): 8 = [TRPL+]",
        "    ; Modes 5=[P+ARP], 6=[D+ARP], 9=[T+ARP], 11=[TARPH], 12=[ARPH], 13=[ARP] ; ADDED FOR MIDI (v292)",
        "    cmpi.w  #5,d2",
        "    bne.w   .MArpArm",
        "    movem.w d0-d1/d5,-(sp)          ; ADDED FOR MIDI (v292): [P+ARP] sound chord voice",
        "    jsr     .MPolySoundSlot",
        "    movem.w (sp)+,d0-d1/d5",
        ".MArpArm:",
        "    tst.w   d7                      ; ADDED FOR MIDI (v292): already holding MIDI keys?",
        "    bpl.w   .MArpUI",
        "    clr.w   RAM_MIDI_STEP           ; ADDED FOR MIDI (v292): reset step on 1st key",
        "    move.w  #1,RAM_ARP_TIMER        ; ADDED FOR MIDI (v292): fire 1st step next VBL",
        ".MArpUI:",
        "    jsr     RebuildMidiTorus",
        "    jmp     DrawScreen",
        ".MLegaNoteOn:                       ; ADDED FOR MIDI (v292): Mode 1 [LEGA]",
        "    jsr     MidiNoteToPitch16",
        "    tst.w   d7",
        "    bmi.w   .MLegaFresh",
        "    move.w  d4,RAM_SLIDE_TGT        ; ADDED FOR MIDI (v292): glide smoothly to new note",
        "    jsr     RebuildMidiTorus",
        "    jsr     UpdateLivePSGLayer",
        "    jmp     DrawScreen",
        ".MLegaFresh:",
        "    move.w  d4,RAM_SLIDE_CUR",
        "    move.w  d4,RAM_SLIDE_TGT",
        "    clr.w   RAM_SLIDE_DET",
        "    cmpi.w  #2,RAM_MODE",
        "    bne.w   .MLegaFM",
        "    move.w  d4,RAM_SLIDE_CUR+4",
        "    jsr     TriggerPCMWave",
        "    bra.w   .MLegaPost",
        ".MLegaFM:",
        "    move.w  d4,-(sp)",
        "    move.b  #$28,d0",
        "    move.b  #$00,d1",
        "    jsr     YMWrite0",
        "    move.w  RAM_INST_IDX,d0",
        "    moveq   #0,d1",
        "    jsr     LoadFMPatch0",
        "    move.w  (sp)+,d4",
        "    moveq   #0,d5",
        "    clr.w   d7",
        "    jsr     WriteVoicePitch",
        "    move.b  #$28,d0",
        "    move.b  #$F0,d1",
        "    jsr     YMWrite0",
        ".MLegaPost:",
        "    jsr     RebuildMidiTorus",
        "    jsr     UpdateLivePSGLayer",
        "    jsr     TriggerDelayPedal",
        "    jmp     DrawScreen",
        ".MHarmNoteOn:                       ; ADDED FOR MIDI (v292): [HARM]/[T+HRM]",
        "    jsr     TriggerMidiHarmVoice",
        "    jsr     RebuildMidiTorus",
        "    jsr     UpdateLivePSGLayer",
        "    jmp     DrawScreen",
        ".MDualNoteOn:                       ; ADDED FOR MIDI (v292): [DUAL]/[TRIPL]",
        "    jsr     TriggerMidiDualVoice",
        "    jsr     RebuildMidiTorus",
        "    jsr     UpdateLivePSGLayer",
        "    jsr     TriggerDelayPedal",
        "    jmp     DrawScreen",
        ".MPoly5Voice:                       ; ADDED FOR MIDI (v292): original 5-voice poly",
        "    cmpi.w  #2,RAM_MODE             ; ADDED FOR MIDI (v297): pure [PCM] slot",
        "    beq.w   .MPcmDirect",
        "    jsr     .MPolySoundSlot",
        "    cmpi.w  #7,RAM_ARTIC_MODE                                    ; [MIDI-v290]",
        "    blt.w   .MSyncUI                                             ; [MIDI-v290]",
        ".MPcmOn:                                                         ; [MIDI-v290]",
        "    move.w  d4,RAM_SLIDE_CUR+4                                   ; [MIDI-v290]",
        "    jsr     TriggerPCMWave                                       ; [MIDI-v290]",
        "    bra.w   .MSyncUI",
        ".MPcmDirect:                      ; ADDED FOR MIDI (v297): sync WAV & OCT, skip FM",
        "    move.w  d1,-(sp)",
        "    jsr     SyncModeSlots",
        "    move.w  (sp)+,d1",
        "    jsr     MidiNoteToPitch16",
        "    move.w  d4,RAM_SLIDE_CUR",
        "    move.w  d4,RAM_SLIDE_CUR+4",
        "    jsr     TriggerPCMWave",
        ".MSyncUI:                                                        ; [MIDI-v290]",
        "    jsr     RebuildMidiTorus                                     ; [MIDI-v290]",
        "    jsr     UpdateLivePSGLayer                                   ; [MIDI-v290]",
        "    jsr     TriggerDelayPedal   ; Fire stereo delay taps in MIDI [POLY] mode! ; [MIDI-v303]",
        "    jmp     DrawScreen                                           ; [MIDI-v290]",
        ".MPolySoundSlot:                    ; ADDED FOR MIDI (v292): sound 1 poly slot",
        "    move.w  d1,d4                                                ; [MIDI-v290]",
        "    subi.w  #12,d4                                               ; [MIDI-v290]",
        "    bpl.w   .MPitchOK                                            ; [MIDI-v290]",
        "    clr.w   d4                                                   ; [MIDI-v290]",
        ".MPitchOK:                                                       ; [MIDI-v290]",
        "    lsl.w   #4,d4                                                ; [MIDI-v290]",
        "    lea     RAM_SLIDE_CUR,a2                                     ; [MIDI-v290]",
        "    move.w  d4,(a2,d0.w)                                         ; [MIDI-v290]",
        "    lea     RAM_SLIDE_TGT,a2                                     ; [MIDI-v290]",
        "    move.w  d4,(a2,d0.w)                                         ; [MIDI-v290]",
        "    movem.w d4-d5,-(sp)                                          ; [MIDI-v290]",
        "    jsr     MidiKeyOffCh                                         ; [MIDI-v290]",
        "    move.w  2(sp),d5                                             ; [MIDI-v290]",
        "    cmpi.w  #3,d5                                                ; [MIDI-v290]",
        "    bge.w   .MLoadB1                                             ; [MIDI-v290]",
        "    move.w  RAM_INST_IDX,d0                                      ; [MIDI-v290]",
        "    move.w  d5,d1                                                ; [MIDI-v290]",
        "    jsr     LoadFMPatch0                                         ; [MIDI-v290]",
        "    bra.w   .MWriteP                                             ; [MIDI-v290]",
        ".MLoadB1:                                                        ; [MIDI-v290]",
        "    move.w  RAM_INST_IDX,d0                                      ; [MIDI-v290]",
        "    move.w  d5,d1                                                ; [MIDI-v290]",
        "    subq.w  #3,d1                                                ; [MIDI-v290]",
        "    jsr     LoadFMPatch1                                         ; [MIDI-v290]",
        ".MWriteP:                                                        ; [MIDI-v290]",
        "    move.w  (sp),d4                                              ; [MIDI-v290]",
        "    move.w  2(sp),d5                                             ; [MIDI-v290]",
        "    clr.w   d7                                                   ; [MIDI-v290]",
        "    jsr     WriteVoicePitch                                      ; [MIDI-v290]",
        "    move.w  2(sp),d5                                             ; [MIDI-v290]",
        "    jsr     MidiKeyOnCh                                          ; [MIDI-v290]",
        "    movem.w (sp)+,d4-d5                                          ; [MIDI-v290]",
        "    rts                             ; ADDED FOR MIDI (v292)",
        ".PmbNoteOff:                                                     ; [MIDI-v290]",
        "    jsr     ApplyMidiKeyMap         ; ADDED FOR MIDI (v292): map released note identically",
        "    tst.w   d1",
        "    bmi.w   PmbDone",
        "    lea     RAM_MIDI_NOTES,a2   ; Point a2 to 5-word active MIDI note table",
        "    moveq   #0,d5               ; Voice slot index d5 = 0..4",
        ".MOffLp:                        ; Scan all 5 slots for released note d1",
        "    cmp.w   (a2),d1             ; Does slot d5 hold the released MIDI note?",
        "    bne.w   .MOffNx             ; No -> check next slot",
        "    move.w  RAM_MIDI_HELD,d0    ; Load physical key-held bitmask",
        "    bclr    d5,d0               ; Clear bit d5 (finger is now lifted from this key)",
        "    move.w  d0,RAM_MIDI_HELD    ; Save updated physical key-held bitmask",
        "    move.w  RAM_MIDI_SUSTAIN,d0 ; Load sustain mode (0=OFF, 1=HOLD, 2..5=TIMED, 6=LATCH) ; [MIDI-v312]",
        "    beq.w   .MOffDoRel          ; 0 = OFF -> release slot d5 immediately",
        "    cmpi.w  #2,d0               ; Modes 2..6 = Timed / capped sustain?",
        "    blt.w   .MOffNx             ; Mode 1 (HOLD) -> keep slot d5 indefinitely",
        "    cmpi.w  #6,d0               ; Mode 6 (1-CHORD LATCH)?",
        "    blt.w   .MOffTimed          ; Modes 2..5 -> always use timed countdown",
        "    tst.w   RAM_LATCH_CAP       ; Mode 6: check 12s auto-fade cap ($FF01A8) ; [MIDI-v316]",
        "    beq.w   .MOffNx             ; 0 = infinite latch until next fresh chord",
        ".MOffTimed:",
        "    subq.w  #2,d0               ; Map mode 2..6 -> index 0..4 into MidiSusFramesTbl",
        "    add.w   d0,d0               ; Word byte offset",
        "    lea     MidiSusFramesTbl,a3 ; Lookup countdown duration in 60Hz frames",
        "    move.w  (a3,d0.w),d3        ; d3 = release frames (30, 90, 180, 360, or 720)",
        "    lea     RAM_MIDI_SUSTMR,a3  ; Point a3 to 5-word per-slot sustain timer array",
        "    move.w  d5,d0               ; Slot index d5",
        "    add.w   d0,d0               ; Word byte offset",
        "    move.w  d3,(a3,d0.w)        ; Arm countdown timer for slot d5",
        "    bra.w   .MOffNx             ; Leave slot d5 sounding until timer expires",
        ".MOffDoRel:",
        "    move.w  #$FFFF,(a2)         ; Mark MIDI note slot d5 free ($FFFF)",
        "    lea     RAM_SLIDE_CUR,a3    ; Point a3 to 5-word live voice pitch array",
        "    move.w  d5,d0               ; Copy slot index d5",
        "    add.w   d0,d0               ; Word byte offset (d5 * 2)",
        "    move.w  #$FFFF,(a3,d0.w)    ; Mark live voice pitch slot idle ($FFFF)",
        "    move.w  d5,-(sp)            ; Save slot index across YM2612 Key-Off",
        "    jsr     MidiKeyOffCh        ; Send YM2612 Key-Off for channel d5",
        "    move.w  (sp)+,d5            ; Restore slot index d5",
        ".MOffNx:                        ; Advance to next MIDI voice slot",
        "    addq.l  #2,a2               ; Advance RAM_MIDI_NOTES pointer by 1 word",
        "    addq.w  #1,d5               ; Increment slot index (0..4)",
        "    cmpi.w  #5,d5               ; Checked all 5 voice slots?",
        "    blt.w   .MOffLp             ; Loop until d5 == 5",
        "    tst.w   RAM_MIDI_SUSTAIN    ; If Sustain is holding notes, keep Torus & voices latched",
        "    bne.w   PmbDone             ; Exit without muting sustained notes",
        "MOffPostFlush:                  ; Global cleanup label shared with FlushMidiSustain",
        "    jsr     RebuildMidiTorus    ; Rebuild 12-Tone Torus & Strip active pitch-class mask",
        "    tst.w   RAM_ACTIVE_MASK                                      ; [MIDI-v290]",
        "    bne.w   .MOffRemains            ; ADDED FOR MIDI (v292): held MIDI keys remain",
        "    move.w  #$FFFF,RAM_MIDI_LAST    ; ADDED FOR MIDI (v292)",
        "    clr.w   RAM_MIDI_STEP",
        "    clr.w   RAM_DP_T2",
        "    clr.w   RAM_PCM_ACTIVE                                       ; [MIDI-v290]",
        "    jsr     SyncPCMToZ80                                         ; [MIDI-v290]",
        "    move.b  #$28,d0                 ; ADDED FOR MIDI (v292): Key-Off layered FM Ch0..3",
        "    move.b  #$00,d1",
        "    jsr     YMWrite0",
        "    move.b  #$01,d1",
        "    jsr     YMWrite0",
        "    move.b  #$02,d1",
        "    jsr     YMWrite0",
        "    move.b  #$04,d1",
        "    jsr     YMWrite0",
        "    bra.w   .MOffHold",
        ".MOffRemains:                       ; ADDED FOR MIDI (v292): fall back in mono modes",
        "    tst.w   RAM_MIDI_MODE",
        "    bne.w   .MOffHold",
        "    move.w  RAM_ARTIC_MODE,d2",
        "    beq.w   .MOffHold",
        "    cmpi.w  #5,d2",
        "    beq.w   .MOffHold",
        "    cmpi.w  #6,d2",
        "    beq.w   .MOffHold",
        "    cmpi.w  #9,d2",
        "    beq.w   .MOffHold",
        "    cmpi.w  #11,d2",
        "    bge.w   .MOffHold",
        "    lea     RAM_MIDI_NOTES,a2",
        "    moveq   #4,d0",
        ".MOffFindLp:",
        "    move.w  (a2)+,d1",
        "    bpl.w   .MOffGotFb",
        "    dbf     d0,.MOffFindLp",
        "    bra.w   .MOffHold",
        ".MOffGotFb:",
        "    move.w  d1,RAM_MIDI_LAST",
        "    cmpi.w  #1,d2",
        "    bne.w   .MOffFbHrm",
        "    jsr     MidiNoteToPitch16",
        "    move.w  d4,RAM_SLIDE_TGT",
        "    bra.w   .MOffHold",
        ".MOffFbHrm:",
        "    cmpi.w  #2,d2",
        "    beq.w   .MOffDoHrm",
        "    cmpi.w  #10,d2",
        "    bne.w   .MOffDoDual",
        ".MOffDoHrm:",
        "    jsr     TriggerMidiHarmVoice",
        "    bra.w   .MOffHold",
        ".MOffDoDual:",
        "    jsr     TriggerMidiDualVoice",
        ".MOffHold:                                                       ; [MIDI-v290]",
        "    jsr     UpdateLivePSGLayer                                   ; [MIDI-v290]",
        "    jmp     DrawScreen                                           ; [MIDI-v290]",
        "FlushMidiSustain:               ; Releases any MIDI slots whose physical key was lifted ; [MIDI-v302]",
        "    lea     RAM_MIDI_NOTES,a2   ; Point a2 to 5-word active MIDI note table",
        "    move.w  RAM_MIDI_HELD,d4    ; d4 = 5-bit mask of keys still physically held",
        "    moveq   #0,d5               ; Slot index d5 = 0..4",
        ".FmsLp:                         ; Check each of the 5 MIDI voice slots",
        "    tst.w   (a2)                ; Is slot d5 currently active (>= 0)?",
        "    bmi.w   .FmsNx              ; Empty ($FFFF) -> skip",
        "    btst    d5,d4               ; Is finger still physically holding slot d5?",
        "    bne.w   .FmsNx              ; Yes -> keep sounding!",
        "    move.w  #$FFFF,(a2)         ; Finger was lifted -> free MIDI note slot d5",
        "    lea     RAM_MIDI_SUSTMR,a3  ; Clear sustain timer for freed slot d5 ; [MIDI-v312]",
        "    move.w  d5,d0",
        "    add.w   d0,d0",
        "    clr.w   (a3,d0.w)",
        "    lea     RAM_SLIDE_CUR,a3    ; Point a3 to live voice pitch array",
        "    move.w  d5,d0               ; Copy slot index d5",
        "    add.w   d0,d0               ; Word byte offset (d5 * 2)",
        "    move.w  #$FFFF,(a3,d0.w)    ; Mark live voice pitch slot idle ($FFFF)",
        "    movem.w d4-d5,-(sp)         ; Save held mask & slot index across YMWrite0",
        "    jsr     MidiKeyOffCh        ; Key-Off YM2612 channel d5",
        "    movem.w (sp)+,d4-d5         ; Restore held mask & slot index",
        ".FmsNx:                         ; Next slot",
        "    addq.l  #2,a2               ; Advance note pointer by 1 word",
        "    addq.w  #1,d5               ; Increment slot index",
        "    cmpi.w  #5,d5               ; Checked all 5 slots?",
        "    blt.w   .FmsLp              ; Loop until d5 == 5",
        "    bra.w   MOffPostFlush       ; Update Torus, fall back mono/PCM if empty, and redraw",
        "SoftenMidiVoiceRelease:         ; Sets smooth RR=6 (QUICK/SHORT) or RR=5 (MED/LONG) ; [MIDI-v314]",
        "    moveq   #$56,d2             ; SL=5, RR=6 (~0.35s) smooth fade-out for QUICK / SHORT",
        "    cmpi.w  #4,RAM_MIDI_SUSTAIN ; Is mode MEDIUM (4) or LONG (5)?",
        "    blt.w   .SmvrCh             ; No (QUICK=2 or SHORT=3) -> keep RR=6",
        "    moveq   #$55,d2             ; SL=5, RR=5 (~0.7s) lush fade-out for MEDIUM / LONG",
        ".SmvrCh:",
        "    cmpi.w  #3,d5               ; Bank 0 (slots 0..2) or Bank 1 (slots 3..4)?",
        "    bge.w   .SmvrBank1          ; Slots 3..4 -> write YM2612 Bank 1",
        "    move.b  #$80,d0             ; Op 1 SL/RR register ($80 + ch)",
        "    add.b   d5,d0",
        "    move.b  d2,d1",
        "    jsr     YMWrite0",
        "    move.b  #$84,d0             ; Op 2 SL/RR register ($84 + ch)",
        "    add.b   d5,d0",
        "    move.b  d2,d1",
        "    jsr     YMWrite0",
        "    move.b  #$88,d0             ; Op 3 SL/RR register ($88 + ch)",
        "    add.b   d5,d0",
        "    move.b  d2,d1",
        "    jsr     YMWrite0",
        "    move.b  #$8C,d0             ; Op 4 SL/RR register ($8C + ch)",
        "    add.b   d5,d0",
        "    move.b  d2,d1",
        "    jmp     YMWrite0",
        ".SmvrBank1:",
        "    subq.w  #3,d5               ; Map slot 3..4 -> Bank 1 channel 0..1",
        "    move.b  #$80,d0             ; Bank 1 Op 1 SL/RR ($80 + ch)",
        "    add.b   d5,d0",
        "    move.b  d2,d1",
        "    jsr     YMWrite1",
        "    move.b  #$84,d0             ; Bank 1 Op 2 SL/RR ($84 + ch)",
        "    add.b   d5,d0",
        "    move.b  d2,d1",
        "    jsr     YMWrite1",
        "    move.b  #$88,d0             ; Bank 1 Op 3 SL/RR ($88 + ch)",
        "    add.b   d5,d0",
        "    move.b  d2,d1",
        "    jsr     YMWrite1",
        "    move.b  #$8C,d0             ; Bank 1 Op 4 SL/RR ($8C + ch)",
        "    add.b   d5,d0",
        "    move.b  d2,d1",
        "    jmp     YMWrite1",
        "MidiKeyOffCh:                                                    ; [MIDI-v290]",
        "    move.b  #$28,d0                                              ; [MIDI-v290]",
        "    move.b  d5,d1                                                ; [MIDI-v290]",
        "    cmpi.b  #3,d1                                                ; [MIDI-v290]",
        "    blt.w   .MkoGo                                               ; [MIDI-v290]",
        "    addq.b  #1,d1                                                ; [MIDI-v290]",
        ".MkoGo:                                                          ; [MIDI-v290]",
        "    jmp     YMWrite0                                             ; [MIDI-v290]",
        "MidiKeyOnCh:                                                     ; [MIDI-v290]",
        "    move.b  #$28,d0                                              ; [MIDI-v290]",
        "    move.b  d5,d1                                                ; [MIDI-v290]",
        "    cmpi.b  #3,d1                                                ; [MIDI-v290]",
        "    blt.w   .MkiGo                                               ; [MIDI-v290]",
        "    addq.b  #1,d1                                                ; [MIDI-v290]",
        ".MkiGo:                                                          ; [MIDI-v290]",
        "    ori.b   #$F0,d1                                              ; [MIDI-v290]",
        "    jmp     YMWrite0                                             ; [MIDI-v290]",
        "RebuildMidiTorus:                                                ; [MIDI-v290]",
        "    clr.w   d2                                                   ; [MIDI-v290]",
        "    move.w  #$FFFF,d3                                            ; [MIDI-v290]",
        "    lea     RAM_MIDI_NOTES,a2                                    ; [MIDI-v290]",
        "    moveq   #4,d0                                                ; [MIDI-v290]",
        ".RmtLp:                                                          ; [MIDI-v290]",
        "    move.w  (a2)+,d1                                             ; [MIDI-v290]",
        "    bmi.w   .RmtNx                                               ; [MIDI-v290]",
        "    addi.w  #5,d1                                                ; [MIDI-v290]",
        ".RmtMod:                                                         ; [MIDI-v290]",
        "    cmpi.w  #12,d1                                               ; [MIDI-v290]",
        "    blt.w   .RmtSet                                              ; [MIDI-v290]",
        "    subi.w  #12,d1                                               ; [MIDI-v290]",
        "    bra.w   .RmtMod                                              ; [MIDI-v290]",
        ".RmtSet:                                                         ; [MIDI-v290]",
        "    bset    d1,d2                                                ; [MIDI-v290]",
        "    move.w  d1,d3                                                ; [MIDI-v290]",
        ".RmtNx:                                                          ; [MIDI-v290]",
        "    dbf     d0,.RmtLp                                            ; [MIDI-v290]",
        "    move.w  d2,RAM_ACTIVE_MASK                                   ; [MIDI-v290]",
        "    move.w  d3,RAM_LEAD_PC                                       ; [MIDI-v290]",
        "    rts                                                          ; [MIDI-v290]",
        "MidiAllNotesOff:                                                 ; [MIDI-v290]",
        "    clr.w   RAM_MIDI_SUSTAIN    ; Clear CC 64 Sustain latch on Panic / All Notes Off ; [MIDI-v302]",
        "    clr.w   RAM_MIDI_HELD       ; Clear physical held-key bitmask                    ; [MIDI-v302]",
        "    clr.l   RAM_MIDI_SUSTMR     ; Clear all 5 per-slot sustain timers                ; [MIDI-v312]",
        "    clr.l   RAM_MIDI_SUSTMR+4   ;                                                    ; [MIDI-v312]",
        "    clr.w   RAM_MIDI_SUSTMR+8   ;                                                    ; [MIDI-v312]",
        "    lea     RAM_MIDI_NOTES,a2                                    ; [MIDI-v290]",
        "    moveq   #0,d5                                                ; [MIDI-v290]",
        ".ManLp:                                                          ; [MIDI-v290]",
        "    move.w  #$FFFF,(a2)+                                         ; [MIDI-v290]",
        "    move.w  d5,-(sp)                                             ; [MIDI-v290]",
        "    jsr     MidiKeyOffCh                                         ; [MIDI-v290]",
        "    move.w  (sp)+,d5                                             ; [MIDI-v290]",
        "    addq.w  #1,d5                                                ; [MIDI-v290]",
        "    cmpi.w  #5,d5                                                ; [MIDI-v290]",
        "    blt.w   .ManLp                                               ; [MIDI-v290]",
        "    clr.w   RAM_ACTIVE_MASK                                      ; [MIDI-v290]",
        "    move.w  #$FFFF,RAM_LEAD_PC                                   ; [MIDI-v290]",
        "    clr.w   RAM_PCM_ACTIVE                                       ; [MIDI-v290]",
        "    jsr     SyncPCMToZ80                                         ; [MIDI-v290]",
        "    jsr     SilencePSG                                           ; [MIDI-v290]",
        "    jmp     DrawScreen                                           ; [MIDI-v290]",
        "PmbDone:                                                         ; [MIDI-v290]",
        "    rts                                                          ; [MIDI-v290]",
        "TriggerMidiHarmVoice:               ; ADDED FOR MIDI (v292): d1=MIDI -> Ch0+Ch1+Ch3",
        "    move.w  d1,-(sp)",
        "    jsr     SyncModeSlots",
        "    move.w  (sp),d1",
        "    jsr     MidiNoteToPitch16",
        "    move.w  d4,RAM_SLIDE_CUR",
        "    lsr.w   #4,d4",
        "    move.w  RAM_HARM_INT,d0",
        "    add.w   d0,d0",
        "    lea     HarmStepTable,a0",
        "    move.w  (a0,d0.w),d3",
        "    jsr     CalcScaleInterval",
        "    lsl.w   #4,d1",
        "    move.w  d1,RAM_SLIDE_CUR+2",
        "    move.b  #$28,d0",
        "    move.b  #$00,d1",
        "    jsr     YMWrite0",
        "    move.b  #$01,d1",
        "    jsr     YMWrite0",
        "    move.b  #$04,d1",
        "    jsr     YMWrite0",
        "    move.w  RAM_INST_IDX,d0",
        "    move.w  d0,d2",
        "    cmpi.w  #10,RAM_ARTIC_MODE",
        "    beq.w   .TmhTri",
        "    cmpi.w  #11,RAM_ARTIC_MODE",
        "    bne.w   .TmhLd",
        ".TmhTri:",
        "    move.w  RAM_GTR_INST,d0",
        "    move.w  RAM_PNO_INST,d2",
        ".TmhLd:",
        "    move.w  d2,-(sp)",
        "    moveq   #0,d1",
        "    jsr     LoadFMPatch0",
        "    move.w  (sp)+,d0",
        "    moveq   #1,d1",
        "    jsr     LoadFMPatch0",
        "    moveq   #9,d0",
        "    moveq   #0,d1",
        "    jsr     LoadFMPatch1",
        "    move.w  RAM_SLIDE_CUR+2,d4",
        "    moveq   #1,d5",
        "    moveq   #5,d7",
        "    jsr     WriteVoicePitch",
        "    move.w  RAM_SLIDE_CUR,d4",
        "    moveq   #0,d5",
        "    clr.w   d7",
        "    jsr     WriteVoicePitch",
        "    move.w  RAM_SLIDE_CUR,d4",
        "    subi.w  #192,d4",
        "    bpl.w   .TmhBassOK",
        "    clr.w   d4",
        ".TmhBassOK:",
        "    moveq   #3,d5",
        "    clr.w   d7",
        "    jsr     WriteVoicePitch",
        "    move.b  #$28,d0",
        "    move.b  #$F0,d1",
        "    jsr     YMWrite0",
        "    move.b  #$F1,d1",
        "    jsr     YMWrite0",
        "    move.b  #$F4,d1",
        "    jsr     YMWrite0",
        "    move.w  (sp)+,d1",
        "    cmpi.w  #10,RAM_ARTIC_MODE",
        "    beq.w   .TmhPcm",
        "    cmpi.w  #11,RAM_ARTIC_MODE",
        "    bne.w   .TmhRet",
        ".TmhPcm:",
        "    move.w  RAM_SLIDE_CUR,RAM_SLIDE_CUR+4",
        "    jsr     TriggerPCMWave",
        ".TmhRet:",
        "    rts",
        "TriggerMidiDualVoice:               ; ADDED FOR MIDI (v292): d1=MIDI -> [GTR]+[PNO]+[PCM]",
        "    move.w  d1,-(sp)",
        "    jsr     SyncModeSlots",
        "    move.w  (sp)+,d1",
        "    jsr     MidiNoteToPitch16",
        "    move.w  d4,RAM_SLIDE_CUR",
        "    move.w  d4,RAM_SLIDE_CUR+2",
        "    move.w  d4,RAM_SLIDE_CUR+4",
        "    move.b  #$28,d0",
        "    move.b  #$00,d1",
        "    jsr     YMWrite0",
        "    move.b  #$01,d1",
        "    jsr     YMWrite0",
        "    move.w  RAM_GTR_INST,d0",
        "    moveq   #0,d1",
        "    jsr     LoadFMPatch0",
        "    move.w  RAM_PNO_INST,d0",
        "    moveq   #1,d1",
        "    jsr     LoadFMPatch0",
        "    move.w  RAM_SLIDE_CUR,d4",
        "    moveq   #0,d5",
        "    clr.w   d7",
        "    jsr     WriteVoicePitch",
        "    move.w  RAM_SLIDE_CUR+2,d4",
        "    moveq   #1,d5",
        "    moveq   #3,d7",
        "    jsr     WriteVoicePitch",
        "    move.b  #$28,d0",
        "    move.b  #$F0,d1",
        "    jsr     YMWrite0",
        "    move.w  RAM_ARTIC_MODE,d0",
        "    cmpi.w  #4,d0",
        "    beq.w   .TmdStagger",
        "    cmpi.w  #8,d0",
        "    beq.w   .TmdStagger",
        "    clr.w   $FF00BC",
        "    clr.w   RAM_DP_T2",
        "    move.b  #$F1,d1",
        "    jsr     YMWrite0",
        "    cmpi.w  #7,RAM_ARTIC_MODE",
        "    blt.w   .TmdRet",
        "    jmp     TriggerPCMWave",
        ".TmdStagger:",
        "    move.w  #DUAL_PLUS_DELAY,$FF00BC",
        "    cmpi.w  #8,RAM_ARTIC_MODE",
        "    bne.w   .TmdRet",
        "    move.w  #DUAL_PLUS_DELAY*2,RAM_DP_T2",
        "    move.w  RAM_SLIDE_CUR+4,d4",
        "    jmp     SetPCMStepGlobal",
        ".TmdRet:",
        "    rts",
        "TickMidiArp:                        ; ADDED FOR MIDI (v292): VBlank MIDI arpeggiator",
        "    lea     RAM_MIDI_SUSTMR,a2  ; Tick per-slot timed sustain countdowns (Modes 2..5) ; [MIDI-v312]",
        "    lea     RAM_MIDI_NOTES,a3   ; Point a3 to active MIDI note slots",
        "    moveq   #0,d5               ; Voice slot index d5 = 0..4",
        "    clr.w   d6                  ; Dirty flag: 1 if any timed voice expired this frame",
        ".TmaSusLp:",
        "    tst.w   (a2)                ; Is sustain timer active on slot d5?",
        "    beq.w   .TmaSusNx           ; 0 -> inactive, skip",
        "    subq.w  #1,(a2)             ; Decrement 60Hz sustain countdown",
        "    bne.w   .TmaSusNx           ; Still counting -> keep sounding",
        "    move.w  #$FFFF,(a3)         ; Timer reached 0 -> free MIDI note slot d5",
        "    lea     RAM_SLIDE_CUR,a0    ; Mark live voice pitch slot idle ($FFFF)",
        "    move.w  d5,d0",
        "    add.w   d0,d0",
        "    move.w  #$FFFF,(a0,d0.w)",
        "    movem.l d5-d6/a2-a3,-(sp)   ; Save loop registers across YMWrite0/YMWrite1",
        "    jsr     SoftenMidiVoiceRelease ; Set smooth YM2612 RR=5..6 fade tail on slot d5 ; [MIDI-v314]",
        "    move.w  2(sp),d5            ; Reload slot index d5 low word from movem.l d5-d6/a2-a3",
        "    jsr     MidiKeyOffCh        ; Send YM2612 Key-Off so hardware envelope fades smoothly",
        "    movem.l (sp)+,d5-d6/a2-a3   ; Restore loop registers",
        "    moveq   #1,d6               ; Mark dirty so Torus & UI redraw once after loop",
        ".TmaSusNx:",
        "    addq.l  #2,a2               ; Next timer word",
        "    addq.l  #2,a3               ; Next note word",
        "    addq.w  #1,d5               ; Next slot (0..4)",
        "    cmpi.w  #5,d5",
        "    blt.w   .TmaSusLp",
        "    tst.w   d6                  ; Did any timed sustain voice expire this tick?",
        "    beq.w   .TmaSusDone",
        "    jsr     MOffPostFlush       ; Rebuild Torus, silence mono/PCM if empty, and redraw",
        ".TmaSusDone:",
        "    tst.w   RAM_MIDI_LAST           ; Tick DUAL+/TRPL+ stagger blooms when MIDI key held",
        "    bmi.w   .TmaChkMode",
        "    tst.w   $FF00BC",
        "    beq.w   .TmaChkDp2",
        "    subq.w  #1,$FF00BC",
        "    bne.w   .TmaChkDp2",
        "    move.b  #$28,d0",
        "    move.b  #$F1,d1",
        "    jsr     YMWrite0",
        ".TmaChkDp2:",
        "    tst.w   RAM_DP_T2",
        "    beq.w   .TmaChkMode",
        "    subq.w  #1,RAM_DP_T2",
        "    bne.w   .TmaChkMode",
        "    jsr     EnablePCMDAC",
        ".TmaChkMode:",
        "    tst.w   RAM_MIDI_MODE",
        "    bne.w   .TmaDone",
        "    move.w  RAM_ARTIC_MODE,d2",
        "    cmpi.w  #5,d2",
        "    beq.w   .TmaGo",
        "    cmpi.w  #6,d2",
        "    beq.w   .TmaGo",
        "    cmpi.w  #9,d2",
        "    beq.w   .TmaGo",
        "    cmpi.w  #11,d2",
        "    bge.w   .TmaGo",
        "    rts",
        ".TmaGo:",
        "    lea     RAM_MIDI_NOTES,a2",
        "    lea     RAM_NOTE_BUF+20,a3",
        "    clr.w   d5",
        "    moveq   #4,d0",
        ".TmaColl:",
        "    move.w  (a2)+,d1",
        "    bmi.w   .TmaCollNx",
        "    move.w  d1,(a3)+",
        "    addq.w  #1,d5",
        ".TmaCollNx:",
        "    dbf     d0,.TmaColl",
        "    tst.w   d5",
        "    beq.w   .TmaDone",
        "    subq.w  #1,RAM_ARP_TIMER",
        "    bgt.w   .TmaDone",
        "    move.w  RAM_ARP_SPEED,d0",
        "    add.w   d0,d0",
        "    lea     ArpSpeedTable,a0",
        "    move.w  (a0,d0.w),RAM_ARP_TIMER",
        "    cmpi.w  #2,d5",
        "    blt.w   .TmaPick",
        "    move.w  d5,d6",
        "    subq.w  #2,d6",
        ".TmaSortOuter:",
        "    lea     RAM_NOTE_BUF+20,a3",
        "    move.w  d6,d7",
        ".TmaSortInner:",
        "    move.w  (a3),d0",
        "    cmp.w   2(a3),d0",
        "    ble.w   .TmaSortNoSw",
        "    move.w  2(a3),(a3)",
        "    move.w  d0,2(a3)",
        ".TmaSortNoSw:",
        "    addq.l  #2,a3",
        "    dbf     d7,.TmaSortInner",
        "    dbf     d6,.TmaSortOuter",
        ".TmaPick:",
        "    move.w  RAM_MIDI_STEP,d0",
        "    cmp.w   d5,d0",
        "    blt.w   .TmaIdxOK",
        "    move.w  d5,d0",
        "    subq.w  #1,d0",
        "    bpl.w   .TmaIdxOK",
        "    clr.w   d0",
        ".TmaIdxOK:",
        "    move.w  d0,-(sp)",
        "    jsr     AdvanceArpIndex",
        "    move.w  RAM_ARP_IDX,RAM_MIDI_STEP",
        "    move.w  (sp)+,d0",
        "    add.w   d0,d0",
        "    lea     RAM_NOTE_BUF+20,a3",
        "    move.w  (a3,d0.w),d1",
        "    move.w  d1,d0",
        "    addi.w  #5,d0",
        ".TmaMod12:",
        "    cmpi.w  #12,d0",
        "    blt.w   .TmaLeadPC",
        "    subi.w  #12,d0",
        "    bra.w   .TmaMod12",
        ".TmaLeadPC:",
        "    move.w  d0,RAM_LEAD_PC",
        "    move.w  RAM_ARTIC_MODE,d2",
        "    cmpi.w  #5,d2",
        "    beq.w   .TmaPArp",
        "    cmpi.w  #6,d2",
        "    beq.w   .TmaDual",
        "    cmpi.w  #9,d2",
        "    beq.w   .TmaDual",
        "    cmpi.w  #11,d2",
        "    beq.w   .TmaHarm",
        "    cmpi.w  #12,d2",
        "    beq.w   .TmaHarm",
        "    jsr     MidiNoteToPitch16",
        "    move.w  d4,RAM_SLIDE_CUR",
        "    cmpi.w  #2,RAM_MODE",
        "    bne.w   .TmaSingleFM",
        "    move.w  d4,RAM_SLIDE_CUR+4",
        "    jsr     TriggerPCMWave",
        "    bra.w   .TmaRedraw",
        ".TmaSingleFM:",
        "    move.w  d4,-(sp)",
        "    move.b  #$28,d0",
        "    move.b  #$00,d1",
        "    jsr     YMWrite0",
        "    move.w  RAM_INST_IDX,d0",
        "    moveq   #0,d1",
        "    jsr     LoadFMPatch0",
        "    move.w  (sp)+,d4",
        "    moveq   #0,d5",
        "    clr.w   d7",
        "    jsr     WriteVoicePitch",
        "    move.b  #$28,d0",
        "    move.b  #$F0,d1",
        "    jsr     YMWrite0",
        "    bra.w   .TmaRedraw",
        ".TmaPArp:",
        "    jsr     MidiNoteToPitch16",
        "    move.w  d4,-(sp)",
        "    move.b  #$28,d0",
        "    move.b  #$04,d1",
        "    jsr     YMWrite0",
        "    move.w  RAM_PNO_INST,d0",
        "    tst.w   RAM_MODE",
        "    beq.w   .TmaPaLd",
        "    move.w  RAM_GTR_INST,d0",
        ".TmaPaLd:",
        "    moveq   #0,d1",
        "    jsr     LoadFMPatch1",
        "    move.w  (sp)+,d4",
        "    moveq   #3,d5",
        "    clr.w   d7",
        "    jsr     WriteVoicePitch",
        "    move.b  #$28,d0",
        "    move.b  #$F4,d1",
        "    jsr     YMWrite0",
        "    bra.w   .TmaRedraw",
        ".TmaDual:",
        "    jsr     TriggerMidiDualVoice",
        "    bra.w   .TmaRedraw",
        ".TmaHarm:",
        "    jsr     TriggerMidiHarmVoice",
        ".TmaRedraw:",
        "    jsr     UpdateLivePSGLayer",
        "    jsr     TriggerDelayPedal",
        "    jsr     DrawScreen",
        ".TmaDone:",
        "    rts",
        "MidiNoteToPitch16:                  ; ADDED FOR MIDI (v295): locks MIDI 60 to RAM_LIVE_OCT",
        "    move.w  d1,d4",
        "    subi.w  #60,d4",
        "    move.w  RAM_LIVE_OCT,d0",
        "    mulu.w  #12,d0",
        "    add.w   d0,d4",
        "    cmpi.w  #12,d4",
        "    bge.w   .MntpOK",
        "    moveq   #12,d4",
        ".MntpOK:",
        "    lsl.w   #4,d4",
        "    rts",
        "MidiSusFramesTbl:                   ; [MIDI-v316]: 60Hz release durations for Modes 2..6",
        "    dc.w 30,90,180,360,720          ; 0.5s (30f), 1.5s (90f), 3.0s (180f), 6.0s (360f), 12.0s (720f)",
        "MidiPanZoneTbl:                     ; [MIDI-v305]: 0..25=PP, 26..51=OBXA, 52..76=NORM, 77..102=P5V, 103..127=P88",
        "    dc.b 2,1,0,3,4,0",
        "MidiWhiteToDegTbl:                  ; ADDED FOR MIDI (v292): C..B -> 0..6 (-1=black)",
        "    dc.b 0,-1,1,-1,2,3,-1,4,-1,5,-1,6",
        "ApplyMidiKeyMap:                    ; ADDED FOR MIDI (v292): maps d1 by RAM_MIDI_KEYS (0..3)",
        "    move.w  RAM_MIDI_KEYS,d2",
        "    beq.w   .AmkmRet",
        "    move.w  RAM_SCALE_IDX,d3",
        "    lsl.w   #6,d3",
        "    lea     ScaleTable,a2",
        "    move.w  (a2,d3.w),d4",
        "    beq.w   .AmkmRet",
        "    move.w  RAM_KEY_ROOT,d3",
        "    lea     RootShifts,a2",
        "    clr.w   d5",
        "    move.b  (a2,d3.w),d5",
        "    cmpi.w  #1,d2",
        "    beq.w   .AmkmSnap",
        "    lea     RAM_NOTE_BUF,a3",
        "    clr.w   d6",
        "    moveq   #0,d3",
        ".AmkmExt:",
        "    btst    d3,d4",
        "    beq.w   .AmkmExtNx",
        "    move.b  d3,(a3,d6.w)",
        "    addq.w  #1,d6",
        ".AmkmExtNx:",
        "    addq.w  #1,d3",
        "    cmpi.w  #12,d3",
        "    blt.w   .AmkmExt",
        "    cmpi.w  #2,d2",
        "    beq.w   .AmkmWhite",
        "    move.w  d1,d2                   ; Mode 3: CHROM-DEGREE (all 12 keys -> scale degrees)",
        "    subi.w  #60,d2",
        "    bra.w   .AmkmDegToNote",
        ".AmkmWhite:                         ; Mode 2: WHITE-DEGREE (white keys -> scale degrees)",
        "    move.w  d1,d0",
        "    clr.w   d3",
        ".AmkmWOct:",
        "    cmpi.w  #12,d0",
        "    blt.w   .AmkmWPC",
        "    subi.w  #12,d0",
        "    addq.w  #1,d3",
        "    bra.w   .AmkmWOct",
        ".AmkmWPC:",
        "    lea     MidiWhiteToDegTbl,a2",
        "    move.b  (a2,d0.w),d0",
        "    ext.w   d0",
        "    bpl.w   .AmkmWGot",
        "    move.w  #$FFFF,d1",
        "    rts",
        ".AmkmWGot:",
        "    subq.w  #5,d3",
        "    muls.w  #7,d3",
        "    add.w   d0,d3",
        "    move.w  d3,d2",
        ".AmkmDegToNote:",
        "    clr.w   d3",
        ".AmkmNegD:",
        "    tst.w   d2",
        "    bpl.w   .AmkmPosD",
        "    add.w   d6,d2",
        "    subi.w  #12,d3",
        "    bra.w   .AmkmNegD",
        ".AmkmPosD:",
        "    cmp.w   d6,d2",
        "    blt.w   .AmkmGotD",
        "    sub.w   d6,d2",
        "    addi.w  #12,d3",
        "    bra.w   .AmkmPosD",
        ".AmkmGotD:",
        "    clr.w   d1",
        "    move.b  (a3,d2.w),d1",
        "    add.w   d3,d1",
        "    add.w   d5,d1",
        "    addi.w  #60,d1",
        "    bra.w   .AmkmClamp",
        ".AmkmSnap:                          ; Mode 1: SCALE SNAP (nearest scale pitch)",
        "    move.w  d1,d0",
        "    sub.w   d5,d0",
        "    addi.w  #24,d0",
        ".AmkmSMod:",
        "    cmpi.w  #12,d0",
        "    blt.w   .AmkmSPos",
        "    subi.w  #12,d0",
        "    bra.w   .AmkmSMod",
        ".AmkmSPos:",
        "    btst    d0,d4",
        "    bne.w   .AmkmRet",
        "    moveq   #1,d3",
        ".AmkmSLp:",
        "    move.w  d0,d2",
        "    sub.w   d3,d2",
        "    bpl.w   .AmkmDnOK",
        "    addi.w  #12,d2",
        ".AmkmDnOK:",
        "    btst    d2,d4",
        "    beq.w   .AmkmTryUp",
        "    sub.w   d3,d1",
        "    bra.w   .AmkmClamp",
        ".AmkmTryUp:",
        "    move.w  d0,d2",
        "    add.w   d3,d2",
        "    cmpi.w  #12,d2",
        "    blt.w   .AmkmUpOK",
        "    subi.w  #12,d2",
        ".AmkmUpOK:",
        "    btst    d2,d4",
        "    beq.w   .AmkmSNx",
        "    add.w   d3,d1",
        "    bra.w   .AmkmClamp",
        ".AmkmSNx:",
        "    addq.w  #1,d3",
        "    cmpi.w  #7,d3",
        "    blt.w   .AmkmSLp",
        ".AmkmClamp:",
        "    cmpi.w  #12,d1",
        "    bge.w   .AmkmHi",
        "    moveq   #12,d1",
        ".AmkmHi:",
        "    cmpi.w  #107,d1",
        "    ble.w   .AmkmRet",
        "    moveq   #107,d1",
        ".AmkmRet:",
        "    rts",
        "",
        "UpdateLiveScaleSynth:",
        "    ; Pad 2 Start (bit 7 of RAM_PAD2_NEW) cycles Master Concert Tuning",
        "    cmpi.w  #5,RAM_ARTIC_MODE",
        "    blt.w   .ChkTuneBtn",
        "    btst    #7,RAM_PAD2_CUR+1",
        "    beq.w   .ChkTuneBtn",
        "    btst    #3,RAM_PAD2_6NEW+1",
        "    beq.w   .ChkTuneBtn",
        "    subq.w  #1,RAM_ARP_SPEED",
        "    bpl.w   .SpdBackOK",
        "    move.w  #ARP_SPEED_COUNT-1,RAM_ARP_SPEED",
        ".SpdBackOK:",
        "    jsr     DrawScreen",
        "    bra.w   .NoTuneChg",
        ".ChkTuneBtn:",
        "    move.w  RAM_PAD2_NEW,d0",
        "    btst    #7,d0",
        "    beq.w   .NoTuneChg",
        "    cmpi.w  #5,RAM_ARTIC_MODE",
        "    blt.w   .DoTuneChg",
        "    addq.w  #1,RAM_ARP_SPEED",
        "    cmpi.w  #ARP_SPEED_COUNT,RAM_ARP_SPEED",
        "    blt.w   .SpdRedraw",
        "    clr.w   RAM_ARP_SPEED",
        ".SpdRedraw:",
        "    jsr     DrawScreen",
        "    bra.w   .NoTuneChg",
        ".DoTuneChg:",
        "    ; WHAT: Refresh cached RAM_ROT_FNUM ($FF0120) when Pad 2 Start cycles 440/432/444/415 Hz.",
        "    ; HOW : Call RebuildRotatedFNum before UpdateLivePSGLayer & DrawScreen.",
        "    ; WHY : FM, PSG, and [PCM] all read RAM_ROT_FNUM; without this, pitch stayed at 440 Hz.",
        "    addq.w  #1,RAM_TUNING_IDX",
        "    andi.w  #3,RAM_TUNING_IDX",
        "    jsr     RebuildRotatedFNum",
        "    jsr     UpdateLivePSGLayer    ; Re-sync PSG pitch to new concert Hz",
        "    jsr     DrawScreen",
        ".NoTuneChg:",
        "    tst.w   RAM_ACTIVE_MASK",
        "    beq.w   .ChkModeWhammy",
        "    tst.w   RAM_P1_ABC_NOTES",
        "    bne.w   .ChkModeWhammy",
        "    btst    #5,RAM_PAD_CUR+1",
        "    beq.w   .ChkPad1B",
        "    move.w  RAM_BEND_OFFSET,d2",
        "    subq.w  #8,d2",
        "    cmpi.w  #-96,d2",
        "    bge.w   .ApplyCtxBnd",
        "    move.w  #-96,d2",
        "    bra.w   .ApplyCtxBnd",
        ".ChkPad1B:",
        "    btst    #6,RAM_PAD_CUR+1",
        "    bne.w   .ChkModeWhammy",
        "    btst    #4,RAM_PAD_CUR+1",
        "    beq.w   .ChkModeWhammy",
        "    move.w  RAM_BEND_OFFSET,d2",
        "    addq.w  #6,d2",
        "    cmpi.w  #48,d2",
        "    ble.w   .ApplyCtxBnd",
        "    move.w  #48,d2",
        ".ApplyCtxBnd:",
        "    cmp.w   RAM_BEND_OFFSET,d2",
        "    beq.w   .VibDone",
        "    move.w  d2,RAM_BEND_OFFSET",
        "    jsr     RefreshLiveBend",
        "    bra.w   .VibDone",
        ".ChkModeWhammy:",
        "    ; Hold Pad 1 Mode (bit 3 of RAM_PAD1_6CUR) -> Whammy / Deep LFO Vibrato Swell",
        "    move.w  RAM_PAD1_6CUR,d0",
        "    btst    #3,d0",
        "    beq.w   .ChkVibRel",
        "    tst.w   RAM_VIB_HELD",
        "    bne.w   .VibBend",
        "    move.w  #1,RAM_VIB_HELD",
        "    move.b  #$22,d0",
        "    move.b  #$0E,d1",
        "    jsr     YMWrite0",
        "    move.b  #$B4,d0",
        "    move.b  #$CE,d1",
        "    jsr     YMWrite0",
        "    move.b  #$B5,d0",
        "    move.b  #$CE,d1",
        "    jsr     YMWrite0",
        "    move.b  #$B6,d0",
        "    move.b  #$CE,d1",
        "    jsr     YMWrite0",
        ".VibBend:",
        "    clr.w   d2",
        "    move.w  RAM_PAD_CUR,d1",
        "    btst    #0,d1",
        "    beq.w   .BnD",
        "    move.w  #48,d2",
        ".BnD:",
        "    btst    #1,d1",
        "    beq.w   .BnS",
        "    move.w  #-96,d2",
        ".BnS:",
        "    cmp.w   RAM_BEND_OFFSET,d2",
        "    beq.w   .VibDone",
        "    move.w  d2,RAM_BEND_OFFSET",
        "    jsr     RefreshLiveBend",
        "    bra.w   .VibDone",
        ".ChkVibRel:",
        "    tst.w   RAM_MIDI_LAST       ; Is an external MIDI note currently held? ; [MIDI-v304]",
        "    bpl.w   .NoBndClr           ; Yes -> hold MIDI Pitch Bend ($E0) without spring-back",
        "    move.w  RAM_BEND_OFFSET,d2",
        "    beq.w   .NoBndClr",
        "    bpl.w   .SprDn",
        "    addi.w  #12,d2",
        "    ble.w   .SprSt",
        "    clr.w   d2",
        "    bra.w   .SprSt",
        ".SprDn:",
        "    subi.w  #12,d2",
        "    bge.w   .SprSt",
        "    clr.w   d2",
        ".SprSt:",
        "    move.w  d2,RAM_BEND_OFFSET",
        "    jsr     RefreshLiveBend",
        ".NoBndClr:",
        "    tst.w   RAM_VIB_HELD",
        "    beq.w   .VibDone",
        "    clr.w   RAM_VIB_HELD",
        "    jsr     ApplyGlobalLFO        ; Restore LFO speed (or Auto Vibrato rate) after whammy release",
        "    move.w  RAM_INST_IDX,d0",
        "    mulu.w  #26,d0",
        "    lea     FMPatchBank,a0",
        "    adda.w  d0,a0",
        "    move.b  25(a0),d1",
        "    clr.w   d2                  ; Lead channel 0 on whammy release",
        "    jsr     ApplyAutoVibB4      ; Restore opt-in AUTO VIBRATO depth on whammy release",
        "    move.b  #$B4,d0",
        "    jsr     YMWrite0",
        "    move.b  #$B5,d0",
        "    jsr     YMWrite0",
        "    move.b  #$B6,d0",
        "    jsr     YMWrite0",
        ".VibDone:",
        # WHY & HOW SUSTAINED-NOTE ANALOG DRIFT WORKS (v279):
        # - Modes 5..8 (SOFT/WARM/WILD/LUSH+DRIFT) refresh active held voices (RAM_SLIDE_CUR >= 0)
        #   every 8 VBlank frames (~7.5 Hz = ~133ms steps) so sustained chords & leads slowly
        #   wander like warming analog VCOs without 60Hz buzz or touching Modes 0..4.
        "    cmpi.w  #5,RAM_VOICE_DETUNE",
        "    blt.w   .NoSustDrift",
        "    addq.w  #1,RAM_DRIFT_TICK     ; Advance free-running drift frame counter",
        "    tst.w   RAM_ACTIVE_MASK",
        "    beq.w   .NoSustDrift",
        "    move.w  RAM_DRIFT_TICK,d0",
        "    andi.w  #7,d0               ; Refresh held voices every 8 frames (~7.5 Hz)",
        "    bne.w   .NoSustDrift",
        "    lea     RAM_SLIDE_CUR,a2",
        "    lea     RAM_SLIDE_DET,a4",
        "    moveq   #0,d5",
        ".SustDriftLp:",
        "    move.w  (a2)+,d4",
        "    bmi.w   .SustDriftNx",
        "    move.w  (a4),d7",
        "    move.w  d5,-(sp)",
        "    jsr     WriteVoicePitch",
        "    move.w  (sp)+,d5",
        ".SustDriftNx:",
        "    addq.l  #2,a4",
        "    addq.w  #1,d5",
        "    cmpi.w  #5,d5",
        "    blt.w   .SustDriftLp",
        ".NoSustDrift:",
        "    move.w RAM_PAD2_NEW,d0",
        "    move.w RAM_PAD1_6CUR,d1",
        "    btst #3,d1",
        "    beq.w .ChkOctUD",
        "    btst #0,d0",
        "    beq.w .NoDlyU",
        "    addq.w #1,RAM_DLY_MODE",
        "    cmpi.w #4,RAM_DLY_MODE",
        "    blt.w .DlyRedraw",
        "    clr.w RAM_DLY_MODE",
        "    bra.w .DlyRedraw",
        ".NoDlyU:",
        "    btst #1,d0",
        "    beq.w .NoOctDn",
        "    subq.w #1,RAM_DLY_MODE",
        "    bpl.w .DlyRedraw",
        "    move.w #3,RAM_DLY_MODE",
        ".DlyRedraw:",
        "    bsr.w DrawScreen",
        "    bra.w .NoOctDn",
        ".ChkOctUD:",
        "    btst #0,d0",
        "    beq.w .NoOctUp",
        "    cmpi.w #7,RAM_LIVE_OCT",
        "    bge.w .NoOctUp",
        "    addq.w #1,RAM_LIVE_OCT",
        "    bsr.w DrawScreen",
        ".NoOctUp:",
        "    move.w RAM_PAD2_NEW,d0",
        "    btst #1,d0",
        "    beq.w .NoOctDn",
        "    cmpi.w #1,RAM_LIVE_OCT",
        "    ble.w .NoOctDn",
        "    subq.w #1,RAM_LIVE_OCT",
        "    bsr.w DrawScreen",
        ".NoOctDn:",
        "    ; Controller 2 Left/Right cycles Articulation Mode: 0=POLY, 1=LEGA, 2=HARM",
        "    move.w RAM_PAD2_NEW,d0",
        "    move.w RAM_PAD1_6CUR,d1",
        "    btst #3,d1",
        "    beq.w .ChkArtLR",
        "    btst #2,d0",
        "    beq.w .NoSubL",
        "    subq.w #1,RAM_SH1_SUB",
        "    bpl.w .SubRedraw",
        "    move.w #10,RAM_SH1_SUB",
        "    bra.w .SubRedraw",
        "    .NoSubL: btst #3,d0",
        "    beq.w .BuildMask",
        "    addq.w #1,RAM_SH1_SUB",
        "    cmpi.w #11,RAM_SH1_SUB",
        "    blt.w .SubRedraw",
        "    clr.w RAM_SH1_SUB",
        "    .SubRedraw: bsr.w UpdateLivePSGLayer",
        "    bsr.w DrawScreen",
        "    bra.w .BuildMask",
        ".ChkArtLR:",
        "    ; Pad 2 Left/Right cycles 12 Articulation Modes (0..8 Single/Dual, 9=TRIPL, 10=TRPL+, 11=T+ARP)",
        "    btst    #2,d0",
        "    beq.w .NoArtL",
        "    jsr     .KillAllLive",
        "    subq.w  #1,RAM_ARTIC_MODE",
        "    bpl.w   .ArtRedraw",
        "    move.w  #13,RAM_ARTIC_MODE",
        "    bra.w   .ArtRedraw",
        ".NoArtL:",
        "    btst    #3,d0",
        "    beq.w   .BuildMask",
        "    jsr     .KillAllLive",
        "    addq.w  #1,RAM_ARTIC_MODE",
        "    cmpi.w  #14,RAM_ARTIC_MODE",
        "    blt.w   .ArtRedraw",
        "    clr.w   RAM_ARTIC_MODE",
        ".ArtRedraw:",
        "    jsr     SyncModeSlots",
        "    jsr     DrawScreen",
        "",
        ".BuildMask:",
        "    ; Build 9-bit held mask across Pad1(X,Y,Z) + Pad2(A,B,C,X,Y,Z)",
        "    clr.w   d4",
        "    move.w  RAM_PAD1_6CUR,d0",
        "    btst    #2,d0               ; Pad 1 X -> Degree 1",
        "    beq.w   .B1",
        "    bset    #0,d4",
        ".B1:",
        "    btst    #1,d0               ; Pad 1 Y -> Degree 2",
        "    beq.w   .B2",
        "    bset    #1,d4",
        ".B2:",
        "    btst    #0,d0               ; Pad 1 Z -> Degree 3",
        "    beq.w   .B3",
        "    bset    #2,d4",
        ".B3:",
        "    move.w  RAM_PAD2_CUR,d0",
        "    btst    #6,d0               ; Pad 2 A -> Degree 4",
        "    beq.w   .B4",
        "    bset    #3,d4",
        ".B4:",
        "    btst    #4,d0               ; Pad 2 B -> Degree 5",
        "    beq.w   .B5",
        "    bset    #4,d4",
        ".B5:",
        "    btst    #5,d0               ; Pad 2 C -> Degree 6",
        "    beq.w   .B6",
        "    bset    #5,d4",
        ".B6:",
        "    move.w  RAM_PAD2_6CUR,d0",
        "    btst    #2,d0               ; Pad 2 X -> Degree 7",
        "    beq.w   .B7",
        "    bset    #6,d4",
        ".B7:",
        "    btst    #1,d0               ; Pad 2 Y -> Degree 8",
        "    beq.w   .B8",
        "    bset    #7,d4",
        ".B8:",
        "    btst    #0,d0               ; Pad 2 Z -> Degree 9",
        "    beq.w   .ChkP1ABCNotes",
        "    bset    #8,d4",
        ".ChkP1ABCNotes:",
        "    tst.w   RAM_P1_ABC_NOTES",
        "    beq.w   .DispatchArt",
        "    move.w  RAM_PAD_CUR,d0",
        "    btst    #6,d0               ; Pad 1 A -> Bit 9  (Scale Degree -3)",
        "    beq.w   .NoP1ANote",
        "    bset    #9,d4",
        ".NoP1ANote:",
        "    btst    #4,d0               ; Pad 1 B -> Bit 10 (Scale Degree -2)",
        "    beq.w   .NoP1BNote",
        "    bset    #10,d4",
        ".NoP1BNote:",
        "    btst    #5,d0               ; Pad 1 C -> Bit 11 (Scale Degree -1)",
        "    beq.w   .DispatchArt",
        "    bset    #11,d4",
        "",
        ".DispatchArt:",
        "    tst.w   d4                      ; Joypad buttons held?",
        "    beq.w   .DispJoyIdle            ; No -> check if Joypad just released",
        "    move.w  #1,RAM_JOY_ACTIVE       ; Mark Joypad note play active ; [MIDI-v315]",
        "    bra.w   .DispatchJoyArt         ; Run Joypad synth engine",
        ".DispJoyIdle:",
        "    tst.w   RAM_JOY_ACTIVE          ; Did Joypad just release from an active note? ; [MIDI-v315]",
        "    beq.w   .DispChkMidi            ; Already idle -> skip if MIDI is active",
        "    clr.w   RAM_JOY_ACTIVE          ; Clear active flag and run 1 Joypad release pass",
        "    bra.w   .DispatchJoyArt         ; Send Key-Off to Joypad voices cleanly",
        ".DispChkMidi:",
        "    tst.w   RAM_MIDI_LAST           ; External MIDI key/sustain held while Joypad idle?",
        "    bpl.w   .LiveDone               ; Keep MIDI voices & timers untouched!",
        ".DispatchJoyArt:",
        "    move.w  RAM_ARTIC_MODE,d0",
        "    beq.w   .PolyMode",
        "    cmpi.w  #3,d0",
        "    beq.w   .DualMode",
        "    cmpi.w  #4,d0",
        "    beq.w   .DualMode",
        "    cmpi.w  #7,d0",
        "    beq.w   .DualMode          ; Mode 7 = [TRIPL] ([GTR] + [PNO] + [PCM] unison)",
        "    cmpi.w  #8,d0",
        "    beq.w   .DualMode          ; Mode 8 = [TRPL+] ([GTR] -> [PNO] -> [PCM] staggered bloom)",
        "    cmpi.w  #5,d0",
        "    beq.w   .PArpMode",
        "    cmpi.w  #6,d0",
        "    beq.w   .ArpMode           ; Mode 6  = [D+ARP]",
        "    cmpi.w  #9,d0",
        "    beq.w   .ArpMode           ; Mode 9  = [T+ARP] (restored right after [TRPL+]!)",
        "    cmpi.w  #11,d0",
        "    bge.w   .ArpMode           ; Modes 11=[TARPH], 12=[ARPH], 13=[ARP]",
        "    bra.w   .MonoArticMode     ; Modes 1=[LEGA], 2=[HARM], 10=[T+HRM]",
        "",
        "; ----------------------------------------------------------------------------",
        "; MODE 0: 3-VOICE POLYPHONIC CHORDS (YM2612 Bank 0 Ch1, Ch2, Ch3)",
        "; ----------------------------------------------------------------------------",
        ".PolyMode:",
        "    cmpi.w  #2,RAM_MODE             ; In [PCM] slot: bypass 3-voice FM allocator so 3rd/Nth presses never drop!",
        "    beq.w   .PolyDirectPCM",
        "    move.w  d4,-(sp)            ; Save held 9-bit mask at (sp)",
        "    ; 1) Release any voice whose assigned button is no longer held",
        "    lea     RAM_POLY_BTNS,a2",
        "    lea     RAM_POLY_PCS,a3",
        "    clr.w   d5                  ; Voice index 0..2",
        "    clr.w   d7                  ; Dirty redraw flag",
        ".RelLoop:",
        "    move.w  (a2),d6",
        "    bmi.w   .RelNext",
        "    btst    d6,d4",
        "    bne.w   .RelNext",
        "    move.w  #$FFFF,(a2)",
        "    move.w  #$FFFF,(a3)",
        "    lea     RAM_SLIDE_CUR,a0",
        "    move.w  d5,d0",
        "    add.w   d0,d0",
        "    move.w  #$FFFF,(a0,d0.w)",
        "    move.b  #$28,d0",
        "    move.b  d5,d1               ; Key-Off voice d5 (0, 1, or 2)",
        "    jsr     YMWrite0",
        "    cmpi.w  #2,RAM_MODE",
        "    bne.w   .RelMarkDirty",
        "    tst.w   (sp)                ; Any scale buttons still held?",
        "    bne.w   .RelMarkDirty",
        "    clr.w   RAM_PCM_ACTIVE",
        "    jsr     SyncPCMToZ80      ; Stop [PCM] wavetable immediately when last button releases!",
        "    move.b  #$2A,d0",
        "    move.b  #$80,d1             ; Park DAC at center silence ($80)",
        "    jsr     YMWrite0",
        ".RelMarkDirty:",
        "    moveq   #1,d7",
        ".RelNext:",
        "    addq.l  #2,a2",
        "    addq.l  #2,a3",
        "    addq.w  #1,d5",
        "    cmpi.w  #3,d5",
        "    blt.w   .RelLoop",
        "",
        "    ; 2) Scan buttons 0..8: allocate any newly held button not yet assigned",
        "    move.w  (sp),d4",
        "    moveq   #0,d6               ; Button index 0..8",
        ".AllocScan:",
        "    btst    d6,d4",
        "    beq.w   .AllocNext",
        "    lea     RAM_POLY_BTNS,a2",
        "    cmp.w   0(a2),d6",
        "    beq.w   .AllocNext",
        "    cmp.w   2(a2),d6",
        "    beq.w   .AllocNext",
        "    cmp.w   4(a2),d6",
        "    beq.w   .AllocNext",
        "    moveq   #0,d5",
        ".FindSlot:",
        "    move.w  d5,d0",
        "    add.w   d0,d0",
        "    tst.w   (a2,d0.w)",
        "    bmi.w   .GotSlot",
        "    addq.w  #1,d5",
        "    cmpi.w  #3,d5",
        "    blt.w   .FindSlot",
        "    bra.w   .AllocDone          ; All 3 voices busy",
        ".GotSlot:",
        "    move.w  d6,(a2,d0.w)",
        "    move.w  d5,-(sp)",
        "    move.w  d6,-(sp)",
        "    jsr     CalcScaleDegreePitch ; Returns d4 = pitch << 4, d1 = pitch class 0..11",
        "    move.w  (sp)+,d6",
        "    move.w  (sp)+,d5",
        "    lea     RAM_POLY_PCS,a3",
        "    move.w  d5,d0",
        "    add.w   d0,d0",
        "    move.w  d1,(a3,d0.w)",
        "    ; Preserve d4 (pitch<<4), d5 (voice 0..2), d6 (button 0..8) across YMWrite0/LoadFMPatch0",
        "    move.w  d4,-(sp)",
        "    move.w  d5,-(sp)",
        "    move.w  d6,-(sp)",
        "    move.b  #$28,d0",
        "    move.b  2(sp),d1            ; Key-Off voice d5",
        "    jsr     YMWrite0",
        "    move.w  RAM_INST_IDX,d0",
        "    move.w  2(sp),d1            ; Load active patch into voice d5 (0, 1, or 2)",
        "    jsr     LoadFMPatch0",
        "    move.w  2(sp),d5",
        "    cmpi.w  #1,d5",
        "    bne.w   .NoCh2PanFix",
        "    move.w  RAM_INST_IDX,d0",
        "    mulu.w  #26,d0",
        "    lea     FMPatchBank,a0",
        "    adda.w  d0,a0",
        "    move.b  25(a0),d1           ; Restore centered L+R stereo byte on Ch2",
        "    tst.w   RAM_STEREO_MODE     ; Preserve OB-XA / Ping-Pong Ch2 pan when active",
        "    bne.w   .SkipCh2Pan_1",
        "    move.b  #$B5,d0",
        "    jsr     YMWrite0",
        ".SkipCh2Pan_1:",
        ".NoCh2PanFix:",
        "    move.w  (sp)+,d6",
        "    move.w  (sp)+,d5",
        "    move.w  (sp)+,d4            ; Restore d4 = pitch << 4",
        "    move.w  d5,-(sp)",
        "    move.w  d6,-(sp)",
        "    move.w  d7,-(sp)",
        "    lea     RAM_SLIDE_CUR,a0",
        "    move.w  d5,d0",
        "    add.w   d0,d0",
        "    move.w  d4,(a0,d0.w)",
        "    clr.w   d7                  ; Detune = 0",
        "    jsr     WriteVoicePitch     ; Sets F-Num & Block for voice d5 using pitch d4",
        "    move.w  (sp)+,d7",
        "    move.w  (sp)+,d6",
        "    move.w  (sp)+,d5",
        "    cmpi.w  #2,RAM_MODE",
        "    bne.w   .PolyFMKeyOn",
        "    move.w  d6,RAM_PCM_LAST_BTN ; Record newest pressed scale button for Last-Note priority",
        "    bra.w   .PolyNextMark",
        ".PolyFMKeyOn:",
        "    move.b  #$28,d0",
        "    move.b  #$F0,d1",
        "    or.b    d5,d1               ; Key-On all 4 operators of voice d5",
        "    jsr     YMWrite0",
        ".PolyNextMark:",
        "    moveq   #1,d7",
        ".AllocNext:",
        "    move.w  (sp),d4",
        "    addq.w  #1,d6",
        "    cmpi.w  #12,d6",
        "    blt.w   .AllocScan",
        ".AllocDone:",
        "    addq.l  #2,sp               ; Pop saved held mask",
        "    clr.w   d2",
        "    move.w  #$FFFF,d3",
        "    lea     RAM_POLY_PCS,a3",
        "    moveq   #2,d0",
        ".MaskLp:",
        "    move.w  (a3)+,d1",
        "    bmi.w   .MaskNx",
        "    bset    d1,d2",
        "    move.w  d1,d3",
        ".MaskNx:",
        "    dbf     d0,.MaskLp",
        "    move.w  d2,RAM_ACTIVE_MASK",
        "    move.w  d3,RAM_LEAD_PC",
        "    cmpi.w  #2,RAM_MODE",
        "    bne.w   .PolyPsgSync",
        "    tst.w   d7",
        "    beq.w   .PolyPsgSync",
        "    jsr     ApplyPCMPrioPoly    ; Update [PCM] voice by RAM_PCM_NOTE_PRIO (returns to held note on release!)",
        ".PolyPsgSync:",
        "    jsr     UpdateLivePSGLayer",
        "    tst.w   d7",
        "    beq.w   .LiveDone",
        "    jsr     TriggerDelayPedal",
        "    tst.w   d7",
        "    beq.w   .LiveDone",
        "    jsr     DrawScreen",
        "    rts                     ; Stop [GTR]/[PNO] .PolyMode from falling through into .PolyDirectPCM!",
        ".PolyDirectPCM:",
        "    ; Direct monophonic [PCM] dispatcher for [POLY] mode: tracks all 9 buttons via RAM_PCM_NOTE_PRIO",
        "    move.w  d4,d0",
        "    move.w  RAM_POLY_BTNS,d1        ; Load previous 9-bit button mask (68000 EOR requires Dn source)",
        "    eor.w   d1,d0                   ; Compare current 9-bit button mask against previous frame mask",
        "    beq.w   .LiveDone               ; No button change -> keep sounding smoothly",
        "    move.w  d4,d5",
        "    and.w   d0,d5                   ; d5 = newly pressed button bits this frame",
        "    move.w  d4,RAM_POLY_BTNS        ; Store current 9-bit mask for next frame edge detection",
        "    tst.w   d4",
        "    bne.w   .PdpPick",
        "    clr.w   RAM_ACTIVE_MASK",
        "    move.w  #$FFFF,RAM_LEAD_PC",
        "    clr.w   RAM_PCM_ACTIVE",
        "    move.w  #$FFFF,RAM_PCM_LAST_BTN",
        "    jsr     SyncPCMToZ80",
        "    jsr     UpdateLivePSGLayer",
        "    jsr     DrawScreen",
        "    rts",
        ".PdpPick:",
        "    jsr     SelectMonoBtnByPrio     ; Picks d6 by RAM_PCM_NOTE_PRIO (0=Last, 1=High, 2=Low, 3=First)",
        "    tst.w   d6",
        "    bmi.w   .LiveDone",
        "    jsr     CalcScaleDegreePitch    ; Returns d4 = pitch << 4, d1 = pitch class 0..11",
        "    move.w  d1,RAM_LEAD_PC",
        "    clr.w   d2",
        "    bset    d1,d2",
        "    move.w  d2,RAM_ACTIVE_MASK",
        "    move.w  d4,RAM_SLIDE_CUR",
        "    jsr     TriggerPCMWave",
        "    jsr     UpdateLivePSGLayer",
        "    jsr     TriggerDelayPedal",
        "    jsr     DrawScreen",
        ".LiveDone:",
        "    rts",
        "",
        "; ----------------------------------------------------------------------------",
        "; MODES 1 & 2: LEGATO GLIDE (LEGA) & TWIN-LEAD AUTO-HARMONY (HARM)",
        "; ----------------------------------------------------------------------------",
        ".ArpMode:",
        "    tst.w   d4",
        "    bne.w   .ArpHeld",
        "    cmpi.w  #$FFFF,RAM_LIVE_BTN",
        "    beq.w   .LiveDone",
        "    jsr     .KillAllLive",
        "    jsr     DrawScreen",
        "    rts",
        ".ArpHeld:",
        "    subq.w  #1,RAM_ARP_TIMER",
        "    bgt.w   .LiveDone",
        "    move.w  RAM_ARP_SPEED,d0",
        "    add.w   d0,d0",
        "    lea     ArpSpeedTable,a0",
        "    move.w  (a0,d0.w),RAM_ARP_TIMER",
        "    lea     RAM_POLY_BTNS,a2",
        "    clr.w   d5                  ; Count of held notes (1..3)",
        "    moveq   #0,d6",
        "    lea     PitchRankToBtn,a1",
        "    clr.w   d2",
        ".ArpScan:",
        "    moveq   #0,d6",
        "    move.b  0(a1,d2.w),d6",
        "    btst    d6,d4",
        "    beq.w   .ArpNextB",
        "    move.w  d5,d0",
        "    add.w   d0,d0",
        "    move.w  d6,(a2,d0.w)",
        "    addq.w  #1,d5",
        "    cmpi.w  #3,d5",
        "    bge.w   .ArpGotList",
        ".ArpNextB:",
        "    addq.w  #1,d2",
        "    cmpi.w  #12,d2",
        "    blt.w   .ArpScan",
        ".ArpGotList:",
        "    move.w  RAM_ARP_IDX,d0",
        "    cmp.w   d5,d0",
        "    blt.w   .ArpIdxOK",
        "    move.w  d5,d0",
        "    subq.w  #1,d0               ; Clamp smoothly to top remaining held note on finger release",
        "    bpl.w   .ArpIdxOK",
        "    clr.w   d0",
        ".ArpIdxOK:",
        "    jsr     AdvanceArpIndex       ; Advances RAM_ARP_IDX by RAM_ARP_DIR (0=UP, 1=DOWN, 2=UP-DOWN)",
        "    add.w   d0,d0",
        "    move.w  (a2,d0.w),d6        ; Button index to sound on this arp tick",
        "    move.w  d6,RAM_LIVE_BTN",
        "    cmpi.w  #6,RAM_ARTIC_MODE",
        "    beq.w   .DArpTrig",
        "    cmpi.w  #9,RAM_ARTIC_MODE",
        "    beq.w   .DArpTrig          ; Mode 9  = [T+ARP] ([GTR] + [PNO] + [PCM] triple arp!)",
        "    cmpi.w  #11,RAM_ARTIC_MODE",
        "    beq.w   .DoHarmTrig        ; Mode 11 = [TARPH] (Triple harmonized arp + [PCM])",
        "    cmpi.w  #12,RAM_ARTIC_MODE",
        "    beq.w   .DoHarmTrig        ; Mode 12 = [ARPH] (Single-slot harmonized arp)",
        "    jsr     CalcScaleDegreePitch",
        "    move.w  d1,RAM_LEAD_PC",
        "    clr.w   d2",
        "    bset    d1,d2",
        "    move.w  d2,RAM_ACTIVE_MASK",
        "    move.w  d4,RAM_SLIDE_CUR",
        "    cmpi.w  #2,RAM_MODE",
        "    bne.w   .ArpSingleFM",
        "    jsr     TriggerPCMWave      ; In [PCM] slot: arpeggiate pitched PCM wavetable",
        "    bra.w   .ArpPostTrig",
        ".ArpSingleFM:",
        "    move.w  d4,-(sp)",
        "    move.b  #$28,d0",
        "    move.b  #$00,d1",
        "    jsr     YMWrite0",
        "    move.w  RAM_INST_IDX,d0",
        "    moveq   #0,d1",
        "    jsr     LoadFMPatch0",
        "    move.w  (sp)+,d4",
        "    moveq   #0,d5",
        "    clr.w   d7",
        "    jsr     WriteVoicePitch",
        "    move.b  #$28,d0",
        "    move.b  #$F0,d1",
        "    jsr     YMWrite0",
        ".ArpPostTrig:",
        "    jsr     UpdateLivePSGLayer",
        "    jsr     TriggerDelayPedal",
        "    jsr     DrawScreen",
        "    rts",
        "",
        ".MonoArticMode:",
        "    tst.w   d4",
        "    bne.w   .MonoHeld",
        "    cmpi.w  #$FFFF,RAM_LIVE_BTN",
        "    beq.w   .LiveDone",
        "    jsr     .KillAllLive",
        "    jsr     DrawScreen",
        "    rts",
        ".MonoHeld:",
        "    clr.w   d5",
        "    move.w  RAM_PAD1_6NEW,d0",
        "    btst    #2,d0",
        "    beq.w   .MN1",
        "    bset    #0,d5",
        ".MN1:",
        "    btst    #1,d0",
        "    beq.w   .MN2",
        "    bset    #1,d5",
        ".MN2:",
        "    btst    #0,d0",
        "    beq.w   .MN3",
        "    bset    #2,d5",
        ".MN3:",
        "    move.w  RAM_PAD2_NEW,d0",
        "    btst    #6,d0",
        "    beq.w   .MN4",
        "    bset    #3,d5",
        ".MN4:",
        "    btst    #4,d0",
        "    beq.w   .MN5",
        "    bset    #4,d5",
        ".MN5:",
        "    btst    #5,d0",
        "    beq.w   .MN6",
        "    bset    #5,d5",
        ".MN6:",
        "    move.w  RAM_PAD2_6NEW,d0",
        "    btst    #2,d0",
        "    beq.w   .MN7",
        "    bset    #6,d5",
        ".MN7:",
        "    btst    #1,d0",
        "    beq.w   .MN8",
        "    bset    #7,d5",
        ".MN8:",
        "    btst    #0,d0",
        "    beq.w   .MChkP1ABC",
        "    bset    #8,d5",
        ".MChkP1ABC:",
        "    tst.w   RAM_P1_ABC_NOTES",
        "    beq.w   .MPick",
        "    move.w  RAM_PAD_NEW,d0",
        "    btst    #6,d0               ; Pad 1 A new press -> Bit 9",
        "    beq.w   .MNoP1A",
        "    bset    #9,d5",
        ".MNoP1A:",
        "    btst    #4,d0               ; Pad 1 B new press -> Bit 10",
        "    beq.w   .MNoP1B",
        "    bset    #10,d5",
        ".MNoP1B:",
        "    btst    #5,d0               ; Pad 1 C new press -> Bit 11",
        "    beq.w   .MPick",
        "    bset    #11,d5",
        ".MPick:",
        "    jsr     SelectMonoBtnByPrio ; Picks d6 by RAM_PCM_NOTE_PRIO (0=Last, 1=High, 2=Low, 3=First)",
        "    tst.w   d6",
        "    bmi.w   .LiveDone",
        "    cmp.w   RAM_LIVE_BTN,d6",
        "    beq.w   .LiveDone",
        ".MTrig:",
        "    move.w  RAM_LIVE_BTN,d7     ; Previous button ($FFFF if fresh attack)",
        "    move.w  d6,RAM_LIVE_BTN",
        "    cmpi.w  #2,RAM_ARTIC_MODE",
        "    beq.w   .DoHarmTrig        ; Mode 2  = [HARM]",
        "    cmpi.w  #10,RAM_ARTIC_MODE",
        "    beq.w   .DoHarmTrig        ; Mode 10 = [T+HRM] (Triple harmony + [PCM])",
        "",
        "    ; --- MODE 1: LEGATO PORTAMENTO GLIDE ---",
        "    move.w  d7,-(sp)",
        "    jsr     CalcScaleDegreePitch",
        "    move.w  (sp)+,d7",
        "    move.w  d1,RAM_LEAD_PC",
        "    clr.w   d2",
        "    bset    d1,d2",
        "    move.w  d2,RAM_ACTIVE_MASK",
        "    tst.w   d7",
        "    bpl.w   .LegaSlideOnly      ; Already holding a note -> glide without Key-Off!",
        "    move.w  d4,RAM_SLIDE_CUR",
        "    move.w  d4,RAM_SLIDE_TGT",
        "    clr.w   RAM_SLIDE_DET",
        "    cmpi.w  #2,RAM_MODE",
        "    bne.w   .LegaSingleFM",
        "    jsr     TriggerPCMWave      ; In [PCM] slot: start pitched PCM wavetable note",
        "    bra.w   .LegaPostTrig",
        ".LegaSingleFM:",
        "    move.w  d4,-(sp)",
        "    move.b  #$28,d0",
        "    move.b  #$00,d1",
        "    jsr     YMWrite0",
        "    move.w  RAM_INST_IDX,d0",
        "    moveq   #0,d1",
        "    jsr     LoadFMPatch0",
        "    move.w  (sp)+,d4",
        "    moveq   #0,d5",
        "    clr.w   d7",
        "    jsr     WriteVoicePitch",
        "    move.b  #$28,d0",
        "    move.b  #$F0,d1",
        "    jsr     YMWrite0",
        ".LegaPostTrig:",
        "    jsr     TriggerDelayPedal",
        "    jsr     DrawScreen",
        "    rts",
        ".LegaSlideOnly:",
        "    move.w  d4,RAM_SLIDE_TGT    ; UpdatePitchSlides glides RAM_SLIDE_CUR -> RAM_SLIDE_TGT",
        "    jsr     UpdateLivePSGLayer",
        "    jsr     DrawScreen",
        "    rts",
        "",
        "    ; --- MODE 2: TWIN-LEAD AUTO-HARMONY (Ch1 Lead + Ch2 Scale 3rd + Ch4 Sub Bass) ---",
        ".DoHarmTrig:",
        "    jsr     SyncModeSlots",
        "    move.w  d6,$FF00B2",
        "    move.w  RAM_LIVE_OCT,$FF00B8",
        "    cmpi.w  #10,RAM_ARTIC_MODE",
        "    beq.w   .HarmUseGtrOct",
        "    cmpi.w  #11,RAM_ARTIC_MODE",
        "    bne.w   .HarmCalcLead",
        ".HarmUseGtrOct:",
        "    move.w  RAM_GTR_OCT,RAM_LIVE_OCT",
        ".HarmCalcLead:",
        "    move.w  $FF00B2,d6",
        "    jsr     CalcScaleDegreePitch",
        "    move.w  d1,RAM_LEAD_PC",
        "    clr.w   d2",
        "    bset    d1,d2",
        "    move.w  d2,RAM_ACTIVE_MASK",
        "    move.w  d4,-(sp)",
        "    cmpi.w  #10,RAM_ARTIC_MODE",
        "    beq.w   .HarmUsePnoOct",
        "    cmpi.w  #11,RAM_ARTIC_MODE",
        "    bne.w   .HarmAddStep",
        ".HarmUsePnoOct:",
        "    move.w  RAM_PNO_OCT,RAM_LIVE_OCT",
        ".HarmAddStep:",
        "    move.w  $FF00B2,d6",
        "    cmpi.w  #12,d6",
        "    bcc.w   .HarmStepLookup",
        "    lea     BtnScaleStepTable,a0",
        "    move.b  0(a0,d6.w),d6",
        "    ext.w   d6",
        ".HarmStepLookup:",
        "    move.w  RAM_HARM_INT,d0",
        "    add.w   d0,d0",
        "    lea     HarmStepTable,a0",
        "    add.w   (a0,d0.w),d6",
        "    jsr     CalcScaleDegreePitch",
        "    move.w  $FF00B8,RAM_LIVE_OCT",
        "    move.w  RAM_ACTIVE_MASK,d2",
        "    bset    d1,d2",
        "    move.w  d2,RAM_ACTIVE_MASK",
        "    move.w  d4,-(sp)",
        "    move.b  #$28,d0",
        "    move.b  #$00,d1",
        "    jsr     YMWrite0",
        "    move.b  #$01,d1",
        "    jsr     YMWrite0",
        "    move.b  #$04,d1",
        "    jsr     YMWrite0",
        "    move.w  RAM_INST_IDX,d0",
        "    move.w  d0,d2",
        "    cmpi.w  #10,RAM_ARTIC_MODE",
        "    beq.w   .HarmDualP",
        "    cmpi.w  #11,RAM_ARTIC_MODE",
        "    bne.w   .HarmLd12",
        ".HarmDualP:",
        "    move.w  RAM_GTR_INST,d0",
        "    move.w  RAM_PNO_INST,d2",
        ".HarmLd12:",
        "    move.w  d2,-(sp)",
        "    moveq   #0,d1",
        "    jsr     LoadFMPatch0",
        "    move.w  (sp)+,d0",
        "    moveq   #1,d1",
        "    jsr     LoadFMPatch0",
        "    moveq   #9,d0",
        "    moveq   #0,d1",
        "    jsr     LoadFMPatch1",
        "    move.w  (sp)+,d4",
        "    move.w  d4,RAM_SLIDE_CUR+2",
        "    moveq   #1,d5",
        "    moveq   #5,d7",
        "    jsr     WriteVoicePitch",
        "    move.w  (sp)+,d4",
        "    move.w  d4,RAM_SLIDE_CUR",
        "    move.w  d4,-(sp)",
        "    moveq   #0,d5",
        "    clr.w   d7",
        "    jsr     WriteVoicePitch",
        "    move.w  (sp)+,d4",
        "    subi.w  #384,d4",
        "    bpl.w   .HBassOK",
        "    clr.w   d4",
        ".HBassOK:",
        "    moveq   #3,d5",
        "    clr.w   d7",
        "    jsr     WriteVoicePitch",
        "    move.b  #$28,d0",
        "    move.b  #$F0,d1",
        "    jsr     YMWrite0",
        "    move.b  #$F1,d1",
        "    jsr     YMWrite0",
        "    move.b  #$F4,d1",
        "    jsr     YMWrite0",
        "    cmpi.w  #10,RAM_ARTIC_MODE",
        "    beq.w   .HarmPCM",
        "    cmpi.w  #11,RAM_ARTIC_MODE",
        "    bne.w   .HarmNoPCM",
        ".HarmPCM:",
        "    move.w  $FF00B2,d6",
        "    jsr     TriggerPCMWaveSlot",
        ".HarmNoPCM:",
        "    jsr     UpdateLivePSGLayer",
        "    jsr     TriggerDelayPedal",
        "    jsr     DrawScreen",
        "    rts",
        "",
        ".DualMode:",
        "    jsr     SyncModeSlots",
        "    move.w  d4,-(sp)",
        "    lea     RAM_POLY_BTNS,a2",
        "    lea     RAM_POLY_PCS,a3",
        "    clr.w   d5",
        "    clr.w   d7",
        ".DualRelLp:",
        "    move.w  (a2),d6",
        "    bmi.w   .DualRelNx",
        "    btst    d6,d4",
        "    bne.w   .DualRelNx",
        "    move.w  #$FFFF,(a2)",
        "    move.w  #$FFFF,(a3)",
        "    lea     RAM_SLIDE_CUR,a0",
        "    move.w  d5,d0",
        "    lsl.w   #2,d0",
        "    move.w  #$FFFF,(a0,d0.w)",
        "    move.w  #$FFFF,2(a0,d0.w)",
        "    tst.w   d5",
        "    bne.w   .DualOffP1",
        "    clr.w   $FF00BC",
        "    clr.w   RAM_DP_T2",
        "    move.b  #$28,d0",
        "    move.b  #$00,d1",
        "    jsr     YMWrite0",
        "    move.b  #$01,d1",
        "    jsr     YMWrite0",
        "    bra.w   .DualRelMk",
        ".DualOffP1:",
        "    clr.w   $FF00BE",
        "    clr.w   RAM_DLY_T1",
        "    clr.w   RAM_DLY_R1",
        "    move.b  #$28,d0",
        "    move.b  #$02,d1",
        "    jsr     YMWrite0",
        "    move.b  #$04,d1",
        "    jsr     YMWrite0",
        ".DualRelMk:",
        "    moveq   #1,d7",
        ".DualRelNx:",
        "    addq.l  #2,a2",
        "    addq.l  #2,a3",
        "    addq.w  #1,d5",
        "    cmpi.w  #2,d5",
        "    blt.w   .DualRelLp",
        "    move.w  (sp),d4",
        "    moveq   #0,d6",
        ".DualScan:",
        "    btst    d6,d4",
        "    beq.w   .DualNx",
        "    lea     RAM_POLY_BTNS,a2",
        "    cmp.w   0(a2),d6",
        "    beq.w   .DualNx",
        "    cmp.w   2(a2),d6",
        "    beq.w   .DualNx",
        "    moveq   #0,d5",
        ".DualSlot:",
        "    move.w  d5,d0",
        "    add.w   d0,d0",
        "    tst.w   (a2,d0.w)",
        "    bmi.w   .DualGot",
        "    addq.w  #1,d5",
        "    cmpi.w  #2,d5",
        "    blt.w   .DualSlot",
        "    bra.w   .DualDone",
        ".DualGot:",
        "    move.w  d6,(a2,d0.w)",
        "    move.w  d6,RAM_PCM_LAST_BTN ; Track newest finger so [PCM] follows overlapping key rolls",
        "    move.w  d5,$FF00B0",
        "    move.w  d6,$FF00B2",
        "    move.w  RAM_LIVE_OCT,$FF00B8",
        "    move.w  RAM_GTR_OCT,RAM_LIVE_OCT",
        "    move.w  $FF00B2,d6",
        "    jsr     CalcScaleDegreePitch",
        "    move.w  d4,$FF00B4",
        "    move.w  d1,$FF00BA",
        "    move.w  RAM_PNO_OCT,RAM_LIVE_OCT",
        "    move.w  $FF00B2,d6",
        "    jsr     CalcScaleDegreePitch",
        "    move.w  d4,$FF00B6",
        "    move.w  $FF00B8,RAM_LIVE_OCT",
        "    move.w  $FF00B0,d5",
        "    move.w  $FF00BA,d1",
        "    lea     RAM_POLY_PCS,a3",
        "    move.w  d5,d0",
        "    add.w   d0,d0",
        "    move.w  d1,(a3,d0.w)",
        "    lea     RAM_SLIDE_CUR,a0",
        "    add.w   d0,d0",
        "    move.w  $FF00B4,(a0,d0.w)",
        "    move.w  $FF00B6,2(a0,d0.w)",
        "    tst.w   $FF00B0",
        "    bne.w   .DualTrigP1",
        "    move.b  #$28,d0",
        "    move.b  #$00,d1",
        "    jsr     YMWrite0",
        "    move.b  #$01,d1",
        "    jsr     YMWrite0",
        "    move.w  RAM_GTR_INST,d0",
        "    moveq   #0,d1",
        "    jsr     LoadFMPatch0",
        "    move.w  RAM_PNO_INST,d0",
        "    moveq   #1,d1",
        "    jsr     LoadFMPatch0",
        "    move.w  RAM_PNO_INST,d0",
        "    mulu.w  #26,d0",
        "    lea     FMPatchBank,a0",
        "    adda.w  d0,a0",
        "    move.b  25(a0),d1",
        "    tst.w   RAM_STEREO_MODE     ; Preserve OB-XA / Ping-Pong Ch2 pan when active",
        "    bne.w   .SkipCh2Pan_2",
        "    move.b  #$B5,d0",
        "    jsr     YMWrite0",
        ".SkipCh2Pan_2:",
        "    move.w  $FF00B4,d4",
        "    moveq   #0,d5",
        "    clr.w   d7",
        "    jsr     WriteVoicePitch",
        "    move.w  $FF00B6,d4",
        "    moveq   #1,d5",
        "    moveq   #3,d7",
        "    jsr     WriteVoicePitch",
        "    move.b  #$28,d0",
        "    move.b  #$F0,d1",
        "    jsr     YMWrite0",
        "    cmpi.w  #4,RAM_ARTIC_MODE",
        "    beq.w   .Dual0Stagger",
        "    cmpi.w  #8,RAM_ARTIC_MODE",
        "    beq.w   .Dual0Stagger       ; Mode 8 = [TRPL+]: stagger [PNO] (+6f) and [PCM] (+12f)",
        "    clr.w   $FF00BC",
        "    clr.w   RAM_DP_T2",
        "    move.b  #$F1,d1",
        "    jsr     YMWrite0",
        "    bra.w   .DualPop",
        ".Dual0Stagger:",
        "    move.w  #DUAL_PLUS_DELAY,$FF00BC",
        "    cmpi.w  #8,RAM_ARTIC_MODE",
        "    bne.w   .DualPop",
        "    move.w  #DUAL_PLUS_DELAY*2,RAM_DP_T2",
        "    move.w  $FF00B2,d6",
        "    jsr     CalcPCMWaveSlot     ; Pre-arm [PCM] pitch step for Stage 3 bloom",
        "    bra.w   .DualPop",
        ".DualTrigP1:",
        "    clr.w   RAM_DLY_T1",
        "    clr.w   RAM_DLY_R1",
        "    move.b  #$28,d0",
        "    move.b  #$02,d1",
        "    jsr     YMWrite0",
        "    move.b  #$04,d1",
        "    jsr     YMWrite0",
        "    move.w  RAM_GTR_INST,d0",
        "    moveq   #2,d1",
        "    jsr     LoadFMPatch0",
        "    move.w  RAM_PNO_INST,d0",
        "    moveq   #0,d1",
        "    jsr     LoadFMPatch1",
        "    move.w  $FF00B4,d4",
        "    moveq   #2,d5",
        "    clr.w   d7",
        "    jsr     WriteVoicePitch",
        "    move.w  $FF00B6,d4",
        "    moveq   #3,d5",
        "    moveq   #3,d7",
        "    jsr     WriteVoicePitch",
        "    move.b  #$28,d0",
        "    move.b  #$F2,d1",
        "    jsr     YMWrite0",
        "    cmpi.w  #4,RAM_ARTIC_MODE",
        "    beq.w   .Dual1Stagger",
        "    cmpi.w  #8,RAM_ARTIC_MODE",
        "    beq.w   .Dual1Stagger",
        "    clr.w   $FF00BE",
        "    move.b  #$F4,d1",
        "    jsr     YMWrite0",
        "    bra.w   .DualPop",
        ".Dual1Stagger:",
        "    move.w  #DUAL_PLUS_DELAY,$FF00BE",
        "    cmpi.w  #8,RAM_ARTIC_MODE",
        "    bne.w   .DualPop",
        "    move.w  #DUAL_PLUS_DELAY*2,RAM_DP_T2",
        "    move.w  $FF00B2,d6",
        "    jsr     CalcPCMWaveSlot",
        ".DualPop:",
        "    move.w  $FF00B2,d6",
        "    moveq   #1,d7",
        ".DualNx:",
        "    move.w  (sp),d4",
        "    addq.w  #1,d6",
        "    cmpi.w  #12,d6",
        "    blt.w   .DualScan",
        ".DualDone:",
        "    addq.l  #2,sp",
        "    tst.w   $FF00BC",
        "    beq.w   .ChkDpT1",
        "    subq.w  #1,$FF00BC",
        "    bne.w   .ChkDpT1",
        "    move.b  #$28,d0",
        "    move.b  #$F1,d1",
        "    jsr     YMWrite0",
        ".ChkDpT1:",
        "    tst.w   RAM_DP_T2",
        "    beq.w   .ChkDp1",
        "    subq.w  #1,RAM_DP_T2",
        "    bne.w   .ChkDp1",
        "    tst.w   RAM_ACTIVE_MASK",
        "    beq.w   .ChkDp1             ; Ignore cancelled bloom if all keys already released!",
        "    jsr     EnablePCMDAC        ; [TRPL+] Stage 3 bloom: unmute [PCM] wavetable layer!",
        ".ChkDp1:",
        "    tst.w   $FF00BE",
        "    beq.w   .DualMskStart",
        "    subq.w  #1,$FF00BE",
        "    bne.w   .DualMskStart",
        "    move.b  #$28,d0",
        "    move.b  #$F4,d1",
        "    jsr     YMWrite0",
        ".DualMskStart:",
        "    clr.w   d2",
        "    move.w  #$FFFF,d3",
        "    lea     RAM_POLY_PCS,a3",
        "    moveq   #1,d0",
        ".DualMskLp:",
        "    move.w  (a3)+,d1",
        "    bmi.w   .DualMskNx",
        "    bset    d1,d2",
        "    move.w  d1,d3",
        ".DualMskNx:",
        "    dbf     d0,.DualMskLp",
        "    move.w  d2,RAM_ACTIVE_MASK",
        "    move.w  d3,RAM_LEAD_PC",
        "    tst.w   d2",
        "    bne.w   .DualChkPcmUpd",
        "    tst.w   RAM_PCM_ACTIVE",
        "    beq.w   .DualPsgSync",
        "    clr.w   RAM_PCM_ACTIVE",
        "    move.w  #$FFFF,RAM_PCM_LAST_BTN",
        "    jsr     SyncPCMToZ80        ; Unconditional [PCM] key-off when all fingers lift in [TRIPL]/[TRPL+]",
        "    bra.w   .DualPsgSync",
        ".DualChkPcmUpd:",
        "    tst.w   d7",
        "    beq.w   .DualPsgSync",
        "    cmpi.w  #7,RAM_ARTIC_MODE",
        "    beq.w   .DualDoPcmPrio",
        "    cmpi.w  #8,RAM_ARTIC_MODE",
        "    bne.w   .DualPsgSync",
        "    tst.w   RAM_DP_T2",
        "    bne.w   .DualPsgSync        ; Wait for Stage 3 stagger bloom in [TRPL+] before unmuting",
        ".DualDoPcmPrio:",
        "    jsr     ApplyPCMPrioTriple  ; Keep [PCM] locked to newest/held note via RAM_PCM_NOTE_PRIO!",
        ".DualPsgSync:",
        "    jsr     UpdateLivePSGLayer",
        "    tst.w   d7",
        "    beq.w   .LiveDone",
        "    jsr     TriggerDelayPedal",
        "    jsr     DrawScreen",
        "    rts",
        ".PArpMode:",
        "    jsr     SyncModeSlots",
        "    move.w  d4,-(sp)",
        "    lea     RAM_POLY_BTNS,a2",
        "    lea     RAM_POLY_PCS,a3",
        "    clr.w   d5",
        "    clr.w   d7",
        ".PaRelLp:",
        "    move.w  (a2),d6",
        "    bmi.w   .PaRelNx",
        "    btst    d6,d4",
        "    bne.w   .PaRelNx",
        "    move.w  #$FFFF,(a2)",
        "    move.w  #$FFFF,(a3)",
        "    lea     RAM_SLIDE_CUR,a0",
        "    move.w  d5,d0",
        "    add.w   d0,d0",
        "    move.w  #$FFFF,(a0,d0.w)",
        "    move.b  #$28,d0",
        "    move.b  d5,d1",
        "    jsr     YMWrite0",
        "    moveq   #1,d7",
        ".PaRelNx:",
        "    addq.l  #2,a2",
        "    addq.l  #2,a3",
        "    addq.w  #1,d5",
        "    cmpi.w  #3,d5",
        "    blt.w   .PaRelLp",
        "    move.w  (sp),d4",
        "    moveq   #0,d6",
        ".PaAlcSc:",
        "    btst    d6,d4",
        "    beq.w   .PaAlcNx",
        "    lea     RAM_POLY_BTNS,a2",
        "    cmp.w   0(a2),d6",
        "    beq.w   .PaAlcNx",
        "    cmp.w   2(a2),d6",
        "    beq.w   .PaAlcNx",
        "    cmp.w   4(a2),d6",
        "    beq.w   .PaAlcNx",
        "    moveq   #0,d5",
        ".PaFndSl:",
        "    move.w  d5,d0",
        "    add.w   d0,d0",
        "    tst.w   (a2,d0.w)",
        "    bmi.w   .PaGotSl",
        "    addq.w  #1,d5",
        "    cmpi.w  #3,d5",
        "    blt.w   .PaFndSl",
        "    bra.w   .PaAlcDn",
        ".PaGotSl:",
        "    move.w  d6,(a2,d0.w)",
        "    move.w  d5,$FF00B0",
        "    move.w  d6,$FF00B2",
        "    jsr     CalcScaleDegreePitch",
        "    move.w  d4,$FF00B4",
        "    move.w  $FF00B0,d5",
        "    lea     RAM_POLY_PCS,a3",
        "    move.w  d5,d0",
        "    add.w   d0,d0",
        "    move.w  d1,(a3,d0.w)",
        "    move.b  #$28,d0",
        "    move.b  d5,d1",
        "    jsr     YMWrite0",
        "    move.w  RAM_INST_IDX,d0",
        "    move.w  $FF00B0,d1",
        "    jsr     LoadFMPatch0",
        "    move.w  $FF00B0,d5",
        "    cmpi.w  #1,d5",
        "    bne.w   .PaPanOK",
        "    move.w  RAM_INST_IDX,d0",
        "    mulu.w  #26,d0",
        "    lea     FMPatchBank,a0",
        "    adda.w  d0,a0",
        "    move.b  25(a0),d1",
        "    tst.w   RAM_STEREO_MODE     ; Preserve OB-XA / Ping-Pong Ch2 pan when active",
        "    bne.w   .SkipCh2Pan_3",
        "    move.b  #$B5,d0",
        "    jsr     YMWrite0",
        ".SkipCh2Pan_3:",
        ".PaPanOK:",
        "    lea     RAM_SLIDE_CUR,a0",
        "    move.w  $FF00B0,d5",
        "    move.w  d5,d0",
        "    add.w   d0,d0",
        "    move.w  $FF00B4,d4",
        "    move.w  d4,(a0,d0.w)",
        "    clr.w   d7",
        "    jsr     WriteVoicePitch",
        "    move.b  #$28,d0",
        "    move.b  #$F0,d1",
        "    or.b    $FF00B0+1,d1",
        "    jsr     YMWrite0",
        "    move.w  $FF00B2,d6",
        "    moveq   #1,d7",
        ".PaAlcNx:",
        "    move.w  (sp),d4",
        "    addq.w  #1,d6",
        "    cmpi.w  #12,d6",
        "    blt.w   .PaAlcSc",
        ".PaAlcDn:",
        "    move.w  (sp)+,d4",
        "    clr.w   d2",
        "    move.w  #$FFFF,d3",
        "    lea     RAM_POLY_PCS,a3",
        "    moveq   #2,d0",
        ".PaMskLp:",
        "    move.w  (a3)+,d1",
        "    bmi.w   .PaMskNx",
        "    bset    d1,d2",
        "    move.w  d1,d3",
        ".PaMskNx:",
        "    dbf     d0,.PaMskLp",
        "    move.w  d2,RAM_ACTIVE_MASK",
        "    move.w  d3,RAM_LEAD_PC",
        "    tst.w   d4",
        "    bne.w   .PaTick",
        "    move.b  #$28,d0",
        "    move.b  #$04,d1",
        "    jsr     YMWrite0",
        "    clr.w   RAM_ARP_IDX",
        "    clr.w   RAM_ARP_TIMER",
        "    clr.w   RAM_ARP_PING",
        "    bra.w   .PaDone",
        ".PaTick:",
        "    subq.w  #1,RAM_ARP_TIMER",
        "    bgt.w   .PaDone",
        "    move.w  RAM_ARP_SPEED,d0",
        "    add.w   d0,d0",
        "    lea     ArpSpeedTable,a0",
        "    move.w  (a0,d0.w),RAM_ARP_TIMER",
        "    lea     RAM_POLY_BTNS,a2",
        "    clr.w   d5",
        "    moveq   #0,d0",
        ".PaCntLp:",
        "    move.w  (a2,d0.w),d1",
        "    bmi.w   .PaCntNx",
        "    move.w  d5,d2",
        "    add.w   d2,d2",
        "    lea     RAM_NOTE_BUF+24,a0",
        "    move.w  d1,(a0,d2.w)",
        "    addq.w  #1,d5",
        ".PaCntNx:",
        "    addq.w  #2,d0",
        "    cmpi.w  #6,d0",
        "    blt.w   .PaCntLp",
        "    tst.w   d5",
        "    beq.w   .PaDone",
        "    move.w  RAM_ARP_IDX,d0",
        "    cmp.w   d5,d0",
        "    blt.w   .PaIdxOK",
        "    clr.w   d0",
        ".PaIdxOK:",
        "    jsr     AdvanceArpIndex       ; Advances RAM_ARP_IDX by RAM_ARP_DIR (0=UP, 1=DOWN, 2=UP-DOWN)",
        "    add.w   d0,d0",
        "    lea     RAM_NOTE_BUF+24,a0",
        "    move.w  (a0,d0.w),d6",
        "    move.w  RAM_LIVE_OCT,$FF00B8",
        "    move.w  RAM_PNO_INST,$FF00B0",
        "    move.w  RAM_PNO_OCT,RAM_LIVE_OCT",
        "    tst.w   RAM_MODE",
        "    beq.w   .PaSecOK",
        "    move.w  RAM_GTR_INST,$FF00B0",
        "    move.w  RAM_GTR_OCT,RAM_LIVE_OCT",
        ".PaSecOK:",
        "    jsr     CalcScaleDegreePitch",
        "    move.w  $FF00B8,RAM_LIVE_OCT",
        "    move.w  d4,$FF00B4",
        "    move.b  #$28,d0",
        "    move.b  #$04,d1",
        "    jsr     YMWrite0",
        "    move.w  $FF00B0,d0",
        "    moveq   #0,d1",
        "    jsr     LoadFMPatch1",
        "    move.w  $FF00B4,d4",
        "    moveq   #3,d5",
        "    clr.w   d7",
        "    jsr     WriteVoicePitch",
        "    move.b  #$28,d0",
        "    move.b  #$F4,d1",
        "    jsr     YMWrite0",
        "    move.w  $FF00B4,RAM_DLY_P2",
        "    tst.w   RAM_DLY_MODE",
        "    beq.w   .PaDone",
        "    move.w  #7,RAM_DLY_T2",
        ".PaDone:",
        "    jsr     UpdateLivePSGLayer",
        "    tst.w   d7",
        "    beq.w   .LiveDone",
        "    jsr     DrawScreen",
        "    rts",
        ".DArpTrig:",
        "    jsr     SyncModeSlots",
        "    move.w  d6,$FF00B2",
        "    move.w  RAM_LIVE_OCT,$FF00B8",
        "    move.w  RAM_GTR_OCT,RAM_LIVE_OCT",
        "    jsr     CalcScaleDegreePitch",
        "    move.w  d4,$FF00B4",
        "    move.w  d1,RAM_LEAD_PC",
        "    clr.w   d2",
        "    bset    d1,d2",
        "    move.w  d2,RAM_ACTIVE_MASK",
        "    move.w  RAM_PNO_OCT,RAM_LIVE_OCT",
        "    move.w  $FF00B2,d6",
        "    jsr     CalcScaleDegreePitch",
        "    move.w  d4,$FF00B6",
        "    move.w  $FF00B8,RAM_LIVE_OCT",
        "    move.w  $FF00B4,RAM_SLIDE_CUR",
        "    move.w  $FF00B6,RAM_SLIDE_CUR+2",
        "    move.b  #$28,d0",
        "    move.b  #$00,d1",
        "    jsr     YMWrite0",
        "    move.b  #$01,d1",
        "    jsr     YMWrite0",
        "    move.w  RAM_GTR_INST,d0",
        "    moveq   #0,d1",
        "    jsr     LoadFMPatch0",
        "    move.w  RAM_PNO_INST,d0",
        "    moveq   #1,d1",
        "    jsr     LoadFMPatch0",
        "    move.w  RAM_PNO_INST,d0",
        "    mulu.w  #26,d0",
        "    lea     FMPatchBank,a0",
        "    adda.w  d0,a0",
        "    move.b  25(a0),d1",
        "    tst.w   RAM_STEREO_MODE     ; Preserve OB-XA / Ping-Pong Ch2 pan when active",
        "    bne.w   .SkipCh2Pan_4",
        "    move.b  #$B5,d0",
        "    jsr     YMWrite0",
        ".SkipCh2Pan_4:",
        "    move.w  $FF00B4,d4",
        "    moveq   #0,d5",
        "    clr.w   d7",
        "    jsr     WriteVoicePitch",
        "    move.w  $FF00B6,d4",
        "    moveq   #1,d5",
        "    moveq   #3,d7",
        "    jsr     WriteVoicePitch",
        "    move.b  #$28,d0",
        "    move.b  #$F0,d1",
        "    jsr     YMWrite0",
        "    move.b  #$F1,d1",
        "    jsr     YMWrite0",
        "    cmpi.w  #9,RAM_ARTIC_MODE",
        "    bne.w   .DArpNoPCM",
        "    move.w  $FF00B2,d6",
        "    jsr     TriggerPCMWaveSlot  ; [T+ARP] (Mode 9): fire Layer 3 ([PCM]) on every arp step!",
        ".DArpNoPCM:",
        "    jsr     UpdateLivePSGLayer",
        "    jsr     TriggerDelayPedal",
        "    jsr     DrawScreen",
        "    rts",
        ".KillAllLive:",
        "    move.w  #$FFFF,RAM_LIVE_BTN",
        "    move.w  #$FFFF,RAM_LEAD_PC",
        "    move.l  #$FFFFFFFF,RAM_SLIDE_CUR",
        "    move.w  #$FFFF,RAM_SLIDE_CUR+4",
        "    move.w  #$FFFF,RAM_SLIDE_TGT",
        "    clr.w   RAM_ACTIVE_MASK",
        "    move.l  #$FFFFFFFF,RAM_POLY_BTNS",
        "    move.w  #$FFFF,RAM_POLY_BTNS+4",
        "    move.l  #$FFFFFFFF,RAM_POLY_PCS",
        "    move.w  #$FFFF,RAM_POLY_PCS+4",
        "    move.b  #$28,d0",
        "    move.b  #$00,d1",
        "    jsr     YMWrite0",
        "    move.b  #$01,d1",
        "    jsr     YMWrite0",
        "    move.b  #$02,d1",
        "    jsr     YMWrite0",
        "    move.b  #$04,d1",
        "    jsr     YMWrite0",
        "    move.b  #$05,d1",
        "    jsr     YMWrite0",
        "    move.b  #$9F,PSG_PORT",
        "    move.b  #$BF,PSG_PORT",
        "    clr.w   RAM_DLY_T1",
        "    clr.w   RAM_DLY_T2",
        "    clr.w   RAM_DLY_R1",
        "    clr.w   RAM_DLY_R2",
        "    clr.w   RAM_ARP_IDX",
        "    clr.w   RAM_ARP_TIMER",
        "    clr.w   RAM_ARP_PING",
        "    clr.w   RAM_PCM_ACTIVE",
        "    move.w  #$FFFF,RAM_PCM_LAST_BTN",
        "    jsr     SyncPCMToZ80       ; Stop Z80 [PCM] voice immediately on [LEGA]/[ARP]/[HARM] key release!",
        "    clr.w   RAM_DP_T2",
        "    rts",
        "",
        "SyncModeSlots:",
        "    cmpi.w  #3,RAM_MODE",
        "    bge.w   .SmsDone",
        "    move.w  RAM_INST_IDX,d0",
        "    move.w  RAM_LIVE_OCT,d1",
        "    tst.w   RAM_MODE",
        "    bne.w   .ChkSmsPno",
        "    move.w  d0,RAM_GTR_INST",
        "    move.w  d1,RAM_GTR_OCT",
        "    rts",
        ".ChkSmsPno:",
        "    cmpi.w  #1,RAM_MODE",
        "    bne.w   .SmsPcm",
        "    move.w  d0,RAM_PNO_INST",
        "    move.w  d1,RAM_PNO_OCT",
        "    rts",
        ".SmsPcm:",
        "    move.w  d0,RAM_PCM_WAV",
        "    move.w  d1,RAM_PCM_OCT",
        ".SmsDone:",
        "    rts",
        "TriggerDelayPedal:",
        "    ; Arms/fires stereo ping-pong delay or chorus on Bank 1 Ch4 (Left $80) & Ch5 (Right $40)",
        "    ; Bypassed in [HARM] (2) & [ARPH] (3) so 3-voice twin-lead + Moog sub-bass stay 100% full.",
        "    move.w  RAM_DLY_MODE,d0         ; 0=OFF, 1=CHOR, 2=SLAP, 3=LONG",
        "    beq.w   .TdpDone",
        "    cmpi.w  #2,RAM_MODE             ; In [PCM] slot: check RAM_PCM_DLY_MODE (0=skip FM echo)",
        "    bne.w   .TdpChkArt",
        "    tst.w   RAM_PCM_DLY_MODE",
        "    beq.w   .TdpDone",
        ".TdpChkArt:",
        "    cmpi.w  #2,RAM_ARTIC_MODE",
        "    beq.w   .TdpDone",
        "    cmpi.w  #9,RAM_ARTIC_MODE",
        "    beq.w   .TdpDone",
        "    cmpi.w  #10,RAM_ARTIC_MODE",
        "    beq.w   .TdpDone",
        "    cmpi.w  #12,RAM_ARTIC_MODE",
        "    beq.w   .TdpDone",
        "    move.w  RAM_SLIDE_CUR,d4        ; Grab active live voice pitch (semitone << 4)",
        "    bpl.w   .TdpGotP",
        "    move.w  RAM_SLIDE_CUR+2,d4",
        "    bpl.w   .TdpGotP",
        "    move.w  RAM_SLIDE_CUR+4,d4",
        "    bmi.w   .TdpDone",
        ".TdpGotP:",
        "    move.w  d4,RAM_DLY_P1",
        "    move.w  d4,RAM_DLY_P2",
        "    cmpi.w  #1,d0",
        "    bne.w   .TdpEcho",
        "    move.w  #1,RAM_DLY_T1           ; CHOR: fire stereo doublers immediately",
        "    move.w  #1,RAM_DLY_T2",
        "    rts",
        ".TdpEcho:",
        "    cmpi.w  #2,d0",
        "    bne.w   .TdpLong",
        "    move.w  #7,RAM_DLY_T1           ; SLAP: ~115 ms Tap 1 (L), ~230 ms Tap 2 (R)",
        "    move.w  #14,RAM_DLY_T2",
        "    rts",
        ".TdpLong:",
        "    move.w  #13,RAM_DLY_T1          ; LONG: ~215 ms Tap 1 (L), ~430 ms Tap 2 (R)",
        "    move.w  #26,RAM_DLY_T2",
        ".TdpDone:",
        "    rts",
        "",
        "UpdateDelayPedal:",
        "    ; Per-frame VBlank trigger + auto Key-Off release (uses Bank 0 Ch3 in [HARM]/[ARPH] to protect Ch4 sub-bass)",
        "    move.w  RAM_DLY_MODE,d0",
        "    bne.w   .UdpActive",
        "    tst.w   RAM_DLY_R1",
        "    beq.w   .UdpOff2",
        "    clr.w   RAM_DLY_R1",
        "    jsr     .RelTap1",
        ".UdpOff2:",
        "    tst.w   RAM_DLY_R2",
        "    beq.w   .UdpDone",
        "    clr.w   RAM_DLY_R2",
        "    move.b  #$28,d0",
        "    move.b  #$05,d1",
        "    jsr     YMWrite0",
        "    rts",
        ".UdpActive:",
        "    cmpi.w  #1,d0                   ; Mode 1 (CHOR): release doublers immediately when keys are released",
        "    bne.w   .UdpRelTimers",
        "    tst.w   RAM_ACTIVE_MASK",
        "    bne.w   .UdpTrig1",
        "    tst.w   RAM_DLY_R1",
        "    beq.w   .UdpChRel2",
        "    clr.w   RAM_DLY_R1",
        "    jsr     .RelTap1",
        ".UdpChRel2:",
        "    tst.w   RAM_DLY_R2",
        "    beq.w   .UdpTrig1",
        "    clr.w   RAM_DLY_R2",
        "    move.b  #$28,d0",
        "    move.b  #$05,d1",
        "    jsr     YMWrite0",
        "    bra.w   .UdpTrig1",
        ".UdpRelTimers:",
        "    ; Modes 2 & 3 (SLAP / LONG): auto Key-Off echo voices after gate countdown so nothing lingers",
        "    tst.w   RAM_DLY_R1",
        "    beq.w   .UdpRt2",
        "    subq.w  #1,RAM_DLY_R1",
        "    bne.w   .UdpRt2",
        "    jsr     .RelTap1",
        ".UdpRt2:",
        "    tst.w   RAM_DLY_R2",
        "    beq.w   .UdpTrig1",
        "    subq.w  #1,RAM_DLY_R2",
        "    bne.w   .UdpTrig1",
        "    move.b  #$28,d0",
        "    move.b  #$05,d1                 ; Key-Off Bank 1 Ch5 echo",
        "    jsr     YMWrite0",
        ".UdpTrig1:",
        "    tst.w   RAM_DLY_T1",
        "    beq.w   .UdpChk2",
        "    subq.w  #1,RAM_DLY_T1",
        "    bne.w   .UdpChk2",
        "    move.w  #1,RAM_DLY_R1           ; Arm release latch (1=CHOR, 6=SLAP, 10=LONG)",
        "    cmpi.w  #2,RAM_DLY_MODE",
        "    blt.w   .UdpArm1",
        "    move.w  #6,RAM_DLY_R1",
        "    cmpi.w  #3,RAM_DLY_MODE",
        "    bne.w   .UdpArm1",
        "    move.w  #10,RAM_DLY_R1",
        ".UdpArm1:",
        "    cmpi.w  #2,RAM_ARTIC_MODE",
        "    beq.w   .UdpChk2",
        "    cmpi.w  #9,RAM_ARTIC_MODE",
        "    beq.w   .UdpChk2",
        "    cmpi.w  #10,RAM_ARTIC_MODE",
        "    beq.w   .UdpChk2",
        "    cmpi.w  #12,RAM_ARTIC_MODE",
        "    beq.w   .UdpChk2",
        "    cmpi.w  #5,RAM_ARTIC_MODE",
        "    beq.w   .UdpChk2",
        "    cmpi.w  #3,RAM_ARTIC_MODE",
        "    beq.w   .UdpChkDual",
        "    cmpi.w  #4,RAM_ARTIC_MODE",
        "    bne.w   .UdpTap1Go",
".UdpChkDual:",
        "    bne.w   .UdpTap1Go",
        "    tst.w   RAM_POLY_BTNS+2",
        "    bpl.w   .UdpChk2",
        ".UdpTap1Go:",
        "    move.w  #4,RAM_DLY_C1           ; Tap 1 owns Bank 1 Ch4 ($04)",
        "    moveq   #0,d1                   ; Bank 1 Ch4 (index 0)",
        "    move.b  #$80,d2                 ; Pan Hard Left ($80)",
        "    move.w  RAM_DLY_P1,d4",
        "    moveq   #4,d7",
        "    moveq   #12,d3",
        "    jsr     .FireDlyCh",
        ".UdpChk2:",
        "    tst.w   RAM_DLY_T2",
        "    beq.w   .UdpDone",
        "    subq.w  #1,RAM_DLY_T2",
        "    bne.w   .UdpDone",
        "    move.w  #1,RAM_DLY_R2           ; Arm release latch (1=CHOR, 6=SLAP, 10=LONG)",
        "    cmpi.w  #2,RAM_DLY_MODE",
        "    blt.w   .UdpArm2",
        "    move.w  #6,RAM_DLY_R2",
        "    cmpi.w  #3,RAM_DLY_MODE",
        "    bne.w   .UdpArm2",
        "    move.w  #10,RAM_DLY_R2",
        ".UdpArm2:",
        "    moveq   #1,d1                   ; Bank 1 Ch5 (index 1)",
        "    move.b  #$40,d2                 ; Pan Hard Right ($40)",
        "    move.w  RAM_DLY_P2,d4",
        "    moveq   #-4,d7",
        "    moveq   #16,d3",
        "    jsr     .FireDlyCh",
        ".UdpDone:",
        "    rts",
        ".RelTap1:",
        "    move.w  RAM_DLY_C1,d1           ; Key-Off exact Tap 1 owner ($02=Bank0 Ch3 or $04=Bank1 Ch4)",
        "    beq.w   .Rt1Done",
        "    clr.w   RAM_DLY_C1",
        "    move.b  #$28,d0",
        "    jsr     YMWrite0",
        ".Rt1Done:",
        "    rts",
        ".FireTap1Ch3:",
        "    ; Fires Tap 1 on Bank 0 Ch3 ($02 / $F2, Pan Left $80) while [HARM]/[ARPH] owns Bank 1 Ch4",
        "    move.b  #$28,d0",
        "    move.b  #$02,d1                 ; Key-Off Bank 0 Ch3",
        "    jsr     YMWrite0",
        "    move.w  RAM_INST_IDX,d0",
        "    moveq   #2,d1                   ; Bank 0 Ch3 (index 2)",
        "    jsr     LoadFMPatch0",
        "    move.b  #$B6,d0                 ; Pan Ch3 Hard Left ($80)",
        "    move.b  #$80,d1",
        "    jsr     YMWrite0",
        "    cmpi.w  #1,RAM_DLY_MODE",
        "    beq.w   .Ft3Pitch",
        "    move.b  #$4E,d0                 ; Attenuate Ch3 Op4 carrier TL (+8 -> $1C)",
        "    move.b  #$1C,d1",
        "    jsr     YMWrite0",
        "    move.b  #$8E,d0                 ; Set Ch3 Op4 Release Rate = 7 for clean fade",
        "    move.b  #$57,d1",
        "    jsr     YMWrite0",
        ".Ft3Pitch:",
        "    move.w  RAM_DLY_P1,d4",
        "    moveq   #4,d7",
        "    cmpi.w  #1,RAM_DLY_MODE",
        "    beq.w   .Ft3DetOK",
        "    clr.w   d7",
        ".Ft3DetOK:",
        "    moveq   #2,d5                   ; Bank 0 Ch3 (voice 2)",
        "    jsr     WriteVoicePitch",
        "    move.b  #$28,d0",
        "    move.b  #$F2,d1                 ; Key-On Bank 0 Ch3 ($F2)",
        "    jsr     YMWrite0",
        "    rts",
        ".FireDlyCh:",
        "    move.w  d1,-(sp)",
        "    move.w  d2,-(sp)",
        "    move.w  d3,-(sp)",
        "    move.w  d4,-(sp)",
        "    move.w  d7,-(sp)",
        "    move.b  #$28,d0",
        "    move.b  #4,d1",
        "    add.b   8(sp),d1                ; Key-Off Bank 1 Ch4 (4) or Ch5 (5)",
        "    jsr     YMWrite0",
        "    move.w  RAM_INST_IDX,d0",
        "    cmpi.w  #2,RAM_MODE",
        "    bne.w   .FdcLoadP",
        "    cmpi.w  #1,RAM_PCM_DLY_MODE",
        "    bne.w   .FdcLoadP",
        "    lea     PCMDlyPatchMap,a0   ; Mode 1: map WAV 00..07 to matching FM echo patch",
        "    clr.w   d1",
        "    move.b  (a0,d0.w),d1",
        "    move.w  d1,d0",
        ".FdcLoadP:",
        "    move.w  8(sp),d1",
        "    jsr     LoadFMPatch1",
        "    move.b  #$B4,d0",
        "    add.b   8(sp),d0",
        "    move.w  6(sp),d1                ; Pan Left ($80) or Right ($40)",
        "    jsr     YMWrite1",
        "    cmpi.w  #1,RAM_DLY_MODE",
        "    beq.w   .FdcPitch",
        "    move.w  4(sp),d2                ; Attenuate Op4 & Op2 carriers so Algo 4 patches never clip",
        "    move.b  #$4C,d0",
        "    add.b   8(sp),d0",
        "    move.b  #$18,d1",
        "    add.b   d2,d1",
        "    jsr     YMWrite1",
        "    move.b  #$44,d0",
        "    add.b   8(sp),d0",
        "    jsr     YMWrite1",
        "    move.b  #$8C,d0                 ; Set Op4 & Op2 Release Rate = 7 for clean fade",
        "    add.b   8(sp),d0",
        "    move.b  #$57,d1",
        "    jsr     YMWrite1",
        "    move.b  #$84,d0",
        "    add.b   8(sp),d0",
        "    jsr     YMWrite1",
        ".FdcPitch:",
        "    move.w  (sp)+,d7",
        "    cmpi.w  #1,RAM_DLY_MODE",
        "    beq.w   .FdcDetOK",
        "    clr.w   d7",
        ".FdcDetOK:",
        "    move.w  (sp)+,d4",
        "    addq.l  #4,sp",
        "    move.w  (sp)+,d5",
        "    addq.w  #3,d5",
        "    jsr     WriteVoicePitch         ; Returns with d5 = 0 (Ch4) or 1 (Ch5)",
        "    move.b  #$28,d0",
        "    move.b  #$F4,d1                 ; $F4 = Bank 1 Ch4 Key-On, $F5 = Bank 1 Ch5 Key-On",
        "    add.b   d5,d1",
        "    jsr     YMWrite0",
        "    rts",
        "",
                        "UpdateLivePSGLayer:",
        "    ; Drives SN76489 PSG Ch0 ($80) & Ch1 ($A0) for SH-1 sub-octaves, +7 fifths, Maiden 3rds, Priest 6ths/octaves & Yngwie counterpoint",
        "    move.w  RAM_SH1_SUB,d0          ; 0=OFF, 1=-1O, 2=-2O, 3=DUO, 4=5TH, 5=SUB+5TH, 6=3RD, 7=3RD+SUB, 8=6TH, 9=OCT, 10=YNG",
        "    beq.w   .MuteP",
        "    tst.w   RAM_ACTIVE_MASK         ; Mute PSG immediately when no scale buttons are held",
        "    beq.w   .MuteP",
        "    move.w  RAM_SLIDE_CUR,d4        ; Read active FM voice pitch (semitone << 4)",
        "    bpl.w   .BasOK",
        "    move.w  RAM_SLIDE_CUR+2,d4",
        "    bpl.w   .BasOK",
        "    move.w  RAM_SLIDE_CUR+4,d4",
        "    bmi.w   .MuteP",
        ".BasOK:",
        "    add.w   RAM_BEND_OFFSET,d4      ; Track real-time whammy / B / C pitch bends",
        "    bpl.w   .PosP",
        "    clr.w   d4",
        ".PosP:",
        "    lsr.w   #4,d4                   ; d4 = base semitone (0..95)",
        "    move.w  RAM_SH1_SUB,d0",
        "    cmpi.w  #3,d0",
        "    bgt.w   .HiM",
        "    move.b  #$9F,PSG_PORT           ; Modes 1-2 use Ch1 only; mute Ch0 ($9F)",
        "    move.w  d4,d1",
        "    subi.w  #12,d1                  ; -1 octave (-12 st)",
        "    cmpi.w  #2,d0",
        "    bne.w   .S1W",
        "    subi.w  #12,d1                  ; Mode 2: -2 octaves (-24 st)",
        ".S1W:",
        "    moveq   #1,d2                   ; Target PSG Ch1",
        "    cmpi.w  #3,d0",
        "    bne.w   WritePSGSemi",
        "    move.w  d4,-(sp)                ; Mode 3 (SUB:DUO): -1O on Ch1 + -2O on Ch0",
        "    jsr     WritePSGSemi",
        "    move.w  (sp)+,d1",
        "    subi.w  #24,d1",
        "    clr.w   d2",
        "    bra.w   WritePSGSemi",
        ".HiM:",
        "    move.b  #$BF,PSG_PORT           ; Mute Ch1 unless dual-channel mode re-enables it",
        "    cmpi.w  #5,d0",
        "    bgt.w   .IntM",
        "    cmpi.w  #5,d0",
        "    bne.w   .Do5",
        "    move.w  d4,-(sp)                ; Mode 5 (SUB+5TH): -1O sub on Ch1",
        "    move.w  d4,d1",
        "    subi.w  #12,d1",
        "    moveq   #1,d2",
        "    jsr     WritePSGSemi",
        "    move.w  (sp)+,d4",
        ".Do5:",
        "    move.w  d4,d1                   ; Modes 4-5: +7 semitone power-chord fifth on Ch0",
        "    addq.w  #7,d1",
        "    clr.w   d2",
        "    bra.w   WritePSGSemi",
        ".IntM:",
        "    cmpi.w  #9,d0",
        "    bne.w   .NoPO",
        "    move.w  d4,-(sp)                ; Mode 9 (OCT:PRS): -1O on Ch1 + +1O on Ch0",
        "    move.w  d4,d1",
        "    subi.w  #12,d1",
        "    moveq   #1,d2",
        "    jsr     WritePSGSemi",
        "    move.w  (sp)+,d1",
        "    addi.w  #12,d1",
        "    clr.w   d2",
        "    bra.w   WritePSGSemi",
        ".NoPO:",
        "    cmpi.w  #7,d0",
        "    beq.w   .SubP",
        "    cmpi.w  #10,d0",
        "    bne.w   .NoSP",
        ".SubP:",
        "    move.w  d4,-(sp)                ; Modes 7 & 10: -1O pedal/sub on Ch1",
        "    move.w  d4,d1",
        "    subi.w  #12,d1",
        "    moveq   #1,d2",
        "    jsr     WritePSGSemi",
        "    move.w  (sp)+,d4",
        "    move.w  RAM_SH1_SUB,d0",
        ".NoSP:",
        "    moveq   #2,d3                   ; +2 scale steps = diatonic 3rd (Maiden / Yngwie)",
        "    cmpi.w  #8,d0",
        "    bne.w   .DoCSI",
        "    moveq   #5,d3                   ; +5 scale steps = diatonic 6th (Judas Priest)",
        ".DoCSI:",
        "    jsr     CalcScaleInterval       ; Quantize harmony interval to active 48-scale mask",
        "    clr.w   d2",
        "    bra.w   WritePSGSemi",
        ".MuteP:",
        "    move.b  #$9F,PSG_PORT           ; Silence PSG Ch0",
        "    move.b  #$BF,PSG_PORT           ; Silence PSG Ch1",
        "    rts",
        "",
        "CalcScaleInterval:",
        "    ; Quantizes d3 scale degrees above base semitone d4 in active ScaleTable[RAM_SCALE_IDX] -> d1",
        "    move.w  RAM_SCALE_IDX,d0",
        "    lsl.w   #6,d0                   ; 64 bytes per ScaleTable entry",
        "    lea     ScaleTable,a0",
        "    adda.w  d0,a0",
        "    move.w  (a0),d5                 ; d5 = 12-bit scale pitch mask",
        "    lea     RAM_NOTE_BUF,a4",
        "    clr.w   d7",
        "    moveq   #0,d1",
        ".CExt:",
        "    btst    d1,d5",
        "    beq.w   .CNx",
        "    move.b  d1,(a4,d7.w)",
        "    addq.w  #1,d7",
        ".CNx:",
        "    addq.w  #1,d1",
        "    cmpi.w  #12,d1",
        "    blt.w   .CExt",
        "    tst.w   d7",
        "    beq.w   .CFb",
        "    move.w  RAM_KEY_ROOT,d0",
        "    lea     RootShifts,a0",
        "    clr.w   d1",
        "    move.b  (a0,d0.w),d1",
        "    move.w  d4,d0",
        "    sub.w   d1,d0",
        "    addi.w  #24,d0",
        ".CMod:",
        "    cmpi.w  #12,d0",
        "    blt.w   .CFnd",
        "    subi.w  #12,d0",
        "    bra.w   .CMod",
        ".CFnd:",
        "    clr.w   d6",
        ".CScn:",
        "    cmp.w   d7,d6",
        "    bge.w   .CFb",
        "    cmp.b   (a4,d6.w),d0",
        "    beq.w   .CMat",
        "    addq.w  #1,d6",
        "    bra.w   .CScn",
        ".CMat:",
        "    clr.w   d2",
        "    move.b  (a4,d6.w),d2",
        "    add.w   d3,d6",
        "    clr.w   d1",
        ".CWrp:",
        "    cmp.w   d7,d6",
        "    blt.w   .CDn",
        "    sub.w   d7,d6",
        "    addi.w  #12,d1",
        "    bra.w   .CWrp",
        ".CDn:",
        "    clr.w   d0",
        "    move.b  (a4,d6.w),d0",
        "    add.w   d0,d1",
        "    sub.w   d2,d1",
        "    add.w   d4,d1",
        "    rts",
        ".CFb:",
        "    move.w  d4,d1",
        "    addq.w  #3,d1",
        "    rts",
        "",
        "WritePSGSemi:",
        "    ; Derives exact SN76489 10-bit period directly from FNumTables[RAM_TUNING_IDX] (any Hz!)",
        "    ; Genesis master clock 53.693175 MHz: N_psg = 4404019 / FNum (Block 1) or 2202010 / FNum (Block 2)",
        ".ClpL:",
        "    cmpi.w  #21,d1                  ; Signed fold: keep >= A2 (semi 21, ~110 Hz SN76489 floor)",
        "    bge.w   .ClpH",
        "    addi.w  #12,d1",
        "    bra.w   .ClpL",
        ".ClpH:",
        "    cmpi.w  #84,d1                  ; Fold <= C8 (semi 84)",
        "    ble.w   .OctC",
        "    subi.w  #12,d1",
        "    bra.w   .ClpH",
        ".OctC:",
        "    subi.w  #24,d1                  ; Relative to C3 (semi 24); negative means A2..B2 (-3..-1)",
        "    bpl.w   .PosO",
        "    addi.w  #12,d1                  ; Map A2..B2 to index 9..11 in FNumTables",
        "    lea     RAM_ROT_FNUM,a5     ; Cached 13-word FNum table -> locks PSG to active rotation",
        "    add.w   d1,d1",
        "    move.w  (a5,d1.w),d0            ; d0 = YM2612 F-Number for active concert Hz",
        "    cmpi.w  #70,d0                  ; Guard against 68000 divu.w 16-bit quotient overflow",
        "    blt.w   .ClampHi",
        "    move.l  #4404019,d3             ; Block 1 exact YM2612-to-SN76489 clock constant",
        "    divu.w  d0,d3",
        "    bra.w   .ClampD",
        ".PosO:",
        "    clr.w   d5                      ; d5 = octaves above C3",
        ".Div12:",
        "    cmpi.w  #12,d1",
        "    blt.w   .GotO",
        "    subi.w  #12,d1",
        "    addq.w  #1,d5",
        "    bra.w   .Div12",
        ".GotO:",
        "    lea     RAM_ROT_FNUM,a5     ; Cached 13-word FNum table -> locks PSG to active rotation",
        "    add.w   d1,d1",
        "    move.w  (a5,d1.w),d0",
        "    cmpi.w  #70,d0",
        "    blt.w   .ClampHi",
        "    move.l  #2202010,d3             ; Block 2 (C3..B3) exact YM2612-to-SN76489 clock constant",
        "    divu.w  d0,d3",
        "    lsr.w   d5,d3                   ; Halve period per octave above C3",
        ".ClampD:",
        "    cmpi.w  #1023,d3                ; Clamp to SN76489 10-bit max period (1023)",
        "    ble.w   .DivOK",
        ".ClampHi:",
        "    move.w  #1023,d3",
        ".DivOK:",
        "    move.b  d2,d0                   ; d2 = PSG channel (0 or 1)",
        "    lsl.b   #5,d0",
        "    ori.b   #$80,d0                 ; Latch tone byte: 1 cc 0 dddd",
        "    move.b  d3,d1",
        "    andi.b  #$0F,d1",
        "    or.b    d0,d1",
        "    move.b  d1,PSG_PORT",
        "    lsr.w   #4,d3                   ; Data tone byte: 0 0 dddddd",
        "    andi.b  #$3F,d3",
        "    move.b  d3,PSG_PORT",
        "    ori.b   #$13,d0                 ; Latch volume byte: 1 cc 1 0011 (attenuation 3)",
        "    move.b  d0,PSG_PORT",
        "    rts",
        "",
                "RefreshLiveBend:",
        "    lea     RAM_SLIDE_CUR,a2    ; Point a2 to 5-word active voice pitch array (Ch0..Ch4)",
        "    moveq   #0,d5               ; Voice index d5 = 0..4",
        ".RlbLp:                         ; Loop across all 5 FM voices (Bank 0 Ch0..2 + Bank 1 Ch3..4)",
        "    move.w  (a2)+,d4            ; Load active voice pitch (semitone << 4)",
        "    bmi.w   .RlbNx              ; Negative ($FFFF) -> voice idle, skip",
        "    clr.w   d7                  ; Zero detune offset",
        "    movem.l d5/a2,-(sp)         ; Save loop voice index & pointer across WriteVoicePitch",
        "    jsr     WriteVoicePitch     ; Re-write YM2612 $A4/$A0 with RAM_BEND_OFFSET applied",
        "    movem.l (sp)+,d5/a2         ; Restore loop voice index & pointer",
        ".RlbNx:                         ; Advance to next voice",
        "    addq.w  #1,d5               ; Increment voice index (0..4)",
        "    cmpi.w  #5,d5               ; Checked all 5 voices?",
        "    blt.w   .RlbLp              ; Loop until d5 == 5",
        "    jsr     UpdateLivePSGLayer    ; Re-sync PSG pitch to live pitch bend",
        "    jsr     RefreshPCMPitch       ; Re-sync PCM wavetable pitch to live bend & Hz",
        "    rts",
        "RefreshMidiAutoVib:             ; Rewrites YM2612 $B4..$B6 & $B4..$B5 on held notes ; [MIDI-v303]",
        "    move.w  RAM_INST_IDX,d0     ; Load active FM instrument index (0..255)",
        "    mulu.w  #26,d0              ; Multiply by 26 bytes per FMPatchBank record",
        "    lea     FMPatchBank,a0      ; Point a0 to start of FM instrument bank",
        "    adda.w  d0,a0               ; Advance a0 to active instrument record",
        "    move.b  25(a0),d3           ; Read patch default $B4 Stereo/AMS/PMS byte into d3",
        "    move.b  d3,d1               ; Copy $B4 byte for Ch0 (Lead)",
        "    clr.w   d2                  ; Channel index d2 = 0 (Ch0)",
        "    jsr     ApplyAutoVibB4      ; Merge active RAM_AUTO_VIB PMS/AMS depth into d1",
        "    move.b  #$B4,d0             ; YM2612 Bank 0 Ch0 Stereo/LFO register ($B4)",
        "    jsr     YMWrite0            ; Write updated vibrato sensitivity to Ch0",
        "    move.b  d3,d1               ; Copy $B4 byte for Ch1",
        "    moveq   #1,d2               ; Channel index d2 = 1 (Ch1)",
        "    jsr     ApplyAutoVibB4      ; Merge active RAM_AUTO_VIB PMS/AMS depth into d1",
        "    move.b  #$B5,d0             ; YM2612 Bank 0 Ch1 Stereo/LFO register ($B5)",
        "    jsr     YMWrite0            ; Write updated vibrato sensitivity to Ch1",
        "    move.b  d3,d1               ; Copy $B4 byte for Ch2",
        "    moveq   #2,d2               ; Channel index d2 = 2 (Ch2)",
        "    jsr     ApplyAutoVibB4      ; Merge active RAM_AUTO_VIB PMS/AMS depth into d1",
        "    move.b  #$B6,d0             ; YM2612 Bank 0 Ch2 Stereo/LFO register ($B6)",
        "    jsr     YMWrite0            ; Write updated vibrato sensitivity to Ch2",
        "    move.b  d3,d1               ; Copy $B4 byte for Bank 1 Ch3",
        "    moveq   #3,d2               ; Channel index d2 = 3 (Ch3)",
        "    jsr     ApplyAutoVibB4      ; Merge active RAM_AUTO_VIB PMS/AMS depth into d1",
        "    move.b  #$B4,d0             ; YM2612 Bank 1 Ch3 Stereo/LFO register ($B4)",
        "    jsr     YMWrite1            ; Write updated vibrato sensitivity to Ch3",
        "    move.b  d3,d1               ; Copy $B4 byte for Bank 1 Ch4",
        "    moveq   #4,d2               ; Channel index d2 = 4 (Ch4)",
        "    jsr     ApplyAutoVibB4      ; Merge active RAM_AUTO_VIB PMS/AMS depth into d1",
        "    move.b  #$B5,d0             ; YM2612 Bank 1 Ch4 Stereo/LFO register ($B5)",
        "    jmp     YMWrite1            ; Write updated vibrato sensitivity to Ch4 and return",
        "",
        "; Signed scale step for button bits 0..11 (bits 9..11 = P1 A/B/C = -3,-2,-1)",
        "BtnScaleStepTable:",
        "    dc.b    0,1,2,3,4,5,6,7,8,-3,-2,-1",
        "; Pitch-sorted button order from lowest (-3 = bit 9) to highest (+8 = bit 8)",
        "PitchRankToBtn:",
        "    dc.b    9,10,11,0,1,2,3,4,5,6,7,8",
        "    even",
        "CalcScaleDegreePitch:",
        "    move.w  RAM_SCALE_IDX,d0",
        "    lsl.w   #6,d0",
        "    lea     ScaleTable,a0",
        "    adda.w  d0,a0",
        "    move.w  (a0),d5",
        "    lea     RAM_NOTE_BUF,a4",
        "    clr.w   d7",
        "    moveq   #0,d1",
        ".CExtPC:",
        "    btst    d1,d5",
        "    beq.w   .CNextPC",
        "    move.b  d1,(a4,d7.w)",
        "    addq.w  #1,d7",
        ".CNextPC:",
        "    addq.w  #1,d1",
        "    cmpi.w  #12,d1",
        "    blt.w   .CExtPC",
        "    tst.w   d7",
        "    bne.w   .CHasNotes",
        "    clr.w   d4",
        "    clr.w   d1",
        "    rts",
        ".CHasNotes:",
        "    clr.w   d3",
        "    move.w  d6,d0",
        "    cmpi.w  #12,d0",
        "    bcc.w   .CWrapDeg",
        "    lea     BtnScaleStepTable,a0",
        "    move.b  0(a0,d0.w),d0",
        "    ext.w   d0                  ; Sign-extend -3..-1 or 0..8 to word",
        ".CWrapNeg:",
        "    tst.w   d0",
        "    bpl.w   .CWrapDeg",
        "    add.w   d7,d0               ; Wrap negative degree up by 1 scale octave",
        "    subi.w  #12,d3              ; Shift pitch down 12 semitones",
        "    bra.w   .CWrapNeg",
        ".CWrapDeg:",
        "    cmp.w   d7,d0",
        "    blt.w   .CGotDeg",
        "    sub.w   d7,d0",
        "    addi.w  #12,d3",
        "    bra.w   .CWrapDeg",
        ".CGotDeg:",
        "    clr.w   d4",
        "    move.b  (a4,d0.w),d4",
        "    move.w  d4,-(sp)",
        "    add.w   d3,d4",
        "    move.w  RAM_KEY_ROOT,d0",
        "    lea     RootShifts,a0",
        "    clr.w   d1",
        "    move.b  (a0,d0.w),d1",
        "    add.w   d1,d4",
        "    move.w  RAM_LIVE_OCT,d2",
        "    mulu.w  #12,d2",
        "    add.w   d2,d4",
        "    move.w  RAM_GTR_WARP,d0",
        "    tst.w   RAM_MODE",
        "    beq.w   .ChkOffWarp",
        "    move.w  RAM_PNO_WARP,d0",
        ".ChkOffWarp:",
        "    tst.w   d0",
        "    bne.w   .SkipWopnOff",
        "    cmpi.w  #2,RAM_MODE",
        "    beq.w   .SkipWopnOff",
        "    move.w  RAM_INST_IDX,d0",
        "    cmpi.w  #39,d0              ; INST 39 uses 0.5x carrier ($70) + +12st Block scaling",
        "    bne.w   .ChkWopn128Off",
        "    addi.w  #12,d4",
        "    bra.w   .SkipWopnOff",
        ".ChkWopn128Off:",
        "    cmpi.w  #128,d0",
        "    blt.w   .SkipWopnOff",
        "    subi.w  #128,d0",
        "    lea     WopnNoteOffsets,a0",
        "    move.b  (a0,d0.w),d0",
        "    ext.w   d0",
        "    add.w   d0,d4",
        ".SkipWopnOff:",
        "    cmpi.w  #12,d4            ; Keep >= C1 (12) so negative degrees never underflow",
        "    bge.w   .CCMinOk",
        "    moveq   #12,d4",
        ".CCMinOk:",
        "    lsl.w   #4,d4",
        "    move.w  (sp)+,d1",
        "    rts",
        "",
        "UpdateLiveJamDrum:",
        "    ; Tap Pad 2 Mode cycles 808 Groove (0..3); Hold ~0.5s (30 frames) jumps straight to OFF",
        "    cmpi.w  #5,RAM_ARTIC_MODE",
        "    blt.w   .JamNormal",
        "    btst    #7,RAM_PAD2_CUR+1",
        "    bne.w   .ClrJamHold",
        ".JamNormal:",
        "    move.w  RAM_PAD2_6NEW,d0",
        "    btst    #3,d0",
        "    beq.w   .ChkJamHold",
        "    clr.w   RAM_JAM_HOLD",
        "    addq.w  #1,RAM_JAM_GROOVE",
        "    cmpi.w  #7,RAM_JAM_GROOVE",
        "    blt.w   .JamStepOK",
        "    clr.w   RAM_JAM_GROOVE",
        ".JamStepOK:",
        "    clr.w   RAM_JAM_STEP",
        "    move.w  #1,RAM_JAM_TIMER",
        "    tst.w   RAM_JAM_GROOVE",
        "    beq.w   .JamOff",
        "    move.b  #$2B,d0",
        "    move.b  #$80,d1",
        "    jsr     YMWrite0",
        "    bra.w   .JamRedraw",
        ".ChkJamHold:",
        "    move.w  RAM_PAD2_6CUR,d0",
        "    btst    #3,d0",
        "    beq.w   .ClrJamHold",
        "    tst.w   RAM_JAM_GROOVE",
        "    beq.w   .ChkJamRun",
        "    addq.w  #1,RAM_JAM_HOLD",
        "    cmpi.w  #30,RAM_JAM_HOLD",
        "    blt.w   .ChkJamRun",
        "    clr.w   RAM_JAM_GROOVE",
        "    clr.w   RAM_JAM_HOLD",
        "    bra.w   .JamOff",
        ".ClrJamHold:",
        "    clr.w   RAM_JAM_HOLD",
        "    bra.w   .ChkJamRun",
        ".JamOff:",
        "    move.b  #$FF,PSG_PORT",
        "    clr.w   RAM_DAC_REM",
        "    clr.l   RAM_DAC_PTR",
        "    jsr     SyncPCMToZ80",
        ".JamRedraw:",
        "    jsr     DrawScreen",
        ".ChkJamRun:",
        "    tst.w   RAM_DAC_REM",
        "    beq.w   .JamNoTail",
        "    subq.w  #1,RAM_DAC_REM",
        "    bne.w   .JamNoTail",
        "    move.b  #$FF,PSG_PORT         ; Mute PSG snare noise tail cleanly after 50ms!",
        "    jsr     SyncPCMToZ80        ; Re-park Z80 bus if [PCM] is not active (zero 22kHz whine!)",
        ".JamNoTail:",
        "    move.w  RAM_JAM_GROOVE,d0",
        "    beq.w   .JamDone",
        "    subq.w  #1,RAM_JAM_TIMER",
        "    bgt.w   .JamDone",
        "    move.w  #7,RAM_JAM_TIMER      ; ~128 BPM 16th-note groove",
        "    subq.w  #1,d0",
        "    lsl.w   #4,d0               ; 16 bytes per pattern",
        "    lea     JamPatterns,a0",
        "    adda.w  d0,a0",
        "    move.w  RAM_JAM_STEP,d1",
        "    clr.w   d4",
        "    move.b  (a0,d1.w),d4",
        "    jsr     StartDACDrum",
        "    addq.w  #1,RAM_JAM_STEP",
        "    andi.w  #15,RAM_JAM_STEP",
        ".JamDone:",
        "    rts",
        "",
        "InitVDP:",
        "    lea     VDPRegs,a0",
        "    moveq   #18,d0",
        "    move.w  #$8000,d1",
        ".VReg:",
        "    move.b  (a0)+,d1",
        "    move.w  d1,VDP_CTRL",
        "    addi.w  #$0100,d1",
        "    dbf     d0,.VReg",
        "    move.l  #$40000003,VDP_CTRL",
        "    move.w  #$07FF,d0",
        ".ClrVRAM:",
        "    move.l  #0,VDP_DATA     ; BlastEm-safe write-only VRAM clear (no RMW read)",
        "    dbf     d0,.ClrVRAM",
        "    jsr     ClearPlaneB     ; Zero all 2048 words of Plane B ($E000..$EFFF) at boot",
        "    rts",
        "VDPRegs:",
        "    dc.b $04,$74,$30,$3C,$07,$6C,$00,$00,$00,$00,$FF,$00,$81,$3F,$00,$02,$01,$00,$00",
        "    even",
        "",
        "LoadTiles:",
        "    move.l  #$44000000,VDP_CTRL",
        "    lea     Font1BPP,a0",
        "    move.w  #767,d0",
        ".TileLoop:",
        "    move.b  (a0)+,d1",
        "    clr.l   d2",
        "    moveq   #7,d3",
        ".PixLoop:",
        "    lsl.l   #4,d2",
        "    btst    d3,d1",
        "    beq.w   .PixZero",
        "    ori.l   #1,d2",
        ".PixZero:",
        "    dbf     d3,.PixLoop",
        "    move.l  d2,VDP_DATA",
        "    dbf     d0,.TileLoop",
        "    move.l  #$4C000000,VDP_CTRL",
        "    moveq   #0,d4",
        ".SolidLoop:",
        "    move.l  d4,d2",
        "    move.l  d4,d1",
        "    lsl.l   #4,d1",
        "    or.l    d1,d2",
        "    move.l  d2,d1",
        "    lsl.l   #8,d1",
        "    or.l    d1,d2",
        "    move.l  d2,d1",
        "    swap    d1",
        "    or.l    d1,d2",
        "    moveq   #7,d3",
        ".SolidRow:",
        "    move.l  d2,VDP_DATA",
        "    dbf     d3,.SolidRow",
        "    addq.w  #1,d4",
        "    cmpi.w  #8,d4",
        "    blt.w   .SolidLoop",
        "    ; Load 8 opaque box-frame & backdrop tiles ($0068..$006F) for Plane B Sonic-yellow overlay",
        "    move.l  #$4D000000,VDP_CTRL     ; VRAM $0D00 = Tile $0068",
        "    lea     MenuBoxTiles,a0",
        "    move.w  #63,d0                  ; 8 tiles * 8 longwords = 64 longwords",
        ".MenuTileLp:",
        "    move.l  (a0)+,VDP_DATA",
        "    dbf     d0,.MenuTileLp",
        "    move.l  #$4E000000,VDP_CTRL",
        "    lea     Font1BPP,a0",
        "    move.w  #511,d0",
        ".MFontLp:",
        "    move.b  (a0)+,d1",
        "    clr.l   d2",
        "    moveq   #7,d3",
        ".MPixLp:",
        "    lsl.l   #4,d2",
        "    btst    d3,d1",
        "    beq.w   .MPixBg",
        "    ori.l   #1,d2",
        "    bra.w   .MPixNx",
        ".MPixBg:",
        "    ori.l   #3,d2",
        ".MPixNx:",
        "    dbf     d3,.MPixLp",
        "    move.l  d2,VDP_DATA",
        "    dbf     d0,.MFontLp",
        "    ; Load 8 hardware sprite tiles ($00B0..$00B7 at VRAM $1600) for Sonic & Tails 16x16 Emblems",
        "    move.l  #$56000000,VDP_CTRL",
        "    lea     SonicTailsSprites,a0",
        "    move.w  #63,d0",
        ".StSprLp:",
        "    move.l  (a0)+,VDP_DATA",
        "    dbf     d0,.StSprLp",
        "    ; Load 129 Book Sprite tiles ($00C0..$0140 at VRAM $1800) for circular torus & strip",
        "    move.l  #$58000000,VDP_CTRL     ; Load 320 Book Wedge tiles ($00C0..$01FF, <$4000 VRAM)",
        "    lea     BookSpriteTiles,a0",
        "    move.w  #(315*8)-1,d0           ; 315 tiles ($00C0..$01FA), leaves Wedge 11 lit unsplit",
        ".BkSprLp:",
        "    move.l  (a0)+,VDP_DATA",
        "    dbf     d0,.BkSprLp",
        "    move.l  #$40200000,VDP_CTRL     ; Load 22 extra Wedge+Strip tiles ($0001..$0016 at VRAM $0020)",
        "    lea     BookSpriteExtraTiles,a0",
        "    move.w  #(27*8)-1,d0            ; 9 tiles Wedge 11 lit ($0001..$0009) + 18 Strip ($000A..$001B)",
        ".BkSprLp2:",
        "    move.l  (a0)+,VDP_DATA",
        "    dbf     d0,.BkSprLp2",
        "    move.l  #$40000001,VDP_CTRL",
        "    lea     BookStripLargeTiles,a0",
        "    move.w  #(48*8)-1,d0",
        ".BkSprLp3:",
        "    move.l  (a0)+,VDP_DATA",
        "    dbf     d0,.BkSprLp3",
        "    move.l  #$46000001,VDP_CTRL",
        "    lea     BookPlaneBXLTiles,a0",
        "    move.w  BookPlaneBXLCount,d0",
        "    lsl.w   #3,d0",
        "    subq.w  #1,d0",
        ".BkSprLp4:",
        "    move.l  (a0)+,VDP_DATA",
        "    dbf     d0,.BkSprLp4",
        "    move.l  #$4CA00002,VDP_CTRL     ; BOOK MEDIUM single-cell tiles: 80 tiles ($0465..$04B4 @ VRAM $8CA0)",
        "    lea     BookMedSingleTiles,a0",
        "    move.w  #(80*8)-1,d0",
        ".BkSprLp3M:",
        "    move.l  (a0)+,VDP_DATA",
        "    dbf     d0,.BkSprLp3M",
        "    move.l  #$58A00002,VDP_CTRL",
        "    lea     BookNutLgOut,a0",
        "    move.w  #(10*8)-1,d0",
        ".NutL0:",
        "    move.l  (a0)+,VDP_DATA",
        "    dbf     d0,.NutL0",
        "    move.l  #$7F800002,VDP_CTRL",
        "    lea     BookNutSmFlu+32,a0",
        "    move.w  #(4*8)-1,d0",
        ".NutL1:",
        "    move.l  (a0)+,VDP_DATA",
        "    dbf     d0,.NutL1",
        "    move.l  #$5A000002,VDP_CTRL     ; Load 288 Medium 116x116 Torus tiles ($04D0..$05EF at VRAM $9A00..$BDFF)",
        "    lea     BookMedWedgeTiles,a0",
        "    move.w  #(288*8)-1,d0",
        ".BkSprLp5:",
        "    move.l  (a0)+,VDP_DATA",
        "    dbf     d0,.BkSprLp5",
        "    ; Load 14 dimmed-grey-on-navy glyphs at unused VRAM $BE00..$BFBF (Tiles $05F0..$05FD)",
        "    move.l  #$7E000002,VDP_CTRL     ; VRAM $BE00 = Tile $05F0",
        "    lea     DimmedGlyphIdx,a2",
        "    moveq   #13,d4",
        ".DimGlyphLp:",
        "    clr.w   d0",
        "    move.b  (a2)+,d0",
        "    lsl.w   #3,d0",
        "    lea     Font1BPP,a0",
        "    adda.w  d0,a0",
        "    moveq   #7,d0",
        ".DimRowLp:",
        "    move.b  (a0)+,d1",
        "    clr.l   d2",
        "    moveq   #7,d3",
        ".DimPixLp:",
        "    lsl.l   #4,d2",
        "    btst    d3,d1",
        "    beq.w   .DimPixBg",
        "    ori.l   #6,d2",
        "    bra.w   .DimPixNx",
        ".DimPixBg:",
        "    ori.l   #7,d2",
        ".DimPixNx:",
        "    dbf     d3,.DimPixLp",
        "    move.l  d2,VDP_DATA",
        "    dbf     d0,.DimRowLp",
        "    dbf     d4,.DimGlyphLp",
        "    move.l  #$7C000003,VDP_CTRL     ; Zero VRAM $FC00..$FFFF (HScroll table = 0)",
        "    move.w  #255,d0",
        ".ClrHScr:",
        "    move.l  #$00000000,VDP_DATA",
        "    dbf     d0,.ClrHScr",
        "    rts",
        "SonicTailsSprites:",
        "    ; Emblem 0 (Tiles $00B0..$00B3): 16x16 Blue Speed-Star & Gold Ring (1=Blue, 2=Gold, 3=White)",
        "    dc.l $00000110,$00001111,$00011221,$00112202,$01122000,$11220011,$12200111,$12001111",
        "    dc.l $12001111,$12200111,$11220011,$01122000,$00112202,$00011221,$00001111,$00000110",
        "    dc.l $01100000,$11110000,$12211000,$20221100,$00022110,$11002211,$11100221,$11110021",
        "    dc.l $11110021,$11100221,$11002211,$00022110,$20221100,$12211000,$11110000,$01100000",
        "    ; Emblem 1 (Tiles $00B4..$00B7): 16x16 Twin-Tail Fox Emblem (4=Amber, 3=White, 2=Gold)",
        "    dc.l $04400000,$04340000,$04334000,$04434000,$00444400,$00044444,$00444433,$04444333",
        "    dc.l $04444333,$00444433,$00044444,$00444400,$04434000,$04334000,$04340000,$04400000",
        "    dc.l $00000440,$00004340,$00043340,$00043440,$00444400,$44444000,$33444400,$33344440",
        "    dc.l $33344440,$33444400,$44444000,$00444400,$00043440,$00043340,$00004340,$00000440",
        "MenuBoxTiles:",
        "    ; Tile $0068: Opaque dark backdrop fill (color 3)",
        "    dcb.l   8,$33333333",
        "    ; Tile $0069: Top border (yellow $1 line over color $3)",
        "    dc.l    $33333333,$11111111,$11111111,$33333333,$33333333,$33333333,$33333333,$33333333",
        "    ; Tile $006A: Bottom border",
        "    dc.l    $33333333,$33333333,$33333333,$33333333,$33333333,$11111111,$11111111,$33333333",
        "    ; Tile $006B: Left border",
        "    dcb.l   8,$31133333",
        "    ; Tile $006C: Right border",
        "    dcb.l   8,$33333113",
        "    ; Tile $006D: Top-Left corner",
        "    dc.l    $33333333,$31111111,$31111111,$31133333,$31133333,$31133333,$31133333,$31133333",
        "    ; Tile $006E: Top-Right corner",
        "    dc.l    $33333333,$11111113,$11111113,$33333113,$33333113,$33333113,$33333113,$33333113",
        "    ; Tile $006F: Bottom-Left / Bottom-Right / Divider bar (horizontal rule)",
        "    dc.l    $33333333,$33333333,$33333333,$11111111,$11111111,$33333333,$33333333,$33333333",
        "",
        "ApplyPalette:",
        "    move.l  #$C0000000,VDP_CTRL",
        "    move.w  RAM_PAL_IDX,d0",
        "    lsl.w   #4,d0",
        "    lea     Palettes,a0",
        "    adda.w  d0,a0",
        "    moveq   #7,d1",
        ".PalLoop:",
        "    move.w  (a0)+,VDP_DATA",
        "    dbf     d1,.PalLoop",
        "    move.l  #$C00E0000,VDP_CTRL     ; CRAM Pal 0 Color 7 = Medium Slate ($0666) for subtle Book Sprite outlines",
        "    move.w  #$0666,VDP_DATA",
        "    move.l  #$C0100000,VDP_CTRL     ; CRAM Pal 0 Color 8 ($C010) = RAM_NUT_COLOR (default $0AAA grey)",
        "    move.w  RAM_NUT_COLOR,VDP_DATA",
        "    ; Load CRAM Palette 1 ($C020): Sonic Menu Yellow ($00EE), Active White ($0EEE), Opaque Box ($0002)",
        "    move.l  #$C0200000,VDP_CTRL",
        "    move.w  #$0000,VDP_DATA         ; Color 0: Transparent",
        "    move.w  #$00EE,VDP_DATA         ; Color 1: Sonic Menu Yellow",
        "    move.w  #$0EEE,VDP_DATA         ; Color 2: Crisp White Highlight",
        "    move.w  #$0002,VDP_DATA         ; Color 3: Opaque Deep Navy Box Fill",
        "    ; Load CRAM Palette 2 ($C040): Active Menu Row (Crisp White $0EEE on Navy $0002)",
        "    move.l  #$C0400000,VDP_CTRL",
        "    move.w  #$0000,VDP_DATA         ; Color 0: Transparent",
        "    move.w  #$0EEE,VDP_DATA         ; Color 1: Crisp White Active Text & '>' Cursor",
        "    move.w  #$00EE,VDP_DATA         ; Color 2: Gold Accent",
        "    move.w  #$0002,VDP_DATA         ; Color 3: Opaque Deep Navy Box Fill",
        "    ; Load CRAM Palette 3 ($C060): Sonic Cobalt Blue ($0E40), Ring Gold ($00EE), White ($0EEE), Tails Amber ($008E)",
        "    move.l  #$C0600000,VDP_CTRL",
        "    move.w  #$0000,VDP_DATA         ; Color 0: Transparent",
        "    move.w  #$0E40,VDP_DATA         ; Color 1: Sonic Cobalt Blue",
        "    move.w  #$00EE,VDP_DATA         ; Color 2: Ring Gold",
        "    move.w  #$0EEE,VDP_DATA         ; Color 3: Crisp White",
        "    move.w  #$008E,VDP_DATA         ; Color 4: Tails Twin-Tail Amber",
        "    move.w  #$0000,VDP_DATA         ; Color 5: Unused",
        "    move.w  #$0666,VDP_DATA         ; Color 6: Dimmed Slate Grey (for N/A menu text)",
        "    move.w  #$0002,VDP_DATA         ; Color 7: Deep Navy Box Fill (matches Pal 1/2 bg)",
        "    rts",
        "Palettes:",
        "    dc.w $0000,$0EEE,$0222,$04E4,$0A62,$0EE0,$0626,$0000",
        "    dc.w $0CEE,$0000,$08AA,$002A,$0ACC,$004E,$0EEE,$0222",
        "    dc.w $0204,$06EE,$0214,$0C4E,$0428,$0EE0,$0608,$0204",
        "    dc.w $008E,$0EEE,$006C,$00AE,$0A62,$00EE,$0214,$008E ; 3: Tails fur + white",
        "    dc.w $0210,$0EEE,$0421,$0E40,$008E,$00EE,$0820,$0210 ; 4: Sonic Cobalt & Tails Amber Tribute",
        "",
        "DrawScreen:",
        "    move.w  RAM_SCALE_IDX,d0",
        "    lsl.w   #6,d0",
        "    lea     ScaleTable,a3",
        "    adda.w  d0,a3",
        "    move.w  (a3)+,d5",
        "    move.l  #$C0060000,VDP_CTRL",
        "    move.w  RAM_SCALE_IDX,d0",
        "    mulu.w  #6,d0",
        "    lea     ScaleColors,a1",
        "    adda.w  d0,a1",
        "    move.w  (a1)+,VDP_DATA",
        "    move.w  (a1)+,VDP_DATA",
        "    move.w  (a1)+,VDP_DATA",
        "    move.l  #$40840003,VDP_CTRL",
        "    lea     TitleBanner,a0",
        "    moveq   #35,d1",
        "    jsr     PrintFixed",
        "    cmpi.w  #3,RAM_MODE",
        "    beq.w   .HeaderJukebox",
        "    tst.w   RAM_PB_IDX",
        "    bpl.w   .HeaderPlaybook",
        "    move.l  #$41040003,VDP_CTRL",
        "    move.l  a3,a0",
        "    moveq   #29,d1",
        "    jsr     PrintFixed",
        "    lea     ModeTagGtr,a0",
        "    tst.w   RAM_MODE",
        "    beq.w   .PrMode",
        "    lea     ModeTagPno,a0",
        "    cmpi.w  #1,RAM_MODE",
        "    beq.w   .PrMode",
        "    lea     ModeTagPcm,a0",
        ".PrMode:",
        "    moveq   #5,d1",
        "    jsr     PrintFixed",
        "    move.l  #$41840003,VDP_CTRL",
        "    lea     30(a3),a0",
        "    moveq   #31,d1",
        "    jsr     PrintFixed",
        "    move.w  RAM_KEY_ROOT,d0",
        "    lsl.w   #2,d0",
        "    lea     KeyNames,a0",
        "    adda.w  d0,a0",
        "    moveq   #3,d1",
        "    jsr     PrintFixed",
        "    bra.w   .DrawTorus",
        ".HeaderPlaybook:",
        "    move.w  RAM_PB_IDX,d0",
        "    mulu.w  #168,d0",
        "    lea     PlaybookTable,a2",
        "    adda.w  d0,a2",
        "    move.l  #$41040003,VDP_CTRL",
        "    move.l  a2,a0",
        "    moveq   #29,d1",
        "    jsr     PrintFixed",
        "    lea     ModeTagGtr,a0",
        "    tst.w   RAM_MODE",
        "    beq.w   .PrPBMode",
        "    lea     ModeTagPno,a0",
        ".PrPBMode:",
        "    moveq   #5,d1",
        "    jsr     PrintFixed",
        "    move.l  #$41840003,VDP_CTRL",
        "    lea     32(a2),a0",
        "    move.w  RAM_PB_STAGE,d0",
        "    mulu.w  #34,d0",
        "    adda.w  d0,a0",
        "    addq.l  #2,a0",
        "    moveq   #31,d1",
        "    jsr     PrintFixed",
        "    move.w  RAM_KEY_ROOT,d0",
        "    lsl.w   #2,d0",
        "    lea     KeyNames,a0",
        "    adda.w  d0,a0",
        "    moveq   #3,d1",
        "    jsr     PrintFixed",
        "    bra.w   .DrawTorus",
        ".HeaderJukebox:",
        "    move.w  RAM_TRACK_IDX,d0",
        "    mulu.w  #70,d0",
        "    lea     AlbumTable,a2",
        "    adda.w  d0,a2",
        "    move.l  #$41040003,VDP_CTRL",
        "    lea     8(a2),a0",
        "    moveq   #29,d1",
        "    jsr     PrintFixed",
        "    lea     ModeTagAlb,a0",
        "    moveq   #5,d1",
        "    jsr     PrintFixed",
        "    move.l  #$41840003,VDP_CTRL",
        "    lea     38(a2),a0",
        "    moveq   #31,d1",
        "    jsr     PrintFixed",
        "    move.w  RAM_KEY_ROOT,d0",
        "    lsl.w   #2,d0",
        "    lea     KeyNames,a0",
        "    adda.w  d0,a0",
        "    moveq   #3,d1",
        "    jsr     PrintFixed",
        ".DrawTorus:",
        "    cmpi.w  #3,RAM_VIS_STYLE",
        "    bne.w   .ClearClassicPlaneA",
        "    lea     TorusCoords,a2",
        "    moveq   #0,d6",
        ".TorusLoop:",
        "    move.w  (a2)+,d0",
        "    move.w  #$0064,d2",
        "    btst    d6,d5",
        "    beq.w   .DrawNode",
        "    move.w  #$0063,d2",
        "    tst.w   d6",
        "    bne.w   .CheckLive",
        "    tst.w   RAM_ROOT_HILITE     ; Mode 0 (BOTH) highlights root 0 on Torus; Modes 1 & 2 keep Torus uniform",
        "    bne.w   .CheckLive",
        "    move.w  #$0065,d2",
        ".CheckLive:",
        "    cmpi.w  #3,RAM_MODE",
        "    beq.w   .CheckLead",
        "    move.w  RAM_ACTIVE_MASK,d1",
        "    btst    d6,d1",
        "    beq.w   .CheckLead",
        "    move.w  #$0065,d2",
        ".CheckLead:",
        "    cmp.w   RAM_LEAD_PC,d6",
        "    bne.w   .DrawNode",
        "    move.w  #$0065,d2",
        ".DrawNode:",
        "    jsr     Draw2x2",
        "    addq.w  #1,d6",
        "    cmpi.w  #12,d6",
        "    blt.w   .TorusLoop",
        "    move.w  RAM_KEY_ROOT,d0",
        "    lea     RootShifts,a4",
        "    move.b  (a4,d0.w),d4",
        "    moveq   #0,d6",
        ".StripLoop:",
        "    move.w  d6,d7",
        "    cmpi.w  #12,d7",
        "    blt.w   .ModOK",
        "    subi.w  #12,d7",
        ".ModOK:",
        "    move.w  #$0064,d2",
        "    cmpi.w  #1,RAM_MODE",
        "    bne.w   .CheckActive",
        "    move.w  d7,d1",
        "    add.w   d4,d1",
        "    cmpi.w  #12,d1",
        "    blt.w   .AbsOK",
        "    subi.w  #12,d1",
        ".AbsOK:",
        "    move.w  #$0066,d2",
        "    lea     BlackKeyMask,a5",
        "    tst.b   (a5,d1.w)",
        "    beq.w   .CheckActive",
        "    move.w  #$0067,d2",
        ".CheckActive:",
        "    btst    d7,d5",
        "    beq.w   .PlotCell",
        "    move.w  #$0063,d2",
        "    tst.w   d6",
        "    bne.w   .CheckStripLive",
        "    cmpi.w  #2,RAM_ROOT_HILITE  ; Modes 0 (BOTH) & 1 (STRIP) highlight root 0 on Strip; Mode 2 (OFF) skips",
        "    bge.w   .CheckStripLive",
        "    move.w  #$0065,d2",
        ".CheckStripLive:",
        "    cmpi.w  #3,RAM_MODE",
        "    beq.w   .ChkSL",
        "    move.w  RAM_ACTIVE_MASK,d1",
        "    btst    d7,d1",
        "    beq.w   .ChkSL",
        "    move.w  #$0065,d2",
        ".ChkSL:",
        "    cmp.w   RAM_LEAD_PC,d7",
        "    bne.w   .PlotCell",
        "    move.w  #$0065,d2",
        ".PlotCell:",
        "    move.w  #18,d0",
        "    add.w   d6,d0",
        "    add.w   d0,d0",
        "    addi.w  #$0480,d0",
        "    jsr     PlotVBar3",
        "    addq.w  #1,d6",
        "    cmpi.w  #16,d6",
        "    blt.w   .StripLoop",
        "    bra.w   .AfterClassicVis",
        ".ClearClassicPlaneA:",
        "    lea     TorusCoords,a2",
        "    moveq   #0,d6",
        "    clr.w   d2",
        ".ClrTLp:",
        "    move.w  (a2)+,d0",
        "    jsr     Draw2x2",
        "    addq.w  #1,d6",
        "    cmpi.w  #12,d6",
        "    blt.w   .ClrTLp",
        "    moveq   #0,d6",
        ".ClrSLp:",
        "    move.w  #18,d0",
        "    add.w   d6,d0",
        "    add.w   d0,d0",
        "    addi.w  #$0480,d0",
        "    jsr     PlotVBar3",
        "    addq.w  #1,d6",
        "    cmpi.w  #16,d6",
        "    blt.w   .ClrSLp",
        ".AfterClassicVis:",
        "    cmpi.w  #3,RAM_MODE",
        "    beq.w   .SkI",
        "    move.l  #$4A840003,VDP_CTRL",
        "    move.w  RAM_INST_IDX,d0",
        "    mulu.w  #24,d0",
        "    lea     PatchNames,a0",
        "    cmpi.w  #2,RAM_MODE",
        "    bne.w   .PrPatchNm",
        "    lea     PCMWaveNames,a0   ; Show WAV 00..07 preset name in [PCM] slot",
        ".PrPatchNm:",
        "    adda.w  d0,a0",
        "    moveq   #23,d1",
        "    jsr     PrintFixed",
        "    move.l  #$4AB40003,VDP_CTRL",
        "    move.w  RAM_LIVE_OCT,d0",
        "    subq.w  #1,d0",
        "    mulu.w  #6,d0",
        "    lea     OctNames,a0",
        "    adda.w  d0,a0",
        "    moveq   #5,d1",
        "    jsr     PrintFixed",
        "    move.l  #$4B140003,VDP_CTRL",
        "    move.w  RAM_ARTIC_MODE,d0",
        "    mulu.w  #7,d0",
        "    lea     ArticNames,a0",
        "    adda.w  d0,a0",
        "    moveq   #6,d1",
        "    jsr     PrintFixed",
        "    move.l  #$4B220003,VDP_CTRL",
        "    move.w  RAM_JAM_GROOVE,d0",
        "    mulu.w  #6,d0",
        "    lea     JamNames,a0",
        "    adda.w  d0,a0",
        "    moveq   #5,d1",
        "    jsr     PrintFixed",
        "    move.l  #$4B940003,VDP_CTRL",
        "    move.w  RAM_SH1_SUB,d0",
        "    lsl.w   #3,d0",
        "    lea     SubNames,a0",
        "    adda.w  d0,a0",
        "    moveq   #7,d1",
        "    jsr     PrintFixed",
        "    move.l  #$4BA60003,VDP_CTRL",
        "    move.w  RAM_DLY_MODE,d0",
        "    lsl.w   #3,d0",
        "    lea     DlyNames,a0",
        "    adda.w  d0,a0",
        "    moveq   #7,d1",
        "    jsr     PrintFixed",
        "    move.l  #$4B3E0003,VDP_CTRL     ; Row 22 Col 31..38 (under 440HZ): 8-char SUS: tag ; [UI-v320]",
        "    move.w  RAM_MIDI_SUSTAIN,d0 ; Load sustain mode (0..6)",
        "    beq.w   .PrSusBlank         ; 0 = OFF -> always print 8 blank spaces",
        "    move.w  RAM_SUS_HUD_VIS,d1  ; Check HUD visibility policy (0=OFF, 1=AUTO, 2=ALWAYS)",
        "    beq.w   .PrSusBlank         ; 0 = HIDDEN -> keep HUD clean",
        "    cmpi.w  #2,d1               ; 2 = ALWAYS -> show badge even without MIDI connected",
        "    bge.w   .PrSusClamp",
        "    tst.w   RAM_PORT2_MIDI      ; Mode 1 (AUTO-MIDI): is Port 2 hardware MIDI active?",
        "    bne.w   .PrSusClamp",
        "    tst.w   RAM_MIDI_HEAD       ; Has ALSA FIFO received any MIDI bytes since boot?",
        "    bne.w   .PrSusClamp",
        "    tst.w   RAM_MIDI_LAST       ; Is a MIDI note currently active/latched (>= 0)?",
        "    bpl.w   .PrSusClamp",
        ".PrSusBlank:",
        "    clr.w   d0                  ; Select index 0 (8 spaces)",
        "    bra.w   .PrSusIdxOK",
        ".PrSusClamp:",
        "    cmpi.w  #7,d0               ; Clamp safely to 0..6",
        "    blt.w   .PrSusIdxOK",
        "    clr.w   d0",
        ".PrSusIdxOK:",
        "    lsl.w   #3,d0               ; 8 bytes per HUD sustain tag",
        "    lea     SusHudNames,a0      ; Point a0 to mode-specific 8-char tag",
        "    adda.w  d0,a0",
        "    moveq   #7,d1               ; Print 8 characters (dbf 7..0)",
        "    jsr     PrintFixed",
        ".SkI:",
        "    move.l  #$4AC20003,VDP_CTRL",
        "    cmpi.w  #3,RAM_MODE",
        "    beq.w   .DrawTuneLbl",
        "    cmpi.w  #5,RAM_ARTIC_MODE",
        "    blt.w   .DrawTuneLbl",
        "    move.w  RAM_ARP_SPEED,d0",
        "    mulu.w  #6,d0",
        "    lea     ArpSpdNames,a0",
        "    adda.w  d0,a0",
        "    moveq   #5,d1",
        "    jsr     PrintFixed",
        "    bra.w   .DoneTopRightLbl",
        ".DrawTuneLbl:",
        "    ; Display ' 440HZ'..' 415HZ' in EQUAL 12-TET, or 'R440HZ'..'R415HZ' when RAMEAU 1726 is active",
        "    move.w  RAM_TEMPERAMENT,d0",
        "    lsl.w   #2,d0",
        "    or.w    RAM_TUNING_IDX,d0     ; Combined index 0..7 into 8x6-byte TuneNames",
        "    mulu.w  #6,d0",
        "    lea     TuneNames,a0",
        "    adda.w  d0,a0",
        "    moveq   #5,d1",
        "    jsr     PrintFixed",
        ".DoneTopRightLbl:",
        "    move.l  #$4C040003,VDP_CTRL",
        "    lea     HelpBanner,a0",
        "    moveq   #35,d1",
        "    jsr     PrintFixed",
        "    move.l  #$4D040003,VDP_CTRL",
        "    lea     DedicationTxt,a0",
        "    moveq   #35,d1",
        "    jsr     PrintFixed",
        "    tst.w   RAM_MENU_OPEN",
        "    beq.w   .DsNoMenu",
        "    jsr     DrawSettingsOverlay",
        "    rts",
        ".DsNoMenu:",
        "    bra.w   DrawBookSprites     ; Render CRAM Pal 0 circular torus & strip sprites (unless CLASSIC BLKS)",
        "HandleSettingsInput:",
        "    move.w  RAM_PAD_NEW,d2",
        "    btst    #6,d2                   ; Pad 1 Button A pressed inside Settings Overlay?",
        "    beq.w   .HsiNoBtnA",
        "    tst.w   RAM_MENU_A_ACT          ; 0 = SLOT CYCLE ([GTR]->[PNO]->[PCM]), 1 = DISABLED",
        "    bne.w   .HsiNoBtnA",
        "    move.w  #1,RAM_A_USED           ; Prevent A release from double-stepping if menu closes",
        "    jsr     CycleLiveSlotInMenu     ; Cycle [GTR] <-> [PNO] <-> [PCM] & redraw HUD + overlay",
        "    rts",
        ".HsiNoBtnA:",
        "    btst    #4,d2",
        "    bne.w   .HsiClose",
        "    btst    #5,d2",
        "    bne.w   .HsiClose",
        "    jsr     GetMenuPageTable        ; a2 -> page ID bytes, d4 = row count on active page",
        "    btst    #0,d2                   ; D-Pad Up",
        "    beq.w   .HsiNoUp",
        "    tst.w   RAM_MENU_ROW",
        "    bmi.w   .HsiUpFromTab           ; From top tab bar (-1), wrap to EXIT MENU at bottom",
        "    subq.w  #1,RAM_MENU_ROW",
        "    bra.w   .HsiRedraw",
        ".HsiUpFromTab:",
        "    move.w  d4,d0",
        "    subq.w  #1,d0",
        "    move.w  d0,RAM_MENU_ROW",
        "    bra.w   .HsiRedraw",
        ".HsiNoUp:",
        "    btst    #1,d2                   ; D-Pad Down",
        "    beq.w   .HsiNoDn",
        "    tst.w   RAM_MENU_ROW",
        "    bmi.w   .HsiDnFromTab           ; From top tab bar (-1), enter Row 0 of active page",
        "    addq.w  #1,RAM_MENU_ROW",
        "    cmp.w   RAM_MENU_ROW,d4",
        "    bgt.w   .HsiRedraw",
        "    move.w  #$FFFF,RAM_MENU_ROW   ; Down past EXIT MENU -> highlight top Page tab bar (-1)",
        "    bra.w   .HsiRedraw",
        ".HsiDnFromTab:",
        "    clr.w   RAM_MENU_ROW",
        "    bra.w   .HsiRedraw",
        ".HsiNoDn:",
        "    clr.w   d3",
        "    btst    #2,d2                   ; D-Pad Left",
        "    beq.w   .HsiChkR",
        "    moveq   #-1,d3",
        "    bra.w   .HsiChkTabLR",
        ".HsiChkR:",
        "    btst    #3,d2                   ; D-Pad Right",
        "    bne.w   .HsiSetR",
        "    btst    #7,d2                   ; Start activates TEMPERAMENT (10), RESET ALL (26) or EXIT MENU (27)",
        "    beq.w   .HsiRefreshPort",
        "    tst.w   RAM_MENU_ROW",
        "    bmi.w   .HsiRefreshPort",
        "    move.w  RAM_MENU_ROW,d1",
        "    clr.w   d0",
        "    move.b  (a2,d1.w),d0",
        "    cmpi.w  #10,d0",
        "    blt.w   .HsiRefreshPort",
        ".HsiSetR:",
        "    moveq   #1,d3",
        ".HsiChkTabLR:",
        "    tst.w   RAM_MENU_ROW            ; On top tab bar (-1), Left/Right flips Page 1 <-> 2 <-> 3",
        "    bpl.w   .HsiEdit",
        "    add.w   d3,RAM_MENU_PAGE",
        "    bpl.w   .HsiPageMax",
        "    move.w  #2,RAM_MENU_PAGE",
        "    bra.w   .HsiPageRedraw",
        ".HsiPageMax:",
        "    cmpi.w  #3,RAM_MENU_PAGE",
        "    blt.w   .HsiPageRedraw",
        "    clr.w   RAM_MENU_PAGE",
        ".HsiPageRedraw:",
        "    jsr     ClearPlaneB",
        "    jsr     DrawSettingsOverlay",
        "    rts",
        ".HsiEdit:",
        "    move.w  RAM_MENU_ROW,d1",
        "    clr.w   d0",
        "    move.b  (a2,d1.w),d0            ; Map page row -> exact 0..27 setting ID",
        "    beq.w   .EditHarm",
        "    cmpi.w  #1,d0",
        "    beq.w   .EditRoot",
        "    cmpi.w  #2,d0",
        "    beq.w   .EditPcmDly",
        "    cmpi.w  #3,d0",
        "    beq.w   .EditPcmPrio",
        "    cmpi.w  #4,d0",
        "    beq.w   .EditTuneK",
        "    cmpi.w  #5,d0",
        "    beq.w   .EditPalFix",
        "    cmpi.w  #6,d0",
        "    beq.w   .EditRingChime",
        "    cmpi.w  #7,d0",
        "    beq.w   .EditLfoSpeed",
        "    cmpi.w  #8,d0",
        "    beq.w   .EditArpDir",
        "    cmpi.w  #9,d0",
        "    beq.w   .EditStereoMode",
        "    cmpi.w  #10,d0",
        "    beq.w   .EditTemperament",
        "    cmpi.w  #11,d0",
        "    beq.w   .EditTempRot",
        "    cmpi.w  #12,d0",
        "    beq.w   .EditMenuAAct",
        "    cmpi.w  #13,d0",
        "    beq.w   .EditVisStyle",
        "    cmpi.w  #14,d0",
        "    beq.w   .EditNutStyle",
        "    cmpi.w  #15,d0",
        "    beq.w   .EditP1ABC",
        "    cmpi.w  #16,d0",
        "    beq.w   .EditExtInst",
        "    cmpi.w  #17,d0",
        "    beq.w   .EditGtrWarp",
        "    cmpi.w  #18,d0",
        "    beq.w   .EditPnoWarp",
        "    cmpi.w  #19,d0",
        "    beq.w   .EditAutoVib",
        "    cmpi.w  #20,d0",
        "    beq.w   .EditVoiceDetune",
        "    cmpi.w  #21,d0",
        "    beq.w   .EditScaleOrder",
        "    cmpi.w  #22,d0",
        "    beq.w   .EditColorTheme",
        "    cmpi.w  #23,d0",
        "    beq.w   .EditMidiMode",
        "    cmpi.w  #24,d0",
        "    beq.w   .EditMidiKeys",
        "    cmpi.w  #25,d0",
        "    beq.w   .EditPort2Mode",
        "    cmpi.w  #28,d0              ; Page 2 Row ID 28: Toggle CC 64 Sustain Hold",
        "    beq.w   .EditMidiSustain",
        "    cmpi.w  #29,d0              ; Page 2 Row ID 29: Cycle MIDI CHAN (OMNI / CH 01..16)",
        "    beq.w   .EditMidiChan",
        "    cmpi.w  #30,d0              ; Page 3 Row ID 30: Cycle NUT COLOR preset (0..6)",
        "    beq.w   .EditNutColor",
        "    cmpi.w  #26,d0",
        "    beq.w   .HsiResetAll",
        "    cmpi.w  #27,d0",
        "    beq.w   .HsiClose",
        "    rts",
        ".EditMidiMode:                      ; ADDED FOR MIDI (v292): 0=SYNTH 14 <-> 1=5-V POLY",
        "    eori.w  #1,RAM_MIDI_MODE",
        "    bra.w   .HsiRedraw",
        ".EditMidiKeys:                      ; ADDED FOR MIDI (v292): 0=CHROM..3=CHR-DEG",
        "    add.w   d3,RAM_MIDI_KEYS",
        "    andi.w  #3,RAM_MIDI_KEYS",
        "    bra.w   .HsiRedraw",
        ".EditPort2Mode:                     ; ADDED FOR MIDI (v292): 0=AUTO, 1=PAD ONLY, 2=MIDI LOCK",
        "    add.w   d3,RAM_PORT2_MODE",
        "    bpl.w   .Ep2Max",
        "    move.w  #2,RAM_PORT2_MODE",
        "    bra.w   .Ep2Sync",
        ".Ep2Max:",
        "    cmpi.w  #3,RAM_PORT2_MODE",
        "    blt.w   .Ep2Sync",
        "    clr.w   RAM_PORT2_MODE",
        ".Ep2Sync:",
        "    clr.w   RAM_PORT2_MIDI",
        "    bra.w   .HsiRedraw",
        ".EditMidiSustain:                   ; Cycle RAM_MIDI_SUSTAIN across 0..6 modes ; [MIDI-v312]",
        "    add.w   d3,RAM_MIDI_SUSTAIN ; Step sustain mode by d3 (-1 Left, +1 Right)",
        "    bpl.w   .EmsMax             ; >= 0 -> check upper bound 7",
        "    move.w  #6,RAM_MIDI_SUSTAIN ; Wrap below 0 -> 6 (1-CHORD LATCH)",
        "    bra.w   .HsiFullRedraw      ; Update Plane A S:LTCH badge & menu immediately",
        ".EmsMax:",
        "    cmpi.w  #7,RAM_MIDI_SUSTAIN ; 7 total modes (0..6)",
        "    blt.w   .EmsChkOff          ; Within 0..6 -> flush if switched to 0 (OFF)",
        "    clr.w   RAM_MIDI_SUSTAIN    ; Wrap above 6 -> 0 (OFF)",
        ".EmsChkOff:",
        "    tst.w   RAM_MIDI_SUSTAIN    ; Switched to 0 (OFF)?",
        "    bne.w   .HsiFullRedraw      ; Non-zero -> update Plane A [SUS] badge & menu",
        "    jsr     FlushMidiSustain    ; Switched to OFF -> release any latched unheld notes",
        "    bra.w   .HsiFullRedraw      ; Update Plane A [SUS] badge & menu",
        ".EditMidiChan:                      ; Cycle RAM_MIDI_CHAN across 0 (OMNI) and 1..16 (CH 01..16)",
        "    add.w   d3,RAM_MIDI_CHAN    ; Step channel filter by d3 (-1 Left, +1 Right)",
        "    bpl.w   .EmcMax             ; >= 0 -> check upper bound 17",
        "    move.w  #16,RAM_MIDI_CHAN   ; Wrap below 0 (OMNI) -> 16 (CH 16)",
        "    bra.w   .HsiRedraw          ; Redraw Settings Overlay",
        ".EmcMax:",
        "    cmpi.w  #17,RAM_MIDI_CHAN   ; 17 total options (0=OMNI, 1..16=CH 01..16)",
        "    blt.w   .HsiRedraw          ; Within 0..16 -> redraw Settings Overlay",
        "    clr.w   RAM_MIDI_CHAN       ; Wrap above 16 -> 0 (ALL (OMNI))",
        "    bra.w   .HsiRedraw          ; Redraw Settings Overlay",
        ".EditNutColor:                      ; Cycle RAM_NUT_PRESET (0..6) & update CRAM $C010",
        "    add.w   d3,RAM_NUT_PRESET   ; Step preset index by d3 (-1 Left, +1 Right)",
        "    bpl.w   .EncMax             ; >= 0 -> check upper bound 7",
        "    move.w  #6,RAM_NUT_PRESET   ; Wrap below 0 -> 6 (EMERALD)",
        "    bra.w   .EncApply           ; Apply CRAM color",
        ".EncMax:",
        "    cmpi.w  #7,RAM_NUT_PRESET   ; 7 presets total (0..6)",
        "    blt.w   .EncApply           ; Within 0..6 -> apply CRAM color",
        "    clr.w   RAM_NUT_PRESET      ; Wrap above 6 -> 0 (GREY)",
        ".EncApply:",
        "    move.w  RAM_NUT_PRESET,d0   ; Load preset index (0..6)",
        "    add.w   d0,d0               ; Word byte offset (d0 * 2)",
        "    lea     NutColorPresets,a0  ; Point a0 to 7-word CRAM 0BGR color table",
        "    move.w  (a0,d0.w),d1        ; Read selected 12-bit CRAM 0BGR color",
        "    move.w  d1,RAM_NUT_COLOR    ; Store selected nut color in $FF0142",
        "    move.l  #$C0100000,VDP_CTRL ; Target CRAM Pal 0 Color 8 ($C010) directly",
        "    move.w  d1,VDP_DATA         ; Update nut color without disturbing scale colors $C006..$C00A",
        "    bra.w   .HsiRedraw          ; Redraw Settings Overlay",
        ".EditColorTheme:",
        "    add.w   d3,RAM_PAL_IDX",
        "    bpl.w   .EctMax",
        "    move.w  #4,RAM_PAL_IDX",
        "    bra.w   .EctApply",
        ".EctMax:",
        "    cmpi.w  #5,RAM_PAL_IDX",
        "    blt.w   .EctApply",
        "    clr.w   RAM_PAL_IDX",
        ".EctApply:",
        "    jsr     ApplyPalette",
        "    bra.w   .HsiFullRedraw",
        ".EditScaleOrder:",
        "    add.w   d3,RAM_SCALE_ORDER",
        "    bpl.w   .EsoMax",
        "    move.w  #3,RAM_SCALE_ORDER",
        "    bra.w   .HsiRedraw",
        ".EsoMax:",
        "    cmpi.w  #4,RAM_SCALE_ORDER",
        "    blt.w   .HsiRedraw",
        "    clr.w   RAM_SCALE_ORDER",
        "    bra.w   .HsiRedraw",
        ".EditVoiceDetune:",
        "    add.w   d3,RAM_VOICE_DETUNE",
        "    bpl.w   .EvdMax",
        "    move.w  #8,RAM_VOICE_DETUNE",
        "    bra.w   .HsiRedraw",
        ".EvdMax:",
        "    cmpi.w  #9,RAM_VOICE_DETUNE",
        "    blt.w   .HsiRedraw",
        "    clr.w   RAM_VOICE_DETUNE",
        "    bra.w   .HsiRedraw",
        ".EditAutoVib:",
        "    add.w   d3,RAM_AUTO_VIB",
        "    bpl.w   .EavMax",
        "    move.w  #8,RAM_AUTO_VIB",
        "    bra.w   .EavApply",
        ".EavMax:",
        "    cmpi.w  #9,RAM_AUTO_VIB",
        "    blt.w   .EavApply",
        "    clr.w   RAM_AUTO_VIB",
        ".EavApply:",
        "    jsr     ApplyGlobalLFO",
        "    bra.w   .HsiRedraw",
        ".EditP1ABC:",
        "    eori.w  #1,RAM_P1_ABC_NOTES",
        "    bra.w   .HsiRedraw",
        ".EditGtrWarp:",
        "    add.w   d3,RAM_GTR_WARP",
        "    andi.w  #3,RAM_GTR_WARP",
        "    bra.w   .HsiRedraw",
        ".EditPnoWarp:",
        "    add.w   d3,RAM_PNO_WARP",
        "    andi.w  #3,RAM_PNO_WARP",
        "    bra.w   .HsiRedraw",
        ".EditExtInst:",
        "    moveq   #HAS_EXT_INST,d0",
        "    beq.w   .HsiRefreshPort",
        "    eori.w  #1,RAM_EXT_INST_ON",
        "    bne.w   .HsiRedraw",
        "    cmpi.w  #128,RAM_GTR_INST",
        "    blt.w   .EeiPno",
        "    clr.w   RAM_GTR_INST",
        ".EeiPno:",
        "    cmpi.w  #128,RAM_PNO_INST",
        "    blt.w   .EeiCur",
        "    move.w  #1,RAM_PNO_INST",
        ".EeiCur:",
        "    cmpi.w  #2,RAM_MODE",
        "    beq.w   .HsiFullRedraw",
        "    cmpi.w  #128,RAM_INST_IDX",
        "    blt.w   .HsiFullRedraw",
        "    clr.w   RAM_INST_IDX",
        "    bra.w   .HsiFullRedraw",
        ".EditNutStyle:",
        "    ; Cycle RAM_NUT_STYLE ($FF0140) across 0=NONE, 1=SIDES ONLY, 2=ACROSS ONLY, 3=SIDES+ACROSS",
        "    add.w   d3,RAM_NUT_STYLE",
        "    bpl.w   .EnsMax",
        "    move.w  #3,RAM_NUT_STYLE        ; Wrap below 0 -> 3 (SIDES+ACROSS)",
        "    bra.w   .EnsRedraw",
        ".EnsMax:",
        "    cmpi.w  #4,RAM_NUT_STYLE",
        "    blt.w   .EnsRedraw",
        "    clr.w   RAM_NUT_STYLE           ; Wrap above 3 -> 0 (NONE)",
        ".EnsRedraw:",
        "    jsr     DrawScreen              ; Redraw strip & overlay immediately so nut change is visible live",
        "    rts",
        ".HsiResetAll:",
        "    ; Row 15: RESET ALL restores factory defaults including EQUAL 12-TET & SIDES+ACROSS grey nut bar",
        "    clr.w   RAM_HARM_INT",
        "    move.w  #1,RAM_ROOT_HILITE",
        "    clr.w   RAM_PCM_DLY_MODE",
        "    clr.w   RAM_PCM_NOTE_PRIO",
        "    move.w  #1,RAM_PAL_TEMPO_FIX",
        "    clr.w   RAM_RING_CHIME",
        "    move.w  #2,RAM_LFO_SPEED",
        "    jsr     ApplyGlobalLFO",
        "    clr.w   RAM_ARP_DIR",
        "    clr.w   RAM_ARP_PING",
        "    clr.w   RAM_STEREO_MODE",
        "    clr.w   RAM_PAN_FLIP",
        "    clr.w   RAM_TEMPERAMENT",
        "    clr.w   RAM_TEMP_ROT",
        "    clr.w   RAM_VIS_STYLE",
        "    move.w  #3,RAM_NUT_STYLE      ; Restore default nut bar = 3 (SIDES+ACROSS)",
        "    clr.w   RAM_NUT_PRESET      ; Restore default nut color preset = 0 (GREY)",
        "    move.w  #$0AAA,RAM_NUT_COLOR  ; Restore default nut bar color = $0AAA grey",
        "    clr.w   RAM_P1_ABC_NOTES    ; Restore default P1 A/B/C = 0 (CONTROL)",
        "    clr.w   RAM_EXT_INST_ON     ; Restore default EXT INST = 0 (OFF)",
        "    clr.w   RAM_GTR_WARP        ; Restore default GTR WARP = 0 (OFF / NORMAL)",
        "    clr.w   RAM_PNO_WARP        ; Restore default PNO WARP = 0 (OFF / NORMAL)",
        "    clr.w   RAM_AUTO_VIB        ; Restore default AUTO VIBRATO = 0 (OFF / WHAMMY)",
        "    clr.w   RAM_VOICE_DETUNE    ; Restore default VOICE DETUNE = 0 (OFF)",
        "    clr.w   RAM_PAL_IDX         ; DrawScreen skips Palettes, so reload CRAM here",
        "    jsr     ApplyPalette",
        "    clr.w   RAM_SCALE_ORDER     ; Restore default SCALE ORDER = 0 (BURIED MID)",
        "    move.w  #$5A3C,RAM_RND_SEED ; Restore default LCG seed for RANDOM (60)",
        "    clr.w   RAM_MIDI_MODE       ; ADDED FOR MIDI (v292)",
        "    clr.w   RAM_MIDI_KEYS       ; ADDED FOR MIDI (v292)",
        "    clr.w   RAM_PORT2_MODE      ; ADDED FOR MIDI (v292)",
        "    clr.w   RAM_PORT2_MIDI      ; ADDED FOR MIDI (v292)",
        "    clr.w   RAM_MIDI_SUSTAIN    ; Reset CC 64 Sustain Hold to OFF ; [MIDI-v302]",
        "    clr.w   RAM_MIDI_HELD       ; Clear physical held-key mask     ; [MIDI-v302]",
        "    clr.w   RAM_MIDI_CHAN       ; Reset MIDI CHAN to 0 (ALL/OMNI)  ; [MIDI-v308]",
        "    move.w  #1,RAM_LATCH_CAP    ; Restore 1-CHORD LATCH cap = 1 (12s); [MIDI-v316]",
        "    move.w  #1,RAM_SUS_HUD_VIS  ; Restore SUS HUD mode = 1 (AUTO-MIDI); [UI-v320]",
        "    clr.w   RAM_MENU_PAGE       ; Reset to Page 1",
        "    ; WHY CLAMP >= 128 ON RESET: Turning EXT INST off hides INST 128..255 from A+L/R,",
        "    ; so active slot indices >= 128 must clamp back to default CC0 patches (0 / 1).",
        "    cmpi.w  #128,RAM_GTR_INST",
        "    blt.w   .RstExtPno",
        "    clr.w   RAM_GTR_INST",
        ".RstExtPno:",
        "    cmpi.w  #128,RAM_PNO_INST",
        "    blt.w   .RstExtCur",
        "    move.w  #1,RAM_PNO_INST",
        ".RstExtCur:",
        "    cmpi.w  #2,RAM_MODE",
        "    beq.w   .RstExtDone",
        "    cmpi.w  #128,RAM_INST_IDX",
        "    blt.w   .RstExtDone",
        "    clr.w   RAM_INST_IDX",
        ".RstExtDone:",
        "    jsr     RebuildRotatedFNum",
        "    move.w  #206,RAM_PCM_TUNE_K",
        "    tst.w   RAM_IS_PAL",
        "    beq.w   .HsiFullRedraw",
        "    move.w  #208,RAM_PCM_TUNE_K",
        "    bra.w   .HsiFullRedraw",
        ".EditHarm:",
        "    add.w   d3,RAM_HARM_INT",
        "    bpl.w   .EhMax",
        "    move.w  #4,RAM_HARM_INT",
        "    bra.w   .HsiRedraw",
        ".EhMax:",
        "    cmpi.w  #5,RAM_HARM_INT",
        "    blt.w   .HsiRedraw",
        "    clr.w   RAM_HARM_INT",
        "    bra.w   .HsiRedraw",
        ".EditRoot:",
        "    add.w   d3,RAM_ROOT_HILITE",
        "    bpl.w   .ErMax",
        "    move.w  #2,RAM_ROOT_HILITE",
        "    bra.w   .HsiFullRedraw",
        ".ErMax:",
        "    cmpi.w  #3,RAM_ROOT_HILITE",
        "    blt.w   .HsiFullRedraw",
        "    clr.w   RAM_ROOT_HILITE",
        "    bra.w   .HsiFullRedraw",
        ".EditPcmDly:",
        "    add.w   d3,RAM_PCM_DLY_MODE",
        "    bpl.w   .EpdMax",
        "    move.w  #2,RAM_PCM_DLY_MODE",
        "    bra.w   .HsiRedraw",
        ".EpdMax:",
        "    cmpi.w  #3,RAM_PCM_DLY_MODE",
        "    blt.w   .HsiRedraw",
        "    clr.w   RAM_PCM_DLY_MODE",
        "    bra.w   .HsiRedraw",
        ".EditPcmPrio:",
        "    add.w   d3,RAM_PCM_NOTE_PRIO",
        "    bpl.w   .EppMax",
        "    move.w  #3,RAM_PCM_NOTE_PRIO",
        "    bra.w   .HsiRedraw",
        ".EppMax:",
        "    cmpi.w  #4,RAM_PCM_NOTE_PRIO",
        "    blt.w   .HsiRedraw",
        "    clr.w   RAM_PCM_NOTE_PRIO",
        "    bra.w   .HsiRedraw",
        ".EditTuneK:",
        "    add.w   d3,RAM_PCM_TUNE_K",
        "    cmpi.w  #190,RAM_PCM_TUNE_K",
        "    bge.w   .EtkHi",
        "    move.w  #190,RAM_PCM_TUNE_K",
        ".EtkHi:",
        "    cmpi.w  #230,RAM_PCM_TUNE_K",
        "    ble.w   .EtkSync",
        "    move.w  #230,RAM_PCM_TUNE_K",
        ".EtkSync:",
        "    jsr     RefreshPCMPitch",
        "    bra.w   .HsiRedraw",
        ".EditPalFix:",
        "    eori.w  #1,RAM_PAL_TEMPO_FIX",
        "    bra.w   .HsiRedraw",
        ".EditRingChime:",
        "    add.w   d3,RAM_RING_CHIME",
        "    bpl.w   .ErcMax",
        "    move.w  #2,RAM_RING_CHIME",
        "    bra.w   .ErcPlay",
        ".ErcMax:",
        "    cmpi.w  #3,RAM_RING_CHIME",
        "    blt.w   .ErcPlay",
        "    clr.w   RAM_RING_CHIME",
        ".ErcPlay:",
        "    jsr     PlayRingChimeIfOn",
        "    bra.w   .HsiRedraw",
        ".EditLfoSpeed:",
        "    add.w   d3,RAM_LFO_SPEED",
        "    bpl.w   .ElsMax",
        "    move.w  #4,RAM_LFO_SPEED",
        "    bra.w   .ElsApply",
        ".ElsMax:",
        "    cmpi.w  #5,RAM_LFO_SPEED",
        "    blt.w   .ElsApply",
        "    clr.w   RAM_LFO_SPEED",
        ".ElsApply:",
        "    jsr     ApplyGlobalLFO",
        "    bra.w   .HsiRedraw",
        ".EditArpDir:",
        "    add.w   d3,RAM_ARP_DIR",
        "    bpl.w   .EadMax",
        "    move.w  #2,RAM_ARP_DIR",
        "    bra.w   .EadClr",
        ".EadMax:",
        "    cmpi.w  #3,RAM_ARP_DIR",
        "    blt.w   .EadClr",
        "    clr.w   RAM_ARP_DIR",
        ".EadClr:",
        "    clr.w   RAM_ARP_PING",
        "    bra.w   .HsiRedraw",
        ".EditStereoMode:                  ; Cycle STEREO PAN across 0..4 (NORM..PIANO 88(1-V))",
        "    add.w   d3,RAM_STEREO_MODE",
        "    bpl.w   .EsmMax",
        "    move.w  #4,RAM_STEREO_MODE    ; Wrap below 0 -> Mode 4 (PIANO 88(1-V))",
        "    bra.w   .HsiRedraw",
        ".EsmMax:",
        "    cmpi.w  #5,RAM_STEREO_MODE    ; 5 stereo modes total (0..4), wrap 5 -> 0",
        "    blt.w   .HsiRedraw",
        "    clr.w   RAM_STEREO_MODE",
        "    bra.w   .HsiRedraw",
        ".EditTemperament:",
        "    ; Toggle 0=EQUAL 12-TET <-> 1=RAMEAU 1726 (or custom .scl), rebuild RAM_ROT_FNUM & refresh",
        "    eori.w  #1,RAM_TEMPERAMENT",
        "    jsr     RebuildRotatedFNum  ; 32-bit jsr (crosses >32KB PCMWaveBank boundary)",
        "    jsr     UpdateLivePSGLayer",
        "    jsr     RefreshPCMPitch",
        "    jsr     DrawScreen",
        "    rts",
        ".EditTempRot:",
        "    eori.w  #1,RAM_TEMP_ROT",
        "    jsr     RebuildRotatedFNum  ; 32-bit jsr (crosses >32KB PCMWaveBank boundary)",
        "    jsr     UpdateLivePSGLayer",
        "    jsr     RefreshPCMPitch",
        "    bra.w   .HsiRedraw",
        ".EditMenuAAct:",
        "    eori.w  #1,RAM_MENU_A_ACT",
        "    bra.w   .HsiRedraw",
        ".EditVisStyle:",
        "    add.w   d3,RAM_VIS_STYLE",
        "    bpl.w   .EvsMax",
        "    move.w  #3,RAM_VIS_STYLE",
        "    bra.w   .EvsRedraw",
        ".EvsMax:",
        "    cmpi.w  #4,RAM_VIS_STYLE",
        "    blt.w   .EvsRedraw",
        "    clr.w   RAM_VIS_STYLE",
        ".EvsRedraw:",
        "    jsr     DrawScreen",
        "    rts",
        ".HsiFullRedraw:",
        "    jsr     DrawScreen",
        "    rts",
        ".HsiRedraw:",
        "    jsr     DrawSettingsOverlay",
        "    rts",
        ".HsiRefreshPort:",
        "    tst.w   RAM_PAD_NEW",
        "    bne.w   .HsiRedraw",
        "    tst.w   RAM_PAD1_6NEW",
        "    bne.w   .HsiRedraw",
        "    tst.w   RAM_PAD2_NEW",
        "    bne.w   .HsiRedraw",
        "    tst.w   RAM_PAD2_6NEW",
        "    bne.w   .HsiRedraw",
        "    rts",
        ".HsiClose:",
        "    clr.w   RAM_MENU_OPEN",
        "    jsr     ClearPlaneB",
        "    rts",
        "ClearPlaneB:",
        "    move.l  #$60000003,VDP_CTRL",
        "    move.w  #2047,d0",
        ".ClrPbLp:",
        "    move.w  #$0000,VDP_DATA",
        "    dbf     d0,.ClrPbLp",
        "    move.l  #$58000003,VDP_CTRL",
        "    move.l  #$00000000,VDP_DATA",
        "    move.l  #$00000000,VDP_DATA",
        "    bra.w   DrawBookSprites     ; Restore book sprites when Settings Overlay closes",
        "; CycleLiveSlotInMenu: Cycles [GTR] (0) -> [PNO] (1) -> [PCM] (2) while Settings Overlay is open.",
        "; Preserves per-slot instrument/wave & octave, silences held PCM, and redraws Plane A + Plane B.",
        "; ResetLiveVoicesOnSlotSwitch: Clears stale button/slide/poly state when switching [GTR]/[PNO]/[PCM]",
        "; so the very first note in [PCM] always triggers cleanly at RAM_PCM_OCT without stale pitch/locks.",
        "ResetLiveVoicesOnSlotSwitch:",
        "    move.w  #$FFFF,RAM_LIVE_BTN",
        "    move.w  #$FFFF,RAM_LEAD_PC",
        "    move.w  #$FFFF,RAM_PCM_LAST_BTN",
        "    clr.w   RAM_ACTIVE_MASK",
        "    clr.w   RAM_PCM_ACTIVE",
        "    move.l  #$FFFFFFFF,RAM_SLIDE_CUR",
        "    move.l  #$FFFFFFFF,RAM_SLIDE_CUR+4",
        "    move.w  #$FFFF,RAM_SLIDE_CUR+8",
        "    move.l  #$FFFFFFFF,RAM_SLIDE_TGT",
        "    move.l  #$FFFFFFFF,RAM_SLIDE_TGT+4",
        "    move.w  #$FFFF,RAM_SLIDE_TGT+8",
        "    move.l  #$FFFFFFFF,RAM_POLY_BTNS",
        "    move.w  #$FFFF,RAM_POLY_BTNS+4",
        "    move.l  #$FFFFFFFF,RAM_POLY_PCS",
        "    move.w  #$FFFF,RAM_POLY_PCS+4",
        "    move.b  #$28,d0",
        "    move.b  #$00,d1",
        "    jsr     YMWrite0",
        "    move.b  #$01,d1",
        "    jsr     YMWrite0",
        "    move.b  #$02,d1",
        "    jsr     YMWrite0",
        "    bra.w   SyncPCMToZ80",
        "CycleLiveSlotInMenu:",
        "    cmpi.w  #3,RAM_MODE             ; No-op if in [ALB] Jukebox mode",
        "    bge.w   .ClmDone",
        "    jsr     SyncModeSlots           ; Save current slot's INST/WAV & OCT before switching",
        "    jsr     ResetLiveVoicesOnSlotSwitch ; Clear stale live state & silence held PCM",
        "    clr.w   RAM_DP_T2",
        "    addq.w  #1,RAM_MODE",
        "    cmpi.w  #3,RAM_MODE",
        "    blt.w   .ClmLoad",
        "    clr.w   RAM_MODE                ; Wrap [PCM] -> [GTR] inside Settings Overlay",
        ".ClmLoad:",
        "    tst.w   RAM_MODE",
        "    bne.w   .ClmChkPno",
        "    move.w  RAM_GTR_INST,RAM_INST_IDX",
        "    move.w  RAM_GTR_OCT,RAM_LIVE_OCT",
        "    bra.w   .ClmRedraw",
        ".ClmChkPno:",
        "    cmpi.w  #1,RAM_MODE",
        "    bne.w   .ClmLoadPcm",
        "    move.w  RAM_PNO_INST,RAM_INST_IDX",
        "    move.w  RAM_PNO_OCT,RAM_LIVE_OCT",
        "    bra.w   .ClmRedraw",
        ".ClmLoadPcm:",
        "    move.w  RAM_PCM_WAV,RAM_INST_IDX",
        "    move.w  RAM_PCM_OCT,RAM_LIVE_OCT",
        ".ClmRedraw:",
        "    jsr     DrawScreen              ; Redraws Plane A ([GTR]/[PNO]/[PCM] badge & strip) + Plane B",
        ".ClmDone:",
        "    rts",
        "; PlayRingChimeIfOn: Stereo-panned FM Ring Chime on Bank 0 Ch 3 (1=SONIC B5->E6, 2=TAILS E6->B6)",
        "PlayRingChimeIfOn:",
        "    move.w  RAM_RING_CHIME,d0",
        "    beq.w   .RcoDone",
        "    move.b  #$28,d0",
        "    move.b  #$02,d1",
        "    jsr     YMWrite0",
        "    moveq   #10,d0",
        "    moveq   #2,d1",
        "    jsr     LoadFMPatch0",
        "    move.b  #$8E,d0",
        "    move.b  #$53,d1",
        "    jsr     YMWrite0",
        "    move.b  #$B6,d0",
        "    move.b  #$80,d1",
        "    jsr     YMWrite0",
        "    move.w  #71*16,d4",
        "    cmpi.w  #2,RAM_RING_CHIME",
        "    bne.w   .RcPitch1",
        "    move.w  #76*16,d4",
        ".RcPitch1:",
        "    moveq   #2,d5",
        "    clr.w   d7",
        "    jsr     WriteVoicePitch",
        "    move.b  #$28,d0",
        "    move.b  #$F2,d1",
        "    jsr     YMWrite0",
        "    moveq   #3,d6",
        ".RcWait:",
        "    jsr     WaitVBlankAndPumpDAC",
        "    dbf     d6,.RcWait",
        "    move.b  #$28,d0",
        "    move.b  #$02,d1",
        "    jsr     YMWrite0",
        "    move.b  #$B6,d0",
        "    move.b  #$40,d1",
        "    jsr     YMWrite0",
        "    move.w  #76*16,d4",
        "    cmpi.w  #2,RAM_RING_CHIME",
        "    bne.w   .RcPitch2",
        "    move.w  #83*16,d4",
        ".RcPitch2:",
        "    moveq   #2,d5",
        "    clr.w   d7",
        "    jsr     WriteVoicePitch",
        "    move.b  #$28,d0",
        "    move.b  #$F2,d1",
        "    jsr     YMWrite0",
        "    moveq   #25,d6",
        ".RcWait2:",
        "    jsr     WaitVBlankAndPumpDAC",
        "    dbf     d6,.RcWait2",
        "    move.b  #$28,d0",
        "    move.b  #$02,d1",
        "    jsr     YMWrite0",
        ".RcoDone:",
        "    rts",
        "ApplyGlobalLFO:",
        "    tst.w   RAM_AUTO_VIB",
        "    beq.w   .AglUseSpeed",
        "    move.b  #$22,d0",
        "    move.b  #$08,d1             ; Gentle 3.98 Hz LFO rate when AUTO VIBRATO is active",
        "    jsr     YMWrite0",
        "    rts",
        ".AglUseSpeed:",
        "    move.w  RAM_LFO_SPEED,d0",
        "    lea     LfoRegTable,a0",
        "    clr.w   d1",
        "    move.b  (a0,d0.w),d1",
        "    move.b  #$22,d0",
        "    jsr     YMWrite0",
        "    rts",
        "LfoRegTable: dc.b $00,$08,$0B,$0D,$0F,0",
        # WHY & HOW ApplyAutoVibB4 DIFFERS BETWEEN ENSEMBLE (1..4) AND UNIFORM (5..8):
        # - In Poly Mode, held notes allocate across YM2612 channels Ch0..Ch4.
        # - Ensemble modes (1=SUBTLE..4=EXTREME) give Ch0 (lead/first poly voice) full pitch
        #   vibrato + shimmer, while Ch1..Ch4 use pure AMS amplitude shimmer (FMS=0 in
        #   SUBTLE..DEEP) so chords stay dead-in-tune instead of warbling like UNI (5..8).
        "; ============================================================================",
        "; NEW SUBROUTINES ADDED IN v300 (EXISTING MODES 0..2 EXIT IMMEDIATELY VIA RTS)",
        ";   - ApplyPianoPan0 / ApplyPianoPan1 : Pitch-tracked stereo router (d0=semi, d5=ch)",
        ";   - ApplyPiano88Ch0 : 88-key graduated L->R crossfade across Ch0 (Left) + Ch1 (Right)",
        ";   - CalcPianoPanB4  : 3-zone L/C/R stereo builder for PIANO 5-V across all 5 voices",
        "; ============================================================================",
        "ApplyPianoPan0:                   ; Bank 0 (Ch1..Ch3) stereo router (d0=semi 0..127, d5=0..2)",
        "    cmpi.w  #3,RAM_STEREO_MODE  ; Mode 3 = PIANO 5-V (3-zone L/C/R across all 5 voices)",
        "    beq.w   .App0FiveV",
        "    cmpi.w  #4,RAM_STEREO_MODE  ; Mode 4 = PIANO 88(1-V) (88-key L->R across Ch0 + Ch1)",
        "    beq.w   .App0Check88",
        "    rts                         ; Modes 0..2: immediate return (100% v297 audio parity)",
        ".App0Check88:                     ; Guard: only pair Ch0+Ch1 when Ch1 is not needed by other layers",
        "    tst.w   RAM_PLAYING         ; In [ALB] jukebox playback -> use PIANO 5-V so no voice is stolen",
        "    bne.w   .App0FiveV",
        "    tst.w   RAM_MIDI_LAST       ; Check if external MIDI note is currently active",
        "    bmi.w   .App0ChkArt88       ; Joypad play: check articulation mode",
        "    tst.w   RAM_MIDI_MODE       ; In MIDI MODE = 5-V POLY -> use PIANO 5-V for 5-voice chords",
        "    bne.w   .App0FiveV",
        ".App0ChkArt88:",
        "    move.w  RAM_ARTIC_MODE,d1   ; Read active articulation mode (0..13)",
        "    beq.w   .App0PolyChk88      ; Mode 0 [POLY]: allow PIANO 88(1-V) when playing 1 note at a time",
        "    cmpi.w  #1,d1               ; Mode 1 [LEGA]: single-voice -> use full 88-key L->R!",
        "    beq.w   ApplyPiano88Ch0",
        "    cmpi.w  #13,d1              ; Mode 13 [ARP]: single-voice -> use full 88-key L->R!",
        "    beq.w   ApplyPiano88Ch0",
        "    bra.w   .App0FiveV          ; [HARM]/[DUAL]/[TRIPL] own Ch1 -> safe PIANO 5-V fallback",
        ".App0PolyChk88:",
        "    tst.w   RAM_POLY_BTNS+2     ; Is 2nd poly voice slot occupied?",
        "    bpl.w   .App0FiveV          ; Yes: keep multi-voice poly chords intact via PIANO 5-V",
        "    tst.w   RAM_POLY_BTNS+4     ; Is 3rd poly voice slot occupied?",
        "    bpl.w   .App0FiveV          ; Yes: keep multi-voice poly chords intact via PIANO 5-V",
        "    bra.w   ApplyPiano88Ch0     ; Single note in [POLY]: use full 88-key L->R!",
        ".App0FiveV:",
        "    move.w  d4,-(sp)            ; Save caller d4 across CalcPianoPanB4",
        "    move.w  d0,d4               ; Pass integer semitone in d4 to CalcPianoPanB4",
        "    move.w  d5,d2               ; Pass global channel index (0..2) in d2 to ApplyAutoVibB4",
        "    jsr     CalcPianoPanB4      ; Build $B4 L/C/R + LFO byte in d1",
        "    move.w  (sp)+,d4            ; Restore caller d4",
        "    move.b  #$B4,d0             ; Base YM2612 Bank 0 stereo/LFO register ($B4..$B6)",
        "    add.b   d5,d0               ; Offset by Bank 0 channel index (0..2)",
        "    jmp     YMWrite0            ; Write stereo/LFO byte to YM2612 Bank 0 and return",
        "ApplyPianoPan1:                   ; Bank 1 (Ch4..Ch5) PIANO 5-V / PIANO 88(1-V) fallback panner",
        "    cmpi.w  #3,RAM_STEREO_MODE  ; Active when STEREO PAN is Mode 3 or Mode 4",
        "    blt.w   .AppRet             ; Modes 0..2: immediate return (100% v297 audio parity)",
        "    move.w  d4,-(sp)            ; Save caller d4 across CalcPianoPanB4",
        "    move.w  d0,d4               ; Pass integer semitone in d4 to CalcPianoPanB4",
        "    move.w  d5,d2               ; Copy Bank 1 channel index (0..1)",
        "    addq.w  #3,d2               ; Convert to global channel index (3..4) for ApplyAutoVibB4",
        "    jsr     CalcPianoPanB4      ; Build $B4 L/C/R + LFO byte in d1",
        "    move.w  (sp)+,d4            ; Restore caller d4",
        "    move.b  #$B4,d0             ; Base YM2612 Bank 1 stereo/LFO register ($B4..$B5)",
        "    add.b   d5,d0               ; Offset by Bank 1 channel index (0..1)",
        "    jmp     YMWrite1            ; Write stereo/LFO byte to YM2612 Bank 1 and return",
        ".AppRet:",
        "    rts                         ; Clean return for Modes 0..2",
        "ApplyPiano88Ch0:                  ; 88-key L->R crossfade: Ch0 Hard Left ($80) + Ch1 Hard Right ($40)",
        "    tst.w   d5                  ; Run paired L/R update only when Ch0 (d5 == 0) is pitched",
        "    bne.w   .Ap88Done",
        "    movem.l d2-d7/a0-a1,-(sp)   ; Save all working registers so caller state stays 100% intact",
        "    move.w  d3,-(sp)            ; Save 11-bit F-Number ($A0) for Ch1 Right stereo partner",
        "    move.w  d2,-(sp)            ; Save Block << 3 ($A4) for Ch1 Right stereo partner",
        "    move.w  d0,d6               ; Copy note semitone (0..127) into d6",
        "    subi.w  #9,d6               ; Offset by A0 (semitone 9 -> piano key index 0)",
        "    bpl.w   .Ap88MinOK          ; >= A0: check upper C8 bound",
        "    clr.w   d6                  ; Below A0: clamp to 0 (pinned 100% Hard Left, never center)",
        ".Ap88MinOK:",
        "    cmpi.w  #87,d6              ; Compare against C8 (piano key index 87)",
        "    ble.w   .Ap88MaxOK          ; <= C8: index is within 0..87",
        "    moveq   #87,d6              ; Above C8: clamp to 87 (pinned 100% Hard Right, never center)",
        ".Ap88MaxOK:",
        "    move.w  d6,d4",
        "    lsr.w   #2,d4               ; d4 = Left carrier TL attenuation (0..21 dB steps as pitch rises)",
        "    moveq   #87,d7",
        "    sub.w   d6,d7",
        "    lsr.w   #2,d7               ; d7 = Right carrier TL attenuation (21..0 dB steps as pitch rises)",
        "    move.b  #$28,d0             ; Key-Off Ch1 ($01) before loading Right stereo partner patch",
        "    move.b  #$01,d1",
        "    jsr     YMWrite0",
        "    move.w  RAM_INST_IDX,d0     ; Load active FM patch onto Bank 0 Ch1 (Right speaker)",
        "    moveq   #1,d1",
        "    jsr     LoadFMPatch0",
        "    move.w  (sp)+,d2            ; Restore Block << 3",
        "    move.w  (sp)+,d3            ; Restore 11-bit F-Number",
        "    move.b  #$A5,d0             ; Write Block + F-Num MSB to Ch1 ($A5)",
        "    move.w  d3,d1",
        "    lsr.w   #8,d1",
        "    or.b    d2,d1",
        "    jsr     YMWrite0",
        "    move.b  #$A1,d0             ; Write F-Num LSB to Ch1 ($A1)",
        "    move.b  d3,d1",
        "    jsr     YMWrite0",
        "    move.w  RAM_INST_IDX,d0     ; Look up active patch $B4 LFO byte & Algorithm",
        "    mulu.w  #26,d0",
        "    lea     FMPatchBank,a1",
        "    adda.w  d0,a1",
        "    move.b  25(a1),d6           ; Patch $B4 Stereo/AMS/PMS byte",
        "    andi.b  #$3F,d6             ; Keep AMS/PMS LFO bits, clear L/R pan bits",
        "    move.b  #$B4,d0             ; Pan Ch0 Hard Left ($80)",
        "    move.b  d6,d1",
        "    ori.b   #$80,d1",
        "    clr.w   d2                  ; Ch0 Lead index for ApplyAutoVibB4",
        "    jsr     ApplyAutoVibB4",
        "    jsr     YMWrite0",
        "    move.b  #$B5,d0             ; Pan Ch1 Hard Right ($40)",
        "    move.b  d6,d1",
        "    ori.b   #$40,d1",
        "    moveq   #1,d2               ; Ch1 index for ApplyAutoVibB4",
        "    jsr     ApplyAutoVibB4",
        "    jsr     YMWrite0",
        "    move.b  24(a1),d0           ; Read Algorithm (0..7) from patch byte 24 ($B0)",
        "    andi.w  #$0007,d0",
        "    lea     AlgoCarrierMaskTbl,a0",
        "    move.b  (a0,d0.w),d6        ; Carrier operator bitmask (Op1=$01, Op2=$02, Op3=$04, Op4=$08)",
        "    moveq   #0,d5               ; Operator loop index 0..3",
        ".Ap88OpLp:",
        "    btst    d5,d6               ; Is operator d5 a carrier in this FM algorithm?",
        "    beq.w   .Ap88OpNx           ; Modulator: skip TL write so FM timbre stays 100% pure!",
        "    clr.w   d2",
        "    move.b  4(a1,d5.w),d2       ; Read base carrier Total Level (0..127) from patch bytes 4..7",
        "    andi.w  #$007F,d2",
        "    move.w  d2,d1",
        "    add.w   d4,d1               ; Attenuate Ch0 Left carrier by Left curve (d4)",
        "    cmpi.w  #127,d1             ; Clamp max attenuation at 127 (silence)",
        "    ble.w   .Ap88LOK",
        "    moveq   #127,d1",
        ".Ap88LOK:",
        "    move.b  #$40,d0             ; YM2612 Ch0 TL register ($40, $44, $48, $4C)",
        "    move.w  d5,d3",
        "    lsl.b   #2,d3",
        "    add.b   d3,d0",
        "    jsr     YMWrite0",
        "    move.w  d2,d1",
        "    add.w   d7,d1               ; Attenuate Ch1 Right carrier by Right curve (d7)",
        "    cmpi.w  #127,d1             ; Clamp max attenuation at 127 (silence)",
        "    ble.w   .Ap88ROK",
        "    moveq   #127,d1",
        ".Ap88ROK:",
        "    move.b  #$41,d0             ; YM2612 Ch1 TL register ($41, $45, $49, $4D)",
        "    add.b   d3,d0",
        "    jsr     YMWrite0",
        ".Ap88OpNx:",
        "    addq.w  #1,d5               ; Next operator (0..3)",
        "    cmpi.w  #4,d5",
        "    blt.w   .Ap88OpLp",
        "    move.b  #$28,d0             ; Key-On Ch1 ($F1) Right stereo partner in lockstep with Ch0",
        "    move.b  #$F1,d1",
        "    jsr     YMWrite0",
        "    movem.l (sp)+,d2-d7/a0-a1   ; Restore all caller registers (including d5 = 0)",
        ".Ap88Done:",
        "    rts",
        "AlgoCarrierMaskTbl:",
        "    dc.b $08,$08,$08,$08,$0A,$0E,$0E,$0F ; Carrier bitmasks for YM2612 Algorithms 0..7",
        "    even",
        "CalcPianoPanB4:                   ; Computes 3-zone $B4 byte in d1: <C3=$80, C3..B4=$C0, >=C5=$40",
        "    move.w  RAM_INST_IDX,d0     ; Load active FM instrument index (0..255)",
        "    mulu.w  #26,d0              ; Multiply by 26 bytes per FMPatchBank entry",
        "    lea     FMPatchBank,a0      ; Point a0 to start of FM instrument bank",
        "    adda.w  d0,a0               ; Advance a0 to active instrument record",
        "    move.b  25(a0),d1           ; Read patch byte 25 (default $B4 Stereo/AMS/PMS byte)",
        "    andi.b  #$3F,d1             ; Keep AMS/PMS LFO sensitivity bits, clear L/R pan bits",
        "    cmpi.w  #36,d4              ; Bass (< C3, semitone 36) -> Hard Left ($80)",
        "    bge.w   .CppHi",
        "    ori.b   #$80,d1",
        "    bra.w   ApplyAutoVibB4      ; Merge opt-in AUTO VIBRATO bits before returning",
        ".CppHi:",
        "    cmpi.w  #60,d4              ; Treble (>= C5, semitone 60) -> Hard Right ($40)",
        "    blt.w   .CppMid",
        "    ori.b   #$40,d1",
        "    bra.w   ApplyAutoVibB4",
        ".CppMid:",
        "    ori.b   #$C0,d1             ; Middle register (C3..B4, 36..59) -> Center ($C0)",
        "    bra.w   ApplyAutoVibB4",
        "ApplyAutoVibB4:",
        "    ; Preserves d0 ($B4+ch register address!) on ALL exit paths",
        "    move.w  d0,-(sp)",
        "    move.w  RAM_AUTO_VIB,d0",
        "    beq.w   .AvbDone            ; 0 = OFF (WHAMMY): preserve patch $B4 verbatim",
        "    cmpi.w  #9,d0",
        "    bge.w   .AvbDone",
        "    andi.b  #$C0,d1             ; Preserve Left/Right stereo panning bits ($80/$40/$C0)",
        "    cmpi.w  #5,d0               ; Modes 5..8 = Uniform across all channels",
        "    bge.w   .AvbUniform",
        "    tst.w   d2                  ; Modes 1..4 = Ensemble: Ch0 Lead gets full depth",
        "    beq.w   .AvbLead",
        "    cmpi.w  #4,d2               ; Ch4 Bass gets pitch-solid depth",
        "    beq.w   .AvbBass",
        "    lea     AutoVibChordTbl,a2  ; Ch1..3 Harmony/Chords get gentler chorus shimmer",
        "    or.b    (a2,d0.w),d1",
        "    bra.w   .AvbDone",
        ".AvbBass:",
        "    lea     AutoVibBassTbl,a2",
        "    or.b    (a2,d0.w),d1",
        "    bra.w   .AvbDone",
        ".AvbUniform:",
        "    subq.w  #4,d0               ; Map 5..8 -> 1..4 in AutoVibLeadTbl",
        ".AvbLead:",
        "    lea     AutoVibLeadTbl,a2",
        "    or.b    (a2,d0.w),d1",
        ".AvbDone:",
        "    move.w  (sp)+,d0",
        "    rts",
        "AutoVibLeadTbl:  dc.b $00,$02,$14,$26,$37 ; Ch0 & UNI: 1=SUBTLE, 2=LUSH, 3=DEEP, 4=EXTREME",
        "AutoVibChordTbl: dc.b $00,$10,$20,$30,$31 ; Ch1-3 Ensemble: pure AMS shimmer (FMS=0 on 1..3)",
        "AutoVibBassTbl:  dc.b $00,$00,$10,$20,$30 ; Ch4 Bass Ensemble: pitch-solid + warm AMS",
        "    even",
        # WHY & HOW ApplyVoiceDetune WORKS (9 MODES: STATIC 1..4 + RNG DRIFT 5..8):
        # - Input: d3.w = 11-bit YM2612 F-Number, d5.w = FM channel index (0..4).
        # - Modes 0..4: Static symmetrical spread from VoiceDetuneTbl (Ch0 stays 0).
        # - Mode 5 (SOFT DRIFT): Pure RNG VCO drift (-2..+2 F-Num; -1..+1 on Ch0).
        # - Mode 6 (WARM DRIFT): Pure RNG VCO drift (-4..+4 F-Num; -2..+2 on Ch0).
        # - Mode 7 (WILD DRIFT): Heavy warped-tape RNG drift (-8..+8 F-Num; -3..+3 on Ch0).
        # - Mode 8 (LUSH+DRIFT): Static LUSH chorus (row 2) + WARM DRIFT (-4..+4 F-Num),
        #   placed at index 8 so pressing Left from 0=OFF wraps right into LUSH+DRIFT.
        "ApplyVoiceDetune:",
        "    move.l  a0,-(sp)            ; Preserve caller address register a0",
        "    move.w  d0,-(sp)",
        "    move.w  d1,-(sp)",
        "    move.w  RAM_VOICE_DETUNE,d0",
        "    beq.w   .AvdExit            ; 0 = OFF: preserve exact pitch",
        "    cmpi.w  #9,d0",
        "    bge.w   .AvdExit",
        "    clr.w   d1                  ; d1 = accumulated signed F-Num delta",
        "    cmpi.w  #8,d0               ; Mode 8 = LUSH+DRIFT (use row 2 static + RNG)",
        "    beq.w   .AvdUseLush",
        "    cmpi.w  #5,d0               ; Modes 5..7 = pure RNG drift (skip static table)",
        "    bge.w   .AvdAddRng",
        "    bra.w   .AvdTblLookup",
        ".AvdUseLush:",
        "    moveq   #2,d0",
        ".AvdTblLookup:",
        "    mulu.w  #5,d0",
        "    add.w   d5,d0",
        "    lea     VoiceDetuneTbl,a0",
        "    move.b  (a0,d0.w),d1",
        "    ext.w   d1                  ; Signed static F-Num delta (-11..+11)",
        "    cmpi.w  #5,RAM_VOICE_DETUNE",
        "    blt.w   .AvdApplyDelta      ; Modes 1..4: static only",
        ".AvdAddRng:                      ; Modes 5..8: add stateless XOR-shift VCO drift",
        "    move.w  RAM_DRIFT_TICK,d0   ; Free-running drift frame counter ($FF0150)",
        "    lsr.w   #3,d0               ; Step every 8 frames (~133ms) for smooth VCO wander",
        "    eor.w   d3,d0               ; Mix with note F-Number",
        "    ror.w   #5,d0",
        "    add.w   d5,d0               ; Decorrelate across FM channels Ch0..Ch4",
        "    mulu.w  #25173,d0           ; LCG prime avalanche so consecutive hits vary",
        "    lsr.w   #8,d0",
        "    andi.w  #7,d0               ; 0..7 index into AnalogDriftRngTbl (-2..+2)",
        "    lea     AnalogDriftRngTbl,a0",
        "    move.b  (a0,d0.w),d0",
        "    ext.w   d0                  ; Base signed delta (-2..+2)",
        "    tst.w   d5                  ; Ch0 (Lead) gets tighter drift so melody stays true",
        "    bne.w   .AvdScaleCh14",
        "    cmpi.w  #5,RAM_VOICE_DETUNE ; Mode 5 (SOFT): Ch0 -> -1..+1 (asr #1)",
        "    bne.w   .AvdCh0NotSoft",
        "    asr.w   #1,d0",
        "    bra.w   .AvdAddRngDone",
        ".AvdCh0NotSoft:",
        "    cmpi.w  #7,RAM_VOICE_DETUNE ; Mode 7 (WILD): Ch0 -> -3..+3 (add half)",
        "    bne.w   .AvdAddRngDone      ; Modes 6 & 8: Ch0 -> -2..+2 as-is",
        "    move.w  d1,-(sp)",
        "    move.w  d0,d1",
        "    asr.w   #1,d1",
        "    add.w   d1,d0",
        "    move.w  (sp)+,d1",
        "    bra.w   .AvdAddRngDone",
        ".AvdScaleCh14:                  ; Ch1..Ch4: 5=x1 (-2..+2), 6&8=x2 (-4..+4), 7=x4 (-8..+8)",
        "    cmpi.w  #5,RAM_VOICE_DETUNE",
        "    beq.w   .AvdAddRngDone",
        "    asl.w   #1,d0               ; x2 -> -4..+4 (WARM DRIFT & LUSH+DRIFT)",
        "    cmpi.w  #7,RAM_VOICE_DETUNE",
        "    bne.w   .AvdAddRngDone",
        "    asl.w   #1,d0               ; x4 -> -8..+8 (WILD DRIFT)",
        ".AvdAddRngDone:",
        "    add.w   d0,d1",
        ".AvdApplyDelta:",
        "    tst.w   d1",
        "    beq.w   .AvdExit",
        "    add.w   d1,d3",
        "    cmpi.w  #$0001,d3",
        "    bge.w   .AvdHiOK",
        "    move.w  #$0001,d3",
        ".AvdHiOK:",
        "    cmpi.w  #$07FF,d3",
        "    ble.w   .AvdExit",
        "    move.w  #$07FF,d3",
        ".AvdExit:",
        "    move.w  (sp)+,d1",
        "    move.w  (sp)+,d0",
        "    move.l  (sp)+,a0",
        "    rts",
        "AnalogDriftRngTbl:",
        "    dc.b -2, -1,  0,  0,  0,  0,  1,  2",
        "VoiceDetuneTbl:",
        "    dc.b  0,  0,  0,  0,  0     ; 0 = OFF",
        "    dc.b  0,  1, -1,  2, -2     ; 1 = SUBTLE (+/-1, +/-2 F-Num)",
        "    dc.b  0,  2, -2,  4, -4     ; 2 = LUSH   (+/-2, +/-4 F-Num)",
        "    dc.b  0,  4, -4,  7, -7     ; 3 = WIDE   (+/-4, +/-7 F-Num)",
        "    dc.b  0,  6, -6, 11,-11     ; 4 = HONKY-TONK (+/-6, +/-11 F-Num)",
        "    even",
        # WHY & HOW StepScaleByOrder WORKS (v281):
        # - Why: Keeps ScaleTable 0..59 unchanged for Playbook/Album while burying Part 8 (48..59)
        #        between Parts 1-4 (0..28) and Parts 5-7 (29..47) in Mode 0 (BURIED MID).
        # - How: Mode 0 indexes BuriedNextTbl/BuriedPrevTbl; Modes 1 (limit=48) & 2 (limit=60)
        #        share one unified wrap check.
        # WHY & HOW Mode 3 (RANDOM 60) works in StepScaleByOrder (v282):
        # - Only executes when RAM_SCALE_ORDER == 3 and Left/Right is pressed (zero idle overhead).
        # - Advances 16-bit LCG RAM_RND_SEED ($FF0154), takes (seed >> 4) mod 59 + 1 as step delta,
        #   and adds modulo 60 so every press lands on a distinct scale (never repeats current).
        "StepScaleByOrder:",
        "    move.w  RAM_SCALE_IDX,d0",
        "    move.w  RAM_SCALE_ORDER,d1",
        "    beq.w   .SsoBuried",
        "    cmpi.w  #3,d1",
        "    beq.w   .SsoRandom",
        "    moveq   #48,d2              ; Mode 1 (CORE 48) upper bound",
        "    cmpi.w  #1,d1",
        "    beq.w   .SsoLinear",
        "    moveq   #SCALE_COUNT,d2     ; Mode 2 (BOOK END) upper bound (60)",
        ".SsoLinear:",
        "    cmp.w   d2,d0               ; Clamp >=limit back into range if switching to CORE 48",
        "    blt.w   .SsoStep",
        "    move.w  d2,d0",
        "    tst.w   d3",
        "    bmi.w   .SsoStep",
        "    clr.w   d0",
        "    bra.w   .SsoSave",
        ".SsoStep:",
        "    add.w   d3,d0",
        "    bpl.w   .SsoChkHi",
        "    move.w  d2,d0",
        "    subq.w  #1,d0",
        "    bra.w   .SsoSave",
        ".SsoChkHi:",
        "    cmp.w   d2,d0",
        "    blt.w   .SsoSave",
        "    clr.w   d0",
        "    bra.w   .SsoSave",
        ".SsoBuried:",
        "    lea     BuriedNextTbl,a0",
        "    tst.w   d3",
        "    bpl.w   .SsoLookup",
        "    lea     BuriedPrevTbl,a0",
        ".SsoLookup:",
        "    move.b  (a0,d0.w),d0",
        "    andi.w  #$00FF,d0",
        "    bra.w   .SsoSave",
        ".SsoRandom:                     ; Mode 3: RANDOM (60), guaranteed != current scale",
        "    move.w  RAM_RND_SEED,d1",
        "    mulu.w  #25173,d1",
        "    addi.w  #13849,d1",
        "    add.w   d0,d1",
        "    add.w   d3,d1",
        "    move.w  d1,RAM_RND_SEED",
        "    lsr.w   #4,d1",
        "    andi.l  #$00000FFF,d1",
        "    divu.w  #SCALE_COUNT-1,d1   ; Remainder in upper word = 0..58",
        "    swap    d1",
        "    addq.w  #1,d1               ; Non-zero step delta = 1..59",
        "    add.w   d1,d0",
        "    cmpi.w  #SCALE_COUNT,d0",
        "    blt.w   .SsoSave",
        "    subi.w  #SCALE_COUNT,d0",
        ".SsoSave:",
        "    move.w  d0,RAM_SCALE_IDX",
        "    rts",
        "BuriedNextTbl:",
        "    dc.b 1,2,3,4,5,6,7,8,9,10,11,12,13,14,15",
        "    dc.b 16,17,18,19,20,21,22,23,24,25,26,27,28,48,30",
        "    dc.b 31,32,33,34,35,36,37,38,39,40,41,42,43,44,45",
        "    dc.b 46,47,0,49,50,51,52,53,54,55,56,57,58,59,29",
        "BuriedPrevTbl:",
        "    dc.b 47,0,1,2,3,4,5,6,7,8,9,10,11,12,13",
        "    dc.b 14,15,16,17,18,19,20,21,22,23,24,25,26,27,59",
        "    dc.b 29,30,31,32,33,34,35,36,37,38,39,40,41,42,43",
        "    dc.b 44,45,46,28,48,49,50,51,52,53,54,55,56,57,58",
        "    even",
        # WHY & HOW JumpScaleUpDown7, StepPlaybookByOrder & RandomPlaybookOrScale WORK (v284):
        # - Why: Keeps PlaybookTable 0..79 unchanged in ROM while burying Part 8 transitions
        #        (TR 69..80) after TR 49 Pelog in Mode 0 (BURIED MID), restricting Mode 1
        #        (CORE 48) to the 64 original PB/TR entries, walking 0..79 in Mode 2 (BOOK END),
        #        and flipping a 50/50 coin in Mode 3 (RANDOM 60) between a random scale (0..59)
        #        and a random Mode chain (0..79, random stage) with zero idle per-frame overhead.
        # - How: JumpScaleUpDown7 steps up to 7 times via StepScaleByOrder and enters PlaybookTable
        #        at the top/bottom seam (0 <-> 67 in Modes 0/1, 0 <-> 79 in Mode 2).
        #        StepPlaybookByOrder walks PlaybookBuriedNextTbl/PrevTbl in Mode 0, skips Part 8
        #        indices (16..19 and 68..79) in Mode 1, steps 0..79 in Mode 2, and calls
        #        RandomPlaybookOrScale in Mode 3.
        "JumpScaleUpDown7:",
        "    ; Inputs: d3.w = -1 (Up) or +1 (Down)",
        "    cmpi.w  #3,RAM_SCALE_ORDER",
        "    beq.w   RandomPlaybookOrScale",
        "    move.w  #47,d4              ; Bottom seam scale index (48/60 Dom 7b9) for BURIED & CORE 48",
        "    cmpi.w  #2,RAM_SCALE_ORDER",
        "    bne.w   .JsudLoopInit",
        "    move.w  #SCALE_COUNT-1,d4   ; Bottom seam scale index (60/60 Chromatic) for BOOK (END)",
        ".JsudLoopInit:",
        "    moveq   #6,d5               ; Up to 7 steps (dbf 6..0)",
        ".JsudLp:",
        "    move.w  RAM_SCALE_IDX,d0",
        "    tst.w   d3",
        "    bmi.w   .JsudChkUpSeam",
        "    cmp.w   d4,d0               ; Down on bottom scale -> enter Playbook 01/80",
        "    beq.w   .JsudEnterPBDown",
        "    bra.w   .JsudDoStep",
        ".JsudChkUpSeam:",
        "    tst.w   d0                  ; Up on scale 01 -> enter Playbook bottom (TR 68 or TR 80)",
        "    beq.w   .JsudEnterPBUp",
        ".JsudDoStep:",
        "    movem.w d3-d5,-(sp)",
        "    jsr     StepScaleByOrder",
        "    movem.w (sp)+,d3-d5",
        "    dbf     d5,.JsudLp",
        "    rts",
        ".JsudEnterPBUp:",
        "    move.w  #67,RAM_PB_IDX      ; TR 68/80 DOMINANT 7B9 for BURIED (MID) & CORE 48",
        "    cmpi.w  #2,RAM_SCALE_ORDER",
        "    bne.w   .JsudArmPB",
        "    move.w  #PLAYBOOK_COUNT-1,RAM_PB_IDX ; TR 80/80 CHROMATIC for BOOK (END)",
        "    bra.w   .JsudArmPB",
        ".JsudEnterPBDown:",
        "    clr.w   RAM_PB_IDX          ; PB 01/80",
        ".JsudArmPB:",
        "    clr.w   RAM_PB_STAGE",
        "    move.w  RAM_KEY_ROOT,RAM_PB_BASE",
        "    jmp     ApplyPlaybookStage",
        "StepPlaybookByOrder:",
        "    ; Inputs: d3.w = -1 (Up) or +1 (Down) while inside PlaybookTable",
        "    move.w  RAM_SCALE_ORDER,d1",
        "    cmpi.w  #3,d1",
        "    beq.w   RandomPlaybookOrScale",
        "    move.w  RAM_PB_IDX,d0",
        "    tst.w   d1",
        "    beq.w   .SpboBuried         ; Mode 0: BURIED (MID) 80-entry ring",
        "    cmpi.w  #1,d1",
        "    beq.w   .SpboCore48         ; Mode 1: CORE 48 (0..15 and 20..67 only)",
        "    add.w   d3,d0               ; Mode 2: BOOK (END) linear 0..79",
        "    bpl.w   .SpboBookHi",
        "    move.w  #SCALE_COUNT-1,d2   ; Exit top -> Scale 60/60",
        "    bra.w   .SpboExitToScale",
        ".SpboBookHi:",
        "    cmpi.w  #PLAYBOOK_COUNT,d0",
        "    blt.w   .SpboSetIdx",
        "    clr.w   d2                  ; Exit bottom -> Scale 01/60",
        "    bra.w   .SpboExitToScale",
        ".SpboCore48:",
        "    tst.w   d3",
        "    bmi.w   .SpboC48Up",
        "    addq.w  #1,d0               ; Down in CORE 48: 0..15 -> 20..67 -> exit to Scale 01",
        "    cmpi.w  #16,d0",
        "    blt.w   .SpboSetIdx",
        "    cmpi.w  #20,d0",
        "    bge.w   .SpboC48DnHi",
        "    moveq   #20,d0              ; Skip Part 8 PB 17..20 (16..19)",
        "    bra.w   .SpboSetIdx",
        ".SpboC48DnHi:",
        "    cmpi.w  #68,d0",
        "    blt.w   .SpboSetIdx",
        "    clr.w   d2                  ; Exit bottom -> Scale 01/60",
        "    bra.w   .SpboExitToScale",
        ".SpboC48Up:",
        "    subq.w  #1,d0               ; Up in CORE 48: 67..20 -> 15..0 -> exit to Scale 48",
        "    bpl.w   .SpboC48UpGap",
        "    moveq   #47,d2              ; Exit top -> Scale 48/60 Dominant 7b9",
        "    bra.w   .SpboExitToScale",
        ".SpboC48UpGap:",
        "    cmpi.w  #16,d0",
        "    blt.w   .SpboSetIdx",
        "    cmpi.w  #20,d0",
        "    bge.w   .SpboSetIdx",
        "    moveq   #15,d0              ; Skip Part 8 PB 17..20 (16..19)",
        "    bra.w   .SpboSetIdx",
        ".SpboBuried:                    ; Mode 0: BURIED (MID) 80-entry ring (top=0, bottom=67)",
        "    tst.w   d3",
        "    bmi.w   .SpboBuriedUp",
        "    cmpi.w  #67,d0              ; Down at bottom seam (TR 68/80) -> exit to Scale 01",
        "    bne.w   .SpboBuriedStepDn",
        "    clr.w   d2",
        "    bra.w   .SpboExitToScale",
        ".SpboBuriedStepDn:",
        "    lea     PlaybookBuriedNextTbl,a0",
        "    move.b  (a0,d0.w),d0",
        "    andi.w  #$00FF,d0",
        "    bra.w   .SpboSetIdx",
        ".SpboBuriedUp:",
        "    tst.w   d0                  ; Up at top seam (PB 01/80) -> exit to Scale 48",
        "    bne.w   .SpboBuriedStepUp",
        "    moveq   #47,d2",
        "    bra.w   .SpboExitToScale",
        ".SpboBuriedStepUp:",
        "    lea     PlaybookBuriedPrevTbl,a0",
        "    move.b  (a0,d0.w),d0",
        "    andi.w  #$00FF,d0",
        ".SpboSetIdx:",
        "    move.w  d0,RAM_PB_IDX",
        "    clr.w   RAM_PB_STAGE",
        "    jmp     ApplyPlaybookStage",
        ".SpboExitToScale:",
        "    move.w  #$FFFF,RAM_PB_IDX",
        "    move.w  RAM_PB_BASE,RAM_KEY_ROOT",
        "    move.w  d2,RAM_SCALE_IDX",
        "    rts",
        "RandomPlaybookOrScale:",
        "    ; 50/50 coin flip via LCG RAM_RND_SEED ($FF0154) when SCALE ORDER == 3 (RANDOM 60)",
        "    move.w  RAM_RND_SEED,d1",
        "    mulu.w  #25173,d1",
        "    addi.w  #13849,d1",
        "    add.w   RAM_SCALE_IDX,d1",
        "    add.w   d3,d1",
        "    move.w  d1,RAM_RND_SEED",
        "    btst    #4,d1               ; 50% bit=0 -> Random Scale (0..59), 50% bit=1 -> Random Mode Chain",
        "    bne.w   .RposPickChain",
        "    tst.w   RAM_PB_IDX",
        "    bmi.w   .RposDoScale",
        "    move.w  #$FFFF,RAM_PB_IDX   ; Exit Mode chain back to Scale Mode",
        "    move.w  RAM_PB_BASE,RAM_KEY_ROOT",
        ".RposDoScale:",
        "    bra.w   StepScaleByOrder    ; Picks random scale 0..59 (!= current)",
        ".RposPickChain:",
        "    tst.w   RAM_PB_IDX",
        "    bpl.w   .RposKeepBase",
        "    move.w  RAM_KEY_ROOT,RAM_PB_BASE",
        ".RposKeepBase:",
        "    move.w  RAM_RND_SEED,d1",
        "    lsr.w   #3,d1",
        "    andi.l  #$00001FFF,d1",
        "    divu.w  #PLAYBOOK_COUNT-1,d1 ; Remainder = 0..78",
        "    swap    d1",
        "    addq.w  #1,d1               ; Non-zero step delta = 1..79 (never repeats current chain)",
        "    move.w  RAM_PB_IDX,d0",
        "    bpl.w   .RposAddChain",
        "    clr.w   d0",
        ".RposAddChain:",
        "    add.w   d1,d0",
        "    cmpi.w  #PLAYBOOK_COUNT,d0",
        "    blt.w   .RposSetChain",
        "    subi.w  #PLAYBOOK_COUNT,d0",
        ".RposSetChain:",
        "    move.w  d0,RAM_PB_IDX",
        "    mulu.w  #168,d0",
        "    lea     PlaybookTable,a0",
        "    adda.w  d0,a0",
        "    clr.w   d2",
        "    move.b  30(a0),d2           ; Stage count (3 or 4)",
        "    beq.w   .RposStgZero",
        "    move.w  RAM_RND_SEED,d1",
        "    lsr.w   #7,d1",
        "    andi.l  #$000001FF,d1",
        "    divu.w  d2,d1               ; Remainder = random stage 0..num_stages-1",
        "    swap    d1",
        "    move.w  d1,RAM_PB_STAGE",
        "    jmp     ApplyPlaybookStage",
        ".RposStgZero:",
        "    clr.w   RAM_PB_STAGE",
        "    jmp     ApplyPlaybookStage",
        "PlaybookBuriedNextTbl:",
        "    dc.b 1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16",
        "    dc.b 17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32",
        "    dc.b 33,34,35,36,37,38,39,40,41,42,43,44,45,46,47,48",
        "    dc.b 68,50,51,52,53,54,55,56,57,58,59,60,61,62,63,64",
        "    dc.b 65,66,67,0,69,70,71,72,73,74,75,76,77,78,79,49",
        "PlaybookBuriedPrevTbl:",
        "    dc.b 67,0,1,2,3,4,5,6,7,8,9,10,11,12,13,14",
        "    dc.b 15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30",
        "    dc.b 31,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46",
        "    dc.b 47,79,49,50,51,52,53,54,55,56,57,58,59,60,61,62",
        "    dc.b 63,64,65,66,48,68,69,70,71,72,73,74,75,76,77,78",
        "    even",
        "AdvanceArpIndex:",
        "    cmpi.w  #1,d5",
        "    ble.w   .AaiZero",
        "    move.w  RAM_ARP_DIR,d2",
        "    beq.w   .AaiUp",
        "    cmpi.w  #1,d2",
        "    beq.w   .AaiDown",
        "    tst.w   RAM_ARP_PING",
        "    bne.w   .AaiPendDn",
        "    addq.w  #1,d0",
        "    cmp.w   d5,d0",
        "    blt.w   .AaiSave",
        "    move.w  #1,RAM_ARP_PING",
        "    move.w  d5,d0",
        "    subq.w  #2,d0",
        "    bpl.w   .AaiSave",
        "    bra.w   .AaiZero",
        ".AaiPendDn:",
        "    subq.w  #1,d0",
        "    bgt.w   .AaiSave",
        "    clr.w   RAM_ARP_PING",
        "    bra.w   .AaiZero",
        ".AaiDown:",
        "    subq.w  #1,d0",
        "    bpl.w   .AaiSave",
        "    move.w  d5,d0",
        "    subq.w  #1,d0",
        "    bra.w   .AaiSave",
        ".AaiUp:",
        "    addq.w  #1,d0",
        "    cmp.w   d5,d0",
        "    blt.w   .AaiSave",
        ".AaiZero:",
        "    clr.w   d0",
        ".AaiSave:",
        "    move.w  d0,RAM_ARP_IDX",
        "    rts",
        "; DrawBookSprites: 12 pixel-exact 24x24 Torus wedges + 16 live-lit 8x24 Strip cells in CRAM Pal 0.",
        "DrawBookSprites:",
        "    cmpi.w  #3,RAM_VIS_STYLE",
        "    bne.w   .DbsDraw",
        "    jsr     ClearPlaneBXL",
        "    move.l  #$58000003,VDP_CTRL",
        "    move.l  #$00000000,VDP_DATA",
        "    move.l  #$00000000,VDP_DATA",
        "    rts",
        ".DbsDraw:",
        "    move.l  #$58000003,VDP_CTRL",
        "    move.w  RAM_SCALE_IDX,d0",
        "    lsl.w   #6,d0",
        "    lea     ScaleTable,a0",
        "    move.w  (a0,d0.w),d4",
        "    moveq   #1,d7",
        "    moveq   #0,d6",
        "    tst.w   RAM_VIS_STYLE",
        "    bne.w   .DbsNotXL",
        "    jsr     DrawPlaneBXL            ; Render 128x128px unbroken torus on Plane B (0 torus sprites!)",
        "    move.l  #$58000003,VDP_CTRL   ; Restore SAT VRAM write pointer for the 8 strip sprites",
        "    bra.w   .DbsStripStart",
        ".DbsNotXL:",
        "    jsr     ClearPlaneBXL           ; Clear Plane B torus area when switching to Medium/Small",
        "    move.l  #$58000003,VDP_CTRL",
        ".DbsMedOrSmW:",
        "    lea     BookMedWedgeXY,a1",
        "    cmpi.w  #1,RAM_VIS_STYLE",
        "    beq.w   .DbsWLp",
        "    lea     BookWedgeXY,a1",
        ".DbsWLp:",
        "    move.w  (a1)+,d5",
        "    move.w  (a1)+,VDP_DATA",
        "    move.w  #$0F00,d0",
        "    cmpi.w  #1,RAM_VIS_STYLE",
        "    beq.w   .DbsWSzOK",
        "    move.w  #$0A00,d0",
        ".DbsWSzOK:",
        "    or.w    d7,d0",
        "    move.w  d0,VDP_DATA",
        "    jsr     CalcBookWedgeState",
        "    cmpi.w  #1,RAM_VIS_STYLE",
        "    bne.w   .DbsWSmallTile",
        "    lea     BookMedWedgeBaseTile,a0",
        "    move.w  d6,d0",
        "    add.w   d0,d0",
        "    move.w  (a0,d0.w),d0",
        "    lsl.w   #4,d3",
        "    add.w   d3,d0",
        "    bra.w   .DbsWOut",
        ".DbsWSmallTile:",
        "    move.w  d6,d0",
        "    mulu.w  #27,d0",
        "    mulu.w  #9,d3",
        "    add.w   d3,d0",
        "    cmpi.w  #315,d0",
        "    bne.w   .DbsWBaseOK",
        "    move.w  #$0001,d0",
        "    bra.w   .DbsWOut",
        ".DbsWBaseOK:",
        "    addi.w  #$00C0,d0",
        ".DbsWOut:",
        "    move.w  d0,VDP_DATA",
        "    move.w  d5,VDP_DATA",
        "    addq.w  #1,d7",
        "    addq.w  #1,d6",
        "    cmpi.w  #12,d6",
        "    blt.w   .DbsWLp",
        ".DbsStripStart:",
        "    move.w  RAM_SCALE_IDX,d0",
        "    lsl.w   #6,d0",
        "    lea     ScaleTable,a0",
        "    move.w  (a0,d0.w),d4",
        "    move.w  RAM_KEY_ROOT,d0",
        "    lea     RootShifts,a4",
        "    clr.w   d5",
        "    move.b  (a4,d0.w),d5",
        "    move.w  #272,a2",
        "    moveq   #0,d6",
        "    cmpi.w  #2,RAM_VIS_STYLE",
        "    beq.w   .DbsSLp",
        "    cmpi.w  #1,RAM_VIS_STYLE",
        "    beq.w   .DbsMedLp",
        "    cmpi.w  #1,RAM_MODE",
        "    beq.w   .DbsLgLp",
        "    cmpi.w  #3,RAM_MODE",
        "    beq.w   .DbsLgLp",
        "    cmpi.w  #2,RAM_NUT_STYLE",
        "    blt.w   .DbsLgLp",
        "    jsr     .EmitLgNut",
        ".DbsLgLp:",
        "    move.w  #208,VDP_DATA           ; Vertically centered with BOOK LARGE torus (screen Y=80..112, mid=96)",
        "    move.w  #$0700,d0",
        "    cmpi.w  #15,d6",
        "    bne.w   .DbsLgLnk",
        "    cmpi.w  #1,RAM_MODE",
        "    beq.w   .DbsLgNoNL",
        "    cmpi.w  #3,RAM_MODE",
        "    beq.w   .DbsLgNoNL",
        "    cmpi.w  #1,RAM_NUT_STYLE",
        "    bne.w   .DbsLgNoNL",
        ".DbsLgLnk:",
        "    or.w    d7,d0",
        ".DbsLgNoNL:",
        "    move.w  d0,VDP_DATA",
        "    jsr     .CalcStripCellVar",
        "    lsl.w   #3,d3",
        "    addi.w  #$0200,d3",
        "    move.w  d3,VDP_DATA",
        "    move.w  a2,VDP_DATA",
        "    adda.w  #10,a2",
        "    addq.w  #1,d7",
        "    addq.w  #1,d6",
        "    cmpi.w  #16,d6",
        "    blt.w   .DbsLgLp",
        "    cmpi.w  #1,RAM_MODE",
        "    beq.w   .DbsLgRet",
        "    cmpi.w  #3,RAM_MODE",
        "    beq.w   .DbsLgRet",
        "    cmpi.w  #1,RAM_NUT_STYLE",
        "    bne.w   .DbsLgRet",
        "    jsr     .EmitLgNut",
        ".DbsLgRet:",
        "    rts",
        ".EmitLgNut:",
        "    move.w  #204,VDP_DATA           ; Top 32px of nut bar (4px overhang above strip Y=208 -> Y=204)",
        "    move.w  #$0300,d0",
        "    or.w    d7,d0",
        "    move.w  d0,VDP_DATA",
        "    addq.w  #1,d7",
        "    move.w  #$04C5,d0",
        "    cmpi.w  #2,RAM_NUT_STYLE",
        "    bne.w   .ElnT1",
        "    move.w  #$04CA,d0",
        ".ElnT1:",
        "    move.w  d0,VDP_DATA",
        "    move.w  #281,VDP_DATA",
        "    move.w  #236,VDP_DATA           ; Bottom 8px of nut bar (204 + 32 = 236 -> 4px overhang below Y=240)",
        "    clr.w   d0",
        "    cmpi.w  #1,RAM_NUT_STYLE",
        "    beq.w   .ElnLnk2",
        "    or.w    d7,d0",
        ".ElnLnk2:",
        "    move.w  d0,VDP_DATA",
        "    addq.w  #1,d7",
        "    move.w  #$04C9,d0",
        "    cmpi.w  #2,RAM_NUT_STYLE",
        "    bne.w   .ElnT2",
        "    move.w  #$04CE,d0",
        ".ElnT2:",
        "    move.w  d0,VDP_DATA",
        "    move.w  #281,VDP_DATA",
        "    rts",
        ".DbsMedLp:",
        "    move.w  #196,VDP_DATA",
        "    move.w  #$0700,d0               ; 16x32 (2x4) single-cell sprite ($0700) -> 0 pair approximations!",
        "    cmpi.w  #15,d6",
        "    beq.w   .DbsMedLast",
        "    or.w    d7,d0",
        ".DbsMedLast:",
        "    move.w  d0,VDP_DATA",
        "    jsr     .CalcStripCellVar       ; d3 = exact cell variant 0..5",
        "    lsl.w   #3,d3                   ; 8 tiles per variant",
        "    cmpi.w  #12,d6                  ; Frets 12..15 in [GTR]/[PCM] -> full 32px BOOK LARGE height ($0200..$022F)!",
        "    blt.w   .DbsMedFirstOct",
        "    cmpi.w  #1,RAM_MODE",
        "    beq.w   .DbsMed28",
        "    cmpi.w  #3,RAM_MODE",
        "    beq.w   .DbsMed28",
        "    addi.w  #$0200,d3",
        "    bra.w   .DbsMedWrTile",
        ".DbsMedFirstOct:",
        "    tst.w   d6                      ; Fret 0 -> apply RAM_NUT_STYLE in [GTR]/[PCM]",
        "    bne.w   .DbsMed28",
        "    cmpi.w  #1,RAM_MODE",
        "    beq.w   .DbsMed28",
        "    cmpi.w  #3,RAM_MODE",
        "    beq.w   .DbsMed28",
        "    move.w  RAM_NUT_STYLE,d0",
        "    beq.w   .DbsMed28",
        "    cmpi.w  #4,d0",
        "    bge.w   .DbsMed28",
        "    subq.w  #1,d0                   ; 0=SIDES ($0495), 1=ACROSS ($049D), 2=SIDES+ACROSS ($04A5/$04AD)",
        "    cmpi.w  #2,d0",
        "    bne.w   .DbsMedNutCalc",
        "    cmpi.w  #8,d3                   ; d3 == 8 means Variant 1 (purple, ROOT COLOR=OFF)",
        "    bne.w   .DbsMedNutCalc",
        "    moveq   #3,d0                   ; Variant 9 ($04AD) = SIDES+ACROSS on purple Fret 0",
        ".DbsMedNutCalc:",
        "    lsl.w   #3,d0",
        "    addi.w  #$0495,d0",
        "    move.w  d0,d3",
        "    bra.w   .DbsMedWrTile",
        ".DbsMed28:",
        "    addi.w  #$0465,d3               ; Sleek 28px single-cell tiles ($0465..$0494)",
        ".DbsMedWrTile:",
        "    move.w  d3,VDP_DATA",
        "    move.w  a2,VDP_DATA",
        "    adda.w  #10,a2                  ; 10px cell pitch -> 16 * 10 = 160px (X=272..432)",
        "    addq.w  #1,d7",
        "    addq.w  #1,d6",
        "    cmpi.w  #16,d6",
        "    blt.w   .DbsMedLp",
        "    rts",
        ".DbsSLp:",
        "    cmpi.w  #1,RAM_MODE",
        "    beq.w   .DbsSCell",
        "    cmpi.w  #3,RAM_MODE",
        "    beq.w   .DbsSCell",
        "    tst.w   d6",
        "    bne.w   .DbsSCell",
        "    cmpi.w  #2,RAM_NUT_STYLE",
        "    blt.w   .DbsSCell",
        "    jsr     .EmitSmNut",
        ".DbsSCell:",
        "    move.w  #200,VDP_DATA",
        "    move.w  #$0200,d0",
        "    cmpi.w  #15,d6",
        "    bne.w   .DbsSLnk",
        "    cmpi.w  #1,RAM_MODE",
        "    beq.w   .DbsSNoNL",
        "    cmpi.w  #3,RAM_MODE",
        "    beq.w   .DbsSNoNL",
        "    cmpi.w  #1,RAM_NUT_STYLE",
        "    bne.w   .DbsSNoNL",
        ".DbsSLnk:",
        "    or.w    d7,d0",
        ".DbsSNoNL:",
        "    move.w  d0,VDP_DATA",
        "    jsr     .CalcStripCellVar",
        "    mulu.w  #3,d3",
        "    addi.w  #$000A,d3",
        "    move.w  d3,VDP_DATA",
        "    move.w  a2,VDP_DATA",
        "    addq.l  #8,a2",
        "    addq.w  #1,d7",
        "    addq.w  #1,d6",
        "    cmpi.w  #16,d6",
        "    blt.w   .DbsSLp",
        "    cmpi.w  #1,RAM_MODE",
        "    beq.w   .DbsSRet",
        "    cmpi.w  #3,RAM_MODE",
        "    beq.w   .DbsSRet",
        "    cmpi.w  #1,RAM_NUT_STYLE",
        "    bne.w   .DbsSRet",
        "    jsr     .EmitSmNut",
        ".DbsSRet:",
        "    rts",
        ".EmitSmNut:",
        "    move.w  #196,VDP_DATA",
        "    move.w  #$0300,d0",
        "    cmpi.w  #1,RAM_NUT_STYLE",
        "    beq.w   .EsmLnkOK",
        "    or.w    d7,d0",
        ".EsmLnkOK:",
        "    move.w  d0,VDP_DATA",
        "    addq.w  #1,d7",
        "    move.w  #$04C5,d0",
        "    cmpi.w  #2,RAM_NUT_STYLE",
        "    bne.w   .EsmT",
        "    move.w  #$05FC,d0",
        ".EsmT:",
        "    move.w  d0,VDP_DATA",
        "    move.w  #279,VDP_DATA",
        "    rts",
        ".CalcStripCellVar:                  ; Returns d3 = 0..2 ([GTR]/[PCM]) or 3..5 ([PNO] black-key)",
        "    move.w  d6,d2",
        "    cmpi.w  #12,d2",
        "    blt.w   .CscMod",
        "    subi.w  #12,d2",
        ".CscMod:",
        "    clr.w   d3",
        "    btst    d2,d4",
        "    beq.w   .CscPno",
        "    moveq   #1,d3",
        "    tst.w   d6",
        "    bne.w   .CscLive",
        "    cmpi.w  #2,RAM_ROOT_HILITE",
        "    bge.w   .CscLive",
        "    moveq   #2,d3",
        ".CscLive:",
        "    cmpi.w  #3,RAM_MODE",
        "    beq.w   .CscLead",
        "    move.w  RAM_ACTIVE_MASK,d1",
        "    btst    d2,d1",
        "    beq.w   .CscLead",
        "    moveq   #2,d3",
        ".CscLead:",
        "    cmp.w   RAM_LEAD_PC,d2",
        "    bne.w   .CscPno",
        "    moveq   #2,d3",
        ".CscPno:",
        "    cmpi.w  #1,RAM_MODE",
        "    bne.w   .CscDone",
        "    move.w  d2,d1",
        "    add.w   d5,d1",
        "    cmpi.w  #12,d1",
        "    blt.w   .CscAbs",
        "    subi.w  #12,d1",
        ".CscAbs:",
        "    lea     BlackKeyMask,a5",
        "    tst.b   (a5,d1.w)",
        "    beq.w   .CscDone",
        "    addq.w  #3,d3",
        ".CscDone:",
        "    rts",
        "CalcBookWedgeState:",
        "    clr.w   d3",
        "    btst    d6,d4",
        "    beq.w   .CwsRet",
        "    moveq   #1,d3",
        "    tst.w   d6",
        "    bne.w   .CwsLive",
        "    tst.w   RAM_ROOT_HILITE",
        "    bne.w   .CwsLive",
        "    moveq   #2,d3",
        ".CwsLive:",
        "    cmpi.w  #3,RAM_MODE",
        "    beq.w   .CwsLead",
        "    move.w  RAM_ACTIVE_MASK,d1",
        "    btst    d6,d1",
        "    beq.w   .CwsLead",
        "    moveq   #2,d3",
        ".CwsLead:",
        "    cmp.w   RAM_LEAD_PC,d6",
        "    bne.w   .CwsRet",
        "    moveq   #2,d3",
        ".CwsRet:",
        "    rts",
        "ClearPlaneBXL:",
        "    tst.w   RAM_MENU_OPEN",
        "    bne.w   .CpbxRet",
        "    moveq   #15,d5",
        "    move.w  #(4*64+1)*2,d2",
        ".CpbxRow:",
        "    move.w  d2,d1",
        "    jsr     SetPlaneB",
        "    moveq   #15,d3",
        ".CpbxCol:",
        "    move.w  #$0000,VDP_DATA",
        "    dbf     d3,.CpbxCol",
        "    addi.w  #128,d2",
        "    dbf     d5,.CpbxRow",
        ".CpbxRet:",
        "    rts",
        "DrawPlaneBXL:",
        "    tst.w   RAM_MENU_OPEN",
        "    bne.w   .DpbxRet",
        "    lea     RAM_NOTE_BUF+20,a3",
        "    moveq   #0,d6",
        ".DpbxStLp:",
        "    jsr     CalcBookWedgeState",
        "    move.b  d3,(a3,d6.w)",
        "    addq.w  #1,d6",
        "    cmpi.w  #12,d6",
        "    blt.w   .DpbxStLp",
        "    lea     BookPlaneBXLMap,a2",
        "    lea     BookPlaneBXLLUT,a4",
        "    move.w  #(4*64+1)*2,d2          ; Row 4, Col 1 -> uses Row 4 gap cleanly (X=8..136, Y=32..160)",
        "    moveq   #15,d5",
        ".DpbxRow:",
        "    move.w  d2,d1",
        "    jsr     SetPlaneB",
        "    moveq   #15,d3",
        ".DpbxCol:",
        "    clr.w   d0",
        "    move.b  (a2)+,d0                ; s1",
        "    clr.w   d1",
        "    move.b  (a2)+,d1                ; s2",
        "    move.w  (a2)+,d4                ; lut_off + 2 (0 = empty)",
        "    beq.w   .DpbxWr",
        "    subq.w  #2,d4",
        "    clr.w   d6",
        "    move.b  (a3,d0.w),d6",
        "    mulu.w  #3,d6",
        "    clr.w   d0",
        "    move.b  (a3,d1.w),d0",
        "    add.w   d0,d6",
        "    add.w   d6,d6",
        "    add.w   d6,d4",
        "    move.w  (a4,d4.w),d4",
        ".DpbxWr:",
        "    move.w  d4,VDP_DATA",
        "    dbf     d3,.DpbxCol",
        "    addi.w  #128,d2",
        "    dbf     d5,.DpbxRow",
        ".DpbxRet:",
        "    rts",
        "SetPlaneB:",
        "    andi.l  #$0000FFFF,d1",
        "    ori.w   #$6000,d1",
        "    swap    d1",
        "    ori.l   #$00000003,d1",
        "    move.l  d1,VDP_CTRL",
        "    rts",
        "PrintMenuStr:",
        "    cmpi.w  #$8000,d3               ; Disabled Row 16 sentinel -> dimmed grey tiles ($05F0..$05FD) + Pal 3",
        "    beq.w   .PrintMenuDim",
        "    clr.w   d0",
        "    move.b  (a0)+,d0",
        "    addi.w  #$0050,d0",
        "    or.w    d3,d0",
        "    move.w  d0,VDP_DATA",
        "    dbf     d1,PrintMenuStr",
        "    rts",
        ".PrintMenuDim:",
        "    clr.w   d0",
        "    move.b  (a0)+,d0",
        "    subi.w  #$20,d0",
        "    lea     AsciiToDimTile,a1",
        "    move.b  (a1,d0.w),d0",
        "    addi.w  #$E5F0,d0               ; Pal 3 ($E000) + dimmed tile base ($05F0)",
        "    move.w  d0,VDP_DATA",
        "    dbf     d1,.PrintMenuDim",
        "    rts",
        "; 14 Font1BPP indices (ASCII - $20) for ' ','(',')','/','0',':','A','C','E','I','N','S','T','X':",
        "DimmedGlyphIdx: dc.b 0,8,9,15,16,26,33,35,37,41,46,51,52,56",
        "AsciiToDimTile:",
        "    dc.b 0,0,0,0,0,0,0,0,1,2,0,0,0,0,0,3",
        "    dc.b 4,0,0,0,0,0,0,0,0,0,5,0,0,0,0,0",
        "    dc.b 0,6,0,7,0,8,0,0,0,9,0,0,0,0,10,0",
        "    dc.b 0,0,0,11,12,0,0,0,13,0,0,0,0,0,0,0",
        "PrintHexByteB:",
        "    move.w  d2,d0",
        "    lsr.w   #4,d0",
        "    jsr     .NibB",
        "    move.w  d2,d0",
        ".NibB:",
        "    andi.w  #$000F,d0",
        "    cmpi.w  #10,d0",
        "    blt.w   .DigB",
        "    addi.w  #'A'-10,d0",
        "    bra.w   .OutB",
        ".DigB:",
        "    addi.w  #'0',d0",
        ".OutB:",
        "    addi.w  #$0050,d0",
        "    ori.w   #$A000,d0",
        "    move.w  d0,VDP_DATA",
        "    rts",
        "GetMenuPageTable:",
        "    move.w  RAM_MENU_PAGE,d0",
        "    cmpi.w  #1,d0",
        "    beq.w   .GmpP2",
        "    cmpi.w  #2,d0",
        "    beq.w   .GmpP3",
        "    lea     MenuPage1IDs,a2",
        "    moveq   #24,d4                  ; Page 1: IDs 0..21 + RESET ALL (26) + EXIT MENU (27)",
        "    rts",
        ".GmpP2:",
        "    lea     MenuPage2IDs,a2",
        "    moveq   #8,d4                   ; Page 2: IDs 22..25, 28..29 + RESET ALL (26) + EXIT MENU (27)",
        "    rts",
        ".GmpP3:",
        "    lea     MenuPage3IDs,a2",
        "    moveq   #3,d4                   ; Page 3: ID 30 (NUT COLOR) + RESET ALL (26) + EXIT MENU (27)",
        "    rts",
        "MenuPage1IDs:",
        "    dc.b 0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,26,27",
        "MenuPage2IDs:",
        "    dc.b 22,23,24,25,28,29,26,27",
        "MenuPage3IDs:",
        "    dc.b 30,26,27",
        "    even",
        "DrawSettingsOverlay:",
        "    tst.w   RAM_MENU_OPEN",
        "    beq.w   ClearPlaneB",
        "    move.l  #$58000003,VDP_CTRL",
        "    move.w  #128+4,VDP_DATA         ; Sonic emblem flanking Row 1 tab bar",
        "    move.w  #$0501,VDP_DATA",
        "    move.w  #$E0B0,VDP_DATA",
        "    move.w  #128+40,VDP_DATA",
        "    move.w  #128+4,VDP_DATA         ; Tails emblem flanking Row 1 tab bar",
        "    move.w  #$0500,VDP_DATA",
        "    move.w  #$E0B4,VDP_DATA",
        "    move.w  #128+264,VDP_DATA",
        "    move.w  #(0*64+4)*2,d1        ; Row 0: Top border (Cols 4..35, 32 tiles)",
        "    jsr     SetPlaneB",
        "    move.w  #$A06D,VDP_DATA",
        "    moveq   #29,d0",
        ".TopRule:",
        "    move.w  #$A069,VDP_DATA",
        "    dbf     d0,.TopRule",
        "    move.w  #$A06E,VDP_DATA",
        "    move.w  #(1*64+4)*2,d1        ; Row 1: PAGE 1   PAGE 2   PAGE 3 (active page white, no cursor)",
        "    jsr     SetPlaneB",
        "    move.w  #$A06B,VDP_DATA",
        "    move.w  #$A070,VDP_DATA",
        "    move.w  #$A070,VDP_DATA",
        "    move.w  #$A000,d3",
        "    tst.w   RAM_MENU_PAGE",
        "    bne.w   .Tab1AttrOK",
        "    move.w  #$C000,d3               ; Active Page 1 highlighted crisp white (Pal 2)",
        ".Tab1AttrOK:",
        "    lea     Page1TabTxt,a0",
        "    moveq   #5,d1",
        "    jsr     PrintMenuStr",
        "    move.w  #$A070,VDP_DATA",
        "    move.w  #$A070,VDP_DATA",
        "    move.w  #$A070,VDP_DATA",
        "    move.w  #$A070,VDP_DATA",
        "    move.w  #$A000,d3",
        "    cmpi.w  #1,RAM_MENU_PAGE",
        "    bne.w   .Tab2AttrOK",
        "    move.w  #$C000,d3               ; Active Page 2 highlighted crisp white (Pal 2)",
        ".Tab2AttrOK:",
        "    lea     Page2TabTxt,a0",
        "    moveq   #5,d1",
        "    jsr     PrintMenuStr",
        "    move.w  #$A070,VDP_DATA",
        "    move.w  #$A070,VDP_DATA",
        "    move.w  #$A070,VDP_DATA",
        "    move.w  #$A070,VDP_DATA",
        "    move.w  #$A000,d3",
        "    cmpi.w  #2,RAM_MENU_PAGE",
        "    bne.w   .Tab3AttrOK",
        "    move.w  #$C000,d3               ; Active Page 3 highlighted crisp white (Pal 2)",
        ".Tab3AttrOK:",
        "    lea     Page3TabTxt,a0",
        "    moveq   #5,d1",
        "    jsr     PrintMenuStr",
        "    move.w  #$A070,VDP_DATA",
        "    move.w  #$A070,VDP_DATA",
        "    move.w  #$A06C,VDP_DATA",
        "    jsr     GetMenuPageTable        ; a2 -> page ID bytes, d4 = row count",
        "    clr.w   d5                      ; d5 = index on active page (0..d4-1)",
        ".MenuRowLp:",
        "    move.w  d4,d0",
        "    subq.w  #2,d0                   ; Pin RESET ALL (d4-2) -> Row 24, EXIT MENU (d4-1) -> Row 25",
        "    cmp.w   d0,d5",
        "    blt.w   .NormalRowY",
        "    sub.w   d0,d5",
        "    move.w  #24,d1",
        "    add.w   d5,d1",
        "    add.w   d0,d5",
        "    bra.w   .SetRowAddr",
        ".NormalRowY:",
        "    move.w  #2,d1",
        "    add.w   d5,d1",
        ".SetRowAddr:",
        "    lsl.w   #7,d1",
        "    addq.w  #8,d1                   ; Col 4 (offset 8 bytes)",
        "    jsr     SetPlaneB",
        "    move.w  #$A06B,VDP_DATA",
        "    move.w  #$A000,d3",
        "    move.w  #$A070,d4",
        "    cmp.w   RAM_MENU_ROW,d5",
        "    bne.w   .RowAttrOK",
        "    move.w  #$C000,d3",
        "    move.w  #$C08E,d4",
        ".RowAttrOK:",
        "    move.w  #$A070,VDP_DATA",
        "    move.w  d4,VDP_DATA",
        "    move.w  #$A070,VDP_DATA",
        "    clr.w   d6",
        "    move.b  (a2,d5.w),d6            ; d6 = actual 0..27 setting ID",
        "    cmpi.w  #16,d6                  ; Grey out ID 16 (EXT INST) when no external bank loaded",
        "    bne.w   .RowLblOK",
        "    moveq   #HAS_EXT_INST,d0",
        "    bne.w   .RowLblOK",
        "    move.w  #$8000,d3",
        ".RowLblOK:",
        "    move.w  d6,d0",
        "    mulu.w  #14,d0",
        "    lea     SingleMenuLabels,a0",
        "    adda.w  d0,a0",
        "    moveq   #13,d1",
        "    jsr     PrintMenuStr",
        "    lea     .ValJumpTable,a0",
        "    move.w  d6,d0",
        "    lsl.w   #2,d0",
        "    move.l  (a0,d0.w),a0",
        "    jmp     (a0)",
        ".ValJumpTable:",
        "    dc.l .ValHarm,.ValRoot,.ValPcmDly,.ValPcmPrio,.ValTuneK,.ValPalFix,.ValRingChime",
        "    dc.l .ValLfoSpeed,.ValArpDir,.ValStereoRow,.ValTempRow,.ValTempRotRow,.ValMenuARow,.ValVisRow",
        "    dc.l .ValNutRow,.ValP1ABCRow,.ValExtInstRow,.ValGtrWarpRow,.ValPnoWarpRow,.ValAutoVibRow",
        "    dc.l .ValDetuneRow,.ValScaleOrderRow,.ValColorRow,.ValMidiModeRow,.ValMidiKeysRow",
        "    dc.l .ValPort2ModeRow,.ValResetRow,.ValExitRow,.ValMidiSustainRow,.ValMidiChanRow,.ValNutColorRow",
        ".ValExitRow:",
        "    lea     ValExitTxt,a0",
        "    moveq   #12,d1",
        "    jsr     PrintMenuStr",
        "    bra.w   .RowEnd",
        ".ValHarm:",
        "    move.w  RAM_HARM_INT,d0",
        "    lea     ValHarmNames,a0",
        "    bra.w   .PrintVal13",
        ".ValRoot:",
        "    move.w  RAM_ROOT_HILITE,d0",
        "    lea     ValRootNames,a0",
        "    bra.w   .PrintVal13",
        ".ValPcmDly:",
        "    move.w  RAM_PCM_DLY_MODE,d0",
        "    lea     ValPcmDlyNames,a0",
        "    bra.w   .PrintVal13",
        ".ValPcmPrio:",
        "    move.w  RAM_PCM_NOTE_PRIO,d0",
        "    lea     ValPcmPrioNames,a0",
        "    bra.w   .PrintVal13",
        ".ValTuneK:",
        "    move.w  RAM_PCM_TUNE_K,d0",
        "    andi.l  #$0000FFFF,d0",
        "    divu.w  #100,d0",
        "    move.w  d0,d1",
        "    addi.w  #'0'+$50,d1",
        "    or.w    d3,d1",
        "    move.w  d1,VDP_DATA",
        "    swap    d0",
        "    andi.l  #$0000FFFF,d0",
        "    divu.w  #10,d0",
        "    move.w  d0,d1",
        "    addi.w  #'0'+$50,d1",
        "    or.w    d3,d1",
        "    move.w  d1,VDP_DATA",
        "    swap    d0",
        "    addi.w  #'0'+$50,d0",
        "    or.w    d3,d0",
        "    move.w  d0,VDP_DATA",
        "    lea     ValNtscTag,a0",
        "    tst.w   RAM_IS_PAL",
        "    beq.w   .VtkTag",
        "    lea     ValPalTag,a0",
        ".VtkTag:",
        "    moveq   #9,d1",
        "    jsr     PrintMenuStr",
        "    bra.w   .RowEnd",
        ".ValPalFix:",
        "    lea     ValOffTxt,a0",
        "    tst.w   RAM_PAL_TEMPO_FIX",
        "    beq.w   .VpfPr",
        "    lea     ValAutoTxt,a0",
        ".VpfPr:",
        "    moveq   #12,d1",
        "    jsr     PrintMenuStr",
        "    bra.w   .RowEnd",
        ".ValRingChime:",
        "    move.w  RAM_RING_CHIME,d0",
        "    lea     ValChimeNames,a0",
        "    bra.w   .PrintVal13",
        ".ValLfoSpeed:",
        "    move.w  RAM_LFO_SPEED,d0",
        "    lea     ValLfoNames,a0",
        "    bra.w   .PrintVal13",
        ".ValArpDir:",
        "    move.w  RAM_ARP_DIR,d0",
        "    lea     ValArpDirNames,a0",
        "    bra.w   .PrintVal13",
        ".ValStereoRow:",
        "    move.w  RAM_STEREO_MODE,d0",
        "    lea     ValStereoNames,a0",
        "    bra.w   .PrintVal13",
        ".ValTempRow:",
        "    move.w  RAM_TEMPERAMENT,d0",
        "    lea     ValTempNames,a0",
        "    bra.w   .PrintVal13",
        ".ValTempRotRow:",
        "    move.w  RAM_TEMP_ROT,d0",
        "    lea     ValTempRotNames,a0",
        "    bra.w   .PrintVal13",
        ".ValMenuARow:",
        "    move.w  RAM_MENU_A_ACT,d0",
        "    lea     ValMenuANames,a0",
        "    bra.w   .PrintVal13",
        ".ValVisRow:",
        "    move.w  RAM_VIS_STYLE,d0",
        "    lea     ValVisNames,a0",
        "    bra.w   .PrintVal13",
        ".ValNutRow:",
        "    move.w  RAM_NUT_STYLE,d0",
        "    andi.w  #3,d0",
        "    lea     ValNutNames,a0",
        "    bra.w   .PrintVal13",
        ".ValP1ABCRow:",
        "    move.w  RAM_P1_ABC_NOTES,d0",
        "    andi.w  #1,d0",
        "    lea     ValP1ABCNames,a0",
        "    bra.w   .PrintVal13",
        ".ValExtInstRow:",
        "    moveq   #HAS_EXT_INST,d0",
        "    bne.w   .ValExtAvail",
        "    move.w  #$8000,d3",
        "    lea     ValExtNaTxt,a0",
        "    moveq   #12,d1",
        "    jsr     PrintMenuStr",
        "    bra.w   .RowEnd",
        ".ValExtAvail:",
        "    move.w  RAM_EXT_INST_ON,d0",
        "    andi.w  #1,d0",
        "    lea     ValExtNames,a0",
        "    bra.w   .PrintVal13",
        ".ValGtrWarpRow:",
        "    move.w  RAM_GTR_WARP,d0",
        "    andi.w  #3,d0",
        "    lea     ValOpWarpNames,a0",
        "    bra.w   .PrintVal13",
        ".ValPnoWarpRow:",
        "    move.w  RAM_PNO_WARP,d0",
        "    andi.w  #3,d0",
        "    lea     ValOpWarpNames,a0",
        "    bra.w   .PrintVal13",
        ".ValAutoVibRow:",
        "    move.w  RAM_AUTO_VIB,d0",
        "    cmpi.w  #9,d0",
        "    blt.w   .VavOk",
        "    clr.w   d0",
        ".VavOk:",
        "    lea     ValAutoVibNames,a0",
        "    bra.w   .PrintVal13",
        ".ValDetuneRow:",
        "    move.w  RAM_VOICE_DETUNE,d0",
        "    cmpi.w  #9,d0",
        "    blt.w   .VdtOk",
        "    clr.w   d0",
        ".VdtOk:",
        "    lea     ValDetuneNames,a0",
        "    bra.w   .PrintVal13",
        ".ValScaleOrderRow:",
        "    move.w  RAM_SCALE_ORDER,d0",
        "    cmpi.w  #4,d0",
        "    blt.w   .VsoOk",
        "    clr.w   d0",
        ".VsoOk:",
        "    lea     ValScaleOrderNames,a0",
        "    bra.w   .PrintVal13",
        ".ValColorRow:",
        "    move.w  RAM_PAL_IDX,d0",
        "    cmpi.w  #5,d0",
        "    blt.w   .VctOk",
        "    clr.w   d0",
        ".VctOk:",
        "    lea     ValColorNames,a0",
        "    bra.w   .PrintVal13",
        ".ValMidiModeRow:",
        "    move.w  RAM_MIDI_MODE,d0",
        "    andi.w  #1,d0",
        "    lea     ValMidiModeNames,a0",
        "    bra.w   .PrintVal13",
        ".ValMidiKeysRow:",
        "    move.w  RAM_MIDI_KEYS,d0",
        "    andi.w  #3,d0",
        "    lea     ValMidiKeysNames,a0",
        "    bra.w   .PrintVal13",
        ".ValMidiSustainRow:                 ; Render ID 28 value (7 sustain modes) ; [MIDI-v312]",
        "    move.w  RAM_MIDI_SUSTAIN,d0 ; Load sustain mode (0..6)",
        "    cmpi.w  #7,d0               ; Guard against out-of-range value",
        "    blt.w   .VmsOk              ; Valid 0..6",
        "    clr.w   d0                  ; Fallback to 0 (OFF)",
        ".VmsOk:",
        "    lea     ValMidiSusNames,a0  ; Point a0 to 13-char Sustain option strings",
        "    bra.w   .PrintVal13         ; Print 13-char value and close row",
        ".ValMidiChanRow:                    ; Render ID 29 value (ALL (OMNI) or CH 01..16)",
        "    move.w  RAM_MIDI_CHAN,d0    ; Load 0 (OMNI) or 1..16 (CH 01..16)",
        "    cmpi.w  #17,d0              ; Guard against out-of-range value",
        "    blt.w   .VmcOk              ; Valid 0..16",
        "    clr.w   d0                  ; Fallback to 0 (ALL (OMNI))",
        ".VmcOk:",
        "    lea     ValMidiChanNames,a0 ; Point a0 to 13-char MIDI channel strings",
        "    bra.w   .PrintVal13         ; Print 13-char value and close row",
        ".ValNutColorRow:                    ; Render ID 30 value (GREY..EMERALD)",
        "    move.w  RAM_NUT_PRESET,d0   ; Load nut color preset index (0..6)",
        "    cmpi.w  #7,d0               ; Guard against out-of-range value",
        "    blt.w   .VncOk              ; Valid 0..6",
        "    clr.w   d0                  ; Fallback to 0 (GREY)",
        ".VncOk:",
        "    lea     ValNutColorNames,a0 ; Point a0 to 13-char nut color names",
        "    bra.w   .PrintVal13         ; Print 13-char value and close row",
        ".ValPort2ModeRow:",
        "    move.w  RAM_PORT2_MODE,d0",
        "    cmpi.w  #3,d0",
        "    blt.w   .Vp2Ok",
        "    clr.w   d0",
        ".Vp2Ok:",
        "    lea     ValPort2ModeNames,a0",
        ".PrintVal13:",
        "    mulu.w  #13,d0",
        "    adda.w  d0,a0",
        "    moveq   #12,d1",
        "    jsr     PrintMenuStr",
        "    bra.w   .RowEnd",
        ".ValResetRow:",
        "    lea     ValResetTxt,a0",
        "    moveq   #12,d1",
        "    jsr     PrintMenuStr",
        ".RowEnd:",
        "    move.w  #$A06C,VDP_DATA",
        "    addq.w  #1,d5",
        "    jsr     GetMenuPageTable",
        "    cmp.w   d4,d5",
        "    blt.w   .MenuRowLp",
        "    move.w  d4,d5                   ; Fill blank navy rows between last item & Row 24 (RESET ALL)",
        ".BlankRowLp:",
        "    cmpi.w  #24,d5",
        "    bge.w   .DrawFooter",
        "    move.w  d5,d1",
        "    lsl.w   #7,d1",
        "    addq.w  #8,d1",
        "    jsr     SetPlaneB",
        "    move.w  #$A06B,VDP_DATA",
        "    moveq   #29,d0",
        ".BlankCellLp:",
        "    move.w  #$A070,VDP_DATA",
        "    dbf     d0,.BlankCellLp",
        "    move.w  #$A06C,VDP_DATA",
        "    addq.w  #1,d5",
        "    bra.w   .BlankRowLp",
        ".DrawFooter:",
        "    move.w  #(26*64+4)*2,d1       ; VDP Row 26: Bottom border with P1/P2 monitor (Cols 4..35)",
        "    jsr     SetPlaneB",
        "    move.w  #$B06D,VDP_DATA",
        "    move.w  #$A06A,VDP_DATA",
        "    move.w  #$A070,VDP_DATA",
        "    lea     PortP1Txt,a0",
        "    move.w  #$A000,d3",
        "    moveq   #2,d1",
        "    jsr     PrintMenuStr",
        "    move.w  RAM_PAD_CUR,d2",
        "    jsr     PrintHexByteB",
        "    move.w  #$A07D,VDP_DATA",
        "    move.w  RAM_PAD1_6CUR,d2",
        "    jsr     PrintHexByteB",
        "    lea     PortP2Txt,a0",
        "    moveq   #5,d1",
        "    jsr     PrintMenuStr",
        "    move.w  RAM_PAD2_CUR,d2",
        "    jsr     PrintHexByteB",
        "    move.w  #$A07D,VDP_DATA",
        "    move.w  RAM_PAD2_6CUR,d2",
        "    jsr     PrintHexByteB",
        "    lea     Footer60Tag,a0",
        "    tst.w   RAM_IS_PAL",
        "    beq.w   .FtHz",
        "    lea     Footer50Tag,a0",
        ".FtHz:",
        "    moveq   #6,d1",
        "    jsr     PrintMenuStr",
        "    move.w  #$A070,VDP_DATA",
        "    move.w  #$A06A,VDP_DATA",
        "    move.w  #$B06E,VDP_DATA",
        "    rts",
        "Page1TabTxt:    dc.b 'PAGE 1'",
        "Page2TabTxt:    dc.b 'PAGE 2'",
        "Page3TabTxt:    dc.b 'PAGE 3'",
        "SingleMenuLabels:",
        "    dc.b 'HARM INT   :  ','ROOT COLOR :  ','PCM DELAY  :  ','PCM PRIO   :  '",
        "    dc.b 'PCM TUNE K :  ','PAL 60HZ   :  ','RING CHIME :  ','LFO VIBRATO:  '",
        "    dc.b 'ARP PATTERN:  ','STEREO PAN :  ','TEMPERAMENT:  ','TEMP KEY   :  '",
        "    dc.b 'MENU A BTN :  ','VISUAL MODE:  ','NUT BAR    :  ','P1 A/B/C   :  '",
        "    dc.b 'EXT INST   :  ','GTR WARP   :  ','PNO WARP   :  ','AUTO VIBRATO: '",
        "    dc.b 'VOICE DETUNE: ','SCALE ORDER:  ','COLOR THEME:  ','MIDI MODE  :  '",
        "    dc.b 'MIDI KEYS  :  ','PORT 2 MODE:  ','RESET ALL  :  ','EXIT MENU  :  '",
        "    dc.b 'MIDI SUSTAIN: ','MIDI CHAN  :  ','NUT COLOR  :  '",
        "ValHarmNames:   dc.b '3RD (+2)     ','5TH (+4)     ','6TH (+5)     ','OCTAVE (+7)  ','2ND (+1)     '",
        "ValRootNames:   dc.b 'BOTH         ','STRIP        ','OFF          '",
        "ValPcmDlyNames: dc.b 'OFF          ','MATCHED FM   ','LEGACY FM    '",
        "ValPcmPrioNames:dc.b 'LAST-NOTE    ','HIGH-NOTE    ','LOW-NOTE     ','FIRST-NOTE   '",
        "ValNtscTag:     dc.b ' (NTSC)   '",
        "ValPalTag:      dc.b ' (PAL)    '",
        "ValAutoTxt:     dc.b 'AUTO (60HZ)  '",
        "ValOffTxt:      dc.b 'OFF (50HZ)   '",
        "ValChimeNames:  dc.b 'OFF          ','SONIC (L->R) ','TAILS (L->R) '",
        "ValLfoNames:    dc.b 'OFF          ','SLOW (3.9HZ) ','NORM (5.5HZ) ','FAST (7.2HZ) ','SHRED (9.5HZ)'",
        "ValArpDirNames: dc.b 'UP (1-2-3)   ','DOWN (3-2-1) ','UP-DOWN      '",
        "ValStereoNames: dc.b 'NORMAL       ','OB-XA WIDE   ','PING-PONG    ','PIANO 5-V    ','PIANO 88(1-V)'",
        "ValTempNames:   dc.b 'EQUAL 12-TET ','%s'" % alt_temp_menu_lbl_asm,
        "ValTempRotNames:dc.b 'FIXED C      ','FOLLOW ROOT  '",
        "ValMenuANames:  dc.b 'SLOT CYCLE   ','DISABLED     '",
        "ValVisNames:    dc.b 'BOOK LARGE   ','BOOK MEDIUM  ','BOOK SMALL   ','CLASSIC BLKS '",
        "ValNutNames:    dc.b 'NONE         ','SIDES ONLY   ','ACROSS ONLY  ','SIDES+ACROSS '",
        "ValP1ABCNames:  dc.b 'CONTROL      ','3 NOTES (-3) '",
        "ValExtNames:    dc.b 'OFF (CC0)    ','ON (+128)    '",
        "ValExtNaTxt:    dc.b 'N/A (CC0)    '",
        "ValOpWarpNames: dc.b 'OFF (NORMAL) ','MYST         ','ALIEN        ','DRIFT        '",
        "ValAutoVibNames:dc.b 'OFF (WHAMMY) ','SUBTLE       ','LUSH         ','DEEP         ','EXTREME      ','UNI SUBTLE   ','UNI LUSH     ','UNI DEEP     ','UNI EXTREME  '",
        "ValDetuneNames: dc.b 'OFF          ','SUBTLE       ','LUSH         ','WIDE         ','HONKY-TONK   ','SOFT DRIFT   ','WARM DRIFT   ','WILD DRIFT   ','LUSH+DRIFT   '",
        "ValScaleOrderNames: dc.b 'BURIED (MID) ','CORE 48      ','BOOK (END)   ','RANDOM (60)  '",
        "ValColorNames:  dc.b 'STUDIO       ','LIGHT        ','SYNTH        ','TAILS        ','SONIC        '",
        "ValMidiModeNames:dc.b 'SYNTH (14)   ','5-VOICE POLY '",
        "ValMidiKeysNames:dc.b 'CHROMATIC    ','SCALE SNAP   ','WHITE-DEGREE ','CHROM-DEGREE '",
        "ValPort2ModeNames:dc.b 'AUTO         ','PAD ONLY     ','MIDI LOCKED  '",
        "ValMidiSusNames:dc.b 'OFF          ','HOLD (CC64)  ','QUICK (0.5S) ','SHORT (1.5S) '",
        "    dc.b 'MEDIUM (3.0S)','LONG (6.0S)  ','1-CHORD LATCH'",
        "ValMidiChanNames:dc.b 'ALL (OMNI)   ','CH 01        ','CH 02        ','CH 03        '",
        "    dc.b 'CH 04        ','CH 05        ','CH 06        ','CH 07        ','CH 08        '",
        "    dc.b 'CH 09        ','CH 10        ','CH 11        ','CH 12        ','CH 13        '",
        "    dc.b 'CH 14        ','CH 15        ','CH 16        '",
        "ValNutColorNames:dc.b 'GREY ($0AAA) ','GOLD ($02AE) ','BRASS ($04CE)','BONE ($0CEE) '",
        "    dc.b 'CYAN ($0EE2) ','MAGENTA($0E2E)','EMERALD($04E4)'",
        "    even",
        "NutColorPresets: dc.w $0AAA,$02AE,$04CE,$0CEE,$0EE2,$0E2E,$04E4 ; 0BGR CRAM colors",
        "ValResetTxt:    dc.b '[PRESS L/R]  '",
        "ValExitTxt:     dc.b '[PRESS L/R/B]'",
        "PortP1Txt:      dc.b 'P1:'",
        "PortP2Txt:      dc.b '   P2:'",
        "Footer60Tag:    dc.b ' [NTSC]'",
        "Footer50Tag:    dc.b ' [PAL] '",
        "    even",
        "PrintFixed:",
        "    clr.w   d0",
        "    move.b  (a0)+,d0",
        "    move.w  d0,VDP_DATA",
        "    dbf     d1,PrintFixed",
        "    rts",
        "Draw2x2:",
        "    move.w  d0,d1",
        "    jsr     SetPlaneA",
        "    move.w  d2,VDP_DATA",
        "    move.w  d2,VDP_DATA",
        "    move.w  d0,d1",
        "    addi.w  #128,d1",
        "    jsr     SetPlaneA",
        "    move.w  d2,VDP_DATA",
        "    move.w  d2,VDP_DATA",
        "    rts",
        "PlotVBar3:",
        "    move.w  d0,d1",
        "    jsr     SetPlaneA",
        "    move.w  d2,VDP_DATA",
        "    move.w  d0,d1",
        "    addi.w  #128,d1",
        "    jsr     SetPlaneA",
        "    move.w  d2,VDP_DATA",
        "    move.w  d0,d1",
        "    addi.w  #256,d1",
        "    jsr     SetPlaneA",
        "    move.w  d2,VDP_DATA",
        "    rts",
        "SetPlaneA:",
        "    andi.l  #$0000FFFF,d1",
        "    ori.w   #$4000,d1",
        "    swap    d1",
        "    ori.l   #$00000003,d1",
        "    move.l  d1,VDP_CTRL",
        "    rts",
        "TorusCoords:",
        "    dc.w (6*64+8)*2,(6*64+10)*2,(8*64+12)*2,(10*64+12)*2,(12*64+12)*2,(14*64+10)*2",
        "    dc.w (14*64+8)*2,(14*64+6)*2,(12*64+4)*2,(10*64+4)*2,(8*64+4)*2,(6*64+6)*2",
        "RootShifts:   dc.b 0,1,2,3,4,5,6,7,8,9,10,11",
        "BlackKeyMask: dc.b 0,1,0,1,0,0,1,0,1,0,1,0",
        "MedPairMap:   dc.b 0,1,5,6,7,7,2,3,5,8,9,9,4,4,5,8,9,9,10,11,11,0,6,7,12,13,15,10,11,11,14,14,16,10,11,11",
        "TitleBanner:  dc.b '12-TONE TORUS & M68K ALBUM ROM  CC0 '",
        "ModeTagGtr:   dc.b ' [GTR]'",
        "ModeTagPno:   dc.b ' [PNO]'",
        "ModeTagPcm:   dc.b ' [PCM]'",
        "ModeTagAlb:   dc.b ' [ALB]'",
        "KeyNames:     dc.b ' [C]','[C#]',' [D]','[Eb]',' [E]',' [F]','[F#]',' [G]','[Ab]',' [A]','[Bb]',' [B]'",
        "HelpBanner:   dc.b 'DPAD:SC A:MODE B:KEY C:---   ST:PLAY'",
        "DedicationTxt:dc.b 'DEDICATED TO MIRCEA KITSUNE & MJ CC0'",
        "PatchNames:",
        "    dc.b 'INST 00: SHRED LEAD GTR '",
        "    dc.b 'INST 01: HARPSICHORD    '",
        "    dc.b 'INST 02: JP86 SYNTHBRASS'",
        "    dc.b 'INST 03: G-FUNK WHISTLE '",
        "    dc.b 'INST 04: SLAP/PICK BASS '",
        "    dc.b 'INST 05: MJ VOX-CLAV    '",
        "    dc.b 'INST 06: CATHEDRAL ORGAN'",
        "    dc.b 'INST 07: CLEAN NYLON GTR'",
        "    dc.b 'INST 08: PALM CHUG GTR  '",
        "    dc.b 'INST 09: MOOG SUB BASS  '",
        "    dc.b 'INST 10: TUBULAR BELL   '",
        "    dc.b 'INST 11: SYNTH STRINGS  '",
        "    dc.b 'INST 12: PINCH HARMONIC '",
        "    dc.b 'INST 13: FRETLESS BASS  '",
        "    dc.b 'INST 14: 12-STR ACOUSTIC'",
        "    dc.b 'INST 15: CHOIR PAD      '",
        "    dc.b 'INST 16: FUNK CLAVINET  '",
        "    dc.b 'INST 17: ACID SYNTH LEAD'",
        "    dc.b 'INST 18: CELESTA CHIME  '",
        "    dc.b 'INST 19: ORCHESTRA HORN '",
        "    dc.b 'INST 20: DOOM FUZZ GTR  '",
        "    dc.b 'INST 21: METAL PICK BASS'",
        "    dc.b 'INST 22: ELECTRIC PIANO '",
        "    dc.b 'INST 23: EURO SYN PLUCK '",
        "    dc.b 'INST 24: JAPANESE KOTO  '",
        "    dc.b 'INST 25: 80S FM MARIMBA '",
        "    dc.b 'INST 26: OBERHEIM BRASS '",
        "    dc.b 'INST 27: TALKBOX LEAD   '",
        "    dc.b 'INST 28: 808 SUB SINE   '",
        "    dc.b 'INST 29: GATED SYN STAB '",
        "    dc.b 'INST 30: CRYSTAL MUS BOX'",
        "    dc.b 'INST 31: HAMMOND B3 ORG '",
        "    dc.b 'INST 32: OBERHEIM JUMP  '",
        "    dc.b 'INST 33: DX7 ELEC PIANO '",
        "    dc.b 'INST 34: MOOG TAURUS PDL'",
        "    dc.b 'INST 35: FAIRLIGHT ORCH '",
        "    dc.b 'INST 36: SHAMISEN       '",
        "    dc.b 'INST 37: HARPSICHORD 2  '",
        "    dc.b 'INST 38: HARPSICHORD 3  '",
        "    dc.b 'INST 39: HARPSICHORD III '",
    ] + (
        ["    dcb.b 88*24,$20 ; Padding for slots 40..127 so RAM_INST_IDX*24 indexes 128..255"] + [
            "    dc.b '" + sanitize_ascii((f"INST {128 + i:03d}: " + ln.partition(": ")[2].upper())[:24].ljust(24)) + "'"
            for i, ln in enumerate(x for x in _wopn_lines if x.startswith("    ; INST "))
        ] if _wopn_lines else []
    ) + [
        "    even",
        "OctNames:     dc.b ' OCT:1',' OCT:2',' OCT:3',' OCT:4',' OCT:5',' OCT:6',' OCT:7'",
        "TuneNames:    dc.b ' 440HZ',' 432HZ',' 444HZ',' 415HZ','R440HZ','R432HZ','R444HZ','R415HZ'",
        "    even",
        "ArpSpeedTable:dc.w 6,4,3,2,1,18,12,9 ; 0=NRM(6),1=FST(4),2=SHD(3),3=HYP(2),4=60H(1),5=XSL(18),6=SLW(12),7=MED(9)",
        "ArpSpdNames:  dc.b 'SP:NRM','SP:FST','SP:SHD','SP:HYP','SP:60H','SP:XSL','SP:SLW','SP:MED'",
        "JamNames:     dc.b ' [OFF]',' [ROC]',' [DOM]',' [FNK]',' [GLP]',' [PNK]',' [HMR]'",
        "    even",
        "HarmStepTable:dc.w 2,4,5,7,1     ; 0=3rd (+2), 1=5th (+4), 2=6th (+5), 3=Octave (+7), 4=2nd (+1)",
        "ArticNames:   dc.b '[POLY] ','[LEGA] ','[HARM] ','[DUAL] ','[DUAL+]','[P+ARP]','[D+ARP]','[TRIPL]','[TRPL+]','[T+ARP]','[T+HRM]','[TARPH]','[ARPH] ','[ARP]  '",
        "SubNames:     dc.b 'PSG:OFF ','SUB:-1O ','SUB:-2O ','SUB:DUO ','5TH:+7  ','SUB+5TH ','3RD:MDN ','MDN+SUB ','6TH:PRS ','OCT:PRS ','YNG:3+O '",
        "DlyNames:     dc.b 'DLY:OFF ','DLY:CHOR','DLY:SLAP','DLY:LONG'",
        "SusHudNames:  dc.b '        ','SUS:HOLD','SUS:0.5S','SUS:1.5S','SUS:3.0S','SUS:6.0S','SUS:LTCH'",
        "JamPatterns:",
        "    dc.b 1,0,3,0,2,0,3,0,1,0,3,0,2,0,3,0 ; 1: Rock 4/4",
        "    dc.b 1,0,0,3,2,0,0,3,1,0,1,0,2,0,3,0 ; 2: Doom Heavy",
        "    dc.b 1,0,3,1,2,0,3,0,0,1,3,0,2,1,3,3 ; 3: Cyber-Funk",
        "    dc.b 1,0,1,1,2,0,1,1,1,0,1,1,2,0,3,3 ; 4: Maiden Gallop",
        "    dc.b 1,1,1,1,2,1,1,1,1,1,1,1,2,1,3,1 ; 5: Priest Painkiller",
        "    dc.b 1,0,3,0,2,0,1,1,1,0,3,0,2,0,2,0 ; 6: Hammer & Anvil",
        "    even",
        "Font1BPP:",
    ]
    glyphs = {
        " ":[0]*8,"!":[0x18,0x18,0x18,0x18,0x18,0,0x18,0],"#":[0x24,0x7E,0x24,0x24,0x7E,0x24,0,0],
        "&":[0x38,0x6C,0x38,0x76,0xCC,0x76,0,0],"'":[0x18,0x18,0x30,0,0,0,0,0],
        "(":[0x0C,0x18,0x30,0x30,0x30,0x18,0x0C,0],")":[0x30,0x18,0x0C,0x0C,0x0C,0x18,0x30,0],
        "*":[0,0x24,0x18,0x7E,0x18,0x24,0,0],"+":[0,0x18,0x18,0x7E,0x18,0x18,0,0],
        ",":[0,0,0,0,0,0x18,0x18,0x30],"-":[0,0,0,0x7E,0,0,0,0],".":[0,0,0,0,0,0x18,0x18,0],
        "/":[0x06,0x0C,0x18,0x30,0x60,0x40,0,0],"0":[0x3C,0x66,0x6E,0x76,0x66,0x3C,0,0],
        "1":[0x18,0x38,0x18,0x18,0x18,0x7E,0,0],"2":[0x3C,0x66,0x0C,0x18,0x30,0x7E,0,0],
        "3":[0x3C,0x66,0x1C,0x06,0x66,0x3C,0,0],"4":[0x0C,0x1C,0x3C,0x6C,0x7E,0x0C,0,0],
        "5":[0x7E,0x60,0x7C,0x06,0x66,0x3C,0,0],"6":[0x1C,0x30,0x7C,0x66,0x66,0x3C,0,0],
        "7":[0x7E,0x06,0x0C,0x18,0x30,0x30,0,0],"8":[0x3C,0x66,0x3C,0x66,0x66,0x3C,0,0],
        "9":[0x3C,0x66,0x3E,0x06,0x0C,0x38,0,0],":":[0,0x18,0x18,0,0x18,0x18,0,0],
        "[":[0x3C,0x30,0x30,0x30,0x30,0x3C,0,0],"]":[0x3C,0x0C,0x0C,0x0C,0x0C,0x3C,0,0],
        "A":[0x18,0x3C,0x66,0x7E,0x66,0x66,0,0],"B":[0x7C,0x66,0x7C,0x66,0x66,0x7C,0,0],
        "C":[0x3C,0x66,0x60,0x60,0x66,0x3C,0,0],"D":[0x78,0x6C,0x66,0x66,0x6C,0x78,0,0],
        "E":[0x7E,0x60,0x7C,0x60,0x60,0x7E,0,0],"F":[0x7E,0x60,0x7C,0x60,0x60,0x60,0,0],
        "G":[0x3C,0x66,0x60,0x6E,0x66,0x3E,0,0],"H":[0x66,0x66,0x7E,0x66,0x66,0x66,0,0],
        "I":[0x3C,0x18,0x18,0x18,0x18,0x3C,0,0],"J":[0x1E,0x0C,0x0C,0x0C,0x6C,0x38,0,0],
        "K":[0x66,0x6C,0x78,0x78,0x6C,0x66,0,0],"L":[0x60,0x60,0x60,0x60,0x60,0x7E,0,0],
        "M":[0x63,0x77,0x7F,0x6B,0x63,0x63,0,0],"N":[0x66,0x76,0x7E,0x7E,0x6E,0x66,0,0],
        "O":[0x3C,0x66,0x66,0x66,0x66,0x3C,0,0],"P":[0x7C,0x66,0x66,0x7C,0x60,0x60,0,0],
        "Q":[0x3C,0x66,0x66,0x6E,0x3C,0x0E,0,0],"R":[0x7C,0x66,0x66,0x7C,0x6C,0x66,0,0],
        "S":[0x3C,0x60,0x3C,0x06,0x06,0x3C,0,0],"T":[0x7E,0x18,0x18,0x18,0x18,0x18,0,0],
        "U":[0x66,0x66,0x66,0x66,0x66,0x3C,0,0],"V":[0x66,0x66,0x66,0x66,0x3C,0x18,0,0],
        "W":[0x63,0x63,0x6B,0x7F,0x77,0x63,0,0],"X":[0x66,0x3C,0x18,0x3C,0x66,0x66,0,0],
        "Y":[0x66,0x66,0x3C,0x18,0x18,0x18,0,0],"Z":[0x7E,0x0C,0x18,0x30,0x60,0x7E,0,0],
    }
    for code in range(0x20, 0x60):
        rows = glyphs.get(chr(code), [0]*8)
        asm.append("    dc.b " + ",".join(f"${b:02X}" for b in rows))

    asm.append("")
    asm.append("; ----------------------------------------------------------------------------")
    asm.extend(_build_book_sprite_tile_lines())
    asm.append("; SECTION 7: 48-SCALE COMPENDIUM DATA (ScaleTable & ScaleColors)")
    asm.append("; ----------------------------------------------------------------------------")
    asm.append(f"SCALE_COUNT equ {len(scales)}")
    asm.append("ScaleTable:")
    for idx, sc in enumerate(scales, 1):
        mask = sum(1 << (pc % 12) for pc in sc["pcs"])
        title = sanitize_ascii(f"{idx:02d}/{len(scales):02d} {sc['name']}").upper()[:30].ljust(30)
        info = sanitize_ascii(f"{sc['degrees']} * {sc['steps']}").upper()[:32].ljust(32)
        asm.append(f"    dc.w ${mask:04X}")
        asm.append(f"    dc.b '{title}'")
        asm.append(f"    dc.b '{info}'")

    asm.append("ScaleColors:")
    for sc in scales:
        c_on = _to_cram(sc["on"], 1.0) or 0x0EEE
        c_off = _to_cram(sc["on"], 0.25) or 0x0222
        c_root = _to_cram(sc["on"], 0.65) or 0x0AAA
        asm.append(f"    dc.w ${c_on:04X},${c_off:04X},${c_root:04X}")

    asm.append("")
    asm.append("; ----------------------------------------------------------------------------")
    asm.append("; SECTION 7B: 64-ENTRY MODULATION PLAYBOOK + 48-SCALE TRANSITIONS (168 B/ENTRY)")
    asm.append("; ----------------------------------------------------------------------------")
    smap = {sc["name"].lower(): i for i, sc in enumerate(scales)}
    entries = []
    for t, _, ch, _ in MODULATION_PLAYBOOK:
        entries.append(("PB", re.sub(r"^\d+\.\s*", "", t), [(smap.get(q.strip().lower(), 0), int(r) % 12, scales[smap.get(q.strip().lower(), 0)]["name"]) for q, _, r in ch[:4]]))
    for i, sc in enumerate(scales):
        entries.append(("TR", sc["name"], [(i, 0, sc["name"])] + [(smap.get(ts["name"].lower(), 0), int(tr) % 12, ts["name"]) for ts, tr, _ in _compute_scale_transitions(sc, scales)[:3]]))
    asm.append(f"PLAYBOOK_COUNT equ {len(entries)}")
    asm.append("PlaybookTable:")
    for idx, (tag, title, stgs) in enumerate(entries, 1):
        asm.append(f"    dc.b '{sanitize_ascii(f'{tag} {idx:02d}/{len(entries):02d}: {title}').upper()[:30].ljust(30)}'")
        asm.append(f"    dc.b {len(stgs)},0")
        for si in range(4):
            sc_i, sh, lbl = (stgs[si][0], stgs[si][1], sanitize_ascii(f"STG {si+1}/{len(stgs)}: {stgs[si][2]} (+{stgs[si][1]})").upper()[:32].ljust(32)) if si < len(stgs) else (0, 0, " " * 32)
            asm.append(f"    dc.b {sc_i},{sh}")
            asm.append(f"    dc.b '{lbl}'")
    asm.append("    even")
    asm.append("")
    asm.append("; ----------------------------------------------------------------------------")
    asm.append("; SECTION 8: 35-TRACK TRANSCRIBED ALBUM DATA (1,024 STEPS / 6,144 BYTES EACH)")
    asm.append(";   Format per step (6 bytes): ch1_lead, ch2_twin, ch3_rhy, ch4_bass, drum, sw")
    asm.append("; ----------------------------------------------------------------------------")
    asm.append(f"ALBUM_COUNT equ {len(tracks)}")
    has_wopn = bool(_wopn_lines)
    # Closest CC0 patch (0..31) per GM family when no external .wopn bank is present
    gm_to_cc0 = (
        22, 22, 22, 22, 22, 22,  1, 16, 18, 18, 30, 25, 25, 25, 10, 14, # 00..15 Keys/Chromatic
        31, 31, 31,  6,  6, 26, 27, 26,  7, 14,  7,  7,  8,  0, 20, 12, # 16..31 Organ/Guitar
        13,  4, 21, 13,  4,  4,  9, 28, 11, 11, 11, 13, 11,  7,  7, 28, # 32..47 Bass/Strings
        11, 11, 11, 11, 15, 15, 15, 19, 19, 19,  9, 19, 19, 19,  2, 26, # 48..63 Ensemble/Brass
        19, 19, 19, 19, 27, 27, 27, 27,  3,  3,  3,  3,  3, 24,  3,  3, # 64..79 Reed/Pipe
        17,  0,  3, 27, 12, 27, 26,  9, 15, 26, 26, 15, 11, 18, 15, 11, # 80..95 Synth Lead/Pad
        18, 29, 18, 15, 23, 15, 11, 17, 24, 24, 24, 24, 25, 19, 11, 27, # 96..111 FX/Ethnic
        10, 10, 25, 25, 28, 28, 28, 10, 12,  3, 18, 18, 18, 17, 18, 28, # 112..127 Perc/SFX
    )
    def _res_p(p):
        p = int(p)
        if p >= 128 and not has_wopn:
            return gm_to_cc0[(p - 128) & 127]
        return p & 255

    asm.append("AlbumTable:")
    for tr in tracks:
        t_str = sanitize_ascii(tr["title"]).upper()[:30].ljust(30)
        s_str = sanitize_ascii(tr["sub"]).upper()[:32].ljust(32)
        p1_v, p2_v, p3_v = _res_p(tr["p1"]), _res_p(tr["p2"]), _res_p(tr["p3"])
        asm.append(f"    dc.b {tr['tempo']},{tr['scale']},{tr['pal']},{p1_v},{p2_v},{p3_v},0,0")
        asm.append(f"    dc.b '{t_str}'")
        asm.append(f"    dc.b '{s_str}'")

    asm.append("    even")
    asm.append("AlbumPtrs:")
    for t_idx in range(1, len(tracks) + 1):
        asm.append(f"    dc.l TrackData_{t_idx:02d}")
    asm.append("AlbumData:")
    for t_idx, tr in enumerate(tracks, 1):
        asm.append(f"TrackData_{t_idx:02d}: ; {sanitize_ascii(tr['title'])}")
        if "events" in tr and tr["events"]:
            ev = tr["events"]
            for k in range(0, len(ev), 32):
                asm.append("    dc.b " + ",".join(str(b) for b in ev[k:k+32]))
        else:
            dt = max(1, min(127, int(tr.get("tempo", 8))))
            prev = [255, 255, 255, 255]
            for row in tr["steps"]:
                n1, n2, n3, n4, dr, sw = row[:6]
                vol = max(4, min(28, (row[6] if len(row) > 6 else 16) // 2))
                cur = [n1, n2, n3, n4]
                evs = []
                for vi in range(4):
                    nv = cur[vi]
                    if nv == 254:
                        continue
                    if nv == 255:
                        if prev[vi] < 254:
                            evs.append(0x90 + vi)
                            prev[vi] = 255
                    else:
                        evs.extend([0x80 + vi, nv, vol])
                        prev[vi] = nv
                if dr:
                    evs.extend([0xA0, dr])
                evs.append(dt)
                asm.append("    dc.b " + ",".join(str(b) for b in evs))
            asm.append("    dc.b 255")
        asm.append("    even")

    asm.append("    org " + rom_org_end)
    asm.append("    dc.b $00")
    asm.append("")

    with open(asm_path, "w", encoding="utf-8") as f:
        f.write(chr(10).join(asm) + chr(10))
    if tracks:
        print(f"Exported 9-Voice Sega Genesis 68000 Album ROM -> {asm_path} ({len(scales)} scales, {len(entries)} modulations, {len(tracks)} tracks)")
    else:
        print(f"Exported Sega Genesis 68000 Scale ROM -> {asm_path} ({len(scales)} scales, {len(entries)} modulations, no album)")
# === END SEGA GENESIS / MEGA DRIVE ROM GENERATOR (DO NOT TOUCH CLI/MAIN CODE BELOW) ===

def parse_args():
    epilog = """EXAMPLES (DEVUAN LINUX):
  1. Default 32-page Light Master Compendium (Guitar + Piano/Synth):
     python3 generate_12_tone_torus-v25-cc0.py

  2. Guitar Grimoire Book (Pitch-Black Covers + Ink-Saving White Interior + .pk3 Font):
     python3 generate_12_tone_torus-v25-cc0.py --book --theme light --covers-theme grimoire \\
       --cover-font-file font-anatolianmotif.pk3 -o grimoire_book-v25.pdf

  3. Export Sega Genesis / Mega Drive 68000 Assembly ROM Source:
     python3 generate_12_tone_torus-v25-cc0.py --genesis-asm 12_tone_torus.asm
     vasmm68k_mot -Fbin -o 12_tone_torus.bin 12_tone_torus.asm
"""
    parser = argparse.ArgumentParser(
        description="The 12-Tone Torus & Loop Compendium (CC0 1.0 Public Domain) — Guitar, Synth/Piano & Sega Genesis ROM Generator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=epilog,
    )

    g_out = parser.add_argument_group("Output & Edition Options")
    g_out.add_argument("-o", "--output", default="12_tone_torus_comprehensive_guide-v25.pdf", help="Output PDF path")
    g_out.add_argument("--instrument", choices=["both", "guitar", "keyboard"], default="both", help="Compendium edition (default: both)")
    g_out.add_argument("--per-page", type=int, default=3, help="Cards per page (default: 3)")
    g_out.add_argument("--scale", nargs="+", help="Filter by partial scale name(s)")
    g_out.add_argument("--part", nargs="+", help="Filter by partial section/part name(s)")
    g_out.add_argument("--svg", action="store_true", help="Export standalone SVG files instead of PDF")
    g_out.add_argument("--svg-dir", default="torus_svgs", help="Directory for --svg output")
    g_out.add_argument("--genesis-asm", metavar="FILE.asm", help="Export Sega Genesis / Mega Drive 68000 assembly ROM source")
    g_out.add_argument("--no-album", action="store_true", help="Omit album_tracks_v39.py even if present when exporting --genesis-asm")
    g_out.add_argument("--cc0-instruments", "--no-wopn", dest="cc0_instruments", action="store_true", default=True, help="Use built-in CC0 0..31 instruments (default)")
    g_out.add_argument("--use-wopn", dest="cc0_instruments", action="store_false", help="Load xg.wopn / gm.wopn into INST 128..255")
    g_out.add_argument("--wopn-bank", metavar="FILE.wopn", help="Load a specific external WOPN2 FM bank (.wopn) into INST 128..255")
    g_out.add_argument("--scl-file", metavar="FILE.scl", help="Load a custom 12-note Scala (.scl) temperament into Slot 1 (default: built-in Rameau 1726)")
    g_out.add_argument("--list-scales", action="store_true", help="Print all 48 scales/arpeggios and exit")
    g_out.add_argument("--list-themes", action="store_true", help="Print all 14 visual themes and exit")

    g_thm = parser.add_argument_group("Theme & Color Options")
    g_thm.add_argument("--theme", choices=sorted(THEMES.keys()), default="light", help="Interior color theme (default: light)")
    g_thm.add_argument("--color", help="Override active[:inactive] hex colors (e.g. #DC2626:#CBD5E1)")
    g_thm.add_argument("--mono", action="store_true", help="Render in crisp monochrome")
    g_thm.add_argument("--root-shade-target", choices=["strip", "torus", "both"], default="strip", help="Where to apply root 0 shading (default: strip)")
    g_thm.add_argument("--root-shade", choices=["none", "darker", "lighter"], default="darker", help="Root 0 visual shading")
    g_thm.add_argument("--root-shade-amount", type=float, default=0.24, help="Root 0 shading strength (0.0-0.85)")

    g_cov = parser.add_argument_group("Book Cover, Back Cover & Custom Font Options")
    g_cov.add_argument("--book", action="store_true", help="Include both Front Cover and Back Cover")
    g_cov.add_argument("--cover", action="store_true", help="Include Front Cover")
    g_cov.add_argument("--no-cover", action="store_true", help="Exclude Front Cover")
    g_cov.add_argument("--back-cover", action="store_true", help="Include Back Cover")
    g_cov.add_argument("--no-back-cover", action="store_true", help="Exclude Back Cover")
    g_cov.add_argument("--cover-style", choices=["grimoire", "detailed"], default="grimoire", help="Front cover layout (default: grimoire)")
    g_cov.add_argument("--back-style", choices=["grimoire", "detailed"], default="grimoire", help="Back cover layout (default: grimoire)")
    g_cov.add_argument("--covers-theme", choices=["match"] + sorted(THEMES.keys()), default="match", help="Theme for both covers (e.g. grimoire)")
    g_cov.add_argument("--cover-theme", choices=["match"] + sorted(THEMES.keys()), default="match", help="Override front cover theme alone")
    g_cov.add_argument("--back-theme", choices=["match"] + sorted(THEMES.keys()), default="match", help="Override back cover theme alone")
    g_cov.add_argument("--cover-font", choices=list(COVER_FONTS.keys()), default="metal", help="Cover title font preset (default: metal)")
    g_cov.add_argument("--cover-font-family", help="Custom CSS font-family string for covers")
    g_cov.add_argument("--cover-font-file", help="Path to custom .otf/.ttf/.woff/.woff2 or .pk3/.zip font archive")
    g_cov.add_argument("--cover-font-scan-depth", type=int, default=5, help="Max directory depth when scanning .pk3/.zip archives (default: 5, max: 16)")
    g_cov.add_argument("--title", default="The 12-Tone Torus", help="Front cover main title")
    g_cov.add_argument("--subtitle", default="Compendium", help="Front cover subtitle")
    g_cov.add_argument("--cover-scale", default="Diminished 7th Arpeggio", help="Scale shown on front cover torus")
    g_cov.add_argument("--cover-rotate", type=int, default=0, help="Front cover torus step rotation (default: 0)")
    g_cov.add_argument("--cover-emblem", choices=["classic", "v25"], default="classic",
                       help="Front cover layout: classic (default v24 grimoire) or v25 alternate emblem")
    g_cov.add_argument("--cover-shape", choices=["round", "faceted"], default="round", help="Front cover torus shape (default: round)")
    g_cov.add_argument("--back-scale", default="Harmonic Minor", help="Scale shown on back cover")
    g_cov.add_argument("--back-layout", choices=["faceted-piano", "faceted", "piano", "round-strip"], default="faceted-piano", help="Back cover visual layout")
    g_cov.add_argument("--back-rotate", type=int, default=0, help="Back cover torus rotation")
    g_cov.add_argument("--back-color", help="Override back cover active[:inactive] hex colors")
    g_cov.add_argument("--back-keyboard-root", default="C", help="Starting key on back cover piano strip (default: C)")
    g_cov.add_argument("--back-graphic-pos", choices=["bottom", "middle", "top"], default="bottom", help="Back cover diagram vertical position")
    g_cov.add_argument("--dedication", default="Dedicated to Mircea Kitsune", help="Back cover dedication line")
    g_cov.add_argument("--no-dedication", action="store_true", help="Omit back cover dedication line")

    g_hl = parser.add_argument_group("Session Core Highlight Options")
    g_hl.add_argument("--highlight", nargs="*", help="Custom exact scale names to highlight (default: built-in session core)")
    g_hl.add_argument("--no-highlight", action="store_true", help="Disable session highlight tabs")
    g_hl.add_argument("--only-highlighted", action="store_true", help="Include only highlighted session scales")
    g_hl.add_argument("--highlight-side", choices=["right", "left", "none"], default="right", help="Thumb-tab side (default: right)")
    g_hl.add_argument("--highlight-color", default="auto", help="Thumb-tab hex color, 'auto', or 'scale' (default: auto)")
    g_hl.add_argument("--highlight-badge", action="store_true", help="Show 'CORE' text badge next to scale header")
    g_hl.add_argument("--no-highlight-badge", action="store_true", help="Hide 'CORE' text badge (default)")

    g_gtr = parser.add_argument_group("Guitar Torus & Fretboard Strip Options")
    g_gtr.add_argument("--rotate", type=int, default=-1, help="Guitar torus step rotation (default: -1)")
    g_gtr.add_argument("--keep-unrotated", nargs="*", default=["Diminished 7th Arpeggio"], help="Scales kept at 0 rotation on guitar")
    g_gtr.add_argument("--rotate-all", action="store_true", help="Rotate all guitar scales including keep-unrotated exceptions")
    g_gtr.add_argument("--guitar-torus-shape", choices=["round", "faceted"], default="round", help="Guitar torus shape")
    g_gtr.add_argument("--extra-frets", type=int, default=4, help="Ghost frets past octave 12 (default: 4)")
    g_gtr.add_argument("--nut-preset", choices=list(NUT_PRESETS.keys()), default="grey", help="Nut bar visual preset")
    g_gtr.add_argument("--no-nut", action="store_true", help="Hide nut bar")
    g_gtr.add_argument("--no-inlays", action="store_true", help="Hide fret inlay dots")
    g_gtr.add_argument("--no-numbers", action="store_true", help="Hide fret/step numbers")
    g_gtr.add_argument("--no-root-dot", action="store_true", help="Hide root 0 marker dot")
    g_gtr.add_argument("--torus-labels", choices=["none", "root", "steps", "intervals"], default="root", help="Outer torus labels")

    g_kbd = parser.add_argument_group("Synth / Piano Keyboard Edition Options")
    g_kbd.add_argument("--keyboard-torus-shape", choices=["round", "faceted"], default="faceted", help="Keyboard torus shape (default: faceted)")
    g_kbd.add_argument("--keyboard-torus-inner", type=float, default=45.0, help="Keyboard torus inner radius (default: 45)")
    g_kbd.add_argument("--keyboard-rotate-torus", type=int, default=0, help="Keyboard torus step rotation (default: 0)")
    g_kbd.add_argument("--keyboard-root", default="C", help="Primary top piano roll root key (default: C)")
    g_kbd.add_argument("--keyboard-extra-roots", nargs="*", default=["F#", "Bb"], help="Extra transposed piano rolls below primary (default: F# Bb)")
    g_kbd.add_argument("--no-keyboard-extra-roots", action="store_true", help="Show only the primary piano roll")
    g_kbd.add_argument("--keyboard-all-roots", action="store_true", help="Show all 12 chromatic roots per scale (forces 1 card/page)")
    g_kbd.add_argument("--keyboard-extra-height", type=float, default=35.0, help="Key height in px for extra transposed rolls (default: 35)")

    g_atl = parser.add_argument_group("Multi-Instrument 24-Fret Atlas Options (Before Back Cover)")
    g_atl.add_argument("--atlas", "--multi-instrument", dest="atlas", action="store_true",
                       help="Include 12-key Multi-Instrument 24-Fret Atlas (6-str, 8-str, 5-bass, 4-bass + keyboard) before back cover")
    g_atl.add_argument("--atlas-per-page", type=int, choices=[1, 2, 3, 4, 5], default=1,
                       help="Root-key entries per page in Atlas section (1=full vertical necks, 2-5=compact horizontal necks, default: 1)")
    g_atl.add_argument("--atlas-keys", nargs="+",
                       help="Filter Atlas to specific root keys (e.g. E A D); default is all 12 chromatic keys")

    g_trn = parser.add_argument_group("Scale Transition & Modulation Guide Options (Part 2)")
    g_trn.add_argument("--transitions", action="store_true",
                       help="Append Part 2 Scale Transition & Modulation Guide (Playbook + 48-Scale Map) before back cover")
    g_trn.add_argument("--transitions-only", action="store_true",
                       help="Render only the Scale Transition & Modulation Guide (plus covers if --book is passed)")

    return parser.parse_args()


def main():
    args = parse_args()

    if args.list_scales:
        for i, sc in enumerate(SCALES, 1):
            print(f"{i:2d}. {sc['name']} [{sc['part']}] — {sc['degrees']} ({sc['steps']})")
        return

    if args.list_themes:
        for k, v in THEMES.items():
            print(f"  {k:15s} : {v['desc']}")
        return

    if args.book:
        args.cover = True
        args.back_cover = True
    if args.no_cover:
        args.cover = False
    if args.no_back_cover:
        args.back_cover = False

    if args.keyboard_all_roots:
        args.per_page = 1

    selected = list(SCALES)
    if args.part:
        p_terms = [p.lower() for p in args.part]
        selected = [s for s in selected if any(t in s["part"].lower() for t in p_terms)]
    if args.scale:
        s_terms = [x.lower() for x in args.scale]
        selected = [s for s in selected if any(t in s["name"].lower() for t in s_terms)]
    if args.highlight is None:
        args.highlight = [] if args.no_highlight else list(DEFAULT_SESSION_HIGHLIGHTS)
    if args.only_highlighted:
        selected = [s for s in selected if is_scale_highlighted(s["name"], args.highlight)]

    if not selected:
        raise SystemExit("No scales matched your filter criteria.")

    if args.genesis_asm:
        _wb = getattr(args, "wopn_bank", None) or ("__NONE__" if getattr(args, "cc0_instruments", True) else None)
        export_genesis_asm(
            selected,
            args.genesis_asm,
            allow_album=not getattr(args, "no_album", False),
            wopn_bank=_wb,
            scl_file=getattr(args, "scl_file", None),
        )
        return

    theme_cfg = THEMES[args.theme]
    if not hasattr(args, 'back_color'): setattr(args, 'back_color', None)
    if not hasattr(args, 'back_cover'): setattr(args, 'back_cover', None)
    if not hasattr(args, 'back_graphic_pos'): setattr(args, 'back_graphic_pos', None)
    if not hasattr(args, 'back_keyboard_root'): setattr(args, 'back_keyboard_root', None)
    if not hasattr(args, 'back_layout'): setattr(args, 'back_layout', None)
    if not hasattr(args, 'back_rotate'): setattr(args, 'back_rotate', None)
    if not hasattr(args, 'back_scale'): setattr(args, 'back_scale', None)
    if not hasattr(args, 'back_style'): setattr(args, 'back_style', None)
    if not hasattr(args, 'back_theme'): setattr(args, 'back_theme', None)
    if not hasattr(args, 'book'): setattr(args, 'book', None)
    if not hasattr(args, 'cover'): setattr(args, 'cover', None)
    if not hasattr(args, 'cover_color'): setattr(args, 'cover_color', None)
    if not hasattr(args, 'cover_font'): setattr(args, 'cover_font', None)
    if not hasattr(args, 'cover_font_family'): setattr(args, 'cover_font_family', None)
    if not hasattr(args, 'cover_font_file'): setattr(args, 'cover_font_file', None)
    if not hasattr(args, 'cover_font_scan_depth'): setattr(args, 'cover_font_scan_depth', 5)
    if not hasattr(args, 'cover_rotate'): setattr(args, 'cover_rotate', None)
    if not hasattr(args, 'cover_scale'): setattr(args, 'cover_scale', 'Diminished 7th')
    if not hasattr(args, 'cover_shape'): setattr(args, 'cover_shape', None)
    if not hasattr(args, 'cover_style'): setattr(args, 'cover_style', None)
    if not hasattr(args, 'cover_theme'): setattr(args, 'cover_theme', None)
    if not hasattr(args, 'covers_theme'): setattr(args, 'covers_theme', None)
    if not hasattr(args, 'extra_frets'): setattr(args, 'extra_frets', None)
    if not hasattr(args, 'genesis_asm'): setattr(args, 'genesis_asm', None)
    if not hasattr(args, 'guitar_torus_shape'): setattr(args, 'guitar_torus_shape', None)
    if not hasattr(args, 'highlight'): setattr(args, 'highlight', None)
    if not hasattr(args, 'highlight_badge'): setattr(args, 'highlight_badge', None)
    if not hasattr(args, 'highlight_color'): setattr(args, 'highlight_color', None)
    if not hasattr(args, 'highlight_side'): setattr(args, 'highlight_side', None)
    if not hasattr(args, 'instrument'): setattr(args, 'instrument', None)
    if not hasattr(args, 'keyboard_all_roots'): setattr(args, 'keyboard_all_roots', None)
    if not hasattr(args, 'keyboard_extra_height'): setattr(args, 'keyboard_extra_height', None)
    if not hasattr(args, 'keyboard_extra_roots'): setattr(args, 'keyboard_extra_roots', None)
    if not hasattr(args, 'keyboard_root'): setattr(args, 'keyboard_root', None)
    if not hasattr(args, 'keyboard_torus_inner'): setattr(args, 'keyboard_torus_inner', None)
    if not hasattr(args, 'list_scales'): setattr(args, 'list_scales', None)
    if not hasattr(args, 'list_themes'): setattr(args, 'list_themes', None)
    if not hasattr(args, 'no_back_cover'): setattr(args, 'no_back_cover', None)
    if not hasattr(args, 'no_cover'): setattr(args, 'no_cover', None)
    if not hasattr(args, 'no_inlays'): setattr(args, 'no_inlays', False)
    if not hasattr(args, 'no_keyboard_extra_roots'): setattr(args, 'no_keyboard_extra_roots', None)
    if not hasattr(args, 'no_numbers'): setattr(args, 'no_numbers', None)
    if not hasattr(args, 'no_nut'): setattr(args, 'no_nut', None)
    if not hasattr(args, 'no_root_dot'): setattr(args, 'no_root_dot', None)
    if not hasattr(args, 'nut_preset'): setattr(args, 'nut_preset', 'grey')
    if not hasattr(args, 'nut_style'): setattr(args, 'nut_style', 'outside')
    if not hasattr(args, 'only_highlighted'): setattr(args, 'only_highlighted', None)
    if not hasattr(args, 'output'): setattr(args, 'output', None)
    if not hasattr(args, 'part'): setattr(args, 'part', None)
    if not hasattr(args, 'per_page'): setattr(args, 'per_page', None)
    if not hasattr(args, 'root_shade'): setattr(args, 'root_shade', None)
    if not hasattr(args, 'root_shade_amount'): setattr(args, 'root_shade_amount', None)
    if not hasattr(args, 'rotate'): setattr(args, 'rotate', None)
    if not hasattr(args, 'rotate_labels'): setattr(args, 'rotate_labels', True)
    if not hasattr(args, 'scale'): setattr(args, 'scale', None)
    if not hasattr(args, 'subtitle'): setattr(args, 'subtitle', None)
    if not hasattr(args, 'svg'): setattr(args, 'svg', None)
    if not hasattr(args, 'svg_dir'): setattr(args, 'svg_dir', None)
    if not hasattr(args, 'theme'): setattr(args, 'theme', None)
    if not hasattr(args, 'title'): setattr(args, 'title', None)
    if not hasattr(args, 'torus_labels'): setattr(args, 'torus_labels', None)
    if not hasattr(args, 'torus_nut'): setattr(args, 'torus_nut', False)
    if not hasattr(args, 'zero_marker'): setattr(args, 'zero_marker', 'dot')
    if args.highlight is None:
        args.highlight = [] if args.no_highlight else list(DEFAULT_SESSION_HIGHLIGHTS)
    theme_cfg = dict(theme_cfg)
    theme_cfg.setdefault("stroke_w", theme_cfg.get("stroke_width", 1.6))
    ov = theme_cfg.get("active_override")
    theme_cfg.setdefault("override_colors", (ov, theme_cfg.get("off_default", "#FFFFFF")) if ov else None)
    if args.color:
        parts = args.color.split(":")
        theme_cfg["override_colors"] = (parts[0], parts[1] if len(parts) > 1 else theme_cfg.get("off_default", "#FFFFFF"))
    theme_cfg.setdefault("key_white_off", theme_cfg.get("off_default", "#FFFFFF"))
    theme_cfg.setdefault("key_black_off", theme_cfg.get("black_key_off", "#1E293B"))
    preset_colors = NUT_PRESETS.get(theme_cfg.get("nut_preset", "grey"), ["#64748B"])
    theme_cfg.setdefault("nut_color", preset_colors[0])
    torus_labels = None
    if args.torus_labels == "root":
        torus_labels = {1: "1"}
    elif args.torus_labels == "steps":
        torus_labels = {i: str(i) for i in range(12)}
    elif args.torus_labels == "intervals":
        torus_labels = {
            0: "R", 1: "b2", 2: "2", 3: "b3", 4: "3", 5: "4",
            6: "b5", 7: "5", 8: "b6", 9: "6", 10: "b7", 11: "7"
        }

    if args.svg:
        os.makedirs(args.svg_dir, exist_ok=True)
        for idx, sc in enumerate(selected, 1):
            on_c, off_c = theme_cfg["override_colors"] if theme_cfg["override_colors"] else (sc["on"], sc["off"])
            slug = "".join(c.lower() if c.isalnum() else "_" for c in sc["name"]).strip("_")
            t_svg = make_torus_svg(
                sc["pcs"], on_c, off_c, theme_cfg["stroke"], theme_cfg["stroke_w"],
                theme_cfg["text_muted"], rotate_steps=args.rotate,
                show_root_dot=not args.no_root_dot, torus_labels=torus_labels,
                show_nut=(not args.no_nut and args.torus_nut),
                nut_color=theme_cfg["nut_color"], root_shade_mode=args.root_shade,
                root_shade_amount=args.root_shade_amount, shape=args.guitar_torus_shape
            )
            with open(os.path.join(args.svg_dir, f"{idx:02d}_{slug}_torus.svg"), "w", encoding="utf-8") as f:
                f.write(t_svg)
        print(f"Exported {len(selected)} SVG files to {args.svg_dir}/")
        return

    if HTML is None:
        raise SystemExit("WeasyPrint is not installed. Install it or use --svg / --genesis-asm.")

    html_str = build_html(selected, theme_cfg, args, torus_labels)
    HTML(string=html_str).write_pdf(args.output)
    print(f"Generated {args.output} ({len(selected)} scales, theme={args.theme})")


if __name__ == "__main__":
    main()
