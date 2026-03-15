"""
HERMES ENSEMBLE — Preset Library
Curated Surge XT preset mappings for each instrument role and style.

Drums use separate Surge XT instances per piece (kick, snare, hat, etc.)
since each .fxp is a single monophonic sound.
"""

SURGE_PATCHES = '/usr/share/surge-xt/patches_factory'
SURGE_3RD = '/usr/share/surge-xt/patches_3rdparty'

# ─── Drum Kits ───────────────────────────────────────────────────────
# Each kit maps piece names to .fxp preset paths.
# All drum notes trigger on C4 (MIDI 60) since each instance = one sound.

# Optimal MIDI pitch per drum piece (synth drum patches are pitch-sensitive)
DRUM_PITCHES = {
    'kick': 36,          # C2 — low, punchy
    'snare': 60,         # C4 — mid body
    'hat_closed': 72,    # C5 — bright, tight
    'hat_open': 72,      # C5
    'crash': 72,         # C5 — shimmer
    'ride': 72,          # C5
    'clap': 60,          # C4
    'tom_high': 60,      # C4
    'tom_mid': 54,       # F#3
    'tom_low': 48,       # C3
    'tom_floor': 42,     # F#2
}

DRUM_KITS = {
    'dnb': {
        'name': 'DnB Electronic',
        'kick':       f'{SURGE_3RD}/Cybersoda/Drums/Acoustic Kick.fxp',
        'snare':      f'{SURGE_3RD}/Cybersoda/Drums/Acoustic Snare.fxp',
        'hat_closed': f'{SURGE_3RD}/Cybersoda/Drums/Acoustic HiHat.fxp',
        'hat_open':   f'{SURGE_3RD}/Cybersoda/Drums/Nice Hat.fxp',
        'crash':      f'{SURGE_3RD}/Cybersoda/Drums/Acoustic Crash.fxp',
        'ride':       f'{SURGE_3RD}/Malfunction/Drums/Ride.fxp',
    },
    'rock': {
        'name': 'Rock Acoustic-ish',
        'kick':       f'{SURGE_3RD}/Cybersoda/Drums/Acoustic Kick.fxp',
        'snare':      f'{SURGE_3RD}/Cybersoda/Drums/Acoustic Snare.fxp',
        'hat_closed': f'{SURGE_3RD}/Cybersoda/Drums/Acoustic HiHat.fxp',
        'hat_open':   f'{SURGE_3RD}/Cybersoda/Drums/Nice Hat.fxp',
        'crash':      f'{SURGE_3RD}/Cybersoda/Drums/Acoustic Crash.fxp',
        'tom_high':   f'{SURGE_3RD}/Cybersoda/Drums/Acoustic Tom.fxp',
    },
    'hiphop': {
        'name': 'Hip-Hop / Boom Bap',
        'kick':       f'{SURGE_3RD}/Cybersoda/Drums/Boomy Kick.fxp',
        'snare':      f'{SURGE_3RD}/Cybersoda/Drums/Old Snare.fxp',
        'hat_closed': f'{SURGE_3RD}/Cybersoda/Drums/Short Hat.fxp',
        'hat_open':   f'{SURGE_3RD}/Cybersoda/Drums/Old Hat.fxp',
        'clap':       f'{SURGE_3RD}/Giana Brotherz/Drums/Clap.fxp',
        'crash':      f'{SURGE_3RD}/Cybersoda/Drums/Acoustic Crash.fxp',
    },
    'halftime': {
        'name': 'Halftime / Heavy',
        'kick':       f'{SURGE_3RD}/Cybersoda/Drums/Destroyed Kick.fxp',
        'snare':      f'{SURGE_3RD}/Cybersoda/Drums/Dubstep Snare.fxp',
        'hat_closed': f'{SURGE_3RD}/Cybersoda/Drums/Short Hat.fxp',
        'hat_open':   f'{SURGE_3RD}/Cybersoda/Drums/Old Hat.fxp',
        'crash':      f'{SURGE_3RD}/Cybersoda/Drums/Acoustic Crash.fxp',
    },
    'electronic': {
        'name': 'Electronic / Techno',
        'kick':       f'{SURGE_PATCHES}/Percussion/Kick 909ish.fxp',
        'snare':      f'{SURGE_3RD}/Cybersoda/Drums/Short Snare.fxp',
        'hat_closed': f'{SURGE_3RD}/Cybersoda/Drums/Short Hat.fxp',
        'hat_open':   f'{SURGE_3RD}/Cybersoda/Drums/Nice Hat.fxp',
        'clap':       f'{SURGE_3RD}/Giana Brotherz/Drums/Clap.fxp',
        'crash':      f'{SURGE_3RD}/Cybersoda/Drums/Acoustic Crash.fxp',
    },
    'lofi': {
        'name': 'Lo-Fi / Chill',
        'kick':       f'{SURGE_3RD}/Cybersoda/Drums/Vinyl Kick.fxp',
        'snare':      f'{SURGE_3RD}/Cybersoda/Drums/Organic Snare.fxp',
        'hat_closed': f'{SURGE_3RD}/Cybersoda/Drums/Cheap Hat.fxp',
        'hat_open':   f'{SURGE_3RD}/Cybersoda/Drums/Old Hat.fxp',
        'crash':      f'{SURGE_3RD}/Cybersoda/Drums/Acoustic Crash.fxp',
    },
}

# ─── Bass Presets ────────────────────────────────────────────────────

BASS_PRESETS = {
    'dnb':        f'{SURGE_PATCHES}/Basses/Deep End.fxp',
    'rock':       f'{SURGE_PATCHES}/Basses/Fingered.fxp',
    'hiphop':     f'{SURGE_3RD}/A.Liv/Basses/808er Than 808.fxp',
    'halftime':   f'{SURGE_PATCHES}/Basses/Sub 1.fxp',
    'electronic': f'{SURGE_PATCHES}/Basses/Square Bass.fxp',
    'lofi':       f'{SURGE_PATCHES}/Basses/Mellow.fxp',
    'default':    f'{SURGE_PATCHES}/Basses/Deep End.fxp',
}

# ─── Keys / Pad Presets ─────────────────────────────────────────────

KEYS_PRESETS = {
    'dnb':        f'{SURGE_PATCHES}/Pads/Ghost Pad.fxp',
    'rock':       f'{SURGE_PATCHES}/Keys/Organ 1.fxp',
    'hiphop':     f'{SURGE_PATCHES}/Keys/DX EP.fxp',
    'halftime':   f'{SURGE_PATCHES}/Pads/MKS-70 Warm Pad.fxp',
    'electronic': f'{SURGE_PATCHES}/Pads/FM Pad.fxp',
    'lofi':       f'{SURGE_PATCHES}/Keys/Soft Suitcase.fxp',
    'default':    f'{SURGE_PATCHES}/Keys/DX EP.fxp',
}

# ─── Lead Presets ────────────────────────────────────────────────────

LEAD_PRESETS = {
    'dnb':        f'{SURGE_PATCHES}/Leads/Classic Lead 1.fxp',
    'rock':       f'{SURGE_PATCHES}/Leads/Butter.fxp',
    'hiphop':     f'{SURGE_PATCHES}/Leads/Cell.fxp',
    'halftime':   f'{SURGE_PATCHES}/Leads/Caveman.fxp',
    'electronic': f'{SURGE_PATCHES}/Leads/Acidofil.fxp',
    'lofi':       f'{SURGE_PATCHES}/Leads/Classical.fxp',
    'default':    f'{SURGE_PATCHES}/Leads/Classic Lead 1.fxp',
}


def get_drum_kit(style):
    """Get drum kit for a style, falling back to 'electronic' default."""
    return DRUM_KITS.get(style, DRUM_KITS['electronic'])


def get_bass_preset(style):
    return BASS_PRESETS.get(style, BASS_PRESETS['default'])


def get_keys_preset(style):
    return KEYS_PRESETS.get(style, KEYS_PRESETS['default'])


def get_lead_preset(style):
    return LEAD_PRESETS.get(style, LEAD_PRESETS['default'])


def list_available():
    """Print all available presets and kits."""
    print('DRUM KITS:')
    for k, v in DRUM_KITS.items():
        pieces = [p for p in v.keys() if p != 'name']
        print(f'  {k:12s} — {v["name"]} ({", ".join(pieces)})')

    print('\nBASS PRESETS:')
    for k, v in BASS_PRESETS.items():
        name = v.split('/')[-1].replace('.fxp', '')
        print(f'  {k:12s} — {name}')

    print('\nKEYS PRESETS:')
    for k, v in KEYS_PRESETS.items():
        name = v.split('/')[-1].replace('.fxp', '')
        print(f'  {k:12s} — {name}')

    print('\nLEAD PRESETS:')
    for k, v in LEAD_PRESETS.items():
        name = v.split('/')[-1].replace('.fxp', '')
        print(f'  {k:12s} — {name}')


if __name__ == '__main__':
    list_available()
