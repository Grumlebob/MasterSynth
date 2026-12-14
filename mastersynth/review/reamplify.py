"""Swap burst peak answers inside running figures for amplified figure targets.

    python -m mastersynth reamplify <id> <seconds> [<seconds> ...]

A peak answer that breaks a figure (a wide burst in the middle of a windmill, say) is removed, the figure's
skipped beats come back, and the peak is answered by enlarging the figure's own target instead. A change is
kept only when no new gate fails; the timeline is written only if the gates end no worse than they started.
"""
import argparse
import contextlib
import copy
import io
import json

from mastersynth.music import music_peaks
from mastersynth.recraft import recraft
from mastersynth.recraft.recraft import length, start
from mastersynth.shared.paths import DATA


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('id')
    parser.add_argument('seconds', type=float, nargs='+', help='Peak times in seconds of the prepared Ogg.')
    args = parser.parse_args()
    path = DATA / 'dance' / f'{args.id}.timeline.json'
    timeline = json.loads(path.read_text(encoding='utf-8-sig'))
    with contextlib.redirect_stdout(io.StringIO()):
        job = recraft.Recraft(args.id, timeline)
        job.load_peaks()
        before = set(job.gates())
    print(args.id, 'gates before', sorted(before))
    for seconds in args.seconds:
        position = job.position(seconds)
        saved = copy.deepcopy(job.timeline)
        current = job.timeline
        burst = [a for a in current['accents'] if a.get('peak') and abs(start(a) - position) * job.beat < .03]
        taps = [a for a in current['accents'] if a.get('tap') and abs(start(a) - position) < .3]
        if not burst or taps:
            print(f'  {seconds}: {len(burst)} peak accents, {len(taps)} taps nearby; left as is')
            continue
        for accent in burst:
            current['accents'].remove(accent)
        restored = 0
        for entry in current['moves']:
            if entry.get('skip') and start(entry) - 1 <= position <= start(entry) + length(entry) + 1:
                keep = [skip for skip in entry['skip'] if abs(start(entry) + skip - position) > .3]
                restored += len(entry['skip']) - len(keep)
                if keep:
                    entry['skip'] = keep
                else:
                    entry.pop('skip')
        with contextlib.redirect_stdout(io.StringIO()):
            ok = (job.clean(current, position - 2, position + 2) and job.amplify_peak(seconds)
                  and not (set(job.gates()) - before))
        if ok:
            notes = job.render()[0]['notes']
            print(f'  {seconds}: burst replaced ({restored} figure beats restored);',
                  music_peaks.assess(notes, seconds, job.beat)[1][:110])
        else:
            job.timeline = saved
            print(f'  {seconds}: could not amplify cleanly; burst kept')
    with contextlib.redirect_stdout(io.StringIO()):
        after = job.gates()
    print('gates after', after)
    if not after or set(after) <= before:
        path.write_text(json.dumps(job.timeline, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        print('written')


if __name__ == '__main__':
    main()
