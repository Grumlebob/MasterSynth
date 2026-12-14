# MasterSynth: guide for agents

Make original **Master-only** Synth Riders charts that feel like dancing. The player should settle into a groove,
recognize a move when the music brings it back, and feel the big changes in the song through their hands and body.

## Start here

- [README.md](README.md): setup, the commands and the repository layout.
- [docs/crafting-a-song.md](docs/crafting-a-song.md): the loop for one song, from recording to headset.
- [songCorrections.md](songCorrections.md): each song's state, the open notes for reworked songs and the lessons
  behind the gates. Add new feedback there. Rounds before 2026-12-14 are in
  [docs/history/](docs/history/song-corrections-2026-12.md): read a song's old log there only when it helps.
- [docs/](docs/): the timeline reference, the move library, the publish checks and gates, the reference charts,
  packages and the headset, and the architecture.

Run everything from the repository root as `python -m mastersynth <command>` with the root `.venv`.

## Rules

- **This repository is public** (`Grumlebob/MasterSynth`). Commit only code, timelines, analysis data and docs. The
  recordings, covers, `.synth` packages, `data/known-good/` and `mastersynth/shared/zip_key.py`, which holds the
  editor's zip password, stay local; `.gitignore` enforces this. Never write the password into tracked code.
- **Commit locally; push only when the owner asks.**
- **`Songs/` always holds the best version.** The owner runs no commands and plays the songs in a later batch
  (2026-12-14). Publish each improvement to `Songs/` as soon as it passes, commit it, and keep reworked songs
  reopened until the owner has played them; do not ask the owner to run `mark-final` or any other command.
- **Only headset play confirms a change.** Offline checks passed on every package that once failed to start.
  Record feedback as **timestamp → what it felt like → one change to try**, and report exactly what was played.
- **Fix the system, not one song.** Feedback that would apply to every chart becomes a gate, a move or a recraft
  pass, so the next chart gets it too. Keep the difficulty: the owner likes the charts hard.
- **Every song is final.** On 2026-12-14 the owner settled the catalog: each package in `Songs/` is that song's
  version. Every timeline carries `final`, so recraft skips it and `--publish` refuses any change the player would
  meet. Too Easy is never changed again. Remove `final` only when the owner reopens a song.
- **Removed moves stay out** of the library: `shoulder_roll`, `shoulder_roll_trip`, `center_propeller`,
  `compact_roll` and `hip_lift` (see [publish checks](docs/gates.md#removed-moves)).
- **One version per song, no A/B copies.** `Songs/` holds one Master package per song, plus Too Easy V2, and
  `data/dance/` one editable timeline for each. Git keeps earlier timelines, and packages rebuild from them, so there
  are no archives or test copies. A reopened song is published straight to `Songs/` and played from there. Delete a
  plan when its work is done; Git keeps it.
- **Other agents work here too.** Check file modification times, running recraft or publish jobs and other worktrees
  before editing. Change shared files with exact edits, never by rewriting a whole file from an older copy.
- **Prove a code change leaves the charts alone.** Run `python -m unittest` and `python -m mastersynth unchanged`
  ([architecture](docs/architecture.md#checking-a-change)). A change that is meant to alter charts needs the owner to
  reopen the songs, which are then republished one by one through `--publish`.
- **Keep the docs current.** `docs/moves.md` and `docs/metrics.md` are generated (`moves --markdown`,
  `metrics --markdown`), and the tests fail when they, or a command named in the docs, drift from the code.

## Current state (2026-12-14)

- 34 packages in `Songs/`: 33 songs plus Too Easy V2, all final except Under Control, I Dare You, POWER, Be Alright, Save Me, Only Be Me
  and Dead Wrong Intro, which the owner reopened on 2026-12-14 and which wait for headset play before `mark-final`. All pass their publish checks and
  `check-packages`; the beat-led charts cover at least 90% of their strong hits. Unplayed checks for a song that is
  reopened are in the [status table](songCorrections.md#status).
- The Last Ride and Money For Nothing were dropped on 2026-12-09; their data was removed on 2026-12-14.
- The headset's song list may still show an old cached mapper ("Codex" instead of Grumbo); see
  [packages](songCorrections.md#packages-cover-and-mapper).
- The code was reorganised into feature slices on 2026-12-14 without changing any chart.
