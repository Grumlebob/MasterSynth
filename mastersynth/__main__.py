"""MasterSynth: craft Synth Riders Master charts that feel like dancing.

    python -m mastersynth <command> [arguments]
    python -m mastersynth <command> --help

Run from the repository root with the project's virtual environment. README.md walks through a song.
"""
import importlib
import sys

# Command: (module, one-line summary), in the order a song is made.
COMMANDS = {
    'new-song': ('mastersynth.prepare.new_song',
                 'Add a recording: Ogg, cover, timing.json track, analysis and a starter timeline'),
    'analyse': ('mastersynth.prepare.song_analysis',
                'Measure a prepared Ogg on its beat grid: analysis/<id>-beats.json and a readable bar tab'),
    'grid': ('mastersynth.prepare.audio_grid', 'Check the beat grid against the landmarks in data/timing.json'),
    'peaks': ('mastersynth.music.music_peaks', "List the recording's standout peaks and how the chart answers them"),
    'changes': ('mastersynth.music.music_changes', 'Show where the music changes and whether the chart changes too'),
    'moves': ('mastersynth.moves.dance_moves', 'Self-check the move library, or print it with --markdown'),
    'build': ('mastersynth.build.build_dance', 'Build a timeline: preview chart, --check-only review, --publish'),
    'recraft': ('mastersynth.recraft.recraft', 'Rework a timeline toward the gates while keeping its musical plan'),
    'swap': ('mastersynth.recraft.swap', 'Swap one move of a reopened timeline, moving its accents with it'),
    'preview': ('mastersynth.preview.preview', 'Play the preview charts against the recordings in a browser'),
    'spikes': ('mastersynth.review.spikes', 'Find the seconds that ask the most of the player'),
    'barview': ('mastersynth.review.barview', 'Print the moves, accents, walls and targets of a bar range'),
    'reamplify': ('mastersynth.review.reamplify', 'Answer a peak inside a figure by enlarging the figure'),
    'metrics': ('mastersynth.gates.dance_metrics', 'Measure exported charts, or a folder of reference charts'),
    'audit': ('mastersynth.gates.audit_charts', 'Audit the hand paths of the source charts or one package'),
    'check-packages': ('mastersynth.package.check_packages', 'Check every Songs/ package for the headset layout'),
    'diff': ('mastersynth.package.synth_diff', 'Compare the structure of two .synth packages'),
    'pack': ('mastersynth.package.pack_synth', 'Pack or verify a .synth file from a chart JSON directly'),
    'mark-final': ('mastersynth.review.mark_final', 'Freeze a published chart the player has approved'),
    'unchanged': ('mastersynth.build.unchanged',
                  'Rebuild every song and report any preview chart or package that differs from the published one'),
}


def usage():
    width = max(map(len, COMMANDS))
    rows = '\n'.join(f'  {name:<{width}}  {summary}' for name, (_, summary) in COMMANDS.items())
    return f'{__doc__}\nCommands:\n{rows}\n'


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[0] in ('-h', '--help', 'help'):
        print(usage())
        return 0
    name, rest = argv[0], argv[1:]
    if name not in COMMANDS:
        print(f'Unknown command {name!r}.\n\n{usage()}', file=sys.stderr)
        return 2
    module = importlib.import_module(COMMANDS[name][0])
    sys.argv = [f'mastersynth {name}', *rest]
    return module.main()


if __name__ == '__main__':
    # Reports print arrows and dashes; a piped Windows console would otherwise encode them as cp1252 and crash.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8', errors='replace')
    sys.exit(main())
