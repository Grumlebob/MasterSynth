# Vertical slice restructure (2026-12-14)

The owner asked for the vibed system to be cleaned up: remove old files, methods and stale legacy, organise the code as vertical slices, and make the docs neat so crafting a custom song is easier and better.

## Baseline (before any change)

- `c176f7b` committed the finished, previously uncommitted 2026-12-11 full-catalog pass unchanged.
- 54 unit tests pass (`test_chart_workflow`, `test_final_guard`).
- All 36 timelines rebuild to their committed preview charts byte for byte (`git status` stays clean).
- All 33 rebuildable packages (32 catalog tracks plus Too Easy V2) rebuild with identical decrypted members; only `beatmap.meta.bin` `ModifiedTime` differs.
- `review_tools/checkpackages.py` passes all 34 files in `Songs/`.

The restructure must keep all four results. It changes structure, names and docs, not charts.

## Target layout

```
mastersynth/            code, one folder per slice; run with python -m mastersynth <command>
  shared/               paths (one data root, env override for tests) and the local zip key
  prepare/              recording checks and the beat analysis
  music/                standout peaks, strong hits, music changes
  moves/                the move library and its self-check
  build/                timeline -> chart, flow checks, fit, publish, final guard
  gates/                dance metrics, challenge checks, packaged movement audit
  recraft/              rework a timeline toward the gates
  package/              .synth packing and verification, package checks, structure diff
  preview/              the browser preview and the upcoming-recordings page
  review/               finalize helpers: spikes, bar view, re-amplify, mark final
data/                   was Chart Prep: timing.json, upcoming.json, dance/, analysis/, local audio/, covers/, history.zip
docs/                   how to craft a song, timeline reference, moves, gates, references, packaging
```

Each slice keeps its tests beside its code.

## Removed

- The first generator: `build_charts.py`, `choreography.py`, `dance_phrases.py`. Nothing current imports them, and its charts were the "insanely boring" first batch.
- `dance_preview.py` (a one-line wrapper) and the one-off session scripts in `review_tools/`. The five documented helpers become commands. Git history keeps the rest.
- Finished plans move to `Plans/historical/`.

## Steps

1. Move the code with `git mv` and centralise paths. Rewrite imports and keep module names.
2. Add the command dispatcher and convert the documented review tools.
3. Split the tests by slice and replace the isolated-copy test's file list with the data-root override.
4. Move the data folder, `.gitignore` entries, the local files and the virtual environment.
5. Rewrite the docs: README as the crafting guide, AGENTS.md as rules, and `docs/` by topic. Update the commands in songCorrections.md.
6. Re-run the four baseline checks. Remove the three merged choreography worktrees after checking their ignored files.

## Status: done (2026-12-14)

- [x] Code moved into `mastersynth/` slices with `git mv`; one `shared/paths.py`, one track lookup, one zip key reader.
- [x] `python -m mastersynth <command>` dispatcher; the four review tools and the package check became commands.
- [x] Tests split by slice (61 now), `MASTERSYNTH_ROOT` replaces the copied-code test, generated docs are tested.
- [x] `Chart Prep/` became `data/`; `.gitignore` and the root `.venv` (pinned `requirements.txt`) follow.
- [x] Removed: the first generator, the preview wrapper, the upcoming-recordings page and data, the one-off
  `review_tools` scripts and shell scripts, the retired move definitions, the `charts/` fallback in the audit and two
  unused constants. `timing.json` lists Under Control with the other tracks.
- [x] Added `new-song` (Ogg, cover, track, analysis, peaks, hits and a buildable starter timeline) after an isolated
  trial: recraft took the starter to everything but the crossovers.
- [x] Docs: README, `docs/` (crafting a song, timeline reference, generated moves and metrics, publish checks,
  references, packaging, architecture), a short AGENTS.md, songCorrections pointers. Finished plans moved to
  `Plans/historical/`.
- [x] Verified after the change with the new environment: 61 tests pass, all 36 timelines rebuild to their committed
  preview charts, all 34 packages rebuild with identical decrypted members, and `check-packages` passes on 34.

Not done: the three worktrees `synth-choreography-1`, `-2` and `-2-reopened` stay. They are clean and their commits
are in `main`, but their ignored files hold material found nowhere else: 37 playtest and A/B headset packages
(`Headset test/Agent 1`, `Dead Wrong A/B`, `Girls A/B` and others), preview screenshots, comparison notes, and six
2026-12-10 pre-recraft timelines missing from the primary `data/history.zip`. Their `Chart Prep/audio` and `covers`
junctions now point at the primary's `data/audio` and `data/covers`. Next: the owner says which A/B packages still need a
headset round; then copy those and the six timelines into the primary checkout and remove the worktrees with
`git worktree remove`.
