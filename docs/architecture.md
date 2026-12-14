# Architecture

The code is organised by what you are doing to a song, not by technical layer. Each folder of `mastersynth/` is one
step of making a chart and holds that step's code, its command and its tests.

| Slice | Commands | What it owns |
| --- | --- | --- |
| `prepare/` | `new-song`, `analyse`, `grid` | Encoding the recording, the beat grid and the onset analysis (`song_analysis`), landmark timing (`audio_grid`) |
| `music/` | `peaks`, `changes` | Standout peaks and strong hits (`music_peaks`), where the music changes (`music_changes`) |
| `moves/` | `moves` | The move library and its geometry: placing, mirroring, stretching, bouncing rails, the self-check (`dance_moves`) |
| `build/` | `build` | Timeline to chart: expanding moves, flow checks, cue and peak review, `--fit`, publishing, the final guard (`build_dance`) |
| `gates/` | `metrics`, `audit` | The reference-calibrated metrics and challenge checks (`dance_metrics`), the packaged movement audit (`audit_charts`) |
| `recraft/` | `recraft`, `swap` | The automatic rework toward the gates (`recraft`), and one move swapped with its accents (`swap`) |
| `package/` | `pack`, `check-packages`, `diff` | Writing and verifying `.synth` files (`pack_synth`), the headset layout check, structure diffs |
| `preview/` | `preview` | The browser player (`preview.py`, `preview.html`) |
| `review/` | `spikes`, `barview`, `reamplify`, `mark-final` | Finalizing helpers for one song |
| `shared/` | | Paths, the track manifest, the zip password and test fixtures |

`python -m mastersynth <command>` (`mastersynth/__main__.py`) maps each command to its module's `main()`.

`build` uses `moves`, `music`, `gates` and `package`. `recraft` works through `build`, and the `review` helpers use
both. Two links run the other way: `music_changes` renders charts through `build` to compare them with the music,
and the move self-check borrows the audit's close-hands test from `gates`. Nothing uses `review` or `preview`.

## Data

```text
data/timing.json                 one track per recording: id, artist, title, Ogg path and SHA-256, duration,
                                 bpm and anchor, landmarks, the package name in Songs/
data/dance/<id>.timeline.json    the editable chart (docs/timeline.md)
data/dance/<id>.json             the built preview chart in absolute seconds; build writes it
data/analysis/<id>-beats.json    per-beat band onsets on the timeline's grid (analyse)
data/analysis/<id>-bars.txt      the readable onset tab and grid-drift check (analyse)
data/analysis/<id>-peaks.json    standout peaks, cached against the Ogg's hash (peaks)
data/analysis/<id>-hits.json     strong kick and snare hits (peaks)
data/analysis/<id>-changes.json  music changes per bar (changes)
data/audio/, data/covers/        the recordings and covers (local only)
data/known-good/                 packages the game is known to open and the charts they came from (local only)
Songs/                           the published packages (local only)
```

`mastersynth/shared/paths.py` is the only place that knows these locations. Set `MASTERSYNTH_ROOT` to run any command
against a copy; the tests do this to prove `--check-only` writes nothing.

## Adding a move

1. Add an entry to `MOVES` in `moves/dance_moves.py` with `beats`, `feel`, `energy`, `follow`, a `technique` line
   naming the reference passage it adapts, and its `events`. Mark it `'figure': True` if it is a dance figure and
   `'shaped': True` if its rails must not get the timeline's bounce. `chain()` builds a rail figure with a target at
   every turning point.
2. Run `python -m mastersynth moves`: every move must join itself, keep its rails under 5.5 units/s and keep its hands
   apart at 96 and 130.128 BPM.
3. Regenerate the reference: `python -m mastersynth moves --markdown > docs/moves.md`.
4. Add it to recraft's figure lists in `recraft/recraft.py` if recraft should place it.

## Adding a gate

Metric gates live in `TARGETS` in `gates/dance_metrics.py` as `name: (minimum, maximum, why)`; the `why` should say
what the references measured and which feedback asked for it. Calibrate on the reference folder with
`python -m mastersynth metrics --references <folder>`, add the gate to `WAIVABLE` only if a liked style may break it,
and regenerate `docs/metrics.md` with `python -m mastersynth metrics --markdown > docs/metrics.md`. Then rebuild every
song: a new gate applies to the whole catalog.

## Checking a change

```sh
python -m unittest                 # every slice's tests, the generated docs and the command list
python -m pyflakes mastersynth     # optional: unused imports and undefined names
python -m mastersynth unchanged    # rebuild every song and compare it with what is published
```

The tests read the real catalog, the local recordings and `data/known-good/`. Before committing a change to shared
code, also run `unchanged` to confirm it changes no chart it did not mean to. It rebuilds every timeline, Too Easy
V2 included, into a temporary folder and compares the preview chart with `data/dance/<id>.json` and the package with
the one in `Songs/`, entry by entry; only `ModifiedTime` in `beatmap.meta.bin` may differ. It exits with 1 on any
difference, and `unchanged <id>` checks one song.

The 2026-12-14 restructure passed this check: every preview chart and all 34 packages came out identical.
