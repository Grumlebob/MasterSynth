# Timeline reference

A song's chart is written in `data/dance/<id>.timeline.json`. `build` turns it into `data/dance/<id>.json` (the
preview chart, in absolute seconds), and `build --publish` packages that into `Songs/`.

## Positions and coordinates

- **Time** is musical: `"bar"` counts four-beat bars from the anchor (bar 0 starts at `anchor` seconds; negative bars
  come before it) and `"beat"` runs from 1 to 4.99, fractions allowed (`2.5` is the "and" of beat 2). `beat`
  defaults to 1.
- **Places** are editor grid steps: `gx` from −6 (left) to 6 (right), `gy` from −4 (low) to 5 (high); one step is
  0.1367 game units. Sides sit at ±3 to ±5, the shoulders at rows 0–1, overhead at rows 4–5, low at −3.
- **Hands** are `"left"`, `"right"` or `"both"` (one yellow two-hand target).

## Example

```json
{
 "videoId": "my-song",
 "bpm": 128,
 "anchor": 0.52,
 "feel": "straight",
 "stretch": 1.33,
 "bounce": 2.5,
 "sections": [{"bar": 0, "name": "Intro"}, {"bar": 8, "name": "First chorus"}],
 "moves": [
  {"bar": 0, "move": "sweep_exchange"},
  {"bar": 1, "move": "pendulum", "repeat": 2, "why": "the synth swings left and right"},
  {"bar": 3, "move": "double_windmill", "mirror": true},
  {"bar": 5, "beat": 3, "move": "sky_burst", "skip": [0.5]}
 ],
 "accents": [{"bar": 4, "beat": 2.5, "hand": "right", "gx": 3, "gy": 4}],
 "musicalCues": [{"name": "Vocal shout", "time": 18.204, "hand": "right", "kind": "hit", "minY": 0.3}],
 "walls": [{"bar": 7, "beat": 4, "side": "left"}]
}
```

## Song settings

| Field | Default | Meaning |
| --- | --- | --- |
| `videoId` | required | The id in `data/timing.json`. |
| `bpm`, `anchor` | required | The grid: tempo and the seconds of bar 0, beat 1. The beat analysis must use the same grid. |
| `feel` | none | `"straight"` or `"triplet"`; moves of the other feel are refused (`any` moves always fit). Text after a `:` is a note. |
| `stretch` | 1 | Scales move heights: 1.33 turns rows −3…3 into −4…4. |
| `widen` | 1 | Pushes columns beyond two from centre outward: 1.5 turns 3, 4, 5 into 3.5, 5, 6. Crossings near centre keep their width. |
| `bounce`, `bouncePeriod` | 0, 1 | Bends every rail of half a beat or more into scoops of `bounce` grid steps, once per `bouncePeriod` beats, like the bounces in Dragostea's rails. Halved, then dropped, where it would bring the hands within 0.25 units or push a rail past 4.8 units/s. Moves marked `shaped` keep their own rails. |
| `useMoveWalls` | true | Keep the walls that moves carry. An entry's `"walls": true` keeps them for that move alone. |
| `useCrouchWalls` | false | Package the ducks (crouch walls) that moves and `crouches` carry. `build --crouches` overrides it. |
| `straightenFlips` | true | Line up stacked pairs that swap top and bottom within two beats into one column. Set false only to rebuild an export from before 2026-12-09 exactly. |
| `movementProfile` | `"balanced"` | `"phrase-led"` turns the crossing and weight-swap minimums into review notes; travel still needs 1.30 units/s. |
| `finishSeconds` | none | No target or rail may run past this time. |
| `title` | the track's | A variant's own song title. |
| `figurePool`, `figureGoal` | recraft's lists, 16.5% (25% for songs of 2:30 or less) | The figures `recraft` picks from, and the share of two-beat windows it aims to fill with figures. |
| `final` | none | `{"date", "reason"}`: the chart is frozen. Set it with `mark-final`. |
| `status`, `why` | none | Free notes for people; the tools ignore them. |

## Moves

`moves` is the chart. Each entry places one move from the [library](moves.md) and may not overlap the previous one.

| Field | Meaning |
| --- | --- |
| `bar`, `beat` | Where the move starts. |
| `move` | The move's name. |
| `repeat` | Play it this many times back to back. |
| `mirror` | Swap hands and sides. |
| `alternate` | Mirror every other repeat. Defaults to true for moves whose `follow` is `mirror`, and must stay false for `same`. |
| `vflip`, `lift`, `shift` | Flip it upside down, raise it by `lift` grid rows, move it sideways by `shift` columns. |
| `stretch`, `widen`, `bounce`, `bouncePeriod` | Override the song settings for this entry. |
| `walls` | `true` keeps this move's walls when `useMoveWalls` is false. |
| `skip` | Beats, counted from the start of each repeat, whose targets are removed: room for a peak answer or an accent. |
| `why` | A note on what the move answers in the music. |

Targets marked optional in a move are dropped automatically where the recording is silent.

## Accents

`accents` add single targets outside the moves: a tap on a missed hit, a peak answer, a held note.

```json
{"bar": 12, "beat": 3.5, "hand": "left", "gx": -4, "gy": 4,
 "rail": [{"bar": 12, "beat": 4, "gx": -3, "gy": 2}, {"bar": 13, "beat": 1, "gx": 0, "gy": 0}]}
```

`rail` points are the path the hand follows after the target. `recraft` marks its own accents with `"peak": true` or
`"tap": true`; keep those flags so later passes know what they are.

## Walls, ducks, lights and effects

| Field | Entry | Meaning |
| --- | --- | --- |
| `walls` | `{"bar", "beat", "side"}` | A side wall: `"left"` blocks the left half, so the body leans right. |
| `crouches` | `{"bar", "beat"}` | A duck. Packaged only with `useCrouchWalls`. Keep targets and rails below centre around it. |
| `lights`, `effects` | `{"bar", "beat"}` | Light flashes and effects in the package. |
| `sections` | `{"bar", "beat", "name"}` | Bookmarks in the editor and the preview. |

## Musical cues

`musicalCues` record the sounds the chart must answer, in absolute Ogg seconds. The build fails when one is missed.

| Field | Meaning |
| --- | --- |
| `name` | What the sound is. |
| `time` | Seconds in the prepared Ogg. |
| `hand` | `"left"` or `"right"`. |
| `kind` | `"hit"`: a target within 25 ms. `"rise"`: a moving rail that has climbed at least 0.20 units by the cue. `"dodge"`: a side wall within 60 ms blocking the other side, and this hand's target within 120 ms at least 0.27 units out on the open side. |
| `shape` | `"joined"`: the hit must be a yellow two-hand target. |
| `minY` | The lowest height in game units the target may have. |

Review cues with `build <id> --check-only --bars A B --cues`; `--publish` checks them again on the exported paths.

## Waivers

| Field | Entry | Meaning |
| --- | --- | --- |
| `gateWaivers` | `{"gate", "reason"}` | Keeps a style the player liked although a gate dislikes it. Only `plain_pair_pct`, `figure_pct`, `yellow_pct`, `same_spot_pct`, `rail_only_pct` and `strong_hit_pct`. |
| `peakWaivers` | `{"time", "reason"}` | Leaves one standout peak unanswered on purpose. |

A whole recording can lower the strong-hit minimum from 80% to 75% with `strongHitFloorException`
(`{"kind": "acoustic" or "legacy-final", "reason"}`) on its track in `data/timing.json`.
