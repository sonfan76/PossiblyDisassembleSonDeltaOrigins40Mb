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
def _to_cram(hx, dim=1.0):
    h = hx.lstrip("#")
    r3 = min(7, max(0, round(int(h[0:2], 16) * dim / 255.0 * 7)))
    g3 = min(7, max(0, round(int(h[2:4], 16) * dim / 255.0 * 7)))
    b3 = min(7, max(0, round(int(h[4:6], 16) * dim / 255.0 * 7)))
    return (b3 << 9) | (g3 << 5) | (r3 << 1)


def export_genesis_asm(scales, asm_path):
    """Generates a standalone Sega Genesis / Mega Drive 68000 (m68k) assembly ROM
    compatible with vasm (vasmm68k_mot -Fbin -o torus.bin torus.asm).
    Controls:
      Left / Right : Previous / Next Scale (1..N)
      Up / Down    : Jump +/- 7 Scales
      Button A     : Toggle Guitar Fret Strip vs Piano Keyboard Strip
      Button B     : Shift Piano Root (C -> F# -> Bb -> Eb -> D -> A)
      Button C     : Cycle Color Palettes (Grimoire / Studio / Stained Glass / JP86)
    """
    def sanitize_ascii(s):
        return (
            s.replace("♯", "#")
             .replace("♭", "b")
             .replace("—", "-")
             .replace("–", "-")
             .replace("•", "*")
             .encode("ascii", "ignore")
             .decode("ascii")
        )

    lines = []
    lines.append("; ============================================================================")
    lines.append("; THE 12-TONE TORUS & LOOP COMPENDIUM — SEGA GENESIS / MEGA DRIVE (68000 ASM)")
    lines.append("; CC0 1.0 Public Domain — Dedicated to Mircea Kitsune")
    lines.append("; Assemble with: vasmm68k_mot -Fbin -o 12_tone_torus.bin 12_tone_torus.asm")
    lines.append("; ============================================================================")
    lines.append("")
    lines.append("VDP_DATA        equ $C00000")
    lines.append("VDP_CTRL        equ $C00004")
    lines.append("IO_CTRL1        equ $A10009")
    lines.append("IO_DATA1        equ $A10003")
    lines.append("TMSS_REG        equ $A14000")
    lines.append("")
    lines.append("; RAM Variables ($FF0000..)")
    lines.append("RAM_SCALE_IDX   equ $FF0000     ; word: 0 .. SCALE_COUNT-1")
    lines.append("RAM_MODE        equ $FF0002     ; word: 0 = Guitar Strip, 1 = Piano Keyboard")
    lines.append("RAM_KEY_ROOT    equ $FF0004     ; word: 0..5 index into ROOT_TABLE")
    lines.append("RAM_PAL_IDX     equ $FF0006     ; word: 0..3 palette index")
    lines.append("RAM_PAD_CUR     equ $FF0008     ; word: current joypad state (1=pressed)")
    lines.append("RAM_PAD_OLD     equ $FF000A     ; word: previous frame joypad state")
    lines.append("RAM_PAD_NEW     equ $FF000C     ; word: newly pressed edge bits")
    lines.append("")
    lines.append("    org $000000")
    lines.append("    dc.l $00FFFFFE              ; Initial Stack Pointer")
    lines.append("    dc.l EntryPoint             ; Reset Vector")
    lines.append("    dcb.l 62, IntReturn         ; Exception / VBlank / HBlank Vectors")
    lines.append("")
    lines.append("; Sega Mega Drive / Genesis ROM Header ($000100 - $0001FF)")
    lines.append("    org $000100")
    lines.append("    dc.b 'SEGA MEGA DRIVE '")
    lines.append("    dc.b '(C)CC0  2026.DEC'")
    lines.append("    dc.b '12-TONE TORUS & LOOP COMPENDIUM                 '")
    lines.append("    dc.b '12-TONE TORUS & LOOP COMPENDIUM                 '")
    lines.append("    dc.b 'GM CC0-12TORUS-00'")
    lines.append("    dc.w $0000")
    lines.append("    dc.b 'J               '")
    lines.append("    dc.l $00000000, $0007FFFF")
    lines.append("    dc.l $00FF0000, $00FFFFFF")
    lines.append("    dc.b '            '")
    lines.append("    dc.b '                                        '")
    lines.append("    dc.b 'JUE             '")
    lines.append("")
    lines.append("    org $000200")
    lines.append("IntReturn:")
    lines.append("    rte")
    lines.append("")
    lines.append("EntryPoint:")
    lines.append("    move.w  #$2700,sr           ; Disable interrupts during init")
    lines.append("    move.b  $A10001,d0          ; Hardware version check for TMSS")
    lines.append("    andi.b  #$0F,d0")
    lines.append("    beq.s   .SkipTMSS")
    lines.append("    move.l  #'SEGA',TMSS_REG")
    lines.append(".SkipTMSS:")
    lines.append("    move.b  #$40,IO_CTRL1       ; Configure Controller Port 1 TH pin as output")
    lines.append("    move.b  #$40,IO_DATA1")
    lines.append("    bsr.w   InitVDP")
    lines.append("    bsr.w   LoadTiles")
    lines.append("    clr.w   RAM_SCALE_IDX")
    lines.append("    clr.w   RAM_MODE")
    lines.append("    clr.w   RAM_KEY_ROOT")
    lines.append("    clr.w   RAM_PAL_IDX")
    lines.append("    clr.w   RAM_PAD_CUR")
    lines.append("    clr.w   RAM_PAD_OLD")
    lines.append("    bsr.w   ApplyPalette")
    lines.append("    bsr.w   DrawScreen")
    lines.append("")
    lines.append("MainLoop:")
    lines.append("    bsr.w   WaitVBlank")
    lines.append("    bsr.w   ReadJoypad")
    lines.append("    move.w  RAM_PAD_NEW,d0")
    lines.append("    beq.s   MainLoop")
    lines.append("")
    lines.append("    ; Bit mapping in d0: 0=Up, 1=Down, 2=Left, 3=Right, 4=B, 5=C, 6=A, 7=Start")
    lines.append("    btst    #3,d0               ; Right -> Next scale")
    lines.append("    beq.s   .ChkLeft")
    lines.append("    move.w  RAM_SCALE_IDX,d1")
    lines.append("    addq.w  #1,d1")
    lines.append("    cmpi.w  #SCALE_COUNT,d1")
    lines.append("    blt.s   .SaveIdx")
    lines.append("    clr.w   d1")
    lines.append("    bra.s   .SaveIdx")
    lines.append("")
    lines.append(".ChkLeft:")
    lines.append("    btst    #2,d0               ; Left -> Prev scale")
    lines.append("    beq.s   .ChkDown")
    lines.append("    move.w  RAM_SCALE_IDX,d1")
    lines.append("    subq.w  #1,d1")
    lines.append("    bge.s   .SaveIdx")
    lines.append("    move.w  #SCALE_COUNT-1,d1")
    lines.append("    bra.s   .SaveIdx")
    lines.append("")
    lines.append(".ChkDown:")
    lines.append("    btst    #1,d0               ; Down -> +7 scales")
    lines.append("    beq.s   .ChkUp")
    lines.append("    move.w  RAM_SCALE_IDX,d1")
    lines.append("    addq.w  #7,d1")
    lines.append("    cmpi.w  #SCALE_COUNT,d1")
    lines.append("    blt.s   .SaveIdx")
    lines.append("    subi.w  #SCALE_COUNT,d1")
    lines.append("    bra.s   .SaveIdx")
    lines.append("")
    lines.append(".ChkUp:")
    lines.append("    btst    #0,d0               ; Up -> -7 scales")
    lines.append("    beq.s   .ChkBtnA")
    lines.append("    move.w  RAM_SCALE_IDX,d1")
    lines.append("    subq.w  #7,d1")
    lines.append("    bge.s   .SaveIdx")
    lines.append("    addi.w  #SCALE_COUNT,d1")
    lines.append(".SaveIdx:")
    lines.append("    move.w  d1,RAM_SCALE_IDX")
    lines.append("    bsr.w   DrawScreen")
    lines.append("    bra.w   MainLoop")
    lines.append("")
    lines.append(".ChkBtnA:")
    lines.append("    btst    #6,d0               ; Button A -> Toggle Guitar / Piano Strip")
    lines.append("    beq.s   .ChkBtnB")
    lines.append("    eori.w  #1,RAM_MODE")
    lines.append("    bsr.w   DrawScreen")
    lines.append("    bra.w   MainLoop")
    lines.append("")
    lines.append(".ChkBtnB:")
    lines.append("    btst    #4,d0               ; Button B -> Shift Keyboard Root (C/F#/Bb/Eb/D/A)")
    lines.append("    beq.s   .ChkBtnC")
    lines.append("    move.w  RAM_KEY_ROOT,d1")
    lines.append("    addq.w  #1,d1")
    lines.append("    cmpi.w  #6,d1")
    lines.append("    blt.s   .SaveRoot")
    lines.append("    clr.w   d1")
    lines.append(".SaveRoot:")
    lines.append("    move.w  d1,RAM_KEY_ROOT")
    lines.append("    bsr.w   DrawScreen")
    lines.append("    bra.w   MainLoop")
    lines.append("")
    lines.append(".ChkBtnC:")
    lines.append("    btst    #5,d0               ; Button C -> Cycle Theme Palette")
    lines.append("    beq.w   MainLoop")
    lines.append("    move.w  RAM_PAL_IDX,d1")
    lines.append("    addq.w  #1,d1")
    lines.append("    andi.w  #3,d1")
    lines.append("    move.w  d1,RAM_PAL_IDX")
    lines.append("    bsr.w   ApplyPalette")
    lines.append("    bra.w   MainLoop")
    lines.append("")
    lines.append("; ----------------------------------------------------------------------------")
    lines.append("; VDP & Joypad Routines")
    lines.append("; ----------------------------------------------------------------------------")
    lines.append("InitVDP:")
    lines.append("    lea     VDPRegs(pc),a0")
    lines.append("    move.w  #$8000,d0")
    lines.append("    moveq   #18,d1")
    lines.append(".RegLoop:")
    lines.append("    move.b  (a0)+,d0")
    lines.append("    move.w  d0,VDP_CTRL")
    lines.append("    addi.w  #$0100,d0")
    lines.append("    dbf     d1,.RegLoop")
    lines.append("    rts")
    lines.append("")
    lines.append("VDPRegs:")
    lines.append("    dc.b $04,$74,$30,$3C,$07,$54,$00,$00,$00,$00,$FF,$00,$81,$2E,$00,$02,$01,$00,$00")
    lines.append("    even")
    lines.append("")
    lines.append("WaitVBlank:")
    lines.append(".Wait1: move.w VDP_CTRL,d0")
    lines.append("    btst    #3,d0")
    lines.append("    bne.s   .Wait1")
    lines.append(".Wait2: move.w VDP_CTRL,d0")
    lines.append("    btst    #3,d0")
    lines.append("    beq.s   .Wait2")
    lines.append("    rts")
    lines.append("")
    lines.append("ReadJoypad:")
    lines.append("    move.w  RAM_PAD_CUR,RAM_PAD_OLD")
    lines.append("    move.b  #$40,IO_DATA1       ; TH = 1 -> C, B, Right, Left, Down, Up")
    lines.append("    nop")
    lines.append("    nop")
    lines.append("    move.b  IO_DATA1,d0")
    lines.append("    andi.w  #$003F,d0")
    lines.append("    move.b  #$00,IO_DATA1       ; TH = 0 -> Start, A, 0, 0, Down, Up")
    lines.append("    nop")
    lines.append("    nop")
    lines.append("    move.b  IO_DATA1,d1")
    lines.append("    andi.w  #$0030,d1")
    lines.append("    lsl.w   #2,d1               ; Shift Start/A into bits 7..6")
    lines.append("    or.w    d1,d0")
    lines.append("    not.w   d0                  ; Invert active-low to active-high")
    lines.append("    andi.w  #$00FF,d0")
    lines.append("    move.w  d0,RAM_PAD_CUR")
    lines.append("    move.w  RAM_PAD_OLD,d1")
    lines.append("    not.w   d1")
    lines.append("    and.w   d0,d1")
    lines.append("    move.w  d1,RAM_PAD_NEW")
    lines.append("    rts")
    lines.append("")
    lines.append("ApplyPalette:")
    lines.append("    move.l  #$C0000000,VDP_CTRL ; CRAM Write at $0000")
    lines.append("    move.w  RAM_PAL_IDX,d0")
    lines.append("    lsl.w   #5,d0               ; 16 words (32 bytes) per palette")
    lines.append("    lea     Palettes(pc),a0")
    lines.append("    adda.w  d0,a0")
    lines.append("    moveq   #15,d1")
    lines.append(".PalLoop:")
    lines.append("    move.w  (a0)+,VDP_DATA")
    lines.append("    dbf     d1,.PalLoop")
    lines.append("    rts")
    lines.append("")
    lines.append("; 4 Themes x 16 CRAM Colors ($0BGR): 0=BG, 1=Text, 2=Muted, 3=Active, 4=Inactive, 5=Root, 6=WhiteKey, 7=BlackKey")
    lines.append("Palettes:")
    lines.append("    ; 0: Grimoire Obsidian")
    lines.append("    dc.w $0000,$0EEE,$0888,$022E,$0222,$000A,$0DDD,$0111,$0444,$008E,$0000,$0000,$0000,$0000,$0000,$0000")
    lines.append("    ; 1: Studio Light")
    lines.append("    dc.w $0EEE,$0111,$0666,$022E,$0CCC,$000A,$0FFF,$0222,$0888,$006C,$0000,$0000,$0000,$0000,$0000,$0000")
    lines.append("    ; 2: Stained Glass Cathedral")
    lines.append("    dc.w $0201,$0EEE,$088A,$0E4A,$0312,$0A26,$0DDE,$0102,$04AE,$02CE,$0000,$0000,$0000,$0000,$0000,$0000")
    lines.append("    ; 3: JP86 Synthwave")
    lines.append("    dc.w $0202,$0FEE,$0A6A,$0E2E,$0414,$080A,$0EDD,$0202,$0E82,$02EE,$0000,$0000,$0000,$0000,$0000,$0000")
    lines.append("")
    lines.append("; ----------------------------------------------------------------------------")
    lines.append("; 1bpp ASCII Font ($20..$5F) + Solid Block Tiles ($60..$67) -> 4bpp VRAM")
    lines.append("; ----------------------------------------------------------------------------")
    lines.append("LoadTiles:")
    lines.append("    move.l  #$44000000,VDP_CTRL ; VRAM Write at $0400 (Tile $20)")
    lines.append("    lea     Font1BPP(pc),a0")
    lines.append("    move.w  #(64*8)-1,d2        ; 64 chars x 8 rows")
    lines.append(".CharRow:")
    lines.append("    move.b  (a0)+,d0")
    lines.append("    clr.l   d1")
    lines.append("    moveq   #7,d3")
    lines.append(".BitLoop:")
    lines.append("    lsl.l   #4,d1")
    lines.append("    btst    d3,d0")
    lines.append("    beq.s   .NextBit")
    lines.append("    ori.l   #1,d1               ; Color index 1 (Text)")
    lines.append(".NextBit:")
    lines.append("    dbf     d3,.BitLoop")
    lines.append("    move.l  d1,VDP_DATA")
    lines.append("    dbf     d2,.CharRow")
    lines.append("")
    lines.append("    ; Solid Color Block Tiles $60..$67 (Colors 0..7)")
    lines.append("    moveq   #0,d4")
    lines.append(".BlockTile:")
    lines.append("    move.l  d4,d1")
    lines.append("    move.l  d4,d0")
    lines.append("    lsl.l   #4,d0")
    lines.append("    or.l    d0,d1")
    lines.append("    move.l  d1,d0")
    lines.append("    lsl.l   #8,d0")
    lines.append("    or.l    d0,d1")
    lines.append("    move.l  d1,d0")
    lines.append("    swap    d0")
    lines.append("    or.l    d0,d1               ; 8 pixels of color d4")
    lines.append("    moveq   #7,d2")
    lines.append(".BlockRow:")
    lines.append("    move.l  d1,VDP_DATA")
    lines.append("    dbf     d2,.BlockRow")
    lines.append("    addq.w  #1,d4")
    lines.append("    cmpi.w  #8,d4")
    lines.append("    blt.s   .BlockTile")
    lines.append("    rts")
    lines.append("")
    lines.append("; ----------------------------------------------------------------------------")
    lines.append("; Screen Renderer (Plane A @ $C000, 64x32 cells, 40x28 visible)")
    lines.append("; ----------------------------------------------------------------------------")
    lines.append("DrawScreen:")
    lines.append("    tst.w   RAM_PAL_IDX")
    lines.append("    bne.s   .SkipScalePal")
    lines.append("    move.w  RAM_SCALE_IDX,d0")
    lines.append("    mulu.w  #6,d0")
    lines.append("    lea     ScaleColors(pc),a0")
    lines.append("    adda.w  d0,a0")
    lines.append("    move.l  #$C0060000,VDP_CTRL")
    lines.append("    move.w  (a0)+,VDP_DATA")
    lines.append("    move.w  (a0)+,VDP_DATA")
    lines.append("    move.w  (a0)+,VDP_DATA")
    lines.append(".SkipScalePal:")
    lines.append("    ; Clear Plane A ($C000..$CFFF)")
    lines.append("    move.l  #$40000003,VDP_CTRL")
    lines.append("    move.w  #(64*28)-1,d0")
    lines.append(".ClrLoop:")
    lines.append("    move.w  #$0020,VDP_DATA")
    lines.append("    dbf     d0,.ClrLoop")
    lines.append("")
    lines.append("    ; Look up Scale Entry: 64 bytes per scale")
    lines.append("    move.w  RAM_SCALE_IDX,d0")
    lines.append("    lsl.w   #6,d0")
    lines.append("    lea     ScaleTable(pc),a2")
    lines.append("    adda.w  d0,a2               ; a2 -> [bitmask.w, name[30], formula[32]]")
    lines.append("    move.w  (a2)+,d5            ; d5 = 12-bit scale bitmask (bit 0 = root)")
    lines.append("")
    lines.append("    ; Row 1, Col 2: Scale Title (30 chars)")
    lines.append("    move.l  #$40840003,VDP_CTRL ; $C000 + (1*64 + 2)*2 = $C084")
    lines.append("    movea.l a2,a0")
    lines.append("    moveq   #29,d1")
    lines.append("    bsr.w   PrintFixed")
    lines.append("")
    lines.append("    ; Row 3, Col 2: Formula & Degrees (32 chars)")
    lines.append("    move.l  #$41840003,VDP_CTRL ; $C000 + (3*64 + 2)*2 = $C184")
    lines.append("    lea     30(a2),a0")
    lines.append("    moveq   #31,d1")
    lines.append("    bsr.w   PrintFixed")
    lines.append("")
    lines.append("    ; Draw 12-Segment Torus Clock on Left (Cols 4..13, Rows 6..15)")
    lines.append("    lea     TorusCoords(pc),a3")
    lines.append("    moveq   #0,d6               ; semitone 0..11")
    lines.append(".TorusLoop:")
    lines.append("    move.w  (a3)+,d0            ; VRAM command offset for top-left of 2x2 cell")
    lines.append("    move.w  #$0064,d2           ; Tile $64 = Inactive")
    lines.append("    btst    d6,d5")
    lines.append("    beq.s   .DrawSeg")
    lines.append("    move.w  #$0063,d2           ; Tile $63 = Active")
    lines.append("    tst.w   d6")
    lines.append("    bne.s   .DrawSeg")
    lines.append("    move.w  #$0065,d2           ; Tile $65 = Root")
    lines.append(".DrawSeg:")
    lines.append("    bsr.w   Draw2x2")
    lines.append("    addq.w  #1,d6")
    lines.append("    cmpi.w  #12,d6")
    lines.append("    blt.s   .TorusLoop")
    lines.append("")
    lines.append("    ; Draw 16-Step Loop Strip on Right (Cols 18..33, Rows 9..12)")
    lines.append("    move.w  RAM_KEY_ROOT,d0")
    lines.append("    lea     RootShifts(pc),a4")
    lines.append("    move.b  (a4,d0.w),d4        ; d4 = root semitone shift (0,6,10,3,2,9)")
    lines.append("    moveq   #0,d6               ; step 0..15")
    lines.append(".StripLoop:")
    lines.append("    move.w  d6,d7")
    lines.append("    cmpi.w  #12,d7")
    lines.append("    blt.s   .ModOK")
    lines.append("    subi.w  #12,d7")
    lines.append(".ModOK:")
    lines.append("    move.w  #$0064,d2           ; Inactive")
    lines.append("    tst.w   RAM_MODE")
    lines.append("    beq.s   .CheckActive")
    lines.append("    ; Piano Mode: check if (root + step) % 12 is a black key (1,3,6,8,10)")
    lines.append("    move.w  d7,d1")
    lines.append("    add.w   d4,d1")
    lines.append("    cmpi.w  #12,d1")
    lines.append("    blt.s   .AbsOK")
    lines.append("    subi.w  #12,d1")
    lines.append(".AbsOK:")
    lines.append("    move.w  #$0066,d2           ; White key off")
    lines.append("    lea     BlackKeyMask(pc),a5")
    lines.append("    tst.b   (a5,d1.w)")
    lines.append("    beq.s   .CheckActive")
    lines.append("    move.w  #$0067,d2           ; Black key off")
    lines.append(".CheckActive:")
    lines.append("    btst    d7,d5")
    lines.append("    beq.s   .PlotCell")
    lines.append("    move.w  #$0063,d2           ; Active scale note")
    lines.append("    tst.w   d6")
    lines.append("    bne.s   .PlotCell")
    lines.append("    move.w  #$0065,d2           ; Root 0")
    lines.append(".PlotCell:")
    lines.append("    ; Write 1x3 vertical bar at Row 9..11, Col (18 + d6)")
    lines.append("    move.w  #18,d0")
    lines.append("    add.w   d6,d0")
    lines.append("    add.w   d0,d0               ; x * 2")
    lines.append("    addi.w  #$0480,d0           ; Row 9 ($0480)")
    lines.append("    bsr.w   PlotVBar3")
    lines.append("    addq.w  #1,d6")
    lines.append("    cmpi.w  #16,d6")
    lines.append("    blt.s   .StripLoop")
    lines.append("")
    lines.append("    ; Row 24, Col 2: Controls Legend")
    lines.append("    move.l  #$4C040003,VDP_CTRL ; Row 24, Col 2")
    lines.append("    lea     HelpBanner(pc),a0")
    lines.append("    moveq   #35,d1")
    lines.append("    bsr.w   PrintFixed")
    lines.append("")
    lines.append("    ; Row 26, Col 2: Dedication")
    lines.append("    move.l  #$4D040003,VDP_CTRL ; Row 26, Col 2")
    lines.append("    lea     DedicationTxt(pc),a0")
    lines.append("    moveq   #35,d1")
    lines.append("    bsr.w   PrintFixed")
    lines.append("    rts")
    lines.append("")
    lines.append("PrintFixed:")
    lines.append("    clr.w   d0")
    lines.append("    move.b  (a0)+,d0")
    lines.append("    move.w  d0,VDP_DATA")
    lines.append("    dbf     d1,PrintFixed")
    lines.append("    rts")
    lines.append("")
    lines.append("Draw2x2:")
    lines.append("    ; d0 = Plane A byte offset, d2 = tile word")
    lines.append("    move.w  d0,d1")
    lines.append("    bsr.s   SetPlaneA")
    lines.append("    move.w  d2,VDP_DATA")
    lines.append("    move.w  d2,VDP_DATA")
    lines.append("    move.w  d0,d1")
    lines.append("    addi.w  #128,d1             ; Next row (+64 words)")
    lines.append("    bsr.s   SetPlaneA")
    lines.append("    move.w  d2,VDP_DATA")
    lines.append("    move.w  d2,VDP_DATA")
    lines.append("    rts")
    lines.append("")
    lines.append("PlotVBar3:")
    lines.append("    move.w  d0,d1")
    lines.append("    bsr.s   SetPlaneA")
    lines.append("    move.w  d2,VDP_DATA")
    lines.append("    move.w  d0,d1")
    lines.append("    addi.w  #128,d1")
    lines.append("    bsr.s   SetPlaneA")
    lines.append("    move.w  d2,VDP_DATA")
    lines.append("    move.w  d0,d1")
    lines.append("    addi.w  #256,d1")
    lines.append("    bsr.s   SetPlaneA")
    lines.append("    move.w  d2,VDP_DATA")
    lines.append("    rts")
    lines.append("")
    lines.append("SetPlaneA:")
    lines.append("    andi.l  #$0000FFFF,d1")
    lines.append("    ori.w   #$4000,d1")
    lines.append("    swap    d1")
    lines.append("    ori.l   #$00000003,d1")
    lines.append("    move.l  d1,VDP_CTRL")
    lines.append("    rts")
    lines.append("")
    lines.append("; 12 Clock Positions around Center (Col 8, Row 10) in Plane A byte offsets")
    lines.append("TorusCoords:")
    lines.append("    dc.w (6*64+8)*2             ; 0 (12 o'clock - Root)")
    lines.append("    dc.w (6*64+10)*2            ; 1")
    lines.append("    dc.w (8*64+12)*2            ; 2")
    lines.append("    dc.w (10*64+12)*2           ; 3 (3 o'clock)")
    lines.append("    dc.w (12*64+12)*2           ; 4")
    lines.append("    dc.w (14*64+10)*2           ; 5")
    lines.append("    dc.w (14*64+8)*2            ; 6 (6 o'clock)")
    lines.append("    dc.w (14*64+6)*2            ; 7")
    lines.append("    dc.w (12*64+4)*2            ; 8")
    lines.append("    dc.w (10*64+4)*2            ; 9 (9 o'clock)")
    lines.append("    dc.w (8*64+4)*2             ; 10")
    lines.append("    dc.w (6*64+6)*2             ; 11")
    lines.append("")
    lines.append("RootShifts:")
    lines.append("    dc.b 0,6,10,3,2,9           ; C, F#, Bb, Eb, D, A")
    lines.append("BlackKeyMask:")
    lines.append("    dc.b 0,1,0,1,0,0,1,0,1,0,1,0")
    lines.append("HelpBanner:")
    lines.append("    dc.b 'D-PAD:SCALE  A:MODE  B:ROOT  C:THEME'")
    lines.append("DedicationTxt:")
    lines.append("    dc.b 'DEDICATED TO MIRCEA KITSUNE  *  CC0 '")
    lines.append("    even")
    lines.append("")
    lines.append("; Minimalist 8x8 1bpp Uppercase/Digit/Symbol Font ($20..$5F)")
    lines.append("Font1BPP:")
    glyphs = {
        " ": [0,0,0,0,0,0,0,0],
        "!": [0x18,0x18,0x18,0x18,0x18,0x00,0x18,0x00],
        "#": [0x24,0x7E,0x24,0x24,0x7E,0x24,0x00,0x00],
        "(": [0x0C,0x18,0x30,0x30,0x30,0x18,0x0C,0x00],
        ")": [0x30,0x18,0x0C,0x0C,0x0C,0x18,0x30,0x00],
        "*": [0x00,0x24,0x18,0x7E,0x18,0x24,0x00,0x00],
        "+": [0x00,0x18,0x18,0x7E,0x18,0x18,0x00,0x00],
        ",": [0x00,0x00,0x00,0x00,0x00,0x18,0x18,0x30],
        "-": [0x00,0x00,0x00,0x7E,0x00,0x00,0x00,0x00],
        ".": [0x00,0x00,0x00,0x00,0x00,0x18,0x18,0x00],
        "/": [0x06,0x0C,0x18,0x30,0x60,0x40,0x00,0x00],
        "0": [0x3C,0x66,0x6E,0x76,0x66,0x3C,0x00,0x00],
        "1": [0x18,0x38,0x18,0x18,0x18,0x7E,0x00,0x00],
        "2": [0x3C,0x66,0x0C,0x18,0x30,0x7E,0x00,0x00],
        "3": [0x3C,0x66,0x1C,0x06,0x66,0x3C,0x00,0x00],
        "4": [0x0C,0x1C,0x3C,0x6C,0x7E,0x0C,0x00,0x00],
        "5": [0x7E,0x60,0x7C,0x06,0x66,0x3C,0x00,0x00],
        "6": [0x1C,0x30,0x7C,0x66,0x66,0x3C,0x00,0x00],
        "7": [0x7E,0x06,0x0C,0x18,0x30,0x30,0x00,0x00],
        "8": [0x3C,0x66,0x3C,0x66,0x66,0x3C,0x00,0x00],
        "9": [0x3C,0x66,0x3E,0x06,0x0C,0x38,0x00,0x00],
        ":": [0x00,0x18,0x18,0x00,0x18,0x18,0x00,0x00],
        "A": [0x18,0x3C,0x66,0x7E,0x66,0x66,0x00,0x00],
        "B": [0x7C,0x66,0x7C,0x66,0x66,0x7C,0x00,0x00],
        "C": [0x3C,0x66,0x60,0x60,0x66,0x3C,0x00,0x00],
        "D": [0x78,0x6C,0x66,0x66,0x6C,0x78,0x00,0x00],
        "E": [0x7E,0x60,0x7C,0x60,0x60,0x7E,0x00,0x00],
        "F": [0x7E,0x60,0x7C,0x60,0x60,0x60,0x00,0x00],
        "G": [0x3C,0x66,0x60,0x6E,0x66,0x3E,0x00,0x00],
        "H": [0x66,0x66,0x7E,0x66,0x66,0x66,0x00,0x00],
        "I": [0x3C,0x18,0x18,0x18,0x18,0x3C,0x00,0x00],
        "J": [0x1E,0x0C,0x0C,0x0C,0x6C,0x38,0x00,0x00],
        "K": [0x66,0x6C,0x78,0x78,0x6C,0x66,0x00,0x00],
        "L": [0x60,0x60,0x60,0x60,0x60,0x7E,0x00,0x00],
        "M": [0x63,0x77,0x7F,0x6B,0x63,0x63,0x00,0x00],
        "N": [0x66,0x76,0x7E,0x7E,0x6E,0x66,0x00,0x00],
        "O": [0x3C,0x66,0x66,0x66,0x66,0x3C,0x00,0x00],
        "P": [0x7C,0x66,0x66,0x7C,0x60,0x60,0x00,0x00],
        "Q": [0x3C,0x66,0x66,0x6E,0x3C,0x0E,0x00,0x00],
        "R": [0x7C,0x66,0x66,0x7C,0x6C,0x66,0x00,0x00],
        "S": [0x3C,0x60,0x3C,0x06,0x06,0x3C,0x00,0x00],
        "T": [0x7E,0x18,0x18,0x18,0x18,0x18,0x00,0x00],
        "U": [0x66,0x66,0x66,0x66,0x66,0x3C,0x00,0x00],
        "V": [0x66,0x66,0x66,0x66,0x3C,0x18,0x00,0x00],
        "W": [0x63,0x63,0x6B,0x7F,0x77,0x63,0x00,0x00],
        "X": [0x66,0x3C,0x18,0x3C,0x66,0x66,0x00,0x00],
        "Y": [0x66,0x66,0x3C,0x18,0x18,0x18,0x00,0x00],
        "Z": [0x7E,0x0C,0x18,0x30,0x60,0x7E,0x00,0x00],
    }
    for code in range(0x20, 0x60):
        ch = chr(code)
        rows = glyphs.get(ch, [0,0,0,0,0,0,0,0])
        hex_bytes = ",".join(f"${b:02X}" for b in rows)
        lines.append(f"    dc.b {hex_bytes}    ; '{ch}'")

    lines.append("")
    lines.append(f"SCALE_COUNT     equ {len(scales)}")
    lines.append("ScaleTable:")
    for idx, sc in enumerate(scales, 1):
        mask = 0
        for pc in sc["pcs"]:
            mask |= (1 << (pc % 12))
        title = sanitize_ascii(f"{idx:02d}/{len(scales):02d} {sc['name']}").upper()[:30].ljust(30)
        info = sanitize_ascii(f"{sc['degrees']} | {sc['steps']}").upper()[:32].ljust(32)
        lines.append(f"    dc.w ${mask:04X}")
        lines.append(f"    dc.b '{title}'")
        lines.append(f"    dc.b '{info}'")

    lines.append("")
    lines.append("ScaleColors:")
    for sc in scales:
        c_on = _to_cram(sc["on"], 1.0) or 0x0EEE
        c_off = _to_cram(sc["on"], 0.25) or 0x0222
        c_root = _to_cram(sc["on"], 0.65) or 0x0AAA
        lines.append(f"    dc.w ${c_on:04X},${c_off:04X},${c_root:04X}")
    lines.append("    org $07FFFF")
    lines.append("    dc.b $00")
    lines.append("")

    with open(asm_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"Exported Sega Genesis 68000 ASM ROM source -> {asm_path} ({len(scales)} scales)")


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
        export_genesis_asm(selected, args.genesis_asm)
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
