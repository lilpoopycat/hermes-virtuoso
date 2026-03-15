#!/usr/bin/env python3
"""
HERMES ENSEMBLE — Pedalboard Rendering Engine
Renders MIDI notes through Surge XT presets using Spotify's pedalboard.
Handles FXP→vstpreset conversion automatically.
"""

import os
import struct
import tempfile
import numpy as np
from scipy.io import wavfile
from pedalboard import load_plugin
import mido

SURGE_VST3 = '/usr/lib/vst3/Surge XT.vst3'
SURGE_CLASS_ID = b'ABCDEF019182FAEB566D624153675854'
SAMPLE_RATE = 48000.0

# Cache for converted presets
_vstpreset_cache = {}


def build_vstpreset(fxp_path):
    """Convert Surge XT .fxp to .vstpreset bytes."""
    if fxp_path in _vstpreset_cache:
        return _vstpreset_cache[fxp_path]

    with open(fxp_path, 'rb') as f:
        fxp = f.read()
    component_data = fxp[60:]  # Skip FXP header

    comp_offset = 48
    comp_size = len(component_data)
    cont_offset = comp_offset + comp_size
    chunk_list_offset = cont_offset

    chunk_list = b'List'
    chunk_list += struct.pack('<i', 2)
    chunk_list += b'Comp' + struct.pack('<q', comp_offset) + struct.pack('<q', comp_size)
    chunk_list += b'Cont' + struct.pack('<q', cont_offset) + struct.pack('<q', 0)

    header = b'VST3' + struct.pack('<I', 1) + SURGE_CLASS_ID + struct.pack('<Q', chunk_list_offset)
    result = header + component_data + chunk_list
    _vstpreset_cache[fxp_path] = result
    return result


def load_surge_with_preset(fxp_path):
    """Load Surge XT with an FXP preset applied."""
    surge = load_plugin(SURGE_VST3)
    if fxp_path and os.path.exists(fxp_path):
        vp = build_vstpreset(fxp_path)
        # Write temp vstpreset
        tmp = tempfile.NamedTemporaryFile(suffix='.vstpreset', delete=False, dir='/tmp')
        tmp.write(vp)
        tmp.close()
        try:
            surge.load_preset(tmp.name)
        except Exception as e:
            print(f'    WARNING: Failed to load preset {os.path.basename(fxp_path)}: {e}')
        finally:
            os.unlink(tmp.name)
    return surge


def render_notes(fxp_path, notes, duration, sample_rate=SAMPLE_RATE):
    """Render a list of MidiNote objects through a Surge XT preset.
    
    Args:
        fxp_path: Path to .fxp preset file
        notes: List of MidiNote(pitch, velocity, start, duration)
        duration: Total render duration in seconds
        sample_rate: Sample rate
    
    Returns:
        np.ndarray of shape (2, num_samples)
    """
    surge = load_surge_with_preset(fxp_path)

    # Convert notes to mido messages
    messages = []
    for note in notes:
        messages.append(mido.Message('note_on', note=note.pitch, velocity=note.velocity, time=note.start))
        messages.append(mido.Message('note_off', note=note.pitch, velocity=0, time=note.start + note.duration))

    # Sort by time
    messages.sort(key=lambda m: m.time)

    # Render
    audio = surge.process(messages, duration=duration + 0.5, sample_rate=sample_rate)
    return audio


def render_drum_kit(drum_pieces, kit_presets, duration, volume=0.85, sample_rate=SAMPLE_RATE):
    """Render a full drum kit: separate Surge XT per piece, mixed together.
    
    Args:
        drum_pieces: Dict[str, List[MidiNote]] — piece name → notes
        kit_presets: Dict[str, str] — piece name → .fxp path
        duration: Total duration in seconds
        volume: Master drum volume
    
    Returns:
        np.ndarray of shape (2, num_samples)
    """
    total_samples = int((duration + 0.5) * sample_rate)
    drum_bus = np.zeros((2, total_samples), dtype=np.float32)

    piece_volumes = {
        'kick': 0.7, 'snare': 0.65, 'hat_closed': 0.35, 'hat_open': 0.4,
        'crash': 0.3, 'ride': 0.35, 'clap': 0.55,
        'tom_high': 0.5, 'tom_mid': 0.5, 'tom_low': 0.55,
    }

    for piece_name, notes in drum_pieces.items():
        preset_path = kit_presets.get(piece_name)
        if not preset_path or not os.path.exists(preset_path):
            continue

        audio = render_notes(preset_path, notes, duration, sample_rate)
        audio *= piece_volumes.get(piece_name, 0.7)

        # Mix into drum bus
        n = min(audio.shape[1], total_samples)
        drum_bus[:, :n] += audio[:, :n]

    drum_bus *= volume
    return drum_bus


def render_melodic(fxp_path, notes, duration, volume=0.8, pan=0.0,
                   sample_rate=SAMPLE_RATE):
    """Render a melodic instrument."""
    audio = render_notes(fxp_path, notes, duration, sample_rate)

    if audio.shape[0] >= 2:
        left_gain = volume * min(1.0, 1.0 - pan)
        right_gain = volume * min(1.0, 1.0 + pan)
        audio[0] *= left_gain
        audio[1] *= right_gain

    return audio


def save_wav(audio, path, sample_rate=SAMPLE_RATE):
    """Save audio to WAV."""
    if audio.ndim == 1:
        audio = np.stack([audio, audio])
    audio_int = (audio.T * 32767).clip(-32767, 32767).astype(np.int16)
    wavfile.write(path, int(sample_rate), audio_int)


def mix_stems(stems, output_dir, sample_rate=SAMPLE_RATE):
    """Mix and save all stems + master. Returns {name: path}."""
    os.makedirs(output_dir, exist_ok=True)
    paths = {}
    max_len = max(a.shape[1] for a in stems.values())

    for name, audio in stems.items():
        safe_name = name.lower().replace(' ', '_').replace('-', '_')
        wav_path = os.path.join(output_dir, f'{safe_name}.wav')
        save_wav(audio, wav_path, sample_rate)
        paths[name] = wav_path
        peak = np.max(np.abs(audio))
        print(f'    {name:12s} → {safe_name}.wav (peak: {peak:.3f})')

    # Master mix
    master = np.zeros((2, max_len), dtype=np.float32)
    for audio in stems.values():
        n = min(audio.shape[1], max_len)
        master[:, :n] += audio[:, :n]

    peak = np.max(np.abs(master))
    if peak > 0.95:
        master *= 0.95 / peak

    master_path = os.path.join(output_dir, 'master_mix.wav')
    save_wav(master, master_path, sample_rate)
    paths['_master'] = master_path
    print(f'    {"MIX":12s} → master_mix.wav (peak: {np.max(np.abs(master)):.3f})')

    return paths
