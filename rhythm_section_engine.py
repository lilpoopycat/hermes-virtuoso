#!/usr/bin/env python3
"""
HERMES VIRTUOSO — Rhythm Section Generation Engine
Produces drums + keys stems from a config dict.
Applies all humanization from Organic Sound Bible.
"""

import os
import sys
import random
import math
import numpy as np
from scipy.io import wavfile
from dataclasses import dataclass

sys.path.insert(0, os.path.dirname(__file__))

SAMPLE_RATE = 48000

@dataclass
class MidiNote:
    pitch: int
    velocity: int
    start: float
    duration: float

# ─── Music Theory ────────────────────────────────────────────────────

NOTE_TO_MIDI = {
    'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'D#': 3, 'Eb': 3,
    'E': 4, 'F': 5, 'F#': 6, 'Gb': 6, 'G': 7, 'G#': 8,
    'Ab': 8, 'A': 9, 'A#': 10, 'Bb': 10, 'B': 11,
}

SCALE_MINOR = [0, 2, 3, 5, 7, 8, 10]
SCALE_MAJOR = [0, 2, 4, 5, 7, 9, 11]

def parse_key(key_str):
    key_str = key_str.strip()
    if key_str.endswith('m'):
        root_name = key_str[:-1]
        scale = SCALE_MINOR
    else:
        root_name = key_str
        scale = SCALE_MAJOR
    root_class = NOTE_TO_MIDI.get(root_name, 0)
    return root_class, scale

def parse_chords(chord_str, root_class, scale):
    """Parse chord string like 'Dm - Gm - Bb - A7' into note lists."""
    chords = []
    for ch in chord_str.split('-'):
        ch = ch.strip()
        if not ch:
            continue
        # Extract root
        if len(ch) >= 2 and ch[1] in '#b':
            cr = NOTE_TO_MIDI.get(ch[:2], 0)
            quality = ch[2:]
        else:
            cr = NOTE_TO_MIDI.get(ch[0], 0)
            quality = ch[1:]

        # Build chord in octave 3-4
        base = cr + 48  # C3 = 48
        if 'm' in quality and 'maj' not in quality:
            notes = [base, base + 3, base + 7]  # minor triad
        elif '7' in quality and 'm' not in quality:
            notes = [base, base + 4, base + 7, base + 10]  # dominant 7
        elif 'maj7' in quality:
            notes = [base, base + 4, base + 7, base + 11]
        elif 'dim' in quality:
            notes = [base, base + 3, base + 6]
        else:
            notes = [base, base + 4, base + 7]  # major triad

        # Add an octave doubling for fullness
        if len(notes) == 3:
            notes.append(notes[0] + 12)

        chords.append({'name': ch, 'root': cr, 'notes': notes})
    return chords if chords else [{'name': 'C', 'root': 0, 'notes': [48, 52, 55, 60]}]

# ─── Humanization ────────────────────────────────────────────────────

def beat_to_sec(beat, bpm):
    return beat * 60.0 / bpm

def h_timing(beat_time, offset=0.0, shuffle=False, is_offbeat=False, jitter=0.003, bpm=120):
    """Humanize timing. shuffle is binary: True = triplet shuffle, False = straight."""
    t = beat_time + offset
    if is_offbeat and shuffle:
        # Triplet shuffle: offbeats land at 2/3 of the subdivision (66.7%)
        sixteenth_dur = 60.0 / bpm / 4
        t += sixteenth_dur * 0.333  # shift offbeat to triplet position
    t += random.gauss(0, jitter)
    return max(0.0, t)

def h_vel(base, accent=0, jitter=4):
    return max(1, min(127, base + accent + random.randint(-jitter, jitter)))

# ─── DRUM GENERATOR ─────────────────────────────────────────────────

def generate_drums(bpm, structure, shuffle=False, genre='soul_rnb', complexity=0.5):
    """Generate drum pattern for full song.
    
    complexity: 0.0 = beginner (basic beat, no fills, no ghosts)
                0.5 = intermediate (standard groove, simple fills, some ghosts)
                1.0 = pro (varied patterns, complex fills, rich ghost notes, vamp-like)
    shuffle: True = triplet shuffle, False = straight
    """
    pieces = {}
    KICK_OFF = 0.0
    SNARE_OFF = 0.010 if genre in ('soul_rnb', 'blues', 'jazz', 'reggae') else 0.003
    HAT_OFF = -0.004

    # Complexity-derived parameters
    ghost_prob = complexity * 0.75         # 0.0 → 0%, 1.0 → 75% ghost note probability
    use_ghosts = complexity > 0.2
    use_fills = complexity > 0.3
    fill_complexity = complexity            # how elaborate the fills are
    kick_variation = complexity > 0.4       # extra syncopated kicks
    open_hat_prob = complexity * 0.6        # probability of open hats
    use_16ths = complexity > 0.35           # 16th hats vs 8th hats
    jazz_comp_prob = complexity * 0.7       # jazz snare comping probability

    bar_offset = 0
    for sec in structure:
        section = sec['section']
        bars = sec['bars']

        # Dynamic scaling per section
        vs = {'intro': 0.70, 'verse': 0.82, 'chorus': 1.0,
              'bridge': 0.65, 'outro': 0.75}.get(section, 0.85)

        for bar in range(bars):
            b = (bar_offset + bar) * 4

            def b2s(beat):
                return beat_to_sec(b + beat, bpm)

            def hit(piece, beat, dur, vel):
                if piece not in pieces:
                    pieces[piece] = []
                pieces[piece].append(MidiNote(60, vel, beat, dur))

            # ── KICK ──
            # Base patterns (always present)
            kick_base = {
                'soul_rnb': [(0, 110), (2.5, 88)],
                'pop_rock': [(0, 110), (2, 100)],
                'blues': [(0, 105), (2, 95)],
                'funk': [(0, 115)],
                'jazz': [(0, 45), (1, 42), (2, 45), (3, 42)],
                'gospel': [(0, 110)],
                'reggae': [(2, 100)],
                'country': [(0, 105), (2, 105)],
            }
            kick_list = list(kick_base.get(genre, [(0, 110), (2, 100)]))

            # Add syncopated kicks based on complexity
            if kick_variation:
                extras = {
                    'soul_rnb': [(1.75, 78)],
                    'funk': [(1.5, 85), (2.75, 90), (3.5, 75)],
                    'gospel': [(1.75, 80), (2.5, 95)],
                    'country': [(1, 95), (3, 95)],
                    'pop_rock': [(3.5, 85)],
                }
                for off, vel in extras.get(genre, []):
                    # Higher complexity → more likely to include extra kicks
                    if random.random() < complexity * 0.7:
                        kick_list.append((off, vel))

            for off, vel in kick_list:
                t = h_timing(b2s(off), KICK_OFF, jitter=0.002, bpm=bpm)
                hit('kick', t, 0.15, h_vel(int(vel * vs), jitter=3))

            # ── SNARE ──
            if genre == 'reggae':
                snare_beats = [2]
            elif genre == 'jazz':
                snare_beats = []
            else:
                snare_beats = [1, 3]

            for beat in snare_beats:
                accent = 5 if beat == 3 else 0
                t = h_timing(b2s(beat), SNARE_OFF, jitter=0.003, bpm=bpm)
                hit('snare', t, 0.12, h_vel(int(105 * vs), accent, jitter=4))

            # Jazz comping snare (complexity controls frequency)
            if genre == 'jazz':
                if random.random() < jazz_comp_prob:
                    beat = random.choice([1.5, 2.5, 3.5])
                    t = h_timing(b2s(beat), SNARE_OFF, jitter=0.004, bpm=bpm)
                    hit('snare', t, 0.08, h_vel(int(55 * vs), jitter=5))
                # High complexity: occasional bomb accents
                if complexity > 0.7 and random.random() < 0.2:
                    beat = random.choice([0.5, 1.5, 2.5, 3.0])
                    t = h_timing(b2s(beat), SNARE_OFF, jitter=0.003, bpm=bpm)
                    hit('snare', t, 0.1, h_vel(int(85 * vs), jitter=4))

            # ── GHOST SNARES ──
            if use_ghosts and section not in ('intro',):
                ghosts = [0.75, 1.5, 2.25, 3.5]
                # At high complexity, add more ghost positions
                if complexity > 0.7:
                    ghosts += [0.25, 1.25, 2.75, 3.25]
                for pos in ghosts:
                    if random.random() < ghost_prob:
                        t = h_timing(b2s(pos), SNARE_OFF, jitter=0.006, bpm=bpm)
                        hit('snare', t, 0.05, h_vel(int(32 * vs), jitter=5))

            # ── HI-HAT / RIDE ──
            if genre == 'jazz':
                # Ride pattern
                for step in range(8):
                    off = step * 0.5
                    is_off = step % 2 == 1
                    vel = 85 if step % 2 == 0 else 60
                    t = h_timing(b2s(off), HAT_OFF, shuffle, is_off, 0.004, bpm)
                    hit('ride', t, 0.2, h_vel(int(vel * vs), jitter=4))
                for beat in [1, 3]:
                    t = h_timing(b2s(beat), 0, jitter=0.003, bpm=bpm)
                    hit('hat_pedal', t, 0.05, h_vel(int(50 * vs), jitter=3))
            elif use_16ths and genre in ('soul_rnb', 'funk', 'gospel'):
                accent16 = [100,50,80,45, 95,50,85,48, 100,50,80,42, 95,55,82,48]
                for step in range(16):
                    off = step * 0.25
                    is_off = step % 2 == 1
                    if step in [6, 14] and random.random() < open_hat_prob:
                        piece = 'hat_open'
                        bv = int(accent16[step] * vs * 0.8)
                    else:
                        piece = 'hat_closed'
                        bv = int(accent16[step] * vs)
                    t = h_timing(b2s(off), HAT_OFF, shuffle, is_off, 0.004, bpm)
                    dur = 0.04 if piece == 'hat_closed' else 0.12
                    hit(piece, t, dur, h_vel(bv, jitter=3))
            else:
                accent8 = [90, 55, 85, 50, 90, 55, 85, 50]
                for step in range(8):
                    off = step * 0.5
                    is_off = step % 2 == 1
                    bv = int(accent8[step] * vs)
                    t = h_timing(b2s(off), HAT_OFF, shuffle, is_off, 0.003, bpm)
                    hit('hat_closed', t, 0.06, h_vel(bv, jitter=3))

            # ── CRASH ──
            if bar == 0 and section in ('chorus', 'verse'):
                t = h_timing(b2s(0), -0.008, jitter=0.002, bpm=bpm)
                cv = int(100 * vs) if section == 'chorus' else int(80 * vs)
                hit('crash', t, 0.8, cv)

        # ── FILLS ──
        if use_fills and bars >= 4 and section in ('verse', 'chorus'):
            fb = (bar_offset + bars - 1) * 4
            if fill_complexity < 0.5:
                # Simple fill: just snare hits
                fills = [
                    (fb+3.0, 'snare', int(100*vs)),
                    (fb+3.5, 'snare', int(108*vs)),
                ]
            elif fill_complexity < 0.8:
                # Medium fill: snare + toms
                fills = [
                    (fb+2.0, 'snare', int(95*vs)),
                    (fb+2.5, 'snare', int(100*vs)),
                    (fb+3.0, 'tom_high', int(105*vs)),
                    (fb+3.5, 'tom_floor', int(112*vs)),
                ]
            else:
                # Complex fill: full descent with ghost strokes
                fills = [
                    (fb+2.0, 'snare', int(90*vs)),
                    (fb+2.25, 'snare', int(50*vs)),  # ghost
                    (fb+2.5, 'snare', int(100*vs)),
                    (fb+2.75, 'tom_high', int(55*vs)),  # ghost
                    (fb+3.0, 'tom_high', int(105*vs)),
                    (fb+3.25, 'tom_mid', int(100*vs)),
                    (fb+3.5, 'tom_mid', int(108*vs)),
                    (fb+3.75, 'tom_floor', int(115*vs)),
                ]
            for beat, piece, vel in fills:
                t = h_timing(beat_to_sec(beat, bpm), 0, jitter=0.003, bpm=bpm)
                t -= 0.003 * (beat - fb - 2.0) / 2.0  # fill rush
                if piece not in pieces:
                    pieces[piece] = []
                pieces[piece].append(MidiNote(60, h_vel(vel, jitter=3), max(0, t), 0.1))

        bar_offset += bars

    return pieces

# ─── KEYS GENERATOR ──────────────────────────────────────────────────

def generate_keys(bpm, structure, chords, shuffle=False, genre='soul_rnb',
                   sound='rhodes', complexity=0.5):
    """Generate keyboard part for full song.
    
    complexity: 0.0 = whole-note pads, simple triads
                0.5 = standard comping, some syncopation
                1.0 = rich voicings, vamp-like rhythmic interaction, fills between phrases
    """
    notes = []
    KEYS_OFF = 0.008

    # Complexity-derived parameters
    comp_density = 2 + int(complexity * 4)   # 2-6 hits per bar
    ghost_chord_prob = complexity * 0.5       # probability of ghost/muted chords
    use_extensions = complexity > 0.5         # add 7ths, 9ths
    use_fills = complexity > 0.6              # melodic fills between sections

    bar_offset = 0
    for sec in structure:
        section = sec['section']
        bars = sec['bars']

        vs = {'intro': 0.70, 'verse': 0.82, 'chorus': 1.0,
              'bridge': 0.65, 'outro': 0.75}.get(section, 0.85)
        vel_base = int(80 * vs)

        use_sustained = section in ('intro', 'outro') or complexity < 0.15

        for bar in range(bars):
            b = (bar_offset + bar) * 4
            chord = chords[(bar_offset + bar) % len(chords)]
            cn = list(chord['notes'])

            # At high complexity, add extensions
            if use_extensions and len(cn) >= 3:
                # Add a 9th (root + 14 semitones, or 2 above octave)
                ninth = cn[0] + 14
                if ninth <= 84:  # don't go too high
                    cn.append(ninth)

            def b2s(beat):
                return beat_to_sec(b + beat, bpm)

            if use_sustained:
                # Simple whole-note pads
                for i, pitch in enumerate(cn[:4]):
                    roll = i * random.uniform(0.008, 0.015)
                    t = h_timing(b2s(0) + roll, KEYS_OFF, jitter=0.003, bpm=bpm)
                    vel = h_vel(vel_base, -3 * i, jitter=3)
                    notes.append(MidiNote(pitch, vel, t, beat_to_sec(3.8, bpm)))

            elif genre == 'reggae':
                # Offbeat skank
                for step in [0.5, 1.5, 2.5, 3.5]:
                    t = h_timing(b2s(step), KEYS_OFF, shuffle, True, 0.004, bpm)
                    for i, pitch in enumerate(cn[:4]):
                        roll = i * random.uniform(0.004, 0.008)
                        vel = h_vel(int(85 * vs), -2 * i, jitter=3)
                        notes.append(MidiNote(pitch, vel, t + roll, beat_to_sec(0.2, bpm)))

            elif complexity < 0.3:
                # Low complexity: simple quarter or half-note chords
                for beat_off in [0, 2]:
                    t = h_timing(b2s(beat_off), KEYS_OFF, jitter=0.003, bpm=bpm)
                    for i, pitch in enumerate(cn[:3]):
                        roll = i * random.uniform(0.008, 0.012)
                        vel = h_vel(vel_base, -3 * i, jitter=3)
                        notes.append(MidiNote(pitch, vel, t + roll, beat_to_sec(1.8, bpm)))

            elif complexity < 0.6:
                # Medium complexity: standard comping
                comp = [
                    (0.0, 1.0, vel_base, True),
                    (1.5, 0.8, vel_base - 5, True),
                    (3.0, 0.6, vel_base - 8, True),
                ]
                if random.random() < ghost_chord_prob:
                    comp.append((0.75, 0.15, vel_base - 25, False))
                for off, dur, vt, full in comp:
                    is_off = off != int(off)
                    t = h_timing(b2s(off), KEYS_OFF, shuffle, is_off, 0.004, bpm)
                    play = cn[:4] if full else cn[:3]
                    for i, pitch in enumerate(play):
                        roll = i * random.uniform(0.006, 0.012)
                        notes.append(MidiNote(pitch, h_vel(vt, -3*i, 3), t+roll, beat_to_sec(dur, bpm)))

            else:
                # High complexity: rich syncopated comping (vamp)
                # More hits, ghost chords, rhythmic variation per bar
                comp = [
                    (0.0, 0.8, vel_base + 5, True),
                    (0.75, 0.12, vel_base - 20, False),  # ghost
                    (1.5, 0.6, vel_base, True),
                    (2.25, 0.12, vel_base - 22, False),   # ghost
                    (3.0, 0.5, vel_base - 5, True),
                    (3.5, 0.15, vel_base - 18, False),    # ghost
                ]
                # Vary pattern per bar at highest complexity
                if complexity > 0.8 and bar % 2 == 1:
                    comp = [
                        (0.5, 0.6, vel_base, True),
                        (1.0, 0.12, vel_base - 20, False),
                        (1.75, 0.5, vel_base + 3, True),
                        (2.5, 0.12, vel_base - 18, False),
                        (3.25, 0.6, vel_base - 3, True),
                        (3.75, 0.1, vel_base - 25, False),
                    ]

                for off, dur, vt, full in comp:
                    # Ghost chords sometimes skipped for breathing
                    if not full and random.random() > ghost_chord_prob:
                        continue
                    is_off = off != int(off)
                    t = h_timing(b2s(off), KEYS_OFF, shuffle, is_off, 0.004, bpm)
                    play = cn if full else cn[:3]
                    for i, pitch in enumerate(play):
                        roll = i * random.uniform(0.004, 0.010)
                        notes.append(MidiNote(pitch, h_vel(vt, -3*i, 3), t+roll, beat_to_sec(dur, bpm)))

        bar_offset += bars

    return notes

# ─── RENDER TO WAV ───────────────────────────────────────────────────

GM_PROGRAMS = {
    'acoustic_piano': 0, 'rhodes': 4, 'electric_piano': 4,
    'organ': 16, 'clavinet': 7, 'dx_piano': 5,
}

def render_keys_fluidsynth(notes, program_name, duration):
    """Render keys via FluidSynth."""
    import fluidsynth
    SF = '/usr/share/sounds/sf2/FluidR3_GM.sf2'
    prog = GM_PROGRAMS.get(program_name, 4)

    fs = fluidsynth.Synth(samplerate=float(SAMPLE_RATE))
    sfid = fs.sfload(SF)
    fs.program_select(0, sfid, 0, prog)

    sorted_notes = sorted(notes, key=lambda n: n.start)
    events = []
    for n in sorted_notes:
        events.append((n.start, 'on', n.pitch, n.velocity))
        events.append((n.start + n.duration, 'off', n.pitch, 0))
    events.sort(key=lambda e: (e[0], 0 if e[1] == 'off' else 1))

    chunks = []
    ct = 0.0
    for time, etype, pitch, vel in events:
        dt = time - ct
        if dt > 0.0001:
            ns = int(dt * SAMPLE_RATE)
            if ns > 0:
                chunks.append(fs.get_samples(ns))
                ct += ns / SAMPLE_RATE
        if etype == 'on':
            fs.noteon(0, pitch, vel)
        else:
            fs.noteoff(0, pitch)

    chunks.append(fs.get_samples(int(2.0 * SAMPLE_RATE)))
    fs.delete()

    raw = np.concatenate(chunks)
    audio = raw.reshape(-1, 2).T.astype(np.float32)
    peak = np.max(np.abs(audio))
    if peak > 0:
        audio = audio / peak
    return audio

def save_wav(audio, path):
    audio_int = (audio.T * 32767).clip(-32767, 32767).astype(np.int16)
    wavfile.write(path, SAMPLE_RATE, audio_int)

# ─── MAIN GENERATION ENTRY POINT ────────────────────────────────────

def generate_full_track(config, output_dir, progress_cb=None):
    """Generate full rhythm section track from config dict."""
    random.seed(42)

    bpm = config.get('bpm', 88)
    key = config.get('key', 'Dm')
    shuffle = config.get('shuffle', False)
    complexity = config.get('complexity', 50) / 100.0  # UI sends 0-100, engine uses 0.0-1.0
    genre = config.get('genre', 'soul_rnb')
    keys_sound = config.get('keys_sound', 'rhodes')
    structure = config.get('structure', [
        {'section': 'intro', 'bars': 4},
        {'section': 'verse', 'bars': 8},
        {'section': 'chorus', 'bars': 8},
        {'section': 'outro', 'bars': 4},
    ])
    chord_str = config.get('chords', 'Dm - Gm - Bb - A7')

    root_class, scale = parse_key(key)
    chords = parse_chords(chord_str, root_class, scale)

    total_bars = sum(s['bars'] for s in structure)
    total_dur = beat_to_sec(total_bars * 4, bpm)

    if progress_cb: progress_cb(0.1)

    # Generate drums
    drum_pieces = generate_drums(bpm, structure, shuffle, genre, complexity)
    if progress_cb: progress_cb(0.3)

    # Generate keys
    keys_notes = generate_keys(bpm, structure, chords, shuffle, genre, keys_sound, complexity)
    if progress_cb: progress_cb(0.5)

    # Render drums
    from sample_drums import DrumKit
    kit = DrumKit()
    drums_audio = kit.render_pattern(drum_pieces, total_dur, volume=0.85)
    # Normalize drums
    dp = np.max(np.abs(drums_audio))
    if dp > 0:
        drums_audio = drums_audio / dp * 0.85
    if progress_cb: progress_cb(0.7)

    # Render keys
    keys_audio = render_keys_fluidsynth(keys_notes, keys_sound, total_dur)
    keys_audio *= 0.55
    if progress_cb: progress_cb(0.85)

    # Match lengths
    target = drums_audio.shape[1]
    if keys_audio.shape[1] > target:
        keys_audio = keys_audio[:, :target]
    elif keys_audio.shape[1] < target:
        pad = np.zeros((2, target - keys_audio.shape[1]), dtype=np.float32)
        keys_audio = np.concatenate([keys_audio, pad], axis=1)

    # Mix
    master = drums_audio * 0.85 + keys_audio * 0.65
    peak = np.max(np.abs(master))
    if peak > 0.95:
        master = np.tanh(master * (0.9 / peak)) * 0.95

    # Save
    save_wav(drums_audio * 0.85, os.path.join(output_dir, 'drums.wav'))
    save_wav(keys_audio * 0.65, os.path.join(output_dir, 'keys.wav'))
    save_wav(master, os.path.join(output_dir, 'master_mix.wav'))

    if progress_cb: progress_cb(1.0)

    return {
        'duration': total_dur,
        'total_bars': total_bars,
        'stems': ['drums', 'keys', 'master_mix']
    }
