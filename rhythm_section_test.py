#!/usr/bin/env python3
"""
HERMES ENSEMBLE — Rhythm Section Test Track
Applies the Organic Sound Bible + Rhythm Section Blueprint principles.

Generates: drums (CrocellKit samples) + keys (FluidSynth GM Rhodes)
Genre: Soul/R&B — 88 BPM, key of Dm
Structure: Intro (4 bars) → Verse (8 bars) → Chorus (8 bars) → Outro (4 bars)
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

# ─── Data Types ──────────────────────────────────────────────────────

@dataclass
class MidiNote:
    pitch: int
    velocity: int
    start: float
    duration: float

# ─── Music Theory ────────────────────────────────────────────────────

NOTE_MAP = {'c': 0, 'd': 2, 'e': 4, 'f': 5, 'g': 7, 'a': 9, 'b': 11}

# Dm chord progression: Dm - Gm - Bb - A7
# i - iv - VI - V7 (classic soul/R&B)
CHORDS = [
    {'name': 'Dm',  'root': 2,  'notes': [50, 53, 57, 62]},     # D3, F3, A3, D4
    {'name': 'Gm',  'root': 7,  'notes': [50, 55, 58, 62]},     # D3, G3, Bb3, D4
    {'name': 'Bb',  'root': 10, 'notes': [50, 53, 58, 62]},     # D3, F3, Bb3, D4
    {'name': 'A7',  'root': 9,  'notes': [49, 52, 57, 61]},     # C#3, E3, A3, C#4
]

BPM = 88
SWING = 0.58  # Medium swing — soul/R&B sweet spot

# ─── Humanization Engine (from Organic Sound Bible) ──────────────────

def humanize_timing(beat_time, instrument_offset=0.0, swing_amount=0.0,
                    is_offbeat=False, random_range=0.003):
    """
    Apply intentional timing + small random variation.
    instrument_offset: consistent per-instrument timing personality (seconds)
    swing_amount: 0.0-1.0, applied to offbeat notes
    random_range: small random jitter in seconds (last, not first!)
    """
    t = beat_time + instrument_offset
    if is_offbeat and swing_amount > 0:
        # Swing shifts offbeats later
        sixteenth_dur = 60.0 / BPM / 4
        t += (swing_amount - 0.5) * 2 * sixteenth_dur
    # Small random variation ON TOP of intentional pattern
    t += random.gauss(0, random_range)
    return max(0.0, t)


def humanize_velocity(base_vel, accent_boost=0, random_range=4):
    """
    Intentional velocity with small random variation.
    accent_boost: intentional accent (+10, +20, etc.)
    random_range: small random variation (±)
    """
    vel = base_vel + accent_boost + random.randint(-random_range, random_range)
    return max(1, min(127, vel))


def beat_to_sec(beat):
    return beat * 60.0 / BPM


# ─── DRUMS: Intentional Accent Maps (not random!) ───────────────────

def generate_soul_drums(bars, section='verse'):
    """
    Soul/R&B drum pattern with intentional accent maps.
    Applies Physical Player Modeling from Organic Sound Bible.
    """
    pieces = {}

    def hit(piece, time_sec, dur_sec, vel):
        if piece not in pieces:
            pieces[piece] = []
        pieces[piece].append(MidiNote(60, vel, time_sec, dur_sec))

    # Timing personalities (from Organic Sound Bible):
    # Kick: on grid (anchor)
    # Snare: +12ms (laid-back soul feel)
    # Hi-hat: -5ms (slightly ahead, driving)
    KICK_OFFSET = 0.0
    SNARE_OFFSET = 0.012     # behind the beat — heavy, laid-back
    HAT_OFFSET = -0.005      # slightly ahead — creates drive

    # Dynamic scaling per section
    if section == 'intro':
        vel_scale = 0.7
        use_ghost_snares = False
        hat_style = 'eighth'
    elif section == 'verse':
        vel_scale = 0.82
        use_ghost_snares = True
        hat_style = 'sixteenth'
    elif section == 'chorus':
        vel_scale = 1.0
        use_ghost_snares = True
        hat_style = 'sixteenth'
    elif section == 'outro':
        vel_scale = 0.75
        use_ghost_snares = True
        hat_style = 'eighth'
    else:
        vel_scale = 0.85
        use_ghost_snares = True
        hat_style = 'sixteenth'

    for bar in range(bars):
        b = bar * 4  # beat offset

        # ── KICK ──
        # Soul kick: beat 1 (strong) + syncopated hits
        kick_pattern = [
            (0.0,   int(110 * vel_scale)),   # beat 1 — the anchor
            (2.5,   int(88 * vel_scale)),     # syncopated "& of 3"
        ]
        # Variation: every other bar add an extra kick
        if bar % 2 == 1:
            kick_pattern.append((1.75, int(78 * vel_scale)))  # "a of 2"

        for offset, vel in kick_pattern:
            t = humanize_timing(beat_to_sec(b + offset), KICK_OFFSET,
                               random_range=0.002)
            hit('kick', t, 0.15, humanize_velocity(vel, random_range=3))

        # ── SNARE ──
        # Backbeat on 2 and 4 (the soul backbone)
        for beat in [1, 3]:  # beats 2 and 4 (0-indexed: 1, 3)
            t = humanize_timing(beat_to_sec(b + beat), SNARE_OFFSET,
                                random_range=0.003)
            # Beat 4 slightly louder than beat 2 (natural emphasis)
            accent = 5 if beat == 3 else 0
            vel = humanize_velocity(int(105 * vel_scale), accent, random_range=4)
            hit('snare', t, 0.12, vel)

        # ── GHOST SNARES ──
        # The secret sauce — quiet snare hits that create the groove
        if use_ghost_snares:
            ghost_positions = [0.75, 1.5, 2.25, 3.5]  # between main beats
            for pos in ghost_positions:
                if random.random() < 0.65:  # not every one, every time
                    t = humanize_timing(beat_to_sec(b + pos), SNARE_OFFSET,
                                        random_range=0.006)  # ghosts more loose
                    vel = humanize_velocity(int(32 * vel_scale), random_range=5)
                    hit('snare', t, 0.05, vel)

        # ── HI-HAT ──
        # Intentional accent map (NOT random velocity!)
        if hat_style == 'sixteenth':
            # 16 steps per bar
            # Pattern: strong-weak-medium-weakest (repeating)
            hat_accent_map = [
                100, 50, 80, 45,   # beat 1: strong group
                 95, 50, 85, 48,   # beat 2
                100, 50, 80, 42,   # beat 3
                 95, 55, 82, 48,   # beat 4
            ]
            for step in range(16):
                beat_offset = step * 0.25
                is_offbeat = step % 2 == 1

                # Open hat on certain offbeats for flavor
                if step in [6, 14] and section in ['chorus', 'verse']:
                    piece = 'hat_open'
                    base_vel = int(hat_accent_map[step] * vel_scale * 0.8)
                else:
                    piece = 'hat_closed'
                    base_vel = int(hat_accent_map[step] * vel_scale)

                t = humanize_timing(
                    beat_to_sec(b + beat_offset),
                    HAT_OFFSET,
                    swing_amount=SWING if is_offbeat else 0,
                    is_offbeat=is_offbeat,
                    random_range=0.004  # hats most loose
                )
                vel = humanize_velocity(base_vel, random_range=3)
                dur = 0.04 if piece == 'hat_closed' else 0.12
                hit(piece, t, dur, vel)

        elif hat_style == 'eighth':
            hat_accent_eighth = [90, 55, 85, 50, 90, 55, 85, 50]
            for step in range(8):
                beat_offset = step * 0.5
                is_offbeat = step % 2 == 1
                base_vel = int(hat_accent_eighth[step] * vel_scale)
                t = humanize_timing(
                    beat_to_sec(b + beat_offset),
                    HAT_OFFSET,
                    swing_amount=SWING if is_offbeat else 0,
                    is_offbeat=is_offbeat,
                    random_range=0.003
                )
                hit('hat_closed', t, 0.06, humanize_velocity(base_vel, random_range=3))

        # ── CRASH ──
        # Only at section starts (first bar of section)
        if bar == 0 and section in ['chorus', 'verse']:
            t = humanize_timing(beat_to_sec(b), -0.008,  # crashes early (arm swing)
                                random_range=0.002)
            vel = int(100 * vel_scale) if section == 'chorus' else int(80 * vel_scale)
            hit('crash', t, 0.8, vel)

    # ── FILL at end of section (last bar) ──
    if bars >= 4 and section in ['verse', 'chorus']:
        fill_bar = (bars - 1) * 4
        # Simple 4-beat fill descending through snare → toms
        fill_notes = [
            (fill_bar + 2.0, 'snare', int(95 * vel_scale)),
            (fill_bar + 2.5, 'snare', int(100 * vel_scale)),
            (fill_bar + 3.0, 'tom_high', int(105 * vel_scale)),
            (fill_bar + 3.25, 'tom_mid', int(100 * vel_scale)),
            (fill_bar + 3.5, 'tom_mid', int(108 * vel_scale)),
            (fill_bar + 3.75, 'tom_floor', int(112 * vel_scale)),
        ]
        for beat, piece, vel in fill_notes:
            t = humanize_timing(beat_to_sec(beat), 0.0,
                                random_range=0.003)
            # Fills rush slightly (3-5% tempo increase)
            t -= 0.003 * (beat - fill_bar - 2.0) / 2.0
            hit(piece, max(0, t), 0.1, humanize_velocity(vel, random_range=3))

    return pieces


# ─── KEYS: Rhodes Comping (from Rhythm Section Blueprint) ────────────

def generate_soul_keys(bars, section='verse'):
    """
    Soul/R&B Rhodes comping with:
    - Rolling chord voicings (bottom-to-top spread)
    - Syncopated rhythm that complements drums
    - Dynamic variation per section
    - Ghost/muted chords for rhythmic fill
    """
    notes = []

    # Keys timing personality: +8ms behind (laid-back)
    KEYS_OFFSET = 0.008

    # Dynamic scaling
    if section == 'intro':
        vel_base = 65
        style = 'sustained'
    elif section == 'verse':
        vel_base = 75
        style = 'comping'
    elif section == 'chorus':
        vel_base = 90
        style = 'comping'
    elif section == 'outro':
        vel_base = 60
        style = 'sustained'
    else:
        vel_base = 75
        style = 'comping'

    for bar in range(bars):
        b = bar * 4
        chord = CHORDS[bar % len(CHORDS)]
        chord_notes = chord['notes']

        if style == 'sustained':
            # Whole note chords with rolling onset
            for i, pitch in enumerate(chord_notes):
                # Rolling chord: each note 8-15ms after the previous
                roll_delay = i * random.uniform(0.008, 0.015)
                t = humanize_timing(beat_to_sec(b) + roll_delay, KEYS_OFFSET,
                                    random_range=0.003)
                # Lower notes louder (heavier fingers / stronger thumb)
                vel_offset = -3 * i  # root loudest, top softest
                vel = humanize_velocity(vel_base, vel_offset, random_range=3)
                dur = beat_to_sec(3.8)
                notes.append(MidiNote(pitch, vel, t, dur))

        elif style == 'comping':
            # Syncopated soul comping: hits on 1, "& of 2", 4
            # With ghost chords on "e of 1" and "a of 3"
            comp_pattern = [
                (0.0,   1.0,  vel_base,     True),    # beat 1 — full chord
                (0.75,  0.15, vel_base - 25, False),   # ghost stab "a of 1"
                (1.5,   0.8,  vel_base - 5,  True),    # "& of 2" — syncopated
                (3.0,   0.6,  vel_base - 8,  True),    # beat 4
                (3.5,   0.15, vel_base - 20, False),   # ghost "& of 4"
            ]

            for offset, dur_beats, vel_target, full_chord in comp_pattern:
                # Sometimes skip ghost chords for breathing room
                if not full_chord and random.random() < 0.3:
                    continue

                is_offbeat = offset != int(offset)
                t_base = humanize_timing(
                    beat_to_sec(b + offset),
                    KEYS_OFFSET,
                    swing_amount=SWING if is_offbeat else 0,
                    is_offbeat=is_offbeat,
                    random_range=0.004
                )

                play_notes = chord_notes if full_chord else chord_notes[:3]

                for i, pitch in enumerate(play_notes):
                    # Rolling chord spread
                    roll_delay = i * random.uniform(0.006, 0.012)
                    t = t_base + roll_delay
                    vel_offset = -3 * i
                    vel = humanize_velocity(vel_target, vel_offset, random_range=3)
                    dur = beat_to_sec(dur_beats)
                    notes.append(MidiNote(pitch, vel, t, dur))

    return notes


# ─── RENDERING ───────────────────────────────────────────────────────

def merge_drum_pieces(*piece_dicts):
    """Merge multiple drum piece dicts into one."""
    merged = {}
    for d in piece_dicts:
        for piece, notes in d.items():
            if piece not in merged:
                merged[piece] = []
            merged[piece].extend(notes)
    return merged


def offset_notes(notes, offset_sec):
    """Shift all notes forward in time."""
    return [MidiNote(n.pitch, n.velocity, n.start + offset_sec, n.duration)
            for n in notes]


def offset_drum_pieces(pieces, offset_sec):
    """Shift all drum pieces forward in time."""
    return {k: offset_notes(v, offset_sec) for k, v in pieces.items()}


def main():
    random.seed(42)  # Reproducible

    # ── Song Structure ──
    # Intro: 4 bars | Verse: 8 bars | Chorus: 8 bars | Outro: 4 bars
    SECTIONS = [
        ('intro',   4),
        ('verse',   8),
        ('chorus',  8),
        ('outro',   4),
    ]

    total_bars = sum(bars for _, bars in SECTIONS)
    total_beats = total_bars * 4
    total_duration = beat_to_sec(total_beats)

    print(f"═══════════════════════════════════════════════")
    print(f"  HERMES ENSEMBLE — Rhythm Section Test Track")
    print(f"  Genre: Soul/R&B | Key: Dm | BPM: {BPM}")
    print(f"  Structure: {' → '.join(f'{s}({b}bars)' for s,b in SECTIONS)}")
    print(f"  Duration: {total_duration:.1f}s ({total_bars} bars)")
    print(f"  Swing: {SWING} ({int((SWING-0.5)*200)}% offset)")
    print(f"═══════════════════════════════════════════════")

    # ── Generate MIDI patterns per section ──
    all_drum_pieces = {}
    all_keys_notes = []
    bar_offset = 0

    for section, bars in SECTIONS:
        print(f"\n  [{section.upper():8s}] {bars} bars (bar {bar_offset+1}-{bar_offset+bars})")
        time_offset = beat_to_sec(bar_offset * 4)

        # Drums
        drum_pieces = generate_soul_drums(bars, section)
        shifted = offset_drum_pieces(drum_pieces, time_offset)
        for piece, notes in shifted.items():
            print(f"    drums/{piece:12s}: {len(notes)} hits")
            if piece not in all_drum_pieces:
                all_drum_pieces[piece] = []
            all_drum_pieces[piece].extend(notes)

        # Keys
        keys_notes = generate_soul_keys(bars, section)
        shifted_keys = offset_notes(keys_notes, time_offset)
        all_keys_notes.extend(shifted_keys)
        print(f"    keys:              {len(keys_notes)} notes")

        bar_offset += bars

    # ── Render Audio ──
    OUT = os.path.expanduser('~/hermes_ensemble/sessions/soul_rhythm_test')
    os.makedirs(OUT, exist_ok=True)

    # --- Drums: CrocellKit samples ---
    print(f"\n  Rendering drums (CrocellKit)...")
    from sample_drums import DrumKit, save_wav

    kit = DrumKit()
    drums_audio = kit.render_pattern(all_drum_pieces, total_duration, volume=0.85)
    # Soft-clip for any overs
    peak = np.max(np.abs(drums_audio))
    if peak > 1.0:
        drums_audio = np.tanh(drums_audio * 0.9)
    save_wav(drums_audio, f'{OUT}/drums.wav')
    print(f"    Peak: {np.max(np.abs(drums_audio)):.3f}")
    print(f"    Saved: {OUT}/drums.wav")

    # --- Keys: FluidSynth Rhodes ---
    print(f"\n  Rendering keys (FluidSynth Rhodes)...")
    import fluidsynth

    SOUNDFONT = '/usr/share/sounds/sf2/FluidR3_GM.sf2'
    RHODES_PROGRAM = 4  # GM Electric Piano 1 (Rhodes)

    fs = fluidsynth.Synth(samplerate=float(SAMPLE_RATE))
    sfid = fs.sfload(SOUNDFONT)
    fs.program_select(0, sfid, 0, RHODES_PROGRAM)

    # Sort notes and build event timeline
    sorted_notes = sorted(all_keys_notes, key=lambda n: n.start)
    events = []
    for note in sorted_notes:
        events.append((note.start, 'on', note.pitch, note.velocity))
        events.append((note.start + note.duration, 'off', note.pitch, 0))
    events.sort(key=lambda e: (e[0], 0 if e[1] == 'off' else 1))

    chunks = []
    current_time = 0.0
    for time, etype, pitch, vel in events:
        dt = time - current_time
        if dt > 0.0001:
            n_samples = int(dt * SAMPLE_RATE)
            if n_samples > 0:
                chunks.append(fs.get_samples(n_samples))
                current_time += n_samples / SAMPLE_RATE

        if etype == 'on':
            fs.noteon(0, pitch, vel)
        else:
            fs.noteoff(0, pitch)

    # Render tail
    tail_samples = int(2.0 * SAMPLE_RATE)
    chunks.append(fs.get_samples(tail_samples))
    fs.delete()

    raw_keys = np.concatenate(chunks)
    keys_audio = raw_keys.reshape(-1, 2).T.astype(np.float32)

    # Normalize
    peak = np.max(np.abs(keys_audio))
    if peak > 0:
        keys_audio = keys_audio / peak

    # Keys volume: quieter than drums (leave space for lead)
    keys_audio *= 0.55

    # Trim to match duration
    target_samples = drums_audio.shape[1]
    if keys_audio.shape[1] > target_samples:
        keys_audio = keys_audio[:, :target_samples]
    elif keys_audio.shape[1] < target_samples:
        pad = np.zeros((2, target_samples - keys_audio.shape[1]), dtype=np.float32)
        keys_audio = np.concatenate([keys_audio, pad], axis=1)

    save_wav(keys_audio, f'{OUT}/keys.wav')
    print(f"    Peak: {np.max(np.abs(keys_audio)):.3f}")
    print(f"    Saved: {OUT}/keys.wav")

    # --- Master Mix ---
    print(f"\n  Mixing master...")
    master = drums_audio + keys_audio

    # Gentle limiting
    peak = np.max(np.abs(master))
    if peak > 0.95:
        master = np.tanh(master * (0.9 / peak)) * 0.95

    save_wav(master, f'{OUT}/master_mix.wav')
    print(f"    Peak: {np.max(np.abs(master)):.3f}")
    print(f"    Saved: {OUT}/master_mix.wav")

    # --- Stats ---
    print(f"\n═══════════════════════════════════════════════")
    print(f"  OUTPUT: {OUT}/")
    print(f"    drums.wav       — CrocellKit multi-velocity samples")
    print(f"    keys.wav        — FluidSynth Rhodes (GM Electric Piano 1)")
    print(f"    master_mix.wav  — drums + keys combined")
    print(f"")
    print(f"  HUMANIZATION APPLIED:")
    print(f"    Kick:   on-grid anchor, ±2ms random")
    print(f"    Snare:  +12ms laid-back, ±3ms random, ghost notes")
    print(f"    Hi-hat: -5ms driving, ±4ms random, {SWING} swing")
    print(f"    Keys:   +8ms laid-back, rolling chords (8-15ms spread)")
    print(f"    Fills:  rushing into transitions (3-5% tempo push)")
    print(f"═══════════════════════════════════════════════")


if __name__ == '__main__':
    main()
