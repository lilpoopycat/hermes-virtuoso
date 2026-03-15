# RHYTHM SECTION BLUEPRINT
## Building an AI backing band for the solo musician
## Focus: Drums + Keys as the rhythmic foundation

---

# PRODUCT PHILOSOPHY

The target user is a solo musician — a singer, guitarist, saxophonist,
or any lead instrumentalist who needs a BAND behind them.

What they DON'T want:
  - An AI that competes with their melody
  - Lead guitar solos or busy melodic lines
  - A rhythm section that demands attention
  - Something that sounds obviously fake

What they DO want:
  - A tight, responsive-feeling rhythm section
  - Drums that groove and serve the song
  - Keys that provide harmony and rhythm without stepping on the lead
  - A backing band that makes THEM sound better
  - Easy genre/style selection that "just works"

The golden rule: THE RHYTHM SECTION EXISTS TO MAKE THE SOLOIST SHINE.

---

# TABLE OF CONTENTS
1. The Rhythm Section's Job
2. Drums: The Foundation
3. Keys: The Harmonic Rhythm
4. Bass: The Bridge (Context Layer)
5. How Drums and Keys Lock Together
6. Leaving Space for the Human
7. Genre-Specific Rhythm Section Patterns
8. Song Structure Templates
9. Dynamic Following
10. Implementation Architecture

---

# 1. THE RHYTHM SECTION'S JOB

## The Three Functions

### 1. TIME — Establishing and maintaining the pulse
- The drummer is the timekeeper
- Everyone else locks to the drums
- Tempo stability is non-negotiable for a backing track
- Slight tempo variations (±1-2 BPM) can be programmed for feel
  but the track must be reliable enough to play along with

### 2. HARMONY — Providing the chord structure
- Keys define what chords are happening
- The bassist reinforces chord roots and movement
- Together they create the harmonic roadmap the soloist navigates

### 3. ENERGY — Driving the dynamics of the song
- The rhythm section controls whether a section feels big or small
- Verse = pulled back, chorus = pushed forward
- The ARRANGEMENT of the rhythm section IS the arrangement of the song

## The Serving Mindset

From a session musician forum:
"If you can't hear the singer, play softer."
"Comping means complementing — fill between vocal phrases, NOT over them."
"A good rhythm section listens. The best ones anticipate."

This translates to AI programming as:
- Default to LESS, not more
- Leave frequency and rhythmic space for the lead
- Match the energy of the song section, don't impose your own
- Fills and flourishes happen BETWEEN phrases, not during them

---

# 2. DRUMS: THE FOUNDATION

## Core Principle: Less Is More (Until It's Time For More)

A beginner drummer plays too many notes. A session drummer plays
exactly what the song needs. Our AI drums should sound like a
session drummer, not a showoff.

## The Essential Drum Kit Elements

### Kick (Bass Drum)
- THE foundation. Defines the pulse with the bass.
- In most genres: beats 1 and 3 (or variations)
- The kick is FELT more than heard — it's the chest-thump
- Velocity: 85-115 for normal playing, 120+ for accents
- Keep it simple. Extra kick hits should have musical purpose.

### Snare
- THE backbeat. Beats 2 and 4 in most Western music.
- This is the most "visible" drum sound — it cuts through everything
- Ghost notes (vel 25-45) between backbeats create groove
- The snare's relationship to beat 2/4 defines the song's feel:
  - On the beat = straight, driving
  - Slightly behind = heavy, laid-back
  - Slightly ahead = urgent, pushing

### Hi-Hat
- THE rhythmic subdivision. 8ths, 16ths, or patterns thereof.
- The hi-hat is where most of the "feel" lives
- Open vs closed hi-hat creates dynamics without volume change
- Velocity patterns on the hi-hat define the groove's character
- Most common: downbeats louder, offbeats quieter

### Ride Cymbal
- Alternative to hi-hat for sustained, flowing sections
- Bell hits for accents (louder, brighter)
- Bow hits for steady rhythm (softer, washier)
- Common switch: hi-hat in verse, ride in chorus

### Crash Cymbal
- Marks section transitions (beginning of chorus, end of fill)
- NEVER overuse. 1-2 per section maximum for most genres.
- Almost always on beat 1 of a new section
- Often with a kick hit underneath for impact

### Toms
- Used primarily in FILLS, not in the groove
- Fill = transition from one section to another
- 1-2 bar fills maximum, usually at end of 4 or 8-bar phrase
- Keep fills short and musical — they serve the transition

## Genre-Essential Drum Patterns

### Pop/Rock Standard (100-130 BPM)
```
     1  &  2  &  3  &  4  &
Kick: X  .  .  .  X  .  .  .    (beats 1 and 3)
Snr:  .  .  X  .  .  .  X  .    (beats 2 and 4)
Hat:  X  X  X  X  X  X  X  X    (straight 8ths)
```
Variations:
- Add kick on the "& of 4" for anticipation
- Open hi-hat on "&" of beats for more energy
- Ghost snare on "e" and "a" for groove

### Pop Ballad (60-80 BPM)
```
     1  &  2  &  3  &  4  &
Kick: X  .  .  .  .  .  X  .
Snr:  .  .  X  .  .  .  .  X    (cross-stick, vel 70-90)
Hat:  .  X  .  X  .  X  .  X    (offbeat 8ths, soft)
```
- Use cross-stick (rim click) instead of full snare
- Hi-hat very soft (vel 50-70) or use shaker
- Less is more — the voice needs ALL the space

### Funk (95-115 BPM)
```
     1  e  &  a  2  e  &  a  3  e  &  a  4  e  &  a
Kick: X  .  .  .  .  .  X  .  .  .  X  .  .  .  .  .
Snr:  .  .  .  .  X  .  .  .  g  .  .  .  X  .  .  g
Hat:  X  .  X  .  X  .  X  .  X  .  X  .  X  .  X  .
```
g = ghost note (vel 25-40)
- 16th note hi-hats with strong accent pattern
- Ghost notes are ESSENTIAL — they make it funky
- Kick is syncopated (not just 1 and 3)

### Soul/R&B (70-100 BPM)
```
     1  e  &  a  2  e  &  a  3  e  &  a  4  e  &  a
Kick: X  .  .  .  .  .  .  X  .  .  X  .  .  .  .  .
Snr:  .  .  .  .  X  .  .  .  .  .  .  g  X  .  g  .
Hat:  X  .  X  .  X  .  X  .  X  .  X  .  X  .  X  .
```
- Laid-back timing (snare +10-20ms behind grid)
- Ghost notes essential for that silky feel
- Kick pattern follows the bass line closely
- Swing: 54-62%

### Country (100-140 BPM)
```
     1  &  2  &  3  &  4  &
Kick: X  .  .  .  X  .  .  .
Snr:  .  .  X  .  .  .  X  .
Hat:  X  X  X  X  X  X  X  X    (or ride)
```
- Very straight, minimal syncopation
- Ride cymbal common (open, bright)
- Train beat variation: kick on every beat, snare on 2/4
- Brush variation for slow country/ballads

### Jazz Swing (120-200 BPM)
```
Ride: DING  .  DING-a  DING  .  DING-a
      (1)      (2) &a  (3)      (4) &a
Hat:  X on beats 2 and 4 (foot pedal, soft)
Kick: feathered on all 4 beats (vel 30-50, barely audible)
Snr:  comping — irregular accents responding to soloist
```
- Ride cymbal IS the groove (not hi-hat)
- Kick drum "feathered" = extremely soft on all 4 beats
- Snare is used for comping, not backbeat
- This is the hardest pattern to program convincingly

### Blues (60-120 BPM)
```
     1  &  2  &  3  &  4  &
Kick: X  .  .  .  X  .  .  X
Snr:  .  .  X  .  .  .  X  .
Hat:  X  X  X  X  X  X  X  X
```
- Shuffle feel (swing 58-66%)
- Simple and solid — the groove serves the 12-bar structure
- Cross-stick common in quieter sections
- Ride switch for louder sections

### Reggae (70-90 BPM)
```
     1  &  2  &  3  &  4  &
Kick: .  .  .  X  .  .  .  X    (on the "&" — the "one drop")
Snr:  .  .  .  X  .  .  .  X    (with kick, or on 3)
Hat:  X  X  X  X  X  X  X  X
```
- The "one drop": kick and snare on beat 3 (or "& of 2" and "& of 4")
- Emphasis is OFF the downbeat — this is what makes it reggae
- Cross-stick or rimshot on snare
- Hi-hat is steady but soft

### Latin (Bossa Nova, 120-145 BPM)
```
     1  e  &  a  2  e  &  a  3  e  &  a  4  e  &  a
Kick: X  .  .  .  .  .  X  .  .  .  X  .  .  .  .  .
Snr:  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .
Xstk: .  .  X  .  .  .  X  .  .  .  X  .  .  .  X  .
Hat:  X  .  X  .  X  .  X  .  X  .  X  .  X  .  X  .
```
- Cross-stick or rim replaces snare
- Based on clave patterns (son clave, rumba clave)
- Brush or light stick work
- The feel is gentle and flowing

### Electronic/Dance (120-130 BPM)
```
     1  &  2  &  3  &  4  &
Kick: X  .  .  .  X  .  .  .    (four on the floor)
Snr:  .  .  X  .  .  .  X  .    (or clap)
Hat:  .  X  .  X  .  X  .  X    (offbeat 8ths)
```
- Four-on-the-floor kick is non-negotiable for house/dance
- Offbeat hi-hats or open hats create the drive
- Quantized to grid — this is an aesthetic choice, not laziness
- For a solo musician doing electronic-influenced pop, this
  provides a solid foundation they can sing/play over

## Fills: The Art of Transition

### Fill Placement Rules
1. End of every 4-bar phrase: small fill (1-2 beats)
2. End of every 8-bar phrase: medium fill (1 bar)
3. Section transitions: larger fill (1-2 bars)
4. NEVER in the middle of a phrase
5. Fill complexity should match song energy level

### Fill Principles
- Start from hi-hat/snare territory, descend through toms
- Crescendo: start at current velocity, build to 115-127 by the crash
- End on beat 1 of next section with a CRASH + KICK
- The fill SETS UP the next section — it's a launchpad, not a solo
- Verse fills: simple (snare + one tom)
- Chorus fills: bigger (full kit)
- Keep fills predictable-ish — the soloist is counting bars

---

# 3. KEYS: THE HARMONIC RHYTHM

## The Two Roles of Keyboard in a Rhythm Section

### Role 1: Rhythmic Comping (the "guitar strum" equivalent)
Playing chords in a rhythmic pattern that reinforces the groove.
This is the PRIMARY role for backing a solo musician.

### Role 2: Pad/Sustained Harmony
Holding chords as sustained tones to fill harmonic space.
Used in ballads, ambient sections, or under busy passages.

## Comping Principles

### The #1 Rule: Don't Step On The Melody
- Stay in the MID register (C3-C5) — melody lives higher or lower
- When the vocalist is singing, SIMPLIFY
- When the vocalist pauses, you can FILL
- Think: "I am the bed the melody lies on"

### Rhythmic Comping Patterns

#### Straight 8ths (Pop/Rock)
```
Beat: 1  &  2  &  3  &  4  &
Keys: X  .  X  .  X  .  X  .    (quarter notes)
 or:  X  X  X  X  X  X  X  X    (8th notes, lighter)
```

#### Offbeat Chop (Reggae/Ska)
```
Beat: 1  &  2  &  3  &  4  &
Keys: .  X  .  X  .  X  .  X    (offbeats only — "the skank")
```

#### Syncopated (Funk/Soul)
```
Beat: 1  e  &  a  2  e  &  a  3  e  &  a  4  e  &  a
Keys: X  .  .  X  .  .  X  .  .  X  .  .  X  .  .  X
```
Hits on 1, "a of 1", "&" of 2, "a of 3", 4, "a of 4"
— syncopation creates that rhythmic push-pull

#### Ballad Arpeggiated
```
Beat: 1     2     3     4
Keys: root  3rd   5th   octave  (arpeggiated upward)
```
Or broken chord patterns — each beat gets one note of the chord.

#### Gospel/Neo-Soul
```
Beat: 1  e  &  a  2  e  &  a  3  e  &  a  4  e  &  a
Keys: X  .  .  .  .  .  X  .  .  .  .  X  .  .  X  .
```
Sparse, but each hit is a RICH voicing (9ths, 11ths, 13ths).
The space between hits is as important as the hits themselves.

## Voicing Guidelines by Genre

### Pop
- Simple triads and sus2/sus4
- Root position or first inversion
- Right hand: C4-C5 range
- Left hand: root or root+5th in C2-C3
- Keep it clean and uncluttered

### Rock
- Power voicings (root+5th) or simple triads
- Can double the root in octaves for power
- Left hand: single notes or octaves
- Right hand: triads in C3-C5

### Soul/R&B
- Extended chords: 7ths, 9ths, add11
- Rootless voicings (bass player handles the root)
- Right hand: 3rd-7th-9th cluster in C4-C5
- Left hand: 7th and 3rd in C3-C4, or root+7th
- Rhodes/Wurlitzer tone is genre-standard

### Jazz
- Rootless voicings ESSENTIAL (bass has the root)
- Shell voicings: 3rd and 7th only (minimum information)
- Left hand: 3rd-7th or 7th-3rd (voice leading!)
- Right hand: extensions (9th, 11th, 13th) in C4-C5
- NEVER play root in left hand when bass is present

### Country
- Simple triads, open voicings
- Honky-tonk piano: slightly detuned, bright
- Walking bass in left hand if no bass player
- Right hand: triads with occasional grace notes

### Blues
- Dominant 7th chords are THE sound
- Left hand: root+7th shuffle pattern
- Right hand: chord stabs on 2 and 4, or fills between vocal phrases
- Trills and grace notes for flavor

### Gospel
- Rich extended chords (9ths, 11ths, 13ths, altered dominants)
- Voice leading between chords is paramount
- Left hand: roots and bass movement
- Right hand: thick voicings in C4-C5
- Runs and fills between vocal phrases

## The Sustain Pedal as Rhythm

The sustain pedal is effectively a fourth limb for pianists:
- Press BEFORE chord change (10-30ms early)
- Release as or just after new chord begins
- "Pumping" the pedal creates rhythmic articulation
- Half-pedal for sustained but controlled sound
- No pedal at all for staccato, percussive comping

## Keyboard Sounds and When to Use Them

| Sound          | Best For                     | Character              |
|----------------|------------------------------|------------------------|
| Acoustic Piano | Pop, rock, ballads, jazz     | Versatile, cuts through|
| Rhodes         | Soul, R&B, neo-soul, jazz    | Warm, mellow, smooth   |
| Wurlitzer      | Soul, rock, blues            | Gritty, lo-fi warmth   |
| Organ (B3)     | Blues, gospel, rock, soul    | Sustained, powerful    |
| Clav (D6)      | Funk, soul                   | Percussive, rhythmic   |
| Synth Pad      | Pop, electronic, ambient     | Smooth, background     |
| Electric Piano | Pop, R&B, lo-fi              | Modern, clean          |

---

# 4. BASS: THE BRIDGE (Context Layer)

While bass is not our primary output instrument, understanding
its role is CRITICAL because:
1. The bass connects drums to keys harmonically
2. When we generate drums + keys, we need to leave bass space
3. A solo musician might play bass, or might need it generated

## Bass Fundamentals for Rhythm Section Context

### Bass Locks to Kick
- The most fundamental relationship in ALL popular music
- Bass note onsets should coincide with kick drum hits (±5ms)
- When kick plays, bass plays. When kick rests, bass can move.
- This creates the "pocket" that everything else sits in.

### Bass Provides Root Motion
- Bass plays the ROOT of the chord on beat 1
- Between chord roots, bass CONNECTS with scale-wise movement
- The walking bass line: root → passing tone → next root
- Simple bass: just root notes on beats 1 and 3

### Frequency Partnership
- Bass: 40-200Hz (fundamentals)
- Kick: 50-80Hz (fundamental) + 3-5kHz (beater click)
- Keys: 200Hz-5kHz (body and presence)
- Lead/Vocals: 200Hz-8kHz (body, presence, air)
- BASS AND KICK share the low end — they must be managed together

---

# 5. HOW DRUMS AND KEYS LOCK TOGETHER

## The Rhythmic Handshake

When drums and keys play well together, they create a single
unified "groove object" that the listener perceives as ONE thing.

### Kick + Left-Hand Bass Note
These should align. When the kick hits beat 1, the keyboard's
left hand should land the root on beat 1.

### Snare + Right-Hand Chord Accent
In funk/soul, the keys often accent on the same beat as the snare.
In rock/pop, the keys can play AROUND the snare (before or after).

### Hi-Hat + Keyboard Rhythm
The subdivision should match or complement:
- 8th note hi-hats → keys can play quarters or 8ths
- 16th note hi-hats → keys can play 8ths or syncopated 16ths
- Keys should NOT play exactly the same rhythm as hi-hat
  (creates monotony) — offset by one subdivision for interest

## The "One Mind" Principle

From jazz rhythm section pedagogy:
"The rhythm section should sound like ONE instrument with
many timbres, not three instruments doing their own thing."

How to achieve this:
1. Drums and keys accent the SAME structural beats
2. Dynamics rise and fall TOGETHER across sections
3. When one is busy, the other simplifies
4. Fills don't happen simultaneously (drums fill when keys sustain,
   keys fill when drums hold the groove)

## Conversation, Not Monologue

The best rhythm sections have a "call and response" dynamic:
- Drums play a fill → keys respond with a chord stab
- Keys play a rhythmic figure → drums accent to match
- In our AI context: we can model this as complementary patterns
  where activity in one layer corresponds to space in the other

---

# 6. LEAVING SPACE FOR THE HUMAN

This is the MOST IMPORTANT section for our product.

## Frequency Space

### Where the Lead Lives
| Lead Instrument | Primary Frequency Range | Keys Should Avoid        |
|-----------------|------------------------|--------------------------|
| Male vocals     | 100-500Hz (body)       | 150-400Hz (reduce keys)  |
| Female vocals   | 200-800Hz (body)       | 250-600Hz (reduce keys)  |
| Electric guitar | 200Hz-5kHz             | 500Hz-3kHz (careful!)    |
| Acoustic guitar | 100Hz-5kHz             | 200Hz-2kHz               |
| Saxophone       | 200Hz-4kHz             | 300Hz-2kHz               |
| Trumpet         | 300Hz-6kHz             | 400Hz-3kHz               |
| Violin          | 200Hz-8kHz             | 500Hz-4kHz               |
| Flute           | 300Hz-8kHz             | 500Hz-4kHz               |

### How Keys Should Respond
- When the lead is in the mid-range: keys go LOW (left hand)
  or HIGH (sparse right hand above C5)
- When the lead goes high: keys fill the midrange
- When the lead rests: keys can be more present
- Always: keys should be 6-12dB BELOW the lead in perceived loudness

## Rhythmic Space

### The Golden Rule of Comping
"Fill the holes. Stay out of the melody's way."

Practically:
- When vocalist is singing: simple sustained chords or very sparse rhythm
- When vocalist pauses (between phrases): chord stabs, fills, movement
- The 2-4 second gaps between vocal phrases are YOUR moment
- Think of it like a conversation: speak when they're not speaking

### How to Implement This
If the system knows the vocal melody or phrase structure:
1. During vocal phrases: keys sustain or play simple pad
2. Between vocal phrases: keys play rhythmic fills or ornaments
3. During vocal held notes: keys can add subtle movement
4. During vocal rest: keys and drums can be more active

If the system DOESN'T know the melody:
1. Default to SPARSE comping (leave room by default)
2. Stronger rhythmic activity every 4-8 bars (natural phrase breaks)
3. Always leave the frequency range above C5 relatively empty
4. Keep dynamics moderate (mezzo-piano to mezzo-forte)

## Dynamic Space

### The Energy Budget
Think of the total available energy (0-100%) as a budget:
- Drums get: 30-40%
- Bass gets: 20-25%
- Keys get: 15-20%
- Lead/Vocals get: 25-35%

If drums are at 40% and keys are at 20%, that leaves 40% for
the lead. If BOTH are maxed out, the lead has nowhere to live.

### Section-Based Dynamic Allocation
```
Section      Drums   Keys   Lead Space
Intro        30%     15%    55% (mostly empty, anticipation)
Verse        35%     20%    45% (solid but restrained)
Pre-chorus   40%     25%    35% (building, getting fuller)
Chorus       45%     30%    25% (BUT lead is also louder here)
Bridge       20%     25%    55% (stripped back, intimate)
Outro        35%     20%    45% (resolving, winding down)
```

---

# 7. GENRE-SPECIFIC RHYTHM SECTION PATTERNS

## Pop (100-130 BPM)
- Drums: straight 8th hat, kick on 1/3, snare on 2/4
- Keys: quarter note or 8th note chords, simple voicings
- Relationship: keys accent with snare on 2 and 4
- Space: wide open for vocals, keys in C3-C4 range
- Fills: short (1-2 beats), every 8 bars

## Rock (110-140 BPM)
- Drums: driving 8ths, harder velocity, more crash accents
- Keys: power chords or sustained organ/piano
- Relationship: both drive hard together, unified energy
- Space: keys fill lower/upper register, middle for guitar/vocals
- Fills: bigger, more toms, every 4-8 bars

## Blues (60-120 BPM, shuffle)
- Drums: shuffle feel (swing 58-66%), brushes for slow blues
- Keys: left-hand shuffle bass pattern + right-hand chord stabs
- Relationship: triplet feel must be MATCHED between drums and keys
- Space: lots of room for guitar solos and vocal expression
- Fills: minimal, let the music breathe

## Jazz (120-200 BPM, swing)
- Drums: ride cymbal pattern, brushes for ballads, sparse comping
- Keys: rootless voicings, sparse comping, respond to soloist
- Relationship: both are COMPING — listening and responding
- Space: maximum space for soloist, minimum from rhythm section
- Fills: none in the traditional sense — just responsive accents

## Soul/R&B (70-100 BPM)
- Drums: 16th hat, ghost notes, laid-back snare, deep kick
- Keys: Rhodes, syncopated comping, rich voicings
- Relationship: keys syncopate AROUND the drum accents
- Space: very important — vocal is king, everything else is silk
- Fills: tasteful, melodic (piano runs between vocal phrases)

## Funk (95-115 BPM)
- Drums: 16th hat with heavy accent pattern, syncopated kick
- Keys: clavinet or organ, tight rhythmic chops
- Relationship: keys and drums play complementary 16th patterns
- Space: "the one" (beat 1) is where everything converges
- Fills: short, percussive, rhythmic (not melodic)

## Country (100-140 BPM)
- Drums: simple and steady, ride cymbal, train beat variations
- Keys: piano with walking bass in left hand, simple right hand
- Relationship: straightforward, no surprises
- Space: huge amounts of space for vocals and acoustic guitar
- Fills: simple snare rolls, very tasteful

## Gospel (80-130 BPM)
- Drums: complex hi-hat patterns, dynamic ghost notes, active
- Keys: rich extended voicings, runs between phrases, active comping
- Relationship: drums and keys have an active conversation
- Space: vocals are still king, but the rhythm section is more active
  than in other genres — it's part of the worship energy
- Fills: elaborate drum fills and piano runs

## Reggae (70-90 BPM)
- Drums: one-drop pattern, rim click, steady hi-hat
- Keys: offbeat "skank" chops — the defining rhythm
- Relationship: kick/snare on 3 or "&"s, keys on ALL offbeats
- Space: lots of room, the bass is the melodic instrument
- Fills: rare, mostly cymbal accents

## Latin (Bossa 120-145, Salsa 150-250 BPM)
- Drums: clave-based patterns, cross-stick, brushes for bossa
- Keys: montuno patterns (repeated rhythmic-melodic figures)
- Relationship: everything relates to the CLAVE
- Space: structured around the clave, lead sings/plays in between
- Fills: timbale fills, not traditional drum fills

---

# 8. SONG STRUCTURE TEMPLATES

## Standard Pop/Rock (3-4 minutes)
```
[Intro]     4-8 bars   Keys alone or keys + light drums
[Verse 1]   8-16 bars  Full rhythm section, restrained
[Pre-Ch]    4-8 bars   Build (add elements, raise dynamics)
[Chorus 1]  8-16 bars  Full energy, crashes on transitions
[Verse 2]   8-16 bars  Same as V1 but slightly more active
[Pre-Ch]    4-8 bars   Build again
[Chorus 2]  8-16 bars  Bigger than C1 (additional layers)
[Bridge]    8 bars     Stripped back (maybe just keys, or new feel)
[Chorus 3]  8-16 bars  Biggest — peak energy
[Outro]     4-8 bars   Wind down, or abrupt end
```

## Blues/Jazz Standard (varies)
```
[Head]      12/16/32 bars  State the melody with full rhythm section
[Solo 1]    12/16/32 bars  Rhythm section comps behind soloist
[Solo 2]    12/16/32 bars  Optional second solo
[Head out]  12/16/32 bars  Return to melody, ending
```

## Ballad (4-5 minutes)
```
[Intro]     4-8 bars   Piano alone, maybe with light strings
[Verse 1]   8-16 bars  Piano + very light percussion (or none)
[Verse 2]   8-16 bars  Add light drums (cross-stick, brushes)
[Chorus 1]  8-16 bars  Full (but gentle) rhythm section
[Verse 3]   8-16 bars  Pull back slightly
[Chorus 2]  8-16 bars  Build bigger
[Bridge]    8 bars     Emotional peak or quiet moment
[Chorus 3]  8-16 bars  Full power, open hi-hat, crashes
[Outro]     4-8 bars   Return to piano alone
```

## What Changes Between Sections

| Element        | Verse         | Pre-Chorus    | Chorus       | Bridge       |
|----------------|---------------|---------------|--------------|--------------|
| Kick pattern   | Simple        | Busier        | Driving      | Half-time    |
| Snare          | Cross-stick   | Backbeat      | Full snare   | Sparse       |
| Hi-hat         | Closed 8ths   | Closed 16ths  | Open 8ths    | Ride/nothing |
| Cymbal crashes | None          | Into chorus   | Section start| Minimal      |
| Key voicing    | Sparse        | Building      | Full chords  | Simple/new   |
| Key rhythm     | Sustained     | More active   | Driving      | Arpeggiated  |
| Dynamic (vel)  | 70-90         | 85-105        | 95-120       | 60-85        |

---

# 9. DYNAMIC FOLLOWING

## The Core Challenge for AI Backing

In a real band, the rhythm section RESPONDS to the lead player.
When the singer gets intense, the band follows. When the singer
pulls back, the band pulls back.

For an AI backing track, we have two modes:

### Pre-Generated Mode (static backing track)
The arrangement is fixed. The soloist adapts to the track.
- Dynamics are pre-programmed following a standard song arc
- Section markers are defined in advance
- The soloist must follow the arrangement

### Live-Responsive Mode (future, interactive)
The AI listens to the lead player and adapts.
- Detect dynamics of incoming audio → match rhythm section energy
- Detect tempo of incoming audio → adjust (or maintain steady tempo)
- Detect phrase endings → insert fills at appropriate moments
- This is the dream state — requires real-time audio analysis

## For Pre-Generated Mode: Design Principles

1. Follow the standard dynamic arc for the genre
2. Leave clear 2-4 bar intros before each section for the soloist
3. Put fills at predictable phrase boundaries (every 4 or 8 bars)
4. Include count-in or metronome click option
5. Provide stems (drums separate from keys) so the user can mix

---

# 10. IMPLEMENTATION ARCHITECTURE

## Minimum Viable Rhythm Section

For each supported genre, we need:

### Drum Engine Requirements
- Beat patterns: verse, chorus, bridge variants per genre
- Fill library: small, medium, large fills per genre
- Dynamic scaling: velocity multiplier per section (0.6-1.0)
- Swing amount: per-genre default (50% for rock, 58% for soul, etc.)
- Humanization: per the Organic Sound Bible rules
  (intentional accent map + small random variation)

### Keys Engine Requirements
- Chord input: user provides chord progression
- Voicing engine: select voicings appropriate to genre
- Comping patterns: rhythmic pattern library per genre
- Dynamic following: match the drum section's energy level
- Sound selection: appropriate keyboard sound per genre

### Output Format
- MIDI file (so users can load into ANY DAW and customize)
- Audio stems (drums.wav, keys.wav, master_mix.wav)
- Tempo-locked with click track option
- Standard song section markers (via MIDI markers or filename)

## Configuration Interface (for the solo musician)

The user needs to specify:
1. Genre/style (dropdown or description)
2. Tempo (BPM)
3. Chord progression (chord symbols: Am - F - C - G)
4. Song structure (verse, chorus, bridge sections)
5. Feel/energy level (low, medium, high per section)

That's it. Everything else should be intelligent defaults.

## Priority Order for Development

1. DRUMS FIRST — get the groove right
   - Start with 4-5 core genres (pop, rock, blues, funk, soul)
   - Implement accent maps from Organic Sound Bible
   - Implement fills at phrase boundaries
   - Implement section dynamics

2. KEYS SECOND — add harmonic support
   - Chord voicing engine (user inputs chords, engine voices them)
   - Comping pattern library per genre
   - Lock timing to drum groove
   - Dynamic following

3. BASS THIRD — complete the picture
   - Root notes locked to kick pattern
   - Simple scale-wise connecting movement
   - Genre-appropriate articulation

4. INTEGRATION — make them play together
   - The "one mind" synchronization
   - Fill coordination (drums fill, keys sustain, and vice versa)
   - Dynamic arc coordination across sections

---

# APPENDIX A: BACKING TRACK STEMS GUIDE

What professional backing tracks typically include:

## Minimal Setup (solo performer + phone/tablet)
- Single stereo mix of the full rhythm section
- Click track on separate channel (for IEM)

## Standard Setup (3-5 stems)
1. Drums (stereo)
2. Bass (mono)
3. Keys/Pads (stereo)
4. Click track (mono, for performer only)
5. Guide melody (optional, for reference)

## Full Setup (stem mixing)
1. Kick
2. Snare
3. Overheads (hi-hat, cymbals)
4. Toms
5. Bass
6. Keys Left Hand
7. Keys Right Hand
8. Click

## Key Insights from Live Sound Engineers
- "For solo artists with backing tracks, simplicity wins.
   One good stereo track is often totally fine if it's mixed well."
- "The sweet spot is 3-5 stems max, not as many as possible."
- "Low frequency instruments don't need to be stereo.
   In a live venue, stereo low frequency sounds can be problematic."

---

# APPENDIX B: QUICK REFERENCE — WHAT NOT TO DO

Common AI backing track mistakes to avoid:

1. TOO BUSY — playing too many notes, not leaving space
2. TOO LOUD — rhythm section overpowering the lead
3. TOO PERFECT — no dynamic variation, no groove
4. TOO RANDOM — humanization without intentional patterns
5. WRONG GENRE — country drums behind a jazz standard
6. NO ARC — same energy from start to finish
7. BAD FILLS — fills in the middle of phrases, not at boundaries
8. FREQUENCY CLASH — keys sitting right on top of the vocal range
9. NO BREATHING ROOM — every beat filled with activity
10. IGNORING THE ONE — beat 1 of each bar should be the anchor

---

# END OF RHYTHM SECTION BLUEPRINT
# Reference documents:
#   - MUSIC_PRODUCTION_BIBLE.md (technique reference)
#   - ORGANIC_SOUND_BIBLE.md (making it sound human)
#   - This document (product-focused rhythm section design)
