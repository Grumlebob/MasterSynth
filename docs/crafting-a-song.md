# Crafting a song

This is the loop for one song: prepare the recording, listen, choreograph, build and check, preview, publish, then
play it on the headset and write down what it felt like. Every command runs from the repository root as
`python -m mastersynth <command>`; add `--help` to any of them.

**Dragostea Din Tei** by JustLookWhoItIs & Sodapie ([Synthriderz #5785](https://synthriderz.com/beatmaps/5785)) is
the first reference for a new chart. Its pendulums, double windmills and fist pumps are what we mean by dancing.
[Reference charts](references.md) lists it and the others, with timestamps worth studying.

## 1. Prepare the recording

Find the tempo and a downbeat first. Tap them in the Synth Riders editor or a DAW: the **anchor** is the time in
seconds of beat 1 of bar 0, usually the first strong downbeat. Then add the song:

```sh
python -m mastersynth new-song song.mp3 --id my-song --artist "Artist" --title "Title" \
    --bpm 128 --anchor 0.52 --cover art.jpg --source https://example.com/the-recording
```

This writes the game's Ogg (`data/audio/my-song.ogg`), a 300 × 300 cover, a track in `data/timing.json`, the beat
analysis, the standout peaks and strong hits in `data/analysis/`, and a starter timeline with one placeholder move
per bar. The starter builds and previews right away, so you can replace it bar by bar.

**Check the grid** before you choreograph anything. `new-song` prints the analysis; open
`data/analysis/<id>-bars.txt` and read the grid-drift lines. Strong kicks and snares should sit on the beat at the
beginning, the middle and the end. Drift means the tempo is slightly off; a jump means an edit in the recording.
Fix the tempo or anchor in both `timing.json` and the timeline, then rerun `python -m mastersynth analyse <id>`.
Add `landmarks` (`{"seconds", "cue"}`) to the track for the major changes, and `grid <id>` prints how the kick and
bass sit against each one.

## 2. Listen before you choreograph

Decide what the player follows in each section: the bass groove, the claps, a sung line or a synth riff. Bookmark
the big changes as timeline `sections`.

- `data/analysis/<id>-bars.txt` is a 16th-note tab per bar: `K` kick, `S` snare or clap, `k` and `s` the soft ones,
  `v` a vocal or mid onset, `h` hi-hat, `.` nothing. A triplet tab follows each bar.
- `python -m mastersynth peaks <id>` lists the **standout peaks**: a shout after a stop, a horn stab, the drop after
  a break. Each needs a target that looks different from its neighbours (see [step 5](#5-build-and-review)).
- `python -m mastersynth changes <id>` lists where the music changes (a voice comes in, the beat stops, the mix gets
  louder) and whether the chart changes with it.

Pick a few **distinctive sounds** that identify the recording and choreograph them before filling in the rhythm.
Compare a repeated hook against its return. Record each checked sound as a `musicalCues` entry with its exact time,
so the build proves the chart answers it ([timeline reference](timeline.md#musical-cues)):

- `hit`: a target within 25 ms. With `"shape": "joined"` it must be a yellow two-hand target, like each sung "beg" in
  Beggin'.
- `rise`: a moving rail that has climbed at least 0.20 units by the cue, for a sound that climbs.
- `dodge`: a side wall within 60 ms plus that hand's target on the open side, for a chanted or stop-time syllable
  that should swing the body, like Too Easy's "easy" echoes.

## 3. Choreograph the hook first

A timeline places named moves on bars. [The move library](moves.md) lists every move with its length, feel, energy
and what it does; `build <id> --fit BAR` lists the larger moves that can replace the one in that bar without a jump.

- **Make a short, repeatable hook** and trace each hand through it against the song. Give it a step or a dip with a
  visible preparation and payoff. Bring it back with a different lead hand, height or ending.
- **Match the music.** A clear drum hit or vocal accent gets a target, a held sound a rail, and a pause carries the
  movement across it. Use fast subdivisions for audible fills and save the biggest gestures for accents that deserve
  a full-body move.
- **Dance figures, not just flow.** Pair after pair of close, rail-less hits with short arm movement is flow. A
  figure is a recognizable move: a pendulum (side, bottom, other side, bottom), a double windmill, a fist pump, arm
  circles. Figures have a target at every turning point, joined by short curved rails.
- **Cross readably.** On a crossover, send the hands to opposite sides at clearly different heights, keep them near
  the centre with one clearly above the other, and give them time to uncross. Every chart needs a crossover with each
  hand taking the upper route. When a stacked pair flips top and bottom, both hands stay in one column.
- **Move the body.** For a strong sway, keep paired targets compact and move their midpoint well to either side, as
  in BLKKK SKKKN HEAD's stomp and rebound. Cue a lean before a wall arrives and keep targets clear of it.
- **Connect the moves.** Follow each hand from its last target or rail tail into its next target, especially across a
  section boundary. Give a wide reversal time to travel. When one hand rides a rail, keep the other hand's accents
  within easy reach, or let the hands trade the rail.
- **Watch for runs.** About three bars of one gesture is a cue to listen for a phrase change and give it a new hand
  path, body action or rhythm. Mirroring alone still feels like a repeat.

**Master difficulty.** Start moving on the first clear musical phrase, but keep true silence open. Songs of 2:30 or
less should be demanding from the opening phrase: put a full-size figure, fast hand exchange or strong side-to-side
step there, with a readable approach into the first big reach. On a quiet opening, let exposed picking, bass or vocal
attacks set the difficulty. Use yellow two-hand targets: `yellow_swing` carries one per beat.

The figure moves are what we want most. `fist_pump`, `seesaw_flap`, `arm_circles`, `butterfly`, `cross_punch`,
`disco_point`, `twin_loop` and `hands_up_wave` all count as figures, as do the rotation runs (`double_windmill`,
`chop_rotation`, the full `pendulum_roll`) and the pendulums (`pendulum`, `scoop_pendulum`, `pendulum_sway`).
Answer a standout peak with `sky_burst`, `floor_slam`, `punch_rise` or `side_land`.

## 4. Let recraft do the heavy lifting (optional)

```sh
python -m mastersynth recraft <id> --dry-run     # the plan and the gates; writes nothing
python -m mastersynth recraft <id>               # rewrite the timeline; commit first, Git keeps the previous one
```

`recraft` reworks a timeline toward the gates and keeps its musical plan. It sets stretch and bounce, answers each
joined cue with a yellow accent and each unanswered peak with a peak accent, places rotation runs and a pendulum
swing over loud steps, and swaps plain pair moves for figures, loudest bars first. Loud openings get figures in their
first 16 seconds. A yellow pass and a strong-hit pass follow; a free hand can get a tap accent on a missed hit, on its
existing path. Each change is rendered and kept only if it adds no flow problem, audit flag or failing gate.

A timeline's `figurePool` replaces the figures it picks from and `figureGoal` sets the figure share, for example the
car moves (`window_arm`, `finger_guns`, `b_boy_cross`, `steering_wheel`) at 50% for a song that should feel gangster. Final timelines and timelines that
waive the figure gates are skipped. On the starter timeline from `new-song`, recraft usually leaves only the
crossovers for you to choreograph. Treat the result as a starting point: review it at song speed and rework by hand
wherever a change doesn't fit the music.

To change one move of a reopened song, let `swap` move its accents with it. Taps and cue answers placed on the
old move's path collide with a new one, so a plain edit of the timeline usually adds flow problems:

```sh
python -m mastersynth swap <id> 45:3 windmill_sway double_windmill --why "Break the chop run"   # first that passes
```

It clears the accents inside the slot (joined cue answers and peak answers stay), taps the strong hits the new move
misses where a free hand passes, and keeps the first candidate, in either mirror direction, that adds no flow
problem, audit flag or failing publish gate. `--dry-run` reports without writing.

## 5. Build and review

```sh
python -m mastersynth build <id>                                # data/dance/<id>.json for the preview
python -m mastersynth build <id> --check-only                   # the review, writing nothing
python -m mastersynth build <id> --check-only --bars 12 16 --cues   # one phrase: band onsets beside the targets
python -m mastersynth build <id> --check-only --bars 12 16 --compare old.timeline.json
python -m mastersynth build <id> --fit 12                       # larger moves that fit bar 12
python -m mastersynth build <id> --output <file>.synth          # every gate, packaged outside Songs/
```

The review prints flow problems (`PROBLEM` lines must go), the opening and each half's travel and side changes, the
two crossovers, every standout peak, the strong-hit coverage and quiet bars that hold too many targets. `--cues`
prints the kick, bass, voice, snare and hat onsets beside the targets, which is the quickest way to put a target on
the audible attack. [Publish checks](gates.md) explains each one.

Two more views help with a hard spot:

- `python -m mastersynth spikes <id>` lists the six seconds that ask the most above the song's own usual level.
- `python -m mastersynth barview <id> 12 16` prints the moves, accents, walls and rendered targets of those bars.

Use `--variant NAME` to try an alternative (`data/dance/<id>-NAME.timeline.json`) with its own preview and a local
export, without touching the main one.

## 6. Preview at song speed

```sh
python -m mastersynth preview
```

The browser player draws each hand's targets and rails against the recording. Play the first entrance, a quiet to
loud transition, a repeated hook and the finish at song speed, and review the first eight seconds next to the
hardest phrase. Fix what reads badly before anyone puts the headset on.

## 7. Publish

```sh
python -m mastersynth build <id> --publish
python -m mastersynth check-packages
```

`--publish` builds the package, runs every gate on the exported ticks, and only then replaces
`Songs/<Artist> - <Title> (Master).synth` and the preview chart. A failure leaves both untouched. `check-packages`
checks the layout the headset needs ([packages](packaging.md)).

A chart that was played and liked as it is can keep a style a gate dislikes: add a `gateWaivers` entry with the gate
and the reason. Only `plain_pair_pct`, `figure_pct`, `yellow_pct`, `same_spot_pct`, `rail_only_pct` and
`strong_hit_pct` can be waived. Too Easy and Water waive some of them.

## 8. Play it and write down what it felt like

Install the package on the headset ([packages](packaging.md)) and play it. Write feedback as
**timestamp → what it felt like → one change to try**, for example `1:04 → hook felt planted → move both hands through
a left-right step on the next chorus pass`. Add it under the song in the [open notes](../songCorrections.md#open-notes).
After a change, replay the changed phrase and the moves just before and after it.

When the feedback is about every song ("pair after pair is flow, not dance"), fix the system: a gate, a move or the
recraft pass, so the next chart gets it too.

## 9. Finalize

Finalizing makes the targets match the music with small corrections only. Keep the moves, their difficulty and the
choreography the player approved.

- **Allowed:** moving a target onto the audible attack; a tap accent on a missed kick, snare or syllable on the free
  hand's existing path; splitting a rail onto a hit; answering a peak with the running figure's own targets
  (`python -m mastersynth reamplify <id> <seconds>`); fixing a target that sits on silence.
- **Not allowed:** swapping whole sections or adding new figure passes.

Publish, then freeze the chart:

```sh
python -m mastersynth mark-final <id> "Played on the headset and liked."
```

A final timeline is skipped by recraft, and `--publish` refuses any change the player would meet: targets, rails,
walls or ducks. Every song in `Songs/` is final. To rework one, the owner reopens it: remove `final` from its
timeline, work through steps 4–9, publish over its package and mark it final again. There are no A/B copies: the
package in `Songs/` is the one to play.
