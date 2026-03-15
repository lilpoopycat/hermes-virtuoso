#!/usr/bin/env python3
"""
HERMES ENSEMBLE — Sample-Based Drum Engine
Loads real recorded drum WAVs (CrocellKit) and renders patterns via numpy mixing.
No plugins, no audio drivers, pure Python.
"""

import os
import glob
import numpy as np
from scipy.io import wavfile
import warnings
warnings.filterwarnings('ignore', category=wavfile.WavFileWarning)

CROCELL_PATH = '/home/sauce/Downloads/CrocellKit'
SAMPLE_RATE = 48000

# Map our piece names to CrocellKit instrument folders
PIECE_TO_FOLDER = {
    'kick':       'KDrumL',
    'snare':      'Snare',
    'snare_rim':  'SnareRim',
    'snare_rimshot': 'SnareRimShot',
    'hat_closed': 'HihatClosed',
    'hat_open':   'HihatOpen',
    'hat_pedal':  'HihatPedal',
    'crash':      'CrashR',
    'ride':       'RideR',
    'ride_bell':  'RideRBell',
    'tom_high':   'Tom1',
    'tom_mid':    'Tom2',
    'tom_floor':  'FTom1',
    'tom_low':    'FTom2',
    'splash':     'SplashL',
    'china':      'ChinaL',
}

# Channels to use for stereo mixdown from the 15-channel recordings
# CrocellKit channels (varies by instrument, but typically):
#   0-1: Close mics L/R
#   2-3: Overhead L/R  
#   4+:  Room mics, etc.
# We'll mix close + overhead for a balanced sound
CLOSE_L = 0
CLOSE_R = 1
OH_L = 2
OH_R = 3


class DrumKit:
    """Loads CrocellKit samples and renders drum patterns to audio."""

    def __init__(self, kit_path=CROCELL_PATH, sample_rate=SAMPLE_RATE):
        self.kit_path = kit_path
        self.sr = sample_rate
        self._cache = {}  # folder -> sorted list of (velocity_index, stereo_sample)

    def _load_instrument(self, folder_name):
        """Load all velocity layers for an instrument, mixdown to stereo."""
        if folder_name in self._cache:
            return self._cache[folder_name]

        folder = os.path.join(self.kit_path, folder_name, 'samples')
        if not os.path.isdir(folder):
            return []

        wavs = sorted(glob.glob(os.path.join(folder, '*.wav')))
        layers = []
        for wav_path in wavs:
            # Extract velocity index from filename (e.g., "10-KDrumL.wav" -> 10)
            basename = os.path.basename(wav_path)
            try:
                vel_idx = int(basename.split('-')[0])
            except ValueError:
                continue

            sr, data = wavfile.read(wav_path)
            # data shape: (num_samples, num_channels) — float32

            if data.ndim == 1:
                stereo = np.stack([data, data])
            elif data.shape[1] >= 4:
                # Mix close mics + overheads for natural sound
                left = data[:, CLOSE_L] * 0.7 + data[:, OH_L] * 0.3
                right = data[:, CLOSE_R] * 0.7 + data[:, OH_R] * 0.3
                stereo = np.stack([left, right])
            elif data.shape[1] >= 2:
                stereo = data[:, :2].T
            else:
                stereo = np.stack([data[:, 0], data[:, 0]])

            layers.append((vel_idx, stereo.astype(np.float32)))

        layers.sort(key=lambda x: x[0])
        self._cache[folder_name] = layers
        return layers

    def get_sample(self, piece_name, velocity=100):
        """Get the best-matching velocity layer for a piece at given velocity (0-127)."""
        folder = PIECE_TO_FOLDER.get(piece_name)
        if not folder:
            return None

        layers = self._load_instrument(folder)
        if not layers:
            return None

        # Map MIDI velocity (0-127) to layer index
        # Layers are numbered roughly 10-50+ depending on instrument
        num_layers = len(layers)
        # Scale velocity to layer index
        target_idx = int((velocity / 127.0) * (num_layers - 1))
        target_idx = max(0, min(num_layers - 1, target_idx))

        vel_idx, sample = layers[target_idx]
        # Scale amplitude by velocity
        gain = velocity / 127.0
        return sample * gain

    def render_pattern(self, drum_pieces, duration, volume=0.85):
        """Render drum pattern from piece dict.
        
        Args:
            drum_pieces: Dict[str, List[MidiNote]] from generate_drum_notes()
            duration: Total duration in seconds
            volume: Master volume
        
        Returns:
            np.ndarray shape (2, num_samples)
        """
        total_samples = int((duration + 1.0) * self.sr)  # extra 1s for tails
        output = np.zeros((2, total_samples), dtype=np.float32)

        for piece_name, notes in drum_pieces.items():
            if piece_name not in PIECE_TO_FOLDER:
                continue

            for note in notes:
                sample = self.get_sample(piece_name, note.velocity)
                if sample is None:
                    continue

                start = int(note.start * self.sr)
                end = start + sample.shape[1]

                if start >= total_samples:
                    continue
                if end > total_samples:
                    end = total_samples
                    sample = sample[:, :end - start]

                output[:, start:end] += sample

        # Apply volume
        output *= volume

        # Trim to requested duration + 0.5s tail
        trim = int((duration + 0.5) * self.sr)
        if output.shape[1] > trim:
            output = output[:, :trim]

        return output


def save_wav(audio, path, sample_rate=SAMPLE_RATE):
    """Save stereo float audio to 16-bit WAV."""
    audio_int = (audio.T * 32767).clip(-32767, 32767).astype(np.int16)
    wavfile.write(path, sample_rate, audio_int)


# Quick test
if __name__ == '__main__':
    import sys
    sys.path.insert(0, os.path.dirname(__file__))
    from ensemble_engine_v2 import generate_drum_notes, MidiNote

    kit = DrumKit()

    # Render a simple pattern: kick-hat-snare-hat at 120bpm, 4 bars
    BPM = 120
    BARS = 4
    drum_pieces = generate_drum_notes(BPM, BARS, style='dnb')
    duration = (BARS * 4 * 60.0) / BPM

    print(f'Rendering CrocellKit drums: {BPM} BPM, {BARS} bars')
    for piece, notes in drum_pieces.items():
        print(f'  {piece:15s}: {len(notes)} hits')

    audio = kit.render_pattern(drum_pieces, duration)
    peak = np.max(np.abs(audio))
    print(f'Peak: {peak:.3f}')

    out_path = os.path.expanduser('~/hermes_ensemble/sessions/test_crocell/drums.wav')
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    save_wav(audio, out_path)
    print(f'Saved: {out_path}')
