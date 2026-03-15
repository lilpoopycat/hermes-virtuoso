#!/usr/bin/env python3
"""
HERMES ENSEMBLE — Jazz Fusion Backing Track Generator
Applies the Music Production Bible knowledge to create organic-sounding
jazz fusion with intricate drums, simple bass, and rich chord voicings.

Usage:
    cd ~/hermes_ensemble && source venv312/bin/activate
    python jazz_fusion_session.py
"""

import sys, os
import random
import math
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))

from render_engine import mix_stems, SAMPLE_RATE
from sample_drums import DrumKit
from sample_synth import SoundFontRenderer, GM_PROGRAMS
from ensemble_engine_v2 import MidiNote, parse_key, beat_to_sec

# ═══════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════

KEY = 'Dm'
BPM = 108
BARS = 16
STYLE = 'jazz_fusion'
OUTPUT = os.path.expanduser('~/hermes_ensemble/sessions/jazz_fusion_demo')
SEED = 42

# Jazz fusion chord progression (ii-V-I-vi type with extensions)
# Each entry: (root_offset_from_key, chord_type, duration_in_bars)
# We'll use a 4-bar repeating progression over Dm:
#   Dm9  | G13  | Cmaj9 | A7alt
#   (i)    (IV)   (VII)    (V/i)
# This gives us a modal jazz fusion sound

# ═══════════════════════════════════════════════════════════════════════
# HUMANIZATION ENGINE
# ═══════════════════════════════════════════════════════════════════════

class Humanizer:
    """Applies timing and velocity humanization to MIDI notes."""

    def __init__(self, seed=42):
        self.rng = random.Random(seed)

    def timing_offset(self, feel='medium', role='default'):
        """Return a timing offset in seconds based on feel and instrument role.
        
        Roles: kick, snare, hat, ride, bass, keys, ghost
        Feel: tight, medium, loose, laid_back, pushing
        """
        ranges = {
            'tight':     {'default': 0.004, 'kick': 0.003, 'snare': 0.005, 'hat': 0.006,
                          'ride': 0.005, 'bass': 0.003, 'keys': 0.005, 'ghost': 0.008},
            'medium':    {'default': 0.008, 'kick': 0.005, 'snare': 0.010, 'hat': 0.012,
                          'ride': 0.008, 'bass': 0.005, 'keys': 0.010, 'ghost': 0.015},
            'loose':     {'default': 0.015, 'kick': 0.008, 'snare': 0.018, 'hat': 0.020,
                          'ride': 0.012, 'bass': 0.008, 'keys': 0.015, 'ghost': 0.025},
            'laid_back': {'default': 0.012, 'kick': 0.008, 'snare': 0.015, 'hat': 0.015,
                          'ride': 0.010, 'bass': 0.010, 'keys': 0.012, 'ghost': 0.020},
        }
        r = ranges.get(feel, ranges['medium'])
        max_offset = r.get(role, r['default'])
        # Gaussian distribution centered on 0, 68% within ±max_offset
        offset = self.rng.gauss(0, max_offset * 0.6)
        return max(-max_offset * 1.5, min(max_offset * 1.5, offset))

    def laid_back_bias(self, amount=0.005):
        """Add a slight consistent late bias (laid-back feel)."""
        return abs(self.rng.gauss(amount, amount * 0.3))

    def velocity_humanize(self, base_vel, variance=8):
        """Add Gaussian velocity randomization."""
        v = base_vel + self.rng.gauss(0, variance)
        return max(1, min(127, int(round(v))))

    def accent_curve(self, beat_in_bar, beats_per_bar=4):
        """Return accent multiplier based on position in bar.
        Beat 1 = strongest, beat 3 = medium accent."""
        if beat_in_bar < 0.1:  # beat 1
            return 1.0
        elif abs(beat_in_bar - 2.0) < 0.1:  # beat 3
            return 0.93
        elif abs(beat_in_bar - 1.0) < 0.1 or abs(beat_in_bar - 3.0) < 0.1:  # 2 and 4
            return 0.88
        else:
            return 0.82


# ═══════════════════════════════════════════════════════════════════════
# JAZZ FUSION DRUM GENERATOR
# ═══════════════════════════════════════════════════════════════════════

def generate_jazz_fusion_drums(bpm, bars, seed=42):
    """Generate intricate jazz fusion drum patterns with:
    - Ride cymbal as primary timekeeper (jazz tradition)
    - Extensive ghost notes on snare
    - Syncopated kick patterns that breathe
    - Hi-hat foot on 2 and 4 (jazz tradition)
    - Fills at phrase boundaries
    - Cross-stick on light sections
    - Subtle dynamic arcs across phrases
    """
    h = Humanizer(seed)
    rng = random.Random(seed)
    pieces = {}

    def b2s(beat):
        return beat_to_sec(beat, bpm)

    def hit(piece, beat, dur_beats, vel, role='default'):
        """Place a hit with humanization applied."""
        if piece not in pieces:
            pieces[piece] = []

        # Apply timing humanization
        offset = h.timing_offset(feel='medium', role=role)
        # Jazz fusion has a slightly laid-back feel
        if role in ('snare', 'ghost', 'ride'):
            offset += h.laid_back_bias(0.003)

        actual_time = b2s(beat) + offset
        if actual_time < 0:
            actual_time = 0.0

        # Humanize velocity
        vel = h.velocity_humanize(vel, variance=6)

        pieces[piece].append(MidiNote(60, vel, actual_time, b2s(dur_beats)))

    # ─── MAIN LOOP ───
    for bar in range(bars):
        b = bar * 4  # beat offset for this bar
        bar_in_phrase = bar % 4  # 4-bar phrase structure
        is_phrase_end = (bar_in_phrase == 3)
        is_section_start = (bar % 8 == 0)
        phrase_intensity = 0.85 + 0.15 * (bar_in_phrase / 3.0)  # builds within phrase

        # ─── RIDE CYMBAL (the heartbeat of jazz) ───
        # Quarter notes with emphasis on beat 1, slight shuffle feel
        for beat in range(4):
            # Base velocity: beat 1 loudest, 2+4 medium, 3 slightly less
            if beat == 0:
                ride_vel = int(95 * phrase_intensity)
            elif beat == 2:
                ride_vel = int(88 * phrase_intensity)
            else:
                ride_vel = int(82 * phrase_intensity)

            hit('ride', b + beat, 0.4, ride_vel, role='ride')

            # Add ride "skip" notes on some &'s (jazz ride pattern)
            # Classic jazz ride: "ding ding-a ding ding-a" 
            # The "a" is a triplet feel skip note
            if beat in (0, 2):
                # Triplet skip on beats 1 and 3 (the signature jazz ride pattern)
                skip_beat = b + beat + 2.0/3.0  # triplet position
                skip_vel = int(55 * phrase_intensity)
                hit('ride', skip_beat, 0.15, skip_vel, role='ride')
            elif beat == 1 and rng.random() < 0.4:
                # Occasional skip on beat 2
                skip_beat = b + beat + 2.0/3.0
                skip_vel = int(48 * phrase_intensity)
                hit('ride', skip_beat, 0.12, skip_vel, role='ride')

        # Add ride bell hits on some beat 1s for accent
        if bar_in_phrase == 0 or (is_phrase_end and rng.random() < 0.5):
            hit('ride_bell', b, 0.5, int(100 * phrase_intensity), role='ride')

        # ─── HI-HAT FOOT (2 and 4 — the "chick") ───
        for beat in [1, 3]:  # beats 2 and 4
            hat_vel = int(65 * phrase_intensity)
            hit('hat_pedal', b + beat, 0.1, hat_vel, role='hat')

        # ─── KICK DRUM (syncopated, breathing) ───
        # Jazz fusion kick is conversational, not metronomic
        kick_patterns = [
            # Pattern A: beat 1 + and-of-2 + beat 4
            [(0, 100), (1.5, 75), (3.0, 80)],
            # Pattern B: beat 1 + and-of-3
            [(0, 105), (2.5, 78)],
            # Pattern C: beat 1 + beat 3 + and-of-4
            [(0, 98), (2.0, 82), (3.5, 72)],
            # Pattern D: just beat 1 and a ghost on the e-of-4
            [(0, 100), (3.25, 60)],
            # Pattern E: syncopated — and-of-1, beat 3
            [(0.5, 88), (2.0, 95)],
            # Pattern F: dotted — beat 1, dotted-quarter later
            [(0, 102), (1.5, 78), (3.0, 85)],
            # Pattern G: sparse — just beat 1
            [(0, 95)],
            # Pattern H: conversational — beat 1, e-of-2, and-of-3, beat 4
            [(0, 100), (1.25, 68), (2.5, 75), (3.0, 82)],
        ]

        # Pick a pattern — bias toward more active patterns as phrase builds
        if bar_in_phrase == 0:
            pattern = rng.choice(kick_patterns[:4])  # simpler on phrase start
        elif is_phrase_end:
            pattern = rng.choice(kick_patterns[3:])  # more complex at phrase end
        else:
            pattern = rng.choice(kick_patterns)

        for offset, vel in pattern:
            kick_vel = int(vel * phrase_intensity)
            hit('kick', b + offset, 0.3, kick_vel, role='kick')

        # ─── SNARE (ghost notes are EVERYTHING in jazz fusion) ───
        # Main snare: cross-stick on 2 and 4 for verse feel
        # With extensive ghost notes filling the spaces

        # Ghost note grid: 16th notes with probability
        ghost_positions = []
        for i in range(16):
            sixteenth = i * 0.25
            beat_pos = sixteenth % 1.0

            # Skip positions where main hits go (beats 2 and 4 area)
            if abs(sixteenth - 1.0) < 0.15 or abs(sixteenth - 3.0) < 0.15:
                continue

            # Ghost note probability varies by position
            if beat_pos in (0.0, 0.5):  # on the beat or on the &
                prob = 0.15
                vel_range = (25, 38)
            elif beat_pos == 0.25:  # "e" of the beat
                prob = 0.35
                vel_range = (20, 35)
            elif beat_pos == 0.75:  # "a" of the beat
                prob = 0.30
                vel_range = (22, 38)
            else:
                prob = 0.20
                vel_range = (18, 32)

            # Increase ghost density as phrase builds
            prob *= (0.7 + 0.3 * (bar_in_phrase / 3.0))

            if rng.random() < prob:
                ghost_vel = rng.randint(*vel_range)
                ghost_positions.append((sixteenth, ghost_vel))
                hit('snare', b + sixteenth, 0.08, ghost_vel, role='ghost')

        # Main backbeat: cross-stick or regular snare
        # Use cross-stick in first half, snare in second half (dynamic arc)
        use_crossstick = (bar < bars // 2) and not is_phrase_end
        for beat in [1, 3]:  # beats 2 and 4
            if use_crossstick:
                main_vel = int(78 * phrase_intensity)
                hit('snare_rim', b + beat, 0.15, main_vel, role='snare')
            else:
                main_vel = int(90 * phrase_intensity)
                hit('snare', b + beat, 0.2, main_vel, role='snare')

        # Occasional accent snare on the & of 4 (pickup to next bar)
        if rng.random() < 0.25 and not is_phrase_end:
            hit('snare', b + 3.5, 0.15, int(70 * phrase_intensity), role='snare')

        # ─── FILLS at phrase boundaries ───
        if is_phrase_end and bar < bars - 1:
            # Fill on the last beat or two of the phrase
            fill_type = rng.choice(['snare_roll', 'tom_cascade', 'kick_snare', 'subtle'])

            if fill_type == 'snare_roll':
                # 32nd note snare crescendo on beat 4
                for i in range(8):
                    t = b + 3.0 + i * 0.125
                    vel = 50 + int(i * 9)  # crescendo 50→122
                    # Fills rush slightly (3-5% tempo increase)
                    rush = -0.001 * i  # each hit slightly earlier
                    hit('snare', t, 0.06, vel, role='snare')

            elif fill_type == 'tom_cascade':
                # High tom → mid tom → floor tom
                for i, (tom, vel) in enumerate([
                    ('tom_high', 95), ('tom_high', 80),
                    ('tom_mid', 90), ('tom_mid', 75),
                    ('tom_floor', 100),
                ]):
                    t = b + 2.5 + i * 0.3
                    hit(tom, t, 0.2, vel, role='default')

                # Crash on beat 1 of next bar
                hit('crash', b + 4.0, 1.5, 105, role='ride')

            elif fill_type == 'kick_snare':
                # Kick-snare alternation
                for i in range(6):
                    t = b + 2.5 + i * 0.25
                    if i % 2 == 0:
                        hit('kick', t, 0.15, 90 + i * 3, role='kick')
                    else:
                        hit('snare', t, 0.1, 80 + i * 5, role='snare')

            elif fill_type == 'subtle':
                # Just a flam into beat 1 of next bar
                hit('snare', b + 3.75, 0.1, 55, role='ghost')  # grace note
                hit('snare', b + 3.78, 0.15, 95, role='snare')  # main

        # ─── CRASH on section starts ───
        if is_section_start and bar > 0:
            hit('crash', b, 2.0, 100, role='ride')

    # ─── Initial crash ───
    hit('crash', 0, 2.0, 105, role='ride')

    return pieces


# ═══════════════════════════════════════════════════════════════════════
# JAZZ FUSION BASS GENERATOR
# ═══════════════════════════════════════════════════════════════════════

def generate_jazz_fusion_bass(bpm, bars, root_class, intervals, seed=42):
    """Generate a simple but grooving jazz fusion bass part.
    
    Jazz fusion bass characteristics:
    - Mostly quarter and half notes (simple, solid foundation)
    - Root movement follows chord changes
    - Chromatic approach notes into chord tones
    - Occasional ghost notes (muted) for rhythmic texture
    - Slight swing feel
    - Velocity follows natural finger dynamics
    """
    h = Humanizer(seed)
    rng = random.Random(seed)
    notes = []

    def b2s(beat):
        return beat_to_sec(beat, bpm)

    # Jazz fusion chord progression (4-bar cycle):
    # Dm7 | G7 | Cmaj7 | A7
    # Root notes relative to D: D=0, G=5, C=10(or -2), A=7
    # In MIDI: D2=38, G2=43, C3=48, A2=45
    base_octave = 2  # bass register
    root_midi = root_class + (base_octave + 1) * 12  # D2 = 38

    chord_roots = [
        root_midi,          # i   (Dm)
        root_midi + 5,      # IV  (G)
        root_midi + 10,     # VII (C) — could also be -2
        root_midi + 7,      # V   (A)
    ]

    # Scale tones available for each chord (chord tones + approach notes)
    # Build from the dorian scale for the i chord context
    scale = []
    for oct in range(base_octave, base_octave + 2):
        for iv in intervals:
            midi = root_class + iv + (oct + 1) * 12
            if 30 <= midi <= 60:  # bass range
                scale.append(midi)
    scale = sorted(set(scale))

    for bar in range(bars):
        b = bar * 4
        chord_idx = bar % 4
        bar_in_phrase = bar % 4
        chord_root = chord_roots[chord_idx]

        # Ensure chord root is in playable range
        while chord_root < 36:
            chord_root += 12
        while chord_root > 55:
            chord_root -= 12

        # Find chord tones (root, 3rd, 5th, 7th approximations)
        third = chord_root + (3 if chord_idx in (0, 3) else 4)  # minor/major 3rd
        fifth = chord_root + 7
        seventh = chord_root + (10 if chord_idx in (0, 1) else 11)  # dom7 or maj7

        chord_tones = [chord_root, third, fifth, seventh]

        # ─── Pattern selection ───
        # Simple patterns that groove. Bass is the foundation, not the soloist.
        pattern_type = rng.choice([
            'root_groove', 'root_groove', 'root_groove',  # weighted toward simple
            'walking_light', 'walking_light',
            'root_fifth',
            'syncopated',
        ])

        if pattern_type == 'root_groove':
            # Root on 1, maybe root on 3, ghost note texture
            notes.append(MidiNote(
                chord_root,
                h.velocity_humanize(100, 5),
                b2s(b) + h.timing_offset('medium', 'bass'),
                b2s(1.8)  # held almost to beat 3 (legato 90%)
            ))

            # Beat 3: root or fifth
            if rng.random() < 0.6:
                p = chord_root if rng.random() < 0.5 else fifth
                while p > 55:
                    p -= 12
                notes.append(MidiNote(
                    p,
                    h.velocity_humanize(85, 6),
                    b2s(b + 2) + h.timing_offset('medium', 'bass'),
                    b2s(1.6)
                ))

            # Ghost note on the "a" of 2 or "e" of 3
            if rng.random() < 0.35:
                ghost_pos = rng.choice([1.75, 2.25])
                notes.append(MidiNote(
                    chord_root,  # pitch doesn't matter much for ghost
                    h.velocity_humanize(35, 8),
                    b2s(b + ghost_pos) + h.timing_offset('medium', 'ghost'),
                    b2s(0.08)  # very short = muted ghost note
                ))

        elif pattern_type == 'root_fifth':
            # Root on 1, fifth on 3 — classic simple pattern
            notes.append(MidiNote(
                chord_root,
                h.velocity_humanize(102, 5),
                b2s(b) + h.timing_offset('medium', 'bass'),
                b2s(1.7)
            ))
            notes.append(MidiNote(
                fifth if fifth <= 55 else fifth - 12,
                h.velocity_humanize(88, 5),
                b2s(b + 2) + h.timing_offset('medium', 'bass'),
                b2s(1.5)
            ))

            # Chromatic approach note into next bar's root
            if bar < bars - 1:
                next_root = chord_roots[(bar + 1) % 4]
                while next_root < 36:
                    next_root += 12
                while next_root > 55:
                    next_root -= 12
                # Approach from a half step below
                approach = next_root - 1
                notes.append(MidiNote(
                    approach,
                    h.velocity_humanize(72, 6),
                    b2s(b + 3.5) + h.timing_offset('medium', 'bass'),
                    b2s(0.4)  # short approach note
                ))

        elif pattern_type == 'walking_light':
            # Light walking bass: 4 quarter notes but keeping it simple
            walk_notes = [chord_root]

            # Beat 2: a chord tone or passing tone
            if rng.random() < 0.5:
                walk_notes.append(third if third <= 55 else third - 12)
            else:
                # Scale step between root and third
                step = chord_root + 2  # whole step up
                walk_notes.append(step)

            # Beat 3: fifth or approach to it
            walk_notes.append(fifth if fifth <= 55 else fifth - 12)

            # Beat 4: chromatic approach to next root, or scale tone
            if bar < bars - 1:
                next_root = chord_roots[(bar + 1) % 4]
                while next_root < 36:
                    next_root += 12
                while next_root > 55:
                    next_root -= 12
                approach = next_root + rng.choice([-1, -2, 1])
                walk_notes.append(approach)
            else:
                walk_notes.append(chord_root)

            for i, pitch in enumerate(walk_notes):
                vel_base = 98 if i == 0 else (82 if i == 2 else 78)
                # Walking bass note length: about 85% of quarter note (legato)
                dur = 0.85 if i < 3 else 0.7
                notes.append(MidiNote(
                    max(30, min(60, pitch)),
                    h.velocity_humanize(vel_base, 5),
                    b2s(b + i) + h.timing_offset('medium', 'bass'),
                    b2s(dur)
                ))

        elif pattern_type == 'syncopated':
            # Syncopated: beat 1, &-of-2, beat 4
            notes.append(MidiNote(
                chord_root,
                h.velocity_humanize(105, 5),
                b2s(b) + h.timing_offset('medium', 'bass'),
                b2s(1.3)
            ))
            notes.append(MidiNote(
                fifth if fifth <= 55 else fifth - 12,
                h.velocity_humanize(82, 6),
                b2s(b + 1.5) + h.timing_offset('medium', 'bass'),
                b2s(1.2)
            ))
            notes.append(MidiNote(
                chord_root,
                h.velocity_humanize(78, 6),
                b2s(b + 3) + h.timing_offset('medium', 'bass'),
                b2s(0.8)
            ))

    return notes


# ═══════════════════════════════════════════════════════════════════════
# JAZZ FUSION KEYS GENERATOR (Rhodes / Electric Piano)
# ═══════════════════════════════════════════════════════════════════════

def generate_jazz_fusion_keys(bpm, bars, root_class, intervals, seed=42):
    """Generate jazz fusion keyboard part with:
    - Extended chord voicings (7ths, 9ths, 11ths)
    - Rhythmic comping (not just whole-note pads)
    - Syncopated stabs and sustained chords alternating
    - Velocity dynamics that breathe with the phrase
    """
    h = Humanizer(seed + 100)  # different seed from drums
    rng = random.Random(seed + 100)
    notes = []

    def b2s(beat):
        return beat_to_sec(beat, bpm)

    # Jazz voicings — rootless or with extensions
    # For Dm7: we voice as F A C E (3rd, 5th, 7th, 9th) — rootless voicing
    # For G7:  B D F A (or B F A D) — rootless dom7
    # For Cmaj7: E G B D (or E B D G) — rootless maj7  
    # For A7:  C# E G Bb (or C# G Bb E) — rootless dom7

    root_midi_base = root_class + 4 * 12  # octave 4 for chord voicing

    # Build proper jazz voicings relative to each chord root
    # Using rootless voicings (no root — bass has it)
    chord_voicings = {
        0: {  # i chord (Dm7) — 3rd, 5th, 7th, 9th
            'spread': [root_midi_base + 3, root_midi_base + 7,
                       root_midi_base + 10, root_midi_base + 14],
            'tight':  [root_midi_base + 3, root_midi_base + 7,
                       root_midi_base + 10],
            'open':   [root_midi_base - 2, root_midi_base + 3,
                       root_midi_base + 7, root_midi_base + 10,
                       root_midi_base + 14],
        },
        1: {  # IV chord (G7) — B F A D
            'spread': [root_midi_base + 8, root_midi_base + 2 + 12,
                       root_midi_base + 5 + 12, root_midi_base + 12],
            'tight':  [root_midi_base + 5, root_midi_base + 8,
                       root_midi_base + 12],
            'open':   [root_midi_base - 1, root_midi_base + 5,
                       root_midi_base + 8, root_midi_base + 12,
                       root_midi_base + 14],
        },
        2: {  # VII chord (Cmaj7) — E G B D
            'spread': [root_midi_base + 4, root_midi_base + 7,
                       root_midi_base + 11, root_midi_base + 14],
            'tight':  [root_midi_base + 4, root_midi_base + 7,
                       root_midi_base + 11],
            'open':   [root_midi_base - 3, root_midi_base + 4,
                       root_midi_base + 7, root_midi_base + 11,
                       root_midi_base + 14],
        },
        3: {  # V chord (A7) — C# E G Bb
            'spread': [root_midi_base + 1, root_midi_base + 4,
                       root_midi_base + 7, root_midi_base + 10],
            'tight':  [root_midi_base + 1, root_midi_base + 4,
                       root_midi_base + 7],
            'open':   [root_midi_base - 2, root_midi_base + 1,
                       root_midi_base + 4, root_midi_base + 7,
                       root_midi_base + 10],
        },
    }

    # ─── Comping Rhythm Patterns ───
    # Jazz comping is all about syncopation and leaving space
    comp_patterns = [
        # Pattern A: Charleston-style — beat 1 + and-of-2
        [('stab', 0, 0.6), ('stab', 1.5, 0.4)],
        # Pattern B: beat 1 held + stab on and-of-3
        [('sustain', 0, 2.2), ('stab', 2.5, 0.35)],
        # Pattern C: and-of-1 + beat 3
        [('stab', 0.5, 0.5), ('sustain', 2, 1.8)],
        # Pattern D: just a long sustained chord (let it breathe)
        [('sustain', 0, 3.5)],
        # Pattern E: syncopated stabs — and-of-1, and-of-2, beat 4
        [('stab', 0.5, 0.3), ('stab', 1.5, 0.3), ('stab', 3.0, 0.8)],
        # Pattern F: dotted quarter push
        [('stab', 0, 0.7), ('stab', 1.5, 0.7), ('stab', 3.0, 0.9)],
        # Pattern G: beat 1 + anticipation of next bar
        [('sustain', 0, 2.5), ('stab', 3.5, 0.5)],
        # Pattern H: rest — silence is golden in jazz
        [],
    ]

    for bar in range(bars):
        b = bar * 4
        chord_idx = bar % 4
        bar_in_phrase = bar % 4
        phrase_intensity = 0.75 + 0.25 * (bar_in_phrase / 3.0)

        # Pick voicing type based on context
        if bar_in_phrase == 0:
            voicing_type = rng.choice(['spread', 'open'])
        elif bar_in_phrase == 3:
            voicing_type = rng.choice(['tight', 'spread'])
        else:
            voicing_type = rng.choice(['spread', 'tight', 'tight'])

        chord = chord_voicings[chord_idx][voicing_type]

        # Pick comp rhythm
        if bar_in_phrase == 3:
            # More active at end of phrase
            pattern = rng.choice(comp_patterns[:3] + comp_patterns[4:7])
        elif rng.random() < 0.12:
            pattern = comp_patterns[7]  # occasional rest
        else:
            pattern = rng.choice(comp_patterns[:7])

        for comp_type, offset, dur in pattern:
            base_vel = 72 if comp_type == 'sustain' else 82
            vel = int(base_vel * phrase_intensity)

            # Each note in the chord gets slightly different timing and velocity
            for i, pitch in enumerate(chord):
                note_vel = h.velocity_humanize(vel - i * 2, 4)  # lower notes slightly softer
                note_time = b2s(b + offset) + h.timing_offset('medium', 'keys')
                # Slight stagger in chord voicing (bottom note first, like a real hand)
                stagger = i * 0.005  # 5ms per note in the chord
                notes.append(MidiNote(
                    pitch,
                    note_vel,
                    note_time + stagger,
                    b2s(dur)
                ))

    return notes


# ═══════════════════════════════════════════════════════════════════════
# RENDER AND MIX
# ═══════════════════════════════════════════════════════════════════════

def main():
    root_class, intervals, root_name, scale_name = parse_key(KEY)
    duration = (BARS * 4 * 60.0) / BPM

    print('═' * 60)
    print('  HERMES ENSEMBLE — Jazz Fusion Backing Track')
    print('═' * 60)
    print(f'  Key: {root_name} {scale_name}')
    print(f'  BPM: {BPM}')
    print(f'  Bars: {BARS} ({duration:.1f}s)')
    print(f'  Progression: Dm9 → G13 → Cmaj9 → A7alt (4-bar cycle)')
    print('─' * 60)
    print()

    stems = {}

    # ─── DRUMS ───
    print('  [DRUMS] CrocellKit — Intricate jazz fusion groove')
    drum_pieces = generate_jazz_fusion_drums(BPM, BARS, seed=SEED)
    kit = DrumKit()
    total_hits = 0
    for piece, notes_list in sorted(drum_pieces.items()):
        total_hits += len(notes_list)
        vels = [n.velocity for n in notes_list]
        print(f'    {piece:15s} {len(notes_list):3d} hits  '
              f'(vel {min(vels):3d}-{max(vels):3d}, avg {sum(vels)//len(vels):3d})')
    print(f'    {"TOTAL":15s} {total_hits:3d} hits')

    drums_raw = kit.render_pattern(drum_pieces, duration, volume=1.0)
    peak = np.max(np.abs(drums_raw))
    if peak > 0:
        drums_raw = drums_raw / peak * 0.72
    stems['DRUMS'] = drums_raw
    print(f'    Rendered. Peak normalized to 0.72')

    # ─── BASS ───
    print()
    print('  [BASS] Fretless Bass — Simple groove, chord tones + approach notes')
    bass_notes = generate_jazz_fusion_bass(BPM, BARS, root_class, intervals, seed=SEED)
    sf = SoundFontRenderer()
    print(f'    {len(bass_notes)} notes generated')

    # Use fretless bass for jazz fusion warmth
    stems['BASS'] = sf.render(bass_notes, 'fretless_bass', volume=0.78, pan=0.0)
    print(f'    Rendered via FluidSynth (fretless_bass, GM #35)')

    # ─── KEYS ───
    print()
    print('  [KEYS] Rhodes Electric Piano — Jazz voicings, syncopated comping')
    keys_notes = generate_jazz_fusion_keys(BPM, BARS, root_class, intervals, seed=SEED)
    print(f'    {len(keys_notes)} notes generated')

    # Rhodes/electric piano for that fusion sound
    stems['KEYS'] = sf.render(keys_notes, 'electric_piano', volume=0.55, pan=0.12)
    print(f'    Rendered via FluidSynth (electric_piano, GM #4)')

    # ─── MIX ───
    print()
    print('  [MIX] Saving stems + master...')
    os.makedirs(OUTPUT, exist_ok=True)
    paths = mix_stems(stems, OUTPUT)

    print()
    print('═' * 60)
    print(f'  Output: {OUTPUT}/')
    print('─' * 60)
    print('  Stems:')
    for name, path in paths.items():
        label = 'MASTER' if name == '_master' else name
        print(f'    {label:12s} → {os.path.basename(path)}')
    print()
    print(f'  Play: aplay {paths["_master"]}')
    print('═' * 60)


if __name__ == '__main__':
    main()
