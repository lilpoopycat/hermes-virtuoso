#!/usr/bin/env python3
"""Quick integration test: render a DnB session with real Surge XT presets."""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from render_engine import mix_stems, SAMPLE_RATE
from sample_drums import DrumKit
from sample_synth import SoundFontRenderer, get_instrument
from ensemble_engine_v2 import (
    generate_drum_notes, generate_bass_notes, generate_keys_notes,
    generate_lead_notes, parse_key, MidiNote
)

KEY = 'Am'
BPM = 130
BARS = 8
STYLE = 'dnb'
OUTPUT = '/home/sauce/hermes_ensemble/sessions/full_session'

root_class, intervals, root_name, scale_name = parse_key(KEY)
duration = (BARS * 4 * 60.0) / BPM

print(f'Rendering: {root_name} {scale_name} @ {BPM} BPM, {BARS} bars ({duration:.1f}s)')
print(f'Style: {STYLE}')
print()

stems = {}

# DRUMS — CrocellKit real samples
print('DRUMS: CrocellKit (real recorded samples)')
drum_pieces = generate_drum_notes(BPM, BARS, style=STYLE)
kit = DrumKit()
for piece, notes in drum_pieces.items():
    print(f'    {piece:15s} {len(notes)} hits')
drums_raw = kit.render_pattern(drum_pieces, duration, volume=1.0)
# Normalize drum bus
import numpy as np
peak = np.max(np.abs(drums_raw))
if peak > 0:
    drums_raw = drums_raw / peak * 0.75
stems['DRUMS'] = drums_raw

# Melodic instruments via FluidSynth / SoundFont
sf = SoundFontRenderer()

# BASS
bass_prog = get_instrument(STYLE, 'bass')
print(f'\nBASS: GM "{bass_prog}"')
bass_notes = generate_bass_notes(BPM, BARS, root_class, intervals, style='syncopated')
stems['BASS'] = sf.render(bass_notes, bass_prog, volume=0.80)

# KEYS
keys_prog = get_instrument(STYLE, 'keys')
print(f'KEYS: GM "{keys_prog}"')
keys_notes = generate_keys_notes(BPM, BARS, root_class, intervals, style='chords')
stems['KEYS'] = sf.render(keys_notes, keys_prog, volume=0.60, pan=-0.15)

# LEAD
lead_prog = get_instrument(STYLE, 'lead')
print(f'LEAD: GM "{lead_prog}"')
lead_notes = generate_lead_notes(BPM, BARS, root_class, intervals, style='melody')
stems['LEAD'] = sf.render(lead_notes, lead_prog, volume=0.65, pan=0.2)

# MIX
print(f'\nSaving to {OUTPUT}/')
paths = mix_stems(stems, OUTPUT)

print(f'\nDone! Listen: aplay {paths["_master"]}')
