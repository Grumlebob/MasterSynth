# MasterSynth: guide for agents

Make original **Master-only** Synth Riders charts that feel like dancing. The player should settle into a groove,
recognize a move when the music brings it back, and feel the big changes in the song through their hands and body.

## Start here

- [README.md](README.md): setup, the commands and the repository layout.
- [docs/crafting-a-song.md](docs/crafting-a-song.md): the loop for one song, from recording to headset.
- [songCorrections.md](songCorrections.md): every headset round's feedback, song by song, and which songs are
  final. Read a song's section before reworking it, and add new feedback there.
- [docs/](docs/): the timeline reference, the move library, the publish checks and gates, the reference charts,
  packages and the headset, and the architecture.

Run everything from the repository root as `python -m mastersynth <command>` with the root `.venv`.

## Rules

- **This repository is public** (`Grumlebob/MasterSynth`). Commit only code, timelines, analysis data and docs. The
  recordings, covers, `.synth` packages, `data/history.zip` and `mastersynth/shared/zip_key.py`, which holds the
  editor's zip password, stay local; `.gitignore` enforces this. Never write the password into tracked code.
- **Commit locally; push only when the owner asks.**
- **Only headset play confirms a change.** Offline checks passed on every package that once failed to start.
  Record feedback as **timestamp → what it felt like → one change to try**, and report exactly what was played.
- **Fix the system, not one song.** Feedback that would apply to every chart becomes a gate, a move or a recraft
  pass, so the next chart gets it too. Keep the difficulty: the owner likes the charts hard.
- **Final charts stay as played.** A timeline with `final` is skipped by recraft and guarded by `--publish`. Too Easy
  is never changed again. Remove `final` only when the owner reopens a song.
- **Removed moves stay out** of the library: `shoulder_roll`, `shoulder_roll_trip`, `center_propeller`,
  `compact_roll` and `hip_lift` (see [publish checks](docs/gates.md#removed-moves)).
- **One current export per song.** Keep one Master package per song in `Songs/` and one editable timeline in
  `data/dance/`. Earlier versions go into `data/history.zip` (recraft does this itself), finished plans into
  `Plans/historical/`, and headset test copies into the local `Headset test/` folder.
- **Other agents work here too.** Check file modification times, running recraft or publish jobs and other worktrees
  before editing. Change shared files with exact edits, never by rewriting a whole file from an older copy.
- **Prove a code change leaves the charts alone.** Run `python -m unittest`, then rebuild every timeline and package
  as [architecture](docs/architecture.md#checking-a-change) describes. A change that is meant to alter charts gets
  republished, song by song, through `--publish`.
- **Keep the docs current.** `docs/moves.md` and `docs/metrics.md` are generated (`moves --markdown`,
  `metrics --markdown`), and the tests fail when they, or a command named in the docs, drift from the code.

## Current state (2026-12-14)

- 34 packages in `Songs/`: 33 songs plus the separate Too Easy V2. All pass their publish checks and
  `check-packages`; the beat-led charts cover at least 90% of their strong hits.
- Too Easy and Hustlin' Pirates are final. Beggin', BLKKK SKKKN HEAD, Yale Yale, GOOBA, Water and I Dare You were
  reopened and rebuilt and await headset checks, as do the songs reworked since; see the
  [status table](songCorrections.md#status).
- The song list's cached mapper ("Codex" instead of Grumbo) has an open headset test; see
  [packages](songCorrections.md#packages-cover-and-mapper).
- The code was reorganised into feature slices on 2026-12-14 without changing any chart
  ([plan](Plans/historical/Vertical%20Slice%20Restructure.md)).
