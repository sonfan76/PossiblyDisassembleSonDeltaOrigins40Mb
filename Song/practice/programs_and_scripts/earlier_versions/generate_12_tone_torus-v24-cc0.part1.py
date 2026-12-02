#!/usr/bin/env python3
"""
12-Tone Torus & Dual-Instrument Loop Compendium Generator (Devuan Linux Ready)
Dedicated to the Public Domain under CC0 1.0 Universal:
https://creativecommons.org/publicdomain/zero/1.0/

Dependencies on Devuan Linux:
    sudo apt update && sudo apt install -y weasyprint

Usage Examples:
    python3 generate_12_tone_torus-v24-cc0.py
    python3 generate_12_tone_torus-v24-cc0.py --book --covers-theme grimoire
    python3 generate_12_tone_torus-v24-cc0.py --theme stained-glass --book -o stained_glass_book.pdf
"""

import argparse
import base64
import math
import os
import re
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

COVER_FONTS = {
    "metal": '"Cinzel", "Trajan Pro", "Palatino Linotype", "URW Palladio L", "Liberation Serif", "DejaVu Serif", Georgia, serif',
    "gothic": '"UnifrakturMaguntia", "Old English Text MT", "URW Chancery L", "Liberation Serif", "DejaVu Serif", serif',
    "classic": '"Liberation Serif", "DejaVu Serif", Georgia, "Times New Roman", serif',
    "modern": '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Liberation Sans", "DejaVu Sans", sans-serif',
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
