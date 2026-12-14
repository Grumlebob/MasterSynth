"""Swap one move of a reopened timeline for another, moving its accents with it.

    python -m mastersynth swap <id> <bar>[:<beat>] <move> [<move> ...] [--why TEXT] [--dry-run]

Most charts carry accents placed on the free hand's path of the move that is there now: taps on strong hits,
answers to cues. A different move runs into them, so a plain swap in the timeline usually adds flow problems.
This command tries each candidate in turn, in both mirror directions and repeated to fill the old move's
slot. For each it removes the accents inside the slot, except the joined targets answering a shaped cue and
the standout-peak accents, and puts taps back on the strong hits the slot then misses, where a free hand of
the new move passes. It keeps the first candidate that adds no flow problem or audit flag around the slot and
no failing publish gate, and writes the timeline.

A final timeline is refused: the owner reopens a song first. Review the result with build --check-only and
at song speed, then build --publish.
"""

import argparse
import copy
import json

from mastersynth.build import build_dance as bd
from mastersynth.moves.dance_moves import MOVES
from mastersynth.recraft.recraft import KEY_ORDER, Recraft, at, length, start
from mastersynth.shared.paths import DATA


def find(timeline, bar, beat):
    """Index of the move that starts at bar (and beat, if given); the first in that bar otherwise.

    A whole beat also finds a move on a pickup offset within it: 3 finds a move at beat 3.20827."""
    moves = timeline['moves']
    found = [i for i, entry in enumerate(moves) if entry['bar'] == bar
             and (beat is None or abs(entry.get('beat', 1) - beat) < 1e-3)]
    if not found and beat is not None and beat == int(beat):
        found = [i for i, entry in enumerate(moves) if entry['bar'] == bar and int(entry.get('beat', 1)) == beat]
    if not found:
        raise SystemExit(f'no move starts at bar {bar}' + (f' beat {beat}' if beat is not None else ''))
    return found[0]


def kept_accent(job, accent):
    """Joined cue answers and standout-peak answers stay where they are."""
    if accent.get('peak'):
        return True
    joined = [job.position(cue['time']) for cue in job.timeline.get('musicalCues', []) if cue.get('shape') == 'joined']
    return accent['hand'] == 'both' and any(abs(start(accent) - p) * job.beat <= .03 for p in joined)


def candidates(entry, name, why):
    """Replacements for entry by move name filling its slot, keeping its own mirror first."""
    slot, beats = length(entry), MOVES[name]['beats']
    if slot % beats:
        return []
    repeat = slot // beats
    out = []
    for mirror in (bool(entry.get('mirror')), not entry.get('mirror')):
        fields = {'move': name}
        if repeat > 1:
            fields['repeat'] = repeat
            if MOVES[name]['follow'] == 'mirror':
                fields['alternate'] = True
        if mirror:
            fields['mirror'] = True
        if why:
            fields['why'] = why
        out.append(at(start(entry), **fields))
    return out


def tap_slot(job, lo, hi):
    """Run recraft's tap pass on the strong hits between beats lo and hi only."""
    whole = job.hit_share

    def inside(missed=None):
        found = []
        share = whole(found)
        if missed is not None:
            missed.extend(seconds for seconds in found if lo <= job.position(seconds) < hi)
        return share

    job.hit_share = inside
    try:
        return job.tap_hits()
    finally:
        job.hit_share = whole


def swap(video_id, bar, beat, names, why=None):
    """(timeline, report) with the first candidate that keeps every check, or (None, report)."""
    path = DATA / 'dance' / f'{video_id}.timeline.json'
    timeline = json.loads(path.read_text(encoding='utf-8-sig'))
    if timeline.get('final'):
        raise SystemExit(f'{video_id} is final: the owner reopens a song before it changes')
    job = Recraft(video_id, timeline)
    index = find(timeline, bar, beat)
    entry = timeline['moves'][index]
    lo, hi = start(entry), start(entry) + length(entry)
    failed_before = set(job.gates())
    share_before = job.hit_share()
    report = [f'bar {bar}: {entry["move"]} over beats {lo:g}-{hi:g}; strong hits {share_before:.1f}%']
    for name in names:
        if name not in MOVES:
            raise SystemExit(f'unknown move {name}')
        options = candidates(entry, name, why)
        if not options:
            report.append(f'  {name}: {MOVES[name]["beats"]} beats does not fill a {length(entry):g}-beat slot')
        for replacement in options:
            label = f'{name}{" mirror" if replacement.get("mirror") else ""}'
            candidate = copy.deepcopy(job.timeline)
            candidate['moves'][index] = replacement
            removed = [a for a in candidate.get('accents', []) if lo <= start(a) < hi and not kept_accent(job, a)]
            candidate['accents'] = [a for a in candidate.get('accents', []) if a not in removed]
            if not job.clean(candidate, lo - 2, hi + 2):
                report.append(f'  {label}: adds a flow problem or audit flag')
                continue
            trial = Recraft(video_id, candidate)
            taps = tap_slot(trial, lo - 1, hi + 1)
            added = set(trial.gates()) - failed_before
            if added:
                report.append(f'  {label}: fails {", ".join(sorted(added))}')
                continue
            report.append(f'  {label}: kept; {len(removed)} accents cleared, {taps} taps placed, '
                          f'strong hits {trial.hit_share():.1f}%')
            return trial.timeline, report
    return None, report


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('id')
    parser.add_argument('at', help='bar, or bar:beat when the bar holds more than one move')
    parser.add_argument('moves', nargs='+', help='candidates, best first')
    parser.add_argument('--why', help="the replacement's reason, kept in the timeline")
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    bar, _, beat = args.at.partition(':')
    path = DATA / 'dance' / f'{args.id}.timeline.json'
    stamp = path.stat().st_mtime
    timeline, report = swap(args.id, int(bar), float(beat) if beat else None, args.moves, args.why)
    print('\n'.join(report))
    if timeline is None:
        print('no candidate kept every check; nothing written')
        return 1
    if args.dry_run:
        return 0
    if path.stat().st_mtime != stamp:
        raise SystemExit(f'{path.name} changed on disk during the swap; nothing written')
    result = {key: timeline[key] for key in KEY_ORDER if key in timeline}
    result.update({key: value for key, value in timeline.items() if key not in result})
    path.write_text(json.dumps(result, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'wrote {path.name}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
