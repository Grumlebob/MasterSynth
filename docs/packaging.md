# Packages and the headset

## What a package holds

A `.synth` file is a zip encrypted with the Synth Riders editor's custom-song password (kept locally in
`mastersynth/shared/zip_key.py`). The game opens ours when it holds exactly these four entries, in this order:

1. `beatmap.meta.bin`: the song metadata, including `Beatmapper` (**Grumbo**, `pack_synth.MAPPER`; a chart JSON
   packed directly may set its own `mapper`) and the `Track` with only **Master** populated;
2. `track.data.json`: the chart, with integer timeline keys on 1/64-beat ticks;
3. `<Artist> - <Title>.png`: the cover, named after the song like the Ogg (symbols such as `&` are left out);
4. `<Artist> - <Title>.ogg`: the exact prepared recording, whose SHA-256 matches `timing.json`.

The cover and the Ogg entries carry the external attributes `0x81B60000`. `python -m mastersynth check-packages`
checks all of this for every file in `Songs/`.

The editor's beat grid offset is kept under one beat: targets are stored in absolute time, so the offset only places
the grid lines. The packer verifies every package by reading it back before it replaces anything.

## Lessons from packages that would not start

- **A package can show in the song list with its cover and still not start.** In December 2026 none of the first
  packages started. The cause was the Ogg entry's zip file attributes: they must be `0x81B60000`, as in a package the game
  is known to open. The JSON key order, blamed first, was not the problem.
- Compare a new package against one the game is known to open, down to the zip attributes:
  `python -m mastersynth diff "Songs/<known good>.synth" "<new>.synth"` compares their structure, and exits with 1 on
  a difference.
- With the old `cover.png` entry the list showed no art until the song was selected; the cover is now named after the
  song. Whether that fixed the list is still being confirmed on the headset.
- The list may keep what it read when it first imported a song: a copy under a new file name still showed the old
  mapper. See the open test in [song corrections](../songCorrections.md#packages-cover-and-mapper).

## A headset round

1. Copy the packages to the headset over USB, next to the other custom songs.
2. Test **at most four files per round**, each answering one question, and write down what each result would mean
   before playing.
3. Record exactly which files were played, and the timestamp of every issue, as
   `timestamp → what it felt like → one change to try`.
4. Add the results to the song's section in [songCorrections.md](../songCorrections.md). Only headset play confirms a
   change; offline checks passed on every package that failed to start.

Keep dated test copies in `Headset test/` (local only), never in `Songs/`.

## Reopening a package in the editor

The package keeps the exact audio and the section bookmarks, so it reopens in the Synth Riders editor
([official editor tutorial](https://www.youtube.com/watch?v=ZQdTKTsWi-c)). Edits made there do not flow back into
the timeline; make lasting changes in the timeline and rebuild.

`python -m mastersynth pack pack <chart.json> <audio.ogg> <output.synth> [--cover PNG]` packs a chart JSON directly
(outside `Songs/`), and `python -m mastersynth pack verify <file.synth> --compatible` checks one package.
