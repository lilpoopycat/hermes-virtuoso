# WHAT MAKES MUSIC SOUND ORGANIC
## Practical wisdom from musicians, producers, and forum discussions
## Compiled for: Programming MIDI sequences that sound human

---

# THE #1 INSIGHT (from every source, always)

Roger Linn (inventor of the LinnDrum, MPC):
"Groove comes from DYNAMICS and how the arrangement juxtaposes
rhythmic elements, with timing precision being a distant third."

"When a real drummer plays a great-sounding groove containing
16th-note hi-hats, he varies the loudness of each hi-hat hit
in a way that he has developed over years of practice. If he
were to play each note at exactly the same volume, he'd sound
like a bad drum machine beat."

Translation for MIDI programming:
    VELOCITY PATTERNS > TIMING RANDOMIZATION
    Always. Every time. No exceptions.

---

# TABLE OF CONTENTS
1. The Three Pillars of Organic Sound
2. Why Random Humanization is Wrong
3. Physical Player Modeling
4. The Interplay Principle
5. Instrument-Specific Organic Techniques
6. The 808/909 Myth (What Actually Makes Them Groove)
7. Expression & Continuous Controllers
8. The Arrangement Breathes
9. Practical Implementation Checklist

---

# 1. THE THREE PILLARS OF ORGANIC SOUND

Everything that makes music sound "alive" falls into three categories,
in order of importance:

## Pillar 1: Intentional Dynamic Variation (70% of the magic)
- Velocity PATTERNS, not random velocity
- Accents on musically meaningful beats
- Dynamic arcs across phrases (crescendo into chorus, etc.)
- Ghost notes at specific velocities (not just "quieter")
- Each instrument has its own dynamic story

## Pillar 2: Relational Timing (20% of the magic)
- How instruments relate to EACH OTHER in time
- Bass locked to kick (within 3-5ms)
- Hi-hats slightly ahead for drive, or behind for laid-back feel
- Each instrument has a consistent timing PERSONALITY
- NOT random — a drummer who pushes always pushes

## Pillar 3: Timbral Variation (10% of the magic)
- Round-robin samples (no two identical hits)
- Velocity layers that change TIMBRE, not just volume
- Filter/expression changes over time
- The way an instrument's tone changes with how hard you play it

---

# 2. WHY RANDOM HUMANIZATION IS WRONG

The most common mistake: "Just randomize velocity ±15 and timing ±20ms"

This is WRONG because:
- Real players are NOT random. They have PATTERNS.
- A drummer's velocity map for hi-hats follows a repeating accent structure
- A pianist's chord timing follows hand mechanics, not dice rolls
- A bassist's timing relationship to the kick is CONSISTENT, not random

What "humanize" buttons actually do:
  - Add uniform random noise to velocity and timing
  - This sounds like a BAD player, not a human player
  - A bad player is RANDOM. A good player is INTENTIONAL but IMPERFECT.

The correct approach:
  1. Program INTENTIONAL velocity/timing patterns (like a good player)
  2. Add very small random variation ON TOP (±3-8 velocity, ±2-5ms timing)
  3. The ratio should be: 90% intentional pattern, 10% random noise

## Example: Hi-hat pattern (16th notes at 100 BPM)

BAD (random humanize):
  vel: 87 102 95 78 108 82 93 101 76 110 89 95 82 104 97 88
  (No pattern. Sounds confused, not groovy.)

GOOD (intentional pattern + small random):
  vel: 105 65 85 60 110 65 90 55 108 70 85 58 112 65 88 60
  (Strong downbeats, quieter offbeats, slight variation within the pattern.)

The pattern: Beat 1 loudest, "e" quiet, "&" medium, "a" quietest.
Then ±5 random on top. THIS is what a real player does.

---

# 3. PHYSICAL PLAYER MODELING

The single best framework: ask "what would a human body DO here?"

## Universal Physical Constraints

### Two Hands, Two Feet
- A drummer cannot hit crash + hi-hat + snare simultaneously (only 2 hands)
- When hi-hat hand moves to crash, there's a GAP in hi-hat pattern
- The first hit after moving back to hi-hat is often slightly late (+5-10ms)
- Open hi-hat MUST close before a closed hi-hat hit can occur

### Dominant vs. Non-Dominant Limb
- Right-handed drummer: right hand hits 5-8 velocity points harder
- In alternating patterns (L-R-L-R), there's a clear strong-weak pattern
- Double kick: dominant foot is louder AND more precisely timed
- This is the #1 trick for eliminating "machine gun" effect on fast passages

### Fatigue
- Sustained fast passages (blast beats, 16th hi-hats, tremolo picking):
  Velocity DROPS 3-8 points over 4-8 bars
- Recovery: new section = velocity jumps back up
- Speed slightly decreases in long sustained passages (1-3% tempo drag)

### Arm/Hand Mechanics
- Crashes arrive 3-12ms EARLY (arm is already swinging)
- The harder you hit, the slightly earlier the hit lands (arm speed)
- Rim shots (high velocity snare) tend to be more precisely timed
- Ghost notes (low velocity) have MORE timing variation (less control)

### Gravity and Rebound
- After a hard hit, the stick bounces — sometimes creating an unintentional
  ghost note 20-50ms later at vel 15-30 (a "bounce")
- Flams: grace note 10-30ms before main hit, grace at 40-60% of main vel
- Rolls accelerate then decelerate (can't start at full speed instantly)

## Instrument-Specific Body Mechanics

### Piano/Keys
- Chord notes DON'T hit simultaneously — they "roll" from bottom to top
  (or top to bottom) over 10-30ms
- Lower notes in a chord tend to be struck slightly harder (heavier fingers)
- The thumb (note 1 and 5 of a chord) is stronger than the pinky
- Typical chord velocity spread: root=100, 3rd=88, 5th=82, 7th=75
- Sustain pedal goes DOWN 10-30ms BEFORE the chord, not simultaneously
- Sustain pedal UP happens right as or slightly after next chord begins

### Bass Guitar (Finger Style)
- Index and middle finger alternate — index is usually slightly stronger
- Velocity alternation: 95, 88, 97, 85, 93, 87... (not random, alternating)
- Dead notes (muted) fill gaps between main notes at vel 20-40
- String crossing (moving between strings) adds 5-15ms to timing
- Slides: pitch bend over 80-150ms, velocity constant during slide
- Hammer-on: second note QUIETER than first (no new pluck)
- Pull-off: second note slightly LOUDER than hammer-on (snap energy)

### Bass Guitar (Pick Style)
- Downstrokes louder than upstrokes by 8-15 velocity points
- At speed, down-up alternation creates a natural gallop feel
- Pick attack = shorter note length (55-70% of grid) vs finger (70-85%)

### Guitar (Strumming)
- Strum is NOT simultaneous — it's a sweep across strings over 15-50ms
- Downstrum: low strings first (bass note earliest)
- Upstrum: high strings first (treble note earliest)
- Strum speed varies: harder = faster sweep, softer = slower/wider spread
- Muted strums (ghost strums) at vel 25-40 fill rhythmic gaps
- String buzz on hard attacks (vel >110): slight pitch wobble ±5-10 cents

### Drums — The Kick Pedal
- Beater hits slightly after the foot starts moving
- Consistent latency: kick hits are the MOST precisely timed drum element
- Double kick: second hit is 3-5ms later than first (rebound time)
- Heel-up vs heel-down changes velocity range and timing consistency

---

# 4. THE INTERPLAY PRINCIPLE

This is where the real magic lives. Individual part humanization is
less important than HOW PARTS RELATE TO EACH OTHER.

## The Groove is Between Instruments

"Organic" sound comes from the push-pull relationships:
- Kick and bass: nearly locked (within 3-5ms), bass often 1-2ms early
  to compensate for slower attack transient
- Snare and rhythm guitar: on accented beats, they should align
- Hi-hat and bass: can have DIFFERENT timing feels
  (hat pushing forward while bass lays back = creates tension)

## Layer-Specific Timing Personalities

Each instrument should have a CONSISTENT timing offset from the grid:

| Instrument  | Typical Offset    | Character                    |
|-------------|-------------------|------------------------------|
| Kick        | On grid (±3ms)    | The anchor                   |
| Snare       | +5 to +15ms       | Slightly behind = heavy      |
| Hi-hat      | -3 to -8ms        | Slightly ahead = driving     |
| Bass        | Locked to kick    | Within ±3ms of kick position |
| Keys/Guitar | +5 to +15ms       | Laid back, relaxed           |
| Lead melody | Variable          | Pushes and pulls for drama   |

Key insight: these offsets are CONSISTENT. The snare doesn't randomly
push and pull — it ALWAYS drags slightly. That consistency is what
makes it feel like a real player.

## Groove Templates vs. Random Humanization

Groove templates (extracted from real performances) work because they
capture the RELATIONSHIPS between instruments, not just individual
timing. An MPC groove template includes:
- Where each hit falls relative to the grid
- The velocity of each hit
- The PATTERN of push/pull across a bar

This is why DAW "groove extract" features are powerful: they capture
a real player's intentional patterns.

---

# 5. INSTRUMENT-SPECIFIC ORGANIC TECHNIQUES

## Drums: The Accent Map

Instead of random velocity, program a CONSISTENT accent map:

### Standard Rock/Pop (8th note hi-hat)
```
Beat:    1    &    2    &    3    &    4    &
Hat vel: 100  70   90   65   100  70   90   65
Snare:   -    -    120  -    -    -    120  -
Kick:    110  -    -    -    108  -    -    -
```
Pattern: downbeats loud, upbeats soft. Every beat 1 slightly louder
than beat 3.

### Funk/Soul (16th note hi-hat)
```
Step:  1  e  &  a  2  e  &  a  3  e  &  a  4  e  &  a
Hat:  100 50 80 45 95 50 85 48 100 50 80 42 95 55 82 48
```
The "&" is louder than the "e" or "a". This creates the funk pulse.
Ghost snares on the "e" and "a" at vel 25-40.

### J Dilla / Drunk Feel
NOT random timing. Specific technique:
- Kick: quantized or slightly behind (+10-40ms, CONSISTENTLY behind)
- Snare: ahead or behind INDEPENDENTLY of kick
- Hi-hat: its OWN timing feel, separate from kick and snare
- Each element has a different "swing amount" or grid relationship
- Velocity is still intentionally patterned, not random
- The "drunk" feel comes from CONFLICTING timing between layers
  (not from individual sloppiness)

### Metal Double-Kick Realism
- Alternate R-L feet: R=110, L=100, R=112, L=98...
- Velocity slowly decreases over sustained passages (fatigue)
- Timing tightens up at lower velocities (less force = less variation)
- After a fill, the first kick hit is slightly harder (+5-8 vel)

## Bass: Beyond Note-On/Note-Off

The gap between notes matters as much as the note itself:
- Staccato (short, punchy): note length = 40-60% of grid
- Legato (smooth, connected): note length = 95-105% of grid (slight overlap)
- The TRANSITION between legato and staccato creates musical phrases

### Making Bass Breathe
1. Never play at one velocity — even a simple root-note bass line
   should have vel 85-105 range with beat-aligned accents
2. Add dead notes (vel 20-35, length 5-15% of grid) between main notes
3. Slight pitch bend (-10 to -30 cents) on the initial attack of heavy notes
4. Slides between notes: pitch bend ramp over 80-200ms
5. Let notes RING differently — some sustain, some are short and clipped

## Keys/Piano: Chord Realism

### The Rolling Chord
A pianist does NOT hit all notes at exactly the same time.
For a 4-note chord (C-E-G-B):
```
C:  t = 0ms,     vel = 95
E:  t = +8ms,    vel = 88
G:  t = +14ms,   vel = 82
B:  t = +20ms,   vel = 75
```
Each subsequent note is slightly later and slightly softer.
Spread: 15-30ms for gentle playing, 5-15ms for aggressive.

### Sustain Pedal Craft
- Pedal DOWN: 10-30ms BEFORE chord hits (preparation)
- Pedal UP: exactly as or slightly after next chord begins
- Half-pedal: velocity of CC64 at 40-80 (not just 0 or 127)
- Pedal "flutter": in legato passages, brief lift and re-press
  between chords (CC64: 127→40→127 over 50-80ms)

### Velocity Per Register
- Low notes: slightly louder (heavier hammers, need more force)
- High notes: slightly softer (lighter action)
- Middle register: where most expression happens (widest velocity range)

## Strings/Pads: The Expression Curve

### CC1 (Modwheel) vs CC11 (Expression)
- CC1 changes TIMBRE (which sample layer plays: pp, mp, mf, ff)
- CC11 changes VOLUME (scaling the output level)
- Used together: CC1 for phrase shape, CC11 for note-by-note dynamics
- Never keep either at a static value — always moving

### The Swell
Real players crescendo INTO a note, not instantly:
```
Time:   0    50ms  100ms 200ms 500ms 1000ms
CC1:    30   45    60    80    100   110
CC11:   50   60    70    85    95    100
```
This creates the "bloom" that makes strings sound alive.

### Vibrato Onset
Real players add vibrato AFTER the note starts, not from the beginning:
- Delay: 200-500ms after note onset
- Rate: starts slow (3-4Hz) and increases to 5-6Hz
- Depth: starts narrow (±5 cents) and widens to ±15-20 cents
- Program this as pitch bend or use CC1 if the library supports it

---

# 6. THE 808/909 MYTH

Forum wisdom from the Elektronauts community, debunking common myths:

## What People Think
"The 808/909 have magic timing jitter that makes them groove."

## What's Actually True
- The 808's max timing deviation is ~2ms (basically perfect)
- The 909's internal clock is also extremely tight
- The "magic" is NOT in the timing jitter

## What Actually Makes Them Sound Organic

### 1. Analog Sound Interaction
When two kicks are triggered close together on an 808, the analog
circuit's envelope retriggering creates a DIFFERENT SOUND than two
separate hits. The circuit "remembers" the previous hit. This creates
timbral variation that digital drum machines don't naturally produce.

### 2. Velocity = Timbre Change
On analog machines, changing the "accent" doesn't just change volume.
It changes the TIMBRE. Higher accent = brighter, more harmonics,
different envelope shape. This is fundamentally different from
"velocity = volume scaling" on digital systems.

### 3. Designed Interaction
The 808/909 were designed so that drum sounds interact:
- Open hi-hat automatically chokes when closed hi-hat triggers
- Kick's long decay affects how subsequent bass sounds are perceived
- Accent patterns change multiple sounds simultaneously

### 4. The MPC "Swing" Demystified
MPC swing is simply: even-numbered 16th notes are shifted late.
- 50% = no swing (straight)
- ~54% = subtle shuffle
- ~58% = hip-hop sweet spot
- ~67% = triplet feel
There is NO secret sauce. The magic is that the MPC's workflow
encouraged PLAYING drums with dynamic variation, not step-programming
them at uniform velocity.

## Lesson for MIDI Programming
Instead of chasing timing jitter, focus on:
1. Velocity patterns that create accent structures
2. Sound design where velocity changes timbre, not just volume
3. Envelope interactions between overlapping sounds
4. Using swing as a STRUCTURAL tool, not a "humanize" button

---

# 7. EXPRESSION & CONTINUOUS CONTROLLERS

## The CC Map for Realistic MIDI

| CC#  | Name           | Use                                      |
|------|----------------|------------------------------------------|
| CC1  | Modwheel       | Timbre/dynamics layer selection           |
| CC2  | Breath         | Wind instrument dynamics                 |
| CC7  | Volume         | Channel volume (use sparingly)           |
| CC10 | Pan            | Channel panning                          |
| CC11 | Expression     | Note-by-note volume shaping              |
| CC64 | Sustain        | Pedal on/off (piano, strings)            |
| CC71 | Resonance      | Filter resonance (synths)                |
| CC74 | Brightness     | Filter cutoff (synths)                   |

## Key Principle: NEVER Static
Any CC held at a constant value = dead sound.
Even subtle movement (±3-5 from the "target" value) keeps it alive.

### Automating Expression for Phrases
Think in terms of musical sentences:
- Start of phrase: CC11 rises from 60→90 (intake of breath)
- Middle of phrase: CC11 sustains 85-95 (main energy)
- End of phrase: CC11 drops 90→50 (breath release)
- Between phrases: CC11 at 0-30 (silence / rest)

### The "Breath" Trick
For any sustained instrument (strings, brass, pads, organ):
Add a very slow sine LFO to CC11 at rate 0.15-0.3Hz, depth ±5-10.
This simulates the natural "breathing" of a player or ensemble.
Not enough to hear consciously, but the brain notices its absence.

---

# 8. THE ARRANGEMENT BREATHES

## Dynamic Headroom
"If your drums are at velocity 127 from the first bar, there's
nowhere to go." — Every forum thread about this topic.

### The Dynamic Arc
```
Intro:        vel 65-85    (establishing, gentle)
Verse 1:      vel 75-95    (growing)
Pre-chorus:   vel 85-105   (building tension)
Chorus 1:     vel 95-115   (release, energy)
Verse 2:      vel 80-100   (pulled back, not as low as V1)
Chorus 2:     vel 100-120  (bigger than C1)
Bridge:       vel 60-80    (breakdown, contrast)
Final chorus: vel 105-127  (peak, maximum energy)
Outro:        vel 90-110   (resolving, winding down)
```

This is called "dynamic mapping" — planning the energy curve of the
entire song BEFORE programming individual parts.

## Adding/Removing Elements
Real bands don't play every instrument from bar 1 to the end.
- Verse: drums simpler (kick-snare-hat), bass simple, keys sparse
- Chorus: add crash, ride pattern, fuller bass, additional layers
- Bridge: strip back to 1-2 elements
- Use silence as an instrument

## The "Unperfect" Mix
A forum post titled "I Spent Several Hours 'Unperfecting' a Mix":
- Slight volume automation that's not perfectly smooth
- EQ moves that don't snap to exact frequencies
- Reverb tails that vary slightly between sections
- These micro-imperfections prevent "ear fatigue" — the brain stays
  engaged because it's processing subtle changes

---

# 9. PRACTICAL IMPLEMENTATION CHECKLIST

For every MIDI track you program, go through this checklist:

## Before You Start
[ ] What instrument is this? How is it physically played?
[ ] What's the player's skill level / style?
[ ] Where does this instrument sit in the arrangement's energy?
[ ] What's the timing personality? (Pushing, laid-back, locked?)

## Velocity Programming
[ ] Create an accent MAP for the bar (not random)
[ ] Strong beats louder, weak beats softer (HOW MUCH depends on genre)
[ ] Ghost notes at specific velocities (25-45)
[ ] Dynamic arc across sections (verse quieter than chorus)
[ ] Dominant hand/foot velocity offset (+5-8)
[ ] Never max velocity (127) except climactic moments

## Timing
[ ] Set a consistent timing offset for this instrument
[ ] Lock bass to kick (±3ms)
[ ] Hi-hat either ahead or behind (pick one, be consistent)
[ ] Fills: 3-5% tempo push (rushing)
[ ] After fill, first downbeat: 1-5ms late (the "breath")
[ ] Crashes: 3-12ms early
[ ] Add ±2-5ms random variation LAST (not first)

## Note Length / Articulation
[ ] Vary note lengths for musical phrasing
[ ] Staccato passages: 40-60% of grid
[ ] Legato passages: 95-105% overlap
[ ] Dead notes / ghost notes between main hits
[ ] Don't leave gaps unintentionally (or intentionally, for effect)

## Physical Plausibility
[ ] Can a human actually play this? (2 hands, 2 feet max)
[ ] Are there impossible stretches or simultaneous hits?
[ ] Does hand movement between drums leave timing gaps?
[ ] Is there fatigue modeling for sustained fast passages?
[ ] Do chord notes roll (piano) or sweep (guitar)?

## Expression / CCs
[ ] CC1/CC11 moving for all sustained instruments
[ ] Vibrato onset delayed 200-500ms
[ ] Sustain pedal timing correct (down before chord)
[ ] Filter movement for synths (never static)

## Arrangement
[ ] Dynamic headroom planned across song
[ ] Elements added/removed between sections
[ ] At least one moment of relative silence
[ ] Energy builds and releases (not flat-line)

---

# APPENDIX: GOLDEN RULES FROM THE FORUMS

Collected quotes from musicians that capture the essence:

"To get a really good humanized MIDI, you'll need full insight into
the groove and the instrument technique and visualize how a human
would play it." — r/musicproduction

"The biggest improvement is going to come from using better sounds.
Multi-velocity layers and round robins." — StackExchange

"I've found that 2-5% timing humanization does the trick in most
cases. But I write my dynamics by hand." — URM Academy

"Playing everything by hand and NOT quantizing. I now play everything:
bass, drums, chords, lead. Made my music sound mechanic and lifeless
when I quantized everything." — Facebook producer group

"The trick is to divide a bar into quintuplets or septuplets for
non-standard groove feels." — Facebook producer group

"For chords, change the timing of each note, and vary the velocity
of each note — some louder, some quieter. Avoid hitting all notes
at the same time and velocity." — r/edmproduction

"Record the melody with a MIDI keyboard, with the project tempo
turned down, and quantize off." — r/edmproduction

"Groove comes from dynamics and how the arrangement juxtaposes
rhythmic elements, with timing precision being a distant third.
Let's repeat it for emphasis: GROOVE COMES FROM DYNAMICS."
— Roger Linn

"I think 90% of what people love about the 808 or 909 is how the
sound interacts, how you can add accented steps, and how changing
levels often not only changes loudness, but introduces subtle
timbre changes as well. None of this is random."
— Elektronauts forum

"If all your drums are hitting at 127-velocity at the very beginning,
there's no headroom for things to get bigger. Back things off."
— URM Academy

"Use expression! That's probably the best way to make any instrument
sound organic. Even the most synthy of sounds will sound better
with expression." — r/musictheory

---
# END OF ORGANIC SOUND BIBLE
# Next: Translate these principles into code (ensemble_engine parameters)
