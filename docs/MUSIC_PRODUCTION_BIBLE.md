# HERMES ENSEMBLE — MUSIC PRODUCTION BIBLE
## The knowledge base for making AI-generated music that actually sounds good

---

# TABLE OF CONTENTS
1. Humanization: The Universal Foundation
2. Drums: Genre-Specific Programming
3. Bass: Articulation & Sub-Bass Science
4. Keys/Synth: Movement & Voicing
5. Generative/Algorithmic Approaches
6. Genre DNA: What Makes Each Genre Sound Like Itself
7. Mixing: Frequency Allocation & Stem Relationships
8. Quick Reference Tables

---

# 1. HUMANIZATION — THE UNIVERSAL FOUNDATION

The single most important thing separating "MIDI demo" from "music" is
humanization. Every instrument, every genre, benefits from these principles.

## Velocity Humanization

Real players NEVER hit at identical velocities. Apply Gaussian randomization.

| Context                | Base Velocity | Variation (±) | Notes                         |
|------------------------|--------------|---------------|-------------------------------|
| Full accent            | 110-127      | ±5-10         | Downbeats, crashes            |
| Medium hit             | 80-100       | ±8-12         | Default groove                |
| Ghost note             | 25-50        | ±5-8          | The secret sauce              |
| Soft ghost             | 10-30        | ±3-5          | Brush-like, barely there      |
| Flam grace note        | 40-65        | ±5            | First hit of a flam           |

### Natural Velocity Arcs
- **Downbeats louder** by +10-20 velocity points
- **Fills crescendo**: start at vel 90, ramp to 120-127 by the crash
- **Fatigue over long passages**: avg velocity drops 5-10 points over 8+ bars
- **Chorus re-energizes**: jump back to peak velocity
- **Alternating limbs differ**: dominant hand/foot +5-8 velocity over non-dominant

## Timing Humanization

| Feel                    | Offset Range | Swing Ratio | Notes                        |
|------------------------|-------------|-------------|------------------------------|
| Tight (metal, techno)   | ±3-8ms      | 50% (none)  | Metronomic IS the aesthetic   |
| Medium groove (funk)    | ±8-15ms     | 54-58%      | Standard "live" feel          |
| Laid back (R&B/neo-soul)| +10-25ms    | 56-62%      | Snare drags, kick drags       |
| Pushing (punk/uptempo)  | -5-15ms     | 50-52%      | Everything slightly early     |
| Dilla-esque (woozy)     | ±15-40ms    | 54-71%      | Each layer has OWN timing     |
| Jazz loose              | ±15-35ms    | 58-65%      | Ghost notes everywhere        |

### Layer-Specific Timing (Critical!)
Each instrument should have its OWN timing relationship to the grid:
- **Kick**: closest to grid (anchors the groove), ±3-8ms
- **Snare**: slightly behind for heavy feel (+5-15ms), or ahead for urgency (-5ms)
- **Hi-hat**: most loose (±10-20ms), often slightly ahead for drive
- **Bass**: locked to kick (±3-5ms from kick position)
- **Keys/Pads**: slightly behind (±5-15ms), creates "laid back" feel
- **Crashes**: 3-12ms EARLY (arm swing physics)

### Natural Drummer Tendencies
- **Fills rush**: 3-5% tempo increase across a 1-bar fill (5-25ms early by end)
- **After fill, downbeat drags**: 1-5ms late (the "deep breath")
- **Heavy sections drag**: 5-15ms behind grid
- **Cymbal hits early**: 3-12ms before grid (arm swing)
- **Tempo drift**: even with click, ±1-3 BPM over a song

### Swing Implementation
Swing ratio = timing offset applied to even-numbered subdivisions.
- 50% = straight (every 16th equally spaced)
- 54% = subtle shuffle
- 58% = medium swing (hip-hop sweet spot)
- 62% = heavy swing
- 66.7% = perfect triplet feel

Formula: offset_ms = (swing_ratio - 0.5) * 2 * subdivision_ms
At 120 BPM, 1/16 = 125ms:
- 58% swing: offset = (0.58 - 0.5) * 2 * 125 = 20ms late on even 16ths

---

# 2. DRUMS — GENRE-SPECIFIC PROGRAMMING

## Ghost Notes (The Secret to Life-like Drums)
Ghost notes are quiet notes between main accents. They are THE mechanism
for making drums breathe.

**Placement in a 16-step grid** (standard 4/4, main snare on 5 and 13):
```
Step:  1  2  3  4  5  6  7  8  9  10 11 12 13 14 15 16
Snare: -  g  -  g  S  -  g  -  -  g  -  g  S  -  g  -
Vel:   - 30  - 25 120 - 35  -  - 20  - 30 127 - 40  -
```
Where S = main hit (110-127), g = ghost (20-45)

Use 3-5 ghost notes per bar for groove. More = busier (jazz/funk).

## Flams, Drags, and Rolls
- **Flam**: grace note 10-30ms before main hit, vel 40-60% of main
- **Drag**: two grace notes (-30ms and -15ms), vel 35-60% of main
- **Buzz roll**: 6-12 hits over 50-150ms, vel 30→120 (ascending), interval 8-15ms each

## DnB / Jungle (170-178 BPM)

### The Amen Break Pattern
```
Bar 1 (16th grid):
  Kick:  1  .  .  .  .  .  7  .  .  10 .  .  .  .  .  .
  Snare: .  .  .  .  5  .  .  8  .  .  .  .  13 .  .  .
  Hat:   rides throughout, open hat on offbeats
```
The "money hit" is position 8 (snare+kick combo = the Amen stumble).

### Hi-hat Velocity Ramps
```
Ascending (building tension):   40  55  65  75  85  95 105 120
Descending (after accent):     120 100  80  65  55  45  40  35
Triangle (rolling):             50  70  90 110 110  90  70  50
```
Push hats 3-8ms ahead of grid for urgency, or 3-5ms behind for liquid feel.

### Kick/Sub-Bass Relationship
- Kick and sub MUST NOT overlap at full energy
- Sidechain sub: duck 3-6dB, attack ~1ms, release 50-100ms
- Frequency split: kick at 60-80Hz, sub at 30-50Hz
- Reese bass: onset 10-20ms after kick so kick transient punches through

### Breakbeat Chopping Approaches (for AI to emulate)
- **Equal slicing**: 8 or 16 equal divisions, rearrange
- **Transient-based**: cut at each drum hit (unequal lengths, preserves room tone)
- **Timestretching**: artifacts at >125% ARE the genre's sonic signature
- **Layering**: combine Amen + Think Break (crisp hat) + synthetic reinforcement

### Artist References
- **Goldie**: wall of breaks, multiple simultaneous at different pitches
- **LTJ Bukem**: soft, atmospheric breaks with long reverb (1.5-3s tails)
- **Photek**: surgical slicing, "impossible" patterns, ghost notes are PRIMARY feature

## Metal — Programmed Drums (100-220+ BPM)

### Meshuggah / Superior Drummer Approach
Tomas Haake programmed "Catch Thirtythree" entirely in MIDI + DFH Superior.
Key: he programmed patterns he COULD play but used programming for precision.

### Making Programmed Metal Drums Sound Real
1. **Velocity humanization** (tighter than other genres):
   - Kick: ±8-12 velocity
   - Snare: ±5-10
   - Hats: ±10-15
   - Cymbals: ±8-15

2. **Timing** (tight for metal): ±3-8ms global
   - Kick: ±5-10ms
   - Snare: ±8-15ms
   - Crashes: ±5-10ms (slightly EARLY)

3. **Round-robin**: Superior Drummer 3 has 25+ variations per hit per velocity layer
   - Critical for fast double-kick (prevents "machine gun" effect)

4. **Physical constraints to model**:
   - Can't hit two crashes if one hand is on snare
   - Open hi-hat MUST close before closed hit
   - Alternating feet in double kick: dominant +5-8 velocity over non-dominant
   - Fatigue: double kick velocity drops 3-8 points over sustained passages

### Double Kick Pattern (200 BPM)
```
Every 16th = kick, alternating R-L:
R vel: 105-115 (dominant)
L vel: 95-108 (non-dominant)
Timing: ±3-5ms
Over 4+ bars: gradually decrease by 3-8 points (fatigue)
```

### Blast Beats (220+ BPM)
```
Kick:  every 8th or 16th
Snare: alternating with kick on 8ths
Velocity pattern: 120, 108, 115, 105, 118... (strong-weak with random)
Gravity blast: 120, 75, 115, 70, 118, 72... (accented/bounced alternation)
```

### Polyrhythmic Patterns (Meshuggah-style)
Guitar accents every N 16ths over 4/4 time.
Kick follows guitar, hats maintain 4/4, snare on 2 and 4.
N=11 → takes 11 bars to cycle. N=7, N=13, etc.

## IDM / Aphex Twin / Autechre

### Drill Patterns (the "zipper" / "rivet gun")
Controlled acceleration/deceleration of a repeating hit:
```
At 170 BPM (one beat = 352ms):
t=0:     Snare vel 127
+176ms:  Snare vel 110  (8th note)
+88ms:   Snare vel 95   (16th)
+44ms:   Snare vel 80   (32nd)
+22ms:   Snare vel 65   (64th)
+11ms:   Snare vel 50   (128th)
+11ms:   Snare vel 40   (fastest)
+22ms:   Snare vel 55   (decelerating)
+44ms:   Snare vel 70
+88ms:   Snare vel 90
```
Velocity DECREASES during acceleration (physics: less time to build force).

### Probability-Based Sequencing (Autechre)
- Each step has a PROBABILITY of triggering (70% chance of hat on step 3)
- Conditional triggers: "play snare ONLY IF previous hat played"
- Overlapping patterns of coprime lengths (7-step kick + 13-step snare = 91-step cycle)

### Aphex Twin Techniques
- Retriggering: hit triggers then retriggers at increasing speed (8th→16th→32nd→64th→buzz)
- Micro-editing individual hit envelopes (each snare has different pitch/decay/filter)
- NOT quantized to grid — hits placed with sub-ms accuracy (0-30ms deviation)
- Pattern switches every 2-4 bars, sometimes every bar

## Hip-Hop

### Boom-Bap (85-98 BPM)
```
Step:   1  2  3  4  5  6  7  8  9 10 11 12 13 14 15 16
Kick:   X  .  .  .  .  .  X  .  .  .  X  .  .  .  .  .
Snare:  .  .  .  .  X  .  .  .  .  .  .  .  X  .  .  .
Hat:    X  .  X  .  X  .  X  .  X  .  X  .  X  .  X  .
```
Swing: 54-62%. Velocity: Kick 90-115, Snare 100-127, Hats 40-100 (wide dynamic range).

### J Dilla's "Drunk" Timing
- Quantize OFF or 50-75% strength
- Each element has INDEPENDENT timing: kick drags (+10-40ms) while hat pushes (-5-20ms)
- Average deviation: 20-35ms from grid, max up to 60ms
- NOT random — patterns of push/pull repeat in musical phrases

### Trap (130-170 BPM, half-time feel)
- 808 kick AS bass: tuned sine sub, 300ms-2s decay, fundamental 30-60Hz
- Hi-hats: THE defining element. 32nds with velocity ramps (40→127)
  - Triplet patterns mixed with straight 16ths
  - Rolls that speed up: 16th→32nd→64th (pitch rises)
- Snare/clap: beats 5 and 13 (half-time feel). LAYERED: clap+snare+snap.
- Swing: MINIMAL (50-52%). Trap is relatively straight/quantized.
- 808 pitch bends: -2 to -5 semitones over 100-300ms for impact

---

# 3. BASS — ARTICULATION & SUB-BASS SCIENCE

## MIDI Articulation Reference Table

| Technique       | Velocity | Note Length | Pitch Bend        | Timing    |
|----------------|----------|-------------|-------------------|-----------|
| Finger (normal) | 70-100   | 70-85%      | None              | ±8ms      |
| Finger (aggro)  | 100-120  | 60-75%      | None              | ±5ms      |
| Pick (down)     | 95-115   | 55-70%      | None              | On grid   |
| Pick (up)       | 85-105   | 55-70%      | None              | +2-5ms    |
| Slap (thumb)    | 110-127  | 30-50%      | None              | -5ms      |
| Pop             | 115-127  | 15-35%      | None              | On grid   |
| Ghost/muted     | 25-45    | 10-25%      | None              | ±10ms     |
| Hammer-on       | 55-80    | 85-100%     | None (legato)     | Overlap   |
| Pull-off        | 60-85    | 80-95%      | None (legato)     | Overlap   |
| Slide up        | 80-100   | 90-110%     | Ramp to center    | On grid   |
| Slide down      | 80-100   | 90-110%     | Ramp from center  | On grid   |
| Palm mute       | 60-85    | 20-35%      | -10 to -30 cents  | ±3ms      |
| Harmonic        | 40-65    | 100-120%    | None              | On grid   |
| Dead note (X)   | 30-50    | 5-15%       | None              | ±15ms     |

## Note Length as Feel

At 480 PPQN, 120 BPM (quarter = 480 ticks, 500ms):

| Articulation     | % of Grid | Ticks (1/8) | ms (at 120BPM) |
|-----------------|-----------|-------------|-----------------|
| Staccatissimo    | 15-25%    | 36-60       | 37-62ms         |
| Staccato         | 30-50%    | 72-120      | 75-125ms        |
| Normal/Portato   | 60-80%    | 144-192     | 150-200ms       |
| Legato           | 85-100%   | 204-240     | 212-250ms       |
| Overlap/Tenuto   | 100-110%  | 240-264     | 250-275ms       |

**The gap between notes matters as much as the note itself:**
- Gap > 100ms: clearly separated, bouncy
- Gap 30-100ms: connected but articulated
- Gap 10-30ms: smooth, barely separated
- Gap 0ms: legato
- Gap negative (overlap): triggers legato mode in many VSTs

## Pitch Bend for Slides

Standard pitch bend: 14-bit (0-16383), center = 8192.

At ±2 semitone range: 4096 units per semitone
At ±12 semitone range: 683 units per semitone

### Slide Curve Shapes
- **Linear**: robotic, synth-like
- **Exponential** (slow start, fast end): natural "scoop" into note
- **Logarithmic** (fast start, slow end): "fall off" feel
- **S-curve**: most natural for real bass slide

### Slide Speed → Style
- 30-60ms = fast, aggressive (rock/metal)
- 80-150ms = moderate (funk/soul)
- 200-400ms = slow, expressive (jazz/fretless)

## Sub-Bass Fundamentals

### Frequency per Note (Sub Range)
| Note | Freq (Hz) | Best For                                    |
|------|----------|---------------------------------------------|
| B0   | 30.87    | Very deep. Most consumer speakers can't do it|
| D1   | 36.71    | 808 territory. Trap favorite.               |
| E1   | 41.20    | Standard bass open E. Universal.            |
| F#1  | 46.25    | 8-string guitar. Good sub range.            |
| A1   | 55.00    | Common DnB sub root. All speakers handle it. |
| C2   | 65.41    | Upper sub boundary. Very safe.              |

### Best Keys for Sub-Bass
1. **E/Em** (41.2 Hz) — Standard tuning, max resonance, wide speaker compatibility
2. **F/Fm** (43.65 Hz) — Slightly higher, easier for small speakers
3. **D/Dm** (36.71 Hz) — 808 territory, trap's home key
4. **G/Gm** (49 Hz) — Very safe, almost all speakers handle it
5. **A** (55 Hz) — Easy to reproduce everywhere, common in DnB

**Avoid below B0 (30.87 Hz)** — effectively inaudible on most playback systems.
**Sweet spot**: Keep sub fundamentals between 35-65 Hz (D1 to C2).

### The Psychoacoustic Trick: Making Sub Audible on Small Speakers
The brain reconstructs the fundamental if it hears enough harmonics.
E1 (41.2 Hz) harmonics: 82.4, 123.6, 164.8, 206, 247.2 Hz...

If a phone speaker reproduces 100Hz+, the listener perceives the 41.2Hz
fundamental from the harmonics alone ("phantom fundamental" / "residue pitch").

**How to add harmonics:**
1. Gentle saturation (tape/tube): generates natural harmonics
2. Octave-up layer at -8 to -12dB, HP'd at 120Hz
3. FM: modulator at 2x-3x frequency, very low depth (5-15%)
4. Parallel compression (10:1+) brings up harmonic content

### Phase Rules
- Everything below 80-120 Hz should be MONO (stereo sub causes phase cancellation)
- At 50 Hz, half cycle = 10ms offset → complete cancellation
- Minimize processing on sub; if EQ needed, use linear-phase

## Genre-Specific Bass Approaches

### Electronic (Reese Bass)
- 2-3 saw oscillators detuned 7-15 cents
- Beat frequency at +15 cents from 55Hz = 0.45Hz (one "wah" every ~2.2s)
- LP filter 300-800Hz, resonance 20-40%
- Filter envelope: A=0, D=200-500ms, S=40-60%, R=200ms
- Keep sub clean (separate sine layer), Reese provides mid-bass growl

### Wobble Bass LFO Rates
Formula: LFO Hz = (BPM / 60) × note_division
At 140 BPM (dubstep): 1/4=2.33Hz, 1/8=4.67Hz, 1/16=9.33Hz
At 174 BPM (DnB): 1/4=2.9Hz, 1/8=5.8Hz, 1/16=11.6Hz

### Metal Bass (Tosin Abasi / Periphery approach)
Three-layer parallel processing:
1. **Clean sub** (below 150Hz): LP 150Hz, compress 8:1, MONO
2. **Dirty mid** (150Hz-4kHz): HP 150Hz, LP 3kHz, heavy distortion
3. **Attack** (above 2kHz): transient shaper +6-10dB

Key: distortion on sub = intermodulation mud. ONLY distort the midrange.

### Metal Bass + Kick Locking
- Bass within ±5ms of kick hits (ideally <3ms)
- At 200 BPM 16ths (75ms/note), even 10ms drift is very audible
- Nudge bass 1-3ms earlier to compensate for slower attack transient
- Sidechain: fast attack <1ms, release 30-50ms for double-kick passages
- Staccato notes: 50-70% of grid spacing (at 180BPM, 16th=83ms → note=42-58ms)

---

# 4. KEYS/SYNTH — MOVEMENT & VOICING

## Making Pads Alive (Anti-Static Techniques)
Human auditory neurons habituate to constant stimuli within 200-500ms.
Static synth = less neural response = "dead" sound.

### Evolving Pad Recipe
Layer 3-5 oscillators, each detuned ±3-8 cents. Apply SEPARATE LFOs:
- Layer 1: LFO→cutoff at 0.13Hz (sine)
- Layer 2: LFO→pitch at 0.07Hz, ±4 cents
- Layer 3: LFO→wavetable at 0.23Hz
- Layer 4: LFO→pan at 0.17Hz

**Use prime-number-related rates** — the combination takes very long to repeat.
Add slow attack (500ms-2s), long release (2-5s), unison 4-8 voices detune 10-25 cents.

### LFO Routing Quick Reference
| Target          | Rate       | Depth              | Effect                    |
|----------------|-----------|-------------------|---------------------------|
| Pitch (vibrato) | 4-7Hz     | ±5-20 cents        | Natural voice/string feel |
| Filter cutoff   | 0.1-0.5Hz | ±2-4 octaves       | Slow timbral evolution    |
| Amplitude       | 2-8Hz     | 30-70%             | Tremolo                   |
| Pan             | 0.25-2Hz  | 30-80% width       | Spatial movement          |
| Wavetable pos   | 0.05-0.2Hz| Full range         | Timbral morphing          |

**Vibrato delay onset**: 200-500ms (mimics real player technique — vibrato starts AFTER the note onset, not simultaneously).

### Chord Voicing Guidelines
- **Ambient**: sus2, sus4, add9, open 5ths, major 7ths. Avoid dominant 7ths.
- **Jazz/Neo-soul**: extended chords (9ths, 11ths, 13ths), voice leading
- **DnB/Electronic**: minor 7ths, minor 9ths, stacked 4ths
- **Metal**: power chords (root+5th), diminished, minor
- **Hip-hop**: simple triads, minor progressions, modal interchange

---

# 5. GENERATIVE / ALGORITHMIC APPROACHES

## Euclidean Rhythms (Toussaint)
Distribute K onsets evenly among N steps using Euclid's GCD algorithm.

| Pattern  | Result            | Cultural Origin              |
|----------|-------------------|------------------------------|
| E(3,8)   | [x..x..x.]        | Cuban tresillo               |
| E(5,8)   | [x.xx.xx.]        | Cuban cinquillo              |
| E(5,16)  | [x..x..x..x..x...] | Bossa nova                  |
| E(7,16)  | [x.xx.xx.xx.xx.x.] | West African bell pattern   |
| E(3,4)   | [x.xx]             | Cumbia                      |
| E(9,16)  | [x.xx.xx.xx.xx.xx] | Afro-Cuban                  |

**Why they work**: maximal evenness = enough regularity for groove + enough
asymmetry for tension. Inter-onset intervals are always one of two adjacent
integers (e.g., 2 and 3) = coherent "swing".

## Markov Chains for Melody
Build transition probability from current note → next note:
```
From C: → D (20%), → E (30%), → G (25%), → A (15%), → rest (10%)
From E: → D (25%), → F (20%), → G (30%), → C (15%), → rest (10%)
```
Can train on existing melodies. Rhythmic Markov chains: same for durations.
Higher-order (2nd, 3rd) captures more style but needs more training data.

## Brian Eno's Coprime Loop Technique
Multiple loops of different lengths playing simultaneously.
Loop A = 17.8s, B = 22.4s, C = 25.6s. Coprime lengths → patterns never
exactly repeat. Combination space = LCM of all loop lengths.

## Cellular Automata
- Rule 30: chaotic → good for rhythm generation
- Rule 110: complex balanced → musical patterns
- Map: row=timestep, cell=pitch, alive=note-on
- Conway's Game of Life: x-axis=pitch, y-axis=time

---

# 6. GENRE DNA — WHAT MAKES EACH GENRE SOUND LIKE ITSELF

## Quick Genre Profiles

### DnB (170-178 BPM)
- Half-time snare feel (snare on 2+4 of half-time)
- Amen break or modern breakbeat programming
- Reese bass + separate sine sub (40-60Hz)
- Heavy drum bus compression (4:1-8:1, attack 1-5ms, release 50-100ms)
- Bass and atmosphere in different stereo worlds (bass=mono center, atmo=wide)

### Techno (125-140 BPM)
- 4-on-the-floor kick, NO EXCEPTIONS
- 909 kick: 50-60Hz fundamental, 3-6kHz click
- Hypnotic repetition: 1-2 bar loop for 16-64 bars with ONLY filter changes
- Slow filter evolution over 32-64 bars (400Hz→12kHz)
- Long intros (32-64 bars) for DJ mixing. Elements added every 8-16 bars.
- Mechanical/quantized IS the aesthetic (0ms deviation)

### Ambient
- Tempo often undefined, if present 60-90 BPM
- Reverb decay 4-15+ seconds, pre-delay 40-80ms, diffusion 90-100%
- LFOs at 0.01-0.1Hz (10-100 second cycles)
- Diatonic clusters, sus2/sus4, open 5ths, add9
- Never loud. Peak well below 0dBFS. Wide dynamics.
- Serial reverb: source→reverb→delay→reverb again

### Boom-Bap Hip-Hop (85-98 BPM)
- Vinyl-sourced kicks/snares, dusty, filtered
- MPC swing at 57-62%
- Wide hat dynamics (40-100 velocity)
- 12-bit sampling character (SP-1200 aliasing)

### Trap (130-170 BPM, half-time feel)
- 808 sub-kick IS the bass (30-60Hz, 300ms-2s decay)
- Hi-hat rolls: 32nds with velocity ramps, triplets mixed with straight
- Minimal swing (50-52%)
- Dark, minor key, Phrygian mode

### IDM (80-180 BPM, variable)
- Irregular meters (7/8, 5/4, 11/8, shifting)
- Glitch: buffer repeat, bit reduction, sample rate reduction
- Every moment has detail on repeated listen
- Per-hit processing (no two kicks identical)
- Probability triggers, generative elements

### Metal (100-220+ BPM)
- Tight timing (±3-8ms)
- Double kick: alternating R-L, dominant foot louder by 5-8 vel
- Kick locks to guitar riff, not to standard patterns
- Bass uses parallel processing (clean sub + dirty mid + attack)
- Polyrhythmic patterns over 4/4 backbone

---

# 7. MIXING — FREQUENCY ALLOCATION

## The Frequency Map
```
SUB:        30-60Hz    → Kick fundamental, 808 sub, bass sub
LOW:        60-200Hz   → Bass body, kick body
LOW-MID:    200-500Hz  → Snare body, bass "meat", piano low end
MID:        500Hz-2kHz → Vocal body, guitar body, synth body
UPPER-MID:  2-5kHz     → Vocal presence, snare crack, kick beater, lead cut
PRESENCE:   5-8kHz     → Hi-hat presence, vocal air, string brightness
AIR:        8-16kHz    → Hi-hat shimmer, cymbal wash, pad sparkle
```

## Carving Rules
- If two elements share a range, BOOST one and CUT the other
- HP everything that doesn't need low end (vocals 80-120Hz, guitars 80Hz, hats 300-500Hz)
- ONLY kick and bass should have energy below 80Hz
- Narrow Q (4-8) for surgical cuts, wide Q (0.5-1.5) for tonal boosts

## Sidechain Settings by Genre
| Genre    | Threshold  | Ratio  | Attack | Release              |
|----------|-----------|--------|--------|----------------------|
| House    | -20 to -30| 4:1-∞  | 0.1-1ms| 150-200ms (1/8=234ms)|
| DnB      | -20 to -30| 4:1-∞  | 0.1-1ms| 80-120ms (1/8=172ms) |
| Dubstep  | -20 to -30| 4:1-∞  | 0.1-1ms| 100-150ms (1/8=214ms)|
| Metal    | -15 to -20| 3:1-4:1| <1ms   | 30-50ms (fast DK)    |

## Loudness Targets (LUFS)
- Spotify: -14 LUFS integrated
- Apple Music: -16 LUFS
- YouTube: -14 LUFS
- Club music: -8 to -10 LUFS

## Fletcher-Munson Curve Implications
- Mix at moderate levels (~79-83dB SPL) for most balanced perception
- At low volumes, we perceive less bass and treble (need +20-30dB more SPL at 50Hz vs 3kHz)
- Mix quiet = overcompensate bass. Mix loud = undercompensate bass.
- Always check at multiple volumes.

---

# 8. QUICK REFERENCE TABLES

## Tempo Ranges
| Genre              | BPM Range   | Effective Feel |
|-------------------|------------|----------------|
| Downtempo/trip-hop | 60-90      | 60-90          |
| Lo-fi hip-hop      | 70-90      | 70-90          |
| Boom-bap           | 85-100     | 85-100         |
| Trap               | 130-170    | 65-85 (half)   |
| House              | 118-135    | 118-135        |
| Techno             | 125-150    | 125-150        |
| Trance             | 130-145    | 130-145        |
| Garage/2-step      | 130-140    | 130-140        |
| Dubstep            | 140        | 70 (half)      |
| DnB                | 170-180    | 85-90 (half)   |
| Jungle             | 160-180    | 80-90 (half)   |

## Aphex Twin Key Techniques (for IDM style)
- Detuned melodic lines: +5-12 cents for "music box" quality
- Portamento between notes: 30-80ms glide time
- Melody in 7/8 over drums in 4/4 (polyrhythmic layering)
- Patterns loop but with subtle variation each cycle (note changed, rest inserted)
- Prepared piano: MIDI with vel 40-110 (never maxed) + ±5-20ms timing
- Granular synthesis: grain size 5-50ms, density 50-500/sec, pitch random ±semitone

## Reese Bass Recipe
1. Osc 1: Saw, base pitch
2. Osc 2: Saw, +7 to +15 cents
3. (Optional) Osc 3: Saw, -7 to -15 cents
4. LP filter: 300-800Hz, resonance 20-40%
5. Filter env: A=0, D=200-500ms, S=40-60%, R=200ms
6. Distortion/saturation for harmonics
7. Band-pass automation 200Hz-2kHz for movement

## Critical Timing Values
| What                          | Value              |
|-------------------------------|-------------------|
| Human timing perception limit  | 2-3ms              |
| Flam gap                      | 10-30ms            |
| Drag total duration            | 30-40ms            |
| Vibrato delay onset            | 200-500ms          |
| Fill rush (per beat)           | 5-25ms early by end|
| Post-fill "deep breath"        | 1-5ms late         |
| Crash pre-hit                  | 3-12ms early       |
| Slapback delay                 | 60-120ms           |
| Haas effect stereo             | 1-30ms (mono risk!)|
