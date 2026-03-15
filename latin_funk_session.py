#!/usr/bin/env python3
"""
HERMES ENSEMBLE — Latin Funk Groove
Ab Minor, single-chord vamp, heavy groove.

Structure:
  Bars 1-2:   Drum solo intro (building, establishing the groove)
  Bars 3-28:  Full groove — drums + keys vamping hard

No chord changes. Just POCKET.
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
# CONFIG
# ═══════════════════════════════════════════════════════════════════════

KEY = 'Abm'
BPM = 108
BARS = 28           # ~62 seconds at 108 BPM
DRUM_INTRO_BARS = 2
SEED = 77
OUTPUT = os.path.expanduser('~/hermes_ensemble/sessions/latin_funk_abm')

# ═══════════════════════════════════════════════════════════════════════
# HUMANIZER (same proven engine from jazz fusion)
# ═══════════════════════════════════════════════════════════════════════

class Humanizer:
    def __init__(self, seed=42):
        self.rng = random.Random(seed)

    def timing(self, feel='medium', role='default'):
        ranges = {
            'tight':  {'default': 0.004, 'kick': 0.003, 'snare': 0.004,
                       'hat': 0.005, 'ride': 0.004, 'ghost': 0.007,
                       'keys': 0.005, 'conga': 0.005, 'cowbell': 0.003},
            'medium': {'default': 0.007, 'kick': 0.004, 'snare': 0.008,
                       'hat': 0.010, 'ride': 0.007, 'ghost': 0.013,
                       'keys': 0.009, 'conga': 0.008, 'cowbell': 0.005},
            'loose':  {'default': 0.012, 'kick': 0.007, 'snare': 0.013,
                       'hat': 0.016, 'ride': 0.010, 'ghost': 0.020,
                       'keys': 0.013, 'conga': 0.012, 'cowbell': 0.008},
        }
        r = ranges.get(feel, ranges['medium'])
        mx = r.get(role, r['default'])
        offset = self.rng.gauss(0, mx * 0.6)
        return max(-mx * 1.5, min(mx * 1.5, offset))

    def vel(self, base, variance=7):
        v = base + self.rng.gauss(0, variance)
        return max(1, min(127, int(round(v))))

    def laid_back(self, amount=0.004):
        return abs(self.rng.gauss(amount, amount * 0.25))


# ═══════════════════════════════════════════════════════════════════════
# LATIN FUNK DRUMS
#
# Latin funk groove DNA:
#   - Tresillo / clave as the rhythmic foundation
#   - Kick follows tresillo pattern (beat 1, and-of-2, beat 4)
#   - Snare on 2 and 4 but with heavy ghost notes in between
#   - Hi-hat in 16ths with open hat accents on upbeats
#   - Ride bell for clave pattern
#   - Cross-stick layered with ghosts
#   - The whole thing SWINGS slightly — not straight 16ths
# ═══════════════════════════════════════════════════════════════════════

def generate_latin_funk_drums(bpm, bars, drum_intro_bars=2, seed=77):
    h = Humanizer(seed)
    rng = random.Random(seed)
    pieces = {}

    def b2s(beat):
        return beat_to_sec(beat, bpm)

    def hit(piece, beat, dur_beats, vel, role='default'):
        if piece not in pieces:
            pieces[piece] = []
        offset = h.timing(feel='medium', role=role)
        if role in ('snare', 'ghost', 'hat'):
            offset += h.laid_back(0.002)
        t = b2s(beat) + offset
        if t < 0:
            t = 0.001
        vel = h.vel(vel, variance=5)
        pieces[piece].append(MidiNote(60, vel, t, b2s(dur_beats)))

    # ─── TRESILLO PATTERN (the backbone of Latin rhythm) ───
    # In 16th note positions (0-15 per bar):
    #   3-2 Son Clave: X . . X . . X . . . X . X . . .
    #   Tresillo:      X . . X . . X . . . . . . . . .
    # We'll use tresillo on kick and a clave variant on the bell

    # 3-2 Son Clave as beat positions within 2 bars:
    # Bar 1: beat 0, 1.5, 3.0  (the "3" side)
    # Bar 2: beat 1.0, 2.0     (the "2" side)
    clave_2bar = [
        (0, 0.0), (0, 1.5), (0, 3.0),   # bar 1: 3-side
        (1, 1.0), (1, 2.0),              # bar 2: 2-side
    ]

    for bar in range(bars):
        b = bar * 4
        bar_in_phrase = bar % 4
        is_intro = (bar < drum_intro_bars)
        intro_build = (bar + 1) / drum_intro_bars if is_intro else 1.0
        phrase_intensity = 0.80 + 0.20 * (bar_in_phrase / 3.0)

        if is_intro:
            intensity = intro_build * 0.85
        else:
            intensity = phrase_intensity

        # ═══ RIDE BELL / COWBELL — Clave Pattern ═══
        # Play the clave on ride bell (or we could use the china as a bell)
        clave_bar_pos = bar % 2  # which bar of the 2-bar clave are we in
        for clave_bar, clave_beat in clave_2bar:
            if clave_bar == clave_bar_pos:
                bell_vel = int(92 * intensity)
                hit('ride_bell', b + clave_beat, 0.2, bell_vel, role='cowbell')

        # ═══ KICK — Tresillo-Based Pattern ═══
        # Core tresillo: beat 1, and-of-2, beat 4 (in a bar)
        # With variations to keep it alive
        kick_patterns = [
            # A: Pure tresillo — 1, &2, 4
            [(0, 108), (1.5, 88), (3.0, 82)],
            # B: Tresillo + beat 3 push
            [(0, 110), (1.5, 85), (2.75, 72), (3.0, 80)],
            # C: Tresillo with anticipation — &4 instead of 4
            [(0, 105), (1.5, 90), (3.5, 78)],
            # D: Extended — 1, &2, 3, &4
            [(0, 108), (1.5, 85), (2.0, 78), (3.5, 75)],
            # E: Sparse — just 1 and &2
            [(0, 112), (1.5, 88)],
            # F: Funky — 1, e-of-2, &3, 4
            [(0, 106), (1.25, 72), (2.5, 80), (3.0, 85)],
        ]

        if is_intro:
            if bar == 0:
                # First bar: just kick on 1 and the clave pattern building
                kick_pat = [(0, 100)]
            else:
                kick_pat = rng.choice(kick_patterns[:3])
        else:
            # Bias toward pattern A (pure tresillo) but allow variation
            weights = [0.30, 0.15, 0.15, 0.15, 0.10, 0.15]
            kick_pat = rng.choices(kick_patterns, weights=weights, k=1)[0]

        for offset, vel in kick_pat:
            hit('kick', b + offset, 0.25, int(vel * intensity), role='kick')

        # ═══ SNARE — Backbeat + Heavy Ghost Notes ═══
        # Main snare on 2 and 4
        if not (is_intro and bar == 0):
            for beat in [1, 3]:
                snare_vel = int(95 * intensity)
                hit('snare', b + beat, 0.2, snare_vel, role='snare')

        # Ghost notes — this is where the FUNK lives
        # 16th note grid, probability-based ghost placement
        # Latin funk ghosts are denser than jazz — almost constant 16th patter
        ghost_grid = []
        for i in range(16):
            pos = i * 0.25
            beat_phase = pos % 1.0

            # Skip main snare positions
            if abs(pos - 1.0) < 0.12 or abs(pos - 3.0) < 0.12:
                continue

            # Ghost probability and velocity by grid position
            # "e" and "a" subdivisions get more ghosts (the funk is in the subdivisions)
            if beat_phase == 0.0:       # on the beat
                prob = 0.10
                gvel = (22, 32)
            elif beat_phase == 0.25:    # "e"
                prob = 0.50
                gvel = (28, 42)
            elif beat_phase == 0.50:    # "&"
                prob = 0.35
                gvel = (25, 38)
            elif beat_phase == 0.75:    # "a"
                prob = 0.55
                gvel = (30, 45)
            else:
                prob = 0.25
                gvel = (20, 35)

            # Intro: fewer ghosts, build density
            if is_intro:
                prob *= intro_build * 0.6
            else:
                # Increase density slightly as phrase builds
                prob *= (0.85 + 0.15 * (bar_in_phrase / 3.0))

            if rng.random() < prob:
                gv = rng.randint(*gvel)
                hit('snare', b + pos, 0.06, int(gv * intensity), role='ghost')

        # Accent ghost: slightly louder ghost before the main snare hits
        # (the "pickup" ghost — critical for funk feel)
        if not (is_intro and bar == 0):
            for main_beat in [1, 3]:
                # "a" before the snare (e.g., position 0.75 before beat 2)
                pickup_pos = main_beat - 0.25
                if rng.random() < 0.65:
                    hit('snare', b + pickup_pos, 0.07,
                        int(rng.randint(38, 52) * intensity), role='ghost')

        # ═══ HI-HAT — 16th notes with open hat accents ═══
        # Latin funk hats: tight 16ths, open on specific upbeats
        if is_intro and bar == 0:
            # First bar of intro: just 8th note hats building
            for i in range(8):
                pos = i * 0.5
                hv = int(65 * intro_build) if i % 2 == 0 else int(50 * intro_build)
                hit('hat_closed', b + pos, 0.12, hv, role='hat')
        else:
            for i in range(16):
                pos = i * 0.25
                beat_phase = pos % 1.0

                # Determine if open or closed
                # Open on: &-of-2, &-of-4 (classic funk open hat)
                is_open = False
                if abs(pos - 1.5) < 0.05 or abs(pos - 3.5) < 0.05:
                    is_open = True
                    if rng.random() < 0.3:
                        is_open = False  # not EVERY time

                # Velocity: downbeats louder, upbeats softer, with pattern
                if beat_phase == 0.0:       # on the beat
                    hv = int(82 * intensity)
                elif beat_phase == 0.5:     # "&"
                    hv = int(68 * intensity)
                elif beat_phase == 0.25:    # "e"
                    hv = int(52 * intensity)
                else:                        # "a"
                    hv = int(55 * intensity)

                if is_open:
                    hit('hat_open', b + pos, 0.18, int(hv * 1.15), role='hat')
                else:
                    hit('hat_closed', b + pos, 0.08, hv, role='hat')

        # ═══ FILLS ═══
        # Fill every 4 bars (phrase boundary) and a bigger one every 8
        if bar_in_phrase == 3 and bar < bars - 1 and not is_intro:
            fill_bar_in_song = bar // 4
            if fill_bar_in_song % 2 == 0:
                # Subtle fill: snare 32nd buzz into beat 1
                for i in range(6):
                    t = b + 3.25 + i * 0.125
                    fv = 45 + i * 12  # crescendo
                    hit('snare', t, 0.06, fv, role='snare')
                hit('crash', b + 4.0, 1.5, 108, role='ride')
            else:
                # Bigger fill: tom cascade + kick accent
                fill_notes = [
                    ('snare', 2.5, 85), ('tom_high', 2.75, 90),
                    ('tom_high', 3.0, 82), ('tom_mid', 3.25, 88),
                    ('tom_mid', 3.5, 78), ('tom_floor', 3.75, 95),
                ]
                for piece, offset, vel in fill_notes:
                    hit(piece, b + offset, 0.15, int(vel * intensity), role='default')
                hit('kick', b + 4.0, 0.3, 110, role='kick')
                hit('crash', b + 4.0, 2.0, 112, role='ride')

        # ═══ Section markers ═══
        # Crash on the downbeat when full band enters (bar 3)
        if bar == drum_intro_bars:
            hit('crash', b, 2.0, 115, role='ride')

    return pieces


# ═══════════════════════════════════════════════════════════════════════
# LATIN FUNK KEYS — Ab Minor Vamp
#
# No chord changes. Single chord: Abm
# But we voice it with extensions and the rhythm IS the music.
#
# Latin funk keys characteristics:
#   - Tight, percussive stabs (clavinet-style or Rhodes)
#   - Follows the clave/tresillo rhythm
#   - Muted "chucks" between stabs (ghost chords)
#   - Syncopated — almost never on the downbeat
#   - Wah-wah style dynamic swells on some hits
#   - The rhythm interlocks with kick and snare
# ═══════════════════════════════════════════════════════════════════════

def generate_latin_funk_keys(bpm, bars, root_class, intervals,
                              drum_intro_bars=2, seed=77):
    h = Humanizer(seed + 200)
    rng = random.Random(seed + 200)
    notes = []

    def b2s(beat):
        return beat_to_sec(beat, bpm)

    # Ab minor voicings — all rooted in Ab (root_class should be 8 for Ab)
    # Abm7:  Ab Cb Eb Gb  (MIDI: Ab3=56, Cb4=59, Eb4=63, Gb4=66)
    # Abm9:  Ab Cb Eb Gb Bb (add Bb4=70)
    # Abm11: Ab Cb Eb Gb Bb Db (add Db5=73)

    base = root_class + 4 * 12  # octave 4

    voicings = {
        'tight_m7':   [base, base + 3, base + 7, base + 10],              # Abm7
        'spread_m9':  [base, base + 3, base + 7, base + 10, base + 14],   # Abm9
        'rootless_1': [base + 3, base + 7, base + 10, base + 14],         # Cb Eb Gb Bb
        'rootless_2': [base + 3, base + 10, base + 14, base + 7 + 12],    # Cb Gb Bb Eb (wide)
        'upper':      [base + 7, base + 10, base + 14, base + 12 + 5],    # Eb Gb Bb Db (upper struct)
        'power_stab': [base, base + 7, base + 12],                        # Ab Eb Ab (power chord feel)
        'funk_4th':   [base + 5, base + 10, base + 14, base + 12 + 3],    # Db Gb Bb Cb (stacked 4ths)
    }

    # Ghost chord (all notes muted — very short, very quiet)
    # Same voicing but vel 25-35 and dur 0.04s
    # This creates the "chk chk" percussive texture between stabs

    # ─── COMP RHYTHM PATTERNS ───
    # Latin funk comping is TIGHT and SYNCOPATED
    # These are per-bar patterns: list of (offset_in_bar, type, duration)
    # type: 'stab' (full velocity), 'ghost' (muted), 'sustain' (held)

    comp_patterns = [
        # A: Tresillo-aligned stabs — 1, &2, 4  (mirrors kick)
        [('stab', 0, 0.15), ('ghost', 0.5, 0.04), ('stab', 1.5, 0.2),
         ('ghost', 2.0, 0.04), ('ghost', 2.5, 0.04), ('stab', 3.0, 0.25)],

        # B: Offbeat funk — &1, &2, &3, 4
        [('ghost', 0, 0.04), ('stab', 0.5, 0.15), ('ghost', 1.0, 0.04),
         ('stab', 1.5, 0.15), ('ghost', 2.0, 0.04), ('stab', 2.5, 0.15),
         ('stab', 3.0, 0.3)],

        # C: Charleston push — 1, &2 held
        [('stab', 0, 0.2), ('ghost', 0.75, 0.04), ('stab', 1.5, 0.8),
         ('ghost', 2.5, 0.04), ('ghost', 3.0, 0.04), ('ghost', 3.5, 0.04)],

        # D: Percussive 16ths — ghosts everywhere with stab accents
        [('stab', 0, 0.12), ('ghost', 0.25, 0.04), ('ghost', 0.5, 0.04),
         ('ghost', 0.75, 0.04), ('ghost', 1.0, 0.04), ('stab', 1.25, 0.12),
         ('ghost', 1.5, 0.04), ('ghost', 1.75, 0.04), ('stab', 2.0, 0.15),
         ('ghost', 2.5, 0.04), ('stab', 2.75, 0.12), ('ghost', 3.0, 0.04),
         ('ghost', 3.5, 0.04)],

        # E: Syncopated — &1, 2, &3, &4
        [('stab', 0.5, 0.2), ('ghost', 1.0, 0.04), ('stab', 1.0, 0.15),
         ('ghost', 1.5, 0.04), ('stab', 2.5, 0.2), ('ghost', 3.0, 0.04),
         ('stab', 3.5, 0.2)],

        # F: Sparse — just &2 and 4 (leave space for the rhythm section)
        [('ghost', 0, 0.04), ('ghost', 0.5, 0.04), ('stab', 1.5, 0.3),
         ('ghost', 2.0, 0.04), ('ghost', 2.5, 0.04), ('stab', 3.0, 0.35)],

        # G: Driving — on every beat with ghosts between
        [('stab', 0, 0.12), ('ghost', 0.25, 0.04), ('ghost', 0.5, 0.04),
         ('stab', 1.0, 0.12), ('ghost', 1.25, 0.04), ('ghost', 1.5, 0.04),
         ('stab', 2.0, 0.12), ('ghost', 2.25, 0.04), ('ghost', 2.5, 0.04),
         ('stab', 3.0, 0.12), ('ghost', 3.25, 0.04), ('ghost', 3.5, 0.04)],

        # H: Heavy on the 1 with anticipation — sustained 1, stab on &4
        [('sustain', 0, 1.5), ('ghost', 2.0, 0.04), ('ghost', 2.5, 0.04),
         ('stab', 3.5, 0.3)],
    ]

    for bar in range(bars):
        b = bar * 4
        bar_in_phrase = bar % 4
        is_intro = (bar < drum_intro_bars)
        phrase_intensity = 0.82 + 0.18 * (bar_in_phrase / 3.0)

        # No keys during drum intro
        if is_intro:
            continue

        # First bar of keys: come in strong
        if bar == drum_intro_bars:
            # Enter with a strong stab on beat 1
            voicing = voicings['spread_m9']
            for i, pitch in enumerate(voicing):
                notes.append(MidiNote(
                    pitch,
                    h.vel(100 - i * 2, 4),
                    b2s(b) + h.timing('medium', 'keys') + i * 0.004,
                    b2s(0.3)
                ))
            # Then transition to pattern
            pattern = comp_patterns[0]  # tresillo pattern to match drums
            for comp_type, offset, dur in pattern[1:]:  # skip the first hit, we already played it
                if comp_type == 'stab':
                    vel_base = int(88 * phrase_intensity)
                elif comp_type == 'sustain':
                    vel_base = int(78 * phrase_intensity)
                else:  # ghost
                    vel_base = rng.randint(25, 38)

                voicing_type = 'rootless_1' if comp_type == 'ghost' else rng.choice(['tight_m7', 'rootless_1', 'spread_m9'])
                chord = voicings[voicing_type]

                for i, pitch in enumerate(chord):
                    nv = h.vel(vel_base - i * 2, 3 if comp_type == 'ghost' else 5)
                    nt = b2s(b + offset) + h.timing('medium', 'keys') + i * 0.004
                    nd = b2s(dur)
                    notes.append(MidiNote(pitch, nv, nt, nd))
            continue

        # ─── Normal bars ───
        # Pick pattern — bias toward patterns that match the groove
        if bar_in_phrase == 0:
            # Phrase start: simpler patterns
            pattern = rng.choice([comp_patterns[0], comp_patterns[2],
                                  comp_patterns[5], comp_patterns[7]])
        elif bar_in_phrase == 3:
            # Phrase end: more active
            pattern = rng.choice([comp_patterns[1], comp_patterns[3],
                                  comp_patterns[4], comp_patterns[6]])
        else:
            pattern = rng.choice(comp_patterns)

        # Pick voicing — vary it for movement even on one chord
        voicing_choices = {
            'stab':    ['tight_m7', 'rootless_1', 'spread_m9', 'power_stab', 'funk_4th'],
            'sustain': ['spread_m9', 'upper', 'rootless_2'],
            'ghost':   ['tight_m7', 'rootless_1'],
        }

        for comp_type, offset, dur in pattern:
            vtype = rng.choice(voicing_choices.get(comp_type, ['tight_m7']))
            chord = voicings[vtype]

            if comp_type == 'stab':
                vel_base = int(rng.randint(82, 96) * phrase_intensity)
            elif comp_type == 'sustain':
                vel_base = int(rng.randint(70, 82) * phrase_intensity)
            else:  # ghost
                vel_base = rng.randint(22, 38)

            for i, pitch in enumerate(chord):
                nv = h.vel(vel_base - i, 3 if comp_type == 'ghost' else 5)
                stagger = i * 0.004 if comp_type != 'ghost' else i * 0.002
                nt = b2s(b + offset) + h.timing('medium', 'keys') + stagger
                nd = b2s(dur)
                if nt < 0:
                    nt = 0.001
                notes.append(MidiNote(pitch, max(1, nv), nt, nd))

    return notes


# ═══════════════════════════════════════════════════════════════════════
# RENDER AND MIX
# ═══════════════════════════════════════════════════════════════════════

def main():
    root_class, intervals, root_name, scale_name = parse_key(KEY)
    duration = (BARS * 4 * 60.0) / BPM

    print('═' * 60)
    print('  HERMES ENSEMBLE — Latin Funk Groove')
    print('═' * 60)
    print(f'  Key:    {root_name} {scale_name}')
    print(f'  BPM:    {BPM}')
    print(f'  Bars:   {BARS} ({duration:.1f}s)')
    print(f'  Intro:  {DRUM_INTRO_BARS} bars drum solo')
    print(f'  Groove: Bars {DRUM_INTRO_BARS+1}-{BARS} — drums + keys vamp')
    print(f'  Vibe:   Single chord, heavy pocket, tresillo/clave')
    print('─' * 60)
    print()

    stems = {}

    # ─── DRUMS ───
    print('  [DRUMS] CrocellKit — Latin funk groove w/ clave + ghost notes')
    drum_pieces = generate_latin_funk_drums(BPM, BARS, DRUM_INTRO_BARS, seed=SEED)
    kit = DrumKit()
    total_hits = 0
    for piece, nl in sorted(drum_pieces.items()):
        total_hits += len(nl)
        vels = [n.velocity for n in nl]
        print(f'    {piece:15s} {len(nl):4d} hits  '
              f'(vel {min(vels):3d}-{max(vels):3d})')
    print(f'    {"TOTAL":15s} {total_hits:4d} hits')

    drums_raw = kit.render_pattern(drum_pieces, duration, volume=1.0)
    peak = np.max(np.abs(drums_raw))
    if peak > 0:
        drums_raw = drums_raw / peak * 0.74
    stems['DRUMS'] = drums_raw
    print(f'    Rendered. Peak → 0.74')

    # ─── KEYS ───
    print()
    print('  [KEYS] Clavinet — Percussive latin funk vamp on Abm')
    keys_notes = generate_latin_funk_keys(
        BPM, BARS, root_class, intervals, DRUM_INTRO_BARS, seed=SEED)
    sf = SoundFontRenderer()
    print(f'    {len(keys_notes)} notes generated')

    # Clavinet (GM #7) is THE latin funk keyboard sound
    # Alternatively, electric piano (GM #4) for a smoother feel
    stems['KEYS'] = sf.render(keys_notes, 'clavinet', volume=0.62, pan=0.10)
    print(f'    Rendered via FluidSynth (clavinet, GM #7)')

    # ─── MIX ───
    print()
    print('  [MIX] Saving stems + master...')
    os.makedirs(OUTPUT, exist_ok=True)
    paths = mix_stems(stems, OUTPUT)

    print()
    print('═' * 60)
    print(f'  Output: {OUTPUT}/')
    print('─' * 60)
    for name, path in paths.items():
        label = 'MASTER' if name == '_master' else name
        print(f'    {label:12s} → {os.path.basename(path)}')
    print()
    print(f'  Play: aplay {paths["_master"]}')
    print()
    print('  Structure:')
    print(f'    0:00 - 0:{int(DRUM_INTRO_BARS*4*60/BPM):02d}  Drum solo intro')
    print(f'    0:{int(DRUM_INTRO_BARS*4*60/BPM):02d} - {int(duration//60)}:{int(duration%60):02d}  Full groove (drums + keys)')
    print(f'')
    print(f'  Ready for bass & guitar overdubs!')
    print('═' * 60)


if __name__ == '__main__':
    main()
