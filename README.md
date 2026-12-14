# MasterSynth

Tools for making original **Master** charts for [Synth Riders](https://synthridersvr.com/) that feel like dancing. You
describe a song bar by bar as a timeline of named dance moves. The tools build it into a chart, check it against
gates measured on 26 well-loved community charts, and package it as a `.synth` file the game opens.

A good Master chart lets the player settle into a groove, recognize a move when the music brings it back, and feel
the big changes in the song through their hands and body. The gates keep a chart hard enough and full of dance
figures. The headset decides whether it is fun.

## Set up

You need Python 3.13 and the Synth Riders editor's custom-song zip password.

```sh
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt      # .venv/bin/python on macOS and Linux
```

Save the password in `mastersynth/shared/zip_key.py` as the single line `ZIP_PASSWORD = b"..."`. `.gitignore` keeps
that file local; never write the password anywhere else. FFmpeg comes with `imageio-ffmpeg`, and an `ffmpeg` on your
`PATH` takes precedence.

Run every command from the repository root:

```sh
python -m mastersynth --help                 # all commands
python -m mastersynth build <id> --help      # one command's options
python -m unittest                           # the tests (they use the local recordings and data/known-good/)
python -m mastersynth unchanged              # after a code change: every chart still builds the same
```

## Make a song

```sh
python -m mastersynth new-song song.mp3 --id my-song --artist "Artist" --title "Title" --bpm 128 --anchor 0.52 --cover art.jpg
python -m mastersynth recraft my-song                       # optional: a first pass toward the gates
python -m mastersynth build my-song --check-only            # flow, peaks, strong hits and challenge checks
python -m mastersynth preview                               # play it against the recording
python -m mastersynth build my-song --publish               # every gate, then Songs/<Artist> - <Title> (Master).synth
```

[Crafting a song](docs/crafting-a-song.md) walks through the whole loop: preparing the recording, listening,
choreographing the hook, building, previewing, publishing and playing it on the headset.

## Documentation

| Read | When you want to |
| --- | --- |
| [Crafting a song](docs/crafting-a-song.md) | make or rework a chart, from recording to headset |
| [Timeline reference](docs/timeline.md) | look up any field of `data/dance/<id>.timeline.json` |
| [Move library](docs/moves.md) | pick a move: length, feel, energy, what it does (generated) |
| [Publish checks](docs/gates.md) | understand a failing gate and the feedback behind it |
| [Metric gates](docs/metrics.md) | see every metric's range (generated) |
| [Reference charts](docs/references.md) | study the community charts the moves and gates come from |
| [Packages and the headset](docs/packaging.md) | install a chart on the headset, debug a package that won't start |
| [Architecture](docs/architecture.md) | change the code: the slices, the data and how to add a move or a gate |
| [Song corrections](songCorrections.md) | each song's state, open feedback and the lessons behind the gates ([history](docs/history/song-corrections-2026-12.md)) |

## Repository layout

```text
mastersynth/   the tools, one folder per step of making a chart (see docs/architecture.md)
data/          timing.json (the recordings), dance/ (timelines and preview charts), analysis/ (beats, peaks, hits)
docs/          the guides above
Songs/         the published .synth packages (local only)
```

The recordings (`data/audio/`), covers (`data/covers/`), the packages in `Songs/` and the packages the tests compare
against (`data/known-good/`) stay on the local machine: the repository is public and they are copyrighted or
third-party content. `.gitignore` enforces this.
