#!/usr/bin/env python3
"""
HERMES ENSEMBLE ENGINE v0.1
Generates REAPER projects with AI session musicians.

Usage:
    python ensemble_engine.py --key Am --bpm 130 --bars 8
    python ensemble_engine.py --key "C major" --bpm 120 --bars 16 --parts drums,bass,keys
"""

import argparse
import uuid
import os
import struct
import sys

# ─── CONSTANTS ───────────────────────────────────────────────────────
PPQ = 960  # Pulses per quarter note (REAPER default)

# Note name to MIDI number mapping
NOTE_MAP = {
    'c': 0, 'd': 2, 'e': 4, 'f': 5, 'g': 7, 'a': 9, 'b': 11
}

# Scale intervals (semitones from root)
SCALES = {
    'major':     [0, 2, 4, 5, 7, 9, 11],
    'minor':     [0, 2, 3, 5, 7, 8, 10],
    'dorian':    [0, 2, 3, 5, 7, 9, 10],
    'phrygian':  [0, 1, 3, 5, 7, 8, 10],
    'mixolydian':[0, 2, 4, 5, 7, 9, 10],
    'aeolian':   [0, 2, 3, 5, 7, 8, 10],  # same as natural minor
    'pentatonic':[0, 2, 4, 7, 9],
    'blues':     [0, 3, 5, 6, 7, 10],
}

# GM Drum Map (used by DrumGizmo / standard kits)
GM_DRUMS = {
    'kick': 36, 'snare': 38, 'rimshot': 37,
    'hat_closed': 42, 'hat_open': 46, 'hat_pedal': 44,
    'crash': 49, 'ride': 51, 'ride_bell': 53,
    'tom_high': 50, 'tom_mid': 47, 'tom_low': 45,
    'tom_floor': 43, 'clap': 39,
}

# ─── Plugin References (from REAPER's vstplugins64.ini) ─────────────
# Format: {name, vst3_file, uid_hex, display_name, is_instrument}
PLUGINS = {
    'surge_xt': {
        'display': 'VST3i: Surge XT (Surge Synth Team)',
        'file': 'Surge_XT.vst3',
        'uid': '661331015',
        'class_id': 'ABCDEF019182FAEB566D624153675854',
        'is_instrument': True,
    },
    'surge_fx': {
        'display': 'VST3: Surge XT Effects (Surge Synth Team)',
        'file': 'Surge_XT_Effects.vst3',
        'uid': '1264445692',
        'class_id': 'ABCDEF019182FAEB566D624153465854',
        'is_instrument': False,
    },
    'dragonfly_hall': {
        'display': 'VST3: Dragonfly Hall Reverb (Michael Willis and Rob vd Berg)',
        'file': 'DragonflyHallReverb.vst3',
        'uid': '285855749',
        'class_id': '2046504473616C633172666400000000',
        'is_instrument': False,
    },
    'dragonfly_room': {
        'display': 'VST3: Dragonfly Room Reverb (Michael Willis)',
        'file': 'DragonflyRoomReverb.vst3',
        'uid': '1799451474',
        'class_id': '2046504473616C633272666400000000',
        'is_instrument': False,
    },
    'dragonfly_plate': {
        'display': 'VST3: Dragonfly Plate Reverb (Michael Willis)',
        'file': 'DragonflyPlateReverb.vst3',
        'uid': '1064330909',
        'class_id': '2046504473616C633370666400000000',
        'is_instrument': False,
    },
    'cardinal': {
        'display': 'VST3i: Cardinal (DISTRHO)',
        'file': 'Cardinal.vst3',
        'uid': '1337116505',
        'class_id': '2046504473616C636E64436400000000',
        'is_instrument': True,
    },
    # LSP plugins (common ones)
    'lsp_compressor': {
        'display': 'VST3: Compressor Stereo (LSP VST3)',
        'file': 'lsp_plugins.vst3',
        'uid': '577609830',  # we'll look this up
        'class_id': '',
        'is_instrument': False,
    },
    'lsp_limiter': {
        'display': 'VST3: Limiter Stereo (LSP VST3)',
        'file': 'lsp_plugins.vst3',
        'uid': '1435334124',
        'class_id': '64737020623173202020202072667563',
        'is_instrument': False,
    },
    'lsp_eq_para8': {
        'display': 'VST3: Parametric Equalizer x8 Stereo (LSP VST3)',
        'file': 'lsp_plugins.vst3',
        'uid': '',
        'class_id': '',
        'is_instrument': False,
    },
}


def guid():
    """Generate a REAPER-style GUID string."""
    u = uuid.uuid4()
    return '{' + str(u).upper() + '}'


def note_to_midi(name):
    """Convert note name like 'A3' to MIDI number. A4 = 69."""
    name = name.strip().lower()
    note = name[0]
    sharp_flat = 0
    idx = 1
    if len(name) > 1 and name[1] == '#':
        sharp_flat = 1
        idx = 2
    elif len(name) > 1 and name[1] == 'b':
        sharp_flat = -1
        idx = 2
    octave = int(name[idx:]) if idx < len(name) else 4
    return NOTE_MAP[note] + sharp_flat + (octave + 1) * 12


def parse_key(key_str):
    """Parse key string like 'Am', 'C major', 'F# minor' into (root_midi, scale_intervals)."""
    key_str = key_str.strip()
    
    # Handle formats: "Am", "A minor", "A", "F#m", "F# minor"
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
    
    # Get root note number (in octave 0)
    root_name_lower = root_name.lower()
    root_note = root_name_lower[0]
    root_midi = NOTE_MAP.get(root_note, 0)
    if len(root_name_lower) > 1:
        if root_name_lower[1] == '#':
            root_midi += 1
        elif root_name_lower[1] == 'b':
            root_midi -= 1
    
    intervals = SCALES.get(scale_name, SCALES['minor'])
    return root_midi, intervals, root_name.upper(), scale_name


def get_scale_notes(root_midi_class, intervals, octave_low=2, octave_high=5):
    """Get all MIDI notes in the scale across octave range."""
    notes = []
    for oct in range(octave_low, octave_high + 1):
        for interval in intervals:
            midi_num = root_midi_class + interval + (oct + 1) * 12
            if 0 <= midi_num <= 127:
                notes.append(midi_num)
    return sorted(set(notes))


# ─── MIDI Event Generation ──────────────────────────────────────────

def midi_events_to_rpp(events):
    """Convert list of (tick, status, d1, d2) to RPP MIDI format.
    Events must be sorted by tick. Returns list of RPP lines."""
    lines = []
    lines.append(f'HASDATA 1 {PPQ} QN')
    lines.append('CCINTERP 32')
    lines.append(f'POOLEDEVTS {guid()}')
    
    last_tick = 0
    for tick, status, d1, d2 in sorted(events, key=lambda e: e[0]):
        delta = tick - last_tick
        last_tick = tick
        lines.append(f'e {delta:x} {status:02x} {d1:02x} {d2:02x}')
    
    # End marker: all notes off
    lines.append(f'E 0 b0 7b 00')
    return lines


def generate_drum_pattern(bpm, bars, style='dnb'):
    """Generate drum MIDI events. Returns (events, length_seconds)."""
    ticks_per_bar = PPQ * 4  # 4/4 time
    total_ticks = ticks_per_bar * bars
    length = (bars * 4 * 60.0) / bpm
    
    events = []
    kick = GM_DRUMS['kick']
    snare = GM_DRUMS['snare']
    hat_c = GM_DRUMS['hat_closed']
    hat_o = GM_DRUMS['hat_open']
    crash = GM_DRUMS['crash']
    
    if style == 'dnb':
        # DnB pattern: syncopated kick, snare on 2/4, fast hats
        for bar in range(bars):
            base = bar * ticks_per_bar
            # Kick pattern (syncopated breakbeat)
            events.append((base, 0x99, kick, 110))  # beat 1
            events.append((base + PPQ, 0x89, kick, 0))
            events.append((base + int(PPQ * 2.5), 0x99, kick, 90))  # offbeat
            events.append((base + int(PPQ * 3), 0x89, kick, 0))
            if bar % 2 == 1:  # extra kick in odd bars
                events.append((base + int(PPQ * 3.5), 0x99, kick, 80))
                events.append((base + int(PPQ * 3.75), 0x89, kick, 0))
            
            # Snare on 2 and 4
            events.append((base + PPQ, 0x99, snare, 100))
            events.append((base + int(PPQ * 1.5), 0x89, snare, 0))
            events.append((base + PPQ * 3, 0x99, snare, 105))
            events.append((base + int(PPQ * 3.5), 0x89, snare, 0))
            
            # Hi-hats: 16th notes with velocity variation
            for i in range(16):
                t = base + int(i * PPQ / 4)
                vel = 80 if i % 4 == 0 else (60 if i % 2 == 0 else 45)
                h = hat_o if i % 8 == 6 else hat_c
                events.append((t, 0x99, h, vel))
                events.append((t + int(PPQ / 8), 0x89, h, 0))
            
            # Crash on bar 1
            if bar == 0:
                events.append((base, 0x99, crash, 100))
                events.append((base + PPQ * 2, 0x89, crash, 0))
    
    elif style == 'rock':
        for bar in range(bars):
            base = bar * ticks_per_bar
            # Kick on 1, 3
            events.append((base, 0x99, kick, 110))
            events.append((base + PPQ, 0x89, kick, 0))
            events.append((base + PPQ * 2, 0x99, kick, 100))
            events.append((base + PPQ * 3, 0x89, kick, 0))
            # Snare on 2, 4
            events.append((base + PPQ, 0x99, snare, 105))
            events.append((base + int(PPQ * 1.5), 0x89, snare, 0))
            events.append((base + PPQ * 3, 0x99, snare, 105))
            events.append((base + int(PPQ * 3.5), 0x89, snare, 0))
            # 8th note hats
            for i in range(8):
                t = base + int(i * PPQ / 2)
                vel = 80 if i % 2 == 0 else 55
                events.append((t, 0x99, hat_c, vel))
                events.append((t + int(PPQ / 4), 0x89, hat_c, 0))
    
    elif style == 'hiphop':
        for bar in range(bars):
            base = bar * ticks_per_bar
            # Boom-bap kick
            events.append((base, 0x99, kick, 115))
            events.append((base + int(PPQ * 0.5), 0x89, kick, 0))
            events.append((base + int(PPQ * 1.75), 0x99, kick, 95))
            events.append((base + int(PPQ * 2.25), 0x89, kick, 0))
            # Snare on 2, 4
            events.append((base + PPQ, 0x99, snare, 100))
            events.append((base + int(PPQ * 1.5), 0x89, snare, 0))
            events.append((base + PPQ * 3, 0x99, snare, 100))
            events.append((base + int(PPQ * 3.5), 0x89, snare, 0))
            # Hat pattern: swing feel
            for i in range(16):
                t = base + int(i * PPQ / 4)
                if i % 2 == 1:
                    t += int(PPQ / 12)  # swing
                vel = 70 if i % 4 == 0 else 45
                events.append((t, 0x99, hat_c, vel))
                events.append((t + int(PPQ / 8), 0x89, hat_c, 0))

    return events, length


def generate_bass_pattern(bpm, bars, root_midi_class, intervals, style='walking'):
    """Generate bass MIDI events in the given key."""
    ticks_per_bar = PPQ * 4
    length = (bars * 4 * 60.0) / bpm
    events = []
    
    # Channel 1 (0x90/0x80) for melodic instruments
    NOTE_ON = 0x90
    NOTE_OFF = 0x80
    
    scale = get_scale_notes(root_midi_class, intervals, octave_low=1, octave_high=2)
    root = root_midi_class + 2 * 12  # root in octave 1 (MIDI ~36)
    
    # Find the closest root in our scale
    closest_root = min(scale, key=lambda n: abs(n - root))
    root_idx = scale.index(closest_root)
    
    if style == 'walking':
        import random
        random.seed(42)  # deterministic for reproducibility
        for bar in range(bars):
            base = bar * ticks_per_bar
            # 4 notes per bar, walking bass
            for beat in range(4):
                t = base + beat * PPQ
                # Walk through scale with occasional leaps
                if beat == 0:
                    note = closest_root
                else:
                    idx = (root_idx + random.choice([-1, 0, 1, 2, 3])) % len(scale)
                    note = scale[idx]
                vel = 100 if beat == 0 else 85
                events.append((t, NOTE_ON, note, vel))
                events.append((t + int(PPQ * 0.9), NOTE_OFF, note, 0))
    
    elif style == 'syncopated':
        import random
        random.seed(42)
        for bar in range(bars):
            base = bar * ticks_per_bar
            # Syncopated pattern: root, rest, fifth, offbeat root
            fifth_idx = min(root_idx + 4, len(scale) - 1)
            patterns = [
                [(0, closest_root, 100), (int(PPQ * 2.5), scale[fifth_idx], 90),
                 (int(PPQ * 3.5), closest_root, 85)],
                [(0, closest_root, 110), (int(PPQ * 1.5), scale[fifth_idx], 80),
                 (PPQ * 3, closest_root + 12, 90)],
            ]
            pattern = patterns[bar % len(patterns)]
            for offset, note, vel in pattern:
                t = base + offset
                events.append((t, NOTE_ON, note, vel))
                events.append((t + int(PPQ * 0.8), NOTE_OFF, note, 0))
    
    return events, length


def generate_keys_pattern(bpm, bars, root_midi_class, intervals, style='chords'):
    """Generate keys/pad MIDI events."""
    ticks_per_bar = PPQ * 4
    length = (bars * 4 * 60.0) / bpm
    events = []
    
    # Channel 1 (0x90/0x80) for melodic instruments
    NOTE_ON = 0x90
    NOTE_OFF = 0x80
    
    scale = get_scale_notes(root_midi_class, intervals, octave_low=3, octave_high=5)
    
    # Build triads on scale degrees
    def triad(degree_idx):
        """Build a triad from scale degree."""
        all_notes = []
        for oct in range(3, 5):
            for interval in intervals:
                n = root_midi_class + interval + (oct + 1) * 12
                all_notes.append(n)
        all_notes = sorted(set(all_notes))
        if degree_idx >= len(all_notes):
            degree_idx = 0
        root = all_notes[degree_idx]
        # Find 3rd and 5th in the scale
        notes = [root]
        count = 0
        for n in all_notes:
            if n > root:
                count += 1
                if count == 2:  # 3rd
                    notes.append(n)
                elif count == 4:  # 5th
                    notes.append(n)
                    break
        return notes
    
    if style == 'chords':
        # Simple chord progression: i - VI - III - VII (minor) or I - IV - V - I (major)
        prog_degrees = [0, 5, 2, 6] if root_midi_class in [0, 2, 4, 5, 7, 9, 11] else [0, 5, 2, 6]
        for bar in range(bars):
            base = bar * ticks_per_bar
            chord_notes = triad(prog_degrees[bar % len(prog_degrees)])
            vel = 80
            for note in chord_notes:
                events.append((base, NOTE_ON, note, vel))
                events.append((base + ticks_per_bar - int(PPQ / 4), NOTE_OFF, note, 0))
    
    elif style == 'arpeggiated':
        prog_degrees = [0, 5, 2, 6]
        for bar in range(bars):
            base = bar * ticks_per_bar
            chord_notes = triad(prog_degrees[bar % len(prog_degrees)])
            # Arpeggiate: play each note in sequence
            for i, note in enumerate(chord_notes * 3):  # repeat for more notes
                t = base + int(i * PPQ * 4 / (len(chord_notes) * 3))
                if t >= base + ticks_per_bar:
                    break
                vel = 75 - (i * 3)
                if vel < 40:
                    vel = 40
                events.append((t, NOTE_ON, note, vel))
                events.append((t + int(PPQ * 0.7), NOTE_OFF, note, 0))
    
    return events, length


# ─── RPP Generation ─────────────────────────────────────────────────

def build_rpp(config):
    """Build a complete RPP project string."""
    bpm = config['bpm']
    key_str = config['key']
    bars = config['bars']
    parts = config['parts']
    output_dir = config.get('output_dir', os.path.expanduser('~/hermes_ensemble'))
    
    root_class, intervals, root_name, scale_name = parse_key(key_str)
    
    lines = []
    lines.append(f'<REAPER_PROJECT 0.1 "7.0" {int(uuid.uuid4().time_low)}')
    lines.append(f'  RIPPLE 0')
    lines.append(f'  GROUPOVERRIDE 0 0 0')
    lines.append(f'  AUTOXFADE 1')
    lines.append(f'  SAMPLERATE 44100 0 0')
    lines.append(f'  TEMPO {bpm} 4 4')
    lines.append(f'  PLAYRATE 1 0 0.25 4')
    lines.append(f'  MASTERTRACKVIEW 1 0.6667 0.5 0.5 0 0 0 0 0 0 0 0 0')
    lines.append(f'  MASTERTRACKHEIGHT 0 0')
    lines.append(f'  MASTERMUTESOLO 0')
    lines.append(f'  MASTERAUTOMODE 0')
    lines.append(f'  MASTER_VOLUME 1 0 -1 -1 1')
    lines.append(f'  MASTER_NCH 2 2')
    # MASTER_SEND removed — not valid at project root level
    
    # Add each requested part as a track
    track_configs = []
    
    if 'drums' in parts:
        drum_events, drum_length = generate_drum_pattern(bpm, bars, style='dnb')
        track_configs.append({
            'name': 'DRUMS - AI Drummer',
            'color': '16576',  # red-ish
            'events': drum_events,
            'length': drum_length,
            'channel': 9,  # GM drum channel
            'volume': 0.85,
            'pan': 0.0,
            # DrumGizmo is LV2, load via ReaScript after
            'fx_comment': 'Load DrumGizmo + CrocellKit manually or via Lua script',
        })
    
    if 'bass' in parts:
        bass_events, bass_length = generate_bass_pattern(
            bpm, bars, root_class, intervals, style='syncopated')
        track_configs.append({
            'name': 'BASS - AI Bassist',
            'color': '21760',  # green
            'events': bass_events,
            'length': bass_length,
            'channel': 0,
            'volume': 0.80,
            'pan': 0.0,
            'vst': 'surge_xt',
        })
    
    if 'keys' in parts:
        keys_events, keys_length = generate_keys_pattern(
            bpm, bars, root_class, intervals, style='chords')
        track_configs.append({
            'name': 'KEYS - AI Keys Player',
            'color': '26112',  # blue
            'events': keys_events,
            'length': keys_length,
            'channel': 0,
            'volume': 0.65,
            'pan': -0.15,
            'vst': 'surge_xt',
        })
    
    if 'lead' in parts:
        # Lead uses arpeggiated pattern
        lead_events, lead_length = generate_keys_pattern(
            bpm, bars, root_class, intervals, style='arpeggiated')
        track_configs.append({
            'name': 'LEAD - AI Lead Synth',
            'color': '29440',  # purple-ish
            'events': lead_events,
            'length': lead_length,
            'channel': 0,
            'volume': 0.70,
            'pan': 0.2,
            'vst': 'surge_xt',
        })
    
    # Always add an empty human track
    track_configs.append({
        'name': f'HUMAN - Your Track ({root_name} {scale_name})',
        'color': '33024',  # gold
        'events': None,
        'length': 0,
        'channel': 0,
        'volume': 1.0,
        'pan': 0.0,
        'rec_armed': True,
    })
    
    # Build tracks
    for tc in track_configs:
        lines.append(f'  <TRACK {guid()}')
        lines.append(f'    NAME "{tc["name"]}"')
        lines.append(f'    PEAKCOL {tc.get("color", "16576")}')
        lines.append(f'    BEAT -1')
        lines.append(f'    AUTOMODE 0')
        lines.append(f'    VOLPAN {tc["volume"]} {tc["pan"]} -1 -1 1')
        lines.append(f'    MUTESOLO 0 0 0')
        lines.append(f'    IPHASE 0')
        lines.append(f'    PLAYOFFS 0 1')
        lines.append(f'    ISBUS 0 0')
        lines.append(f'    BUSCOMP 0 0 0 0 0')
        lines.append(f'    SHOWINMIX 1 0.6667 0.5 1 0.5 0 0 0')
        
        if tc.get('rec_armed'):
            lines.append(f'    REC 1 0 1 0 0 0 0 0')  # armed for recording
        else:
            lines.append(f'    REC 0 0 1 0 0 0 0 0')
        
        lines.append(f'    TRACKHEIGHT 0 0 0 0 0 0')
        lines.append(f'    INQ 0 0 0 0.5 100 0 0 100')
        lines.append(f'    NCHAN 2')
        lines.append(f'    FX 1')
        lines.append(f'    TRACKID {guid()}')
        lines.append(f'    PERF 0')
        lines.append(f'    MAINSEND 1 0')
        
        # Add MIDI item if we have events
        if tc.get('events'):
            midi_lines = midi_events_to_rpp(tc['events'])
            lines.append(f'    <ITEM')
            lines.append(f'      POSITION 0')
            lines.append(f'      SNAPOFFS 0')
            lines.append(f'      LENGTH {tc["length"]:.6f}')
            lines.append(f'      LOOP 1')
            lines.append(f'      ALLTAKES 0')
            lines.append(f'      FADEIN 1 0 0 1 0 0 0')
            lines.append(f'      FADEOUT 1 0 0 1 0 0 0')
            lines.append(f'      MUTE 0 0')
            lines.append(f'      SEL 0')
            lines.append(f'      IGUID {guid()}')
            lines.append(f'      IID 1')
            lines.append(f'      NAME "{tc["name"]} - {root_name} {scale_name}"')
            lines.append(f'      VOLPAN 1 0 1 -1')
            lines.append(f'      SOFFS 0')
            lines.append(f'      PLAYRATE 1 1 0 -1 0 0.0025')
            lines.append(f'      CHANMODE 0')
            lines.append(f'      GUID {guid()}')
            lines.append(f'      <SOURCE MIDI')
            for ml in midi_lines:
                lines.append(f'        {ml}')
            lines.append(f'      >')
            lines.append(f'    >')
        
        lines.append(f'  >')
    
    lines.append('>')
    return '\n'.join(lines)


def generate_setup_lua(config):
    """Generate a Lua script that loads the correct VSTs on each track."""
    parts = config['parts']
    lua = []
    lua.append('-- HERMES ENSEMBLE: Auto-Setup Lua Script')
    lua.append(f'-- Key: {config["key"]}, BPM: {config["bpm"]}, Bars: {config["bars"]}')
    lua.append('')
    lua.append('reaper.Undo_BeginBlock()')
    lua.append('')
    
    track_idx = 0
    
    if 'drums' in parts:
        lua.append(f'-- Track {track_idx}: DRUMS')
        lua.append(f'local drums = reaper.GetTrack(0, {track_idx})')
        lua.append(f'if drums then')
        lua.append(f'  -- Use Surge XT for drums (channel 10 GM mapping)')
        lua.append(f'  local fx = reaper.TrackFX_AddByName(drums, "VST3i: Surge XT", false, -1)')
        lua.append(f'  if fx >= 0 then')
        lua.append(f'    reaper.TrackFX_SetPreset(drums, fx, "Percussion/808 Hats")')
        lua.append(f'  end')
        lua.append(f'end')
        lua.append('')
        track_idx += 1
    
    if 'bass' in parts:
        lua.append(f'-- Track {track_idx}: BASS')
        lua.append(f'local bass = reaper.GetTrack(0, {track_idx})')
        lua.append(f'if bass then')
        lua.append(f'  local fx = reaper.TrackFX_AddByName(bass, "VST3i: Surge XT", false, -1)')
        lua.append(f'  if fx >= 0 then')
        lua.append(f'    -- Set to a bass preset')
        lua.append(f'    reaper.TrackFX_SetPreset(bass, fx, "Bass/Analog Bass")')
        lua.append(f'  end')
        lua.append(f'end')
        lua.append('')
        track_idx += 1
    
    if 'keys' in parts:
        lua.append(f'-- Track {track_idx}: KEYS')
        lua.append(f'local keys = reaper.GetTrack(0, {track_idx})')
        lua.append(f'if keys then')
        lua.append(f'  local fx = reaper.TrackFX_AddByName(keys, "VST3i: Surge XT", false, -1)')
        lua.append(f'  if fx >= 0 then')
        lua.append(f'    -- Set to a pad/keys preset')
        lua.append(f'    reaper.TrackFX_SetPreset(keys, fx, "Keys/EP Bright")')
        lua.append(f'  end')
        lua.append(f'  -- Add reverb')
        lua.append(f'  reaper.TrackFX_AddByName(keys, "VST3: Dragonfly Hall Reverb", false, -1)')
        lua.append(f'end')
        lua.append('')
        track_idx += 1
    
    if 'lead' in parts:
        lua.append(f'-- Track {track_idx}: LEAD')
        lua.append(f'local lead = reaper.GetTrack(0, {track_idx})')
        lua.append(f'if lead then')
        lua.append(f'  local fx = reaper.TrackFX_AddByName(lead, "VST3i: Surge XT", false, -1)')
        lua.append(f'  if fx >= 0 then')
        lua.append(f'    -- Set to a lead preset')
        lua.append(f'    reaper.TrackFX_SetPreset(lead, fx, "Leads/Digital Saw Lead")')
        lua.append(f'  end')
        lua.append(f'  reaper.TrackFX_AddByName(lead, "VST3: Dragonfly Room Reverb", false, -1)')
        lua.append(f'end')
        lua.append('')
        track_idx += 1
    
    lua.append('reaper.Undo_EndBlock("Hermes Ensemble: Load FX", -1)')
    lua.append('reaper.UpdateArrange()')
    
    return '\n'.join(lua)


def main():
    parser = argparse.ArgumentParser(description='Hermes Ensemble Engine')
    parser.add_argument('--key', default='Am', help='Musical key (e.g., Am, C, F# minor)')
    parser.add_argument('--bpm', type=int, default=130, help='Tempo in BPM')
    parser.add_argument('--bars', type=int, default=8, help='Number of bars')
    parser.add_argument('--parts', default='drums,bass,keys',
                        help='Comma-separated parts: drums,bass,keys,lead')
    parser.add_argument('--style', default='dnb',
                        help='Drum style: dnb, rock, hiphop')
    parser.add_argument('--output', default=None, help='Output RPP filename')
    
    args = parser.parse_args()
    
    config = {
        'key': args.key,
        'bpm': args.bpm,
        'bars': args.bars,
        'parts': [p.strip() for p in args.parts.split(',')],
        'style': args.style,
    }
    
    root_class, intervals, root_name, scale_name = parse_key(args.key)
    
    # Generate RPP
    rpp_content = build_rpp(config)
    
    output_dir = os.path.expanduser('~/hermes_ensemble')
    os.makedirs(output_dir, exist_ok=True)
    
    if args.output:
        rpp_path = args.output
    else:
        rpp_path = os.path.join(output_dir, 
            f'session_{root_name}_{scale_name}_{args.bpm}bpm.rpp')
    
    with open(rpp_path, 'w') as f:
        f.write(rpp_content)
    
    # Generate Lua setup script
    lua_content = generate_setup_lua(config)
    lua_path = os.path.join(output_dir, 'setup_fx.lua')
    with open(lua_path, 'w') as f:
        f.write(lua_content)
    
    print(f'══════════════════════════════════════════════════════')
    print(f'  HERMES ENSEMBLE — Session Generated')
    print(f'══════════════════════════════════════════════════════')
    print(f'')
    print(f'  Key:   {root_name} {scale_name}')
    print(f'  BPM:   {args.bpm}')
    print(f'  Bars:  {args.bars}')
    print(f'  Parts: {", ".join(config["parts"])}')
    print(f'')
    print(f'  Project: {rpp_path}')
    print(f'  FX Setup: {lua_path}')
    print(f'')
    print(f'  To open in REAPER:')
    print(f'    /opt/REAPER/reaper "{rpp_path}"')
    print(f'')
    print(f'  Then run the Lua script in REAPER:')
    print(f'    Actions → Show action list → Load: {lua_path}')
    print(f'══════════════════════════════════════════════════════')


if __name__ == '__main__':
    main()
