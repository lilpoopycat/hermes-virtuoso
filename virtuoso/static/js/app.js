// HERMES VIRTUOSO — Frontend Logic

let presets = {};
let currentGenre = '';
let generating = false;

// ─── INIT ───────────────────────────────────────────────────────────

document.addEventListener('DOMContentLoaded', async () => {
  const res = await fetch('/api/presets');
  presets = await res.json();
  selectGenre('soul_rnb');
});

// ─── GENRE SELECTION ────────────────────────────────────────────────

function selectGenre(genre) {
  currentGenre = genre;
  const p = presets[genre];
  if (!p) return;

  // Update active button
  document.querySelectorAll('.genre-btn').forEach(b => {
    b.classList.toggle('active', b.dataset.genre === genre);
  });

  // Fill form fields
  document.getElementById('bpm').value = p.bpm;
  document.getElementById('bpmVal').textContent = p.bpm;
  document.getElementById('key').value = p.key;
  document.getElementById('shuffle').value = p.shuffle ? 'true' : 'false';
  document.getElementById('complexity').value = p.complexity;
  document.getElementById('complexityVal').textContent = p.complexity;
  updateComplexityDesc(p.complexity);
  document.getElementById('timeSig').value = p.time_sig;
  document.getElementById('keysSound').value = p.keys_sound;
  document.getElementById('chords').value = p.chords;

  // Genre description
  const desc = document.getElementById('genreDesc');
  desc.textContent = p.description;
  desc.classList.add('active');

  // Build structure
  buildStructure(p.structure);
}

// ─── STRUCTURE BUILDER ──────────────────────────────────────────────

function buildStructure(sections) {
  const container = document.getElementById('structureContainer');
  container.innerHTML = '';
  sections.forEach((s, i) => addStructureRow(s.section, s.bars, i));
}

function addStructureRow(section = 'verse', bars = 8, index = null) {
  const container = document.getElementById('structureContainer');
  const row = document.createElement('div');
  row.className = `structure-row section-${section}`;
  row.innerHTML = `
    <span class="section-label">${(index !== null ? index + 1 : container.children.length + 1)}.</span>
    <select onchange="updateSectionColor(this)">
      <option value="intro" ${section==='intro'?'selected':''}>Intro</option>
      <option value="verse" ${section==='verse'?'selected':''}>Verse</option>
      <option value="chorus" ${section==='chorus'?'selected':''}>Chorus</option>
      <option value="bridge" ${section==='bridge'?'selected':''}>Bridge</option>
      <option value="outro" ${section==='outro'?'selected':''}>Outro</option>
    </select>
    <input type="number" value="${bars}" min="1" max="32" />
    <span class="bars-label">bars</span>
    <button class="remove-btn" onclick="removeSection(this)">×</button>
  `;
  container.appendChild(row);
}

function removeSection(btn) {
  const row = btn.parentElement;
  row.remove();
  renumberSections();
}

function renumberSections() {
  document.querySelectorAll('.structure-row .section-label').forEach((el, i) => {
    el.textContent = (i + 1) + '.';
  });
}

function updateSectionColor(sel) {
  const row = sel.parentElement;
  row.className = `structure-row section-${sel.value}`;
}

// ─── BPM/SWING SLIDER UPDATES ──────────────────────────────────────

function updateComplexityDesc(val) {
  const desc = document.getElementById('complexityDesc');
  val = parseInt(val);
  if (val < 15)      desc.textContent = 'Minimal — whole-note pads, basic kick-snare, no fills';
  else if (val < 30) desc.textContent = 'Simple — half-note chords, basic beat, beginner-friendly';
  else if (val < 50) desc.textContent = 'Standard — comping rhythm, ghost notes, simple fills';
  else if (val < 70) desc.textContent = 'Groovy — syncopated comping, 16th hats, varied kicks';
  else if (val < 85) desc.textContent = 'Advanced — rich voicings, complex fills, ghost strokes';
  else               desc.textContent = 'Pro — vamp-like comping, jazz bombs, maximum variation';
}

document.addEventListener('input', (e) => {
  if (e.target.id === 'bpm') {
    document.getElementById('bpmVal').textContent = e.target.value;
  }
  if (e.target.id === 'complexity') {
    document.getElementById('complexityVal').textContent = e.target.value;
    updateComplexityDesc(e.target.value);
  }
});

// ─── GENERATE ───────────────────────────────────────────────────────

async function generateTrack() {
  if (generating) return;
  generating = true;

  const btn = document.getElementById('generateBtn');
  btn.disabled = true;
  btn.textContent = 'GENERATING...';

  const progress = document.getElementById('progressContainer');
  progress.classList.add('active');
  const bar = document.getElementById('progressBar');
  const text = document.getElementById('progressText');

  // Build config from form
  const structure = [];
  document.querySelectorAll('.structure-row').forEach(row => {
    const section = row.querySelector('select').value;
    const bars = parseInt(row.querySelector('input').value) || 4;
    structure.push({ section, bars });
  });

  const config = {
    genre: currentGenre,
    bpm: parseInt(document.getElementById('bpm').value),
    key: document.getElementById('key').value,
    shuffle: document.getElementById('shuffle').value === 'true',
    complexity: parseInt(document.getElementById('complexity').value),
    time_sig: document.getElementById('timeSig').value,
    keys_sound: document.getElementById('keysSound').value,
    chords: document.getElementById('chords').value,
    structure: structure,
  };

  try {
    // Start generation
    const res = await fetch('/api/generate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(config),
    });
    const { job_id } = await res.json();

    // Poll for progress
    let status = 'generating';
    while (status === 'generating') {
      await new Promise(r => setTimeout(r, 500));
      const statusRes = await fetch(`/api/status/${job_id}`);
      const statusData = await statusRes.json();
      status = statusData.status;
      const pct = statusData.progress || 0;
      bar.style.width = pct + '%';

      if (pct < 30) text.textContent = 'Generating drum patterns...';
      else if (pct < 50) text.textContent = 'Generating keyboard voicings...';
      else if (pct < 70) text.textContent = 'Rendering drums (CrocellKit)...';
      else if (pct < 90) text.textContent = 'Rendering keys (FluidSynth)...';
      else text.textContent = 'Mixing stems...';

      if (statusData.error) {
        text.textContent = 'Error: ' + statusData.error;
        break;
      }
    }

    if (status === 'complete') {
      bar.style.width = '100%';
      text.textContent = 'Done!';

      // Show player
      showPlayer(job_id, config);
    }

  } catch (err) {
    text.textContent = 'Error: ' + err.message;
  }

  btn.disabled = false;
  btn.textContent = '▶  GENERATE TRACK';
  generating = false;
}

// ─── AUDIO PLAYER ───────────────────────────────────────────────────

function showPlayer(jobId, config) {
  const player = document.getElementById('playerSection');
  player.classList.add('active');

  // Song info cards
  const totalBars = config.structure.reduce((a, s) => a + s.bars, 0);
  const duration = (totalBars * 4 * 60) / config.bpm;
  document.getElementById('infoKey').textContent = config.key;
  document.getElementById('infoBpm').textContent = config.bpm;
  document.getElementById('infoBars').textContent = totalBars;
  document.getElementById('infoDuration').textContent = formatTime(duration);

  // Audio stems
  const stems = [
    { name: 'Master Mix', key: 'master_mix', color: 'master' },
    { name: 'Drums', key: 'drums', color: 'drums' },
    { name: 'Keys', key: 'keys', color: 'keys' },
  ];

  const container = document.getElementById('stemContainer');
  container.innerHTML = '';

  stems.forEach(s => {
    const url = `/api/audio/${jobId}/${s.key}`;
    const row = document.createElement('div');
    row.className = 'stem-row';
    row.innerHTML = `
      <span class="stem-name"><span class="dot ${s.color}"></span>${s.name}</span>
      <audio controls preload="auto" src="${url}"></audio>
      <a class="download-btn" href="${url}" download="${s.key}.wav">↓ WAV</a>
    `;
    container.appendChild(row);
  });

  // Scroll to player
  player.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function formatTime(seconds) {
  const m = Math.floor(seconds / 60);
  const s = Math.floor(seconds % 60);
  return m + ':' + (s < 10 ? '0' : '') + s;
}
