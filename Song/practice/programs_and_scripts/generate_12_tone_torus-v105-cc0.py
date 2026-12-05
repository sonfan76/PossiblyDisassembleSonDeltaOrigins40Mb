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
    p5_pg, p6_pg, p7_pg = _part_pg("Part 5:"), _part_pg("Part 6:"), _part_pg("Part 7:")
    kb_tag = f" &bull; Keyboard (p. {k_start})" if k_start else ""
    atl_tag = f" (p. {a_start})" if a_start else ""
    trn_tag = f" (p. {t_start})" if t_start else ""
    prog_name = os.path.basename(__file__)
    cli_flags = "--book" + (" --atlas" if a_start else "") + (" --transitions" if t_start else "")

    if args.back_style == "grimoire":
        extra_cells = []
        if k_start:
            extra_cells.append(f"<strong>Synth / Piano Loops:</strong> 48 Scales (p. {k_start})")
        if a_start:
            extra_cells.append(f"<strong>24-Fret Multi-Instrument Atlas:</strong> 12 Keys{atl_tag}")
        if t_start:
            extra_cells.append(f"<strong>Scale Transition Guide:</strong> 16 Recipes{trn_tag}")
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
                    <td>{first_extra}</td>
                </tr>
                {"".join(extra_rows[1:])}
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
                                <li><strong>Part 7:</strong> Baroque &amp; Cathedral Arpeggios (6){p7_pg}{kb_tag}</li>
                                {('<li><strong>Part 8:</strong> 12-Key 24-Fret Atlas' + atl_tag + '</li>') if a_start else ""}
                                {('<li><strong>Part 9:</strong> Scale Transition Guide' + trn_tag + '</li>') if t_start else ""}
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
]


def _compute_scale_transitions(sc, all_scales):
    src_pcs = set(sc["pcs"])
    src_name = sc["name"]
    results = []

    best_parallel, best_par_score = None, (-1, 99)
    for cand in all_scales:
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
        for cand in all_scales:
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
            for cand in all_scales:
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
# === BEGIN SEGA GENESIS / MEGA DRIVE ROM GENERATOR (DO NOT TOUCH PDF/BOOK CODE ABOVE) ===
# Modular 68000 Assembly Exporter for:
#   1) 48-Scale 12-Tone Torus & Fretboard/Keyboard Visualizer ([GTR] & [PNO] Modes)
#   2) 35-Track M68K Free the Software 9-Voice Album Jukebox ([ALB] Mode)
# Hardware Targets: Motorola 68000 + Yamaha YM2612 (6 FM / DAC) + TI SN76489 PSG + VDP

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
                out = [
                    "    ; Optional External WOPN2 FM Bank loaded from " + _os.path.basename(p),
                ]
                for idx in range(128):
                    inst = data[pos : pos + sz]; pos += sz
                    raw = inst[:32].split(b"\x00")[0].decode("ascii", "ignore")
                    nm = "".join(c for c in raw if 32 <= ord(c) <= 126 and c not in ('"', "'", "\\")).strip() or f"GM_{idx:03d}"
                    ops = [bytearray(inst[39 + i * 7 : 39 + (i + 1) * 7]) for i in range(4)]
                    alg = inst[37] & 0x07
                    carriers = (3,) if alg < 4 else ((1, 3) if alg == 4 else ((1, 2, 3) if alg < 7 else (0, 1, 2, 3)))
                    for ci in carriers:
                        if (ops[ci][1] & 0x7F) < 0x10:
                            ops[ci][1] = (ops[ci][1] & 0x80) | 0x10
                    rb = [ops[oi][ri] for ri in range(6) for oi in (0, 2, 1, 3)] + [inst[37] & 0x3F, 0xC0 | (inst[38] & 0x37)]
                    out.append(f"    ; INST {128 + idx:03d} (GM {idx:03d}): {nm}")
                    out.append("    dc.b " + ",".join(f"${x:02X}" for x in rb[:12]))
                    out.append("    dc.b " + ",".join(f"${x:02X}" for x in rb[12:]))
                return out
    return None

def export_genesis_asm(scales, asm_path, allow_album=True, wopn_bank=None):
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
        "; Build: vasmm68k_mot -Fbin -o 12_tone_torus_v105.bin 12_tone_torus_v105.asm",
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
        "    move.l  #$FFFFFFFF,RAM_SLIDE_CUR",
        "    move.l  #$FFFFFFFF,RAM_SLIDE_CUR+4",
        "    move.w  #$FFFF,RAM_SLIDE_CUR+8",
        "    move.l  #$FFFFFFFF,RAM_POLY_BTNS",
        "    move.w  #$FFFF,RAM_POLY_BTNS+4",
        "    move.l  #$FFFFFFFF,RAM_POLY_PCS",
        "    move.w  #$FFFF,RAM_POLY_PCS+4",
        "    bsr.w   InitVDP",
        "    bsr.w   InitYM2612",
        "    bsr.w   SilencePSG",
        "    bsr.w   LoadTiles",
        "    bsr.w   ApplyPalette",
        "    bsr.w   DrawScreen",
        "    clr.w   RAM_VBL_CNT",
        "    move.w  #$2000,sr",
        "",
        "MainLoop:",
        "    bsr.w   WaitVBlankAndPumpDAC",
        "    bsr.w   ReadJoypad",
        "    tst.w   RAM_PLAYING",
        "    beq.w   .CheckInput",
        "    bsr.w   UpdatePitchSlides",
        "    bsr.w   TickAlbumPlayer",
        ".CheckInput:",
        "    cmpi.w  #2,RAM_MODE",
        "    beq.w   .DoJukeChk",
        "    cmpi.w  #1,RAM_ARTIC_MODE",
        "    bne.w   .NoLiveSlide",
        "    tst.w   RAM_PLAYING",
        "    bne.w   .NoLiveSlide",
        "    bsr.w   UpdatePitchSlides",
        ".NoLiveSlide:",
        "    bsr.w   UpdateLiveJamDrum",
        "    bsr.w   UpdateDelayPedal",
        "    bsr.w   UpdateLiveScaleSynth",
        "    move.w  RAM_PAD_NEW,d2",
        "    bra.w   .ScaleInputStart",
        ".DoJukeChk:",
        "    move.w  RAM_PAD_NEW,d2",
        "    beq.w   MainLoop",
        "    bra.w   .JukeboxInput",
        ".ScaleInputStart:",
        "",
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
        "    move.w  RAM_INST_IDX,d0",
        "    move.w  RAM_LIVE_OCT,d1",
        "    tst.w   RAM_MODE",
        "    bne.w   .SavePnoInst",
        "    move.w  d0,RAM_GTR_INST",
        "    move.w  d1,RAM_GTR_OCT",
        "    bra.w   .DoModeInc",
        ".SavePnoInst:",
        "    move.w  d0,RAM_PNO_INST",
        "    move.w  d1,RAM_PNO_OCT",
        ".DoModeInc:",
        "    addq.w  #1,RAM_MODE",
        "    cmpi.w  #2,RAM_MODE",
        "    blt.w   .SyncInst",
        "    moveq   #ALBUM_COUNT,d0",
        "    bne.w   .EnterAlb",
        "    clr.w   RAM_MODE",
        ".SyncInst:",
        "    tst.w   RAM_MODE",
        "    bne.w   .LoadPnoInst",
        "    move.w  RAM_GTR_INST,RAM_INST_IDX",
        "    move.w  RAM_GTR_OCT,RAM_LIVE_OCT",
        "    bra.w   .SRedraw",
        ".LoadPnoInst:",
        "    move.w  RAM_PNO_INST,RAM_INST_IDX",
        "    move.w  RAM_PNO_OCT,RAM_LIVE_OCT",
        "    bra.w   .SRedraw",
        ".EnterAlb:",
        "    bsr.w   LoadTrackMeta",
        "    bra.w   .SRedraw",
        ".ChkAHold:",
        "    btst    #6,RAM_PAD_CUR+1",
        "    beq.w   .NoACombo",
        "    btst    #2,d2",
        "    beq.w   .AChkR",
        "    move.w  #1,RAM_A_USED",
        "    subq.w  #1,RAM_INST_IDX",
        "    bpl.w   .SRedraw",
        "    move.w  #31,RAM_INST_IDX",
        "    bra.w   .SRedraw",
        ".AChkR:",
        "    btst    #3,d2",
        "    beq.w   .AChkB",
        "    move.w  #1,RAM_A_USED",
        "    addq.w  #1,RAM_INST_IDX",
        "    cmpi.w  #32,RAM_INST_IDX",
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
        "    bsr.w   AdvanceRootKey12",
        "    bra.w   .SRedraw",
        ".NoACombo:",
        "    tst.w   RAM_PB_IDX",
        "    bpl.w   .PlaybookInput",
        "    btst    #2,d2",
        "    beq.w   .SNoLeft",
        "    subq.w  #1,RAM_SCALE_IDX",
        "    bpl.w   .SRedraw",
        "    move.w  #SCALE_COUNT-1,RAM_SCALE_IDX",
        "    bra.w   .SRedraw",
        ".SNoLeft:",
        "    btst    #3,d2",
        "    beq.w   .SNoRight",
        "    addq.w  #1,RAM_SCALE_IDX",
        "    cmpi.w  #SCALE_COUNT,RAM_SCALE_IDX",
        "    blt.w   .SRedraw",
        "    clr.w   RAM_SCALE_IDX",
        "    bra.w   .SRedraw",
        ".SNoRight:",
        "    tst.w   RAM_VIB_HELD",
        "    bne.w   .SNoDown",
        "    btst    #0,d2",
        "    beq.w   .SNoUp",
        "    move.w  RAM_SCALE_IDX,d0",
        "    subq.w  #7,d0",
        "    bpl.w   .SSetU",
        "    move.w  #PLAYBOOK_COUNT-1,RAM_PB_IDX",
        "    clr.w   RAM_PB_STAGE",
        "    move.w  RAM_KEY_ROOT,RAM_PB_BASE",
        "    bsr.w   ApplyPlaybookStage",
        "    bra.w   .SRedraw",
        ".SSetU:",
        "    move.w  d0,RAM_SCALE_IDX",
        "    bra.w   .SRedraw",
        ".SNoUp:",
        "    btst    #1,d2",
        "    beq.w   .SNoDown",
        "    move.w  RAM_SCALE_IDX,d0",
        "    addq.w  #7,d0",
        "    cmpi.w  #SCALE_COUNT,d0",
        "    blt.w   .SSetD",
        "    clr.w   RAM_PB_IDX",
        "    clr.w   RAM_PB_STAGE",
        "    move.w  RAM_KEY_ROOT,RAM_PB_BASE",
        "    bsr.w   ApplyPlaybookStage",
        "    bra.w   .SRedraw",
        ".SSetD:",
        "    move.w  d0,RAM_SCALE_IDX",
        "    bra.w   .SRedraw",
        ".PlaybookInput:",
        "    move.w  RAM_PB_IDX,d0",
        "    mulu.w  #168,d0",
        "    lea     PlaybookTable(pc),a0",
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
        "    tst.w   RAM_VIB_HELD",
        "    bne.w   .SNoDown",
        "    btst    #0,d2               ; Up: Prev Recipe (exits to Scale 48 at top)",
        "    beq.w   .PBNoUp",
        "    subq.w  #1,RAM_PB_IDX",
        "    bpl.w   .PBResetStg",
        "    move.w  #$FFFF,RAM_PB_IDX",
        "    move.w  RAM_PB_BASE,RAM_KEY_ROOT",
        "    move.w  #SCALE_COUNT-1,RAM_SCALE_IDX",
        "    bra.w   .SRedraw",
        ".PBNoUp:",
        "    btst    #1,d2               ; Down: Next Recipe (exits to Scale 01 at bottom)",
        "    beq.w   .SNoDown",
        "    addq.w  #1,RAM_PB_IDX",
        "    cmpi.w  #PLAYBOOK_COUNT,RAM_PB_IDX",
        "    blt.w   .PBResetStg",
        "    move.w  #$FFFF,RAM_PB_IDX",
        "    move.w  RAM_PB_BASE,RAM_KEY_ROOT",
        "    clr.w   RAM_SCALE_IDX",
        "    bra.w   .SRedraw",
        ".PBResetStg:",
        "    clr.w   RAM_PB_STAGE",
        ".PBApply:",
        "    bsr.w   ApplyPlaybookStage",
        "    bra.w   .SRedraw",
        ".SNoDown:",
        ".SNoA:",
        "    btst    #4,d2               ; Button B: Root Key (or Bend Up when holding notes)",
        "    beq.w   .SNoB",
        "    tst.w   RAM_ACTIVE_MASK",
        "    bne.w   .SNoB",
        "    bsr.w   AdvanceRootKey12",
        "    bra.w   .SRedraw",
        ".SNoB:",
        "    btst    #5,d2               ; Button C: Color (or Dive-Bomb when holding notes)",
        "    beq.w   .SNoC",
        "    tst.w   RAM_ACTIVE_MASK",
        "    bne.w   .SNoC",
        "    addq.w  #1,RAM_PAL_IDX",
        "    andi.w  #3,RAM_PAL_IDX",
        "    bsr.w   ApplyPalette",
        "    bra.w   .SRedraw",
        ".SNoC:",
        "    btst    #7,d2               ; Start: Audition Scale on YM2612",
        "    beq.w   MainLoop",
        "    bsr.w   PlayScale",
        ".SRedraw:",
        "    bsr.w   SyncModeSlots",
        "    bsr.w   DrawScreen",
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
        "    addq.w  #1,RAM_TUNING_IDX",
        "    andi.w  #3,RAM_TUNING_IDX",
        "    bsr.w   DrawScreen",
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
        "    bsr.w   StopAlbum",
        "    clr.w   RAM_MODE",
        "    move.w  RAM_GTR_INST,RAM_INST_IDX",
        "    move.w  RAM_GTR_OCT,RAM_LIVE_OCT",
        "    move.w  #1,RAM_A_USED       ; Prevent Button A release from double-stepping [GTR]->[PNO]",
        "    bsr.w   DrawScreen",
        "    bra.w   MainLoop",
        ".JNoA:",
        "    btst    #4,d2               ; Button B: Transpose Song Key (6-Key Musical Cycle)",
        "    beq.w   .JNoB",
        "    lea     SixKeyNext(pc),a0",
        "    move.w  RAM_KEY_ROOT,d0",
        "    clr.w   d1",
        "    move.b  (a0,d0.w),d1",
        "    move.w  d1,RAM_KEY_ROOT",
        "    bra.w   .JRedraw",
        ".JNoB:",
        "    btst    #5,d2               ; Button C: Color Palette",
        "    beq.w   .JNoC",
        "    addq.w  #1,RAM_PAL_IDX",
        "    andi.w  #3,RAM_PAL_IDX",
        "    bsr.w   ApplyPalette",
        "    bra.w   .JRedraw",
        ".JNoC:",
        "    btst    #7,d2               ; Start: Play / Stop Transcribed Song",
        "    beq.w   MainLoop",
        "    tst.w   RAM_PLAYING",
        "    beq.w   .JStartPlay",
        "    bsr.w   StopAlbum",
        "    bra.w   .JRedraw",
        ".JStartPlay:",
        "    bsr.w   StartAlbumTrack",
        "    bra.w   MainLoop",
        ".JSwitchTrk:",
        "    bsr.w   LoadTrackMeta",
        "    tst.w   RAM_PLAYING",
        "    beq.w   .JRedraw",
        "    bsr.w   StartAlbumTrack",
        "    bra.w   MainLoop",
        ".JRedraw:",
        "    bsr.w   DrawScreen",
        "    bra.w   MainLoop",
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
        "    lea     SixKeyNext(pc),a0",
        "    move.w  RAM_KEY_ROOT,d0",
        "    clr.w   d1",
        "    move.b  (a0,d0.w),d1",
        "    move.w  d1,RAM_KEY_ROOT",
        "    rts",
        ".AdvPBBase:",
        "    addq.w  #1,RAM_PB_BASE        ; Step modulation anchor root by +1 semitone (0..11)",
        "    cmpi.w  #12,RAM_PB_BASE",
        "    blt.w   .PBBaseOK",
        "    clr.w   RAM_PB_BASE",
        ".PBBaseOK:",
        "    bsr.w   ApplyPlaybookStage      ; Recompute active stage scale & transposed RAM_KEY_ROOT",
        "    rts",
        "SixKeyNext:   dc.b 6,6,9,2,6,6,10,6,10,0,3,0 ; C(0)->F#(6)->Bb(10)->Eb(3)->D(2)->A(9)->C(0)",
        "",
        "ApplyPlaybookStage:",
        "    move.w  RAM_PB_IDX,d0",
        "    bmi.w   .PBDone",
        "    mulu.w  #168,d0",
        "    lea     PlaybookTable(pc),a0",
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
        "    bsr.w   ApplyPalette",
        ".NoAlbMeta:",
        "    rts",
        "",
        "StartAlbumTrack:",
        "    moveq   #ALBUM_COUNT,d0",
        "    beq.w   .NoAlbStart",
        "    bsr.w   StopAlbum",
        "    bsr.w   LoadTrackMeta",
        "    move.w  RAM_TRACK_IDX,d0",
        "    mulu.w  #70,d0",
        "    lea     AlbumTable,a0",
        "    adda.w  d0,a0",
        "    ; Load Ch1 (Lead 1) & Ch2 (Detuned Twin-Lead) on YM2612 Bank 0",
        "    clr.w   d0",
        "    move.b  3(a0),d0            ; p1 = Lead patch",
        "    moveq   #0,d1               ; Bank 0 Ch 1",
        "    bsr.w   LoadFMPatch0",
        "    clr.w   d0",
        "    move.b  3(a0),d0            ; p1 = Twin-Lead patch",
        "    moveq   #1,d1               ; Bank 0 Ch 2",
        "    bsr.w   LoadFMPatch0",
        "    ; Load Ch3 (Rhythm Guitar / Brass / Organ) on YM2612 Bank 0",
        "    clr.w   d0",
        "    move.b  4(a0),d0            ; p2 = Rhythm patch",
        "    moveq   #2,d1               ; Bank 0 Ch 3",
        "    bsr.w   LoadFMPatch0",
        "    ; Load Ch4 (Slap/Pick Bass) & Ch5 (Sub-Octave Moog) on YM2612 Bank 1",
        "    clr.w   d0",
        "    move.b  5(a0),d0            ; p3 = Bass patch",
        "    moveq   #0,d1               ; Bank 1 Ch 4",
        "    bsr.w   LoadFMPatch1",
        "    moveq   #9,d0               ; Patch 9 = Sub-Octave Moog Bass",
        "    moveq   #1,d1               ; Bank 1 Ch 5",
        "    bsr.w   LoadFMPatch1",
        "    ; Enable YM2612 Ch6 8-Bit PCM DAC output ($2B = $80)",
        "    move.b  #$2B,d0",
        "    move.b  #$80,d1",
        "    bsr.w   YMWrite0",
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
        "    move.w  #$FFFF,RAM_LEAD_PC",
        "    ; Key Off all 5 FM melody/rhythm/bass channels (Bank 0: 0,1,2 | Bank 1: 4,5)",
        "    move.b  #$28,d0",
        "    move.b  #$00,d1",
        "    bsr.w   YMWrite0",
        "    move.b  #$01,d1",
        "    bsr.w   YMWrite0",
        "    move.b  #$02,d1",
        "    bsr.w   YMWrite0",
        "    move.b  #$04,d1",
        "    bsr.w   YMWrite0",
        "    move.b  #$05,d1",
        "    bsr.w   YMWrite0",
        "    bsr.w   SilencePSG",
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
        "    bsr.w   YMWrite0",
        "    move.b  #$44,d0",
        "    add.b   1(sp),d0",
        "    bsr.w   YMWrite0",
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
        "    bsr.w   TriggerFMNote0",
        "    moveq   #1,d7",
        "    bra.w   .EvLoop",
        ".EvBassOn:",
        "    bsr.w   TriggerBassPair1",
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
        "    bsr.w   TriggerFMNote0",
        "    moveq   #1,d7",
        "    bra.w   .EvLoop",
        ".EvBassOff:",
        "    bsr.w   TriggerBassPair1",
        "    moveq   #1,d7",
        "    bra.w   .EvLoop",
        ".EvDrum:",
        "    clr.w   d4",
        "    move.b  (a1)+,d4",
        "    bsr.w   StartDACDrum",
        "    bra.w   .EvLoop",
        ".EvWait:",
        "    bne.w   .EvSaveWait",
        "    moveq   #1,d0",
        ".EvSaveWait:",
        "    move.w  d0,RAM_TICK_CNT",
        "    move.l  a1,RAM_SONG_PTR",
        "    tst.w   d7",
        "    beq.w   .TickDone",
        "    bsr.w   DrawScreen",
        "    bra.w   .TickDone",
        ".EvEndTrack:",
        "    move.w  RAM_TRACK_IDX,d0",
        "    lsl.w   #2,d0",
        "    lea     AlbumPtrs,a0",
        "    move.l  (a0,d0.w),RAM_SONG_PTR",
        "    move.w  #1,RAM_TICK_CNT",
        "    clr.w   RAM_ACTIVE_MASK",
        "    move.w  #$FFFF,RAM_LEAD_PC",
        "    bsr.w   DrawScreen",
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
        "    lea     PSGToneTables(pc),a5",
        "    move.w  RAM_TUNING_IDX,d1",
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
        "    bsr.w   WriteVoicePitch",
        ".NextSlide:",
        "    addq.w  #2,d6",
        "    cmpi.w  #10,d6",
        "    blt.w   .SlideLoop",
        "    tst.w   RAM_PLAYING",
        "    bne.w   .SlDone",
        "    bsr.w   UpdateLivePSGLayer    ; Track [LEGA] portamento pitch slides on PSG",
        ".SlDone:",
        "    rts",
        "",
        "WriteVoicePitch:",
        "    cmpi.w  #3,d5",
        "    bge.w   .WvpNoB",
        "    tst.w   RAM_PLAYING",
        "    bne.w   .WvpNoB",
        "    add.w   RAM_BEND_OFFSET,d4",
        "    bpl.w   .WvpNoB",
        "    clr.w   d4",
        ".WvpNoB:",
        "    move.w  d4,d0",
        "    lsr.w   #4,d0",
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
        "    lea     FNumTables(pc),a5",
        "    move.w  d1,-(sp)",
        "    move.w  RAM_TUNING_IDX,d1",
        "    mulu.w  #26,d1",
        "    adda.w  d1,a5",
        "    move.w  (sp)+,d1",
        "    add.w   d0,d0",
        "    move.w  (a5,d0.w),d3",
        "    move.w  2(a5,d0.w),d0",
        "    sub.w   d3,d0",
        "    mulu.w  d1,d0",
        "    lsr.w   #4,d0",
        "    add.w   d0,d3",
        "    add.w   d7,d3",
        "    nop",
        "    lsl.w   #3,d2",
        "    move.w  d3,d1",
        "    lsr.w   #8,d1",
        "    or.b    d2,d1",
        "    cmpi.w  #3,d5",
        "    bge.w   .Bank1Pitch",
        "    move.b  #$A4,d0",
        "    add.b   d5,d0",
        "    bsr.w   YMWrite0",
        "    move.b  #$A0,d0",
        "    add.b   d5,d0",
        "    move.b  d3,d1",
        "    bsr.w   YMWrite0",
        "    rts",
        ".Bank1Pitch:",
        "    subq.w  #3,d5",
        "    move.b  #$A4,d0",
        "    add.b   d5,d0",
        "    bsr.w   YMWrite1",
        "    move.b  #$A0,d0",
        "    add.b   d5,d0",
        "    move.b  d3,d1",
        "    bsr.w   YMWrite1",
        "    rts",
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
        "    bsr.w   YMWrite0",
        "    tst.w   d6",
        "    beq.w   .TFM0Done",
        "    move.b  #$9F,PSG_PORT",
        "    bra.w   .TFM0Done",
        ".NotRest0:",
        "    move.w  RAM_KEY_ROOT,d1",
        "    lea     RootShifts(pc),a5",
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
        "    bsr.w   YMWrite0",
        "    move.w  (sp)+,d0",
        "    move.w  d3,d4",
        "    bsr.w   WriteVoicePitch",
        "    move.b  #$28,d0",
        "    move.b  #$F0,d1",
        "    or.b    d5,d1",
        "    bsr.w   YMWrite0",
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
        "    bsr.w   YMWrite0",
        "    move.b  #$28,d0",
        "    move.b  #$05,d1",
        "    bsr.w   YMWrite0",
        "    bra.w   .BassDone",
        ".NotBassRest:",
        "    move.w  RAM_KEY_ROOT,d0",
        "    lea     RootShifts(pc),a5",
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
        "    bsr.w   YMWrite0",
        "    move.b  #$28,d0",
        "    move.b  #$05,d1",
        "    bsr.w   YMWrite0",
        "    move.w  d3,6(a2)",
        "    move.w  d6,8(a2)",
        "    move.w  d3,d4",
        "    moveq   #3,d5",
        "    clr.w   d7",
        "    bsr.w   WriteVoicePitch",
        "    move.w  d6,d4",
        "    moveq   #4,d5",
        "    moveq   #2,d7",
        "    bsr.w   WriteVoicePitch",
        "    move.b  #$28,d0",
        "    move.b  #$F4,d1",
        "    bsr.w   YMWrite0",
        "    move.b  #$28,d0",
        "    move.b  #$F5,d1",
        "    bsr.w   YMWrite0",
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
        "    lea     DACKickPCM(pc),a2",
        "    cmpi.w  #1,d4",
        "    beq.w   .SetPtr",
        "    move.b  #$E5,PSG_PORT",
        "    move.b  #$F6,PSG_PORT",
        "    lea     DACSnarePCM(pc),a2",
        ".SetPtr:",
        "    move.l  a2,RAM_DAC_PTR",
        "    move.w  #1024,RAM_DAC_REM     ; 1024-byte (65ms @ 15.7kHz) 808 kick/snare",
        ".ArmDone:",
        "    rts",
        "",
        "; ----------------------------------------------------------------------------",
        "; SECTION 4: SCALE AUDITIONER, DUAL-BANK YM2612 WRITERS & 12-PATCH FM BANK",
        "; ----------------------------------------------------------------------------",
        "PlayScale:",
        "    bsr.w   StopAlbum",
        "    move.b  #$2B,d0",
        "    move.b  #$00,d1             ; Disable DAC mode for Scale audition",
        "    bsr.w   YMWrite0",
        "    move.w  RAM_INST_IDX,d0",
        "    moveq   #0,d1",
        "    bsr.w   LoadFMPatch0",
        "    move.w  RAM_SCALE_IDX,d0",
        "    lsl.w   #6,d0",
        "    lea     ScaleTable(pc),a0",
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
        "    bsr.w   YMWrite0",
        "    clr.w   d4",
        "    move.b  (a4,d6.w),d4",
        "    move.w  RAM_KEY_ROOT,d0",
        "    lea     RootShifts(pc),a0",
        "    clr.w   d1",
        "    move.b  (a0,d0.w),d1",
        "    add.w   d1,d4",
        "    move.w  #4,d2",
        "    cmpi.w  #12,d4",
        "    blt.w   .OctOK",
        "    subi.w  #12,d4",
        "    addq.w  #1,d2",
        ".OctOK:",
        "    lea     FNumTables(pc),a0",
        "    move.w  RAM_TUNING_IDX,d1",
        "    mulu.w  #26,d1",
        "    adda.w  d1,a0",
        "    add.w   d4,d4",
        "    move.w  (a0,d4.w),d3",
        "    lsl.w   #3,d2",
        "    move.w  d3,d1",
        "    lsr.w   #8,d1",
        "    or.b    d2,d1",
        "    move.b  #$A4,d0",
        "    bsr.w   YMWrite0",
        "    move.b  #$A0,d0",
        "    move.b  d3,d1",
        "    bsr.w   YMWrite0",
        "    move.b  #$28,d0",
        "    move.b  #$F0,d1",
        "    bsr.w   YMWrite0",
        "    clr.w   d0",
        "    move.b  (a4,d6.w),d0",
        "    cmpi.w  #12,d0",
        "    blt.w   .LitOK",
        "    subi.w  #12,d0",
        ".LitOK:",
        "    move.w  d0,RAM_LEAD_PC",
        "    move.w  d6,-(sp)",
        "    bsr.w   DrawScreen",
        "    move.w  (sp)+,d6",
        "    lea     RAM_NOTE_BUF,a4",
        "    moveq   #10,d7",
        ".HoldFrame:",
        "    bsr.w   WaitVBlankAndPumpDAC",
        "    bsr.w   ReadJoypad",
        "    tst.w   RAM_PAD_NEW",
        "    bne.w   .PlayAbort",
        "    dbf     d7,.HoldFrame",
        "    addq.w  #1,d6",
        "    bra.w   .PlayStep",
        ".PlayAbort:",
        "    move.b  #$28,d0",
        "    move.b  #$00,d1",
        "    bsr.w   YMWrite0",
        "    move.w  #$FFFF,RAM_LEAD_PC",
        "    rts",
        ".PlayFinish:",
        "    move.b  #$28,d0",
        "    move.b  #$00,d1",
        "    bsr.w   YMWrite0",
        "    move.w  #$FFFF,RAM_LEAD_PC",
        "    rts",
        "",
        "InitYM2612:",
        "    move.b  #$22,d0",
        "    move.b  #$0B,d1             ; Hardware LFO vibrato (~5.5 Hz)",
        "    bsr.w   YMWrite0",
        "    move.b  #$27,d0",
        "    move.b  #$00,d1",
        "    bsr.w   YMWrite0",
        "    moveq   #0,d0",
        "    moveq   #0,d1",
        "    bsr.w   LoadFMPatch0",
        "    rts",
        "",
        "LoadFMPatch0:",
        "    move.w  d1,d4",
        "    mulu.w  #26,d0",
        "    lea     FMPatchBank(pc),a0",
        "    adda.w  d0,a0",
        "    lea     FMRegOffsets(pc),a1",
        "    moveq   #23,d2",
        ".Reg0Loop:",
        "    move.b  (a1)+,d0",
        "    add.b   d4,d0",
        "    move.b  (a0)+,d1",
        "    bsr.w   YMWrite0",
        "    dbf     d2,.Reg0Loop",
        "    move.b  #$B0,d0",
        "    add.b   d4,d0",
        "    move.b  (a0)+,d1",
        "    bsr.w   YMWrite0",
        "    move.b  #$B4,d0",
        "    add.b   d4,d0",
        "    move.b  (a0)+,d1",
        "    cmpi.b  #1,d4",
        "    bne.w   .Pan0OK",
        "    andi.b  #$7F,d1",
        ".Pan0OK:",
        "    bsr.w   YMWrite0",
        "    rts",
        "",
        "LoadFMPatch1:",
        "    move.w  d1,d4",
        "    mulu.w  #26,d0",
        "    lea     FMPatchBank(pc),a0",
        "    adda.w  d0,a0",
        "    lea     FMRegOffsets(pc),a1",
        "    moveq   #23,d2",
        ".Reg1Loop:",
        "    move.b  (a1)+,d0",
        "    add.b   d4,d0",
        "    move.b  (a0)+,d1",
        "    bsr.w   YMWrite1",
        "    dbf     d2,.Reg1Loop",
        "    move.b  #$B0,d0",
        "    add.b   d4,d0",
        "    move.b  (a0)+,d1",
        "    bsr.w   YMWrite1",
        "    move.b  #$B4,d0",
        "    add.b   d4,d0",
        "    move.b  (a0)+,d1",
        "    bsr.w   YMWrite1",
        "    rts",
        "",
        "YMWrite0:",
        "    btst    #7,YM_A0",
        "    bne.w   YMWrite0",
        "    move.b  d0,YM_A0",
        "    nop",
        "    nop",
        "    move.b  d1,YM_D0",
        ".Wait0:",
        "    btst    #7,YM_A0",
        "    bne.w   .Wait0",
        "    rts",
        "",
        "YMWrite1:",
        "    btst    #7,YM_A0",
        "    bne.w   YMWrite1",
        "    move.b  d0,YM_A1",
        "    nop",
        "    nop",
        "    move.b  d1,YM_D1",
        ".Wait1:",
        "    btst    #7,YM_A0",
        "    bne.w   .Wait1",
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
    ] + (["    dcb.b 96*26,$00 ; Reserved CC0 slots INST 32..127"] + _wopn_lines if (_wopn_lines := (None if wopn_bank == "__NONE__" else _load_optional_wopn_bank(wopn_bank))) else [
        "    ; No external .wopn bank loaded: INST 128..255 remapped to CC0 bank (0..31)",
    ]) + [
        "FNumTables:",
        "    ; 0: A=440 Hz Standard Concert Pitch",
        "    dc.w 644,681,722,765,810,858,910,964,1021,1081,1146,1214,1288",
        "    ; 1: A=432 Hz Verdi / Sabbath Warm Pitch (-31.8 cents)",
        "    dc.w 632,669,709,751,796,843,893,946,1003,1062,1125,1192,1265",
        "    ; 2: A=444 Hz Bright European Concert Pitch (+15.7 cents)",
        "    dc.w 650,688,729,772,818,866,918,973,1030,1091,1156,1225,1300",
        "    ; 3: A=415 Hz Historical Baroque Pitch (-100 cents)",
        "    dc.w 608,644,681,722,765,810,858,910,964,1021,1081,1146,1216",
        "PSGToneTables:",
        "    ; 0: A=440 Hz",
        "    dc.w 319,301,284,268,253,239,225,213,201,190,179,169",
        "    ; 1: A=432 Hz",
        "    dc.w 325,307,289,273,258,243,230,217,205,193,182,172",
        "    ; 2: A=444 Hz",
        "    dc.w 316,298,282,266,251,237,223,211,199,188,177,167",
        "    ; 3: A=415 Hz",
        "    dc.w 338,319,301,284,268,253,239,225,213,201,190,179",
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
        "; SECTION 6: NON-BLOCKING SCANLINE DAC PUMP, VDP GRAPHICS & TORUS VISUALIZER",
        "; ----------------------------------------------------------------------------",
        "WaitVBlankAndPumpDAC:",
        "    ; Streams 8-bit PCM drum samples via read-only HV counter ($C00009) without touching VDP_CTRL",
        "    clr.w   RAM_VBL_CNT             ; Always wait for a fresh 60 Hz VBlank edge",
        ".WaitNextFrame:",
        "    tst.w   RAM_VBL_CNT",
        "    bne.w   .GotFrame",
        "    tst.w   RAM_DAC_REM",
        "    beq.w   .WaitNextFrame",
        ".WaitHBLo:",
        "    tst.w   RAM_VBL_CNT",
        "    bne.w   .GotFrame",
        "    move.b  $C00009,d0              ; Read-only horizontal beam counter (never clears VDP IRQ)",
        "    bmi.w   .WaitHBLo",
        ".WaitHBHi:",
        "    tst.w   RAM_VBL_CNT",
        "    bne.w   .GotFrame",
        "    move.b  $C00009,d0",
        "    bpl.w   .WaitHBHi",
        "    movea.l RAM_DAC_PTR,a2",
        "    move.b  #$2A,d0",
        "    move.b  (a2)+,d1",
        "    bsr.w   YMWrite0",
        "    move.l  a2,RAM_DAC_PTR",
        "    subq.w  #1,RAM_DAC_REM",
        "    bne.w   .WaitNextFrame",
        "    move.b  #$FF,PSG_PORT",
        "    bra.w   .WaitNextFrame",
        ".GotFrame:",
        "    clr.w   RAM_VBL_CNT",
        "    rts",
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
        "    bsr.w   DrawScreen",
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
        "    bsr.w   DrawScreen",
        "    bra.w   .NoTuneChg",
        ".DoTuneChg:",
        "    addq.w  #1,RAM_TUNING_IDX",
        "    andi.w  #3,RAM_TUNING_IDX",
        "    bsr.w   UpdateLivePSGLayer    ; Re-sync PSG pitch to new concert Hz",
        "    bsr.w   DrawScreen",
        ".NoTuneChg:",
        "    tst.w   RAM_ACTIVE_MASK",
        "    beq.w   .ChkModeWhammy",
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
        "    bsr.w   RefreshLiveBend",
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
        "    bsr.w   YMWrite0",
        "    move.b  #$B4,d0",
        "    move.b  #$CE,d1",
        "    bsr.w   YMWrite0",
        "    move.b  #$B5,d0",
        "    move.b  #$CE,d1",
        "    bsr.w   YMWrite0",
        "    move.b  #$B6,d0",
        "    move.b  #$CE,d1",
        "    bsr.w   YMWrite0",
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
        "    bsr.w   RefreshLiveBend",
        "    bra.w   .VibDone",
        ".ChkVibRel:",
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
        "    bsr.w   RefreshLiveBend",
        ".NoBndClr:",
        "    tst.w   RAM_VIB_HELD",
        "    beq.w   .VibDone",
        "    clr.w   RAM_VIB_HELD",
        "    move.b  #$22,d0",
        "    move.b  #$0B,d1",
        "    bsr.w   YMWrite0",
        "    move.w  RAM_INST_IDX,d0",
        "    mulu.w  #26,d0",
        "    lea     FMPatchBank(pc),a0",
        "    adda.w  d0,a0",
        "    move.b  25(a0),d1",
        "    move.b  #$B4,d0",
        "    bsr.w   YMWrite0",
        "    move.b  #$B5,d0",
        "    bsr.w   YMWrite0",
        "    move.b  #$B6,d0",
        "    bsr.w   YMWrite0",
        ".VibDone:",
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
        "    btst    #2,d0",
        "    beq.w .NoArtL",
        "    bsr.w   .KillAllLive",
        "    subq.w  #1,RAM_ARTIC_MODE",
        "    bpl.w   .ArtRedraw",
        "    move.w  #8,RAM_ARTIC_MODE",
        "    bra.w   .ArtRedraw",
        ".NoArtL:",
        "    btst    #3,d0",
        "    beq.w   .BuildMask",
        "    bsr.w   .KillAllLive",
        "    addq.w  #1,RAM_ARTIC_MODE",
        "    cmpi.w  #9,RAM_ARTIC_MODE",
        "    blt.w   .ArtRedraw",
        "    clr.w   RAM_ARTIC_MODE",
        ".ArtRedraw:",
        "    bsr.w   SyncModeSlots",
        "    bsr.w   DrawScreen",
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
        "    beq.w   .DispatchArt",
        "    bset    #8,d4",
        "",
        ".DispatchArt:",
        "    move.w  RAM_ARTIC_MODE,d0",
        "    beq.w   .PolyMode",
        "    cmpi.w  #3,d0",
        "    beq.w   .DualMode",
        "    cmpi.w  #4,d0",
        "    beq.w   .DualMode",
        "    cmpi.w  #5,d0",
        "    beq.w   .PArpMode",
        "    cmpi.w  #6,d0",
        "    bge.w   .ArpMode",
        "    bra.w   .MonoArticMode",
        "",
        "; ----------------------------------------------------------------------------",
        "; MODE 0: 3-VOICE POLYPHONIC CHORDS (YM2612 Bank 0 Ch1, Ch2, Ch3)",
        "; ----------------------------------------------------------------------------",
        ".PolyMode:",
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
        "    bsr.w   YMWrite0",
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
        "    bsr.w   CalcScaleDegreePitch ; Returns d4 = pitch << 4, d1 = pitch class 0..11",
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
        "    bsr.w   YMWrite0",
        "    move.w  RAM_INST_IDX,d0",
        "    move.w  2(sp),d1            ; Load active patch into voice d5 (0, 1, or 2)",
        "    bsr.w   LoadFMPatch0",
        "    move.w  2(sp),d5",
        "    cmpi.w  #1,d5",
        "    bne.w   .NoCh2PanFix",
        "    move.w  RAM_INST_IDX,d0",
        "    mulu.w  #26,d0",
        "    lea     FMPatchBank(pc),a0",
        "    adda.w  d0,a0",
        "    move.b  25(a0),d1           ; Restore centered L+R stereo byte on Ch2",
        "    move.b  #$B5,d0",
        "    bsr.w   YMWrite0",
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
        "    bsr.w   WriteVoicePitch     ; Sets F-Num & Block for voice d5 using pitch d4",
        "    move.w  (sp)+,d7",
        "    move.w  (sp)+,d6",
        "    move.w  (sp)+,d5",
        "    move.b  #$28,d0",
        "    move.b  #$F0,d1",
        "    or.b    d5,d1               ; Key-On all 4 operators of voice d5",
        "    bsr.w   YMWrite0",
        "    moveq   #1,d7",
        ".AllocNext:",
        "    move.w  (sp),d4",
        "    addq.w  #1,d6",
        "    cmpi.w  #9,d6",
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
        "    bsr.w   UpdateLivePSGLayer",
        "    tst.w   d7",
        "    beq.w   .LiveDone",
        "    bsr.w   TriggerDelayPedal",
        "    tst.w   d7",
        "    beq.w   .LiveDone",
        "    bsr.w   DrawScreen",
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
        "    bsr.w   .KillAllLive",
        "    bsr.w   DrawScreen",
        "    rts",
        ".ArpHeld:",
        "    subq.w  #1,RAM_ARP_TIMER",
        "    bgt.w   .LiveDone",
        "    move.w  RAM_ARP_SPEED,d0",
        "    add.w   d0,d0",
        "    lea     ArpSpeedTable(pc),a0",
        "    move.w  (a0,d0.w),RAM_ARP_TIMER",
        "    lea     RAM_POLY_BTNS,a2",
        "    clr.w   d5                  ; Count of held notes (1..3)",
        "    moveq   #0,d6",
        ".ArpScan:",
        "    btst    d6,d4",
        "    beq.w   .ArpNextB",
        "    move.w  d5,d0",
        "    add.w   d0,d0",
        "    move.w  d6,(a2,d0.w)",
        "    addq.w  #1,d5",
        "    cmpi.w  #3,d5",
        "    bge.w   .ArpGotList",
        ".ArpNextB:",
        "    addq.w  #1,d6",
        "    cmpi.w  #9,d6",
        "    blt.w   .ArpScan",
        ".ArpGotList:",
        "    move.w  RAM_ARP_IDX,d0",
        "    cmp.w   d5,d0",
        "    blt.w   .ArpIdxOK",
        "    clr.w   d0",
        ".ArpIdxOK:",
        "    move.w  d0,d1",
        "    addq.w  #1,d1",
        "    cmp.w   d5,d1",
        "    blt.w   .ArpSaveNext",
        "    clr.w   d1",
        ".ArpSaveNext:",
        "    move.w  d1,RAM_ARP_IDX",
        "    add.w   d0,d0",
        "    move.w  (a2,d0.w),d6        ; Button index to sound on this arp tick",
        "    move.w  d6,RAM_LIVE_BTN",
        "    cmpi.w  #6,RAM_ARTIC_MODE",
        "    beq.w   .DArpTrig",
        "    cmpi.w  #7,RAM_ARTIC_MODE",
        "    beq.w   .DoHarmTrig",
        "    bsr.w   CalcScaleDegreePitch",
        "    move.w  d1,RAM_LEAD_PC",
        "    clr.w   d2",
        "    bset    d1,d2",
        "    move.w  d2,RAM_ACTIVE_MASK",
        "    move.w  d4,RAM_SLIDE_CUR",
        "    move.w  d4,-(sp)",
        "    move.b  #$28,d0",
        "    move.b  #$00,d1",
        "    bsr.w   YMWrite0",
        "    move.w  RAM_INST_IDX,d0",
        "    moveq   #0,d1",
        "    bsr.w   LoadFMPatch0",
        "    move.w  (sp)+,d4",
        "    moveq   #0,d5",
        "    clr.w   d7",
        "    bsr.w   WriteVoicePitch",
        "    move.b  #$28,d0",
        "    move.b  #$F0,d1",
        "    bsr.w   YMWrite0",
        "    bsr.w   UpdateLivePSGLayer",
        "    bsr.w   TriggerDelayPedal",
        "    bsr.w   DrawScreen",
        "    rts",
        "",
        ".MonoArticMode:",
        "    tst.w   d4",
        "    bne.w   .MonoHeld",
        "    cmpi.w  #$FFFF,RAM_LIVE_BTN",
        "    beq.w   .LiveDone",
        "    bsr.w   .KillAllLive",
        "    bsr.w   DrawScreen",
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
        "    beq.w   .MPick",
        "    bset    #8,d5",
        ".MPick:",
        "    tst.w   d5",
        "    bne.w   .MScan",
        "    move.w  RAM_LIVE_BTN,d6",
        "    bmi.w   .MScanHeld",
        "    btst    d6,d4",
        "    bne.w   .LiveDone",
        ".MScanHeld:",
        "    move.w  d4,d5",
        ".MScan:",
        "    moveq   #8,d6",
        ".MBitLp:",
        "    btst    d6,d5",
        "    bne.w   .MTrig",
        "    dbf     d6,.MBitLp",
        "    rts",
        ".MTrig:",
        "    move.w  RAM_LIVE_BTN,d7     ; Previous button ($FFFF if fresh attack)",
        "    move.w  d6,RAM_LIVE_BTN",
        "    cmpi.w  #2,RAM_ARTIC_MODE",
        "    beq.w   .DoHarmTrig",
        "",
        "    ; --- MODE 1: LEGATO PORTAMENTO GLIDE ---",
        "    move.w  d7,-(sp)",
        "    bsr.w   CalcScaleDegreePitch",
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
        "    move.w  d4,-(sp)",
        "    move.b  #$28,d0",
        "    move.b  #$00,d1",
        "    bsr.w   YMWrite0",
        "    move.w  RAM_INST_IDX,d0",
        "    moveq   #0,d1",
        "    bsr.w   LoadFMPatch0",
        "    move.w  (sp)+,d4",
        "    moveq   #0,d5",
        "    clr.w   d7",
        "    bsr.w   WriteVoicePitch",
        "    move.b  #$28,d0",
        "    move.b  #$F0,d1",
        "    bsr.w   YMWrite0",
        "    bsr.w   TriggerDelayPedal",
        "    bsr.w   DrawScreen",
        "    rts",
        ".LegaSlideOnly:",
        "    move.w  d4,RAM_SLIDE_TGT    ; UpdatePitchSlides glides RAM_SLIDE_CUR -> RAM_SLIDE_TGT",
        "    bsr.w   UpdateLivePSGLayer",
        "    bsr.w   DrawScreen",
        "    rts",
        "",
        "    ; --- MODE 2: TWIN-LEAD AUTO-HARMONY (Ch1 Lead + Ch2 Scale 3rd + Ch4 Sub Bass) ---",
        ".DoHarmTrig:",
        "    move.w  d6,-(sp)",
        "    bsr.w   CalcScaleDegreePitch",
        "    move.w  (sp)+,d6",
        "    move.w  d1,RAM_LEAD_PC",
        "    clr.w   d2",
        "    bset    d1,d2",
        "    move.w  d2,RAM_ACTIVE_MASK",
        "    move.w  d4,-(sp)",
        "    addq.w  #2,d6",
        "    bsr.w   CalcScaleDegreePitch",
        "    move.w  RAM_ACTIVE_MASK,d2",
        "    bset    d1,d2",
        "    move.w  d2,RAM_ACTIVE_MASK",
        "    move.w  d4,-(sp)",
        "    move.b  #$28,d0",
        "    move.b  #$00,d1",
        "    bsr.w   YMWrite0",
        "    move.b  #$01,d1",
        "    bsr.w   YMWrite0",
        "    move.b  #$04,d1",
        "    bsr.w   YMWrite0",
        "    move.w  RAM_INST_IDX,d0",
        "    moveq   #0,d1",
        "    bsr.w   LoadFMPatch0",
        "    move.w  RAM_INST_IDX,d0",
        "    moveq   #1,d1",
        "    bsr.w   LoadFMPatch0",
        "    moveq   #9,d0",
        "    moveq   #0,d1",
        "    bsr.w   LoadFMPatch1",
        "    move.w  (sp)+,d4",
        "    move.w  d4,RAM_SLIDE_CUR+2",
        "    moveq   #1,d5",
        "    moveq   #5,d7",
        "    bsr.w   WriteVoicePitch",
        "    move.w  (sp)+,d4",
        "    move.w  d4,RAM_SLIDE_CUR",
        "    move.w  d4,-(sp)",
        "    moveq   #0,d5",
        "    clr.w   d7",
        "    bsr.w   WriteVoicePitch",
        "    move.w  (sp)+,d4",
        "    subi.w  #384,d4",
        "    bpl.w   .HBassOK",
        "    clr.w   d4",
        ".HBassOK:",
        "    moveq   #3,d5",
        "    clr.w   d7",
        "    bsr.w   WriteVoicePitch",
        "    move.b  #$28,d0",
        "    move.b  #$F0,d1",
        "    bsr.w   YMWrite0",
        "    move.b  #$F1,d1",
        "    bsr.w   YMWrite0",
        "    move.b  #$F4,d1",
        "    bsr.w   YMWrite0",
        "    bsr.w   UpdateLivePSGLayer",
        "    bsr.w   TriggerDelayPedal",
        "    bsr.w   DrawScreen",
        "    rts",
        "",
        ".DualMode:",
        "    bsr.w   SyncModeSlots",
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
        "    move.b  #$28,d0",
        "    move.b  #$00,d1",
        "    bsr.w   YMWrite0",
        "    move.b  #$01,d1",
        "    bsr.w   YMWrite0",
        "    bra.w   .DualRelMk",
        ".DualOffP1:",
        "    clr.w   $FF00BE",
        "    clr.w   RAM_DLY_T1",
        "    clr.w   RAM_DLY_R1",
        "    move.b  #$28,d0",
        "    move.b  #$02,d1",
        "    bsr.w   YMWrite0",
        "    move.b  #$04,d1",
        "    bsr.w   YMWrite0",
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
        "    move.w  d5,$FF00B0",
        "    move.w  d6,$FF00B2",
        "    move.w  RAM_LIVE_OCT,$FF00B8",
        "    move.w  RAM_GTR_OCT,RAM_LIVE_OCT",
        "    move.w  $FF00B2,d6",
        "    bsr.w   CalcScaleDegreePitch",
        "    move.w  d4,$FF00B4",
        "    move.w  d1,$FF00BA",
        "    move.w  RAM_PNO_OCT,RAM_LIVE_OCT",
        "    move.w  $FF00B2,d6",
        "    bsr.w   CalcScaleDegreePitch",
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
        "    bsr.w   YMWrite0",
        "    move.b  #$01,d1",
        "    bsr.w   YMWrite0",
        "    move.w  RAM_GTR_INST,d0",
        "    moveq   #0,d1",
        "    bsr.w   LoadFMPatch0",
        "    move.w  RAM_PNO_INST,d0",
        "    moveq   #1,d1",
        "    bsr.w   LoadFMPatch0",
        "    move.w  RAM_PNO_INST,d0",
        "    mulu.w  #26,d0",
        "    lea     FMPatchBank(pc),a0",
        "    adda.w  d0,a0",
        "    move.b  25(a0),d1",
        "    move.b  #$B5,d0",
        "    bsr.w   YMWrite0",
        "    move.w  $FF00B4,d4",
        "    moveq   #0,d5",
        "    clr.w   d7",
        "    bsr.w   WriteVoicePitch",
        "    move.w  $FF00B6,d4",
        "    moveq   #1,d5",
        "    moveq   #3,d7",
        "    bsr.w   WriteVoicePitch",
        "    move.b  #$28,d0",
        "    move.b  #$F0,d1",
        "    bsr.w   YMWrite0",
        "    cmpi.w  #4,RAM_ARTIC_MODE",
        "    bne.w   .Dual0Now",
        "    move.w  #DUAL_PLUS_DELAY,$FF00BC",
        "    bra.w   .DualPop",
        ".Dual0Now:",
        "    clr.w   $FF00BC",
        "    move.b  #$F1,d1",
        "    bsr.w   YMWrite0",
        "    bra.w   .DualPop",
        ".DualTrigP1:",
        "    clr.w   RAM_DLY_T1",
        "    clr.w   RAM_DLY_R1",
        "    move.b  #$28,d0",
        "    move.b  #$02,d1",
        "    bsr.w   YMWrite0",
        "    move.b  #$04,d1",
        "    bsr.w   YMWrite0",
        "    move.w  RAM_GTR_INST,d0",
        "    moveq   #2,d1",
        "    bsr.w   LoadFMPatch0",
        "    move.w  RAM_PNO_INST,d0",
        "    moveq   #0,d1",
        "    bsr.w   LoadFMPatch1",
        "    move.w  $FF00B4,d4",
        "    moveq   #2,d5",
        "    clr.w   d7",
        "    bsr.w   WriteVoicePitch",
        "    move.w  $FF00B6,d4",
        "    moveq   #3,d5",
        "    moveq   #3,d7",
        "    bsr.w   WriteVoicePitch",
        "    move.b  #$28,d0",
        "    move.b  #$F2,d1",
        "    bsr.w   YMWrite0",
        "    cmpi.w  #4,RAM_ARTIC_MODE",
        "    bne.w   .Dual1Now",
        "    move.w  #DUAL_PLUS_DELAY,$FF00BE",
        "    bra.w   .DualPop",
        ".Dual1Now:",
        "    clr.w   $FF00BE",
        "    move.b  #$F4,d1",
        "    bsr.w   YMWrite0",
        ".DualPop:",
        "    move.w  $FF00B2,d6",
        "    moveq   #1,d7",
        ".DualNx:",
        "    move.w  (sp),d4",
        "    addq.w  #1,d6",
        "    cmpi.w  #9,d6",
        "    blt.w   .DualScan",
        ".DualDone:",
        "    addq.l  #2,sp",
        "    tst.w   $FF00BC",
        "    beq.w   .ChkDpT1",
        "    subq.w  #1,$FF00BC",
        "    bne.w   .ChkDpT1",
        "    move.b  #$28,d0",
        "    move.b  #$F1,d1",
        "    bsr.w   YMWrite0",
        ".ChkDpT1:",
        "    tst.w   $FF00BE",
        "    beq.w   .DualMskStart",
        "    subq.w  #1,$FF00BE",
        "    bne.w   .DualMskStart",
        "    move.b  #$28,d0",
        "    move.b  #$F4,d1",
        "    bsr.w   YMWrite0",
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
        "    bsr.w   UpdateLivePSGLayer",
        "    tst.w   d7",
        "    beq.w   .LiveDone",
        "    bsr.w   TriggerDelayPedal",
        "    bsr.w   DrawScreen",
        "    rts",
        ".PArpMode:",
        "    bsr.w   SyncModeSlots",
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
        "    bsr.w   YMWrite0",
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
        "    bsr.w   CalcScaleDegreePitch",
        "    move.w  d4,$FF00B4",
        "    move.w  $FF00B0,d5",
        "    lea     RAM_POLY_PCS,a3",
        "    move.w  d5,d0",
        "    add.w   d0,d0",
        "    move.w  d1,(a3,d0.w)",
        "    move.b  #$28,d0",
        "    move.b  d5,d1",
        "    bsr.w   YMWrite0",
        "    move.w  RAM_INST_IDX,d0",
        "    move.w  $FF00B0,d1",
        "    bsr.w   LoadFMPatch0",
        "    move.w  $FF00B0,d5",
        "    cmpi.w  #1,d5",
        "    bne.w   .PaPanOK",
        "    move.w  RAM_INST_IDX,d0",
        "    mulu.w  #26,d0",
        "    lea     FMPatchBank(pc),a0",
        "    adda.w  d0,a0",
        "    move.b  25(a0),d1",
        "    move.b  #$B5,d0",
        "    bsr.w   YMWrite0",
        ".PaPanOK:",
        "    lea     RAM_SLIDE_CUR,a0",
        "    move.w  $FF00B0,d5",
        "    move.w  d5,d0",
        "    add.w   d0,d0",
        "    move.w  $FF00B4,d4",
        "    move.w  d4,(a0,d0.w)",
        "    clr.w   d7",
        "    bsr.w   WriteVoicePitch",
        "    move.b  #$28,d0",
        "    move.b  #$F0,d1",
        "    or.b    $FF00B0+1,d1",
        "    bsr.w   YMWrite0",
        "    move.w  $FF00B2,d6",
        "    moveq   #1,d7",
        ".PaAlcNx:",
        "    move.w  (sp),d4",
        "    addq.w  #1,d6",
        "    cmpi.w  #9,d6",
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
        "    bsr.w   YMWrite0",
        "    clr.w   RAM_ARP_IDX",
        "    clr.w   RAM_ARP_TIMER",
        "    bra.w   .PaDone",
        ".PaTick:",
        "    subq.w  #1,RAM_ARP_TIMER",
        "    bgt.w   .PaDone",
        "    move.w  RAM_ARP_SPEED,d0",
        "    add.w   d0,d0",
        "    lea     ArpSpeedTable(pc),a0",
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
        "    move.w  d0,d1",
        "    addq.w  #1,d1",
        "    cmp.w   d5,d1",
        "    blt.w   .PaSavNx",
        "    clr.w   d1",
        ".PaSavNx:",
        "    move.w  d1,RAM_ARP_IDX",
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
        "    bsr.w   CalcScaleDegreePitch",
        "    move.w  $FF00B8,RAM_LIVE_OCT",
        "    move.w  d4,$FF00B4",
        "    move.b  #$28,d0",
        "    move.b  #$04,d1",
        "    bsr.w   YMWrite0",
        "    move.w  $FF00B0,d0",
        "    moveq   #0,d1",
        "    bsr.w   LoadFMPatch1",
        "    move.w  $FF00B4,d4",
        "    moveq   #3,d5",
        "    clr.w   d7",
        "    bsr.w   WriteVoicePitch",
        "    move.b  #$28,d0",
        "    move.b  #$F4,d1",
        "    bsr.w   YMWrite0",
        "    move.w  $FF00B4,RAM_DLY_P2",
        "    tst.w   RAM_DLY_MODE",
        "    beq.w   .PaDone",
        "    move.w  #7,RAM_DLY_T2",
        ".PaDone:",
        "    bsr.w   UpdateLivePSGLayer",
        "    tst.w   d7",
        "    beq.w   .LiveDone",
        "    bsr.w   DrawScreen",
        "    rts",
        ".DArpTrig:",
        "    bsr.w   SyncModeSlots",
        "    move.w  d6,$FF00B2",
        "    move.w  RAM_LIVE_OCT,$FF00B8",
        "    move.w  RAM_GTR_OCT,RAM_LIVE_OCT",
        "    bsr.w   CalcScaleDegreePitch",
        "    move.w  d4,$FF00B4",
        "    move.w  d1,RAM_LEAD_PC",
        "    clr.w   d2",
        "    bset    d1,d2",
        "    move.w  d2,RAM_ACTIVE_MASK",
        "    move.w  RAM_PNO_OCT,RAM_LIVE_OCT",
        "    move.w  $FF00B2,d6",
        "    bsr.w   CalcScaleDegreePitch",
        "    move.w  d4,$FF00B6",
        "    move.w  $FF00B8,RAM_LIVE_OCT",
        "    move.w  $FF00B4,RAM_SLIDE_CUR",
        "    move.w  $FF00B6,RAM_SLIDE_CUR+2",
        "    move.b  #$28,d0",
        "    move.b  #$00,d1",
        "    bsr.w   YMWrite0",
        "    move.b  #$01,d1",
        "    bsr.w   YMWrite0",
        "    move.w  RAM_GTR_INST,d0",
        "    moveq   #0,d1",
        "    bsr.w   LoadFMPatch0",
        "    move.w  RAM_PNO_INST,d0",
        "    moveq   #1,d1",
        "    bsr.w   LoadFMPatch0",
        "    move.w  RAM_PNO_INST,d0",
        "    mulu.w  #26,d0",
        "    lea     FMPatchBank(pc),a0",
        "    adda.w  d0,a0",
        "    move.b  25(a0),d1",
        "    move.b  #$B5,d0",
        "    bsr.w   YMWrite0",
        "    move.w  $FF00B4,d4",
        "    moveq   #0,d5",
        "    clr.w   d7",
        "    bsr.w   WriteVoicePitch",
        "    move.w  $FF00B6,d4",
        "    moveq   #1,d5",
        "    moveq   #3,d7",
        "    bsr.w   WriteVoicePitch",
        "    move.b  #$28,d0",
        "    move.b  #$F0,d1",
        "    bsr.w   YMWrite0",
        "    move.b  #$F1,d1",
        "    bsr.w   YMWrite0",
        "    bsr.w   UpdateLivePSGLayer",
        "    bsr.w   TriggerDelayPedal",
        "    bsr.w   DrawScreen",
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
        "    bsr.w   YMWrite0",
        "    move.b  #$01,d1",
        "    bsr.w   YMWrite0",
        "    move.b  #$02,d1",
        "    bsr.w   YMWrite0",
        "    move.b  #$04,d1",
        "    bsr.w   YMWrite0",
        "    move.b  #$05,d1",
        "    bsr.w   YMWrite0",
        "    move.b  #$9F,PSG_PORT",
        "    move.b  #$BF,PSG_PORT",
        "    clr.w   RAM_DLY_T1",
        "    clr.w   RAM_DLY_T2",
        "    clr.w   RAM_DLY_R1",
        "    clr.w   RAM_DLY_R2",
        "    clr.w   RAM_ARP_IDX",
        "    clr.w   RAM_ARP_TIMER",
        "    rts",
        "",
        "SyncModeSlots:",
        "    cmpi.w  #2,RAM_MODE",
        "    bge.w   .SmsDone",
        "    move.w  RAM_INST_IDX,d0",
        "    move.w  RAM_LIVE_OCT,d1",
        "    tst.w   RAM_MODE",
        "    bne.w   .SmsPno",
        "    move.w  d0,RAM_GTR_INST",
        "    move.w  d1,RAM_GTR_OCT",
        "    rts",
        ".SmsPno:",
        "    move.w  d0,RAM_PNO_INST",
        "    move.w  d1,RAM_PNO_OCT",
        ".SmsDone:",
        "    rts",
        "TriggerDelayPedal:",
        "    ; Arms/fires stereo ping-pong delay or chorus on Bank 1 Ch4 (Left $80) & Ch5 (Right $40)",
        "    ; Bypassed in [HARM] (2) & [ARPH] (3) so 3-voice twin-lead + Moog sub-bass stay 100% full.",
        "    move.w  RAM_DLY_MODE,d0         ; 0=OFF, 1=CHOR, 2=SLAP, 3=LONG",
        "    beq.w   .TdpDone",
        "    cmpi.w  #2,RAM_ARTIC_MODE",
        "    beq.w   .TdpDone",
        "    cmpi.w  #7,RAM_ARTIC_MODE",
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
        "    bsr.w   .RelTap1",
        ".UdpOff2:",
        "    tst.w   RAM_DLY_R2",
        "    beq.w   .UdpDone",
        "    clr.w   RAM_DLY_R2",
        "    move.b  #$28,d0",
        "    move.b  #$05,d1",
        "    bsr.w   YMWrite0",
        "    rts",
        ".UdpActive:",
        "    cmpi.w  #1,d0                   ; Mode 1 (CHOR): release doublers immediately when keys are released",
        "    bne.w   .UdpRelTimers",
        "    tst.w   RAM_ACTIVE_MASK",
        "    bne.w   .UdpTrig1",
        "    tst.w   RAM_DLY_R1",
        "    beq.w   .UdpChRel2",
        "    clr.w   RAM_DLY_R1",
        "    bsr.w   .RelTap1",
        ".UdpChRel2:",
        "    tst.w   RAM_DLY_R2",
        "    beq.w   .UdpTrig1",
        "    clr.w   RAM_DLY_R2",
        "    move.b  #$28,d0",
        "    move.b  #$05,d1",
        "    bsr.w   YMWrite0",
        "    bra.w   .UdpTrig1",
        ".UdpRelTimers:",
        "    ; Modes 2 & 3 (SLAP / LONG): auto Key-Off echo voices after gate countdown so nothing lingers",
        "    tst.w   RAM_DLY_R1",
        "    beq.w   .UdpRt2",
        "    subq.w  #1,RAM_DLY_R1",
        "    bne.w   .UdpRt2",
        "    bsr.w   .RelTap1",
        ".UdpRt2:",
        "    tst.w   RAM_DLY_R2",
        "    beq.w   .UdpTrig1",
        "    subq.w  #1,RAM_DLY_R2",
        "    bne.w   .UdpTrig1",
        "    move.b  #$28,d0",
        "    move.b  #$05,d1                 ; Key-Off Bank 1 Ch5 echo",
        "    bsr.w   YMWrite0",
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
        "    cmpi.w  #2,RAM_ARTIC_MODE       ; In [HARM]/[ARPH], skip Tap 1 so [HARM] Ch1+Ch2+Ch4 stay crystal-clear!",
        "    beq.w   .UdpChk2",
        "    cmpi.w  #7,RAM_ARTIC_MODE",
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
        "    bsr.w   .FireDlyCh",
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
        "    bsr.w   .FireDlyCh",
        ".UdpDone:",
        "    rts",
        ".RelTap1:",
        "    move.w  RAM_DLY_C1,d1           ; Key-Off exact Tap 1 owner ($02=Bank0 Ch3 or $04=Bank1 Ch4)",
        "    beq.w   .Rt1Done",
        "    clr.w   RAM_DLY_C1",
        "    move.b  #$28,d0",
        "    bsr.w   YMWrite0",
        ".Rt1Done:",
        "    rts",
        ".FireTap1Ch3:",
        "    ; Fires Tap 1 on Bank 0 Ch3 ($02 / $F2, Pan Left $80) while [HARM]/[ARPH] owns Bank 1 Ch4",
        "    move.b  #$28,d0",
        "    move.b  #$02,d1                 ; Key-Off Bank 0 Ch3",
        "    bsr.w   YMWrite0",
        "    move.w  RAM_INST_IDX,d0",
        "    moveq   #2,d1                   ; Bank 0 Ch3 (index 2)",
        "    bsr.w   LoadFMPatch0",
        "    move.b  #$B6,d0                 ; Pan Ch3 Hard Left ($80)",
        "    move.b  #$80,d1",
        "    bsr.w   YMWrite0",
        "    cmpi.w  #1,RAM_DLY_MODE",
        "    beq.w   .Ft3Pitch",
        "    move.b  #$4E,d0                 ; Attenuate Ch3 Op4 carrier TL (+8 -> $1C)",
        "    move.b  #$1C,d1",
        "    bsr.w   YMWrite0",
        "    move.b  #$8E,d0                 ; Set Ch3 Op4 Release Rate = 7 for clean fade",
        "    move.b  #$57,d1",
        "    bsr.w   YMWrite0",
        ".Ft3Pitch:",
        "    move.w  RAM_DLY_P1,d4",
        "    moveq   #4,d7",
        "    cmpi.w  #1,RAM_DLY_MODE",
        "    beq.w   .Ft3DetOK",
        "    clr.w   d7",
        ".Ft3DetOK:",
        "    moveq   #2,d5                   ; Bank 0 Ch3 (voice 2)",
        "    bsr.w   WriteVoicePitch",
        "    move.b  #$28,d0",
        "    move.b  #$F2,d1                 ; Key-On Bank 0 Ch3 ($F2)",
        "    bsr.w   YMWrite0",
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
        "    bsr.w   YMWrite0",
        "    move.w  RAM_INST_IDX,d0",
        "    move.w  8(sp),d1",
        "    bsr.w   LoadFMPatch1",
        "    move.b  #$B4,d0",
        "    add.b   8(sp),d0",
        "    move.w  6(sp),d1                ; Pan Left ($80) or Right ($40)",
        "    bsr.w   YMWrite1",
        "    cmpi.w  #1,RAM_DLY_MODE",
        "    beq.w   .FdcPitch",
        "    move.w  4(sp),d2                ; Attenuate Op4 & Op2 carriers so Algo 4 patches never clip",
        "    move.b  #$4C,d0",
        "    add.b   8(sp),d0",
        "    move.b  #$18,d1",
        "    add.b   d2,d1",
        "    bsr.w   YMWrite1",
        "    move.b  #$44,d0",
        "    add.b   8(sp),d0",
        "    bsr.w   YMWrite1",
        "    move.b  #$8C,d0                 ; Set Op4 & Op2 Release Rate = 7 for clean fade",
        "    add.b   8(sp),d0",
        "    move.b  #$57,d1",
        "    bsr.w   YMWrite1",
        "    move.b  #$84,d0",
        "    add.b   8(sp),d0",
        "    bsr.w   YMWrite1",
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
        "    bsr.w   WriteVoicePitch         ; Returns with d5 = 0 (Ch4) or 1 (Ch5)",
        "    move.b  #$28,d0",
        "    move.b  #$F4,d1                 ; $F4 = Bank 1 Ch4 Key-On, $F5 = Bank 1 Ch5 Key-On",
        "    add.b   d5,d1",
        "    bsr.w   YMWrite0",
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
        "    bsr.w   WritePSGSemi",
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
        "    bsr.w   WritePSGSemi",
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
        "    bsr.w   WritePSGSemi",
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
        "    bsr.w   WritePSGSemi",
        "    move.w  (sp)+,d4",
        "    move.w  RAM_SH1_SUB,d0",
        ".NoSP:",
        "    moveq   #2,d3                   ; +2 scale steps = diatonic 3rd (Maiden / Yngwie)",
        "    cmpi.w  #8,d0",
        "    bne.w   .DoCSI",
        "    moveq   #5,d3                   ; +5 scale steps = diatonic 6th (Judas Priest)",
        ".DoCSI:",
        "    bsr.w   CalcScaleInterval       ; Quantize harmony interval to active 48-scale mask",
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
        "    lea     ScaleTable(pc),a0",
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
        "    lea     RootShifts(pc),a0",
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
        "    lea     FNumTables(pc),a5",
        "    move.w  RAM_TUNING_IDX,d0",
        "    mulu.w  #26,d0",
        "    adda.w  d0,a5",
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
        "    lea     FNumTables(pc),a5",
        "    move.w  RAM_TUNING_IDX,d0",
        "    mulu.w  #26,d0",
        "    adda.w  d0,a5",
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
        "    lea     RAM_SLIDE_CUR,a2",
        "    moveq   #0,d5",
        ".RlbLp:",
        "    move.w  (a2)+,d4",
        "    bmi.w   .RlbNx",
        "    clr.w   d7",
        "    bsr.w   WriteVoicePitch",
        ".RlbNx:",
        "    addq.w  #1,d5",
        "    cmpi.w  #3,d5",
        "    blt.w   .RlbLp",
        "    bsr.w   UpdateLivePSGLayer    ; Re-sync PSG pitch to live pitch bend",
        "    rts",
        "",
        "CalcScaleDegreePitch:",
        "    move.w  RAM_SCALE_IDX,d0",
        "    lsl.w   #6,d0",
        "    lea     ScaleTable(pc),a0",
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
        "    lea     RootShifts(pc),a0",
        "    clr.w   d1",
        "    move.b  (a0,d0.w),d1",
        "    add.w   d1,d4",
        "    move.w  RAM_LIVE_OCT,d2",
        "    mulu.w  #12,d2",
        "    add.w   d2,d4",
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
        "    bsr.w   YMWrite0",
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
        ".JamRedraw:",
        "    bsr.w   DrawScreen",
        ".ChkJamRun:",
        "    move.w  RAM_JAM_GROOVE,d0",
        "    beq.w   .JamDone",
        "    subq.w  #1,RAM_JAM_TIMER",
        "    bgt.w   .JamDone",
        "    move.w  #7,RAM_JAM_TIMER      ; ~128 BPM 16th-note groove",
        "    subq.w  #1,d0",
        "    lsl.w   #4,d0               ; 16 bytes per pattern",
        "    lea     JamPatterns(pc),a0",
        "    adda.w  d0,a0",
        "    move.w  RAM_JAM_STEP,d1",
        "    clr.w   d4",
        "    move.b  (a0,d1.w),d4",
        "    bsr.w   StartDACDrum",
        "    addq.w  #1,RAM_JAM_STEP",
        "    andi.w  #15,RAM_JAM_STEP",
        ".JamDone:",
        "    rts",
        "",
        "InitVDP:",
        "    lea     VDPRegs(pc),a0",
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
        "    rts",
        "VDPRegs:",
        "    dc.b $04,$74,$30,$3C,$07,$6C,$00,$00,$00,$00,$FF,$00,$81,$3F,$00,$02,$01,$00,$00",
        "    even",
        "",
        "LoadTiles:",
        "    move.l  #$44000000,VDP_CTRL",
        "    lea     Font1BPP(pc),a0",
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
        "    rts",
        "",
        "ApplyPalette:",
        "    move.l  #$C0000000,VDP_CTRL",
        "    move.w  RAM_PAL_IDX,d0",
        "    lsl.w   #4,d0",
        "    lea     Palettes(pc),a0",
        "    adda.w  d0,a0",
        "    moveq   #7,d1",
        ".PalLoop:",
        "    move.w  (a0)+,VDP_DATA",
        "    dbf     d1,.PalLoop",
        "    rts",
        "Palettes:",
        "    dc.w $0000,$0EEE,$0222,$04E4,$0A62,$0EE0,$0626,$0000",
        "    dc.w $0CEE,$0000,$08AA,$002A,$0ACC,$004E,$0EEE,$0222",
        "    dc.w $0204,$06EE,$0214,$0C4E,$0428,$0EE0,$0608,$0204",
        "    dc.w $0210,$0EEE,$0421,$00AE,$0A62,$00EE,$0214,$0210",
        "",
        "DrawScreen:",
        "    move.w  RAM_SCALE_IDX,d0",
        "    lsl.w   #6,d0",
        "    lea     ScaleTable(pc),a3",
        "    adda.w  d0,a3",
        "    move.w  (a3)+,d5",
        "    move.l  #$C0060000,VDP_CTRL",
        "    move.w  RAM_SCALE_IDX,d0",
        "    mulu.w  #6,d0",
        "    lea     ScaleColors(pc),a1",
        "    adda.w  d0,a1",
        "    move.w  (a1)+,VDP_DATA",
        "    move.w  (a1)+,VDP_DATA",
        "    move.w  (a1)+,VDP_DATA",
        "    move.l  #$40840003,VDP_CTRL",
        "    lea     TitleBanner(pc),a0",
        "    moveq   #35,d1",
        "    bsr.w   PrintFixed",
        "    cmpi.w  #2,RAM_MODE",
        "    beq.w   .HeaderJukebox",
        "    tst.w   RAM_PB_IDX",
        "    bpl.w   .HeaderPlaybook",
        "    move.l  #$41040003,VDP_CTRL",
        "    move.l  a3,a0",
        "    moveq   #29,d1",
        "    bsr.w   PrintFixed",
        "    lea     ModeTagGtr(pc),a0",
        "    tst.w   RAM_MODE",
        "    beq.w   .PrMode",
        "    lea     ModeTagPno(pc),a0",
        ".PrMode:",
        "    moveq   #5,d1",
        "    bsr.w   PrintFixed",
        "    move.l  #$41840003,VDP_CTRL",
        "    lea     30(a3),a0",
        "    moveq   #31,d1",
        "    bsr.w   PrintFixed",
        "    move.w  RAM_KEY_ROOT,d0",
        "    lsl.w   #2,d0",
        "    lea     KeyNames(pc),a0",
        "    adda.w  d0,a0",
        "    moveq   #3,d1",
        "    bsr.w   PrintFixed",
        "    bra.w   .DrawTorus",
        ".HeaderPlaybook:",
        "    move.w  RAM_PB_IDX,d0",
        "    mulu.w  #168,d0",
        "    lea     PlaybookTable(pc),a2",
        "    adda.w  d0,a2",
        "    move.l  #$41040003,VDP_CTRL",
        "    move.l  a2,a0",
        "    moveq   #29,d1",
        "    bsr.w   PrintFixed",
        "    lea     ModeTagGtr(pc),a0",
        "    tst.w   RAM_MODE",
        "    beq.w   .PrPBMode",
        "    lea     ModeTagPno(pc),a0",
        ".PrPBMode:",
        "    moveq   #5,d1",
        "    bsr.w   PrintFixed",
        "    move.l  #$41840003,VDP_CTRL",
        "    lea     32(a2),a0",
        "    move.w  RAM_PB_STAGE,d0",
        "    mulu.w  #34,d0",
        "    adda.w  d0,a0",
        "    addq.l  #2,a0",
        "    moveq   #31,d1",
        "    bsr.w   PrintFixed",
        "    move.w  RAM_KEY_ROOT,d0",
        "    lsl.w   #2,d0",
        "    lea     KeyNames(pc),a0",
        "    adda.w  d0,a0",
        "    moveq   #3,d1",
        "    bsr.w   PrintFixed",
        "    bra.w   .DrawTorus",
        ".HeaderJukebox:",
        "    move.w  RAM_TRACK_IDX,d0",
        "    mulu.w  #70,d0",
        "    lea     AlbumTable,a2",
        "    adda.w  d0,a2",
        "    move.l  #$41040003,VDP_CTRL",
        "    lea     8(a2),a0",
        "    moveq   #29,d1",
        "    bsr.w   PrintFixed",
        "    lea     ModeTagAlb(pc),a0",
        "    moveq   #5,d1",
        "    bsr.w   PrintFixed",
        "    move.l  #$41840003,VDP_CTRL",
        "    lea     38(a2),a0",
        "    moveq   #31,d1",
        "    bsr.w   PrintFixed",
        "    move.w  RAM_KEY_ROOT,d0",
        "    lsl.w   #2,d0",
        "    lea     KeyNames(pc),a0",
        "    adda.w  d0,a0",
        "    moveq   #3,d1",
        "    bsr.w   PrintFixed",
        ".DrawTorus:",
        "    lea     TorusCoords(pc),a2",
        "    moveq   #0,d6",
        ".TorusLoop:",
        "    move.w  (a2)+,d0",
        "    move.w  #$0064,d2",
        "    btst    d6,d5",
        "    beq.w   .DrawNode",
        "    move.w  #$0063,d2",
        "    tst.w   d6",
        "    bne.w   .CheckLive",
        "    move.w  #$0065,d2",
        ".CheckLive:",
        "    cmpi.w  #2,RAM_MODE",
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
        "    bsr.w   Draw2x2",
        "    addq.w  #1,d6",
        "    cmpi.w  #12,d6",
        "    blt.w   .TorusLoop",
        "    move.w  RAM_KEY_ROOT,d0",
        "    lea     RootShifts(pc),a4",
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
        "    lea     BlackKeyMask(pc),a5",
        "    tst.b   (a5,d1.w)",
        "    beq.w   .CheckActive",
        "    move.w  #$0067,d2",
        ".CheckActive:",
        "    btst    d7,d5",
        "    beq.w   .PlotCell",
        "    move.w  #$0063,d2",
        "    tst.w   d6",
        "    bne.w   .CheckStripLive",
        "    move.w  #$0065,d2",
        ".CheckStripLive:",
        "    cmpi.w  #2,RAM_MODE",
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
        "    bsr.w   PlotVBar3",
        "    addq.w  #1,d6",
        "    cmpi.w  #16,d6",
        "    blt.w   .StripLoop",
        "    cmpi.w  #2,RAM_MODE",
        "    beq.w   .SkI",
        "    move.l  #$4A840003,VDP_CTRL",
        "    move.w  RAM_INST_IDX,d0",
        "    mulu.w  #24,d0",
        "    lea     PatchNames(pc),a0",
        "    adda.w  d0,a0",
        "    moveq   #23,d1",
        "    bsr.w   PrintFixed",
        "    move.l  #$4AB40003,VDP_CTRL",
        "    move.w  RAM_LIVE_OCT,d0",
        "    subq.w  #1,d0",
        "    mulu.w  #6,d0",
        "    lea     OctNames(pc),a0",
        "    adda.w  d0,a0",
        "    moveq   #5,d1",
        "    bsr.w   PrintFixed",
        "    move.l  #$4B140003,VDP_CTRL",
        "    move.w  RAM_ARTIC_MODE,d0",
        "    mulu.w  #7,d0",
        "    lea     ArticNames(pc),a0",
        "    adda.w  d0,a0",
        "    moveq   #6,d1",
        "    bsr.w   PrintFixed",
        "    move.l  #$4B220003,VDP_CTRL",
        "    move.w  RAM_JAM_GROOVE,d0",
        "    mulu.w  #6,d0",
        "    lea     JamNames(pc),a0",
        "    adda.w  d0,a0",
        "    moveq   #5,d1",
        "    bsr.w   PrintFixed",
        "    move.l  #$4B940003,VDP_CTRL",
        "    move.w  RAM_SH1_SUB,d0",
        "    lsl.w   #3,d0",
        "    lea     SubNames(pc),a0",
        "    adda.w  d0,a0",
        "    moveq   #7,d1",
        "    bsr.w   PrintFixed",
        "    move.l  #$4BA60003,VDP_CTRL",
        "    move.w  RAM_DLY_MODE,d0",
        "    lsl.w   #3,d0",
        "    lea     DlyNames(pc),a0",
        "    adda.w  d0,a0",
        "    moveq   #7,d1",
        "    bsr.w   PrintFixed",
        ".SkI:",
        "    move.l  #$4AC20003,VDP_CTRL",
        "    cmpi.w  #2,RAM_MODE",
        "    beq.w   .DrawTuneLbl",
        "    cmpi.w  #5,RAM_ARTIC_MODE",
        "    blt.w   .DrawTuneLbl",
        "    move.w  RAM_ARP_SPEED,d0",
        "    mulu.w  #6,d0",
        "    lea     ArpSpdNames(pc),a0",
        "    adda.w  d0,a0",
        "    moveq   #5,d1",
        "    bsr.w   PrintFixed",
        "    bra.w   .DoneTopRightLbl",
        ".DrawTuneLbl:",
        "    move.w  RAM_TUNING_IDX,d0",
        "    mulu.w  #6,d0",
        "    lea     TuneNames(pc),a0",
        "    adda.w  d0,a0",
        "    moveq   #5,d1",
        "    bsr.w   PrintFixed",
        ".DoneTopRightLbl:",
        "    move.l  #$4C040003,VDP_CTRL",
        "    lea     HelpBanner(pc),a0",
        "    moveq   #35,d1",
        "    bsr.w   PrintFixed",
        "    move.l  #$4D040003,VDP_CTRL",
        "    lea     DedicationTxt(pc),a0",
        "    moveq   #35,d1",
        "    bsr.w   PrintFixed",
        "    rts",
        "PrintFixed:",
        "    clr.w   d0",
        "    move.b  (a0)+,d0",
        "    move.w  d0,VDP_DATA",
        "    dbf     d1,PrintFixed",
        "    rts",
        "Draw2x2:",
        "    move.w  d0,d1",
        "    bsr.w   SetPlaneA",
        "    move.w  d2,VDP_DATA",
        "    move.w  d2,VDP_DATA",
        "    move.w  d0,d1",
        "    addi.w  #128,d1",
        "    bsr.w   SetPlaneA",
        "    move.w  d2,VDP_DATA",
        "    move.w  d2,VDP_DATA",
        "    rts",
        "PlotVBar3:",
        "    move.w  d0,d1",
        "    bsr.w   SetPlaneA",
        "    move.w  d2,VDP_DATA",
        "    move.w  d0,d1",
        "    addi.w  #128,d1",
        "    bsr.w   SetPlaneA",
        "    move.w  d2,VDP_DATA",
        "    move.w  d0,d1",
        "    addi.w  #256,d1",
        "    bsr.w   SetPlaneA",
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
        "TitleBanner:  dc.b '12-TONE TORUS & M68K ALBUM ROM  CC0 '",
        "ModeTagGtr:   dc.b ' [GTR]'",
        "ModeTagPno:   dc.b ' [PNO]'",
        "ModeTagAlb:   dc.b ' [ALB]'",
        "KeyNames:     dc.b ' [C]','[C#]',' [D]','[Eb]',' [E]',' [F]','[F#]',' [G]','[Ab]',' [A]','[Bb]',' [B]'",
        "HelpBanner:   dc.b 'DPAD:SC A:MODE B:KEY C:COLOR ST:PLAY'",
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
        "OctNames:     dc.b ' OCT:1',' OCT:2',' OCT:3',' OCT:4',' OCT:5',' OCT:6',' OCT:7'",
        "TuneNames:    dc.b ' 440HZ',' 432HZ',' 444HZ',' 415HZ'",
        "ArpSpeedTable:dc.w 6,4,3,2,1,18,12,9 ; 0=NRM(6),1=FST(4),2=SHD(3),3=HYP(2),4=60H(1),5=XSL(18),6=SLW(12),7=MED(9)",
        "ArpSpdNames:  dc.b 'SP:NRM','SP:FST','SP:SHD','SP:HYP','SP:60H','SP:XSL','SP:SLW','SP:MED'",
        "JamNames:     dc.b ' [OFF]',' [ROC]',' [DOM]',' [FNK]',' [GLP]',' [PNK]',' [HMR]'",
        "ArticNames:   dc.b '[POLY] ','[LEGA] ','[HARM] ','[DUAL] ','[DUAL+]','[P+ARP]','[D+ARP]','[ARPH] ','[ARP]  '",
        "SubNames:     dc.b 'PSG:OFF ','SUB:-1O ','SUB:-2O ','SUB:DUO ','5TH:+7  ','SUB+5TH ','3RD:MDN ','MDN+SUB ','6TH:PRS ','OCT:PRS ','YNG:3+O '",
        "DlyNames:     dc.b 'DLY:OFF ','DLY:CHOR','DLY:SLAP','DLY:LONG'",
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
        export_genesis_asm(selected, args.genesis_asm, allow_album=not getattr(args, "no_album", False), wopn_bank=_wb)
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
