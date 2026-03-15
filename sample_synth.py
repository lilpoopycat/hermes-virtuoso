#!/usr/bin/env python3
"""
HERMES ENSEMBLE — SoundFont-Based Instrument Renderer
Uses FluidSynth to render MIDI patterns through GM SoundFont instruments.
Real sampled pianos, basses, strings, organs — not synthesis.
"""

import numpy as np
import fluidsynth

SOUNDFONT = '/usr/share/sounds/sf2/TimGM6mb.sf2'
SAMPLE_RATE = 48000

# GM Program numbers for common instruments
GM_PROGRAMS = {
    # Bass
    'acoustic_bass':    32,
    'electric_bass':    33,
    'finger_bass':      33,
    'picked_bass':      34,
    'fretless_bass':    35,
    'slap_bass':        36,
    'synth_bass':       38,
    # Keys
    'acoustic_piano':    0,
    'bright_piano':      1,
    'electric_piano':    4,
    'rhodes':            4,
    'dx_piano':          5,
    'harpsichord':       6,
    'clavinet':          7,
    'organ':            16,
    'church_organ':     19,
    # Pads / Strings
    'strings':          48,
    'string_ensemble':  48,
    'synth_strings':    50,
    'choir':            52,
    'pad_warm':         89,
    'pad_sweep':        95,
    # Leads
    'square_lead':      80,
    'saw_lead':         81,
    'calliope':         82,
    'chiff':            83,
    'synth_lead':       81,
    # Guitar
    'acoustic_guitar':  24,
    'clean_guitar':     27,
    'muted_guitar':     28,
    'overdrive_guitar': 29,
    'distortion_guitar':30,
}

# Style → instrument mapping
STYLE_INSTRUMENTS = {
    'dnb': {
        'bass': 'synth_bass',
        'keys': 'pad_warm',
        'lead': 'saw_lead',
    },
    'rock': {
        'bass': 'finger_bass',
        'keys': 'organ',
        'lead': 'overdrive_guitar',
    },
    'hiphop': {
        'bass': 'synth_bass',
        'keys': 'electric_piano',
        'lead': 'square_lead',
    },
    'halftime': {
        'bass': 'synth_bass',
        'keys': 'pad_sweep',
        'lead': 'calliope',
    },
    'electronic': {
        'bass': 'synth_bass',
        'keys': 'dx_piano',
        'lead': 'saw_lead',
    },
    'lofi': {
        'bass': 'fretless_bass',
        'keys': 'electric_piano',
        'lead': 'acoustic_guitar',
    },
}


class SoundFontRenderer:
    """Render MIDI patterns through GM SoundFont instruments via FluidSynth."""

    def __init__(self, soundfont=SOUNDFONT, sample_rate=SAMPLE_RATE):
        self.soundfont = soundfont
        self.sr = sample_rate

    def render(self, notes, program, volume=0.8, pan=0.0, channel=0):
        """Render a list of MidiNote objects through a GM program.
        
        Args:
            notes: List of MidiNote(pitch, velocity, start, duration)
            program: GM program number or name string
            volume: 0.0 - 1.0
            pan: -1.0 (left) to 1.0 (right)
        
        Returns:
            np.ndarray shape (2, num_samples)
        """
        if isinstance(program, str):
            program = GM_PROGRAMS.get(program, 0)

        # Sort notes by start time
        sorted_notes = sorted(notes, key=lambda n: n.start)
        if not sorted_notes:
            return np.zeros((2, self.sr), dtype=np.float32)

        # Calculate total duration
        max_end = max(n.start + n.duration for n in sorted_notes)
        total_dur = max_end + 1.0  # extra second for release tails

        # Create FluidSynth instance
        fs = fluidsynth.Synth(samplerate=float(self.sr))
        sfid = fs.sfload(self.soundfont)
        fs.program_select(channel, sfid, 0, program)

        # Build a timeline of events sorted by time
        events = []
        for note in sorted_notes:
            events.append((note.start, 'on', note.pitch, note.velocity))
            events.append((note.start + note.duration, 'off', note.pitch, 0))
        events.sort(key=lambda e: e[0])

        # Render by processing events in chronological order
        chunks = []
        current_time = 0.0

        for time, etype, pitch, vel in events:
            # Render silence/audio up to this event
            dt = time - current_time
            if dt > 0:
                n_samples = int(dt * self.sr)
                if n_samples > 0:
                    chunk = fs.get_samples(n_samples)
                    chunks.append(chunk)
                current_time = time

            # Process the event
            if etype == 'on':
                fs.noteon(channel, pitch, vel)
            else:
                fs.noteoff(channel, pitch)

        # Render remaining tail
        remaining = total_dur - current_time
        if remaining > 0:
            chunks.append(fs.get_samples(int(remaining * self.sr)))

        fs.delete()

        # Combine and reshape to stereo
        if not chunks:
            return np.zeros((2, self.sr), dtype=np.float32)

        raw = np.concatenate(chunks)
        stereo = raw.reshape(-1, 2).T.astype(np.float32)

        # Normalize (FluidSynth outputs very hot)
        peak = np.max(np.abs(stereo))
        if peak > 0:
            stereo = stereo / peak

        # Apply volume and pan
        left_gain = volume * min(1.0, 1.0 - pan)
        right_gain = volume * min(1.0, 1.0 + pan)
        stereo[0] *= left_gain
        stereo[1] *= right_gain

        return stereo


def get_instrument(style, role):
    """Get GM program name for a style + role combo."""
    style_map = STYLE_INSTRUMENTS.get(style, STYLE_INSTRUMENTS['dnb'])
    return style_map.get(role, 'acoustic_piano')


if __name__ == '__main__':
    import os, sys
    sys.path.insert(0, os.path.dirname(__file__))
    from ensemble_engine_v2 import (
        generate_bass_notes, generate_keys_notes, generate_lead_notes,
        parse_key, MidiNote
    )
    from scipy.io import wavfile

    renderer = SoundFontRenderer()
    root, intervals, rn, sn = parse_key('Am')
    BPM, BARS = 130, 4
    dur = (BARS * 4 * 60.0) / BPM

    OUT = os.path.expanduser('~/hermes_ensemble/sessions/test_soundfont')
    os.makedirs(OUT, exist_ok=True)

    # Bass
    bass_notes = generate_bass_notes(BPM, BARS, root, intervals, style='syncopated')
    bass = renderer.render(bass_notes, 'synth_bass', volume=0.8)
    wavfile.write(f'{OUT}/bass.wav', 48000, (bass.T*32767).clip(-32767,32767).astype(np.int16))
    print(f'Bass: peak={np.max(np.abs(bass)):.3f}')

    # Keys
    keys_notes = generate_keys_notes(BPM, BARS, root, intervals, style='chords')
    keys = renderer.render(keys_notes, 'pad_warm', volume=0.6, pan=-0.15)
    wavfile.write(f'{OUT}/keys.wav', 48000, (keys.T*32767).clip(-32767,32767).astype(np.int16))
    print(f'Keys: peak={np.max(np.abs(keys)):.3f}')

    # Lead
    lead_notes = generate_lead_notes(BPM, BARS, root, intervals, style='melody')
    lead = renderer.render(lead_notes, 'saw_lead', volume=0.7, pan=0.2)
    wavfile.write(f'{OUT}/lead.wav', 48000, (lead.T*32767).clip(-32767,32767).astype(np.int16))
    print(f'Lead: peak={np.max(np.abs(lead)):.3f}')

    print(f'Saved to {OUT}/')
