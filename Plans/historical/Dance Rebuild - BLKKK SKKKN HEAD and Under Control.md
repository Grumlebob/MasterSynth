# Dance rebuild: BLKKK SKKKN HEAD and Under Control

**Goal.** Ship two Master charts that feel like dancing. The weight should travel from side to side. The hands should rotate between up/down and left/right, as in Stronger. Sway walls should arrive with a target on the open side, as in Dragostea. Each hook should come back recognizably, with one variation. Work only on these two songs until both are approved on the headset. The other 11 songs wait for [Phase G](#phase-g--roll-the-method-out-to-the-other-11-songs-later).

**Handed over to Codex on 2026-12-08.** Codex now owns this work and every file in the workspace. Its active plan is [Master Chart Generator Upgrade and Two-Song Pilot](Master%20Chart%20Generator%20Upgrade%20and%20Two-Song%20Pilot.md). This file remains the record of the v0 and v1 timelines, the move library, the gates and the headset tests. Where the two plans disagree, Codex's plan wins. The owner split in ground rule 4 no longer applies.

**Who does what.** An AI runs phases A, D, E, F and G, and everything marked *AI*. The headset player (the user) runs phases B and C, and every step marked *USER*. No offline check replaces them.

## Status at handover (2026-12-08)

| Item | State |
| --- | --- |
| Tools | `song_analysis.py`, `dance_moves.py`, `build_dance.py`, `dance_metrics.py`, `dance_preview.py` and `synth_diff.py` are in `Chart Prep/`. The Python environment is `Chart Prep/.venv`. Codex has since moved packaging into the shared writer in `pack_synth.py`, added `--stage`, `--check-only` and `--bars` to `build_dance.py`, and added three moves (24 in all). |
| **v1 (harder) on the headset** | **Both start and play in the game (USER, 2026-12-08).** These are the `--release-copy` packages in `Chart Prep/dance/headset/`. Under Control SHA-256 `27077be4b1c2a649093984cbc25a298764f9cc90400e149526488efb1ac0d339`; BLKKK `facae1fdb7d8612169000dd48b4fd8f28db6c522f2f71446e896452331fee316`. No movement feedback yet. Codex's plan calls them pilot baseline **A**. |
| v0 drafts, samplers, crouch build | Built and passing their gates. Not played. **Crouch walls have never been tested in the game.** |
| `Songs/` | Empty. Codex moved all 13 old exports to `Chart Prep/archived-exports/2026-12-08/`. Their Ogg entries carry the faulty attribute, so they do not start. |

### Why songs appeared in the list but did not start

- **Symptom.** The song shows in the list with its cover, but nothing happens on Start. Files were moved to the headset over USB.
- **Cause.** The Ogg zip entry's `external_attr` was `0x01800000`, which has no file-type bits. The game needs `0x81B60000`, a regular file with mode 0666, as in the working v2. The other three members work with `0x01800000`.
- **Evidence.**
  - Load test A did not start. It was v2 with a new title and Ogg name, and its Ogg entry had `0x01800000`.
  - Load test C started. It was test A with the Ogg entry set to `0x81B60000`.
  - Both v1 release copies, with `0x81B60000`, start.
- **Ruled out.** The JSON key order: test A failed while using the editor's order. New titles, Ogg names and file names: test C started with them.
- **Precaution, not proven.** `Offset` is kept under one beat (BLKKK 55286 → 417 ms). Every target stays at its absolute time.
- **The load-test files** were deleted after this was recorded. To rebuild one, copy v2 and change only the field under test.

## Ground rules (read before every session)

1. **Work from the workspace root**, `C:\Users\jgrum\Documents\Programming\synth`. The commands below use Git Bash syntax; in PowerShell, put `& ` before the quoted Python path. Set this once per shell:

   ```bash
   PY="Chart Prep/.venv/Scripts/python.exe"
   ```

   Run every tool as `"$PY" -X utf8 "Chart Prep/<tool>.py" ...`. The `-X utf8` flag prevents console encoding errors.

   If `Chart Prep/.venv` is missing, recreate it:

   ```bash
   python -m venv "Chart Prep/.venv"
   "Chart Prep/.venv/Scripts/python.exe" -m pip install -r "Chart Prep/requirements.txt"
   ```

2. **Edit only these files:**
   - `Chart Prep/dance/*.timeline.json`
   - `Chart Prep/dance_moves.py` (only in Phase E)
   - the [Status log](#status-log) at the end of this plan

   You may also fix a real bug in the six dance tools. Record each fix in the Status log.
3. **Never edit generated files.** These are rebuilt on every run, so edits are lost:
   - `Chart Prep/dance/<id>.json`, `<id>.v1.json` and `<id>-sampler.json`
   - everything in `Chart Prep/dance/out/`
   - `Chart Prep/analysis/*`
4. **Superseded by the handover: Codex now owns every file.** The original rule read: never edit Codex's files:
   - `pack_synth.py`, `preview.py`, `preview.html` and `timing.json`
   - `charts/*`, `choreography.py`, `dance_phrases.py`, `build_charts.py`, `audit_charts.py` and `audio_grid.py`
   - `Plans/Dance-First Master Chart Batch.md`

   The dance tools import `pack_synth.py` and `preview.py` unchanged. If one of these files seems to need a change, stop and describe the change in the Status log.
5. **Change `Songs/` only with `build_dance.py --publish`**, and only after the user's `APPROVED` line for that song and variant is in the Status log.
6. **Never type coordinates into a chart.** Build charts from library moves. Hand-placed targets are allowed only as `accents`, at most four per song, for a final hit or a one-off accent.
7. **Never keep a build made with `--force`.** That flag is only for diagnosing a problem.
8. **A build counts only if all three hold:**
   - the command exits with code 0
   - the output has no `PROBLEM` line
   - every gate line says `ok`

   Do not loosen a gate to make a build pass. Change the timeline instead.
9. **Give every timeline entry you add or change a `why` field.** One sentence: the music at that point, and what the body should do.
10. **After every step, append a line to the [Status log](#status-log).** Use the format `date | who | step | result | next`.

## What was wrong, measured

The tool `dance_metrics.py` models each hand moving in straight lines between targets and rail ends, sampled every 10 ms. Columns: Codex's two current exports in `Songs/`, the game-confirmed Under Control v2, our drafts, and the two favorite references.

| Metric | Gate | Codex BLKKK | Codex UC | UC v2 | BLKKK v0 | BLKKK v1 | UC v0 | UC v1 | Dragostea | Stronger |
| --- | --- | --: | --: | --: | --: | --: | --: | --: | --: | --: |
| Hand travel (units/s) | 1.45–2.6 | **1.07** | **0.78** | **0.72** | 1.49 | 1.58 | 1.57 | 1.65 | 2.16 | 2.12 |
| Weight swaps per minute | 40–100 | **1.6** | **11.9** | **17.1** | 44.5 | 47.1 | 41.7 | 46.9 | 68.7 | 73.1 |
| Hands move the same way (%) | 55–85 | **8.5** | **21.1** | 61.6 | 74.2 | 80.4 | 68.8 | 75.2 | 75.1 | 64.1 |
| Time crossed (%) | 6–32 | **48.0** | **45.3** | **0.7** | 10.5 | 10.6 | 13.3 | 11.6 | 20.1 | 25.3 |
| Mean hand gap | 0.34–0.55 | **0.60** | **0.62** | **0.76** | 0.53 | 0.50 | 0.55 | 0.50 | 0.46 | 0.46 |
| Weight spread (centroid SD x) | 0.18–0.34 | **0.05** | **0.13** | 0.23 | 0.28 | 0.28 | 0.30 | 0.31 | 0.30 | 0.24 |
| Targets with rails (%) | 10–45 | **0.9** | **6.9** | 27.0 | 20.7 | 17.6 | 14.1 | 10.6 | 28.2 | 30.8 |
| One-beat gaps (%) | ≥ 12 | **1.1** | **3.7** | **8.1** | 30.4 | 28.9 | 19.4 | 14.8 | 30.4 | 35.8 |
| Rotations (≥ 270° within 2 beats) | ≥ 12 | **1** | **1** | **0** | 57 | 72 | 102 | 102 | 45 | 35 |
| Gameplay side walls | ≥ 24 | **0** | **3** | **6** | 124 | 132 | 144 | 180 | 39 | 33 |
| Sway runs | ≥ 3 | **0** | **0** | **0** | 7 | 7 | 12 | 16 | 3 | 0 |
| Targets per second | 2.8–6.0 | **6.90** | 4.26 | 3.84 | 4.03 | 4.24 | 4.05 | 4.54 | 4.38 | 4.59 |

Bold values fail the gate.

**Diagnosis of Codex's builds.**
- Codex answered "swap left and right" by crossing the hands at the centre for nearly half the song. That is a scissor motion: the arms cross, but the weight never moves.
- The two hands rarely move in the same direction, and the body midpoint stays still (centroid spread 0.05 for BLKKK).
- BLKKK is a relentless stream at 6.9 targets per second, with no rails, no walls, no rests on the beat and no rotations.
- Timing was never the problem: Codex's notes land on audible onsets about as often as Dragostea's do.

**What the drafts still lack.** Travel and weight swaps sit at the low end of the gates. Dragostea and Stronger travel about 30% more and swap weight about 50% more often. v1 closes part of that gap. The headset decides how far to go (Phase C). The drafts also use 3–5× as many side walls as the references. Watch whether that feels like a constant sway or like clutter.

## The tools

| Tool | What it does | Command |
| --- | --- | --- |
| `song_analysis.py` | Measures the song on its beat grid. Writes `analysis/<id>-beats.json` (onset strength per beat and subdivision) and `analysis/<id>-bars.txt` (one readable drum tab per bar, plus a grid-drift table). It reads BPM and anchor from `dance/<id>.timeline.json` when that file exists. | `"$PY" -X utf8 "Chart Prep/song_analysis.py" E2oArmXzPfo` |
| `dance_moves.py` | The move library, plus a self-check that renders every move as its `follow` rule allows, at 96 and 130.128 BPM. | `"$PY" -X utf8 "Chart Prep/dance_moves.py"` |
| `build_dance.py` | Timeline → moves → flow check → package (in the editor's key order) → metrics. Writes the editable source and the `.synth` file. Crouch walls are left out unless you pass `--crouches`, which adds ` crouch` to the draft title. | `"$PY" -X utf8 "Chart Prep/build_dance.py" <id> [--variant v1] [--publish] [--crouches]` |
| `build_dance.py --sampler` | Plays every move that fits the song's feel twice, with a bookmark naming each move. | `"$PY" -X utf8 "Chart Prep/build_dance.py" --sampler E2oArmXzPfo` |
| `dance_metrics.py` | Scores any `.synth` or editable source against the gates. Add `--sections` for per-bookmark numbers. Exits 1 when a gate fails. | `"$PY" -X utf8 "Chart Prep/dance_metrics.py" "<file>" --sections` |
| `dance_preview.py` | Runs Codex's browser preview (`preview.html`) on the dance builds. It shows targets, rails and side walls; the **Show hand travel** toggle draws each hand's approach. | `"$PY" -X utf8 "Chart Prep/dance_preview.py" [--variant v1]` |
| `synth_diff.py` | Compares the structure of two packages, for "the game does not open it" triage. | `"$PY" -X utf8 "Chart Prep/synth_diff.py" "Chart Prep/Under Control (Master v2 headset baseline).synth" "<file>"` |

**Reading `build_dance.py` output, top to bottom:**
- `skipped ... target` and `dropped silent optional ...`: expected; they come from `skip` and from onset gating.
- `note: ... has no audible onset`: a required target lands on silence. Fix it with `skip` or move the entry.
- `PROBLEM ...`: a flow error. The package is not written. Fix the timeline (see [Transitions](#transitions)).
- `<file> — Master, ... targets, ... rails, ... side-wall segments`: the package passed `pack_synth`'s checks.
- `leaving out N crouch walls`: normal without `--crouches`. With the flag, `+ N Master crouch walls` confirms they were stored.
- The gate table: every line must say `ok`.
- `per section: ...`: one line per bookmark, with travel, weight swaps, parallel %, targets per second and walls. Compare sections against each other.

**Reading `analysis/<id>-bars.txt`.** Each line is one bar:

```
bar  -19   20.244s |.Kkk|KSkK|KkKK|KK..| / .Kk KKK KkK KK.  0.40 ###########
```

- The part between `|` marks is the 16th-note tab: four characters per beat (beat, e, and, a).
- After `/` comes the triplet tab: three characters per beat.
- Letters, strongest first: `K` kick, `S` snare or clap, `k` soft kick, `s` soft snare, `v` vocal or mid onset, `h` hi-hat, `.` nothing.
- The number at the end is loudness, and the bar of `#` marks draws it.
- A `.` in the first position means the downbeat is silent (see BLKKK bars −19 and −18).

## Timeline format

Each song has one file, `Chart Prep/dance/<id>.timeline.json`. A harder variant lives next to it as `<id>.v1.timeline.json` and is built with `--variant v1`.

```json
{
 "videoId": "E2oArmXzPfo",
 "status": "free text: what state this file is in",
 "bpm": 96,
 "anchor": 0.482,
 "finishSeconds": 281.0,
 "feel": "straight: use only moves whose feel is straight or any",
 "sections": [{"bar": 24, "beat": 1, "name": "Hook 1"}],
 "moves": [
  {"bar": 24, "beat": 1, "move": "pendulum_sway", "repeat": 4, "why": "HOOK 1/4: locked-pair sway with a wall each beat."},
  {"bar": 48, "beat": 1, "move": "pendulum_sway", "repeat": 4, "mirror": true, "why": "Hook 2: the left hand leads."},
  {"bar": -19, "beat": 1, "move": "wall_sway", "repeat": 2, "skip": [0], "why": "Silent downbeat: keep the walls, drop that target."}
 ],
 "accents": [{"bar": 112, "beat": 1, "hand": "both", "gx": 0, "gy": -2}],
 "walls": [], "crouches": [],
 "lights": [{"bar": 24}], "effects": [{"bar": 24}]
}
```

**Positions.** Bar 0, beat 1 is the anchor. Beats count 1–4, and fractions are allowed:
- `2.5` is the "and" of beat 2.
- `1.3333333` and `1.6666667` are the second and third triplets of beat 1.
- Negative bars come before the anchor; BLKKK starts at bar −30.
- Time in seconds = `anchor + (4 × bar + beat − 1) × 60 / bpm`.

**Top-level fields:**

| Field | Meaning |
| --- | --- |
| `bpm`, `anchor` | The measured grid. `anchor` is the time of bar 0, beat 1. Do not change it without the drift evidence described in Phase D. |
| `finishSeconds` | The build fails if any target lands after this time. |
| `feel` | `straight: ...` or `triplet: ...`. The builder refuses a move whose feel is the other one. |
| `sections` | Bookmarks (they appear in the game and the editor) and the per-section metric lines. |
| `accents` | Hand-placed targets: `hand` is `left`, `right` or `both`; `gx` and `gy` are grid steps; the optional `rail` is `[{bar, beat, gx, gy}, ...]`. |
| `walls`, `crouches`, `lights`, `effects` | Extra objects at `{bar, beat}`. A wall also needs `"side": "left"` or `"right"`. Moves already add their own walls and crouches. |

**Move entry fields:**

| Field | Meaning |
| --- | --- |
| `move` | The name of a move in the library (see the next section). |
| `repeat` | How many times the move plays back to back. The entry lasts `repeat × beats` beats. |
| `mirror` | Swaps the hands and the sides: x becomes −x, and left walls become right walls. Use it to start a move on the other side, or for an "opposite lead" return. |
| `alternate` | Mirrors every second repetition. Required (`true`) for moves whose `follow` is `mirror`; forbidden for moves whose `follow` is `same`. |
| `vflip` | y becomes −y, so low and high swap. Use it to vary a returning hook. |
| `lift` / `shift` | Move all targets up or right by whole grid steps. Values are clamped to the reach range. Use them rarely: a crossing needs 2 grid steps of height gap. |
| `skip` | A list of beats, relative to the start of each repetition, whose targets are removed. Walls stay. Use it where the music is silent. |
| `why` | Required by this plan. |

Entries must not overlap; the builder stops with `overlaps the previous move`. A gap between entries is allowed: the hands simply hold.

### Transitions

The builder checks the whole chart, not just each move:
- A hand may travel at most 4.6 units/s between consecutive targets, with at least 90 ms between them.
- A crossed pair needs a height gap of at least 2 grid steps.
- The two hands must stay at least 0.2 apart.
- No target may sit behind a side wall within ±80 ms of it.
- Every target must be inside the reach range.
- Targets within ±0.15 s of a crouch wall must be at or below the centre line.

When the builder reports `hand jumps at ... into <time>`, find the entry that contains that time and try these fixes in order:
1. Set or remove `mirror` on that entry. The move probably starts on the far side from where the previous move ended.
2. Start that entry one beat later, so the previous move's last target holds for one beat.
3. Put a short connecting move between the two: `pair_step`, `arc_open` or `uncross`.
4. Choose a different move with the same feel.

## Move library

Coordinates are integer grid steps of 0.1367 game units:
- x runs from −6 to 6. The sides are at ±3 to ±5.
- y runs from −4 to 5: low is −3, shoulder height is 0 to 1, high is 4 to 5.

`follow` says what may come straight after a move without a bridge:
- `same`: the move can repeat as it is.
- `mirror`: repeat it with `alternate: true`.
- `both`: either.

Energy runs from 1 (light) to 3 (big).

| Move | Beats | Feel | Energy | Follow | What the body does (source technique) |
| --- | --: | --- | --: | --- | --- |
| `pendulum` | 2 | straight | 2 | both | The pair is locked 2 steps apart and swings side to side through a low centre dip (Dragostea 0:22). |
| `pendulum_sway` | 2 | straight | 2 | both | `pendulum`, plus a side wall at each side landing: a sway run. |
| `pendulum_roll` | 2 | straight | 2 | both | Side pair, then a high/low split in the centre that swaps which hand is on top. The hands rotate between up/down and left/right (Dragostea 0:24, the Stronger feel). |
| `pendulum_roll_trip` | 2 | triplet | 2 | same | `pendulum_roll` in shuffle time: the sides land on the beat and the split lands on the last triplet. |
| `pair_step` | 4 | straight | 1 | mirror | The pair steps across one beat at a time (We Didn't Start the Fire 1:31). |
| `rail_swing` | 4 | any | 2 | same | Both hands ride rails across the body through a low scoop, land on the far side and swing back (Dragostea 1:05). |
| `side_shimmy` | 8 | straight | 2 | same | The pair parks on one side and alternates which hand is high on every 8th, then jumps to the other side (Dragostea 0:26). |
| `wall_sway` | 4 | any | 1 | both | A side wall every beat from alternating sides. One hand reaches to the open side, across the body on beat 2. Then a pair lands on the open side and rails up toward the centre (Dragostea 0:33). |
| `wall_sway_other` | 4 | any | 1 | both | `wall_sway` with the other hand leading. The right hand crosses the body on beats 1 and 3. |
| `propeller` | 2 | straight | 2 | both | The pair turns 90° every 8th: side by side, stacked with the right hand on top, side by side, stacked with the left on top (Stronger and Dragostea rotations). |
| `windmill` | 2 | straight | 3 | same | The right hand draws a circle in 16ths while the left hand is pinned low on the right on a held rail (Stronger 1:50). |
| `windmill_trip` | 2 | triplet | 3 | same | `windmill` in triplets: six points per circle, one circle per two beats. |
| `diagonal_flick` | 2 | any | 2 | both | Each hand snaps a short rail from low-inside to high-outside on its own side, alternating every beat (Stronger 2:35). |
| `pump_flick` | 2 | straight | 3 | both | The pair lands on a side on the beat, and one hand flicks to the top centre on the "and" (Dragostea 1:08). |
| `cross_over_under` | 2 | any | 2 | same | The arms open wide, then cross with the right hand clearly on top (a 5-step height gap). Repeat it to uncross. |
| `uncross` | 2 | any | 2 | same | `cross_over_under` started from the crossed pose. The clean exit from `windmill` and `windmill_trip`. |
| `triplet_arc` | 4 | triplet | 2 | both | One hand runs a triplet arc down its side and under, ending on a short rail; the other hand answers, mirrored (Grace Kelly 0:45). |
| `stomp_step` | 2 | triplet | 2 | mirror | A heavy low pair on one side with a wall, then a triplet pickup that hands the weight to the other side. |
| `slow_wave` | 4 | any | 1 | mirror | Both hands ride three-beat rails in a shared wave from left to right; the mirrored copy brings them back. A rest move. |
| `arc_open` | 2 | any | 1 | same | Start low together in the centre and open both rails up and out. |
| `dip_rise` | 4 | any | 3 | both | Drop entrance: duck (under a **crouch wall** when built with `--crouches`) onto one low two-hand target, spring up wide, then scoop low on the left and sweep both hands right on rails. Ready for `rail_swing`. |

**How to choose moves.** The hook comes first. Use energy-3 moves only on drops, riffs and lifts. Use rest moves (`slow_wave`, `arc_open`) only where the music thins out. Put rotations (`propeller`, `windmill`, `pendulum_roll`) on riffs and busy drums. Put sways (`pendulum_sway`, `wall_sway`) on steady grooves and vocals.

## Song 1: Under Control (`E2oArmXzPfo`)

| Fact | Value |
| --- | --- |
| Audio | `Chart Prep/audio/E2oArmXzPfo.ogg`. Do not change it. |
| Grid | 96 BPM; anchor **0.482 s**. `timing.json` says 0.46875 s, which is 13 ms early; the dance tools do not use it. Drift is under ±2 ms in every 16-bar window. |
| Beat / bar | 0.625 s / 2.5 s |
| Feel | **Straight**: four-on-the-floor kick, offbeat hats, and a rolling 16th bass that fills the kick band. |
| End | The music ends at about 280.3 s; `finishSeconds` is 281. |
| Export | `Songs/Sebastian Gampl - Under Control (Master).synth` |

**Hook design.** The hook is 8 bars, in four 2-bar parts: sway (`pendulum_sway`), rotation (`pendulum_roll`), shimmy (`side_shimmy`), then swing (`rail_swing`). It plays three times:
- **Hook 1** (bar 24) as written.
- **Hook 2** (bar 48) mirrored, so the left hand leads.
- **Final hook** (bar 96) with the original lead. The rotation and the swing are flipped, so the centre split goes over the top and the swing arches instead of scooping.

Each hook follows a **lift**: `dip_rise` (duck, spring, sweep) and then `arc_open`. The **riff** (bars 32–39 and again at bars 80–87) runs:
1. a Stronger windmill: the right hand circles while the left hand is pinned
2. the propeller rotation, from beat 2
3. a mirrored windmill: the left hand circles
4. pump flicks (v0) or a sway run (v1)

| Bars | Time | Section | v0 moves | v1 change | Intent |
| --- | --- | --- | --- | --- | --- |
| 0–7 | 0:00 | Intro synth | `slow_wave`×3 alt, `wall_sway`×3, `pair_step` | — | Quiet start. Introduce the sway walls early. |
| 8–15 | 0:20 | Drums enter | `pendulum`×8, `propeller`×4, `pendulum_sway`×4 | — | The weight swings on the kick. Preview the hook's sway. |
| 16–21 | 0:40 | First vocal | `wall_sway_other`×2, `diagonal_flick`×4, `wall_sway`×2 | bar 18 → `pendulum`×4 | Lighter, one hand at a time. |
| 22–23 | 0:55 | Lift | `dip_rise`, `arc_open`×2 | — | Duck at 0:55.5 (crouch wall only in the crouch build), then spring. |
| 24–31 | 1:00 | Hook 1 | hook | — | The main move. |
| 32–39 | 1:20 | Synth riff | riff | bars 32–33 and 36–37 → `windmill`×2 then `pendulum_roll`×2 (lever 2); bar 38 → `pendulum_sway`×4 | Stronger rotations. |
| 40–45 | 1:40 | Second vocal | `cross_over_under`×4, `wall_sway`×2, `diagonal_flick`×4 vflip | bar 40 → `pendulum_roll`×4 | New crossings, with flicks downward. |
| 46–47 | 1:55 | Lift | `dip_rise`, `arc_open`×2 | — | Same lift, so the hook is expected. |
| 48–55 | 2:00 | Hook 2 | hook, mirrored | — | Opposite lead. |
| 56–63 | 2:20 | Hook lifts | `propeller`×4, `pump_flick`×4, `windmill`×4 mirror, `rail_swing`×2 | — | Rotation burst. |
| 64–71 | 2:40 | Instrumental | `wall_sway`×4, `slow_wave`×4 alt | bars 68–71 → `pendulum_sway`×4, `pair_step`×2 alt | v0 rests; v1 keeps swaying. |
| 72–79 | 3:00 | Instrumental answer | `wall_sway`×2 mirror, `diagonal_flick`×4, `side_shimmy`, `pendulum_sway`×4 | bar 74 → `pendulum`×4 | Sway from the other side. |
| 80–87 | 3:20 | Lead riff | riff | bars 80–81 and 84–85 as in the synth riff (lever 2); bar 86 → `pendulum_sway`×4 | Same riff. |
| 88–93 | 3:40 | Vocal returns | `wall_sway`×2, `cross_over_under`×4, `diagonal_flick`×4 | bar 90 → `pendulum_sway`×4 | |
| 94–95 | 3:55 | Final lift | `dip_rise`, `arc_open`×2 | — | |
| 96–103 | 4:00 | Final hook | hook; bar 98 `pendulum_roll` vflip; bar 102 `rail_swing` vflip | — | Variation through height. |
| 104–111 | 4:20 | Last variation | `pump_flick`×4, `propeller`×4, `pendulum_roll`×4 mirror, `rail_swing`, `arc_open`×2 | — | Everything once more. |
| 112 | 4:40.5 | Last hit | accent: a two-hand target, low centre | — | |

**Known soft spots:**
- The riffs (1:20 and 3:20) run at 6.1–6.5 targets per second with only 27 weight swaps per minute, because they are mostly rotation. If they are tiring, use `propeller` ×2 instead of ×3 in both riffs (bars 34 and 82, still from beat 2). The hands then hold for one beat before the mirrored windmill. This was test-built on v0 and passes.
- In v0, the mean hand gap is exactly at its limit (0.55).
- In v1, rail % is 10.6, just above its 10 % floor. If you replace another rail move in v1, the build may fail that gate.

**Headset checkpoints:**

| Time | What to feel |
| --- | --- |
| 0:20–0:35 | Both hands swing together, side to side, through a low dip. The weight shifts every beat. |
| 0:55–1:20 | Duck at 0:55.5 (the crouch build adds a crouch wall here), spring and sweep, then hook 1: sway walls, a rotation in the middle, a shimmy and rail swings. |
| 1:20–1:40 | Windmill: one hand circles while the other is pinned. Is it readable? Is it too tiring? |
| 2:00–2:20 | Hook 2: is it the same move, recognizably, with the left hand leading? |
| 2:40–3:00 | v0 rests at 2:50; v1 keeps swaying. Which is better? |
| 4:00–4:20 | Final hook: does the over-the-top variation read as new but familiar? |

## Song 2: BLKKK SKKKN HEAD (`q604eed4ad0`)

| Fact | Value |
| --- | --- |
| Audio | `Chart Prep/audio/q604eed4ad0.ogg`: the explicit video audio with its first 32.310 s trimmed (Codex's preparation). Do not change it. |
| Grid | 130.128 BPM; anchor **55.286 s**, the first chorus downbeat. `timing.json` says 55.355 s, which is wrong. Residuals are −4 to 0 ms. |
| Beat / bar | 0.46108 s / 1.8443 s. The chart starts at bar −30 (0.0 s). |
| Feel | **Triplet.** Triplet subdivisions carry the hits in almost every section. |
| End | The music ends at about 187.2 s; `finishSeconds` is 187. |
| Export | `Songs/Kanye West - BLKKK SKKKN HEAD (Master).synth` |

**Music.** Chorus A is a sustained, distorted wall of sound with weak onsets, so it gets rails. Chorus B has a strong snare on the beat with triplets, so it gets stomps and triplet windmills. In bars −19 and −18 the drum loop drops its downbeat, so those `wall_sway` repetitions use `skip: [0]`.

**Chorus design.** Every chorus enters the same way:
1. Chorus A: `dip_rise` (duck at the drop), then `rail_swing` ×3 over the noise.
2. Chorus B: `stomp_step` ×4 on the snare, then `windmill_trip` ×2 and `uncross` ×2.

Chorus 2 is mirrored. The final chorus repeats chorus 1 exactly, so it is recognized.

| Bars | Time | Section | v0 moves | v1 change | Intent |
| --- | --- | --- | --- | --- | --- |
| −30..−29 | 0:00 | Opening | `arc_open` | — | One shared arc. |
| −28..−17 | 0:03.6 | Drum loop | `stomp_step`×8 alt, `pendulum_roll_trip`×8, `wall_sway` (bars −20..−17; bars −19..−18 use `skip [0]`) | — | Stomps trade the weight, rotation in shuffle time, sway walls. |
| −16..−11 | 0:25.8 | Verse 1 | `triplet_arc`×2, `wall_sway`×2, `triplet_arc`×2 | bar −12 → `pendulum_roll_trip`×4 | Vocal flow. |
| −10..−9 | 0:36.8 | Verse dip | `slow_wave`×2 alt | — | Rest. |
| −8..−5 | 0:40.5 | Verse 1 heavy | `stomp_step`×8 alt | — | The stomp motif returns. |
| −4..−1 | 0:47.9 | Pre-chorus | `triplet_arc`, `cross_over_under`×2, `windmill_trip`×4 | — | Arms cross, then spin. Tension. |
| 0–3 | 0:55.3 | Chorus A | `dip_rise`, `rail_swing`×3 | — | Duck at the drop, then big swings. |
| 4–7 | 1:02.7 | Chorus B | `stomp_step`×4 mirror alt, `windmill_trip`×2, `uncross`×2 | bars 6–7 → `windmill_trip`×1, `uncross`×1 on beat 3, `pendulum_roll_trip`×2 (lever 3; the same in chorus 2 and the final chorus) | Snare stomps, then a spin. |
| 8–14 | 1:10.0 | Vocal bridge | `wall_sway`×2, `triplet_arc`×2, `wall_sway`×2 vflip, `triplet_arc` | bar 10 → `stomp_step`×4 mirror alt | Sway walls on the vocal punches. |
| 15–19 | 1:23.0 | Break | `slow_wave`×5 alt | — | Rest. |
| 20–27 | 1:32.2 | Chorus 2 A/B | chorus, mirrored | — | The other side. |
| 28–39 | 1:46.9 | Verse 2 | `triplet_arc`×2, `wall_sway`×2, `stomp_step`×4, `slow_wave`×2, `diagonal_flick`×4, `triplet_arc`, `cross_over_under`×2 | bar 28 → `pendulum_roll_trip`×4 | New in verse 2: flicks. |
| 40–43 | 2:09.1 | Build | `windmill_trip`×4, `uncross`×2, `stomp_step`×2 alt | — | Spin over the snare roll. |
| 44–51 | 2:16.4 | Final chorus | chorus as in chorus 1 | — | Recognized return. |
| 52–58 | 2:31.2 | Bridge reprise | as the vocal bridge | bar 54 → `stomp_step`×4 mirror alt | |
| 59–63 | 2:44.1 | Ending vocal break | `slow_wave`×5 alt | — | Space for the repeated vocal. |
| 64–70 | 2:53.3 | Outro | `stomp_step`×8 mirror alt, `pendulum_roll_trip`×5 | — | The opening motif returns. |
| 70–71 | 3:05.3 | Last hits | 4 accents: a pair at 3:05.3, then a wide high pair on the last triplet hit | — | |

**Known soft spots:**
- The outro (2:53–3:06) runs at 6.9 targets per second, the densest part of the song. If it is tiring, change the bar 64 entry to `"repeat": 4` and add `{"bar": 66, "beat": 1, "move": "wall_sway", "repeat": 2, "why": "..."}`. This was test-built on v0 and passes.
- The pre-chorus and build (17 and 16 swaps per minute) are rotation-only by design: they build tension before the drops. Leave them unless the headset says otherwise.
- The break (1:23–1:32) has a travel of 0.67. That is a deliberate rest.

**Headset checkpoints:**

| Time | What to feel |
| --- | --- |
| 0:03–0:25 | Low stomps trade the weight on triplet pickups, then the shuffle rotation, then the sway walls. |
| 0:48–1:10 | Pre-chorus spin, then the duck at 0:55.3, rail swings over the noise and stomps on the snare. |
| 1:10–1:23 | Vocal bridge: v0 uses sway walls and triplet arcs; v1 uses sway walls and stomps. |
| 2:09–2:24 | Build spin, then the final chorus. Does it read as "the chorus again"? |
| 2:53–3:06 | Outro density: too much? |

## Phases

### Phase A — Check the starting point (AI, offline, about 10 minutes)

- **A1.** Read the [Status log](#status-log). List `Chart Prep/dance/` with modification times. If a timeline changed after the last Status log line and nobody logged it, stop and ask the user who changed it.
- **A2.** Run the move self-check:

  ```bash
  "$PY" -X utf8 "Chart Prep/dance_moves.py"
  ```

  Expected output: `21 moves checked at 96 and 130.128 BPM: OK` (or the new count, if moves were added).
- **A3.** Rebuild all four drafts:

  ```bash
  for v in "" "--variant v1"; do for id in E2oArmXzPfo q604eed4ad0; do
    "$PY" -X utf8 "Chart Prep/build_dance.py" $id $v; echo "exit $?"; done; done
  ```

  Each build must end with `exit 0` and print `leaving out 3 crouch walls`. All 18 gate lines must say `ok`.
- **A4.** Run the structure check on each file in `Chart Prep/dance/out/`:

  ```bash
  for f in "Chart Prep/dance/out/"*.synth; do
    "$PY" -X utf8 "Chart Prep/synth_diff.py" "Chart Prep/Under Control (Master v2 headset baseline).synth" "$f" | grep -c '^DIFF'
  done
  ```

  Every file must report `0`. Key order is part of this check.
- **A5.** Log the results.

### Phase B — Does the game start the files? (USER, headset)

Done for both v1 release copies on 2026-12-08: both start. Repeat Phase B for every new package that has not been confirmed in the game.

- **B1.** *USER.* Move the files to the headset over USB, keeping one package per song title. Restart the game.
- **B2.** *USER.* For each file, check whether it appears in the list, whether it starts on Start, and whether the targets and walls show.
- **B3.** Write one line per file in the Status log, with the file's SHA-256.
- **B4.** *AI.* If a song is listed but does not start, run `synth_diff.py` with v2 against the file. The `Ogg ZIP external attributes` row must say `SAME` (`0x81B60000`). If the packaging matches v2 and the song still does not start, run the content bisection below.

**Content bisection (only if the packaging matches v2 and the chart still does not start).** Build one test variant at a time with `--variant` and have the user retry each one. Stop at the first variant that starts:

1. **Walls removed.** Copy the timeline. Replace every `wall_sway` and `wall_sway_other` with `diagonal_flick`, and every `pendulum_sway` with `pendulum`.
2. **First 16 bars only.** Delete every move entry from bar 16 on, set `finishSeconds` to 41, and remove the accents.
3. **No two-hand targets.** Replace `dip_rise` with `arc_open` ×2.

The first variant that starts points at the cause. Report it in the Status log and stop for the user's decision.

### Phase C — Play and give feedback (USER, headset)

- **C1.** *USER.* Play both samplers at normal Master speed. Each move has a bookmark with its name. Rate each move `great`, `OK` or `bad`, with a few words on why.
- **C2.** *USER.* Play Under Control v0, then v1. Then play BLKKK v0, then v1. Use the checkpoint tables above.
- **C3.** *USER.* Choose a base variant for each song (`v0` or `v1`), and say whether it feels too easy, right or too hard.
- **C4.** Write the feedback into the Status log. Use one line per observation: `song | variant | m:ss | what it felt like | one change to try`.
  For example: `UC | v1 | 1:24 | windmill loses me after 2 circles | shorter windmill`.

### Phase D — Apply the feedback (AI)

- **D1.** Edit the timeline of the base variant the user chose. That is `<id>.timeline.json` for v0, or `<id>.v1.timeline.json` for v1 (build that with `--variant v1`). Do not merge the two files. Keep the other variant unchanged as a reference.
- **D2.** Handle one feedback line at a time, using the table below. Make **one** change per line.
- **D3.** After each change:
  1. Rebuild the song.
  2. Check the gates: exit 0, all `ok`.
  3. Compare the changed section's per-section line against its previous values in the Status log.
  4. Preview the changed phrase, plus one phrase before and one after it: run `dance_preview.py` (with `--variant v1` when editing v1), pick the song, use **Jump to…** for the bookmark, play the phrase, and turn on **Show hand travel**.
- **D4.** When every feedback line has been handled, log the new whole-song numbers. Then ask the user to replay only the changed timestamps (back to C2).

| Feedback | Change to make |
| --- | --- |
| Too easy overall | Apply the next [intensity lever](#intensity-levers). Start with the sections that have drums, one section per build. |
| Too hard or out of breath at m:ss | Lower that phrase's energy by one: an energy-3 move becomes an energy-2 move of the same feel. Or lower `repeat` and fill the time with a rest move. |
| Late or early everywhere | Run `song_analysis.py` for the song and read its grid-drift table. Change `anchor` by the median offset only if every window agrees within 10 ms. If the problem is in one place only, leave the anchor alone and report it. |
| Target on nothing at m:ss | Look for `note:` lines in the build output, and use `skip` for that beat. |
| Can't read a crossing | Put `vflip` or `lift: 1` on that entry, or replace `cross_over_under` with `pendulum_roll` (straight songs) or `pendulum_roll_trip` (triplet songs). |
| A wall surprised me | Put the wall's move straight after a move that ends on the open side, or use the same move without walls (`pendulum` instead of `pendulum_sway`). |
| Too many walls | Replace `pendulum_sway` with `pendulum` outside the hooks, and `wall_sway` with `triplet_arc` or `diagonal_flick` in the vocals. |
| Hook not recognizable, or a boring repeat | Change exactly one dimension: lead hand (`mirror`), height (`vflip`) or ending move. Never change all three. |
| Move X feels bad (sampler) | Go to Phase E to fix its coordinates, or replace X in both timelines with a move of the same length, feel and follow rule. |
| The crouch is annoying | Remove `('crouch', 0)` from `dip_rise` (Phase E). |
| More rotations like Stronger | Use `propeller` and `pendulum_roll` (straight songs) or `windmill_trip` and `pendulum_roll_trip` (triplet songs) in riffs and in chorus B. |

#### Intensity levers

Apply the levers in this order. Rebuild after each one, and check that no gate fails and no section goes above 7 targets per second. If the user says "too easy", aim for travel of **1.8–2.2** and **55–75 weight swaps per minute**, around Dragostea (2.16 / 69) and Stronger (2.12 / 73).

Levers 2–4 were test-built on v1 on 2026-12-08. They pass every gate with the results shown.

1. *(Done in v1.)* Replace `triplet_arc`, `diagonal_flick`, `cross_over_under` and `slow_wave` in sections with drums. Use the pendulum family in straight songs, and `stomp_step` or `pendulum_roll_trip` in triplet songs.
2. *(Done in v1 on 2026-12-08.)* **Under Control, riffs: shorter windmills with rotation between them.** Tested result: travel 1.65 → 1.70, swaps 47 → 50. Replace the four `windmill` ×4 entries at bars 32, 36, 80 and 84 with:

   ```json
   {"bar": 32, "beat": 1, "move": "windmill", "repeat": 2, "why": "..."},
   {"bar": 33, "beat": 1, "move": "pendulum_roll", "repeat": 2, "mirror": true, "why": "..."},
   {"bar": 36, "beat": 1, "move": "windmill", "repeat": 2, "mirror": true, "why": "..."},
   {"bar": 37, "beat": 1, "move": "pendulum_roll", "repeat": 2, "why": "..."}
   ```

   Do the same at bars 80, 81, 84 and 85. The `mirror` on the first `pendulum_roll` is required; without it the right hand jumps.
3. *(Done in v1 on 2026-12-08.)* **BLKKK, chorus B: one triplet windmill, then rotate.** Tested result: travel 1.58 → 1.60, swaps 47 → 50. Replace `windmill_trip` ×2 at bar 6 and `uncross` ×2 at bar 7 with:

   ```json
   {"bar": 6, "beat": 1, "move": "windmill_trip", "repeat": 1, "why": "..."},
   {"bar": 6, "beat": 3, "move": "uncross", "repeat": 1, "why": "..."},
   {"bar": 7, "beat": 1, "move": "pendulum_roll_trip", "repeat": 2, "why": "..."}
   ```

   Do the same at bars 50–51. Chorus 2 (bars 26–27) is mirrored: `"mirror": true` on the windmill and the uncross, but **not** on the `pendulum_roll_trip`. With it mirrored, the right hand jumps into verse 2. Do **not** shorten the pre-chorus (bar −2) or build (bar 40) windmills: both variants tested there jump into the next section.
4. **BLKKK, break: sway instead of rest.** Tested result: travel 1.58 → 1.60. Replace `slow_wave` ×5 at bar 15 with `slow_wave` ×2 (`"alternate": true`) at bar 15 and `wall_sway` ×3 at bar 17.
5. **More walls, same hand path.** Replacing `pendulum` with `pendulum_sway` (for example at Under Control bars 8–11) adds a wall every beat. Hand travel stays the same, but the body sways more.
6. **Only if the user still wants more:** add wider moves in Phase E. One example is `pendulum_wide`, with the pair at ±4 to ±6.

### Phase E — Fix or add a move (AI, only when Phase D calls for it)

- **E1.** Open `Chart Prep/dance_moves.py`, find `MOVES = {`, and copy the closest existing move as a template. The event forms are documented at the top of the file:
  - `('note', beat, 'L'|'R'|'B', gx, gy)`
  - `pair(beat, (lx, ly), (rx, ry), rail_left, rail_right)`
  - `('wall', beat, 'left'|'right')`, where `'left'` blocks the left half and the body goes right
  - `('crouch', beat)`
  - rails are `[(beat, gx, gy), ...]`
- **E2.** Follow these coordinate rules:
  - Use integers only.
  - Keep gx between −6 and 6 and gy between −4 and 5.
  - A pair stays at least 2 steps apart.
  - When the hands cross, one hand is at least 2 steps above the other; prefer 4–5.
  - No target goes on the blocked side of a wall in the same beat.
  - The move ends where its `follow` rule says the next move begins.
- **E3.** Set `follow`, `feel`, `energy` and `technique` honestly.
- **E4.** Run `"$PY" -X utf8 "Chart Prep/dance_moves.py"`. It must report `OK`. If it lists problems, fix the coordinates or the `follow` value. Never delete the check.
- **E5.** Rebuild the sampler for that tempo (`--sampler E2oArmXzPfo` for straight moves, `--sampler q604eed4ad0` for triplet moves). If it reports that the sampler does not fit, open `sampler()` in `build_dance.py`: from the second move on, set `repeat` to the minimum.
- **E6.** Use the new move in the timeline, rebuild, log the change, and ask the user to try it in the sampler.

Template:

```python
    'pendulum_wide': {
        'follow': 'both', 'beats': 2, 'feel': 'straight', 'energy': 3,
        'technique': 'pendulum with the pair parked at the edge of reach: a bigger weight shift.',
        'events': flat(pair(0, (4, 0), (6, 0)), pair(.5, (-1, -3), (1, -3)),
                       pair(1, (-6, 0), (-4, 0)), pair(1.5, (-1, -3), (1, -3))),
    },
```

### Phase F — Publish (AI, after the user approves)

- **F1.** The Status log must contain the user's line `APPROVED <song> <variant>`, for example `APPROVED Under Control v1`.
- **F2.** Keep a copy of the export you are about to replace, outside `Songs/`:

  ```bash
  mkdir -p "Chart Prep/dance/replaced"
  cp "Songs/Sebastian Gampl - Under Control (Master).synth" "Chart Prep/dance/replaced/Sebastian Gampl - Under Control (Master, replaced 2026-12-DD).synth"
  ```

- **F3.** Publish:

  ```bash
  "$PY" -X utf8 "Chart Prep/build_dance.py" E2oArmXzPfo --variant v1 --publish
  ```

  Leave out `--variant v1` if the user approved v0. This builds `Chart Prep/dance/out/<Artist - Title (Master)> (publish candidate).synth` with the real title. It runs every gate, and only then replaces the file in `Songs/` and verifies it again, printing `published ...`. A non-zero exit means `Songs/` was not changed.
- **F4.** Run `"$PY" -X utf8 "Chart Prep/pack_synth.py" verify "Songs/<file>"`, then `synth_diff.py` with v2 against the published file. The diff must show only `SAME` lines.
- **F5.** *USER.* Copy the published file to the headset, remove that song's drafts, and play it once from start to finish.
- **F6.** Log the result. Tell Codex in the Status log that the editable source for this song is now `Chart Prep/dance/<id>[.v1].timeline.json`, built with `build_dance.py`. `Chart Prep/charts/<id>.json` is no longer the source.

### Phase G — Roll the method out to the other 11 songs (later)

Start only after both songs have `APPROVED` lines and the published files have played on the headset. For each song:

- **G1.** Run `song_analysis.py <id>`, with `--bpm` and `--anchor` if `timing.json` is unverified. Adjust `--anchor` until every 16-bar window in the drift table is within ±10 ms. Check three audible hits (beginning, middle and end) against the bar tabs.
- **G2.** Read `bars.txt` and write a section map: a new section wherever loudness or the tab pattern changes for more than a bar. Note silent downbeats.
- **G3.** Decide the feel. If the triplet columns carry the hits in most sections, the song is triplet; otherwise it is straight.
- **G4.** If the song's tempo or feel has fewer than 10 fitting moves (for example a slow half-time song, or one above 140 BPM), add moves first (Phase E). Then run `--sampler <id>` and play the sampler on the headset before writing the chart.
- **G5.** Write the timeline:
  1. The hook first: 8 bars, played three times, varied by `mirror`, then `vflip` or the ending.
  2. A lift before each hook.
  3. Rests in the breaks.
  4. Rotations on riffs.
  5. Sways on grooves and vocals.
  6. Accents only for the last hit.
- **G6.** Build, check the gates and per-section lines, preview, log, then run phases B, C and F for that song.

## Gates

`build_dance.py` and `dance_metrics.py` enforce these gates. Do not change them to make a chart pass.

| Gate | Target | Why |
| --- | --- | --- |
| `nps` | 2.8–6.0 | Targets per second. Codex's BLKKK was 6.9. |
| `travel_per_s` | 1.45–2.6 | Mean hand speed. The references run 1.4–2.2. |
| `speed_p99` | ≤ 6.5 | The fastest 1% of motion; above this, a move reads as a teleport. |
| `centroid_sd_x` | 0.18–0.34 | How far the body's midpoint travels sideways. |
| `weight_swaps_per_min` | 40–100 | How often the midpoint crosses from one side to the other. |
| `parallel_pct` | 55–85 | How much of the time the hands move the same way, instead of scissoring. |
| `crossed_pct` | 6–32 | Some crossing, but not most of the song. |
| `crossed_ygap` | ≥ 0.20 | One hand clearly above the other while crossed. |
| `handgap_mean` | 0.34–0.55 | Arms not parked wide. |
| `rail_pct` | 10–45 | Held sounds get rails. |
| `gap_half_pct` | ≤ 72 | Not a relentless stream of 8ths. |
| `gap_beat_pct` | ≥ 12 | Room to breathe on the beat. |
| `snap_pct` | ≥ 60 | Coordinates sit on the editor grid. |
| `rotations` | ≥ 12 | Stronger-style circles and rolls. |
| `side_walls` | ≥ 24 | Dragostea-style sway. |
| `sway_runs` | ≥ 3 | Runs of at least 4 alternating walls. |
| `wall_conflicts` | 0 | No target behind a wall. |
| `reach_violations` | 0 | Everything within reach. |

On top of the metric gates:
- The build exits with 0 and prints no `PROBLEM` line.
- Every `note:` line is fixed or explained in the Status log.
- `pack_synth` verification passes (part of every build).
- `synth_diff.py` against v2 shows only `SAME`.
- The headset confirms the result.

## Manual blockers (only the user can do these)

1. **Phase C:** play the two v1 charts (or Codex's pilot packages) and give timestamped feedback: `song | build | m:ss | what it felt like | one change to try`.
2. **Phase F:** write the `APPROVED` line for each song, then play the published file once.
3. **Crouch walls:** before any build with crouch walls is kept, play one on the headset and say whether it starts and whether the duck reads.

## Status log

| Date | Who | Step | Result | Next |
| --- | --- | --- | --- | --- |
| 2026-12-08 | Claude | Groundwork | Measured Codex's exports against 4 references, found the problems in the table above, and corrected both anchors (UC 0.482, BLKKK 55.286). | — |
| 2026-12-08 | Claude | Tools | Built `song_analysis`, `dance_moves` (21 moves, self-check OK), `build_dance` (crouch walls, `skip`, `--variant`, safe `--publish`, feel guard), `dance_metrics`, `dance_preview` and `synth_diff`. Created `Chart Prep/.venv` from `requirements.txt`. | — |
| 2026-12-08 | Claude | Drafts | UC v0/v1 and BLKKK v0/v1 built. All 18 gates pass, exit 0, 3 crouch walls each, 0 structural differences from v2. Samplers rebuilt (2 crouch walls each). | Phase B (USER) |
| 2026-12-08 | USER | Phase B, first test | None of the six files opened. v2 still opens (copy placed at the workspace root). | Find the cause |
| 2026-12-08 | Claude | Packaging fix | Zip containers were identical to v2. The JSON key order differed from v2 and all 28 downloaded charts, which share one editor order; crouch walls and a shared Ogg name were the other differences. `build_dance.py` now writes the editor order and gives drafts their own Ogg name; crouches are opt-in (`--crouches`); `synth_diff.py` checks key order. Rebuilt samplers, UC v0/v1/v1 crouch and BLKKK v0/v1, all with 0 differences from v2. Made load tests A (v2 renamed) and B (A in `pack_synth` key order). | Phase B second test (USER) |
| 2026-12-08 | Claude | Phase D (standing feedback "Master too easy") | Folded intensity levers 2 and 3 into both v1 timelines. In BLKKK chorus 2, the last rotation stays unmirrored (mirrored, it jumped into verse 2). UC v1: travel 1.70, 50.4 swaps/min, 4.51 nps. BLKKK v1: travel 1.61, 51.0 swaps/min, 4.32 nps; chorus B sections run 6.5–6.7 nps. Previous v1 timelines kept in the session scratchpad only. | — |
| 2026-12-08 | Claude | Phase A | 21 moves OK. UC v0/v1/v1 crouch and BLKKK v0/v1: exit 0, 18/18 gates, 0 targets on silence, 0 structural differences from v2 including key order. The four test files are copied to `Chart Prep/dance/headset/` (byte-identical to the builds). | Phase B second test (USER) |
| 2026-12-08 | USER | Phase B, second test | All four failed, including load test A. v2 still works. | Find the cause |
| 2026-12-08 | Claude | Diagnosis | Load test A equals v2 except Name, AudioName, file name and the audio entry's `external_attr`, so the key order is ruled out. Added `--release-copy` (real title, real Ogg name, the Songs/ file name, written to `dance/headset/`). The Ogg entry is now written like v2's (0x81B60000, deflate level 5, the file's own date). The UC release copy matches v2 in every zip and JSON attribute except the chart content. Built UC v1 and BLKKK v1 release copies, 18/18 gates each. | Phase B third test (USER): replace UC, add BLKKK, restart the game |
| 2026-12-08 | USER | Facts | Files are moved over USB. Failing songs appear in the list but do not start when Start is pressed. | — |
| 2026-12-08 | Claude | Load test C | Load test A with v2's Ogg entry attributes. The Ogg entry now matches v2's exactly; only Name and AudioName differ. | Third test (USER): 3 files in `dance/headset/` |
| 2026-12-08 | USER | Third test | Only load tests A and C were played: A does not start, C starts. The two charts were not tested. | — |
| 2026-12-08 | Claude | Root cause and fix | Confirmed cause: the Ogg entry's zip attribute. `build_dance.py` writes it like v2's, and now also keeps `Offset` under one beat (BLKKK 55286 → 417 ms). Rebuilt the release copies, all drafts and both samplers; every Ogg is stored like v2's; all real builds pass 18/18. Load test C was moved to `dance/out/load tests/`. Codex must apply the same Ogg fix in `pack_synth.py` and repack `Songs/`. | Next test (USER): 2 files in `dance/headset/` |
| 2026-12-08 | USER | Headset, v1 release copies | **Both start and play:** Under Control v1 (`27077be4…`) and BLKKK v1 (`facae1fd…`), the files in `dance/headset/`. | Phase C feedback |
| 2026-12-08 | Claude | Handover | The user handed the work to Codex. The three load-test files are deleted, and the status, packaging explanation, Phase B and blockers are corrected. Codex's plan is now the active plan. | Codex |
