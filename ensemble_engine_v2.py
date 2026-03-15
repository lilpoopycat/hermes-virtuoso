#!/usr/bin/env python3
"""
HERMES ENSEMBLE ENGINE v2.0 — DawDreamer Edition
Renders AI session musicians to WAV stems using headless VST3.
No display, no audio driver, no REAPER dependency for rendering.

Usage:
    python ensemble_engine_v2.py --key Am --bpm 130 --bars 8
    python ensemble_engine_v2.py --key "C major" --bpm 120 --bars 16 --parts drums,bass,keys,lead
    python ensemble_engine_v2.py --key Dm --bpm 90 --bars 8 --rpp  # also generate REAPER project
"""

import argparse
import os
import sys
import uuid
import random
import json
from dataclasses import dataclass, field
from typing import List, Tuple, Optional, Dict

import numpy as np
import dawdreamer as daw
from scipy.io import wavfile

from presets import (
    get_drum_kit, get_bass_preset, get_keys_preset, get_lead_preset,
    DRUM_KITS,
)

# ─── CONSTANTS ───────────────────────────────────────────────────────
SAMPLE_RATE = 48000
BUFFER_SIZE = 512
PPQ = 960  # For time calculations

# Note name to MIDI number (pitch class)
NOTE_MAP = {
    'c': 0, 'd': 2, 'e': 4, 'f': 5, 'g': 7, 'a': 9, 'b': 11
}

# Scale intervals
SCALES = {
    'major':      [0, 2, 4, 5, 7, 9, 11],
    'minor':      [0, 2, 3, 5, 7, 8, 10],
    'dorian':     [0, 2, 3, 5, 7, 9, 10],
    'phrygian':   [0, 1, 3, 5, 7, 8, 10],
    'mixolydian': [0, 2, 4, 5, 7, 9, 10],
    'aeolian':    [0, 2, 3, 5, 7, 8, 10],
    'pentatonic': [0, 2, 4, 7, 9],
    'blues':      [0, 3, 5, 6, 7, 10],
    'harmonic_minor': [0, 2, 3, 5, 7, 8, 11],
    'melodic_minor':  [0, 2, 3, 5, 7, 9, 11],
}

# GM Drum Map
GM_DRUMS = {
    'kick': 36, 'snare': 38, 'rimshot': 37,
    'hat_closed': 42, 'hat_open': 46, 'hat_pedal': 44,
    'crash': 49, 'ride': 51, 'ride_bell': 53,
    'tom_high': 50, 'tom_mid': 47, 'tom_low': 45,
    'tom_floor': 43, 'clap': 39,
}

# VST3 Plugins on this system
VST3_PATHS = {
    'surge_xt':       '/usr/lib/vst3/Surge XT.vst3',
    'surge_fx':       '/usr/lib/vst3/Surge XT Effects.vst3',
    'cardinal':       '/home/sauce/.vst3/Cardinal.vst3',
    'mt_powerdrumkit':'/home/sauce/.vst3/MT-PowerDrumKit.vst3',
    'dragonfly_hall': '/usr/lib/vst3/DragonflyHallReverb.vst3',
    'dragonfly_room': '/usr/lib/vst3/DragonflyRoomReverb.vst3',
    'dragonfly_plate':'/usr/lib/vst3/DragonflyPlateReverb.vst3',
    'dragonfly_early':'/usr/lib/vst3/DragonflyEarlyReflections.vst3',
    'lsp_plugins':    '/usr/lib/vst3/lsp-plugins.vst3',
}


# ─── Data Types ──────────────────────────────────────────────────────

@dataclass
class MidiNote:
    """A single MIDI note event in absolute time (seconds)."""
    pitch: int       # 0-127
    velocity: int    # 0-127
    start: float     # seconds
    duration: float  # seconds


@dataclass
class TrackConfig:
    """Configuration for a single ensemble track."""
    name: str
    instrument: str           # key into VST3_PATHS
    notes: List[MidiNote] = field(default_factory=list)
    volume: float = 0.8
    pan: float = 0.0
    color: str = '16576'
    effects: List[Dict] = field(default_factory=list)
    # e.g. [{'plugin': 'dragonfly_hall', 'params': {'Dry Level': 0.8, 'Wet Level': 0.3}}]


# ─── Music Theory ────────────────────────────────────────────────────

def parse_key(key_str):
    """Parse key string like 'Am', 'C major', 'F# minor'."""
    key_str = key_str.strip()
    parts = key_str.split()
    if len(parts) == 1:
        k = parts[0]
        if k[-1] == 'm' and k[-1] != '#':
            root_name = k[:-1]
            scale_name = 'minor'
        else:
            root_name = k
            scale_name = 'major'
    else:
        root_name = parts[0]
        scale_name = parts[1].lower()

    root_lower = root_name.lower()
    root_midi = NOTE_MAP.get(root_lower[0], 0)
    if len(root_lower) > 1:
        if root_lower[1] == '#':
            root_midi += 1
        elif root_lower[1] == 'b':
            root_midi -= 1

    intervals = SCALES.get(scale_name, SCALES['minor'])
    return root_midi, intervals, root_name.upper(), scale_name


def get_scale_notes(root_class, intervals, octave_low=2, octave_high=5):
    """Get all MIDI notes in the scale across octave range."""
    notes = []
    for oct in range(octave_low, octave_high + 1):
        for interval in intervals:
            midi_num = root_class + interval + (oct + 1) * 12
            if 0 <= midi_num <= 127:
                notes.append(midi_num)
    return sorted(set(notes))


def beat_to_sec(beat, bpm):
    """Convert beat number to seconds."""
    return beat * 60.0 / bpm


# ─── Pattern Generators ─────────────────────────────────────────────
# All generators return List[MidiNote] — pure data, no rendering logic.

def generate_drum_notes(bpm, bars, style='dnb'):
    """Generate drum MIDI notes, keyed by piece name.
    Returns dict: {'kick': [MidiNote], 'snare': [MidiNote], ...}
    Each piece uses an optimal pitch from DRUM_PITCHES."""
    from presets import DRUM_PITCHES
    pieces = {}  # piece_name -> list of MidiNote

    def b2s(beat):
        return beat_to_sec(beat, bpm)

    def hit(piece, beat, dur_beats, vel):
        if piece not in pieces:
            pieces[piece] = []
        pitch = DRUM_PITCHES.get(piece, 60)
        pieces[piece].append(MidiNote(pitch, vel, b2s(beat), b2s(dur_beats)))

    if style == 'dnb':
        for bar in range(bars):
            b = bar * 4
            hit('kick', b, 0.5, 110)
            hit('kick', b + 2.5, 0.4, 90)
            if bar % 2 == 1:
                hit('kick', b + 3.5, 0.25, 80)
            hit('snare', b + 1, 0.4, 100)
            hit('snare', b + 3, 0.4, 105)
            for i in range(16):
                beat = b + i * 0.25
                vel = 80 if i % 4 == 0 else (60 if i % 2 == 0 else 45)
                piece = 'hat_open' if i % 8 == 6 else 'hat_closed'
                hit(piece, beat, 0.12, vel)
            if bar == 0:
                hit('crash', b, 2.0, 100)

    elif style == 'rock':
        for bar in range(bars):
            b = bar * 4
            hit('kick', b, 0.5, 110)
            hit('kick', b + 2, 0.5, 100)
            hit('snare', b + 1, 0.4, 105)
            hit('snare', b + 3, 0.4, 105)
            for i in range(8):
                beat = b + i * 0.5
                vel = 80 if i % 2 == 0 else 55
                hit('hat_closed', beat, 0.2, vel)
            if bar == 0:
                hit('crash', b, 2.0, 90)

    elif style == 'hiphop':
        for bar in range(bars):
            b = bar * 4
            hit('kick', b, 0.4, 115)
            hit('kick', b + 1.75, 0.4, 95)
            hit('snare', b + 1, 0.4, 100)
            hit('snare', b + 3, 0.4, 100)
            for i in range(16):
                beat = b + i * 0.25
                if i % 2 == 1:
                    beat += 1/12  # swing
                vel = 70 if i % 4 == 0 else 45
                hit('hat_closed', beat, 0.12, vel)
            if bar % 4 == 0:
                hit('clap', b + 1, 0.3, 90)

    elif style == 'halftime':
        for bar in range(bars):
            b = bar * 4
            hit('kick', b, 0.5, 115)
            hit('kick', b + 2.75, 0.3, 85)
            hit('snare', b + 2, 0.5, 110)
            for i in range(8):
                beat = b + i * 0.5
                vel = 75 if i % 2 == 0 else 50
                hit('hat_closed', beat, 0.2, vel)
            if bar == 0:
                hit('crash', b, 2.0, 95)

    elif style == 'electronic':
        for bar in range(bars):
            b = bar * 4
            hit('kick', b, 0.4, 120)
            hit('kick', b + 1, 0.4, 110)
            hit('kick', b + 2, 0.4, 120)
            hit('kick', b + 3, 0.4, 110)
            hit('clap', b + 1, 0.3, 100)
            hit('clap', b + 3, 0.3, 100)
            for i in range(16):
                beat = b + i * 0.25
                vel = 75 if i % 4 == 0 else (55 if i % 2 == 0 else 40)
                hit('hat_closed', beat, 0.08, vel)
            if i % 8 == 4:
                hit('hat_open', beat, 0.15, 65)
            if bar == 0:
                hit('crash', b, 2.0, 85)

    elif style == 'lofi':
        for bar in range(bars):
            b = bar * 4
            hit('kick', b, 0.4, 100)
            hit('kick', b + 1.75, 0.4, 80)
            hit('snare', b + 1, 0.35, 85)
            hit('snare', b + 3, 0.35, 85)
            for i in range(8):
                beat = b + i * 0.5
                if i % 2 == 1:
                    beat += 1/12  # gentle swing
                vel = 60 if i % 2 == 0 else 40
                hit('hat_closed', beat, 0.1, vel)

    return pieces


def generate_bass_notes(bpm, bars, root_class, intervals, style='walking', seed=42):
    """Generate bass MIDI notes in the given key."""
    rng = random.Random(seed)
    notes = []
    scale = get_scale_notes(root_class, intervals, octave_low=1, octave_high=2)
    root = root_class + 2 * 12
    closest_root = min(scale, key=lambda n: abs(n - root))
    root_idx = scale.index(closest_root)

    def b2s(beat):
        return beat_to_sec(beat, bpm)

    if style == 'walking':
        for bar in range(bars):
            b = bar * 4
            for beat in range(4):
                if beat == 0:
                    pitch = closest_root
                else:
                    idx = (root_idx + rng.choice([-1, 0, 1, 2, 3])) % len(scale)
                    pitch = scale[idx]
                vel = 100 if beat == 0 else 85
                notes.append(MidiNote(pitch, vel, b2s(b + beat), b2s(0.9)))

    elif style == 'syncopated':
        fifth_idx = min(root_idx + 4, len(scale) - 1)
        patterns = [
            [(0, closest_root, 100), (2.5, scale[fifth_idx], 90), (3.5, closest_root, 85)],
            [(0, closest_root, 110), (1.5, scale[fifth_idx], 80), (3, closest_root + 12, 90)],
        ]
        for bar in range(bars):
            b = bar * 4
            pattern = patterns[bar % len(patterns)]
            for offset, pitch, vel in pattern:
                pitch = max(0, min(127, pitch))
                notes.append(MidiNote(pitch, vel, b2s(b + offset), b2s(0.8)))

    elif style == 'octave':
        for bar in range(bars):
            b = bar * 4
            notes.append(MidiNote(closest_root, 110, b2s(b), b2s(0.4)))
            notes.append(MidiNote(closest_root + 12, 90, b2s(b + 1), b2s(0.4)))
            notes.append(MidiNote(closest_root, 95, b2s(b + 2), b2s(0.4)))
            notes.append(MidiNote(closest_root + 12, 85, b2s(b + 3), b2s(0.4)))

    return notes


def generate_keys_notes(bpm, bars, root_class, intervals, style='chords'):
    """Generate keys/pad MIDI notes."""
    notes = []
    scale = get_scale_notes(root_class, intervals, octave_low=3, octave_high=5)

    def b2s(beat):
        return beat_to_sec(beat, bpm)

    def triad(degree_idx):
        all_notes = sorted(set(
            root_class + iv + (oct + 1) * 12
            for oct in range(3, 5) for iv in intervals
        ))
        if degree_idx >= len(all_notes):
            degree_idx = 0
        root = all_notes[degree_idx]
        chord = [root]
        count = 0
        for n in all_notes:
            if n > root:
                count += 1
                if count == 2:
                    chord.append(n)
                elif count == 4:
                    chord.append(n)
                    break
        return chord

    prog_degrees = [0, 5, 2, 6]

    if style == 'chords':
        for bar in range(bars):
            b = bar * 4
            chord = triad(prog_degrees[bar % len(prog_degrees)])
            for pitch in chord:
                notes.append(MidiNote(pitch, 80, b2s(b), b2s(3.75)))

    elif style == 'arpeggiated':
        for bar in range(bars):
            b = bar * 4
            chord = triad(prog_degrees[bar % len(prog_degrees)])
            arp_notes = (chord * 3)[:9]
            step = 4.0 / len(arp_notes)
            for i, pitch in enumerate(arp_notes):
                vel = max(40, 75 - i * 3)
                notes.append(MidiNote(pitch, vel, b2s(b + i * step), b2s(step * 0.7)))

    elif style == 'stabs':
        for bar in range(bars):
            b = bar * 4
            chord = triad(prog_degrees[bar % len(prog_degrees)])
            # Stab on beat 1 and the & of 2
            for offset in [0, 1.5, 3]:
                for pitch in chord:
                    notes.append(MidiNote(pitch, 95, b2s(b + offset), b2s(0.15)))

    return notes


def generate_lead_notes(bpm, bars, root_class, intervals, style='melody', seed=123):
    """Generate lead melody MIDI notes."""
    rng = random.Random(seed)
    notes = []
    scale = get_scale_notes(root_class, intervals, octave_low=4, octave_high=5)

    def b2s(beat):
        return beat_to_sec(beat, bpm)

    if style == 'melody':
        # Simple stepwise melody with occasional leaps
        idx = len(scale) // 2  # start in middle
        for bar in range(bars):
            b = bar * 4
            num_notes = rng.choice([4, 6, 8])
            step = 4.0 / num_notes
            for i in range(num_notes):
                # Step or leap
                if rng.random() < 0.7:
                    idx += rng.choice([-1, 1])
                else:
                    idx += rng.choice([-3, -2, 2, 3])
                idx = max(0, min(len(scale) - 1, idx))
                vel = rng.randint(70, 110)
                dur = step * rng.uniform(0.5, 0.9)
                notes.append(MidiNote(scale[idx], vel, b2s(b + i * step), b2s(dur)))

    elif style == 'arpeggiated':
        # Use the keys arpeggio generator at a higher octave
        return generate_keys_notes(bpm, bars, root_class, intervals, style='arpeggiated')

    return notes


# ─── Rendering Engine ────────────────────────────────────────────────

class HermesEnsemble:
    """Headless VST3 rendering engine for the AI ensemble."""

    SURGE_VST3 = '/usr/lib/vst3/Surge XT.vst3'

    def __init__(self, sample_rate=SAMPLE_RATE, buffer_size=BUFFER_SIZE):
        self.sample_rate = sample_rate
        self.buffer_size = buffer_size
        self.rendered_stems: Dict[str, np.ndarray] = {}

    def _render_single(self, name: str, preset_path: str, notes: List[MidiNote],
                       duration: float, volume: float = 1.0,
                       fx_chain: List[Dict] = None) -> np.ndarray:
        """Render a single Surge XT instance with a preset."""
        engine = daw.RenderEngine(self.sample_rate, self.buffer_size)
        synth = engine.make_plugin_processor(name, self.SURGE_VST3)

        # Load preset
        if preset_path and os.path.exists(preset_path):
            synth.load_preset(preset_path)

        # Add MIDI notes
        for note in notes:
            synth.add_midi_note(note.pitch, note.velocity, note.start, note.duration)

        # Build graph
        processors = [(synth, [])]
        prev_name = name

        if fx_chain:
            for i, fx_cfg in enumerate(fx_chain):
                fx_path = VST3_PATHS.get(fx_cfg['plugin'])
                if fx_path and os.path.exists(fx_path):
                    fx_name = f"{name}_fx{i}"
                    fx = engine.make_plugin_processor(fx_name, fx_path)
                    for param_name, param_val in fx_cfg.get('params', {}).items():
                        try:
                            for p in range(fx.get_plugin_parameter_size()):
                                if fx.get_parameter_name(p) == param_name:
                                    fx.set_parameter(p, param_val)
                                    break
                        except Exception:
                            pass
                    processors.append((fx, [prev_name]))
                    prev_name = fx_name

        engine.load_graph(processors)
        engine.render(duration + 0.5)
        audio = engine.get_audio()
        audio *= volume
        return audio

    def render_drums(self, drum_pieces: Dict[str, List[MidiNote]],
                     kit: Dict, duration: float, volume: float = 0.85) -> np.ndarray:
        """Render drums: separate Surge XT per piece, mixed together."""
        total_samples = int((duration + 0.5) * self.sample_rate)
        drum_bus = np.zeros((2, total_samples))

        # Volume balance per piece
        piece_volumes = {
            'kick': 1.0, 'snare': 0.9, 'hat_closed': 0.6, 'hat_open': 0.65,
            'crash': 0.5, 'ride': 0.55, 'clap': 0.8,
            'tom_high': 0.7, 'tom_mid': 0.7, 'tom_low': 0.75, 'tom_floor': 0.75,
        }

        for piece_name, notes in drum_pieces.items():
            preset_path = kit.get(piece_name)
            if not preset_path or not os.path.exists(preset_path):
                print(f'      (skip {piece_name}: no preset)', flush=True)
                continue

            audio = self._render_single(
                f'drum_{piece_name}', preset_path, notes, duration,
                volume=piece_volumes.get(piece_name, 0.7)
            )

            # Mix into drum bus
            if audio.shape[1] <= total_samples:
                drum_bus[:, :audio.shape[1]] += audio
            else:
                drum_bus += audio[:, :total_samples]

        drum_bus *= volume
        return drum_bus

    def render_melodic(self, name: str, preset_path: str, notes: List[MidiNote],
                       duration: float, volume: float = 0.8, pan: float = 0.0,
                       fx_chain: List[Dict] = None) -> np.ndarray:
        """Render a melodic instrument with preset and optional effects."""
        audio = self._render_single(name, preset_path, notes, duration,
                                    volume=1.0, fx_chain=fx_chain)

        # Apply volume and pan
        if audio.shape[0] >= 2:
            left_gain = volume * min(1.0, 1.0 - pan)
            right_gain = volume * min(1.0, 1.0 + pan)
            audio[0] *= left_gain
            audio[1] *= right_gain

        return audio

    def mix_and_save(self, stems: Dict[str, np.ndarray], output_dir: str,
                     sample_rate: int = None) -> Dict[str, str]:
        """Mix stems and save as WAV files. Returns {name: path}."""
        sr = sample_rate or self.sample_rate
        os.makedirs(output_dir, exist_ok=True)
        paths = {}
        max_len = max(a.shape[1] for a in stems.values())

        for name, audio in stems.items():
            safe_name = name.lower().replace(' ', '_').replace('-', '_')
            wav_path = os.path.join(output_dir, f'{safe_name}.wav')
            save_wav(audio, wav_path, sr)
            paths[name] = wav_path
            peak = np.max(np.abs(audio))
            print(f'    ├─ {name:12s} → {safe_name}.wav (peak: {peak:.3f})')

        # Master mix
        print(f'    └─ {"MIX":12s} → master_mix.wav ', end='', flush=True)
        master = np.zeros((2, max_len))
        for audio in stems.values():
            if audio.shape[1] < max_len:
                padded = np.zeros((2, max_len))
                padded[:, :audio.shape[1]] = audio
                audio = padded
            master += audio

        peak = np.max(np.abs(master))
        if peak > 0.95:
            master *= 0.95 / peak

        master_path = os.path.join(output_dir, 'master_mix.wav')
        save_wav(master, master_path, sr)
        paths['_master'] = master_path
        print(f'(peak: {np.max(np.abs(master)):.3f})')

        return paths


def save_wav(audio, path, sample_rate):
    """Save numpy audio array to WAV file (16-bit)."""
    # Ensure stereo
    if audio.ndim == 1:
        audio = np.stack([audio, audio])
    # Normalize to int16 range
    audio_int = (audio.T * 32767).clip(-32767, 32767).astype(np.int16)
    wavfile.write(path, sample_rate, audio_int)


# ─── RPP Generation (audio stems, not MIDI) ─────────────────────────

def generate_rpp_with_stems(config, stems, output_dir):
    """Generate a REAPER project with pre-rendered audio stems."""

    def guid():
        return '{' + str(uuid.uuid4()).upper() + '}'

    bpm = config['bpm']
    root_name = config['root_name']
    scale_name = config['scale_name']

    lines = []
    lines.append(f'<REAPER_PROJECT 0.1 "7.0" {int(uuid.uuid4().time_low)}')
    lines.append(f'  RIPPLE 0')
    lines.append(f'  GROUPOVERRIDE 0 0 0')
    lines.append(f'  AUTOXFADE 1')
    lines.append(f'  SAMPLERATE {SAMPLE_RATE} 0 0')
    lines.append(f'  TEMPO {bpm} 4 4')
    lines.append(f'  PLAYRATE 1 0 0.25 4')

    colors = {
        'drums': '16576', 'bass': '21760', 'keys': '26112',
        'lead': '29440', 'human': '33024'
    }

    for track_name, wav_path in stems.items():
        if track_name.startswith('_'):
            continue  # skip master

        # Determine color
        color = '16576'
        for key, c in colors.items():
            if key in track_name.lower():
                color = c
                break

        abs_wav = os.path.abspath(wav_path)
        # Get audio length
        try:
            rate, data = wavfile.read(abs_wav)
            length = len(data) / rate
        except Exception:
            length = config['duration']

        lines.append(f'  <TRACK {guid()}')
        lines.append(f'    NAME "{track_name}"')
        lines.append(f'    PEAKCOL {color}')
        lines.append(f'    BEAT -1')
        lines.append(f'    AUTOMODE 0')
        lines.append(f'    VOLPAN 1 0 -1 -1 1')
        lines.append(f'    MUTESOLO 0 0 0')
        lines.append(f'    IPHASE 0')
        lines.append(f'    PLAYOFFS 0 1')
        lines.append(f'    ISBUS 0 0')
        lines.append(f'    BUSCOMP 0 0 0 0 0')
        lines.append(f'    SHOWINMIX 1 0.6667 0.5 1 0.5 0 0 0')
        lines.append(f'    REC 0 0 1 0 0 0 0 0')
        lines.append(f'    TRACKHEIGHT 0 0 0 0 0 0')
        lines.append(f'    INQ 0 0 0 0.5 100 0 0 100')
        lines.append(f'    NCHAN 2')
        lines.append(f'    FX 1')
        lines.append(f'    TRACKID {guid()}')
        lines.append(f'    PERF 0')
        lines.append(f'    MAINSEND 1 0')
        # Audio item
        lines.append(f'    <ITEM')
        lines.append(f'      POSITION 0')
        lines.append(f'      SNAPOFFS 0')
        lines.append(f'      LENGTH {length:.6f}')
        lines.append(f'      LOOP 0')
        lines.append(f'      ALLTAKES 0')
        lines.append(f'      FADEIN 1 0.01 0 1 0 0 0')
        lines.append(f'      FADEOUT 1 0.01 0 1 0 0 0')
        lines.append(f'      MUTE 0 0')
        lines.append(f'      SEL 0')
        lines.append(f'      IGUID {guid()}')
        lines.append(f'      IID 1')
        lines.append(f'      NAME "{track_name}"')
        lines.append(f'      VOLPAN 1 0 1 -1')
        lines.append(f'      SOFFS 0')
        lines.append(f'      PLAYRATE 1 1 0 -1 0 0.0025')
        lines.append(f'      CHANMODE 0')
        lines.append(f'      GUID {guid()}')
        lines.append(f'      <SOURCE WAVE')
        lines.append(f'        FILE "{abs_wav}"')
        lines.append(f'      >')
        lines.append(f'    >')
        lines.append(f'  >')

    # Empty HUMAN track, armed for recording
    lines.append(f'  <TRACK {guid()}')
    lines.append(f'    NAME "HUMAN - Your Track ({root_name} {scale_name})"')
    lines.append(f'    PEAKCOL 33024')
    lines.append(f'    BEAT -1')
    lines.append(f'    AUTOMODE 0')
    lines.append(f'    VOLPAN 1 0 -1 -1 1')
    lines.append(f'    MUTESOLO 0 0 0')
    lines.append(f'    IPHASE 0')
    lines.append(f'    PLAYOFFS 0 1')
    lines.append(f'    ISBUS 0 0')
    lines.append(f'    BUSCOMP 0 0 0 0 0')
    lines.append(f'    SHOWINMIX 1 0.6667 0.5 1 0.5 0 0 0')
    lines.append(f'    REC 1 0 1 0 0 0 0 0')
    lines.append(f'    TRACKHEIGHT 0 0 0 0 0 0')
    lines.append(f'    INQ 0 0 0 0.5 100 0 0 100')
    lines.append(f'    NCHAN 2')
    lines.append(f'    FX 1')
    lines.append(f'    TRACKID {guid()}')
    lines.append(f'    PERF 0')
    lines.append(f'    MAINSEND 1 0')
    lines.append(f'  >')

    lines.append('>')

    rpp_path = os.path.join(output_dir,
        f'session_{root_name}_{scale_name}_{bpm}bpm.rpp')
    with open(rpp_path, 'w') as f:
        f.write('\n'.join(lines))

    return rpp_path


# ─── Main ────────────────────────────────────────────────────────────

def build_session(key='Am', bpm=130, bars=8, parts=None, drum_style='dnb',
                  output_dir=None, generate_rpp=True):
    """Build and render a full ensemble session. Returns dict with paths."""

    if parts is None:
        parts = ['drums', 'bass', 'keys']
    if output_dir is None:
        output_dir = os.path.expanduser('~/hermes_ensemble/sessions')

    root_class, intervals, root_name, scale_name = parse_key(key)
    duration = (bars * 4 * 60.0) / bpm
    style = drum_style  # use same style for all instrument presets

    # Create session dir
    session_name = f'{root_name}_{scale_name}_{bpm}bpm_{bars}bars'
    session_dir = os.path.join(output_dir, session_name)
    os.makedirs(session_dir, exist_ok=True)

    ensemble = HermesEnsemble()
    stems = {}  # name -> np.ndarray

    # ─── DRUMS ───
    if 'drums' in parts:
        print(f'    Rendering DRUMS ({style} kit)...', flush=True)
        drum_pieces = generate_drum_notes(bpm, bars, style=style)
        kit = get_drum_kit(style)
        print(f'      Kit: {kit["name"]}')
        for piece in drum_pieces:
            preset = kit.get(piece, '???')
            if preset and preset != '???':
                print(f'        {piece:12s} → {os.path.basename(preset)}')
        drums_audio = ensemble.render_drums(drum_pieces, kit, duration, volume=0.85)
        stems['DRUMS'] = drums_audio

    # ─── BASS ───
    if 'bass' in parts:
        bass_preset = get_bass_preset(style)
        print(f'    Rendering BASS → {os.path.basename(bass_preset)}', flush=True)
        bass_notes = generate_bass_notes(bpm, bars, root_class, intervals, style='syncopated')
        stems['BASS'] = ensemble.render_melodic(
            'bass', bass_preset, bass_notes, duration,
            volume=0.80, pan=0.0
        )

    # ─── KEYS ───
    if 'keys' in parts:
        keys_preset = get_keys_preset(style)
        print(f'    Rendering KEYS → {os.path.basename(keys_preset)}', flush=True)
        keys_notes = generate_keys_notes(bpm, bars, root_class, intervals, style='chords')
        stems['KEYS'] = ensemble.render_melodic(
            'keys', keys_preset, keys_notes, duration,
            volume=0.65, pan=-0.15,
            fx_chain=[{'plugin': 'dragonfly_hall', 'params': {}}]
        )

    # ─── LEAD ───
    if 'lead' in parts:
        lead_preset = get_lead_preset(style)
        print(f'    Rendering LEAD → {os.path.basename(lead_preset)}', flush=True)
        lead_notes = generate_lead_notes(bpm, bars, root_class, intervals, style='melody')
        stems['LEAD'] = ensemble.render_melodic(
            'lead', lead_preset, lead_notes, duration,
            volume=0.70, pan=0.2,
            fx_chain=[{'plugin': 'dragonfly_room', 'params': {}}]
        )

    # ─── MIX & SAVE ───
    print(f'\n  Saving stems...')
    stem_paths = ensemble.mix_and_save(stems, session_dir)

    result = {
        'session_dir': session_dir,
        'stems': stem_paths,
        'key': f'{root_name} {scale_name}',
        'bpm': bpm,
        'bars': bars,
        'duration': duration,
        'style': style,
    }

    # Generate REAPER project
    if generate_rpp:
        config = {
            'bpm': bpm,
            'root_name': root_name,
            'scale_name': scale_name,
            'duration': duration,
        }
        rpp_path = generate_rpp_with_stems(config, stem_paths, session_dir)
        result['rpp'] = rpp_path

    # Save session metadata
    meta_path = os.path.join(session_dir, 'session.json')
    meta = {k: v for k, v in result.items() if k != 'stems'}
    meta['stems'] = {k: os.path.basename(v) for k, v in stem_paths.items()}
    with open(meta_path, 'w') as f:
        json.dump(meta, f, indent=2)

    return result


def main():
    parser = argparse.ArgumentParser(description='Hermes Ensemble Engine v2 — DawDreamer Edition')
    parser.add_argument('--key', default='Am', help='Musical key (e.g., Am, C, F# minor)')
    parser.add_argument('--bpm', type=int, default=130, help='Tempo in BPM')
    parser.add_argument('--bars', type=int, default=8, help='Number of bars')
    parser.add_argument('--parts', default='drums,bass,keys',
                        help='Comma-separated: drums,bass,keys,lead')
    parser.add_argument('--drum-style', default='dnb',
                        help='Drum style: dnb, rock, hiphop, halftime')
    parser.add_argument('--rpp', action='store_true', default=True,
                        help='Generate REAPER project (default: yes)')
    parser.add_argument('--no-rpp', action='store_true',
                        help='Skip REAPER project generation')
    parser.add_argument('--output-dir', default=None, help='Output directory')

    args = parser.parse_args()
    parts = [p.strip() for p in args.parts.split(',')]

    print()
    print('══════════════════════════════════════════════════════')
    print('  HERMES ENSEMBLE v2.0 — DawDreamer Edition')
    print('══════════════════════════════════════════════════════')

    result = build_session(
        key=args.key,
        bpm=args.bpm,
        bars=args.bars,
        parts=parts,
        drum_style=args.drum_style,
        output_dir=args.output_dir,
        generate_rpp=not args.no_rpp,
    )

    print()
    print('══════════════════════════════════════════════════════')
    print(f'  Session: {result["key"]} @ {result["bpm"]} BPM, {result["bars"]} bars')
    print(f'  Duration: {result["duration"]:.1f}s')
    print(f'  Output: {result["session_dir"]}/')
    print('──────────────────────────────────────────────────────')
    print('  Stems:')
    for name, path in result['stems'].items():
        label = 'MIX' if name == '_master' else name
        print(f'    {label:12s} → {os.path.basename(path)}')
    if 'rpp' in result:
        print(f'  REAPER:      → {os.path.basename(result["rpp"])}')
    print()
    print('  Open in REAPER:')
    if 'rpp' in result:
        print(f'    /opt/REAPER/reaper "{result["rpp"]}"')
    print()
    print('  The REAPER project has pre-rendered audio — no VST3')
    print('  plugins needed. Just play, arm your track, and jam.')
    print('══════════════════════════════════════════════════════')


if __name__ == '__main__':
    main()
