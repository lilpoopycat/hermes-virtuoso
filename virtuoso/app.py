#!/usr/bin/env python3
"""
HERMES VIRTUOSO — Flask Backend
Serves the GUI and handles song generation requests.
"""

import os
import sys
import uuid
import json
import time
import threading
from flask import Flask, render_template, request, jsonify, send_from_directory

# Add parent dir for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

app = Flask(__name__,
    template_folder='templates',
    static_folder='static')

SESSIONS_DIR = os.path.expanduser('~/hermes_ensemble/sessions')

# Track generation jobs
jobs = {}

# ─── ROUTES ──────────────────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/generate', methods=['POST'])
def generate():
    """Start a song generation job."""
    config = request.json
    job_id = str(uuid.uuid4())[:8]
    jobs[job_id] = {'status': 'generating', 'progress': 0, 'config': config}

    # Run generation in background thread
    t = threading.Thread(target=_run_generation, args=(job_id, config))
    t.daemon = True
    t.start()

    return jsonify({'job_id': job_id})

@app.route('/api/status/<job_id>')
def status(job_id):
    """Check generation status."""
    job = jobs.get(job_id)
    if not job:
        return jsonify({'error': 'Job not found'}), 404
    return jsonify(job)

@app.route('/api/audio/<job_id>/<stem>')
def audio(job_id, stem):
    """Serve generated audio files."""
    session_dir = os.path.join(SESSIONS_DIR, f'virtuoso_{job_id}')
    filename = f'{stem}.wav'
    if not os.path.exists(os.path.join(session_dir, filename)):
        return jsonify({'error': 'File not found'}), 404
    return send_from_directory(session_dir, filename)

@app.route('/api/presets')
def presets():
    """Return genre presets with smart defaults."""
    return jsonify(GENRE_PRESETS)

# ─── GENRE PRESETS ───────────────────────────────────────────────────

GENRE_PRESETS = {
    "soul_rnb": {
        "label": "Soul / R&B",
        "bpm": 88, "key": "Dm", "shuffle": False, "complexity": 55,
        "time_sig": "4/4",
        "keys_sound": "rhodes",
        "structure": [
            {"section": "intro", "bars": 4},
            {"section": "verse", "bars": 8},
            {"section": "chorus", "bars": 8},
            {"section": "outro", "bars": 4},
        ],
        "chords": "Dm - Gm - Bb - A7",
        "description": "Warm groove with ghost notes and laid-back feel"
    },
    "pop_rock": {
        "label": "Pop / Rock",
        "bpm": 120, "key": "C", "shuffle": False, "complexity": 35,
        "time_sig": "4/4",
        "keys_sound": "acoustic_piano",
        "structure": [
            {"section": "intro", "bars": 4},
            {"section": "verse", "bars": 8},
            {"section": "chorus", "bars": 8},
            {"section": "verse", "bars": 8},
            {"section": "chorus", "bars": 8},
            {"section": "outro", "bars": 4},
        ],
        "chords": "C - Am - F - G",
        "description": "Clean, punchy backing for vocals or guitar"
    },
    "blues": {
        "label": "Blues",
        "bpm": 78, "key": "Am", "shuffle": True, "complexity": 45,
        "time_sig": "4/4",
        "keys_sound": "acoustic_piano",
        "structure": [
            {"section": "intro", "bars": 4},
            {"section": "verse", "bars": 12},
            {"section": "verse", "bars": 12},
            {"section": "outro", "bars": 4},
        ],
        "chords": "Am - Dm - Am - Em",
        "description": "12-bar shuffle with room to breathe"
    },
    "funk": {
        "label": "Funk",
        "bpm": 105, "key": "Em", "shuffle": False, "complexity": 65,
        "time_sig": "4/4",
        "keys_sound": "clavinet",
        "structure": [
            {"section": "intro", "bars": 4},
            {"section": "verse", "bars": 8},
            {"section": "chorus", "bars": 8},
            {"section": "verse", "bars": 8},
            {"section": "chorus", "bars": 8},
            {"section": "outro", "bars": 4},
        ],
        "chords": "Em7 - Am7 - Em7 - B7",
        "description": "Tight pocket groove, keys chop on the one"
    },
    "jazz": {
        "label": "Jazz",
        "bpm": 140, "key": "Dm", "shuffle": True, "complexity": 75,
        "time_sig": "4/4",
        "keys_sound": "acoustic_piano",
        "structure": [
            {"section": "intro", "bars": 4},
            {"section": "verse", "bars": 16},
            {"section": "verse", "bars": 16},
            {"section": "outro", "bars": 4},
        ],
        "chords": "Dm7 - Gm7 - Cmaj7 - A7",
        "description": "Swing feel with space for soloing"
    },
    "gospel": {
        "label": "Gospel",
        "bpm": 95, "key": "F", "shuffle": False, "complexity": 60,
        "time_sig": "4/4",
        "keys_sound": "organ",
        "structure": [
            {"section": "intro", "bars": 4},
            {"section": "verse", "bars": 8},
            {"section": "chorus", "bars": 8},
            {"section": "verse", "bars": 8},
            {"section": "chorus", "bars": 8},
            {"section": "outro", "bars": 4},
        ],
        "chords": "F - Dm - Bb - C",
        "description": "Full energy worship rhythm section"
    },
    "reggae": {
        "label": "Reggae",
        "bpm": 80, "key": "Am", "shuffle": False, "complexity": 30,
        "time_sig": "4/4",
        "keys_sound": "organ",
        "structure": [
            {"section": "intro", "bars": 4},
            {"section": "verse", "bars": 8},
            {"section": "chorus", "bars": 8},
            {"section": "verse", "bars": 8},
            {"section": "chorus", "bars": 8},
            {"section": "outro", "bars": 4},
        ],
        "chords": "Am - Dm - F - Em",
        "description": "Offbeat keys with one-drop drums"
    },
    "country": {
        "label": "Country",
        "bpm": 115, "key": "G", "shuffle": False, "complexity": 25,
        "time_sig": "4/4",
        "keys_sound": "acoustic_piano",
        "structure": [
            {"section": "intro", "bars": 4},
            {"section": "verse", "bars": 8},
            {"section": "chorus", "bars": 8},
            {"section": "verse", "bars": 8},
            {"section": "chorus", "bars": 8},
            {"section": "outro", "bars": 4},
        ],
        "chords": "G - C - D - G",
        "description": "Solid foundation for vocals and acoustic guitar"
    }
}

# ─── GENERATION ENGINE ───────────────────────────────────────────────

def _run_generation(job_id, config):
    """Run the actual song generation."""
    try:
        jobs[job_id]['status'] = 'generating'
        jobs[job_id]['progress'] = 10

        # Import our engines
        from rhythm_section_engine import generate_full_track

        session_dir = os.path.join(SESSIONS_DIR, f'virtuoso_{job_id}')
        os.makedirs(session_dir, exist_ok=True)

        jobs[job_id]['progress'] = 20

        generate_full_track(config, session_dir, progress_cb=lambda p: _update_progress(job_id, p))

        jobs[job_id]['status'] = 'complete'
        jobs[job_id]['progress'] = 100
        jobs[job_id]['session_dir'] = session_dir

    except Exception as e:
        import traceback
        jobs[job_id]['status'] = 'error'
        jobs[job_id]['error'] = str(e)
        traceback.print_exc()


def _update_progress(job_id, progress):
    if job_id in jobs:
        jobs[job_id]['progress'] = min(95, 20 + int(progress * 0.75))


if __name__ == '__main__':
    print("\n  ╔═══════════════════════════════════════╗")
    print("  ║   HERMES VIRTUOSO — Rhythm Section    ║")
    print("  ║   http://localhost:5000                ║")
    print("  ╚═══════════════════════════════════════╝\n")
    app.run(host='0.0.0.0', port=5000, debug=False)
