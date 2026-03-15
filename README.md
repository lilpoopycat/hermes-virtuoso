# 🎹 Hermes Virtuoso

**AI Rhythm Section Generator** — An open-source platform that generates professional-quality drum and keyboard backing tracks for solo musicians.

Built by [Nous Research](https://nousresearch.com) with ❤️

---

## What is Hermes Virtuoso?

Hermes Virtuoso is an AI rhythm section that creates authentic-sounding drum and keyboard tracks across 8 genres. It's designed for the solo musician who needs to assemble a band behind them — you bring the melody, vocals, or lead instrument, and Virtuoso provides the groove.

**Key Features:**
- 🥁 Authentic drum patterns with ghost notes, fills, and humanized timing
- 🎹 Keyboard voicings (Rhodes, Piano, Organ, Clavinet, Electric Piano)
- 🎵 8 genres: Soul/R&B, Pop/Rock, Blues, Funk, Jazz, Gospel, Reggae, Country
- 🎚️ Complexity control (0-100) with genre-aware presets
- 🔄 Straight or Shuffle feel
- 🎼 Custom chord progressions and song structure
- 🖥️ Web-based GUI (Flask)
- 📊 Separate stem outputs (drums, keys, master mix)

## Quick Start

### Prerequisites

- Python 3.10+
- FluidSynth (for keyboard rendering)
- ffmpeg (for audio processing)

### Installation

```bash
# Clone the repo
git clone https://github.com/0xnoahsark/hermes-virtuoso.git
cd hermes-virtuoso

# Create a virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install flask numpy scipy midiutil pedalboard pillow

# Install FluidSynth (Ubuntu/Debian)
sudo apt-get install fluidsynth

# Install FluidSynth (macOS)
brew install fluidsynth
```

### Launch the Web UI

```bash
python virtuoso/app.py
```

Open http://localhost:5000 in your browser.

### Generate from CLI

```python
from rhythm_section_engine import generate_full_track

config = {
    "genre": "soul_rnb",
    "bpm": 88,
    "key": "Dm",
    "shuffle": False,
    "complexity": 55,
    "time_sig": "4/4",
    "keys_sound": "rhodes",
    "chords": "Dm - Gm - Bb - A7",
    "structure": [
        {"section": "intro", "bars": 4},
        {"section": "verse", "bars": 8},
        {"section": "chorus", "bars": 8},
        {"section": "outro", "bars": 4},
    ]
}

generate_full_track(config, "./output")
# Creates: drums.wav, keys.wav, master_mix.wav
```

## How It Works

### The Three Pillars of Organic Sound

Hermes Virtuoso is built on research distilled from hundreds of musician forum posts, interviews with producers, and academic work on musical humanization:

1. **Dynamics (70%)** — Velocity patterns, accent maps, ghost notes. Not random — patterned humanization based on genre-specific conventions.
2. **Timing (20%)** — Per-instrument timing personalities. Kicks slightly ahead, snares slightly behind, hi-hats with micro-variation. Fills rush into transitions.
3. **Timbre (10%)** — Instrument selection and voicing choices that complement the genre.

### Complexity Control

The Complexity knob (0-100) controls both instruments simultaneously with different parameters:

| Drums | Keys |
|-------|------|
| Ghost note probability | Chord density (2-6 hits/bar) |
| Fill presence + elaborateness | Ghost chord probability |
| Kick syncopation | Extended voicings (9ths at >50) |
| Open hat frequency | Pattern variation per bar |
| 16th vs 8th hi-hats | Alternating comp patterns at >80 |
| Jazz bomb accents (high values) | Vamp behavior at >80 |

Genre presets auto-set complexity: Country=25, Reggae=30, Pop=35, Blues=45, Soul=55, Gospel=60, Funk=65, Jazz=75

### Feel Toggle

- **Straight** — Grid-locked subdivisions
- **Shuffle** — Triplet feel (offbeats at 66.7% position)

This replaced a continuous Swing slider — binary feel modes produce more authentic results than in-between values.

## Project Structure

```
hermes-virtuoso/
├── virtuoso/
│   ├── app.py                    # Flask web server
│   ├── templates/
│   │   └── index.html            # Web UI
│   └── static/
│       ├── css/style.css         # DAW-style dark theme
│       └── js/app.js             # Frontend logic
├── rhythm_section_engine.py      # Core generation engine
├── ensemble_engine_v2.py         # Ensemble orchestration
├── render_engine.py              # Audio rendering pipeline
├── presets.py                    # Instrument preset management
├── sample_drums.py               # Drum sample engine
├── sample_synth.py               # Synthesizer engine
├── virtuoso_ascii_video.py       # ASCII music video generator (bonus)
├── docs/
│   ├── MUSIC_PRODUCTION_BIBLE.md # Genre-specific production guide
│   ├── ORGANIC_SOUND_BIBLE.md    # Humanization research & techniques
│   └── RHYTHM_SECTION_BLUEPRINT.md # Drums + Keys design spec
└── README.md
```

## ASCII Music Video Generator

As a bonus, the repo includes an audio-reactive ASCII art video generator:

```bash
python virtuoso_ascii_video.py --audio your_track.mp3 --output video.mp4
```

Options:
- `--quality draft|preview|production` (960x540 to 1920x1080)
- `--test-frame 10.0` (render a single frame at timestamp for preview)

Creates a 7-scene music video with:
- Audio analysis (FFT, beat detection, spectral features)
- Per-scene visual effects (rings, spirals, matrix rain, particles, reaction-diffusion)
- Shader post-processing (bloom, CRT, chromatic aberration, film grain)
- Full 1080p output synced to your music

## Documentation

The `docs/` directory contains the research and design documents that informed the platform:

- **MUSIC_PRODUCTION_BIBLE.md** — Genre DNA for each style (drum patterns, key voicing, tempo ranges)
- **ORGANIC_SOUND_BIBLE.md** — What makes MIDI sound human (from musician forums, not textbooks)
- **RHYTHM_SECTION_BLUEPRINT.md** — Technical spec for the drums + keys AI rhythm section

## Contributing

Contributions welcome! Areas where help is needed:

- 🎸 Bass line generation engine
- 🎤 Additional genres (Latin, Hip-Hop, Afrobeat)
- 🎚️ Real-time audio preview in the web UI
- 📱 Mobile-responsive UI improvements
- 🔊 SoundFont/sample library expansion

## License

MIT License — See [LICENSE](LICENSE) for details.

---

*"The goal isn't to replace musicians — it's to give every solo artist a band."*
