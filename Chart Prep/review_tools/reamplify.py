"""Replace burst peak answers inside running figures with amplified figure targets: python reamplify.py <id> <seconds> [...]"""
import sys; sys.path.insert(0, '.')
import json, contextlib, io, copy
from pathlib import Path
import recraft, music_peaks
from recraft import start, length
vid, times = sys.argv[1], [float(x) for x in sys.argv[2:]]
path = Path(f'dance/{vid}.timeline.json'); t = json.loads(path.read_text(encoding='utf-8-sig'))
with contextlib.redirect_stdout(io.StringIO()):
    job = recraft.Recraft(vid, t); job.load_peaks(); before = set(job.gates())
print(vid, 'gates before', sorted(before))
for seconds in times:
    p = job.position(seconds)
    saved = copy.deepcopy(job.timeline)
    tl = job.timeline
    burst = [a for a in tl['accents'] if a.get('peak') and abs(start(a) - p) * job.beat < .03]
    taps = [a for a in tl['accents'] if a.get('tap') and abs(start(a) - p) < .3]
    if not burst or taps:
        print(f'  {seconds}: {len(burst)} peak accents, {len(taps)} taps nearby; left as is'); continue
    for a in burst: tl['accents'].remove(a)
    restored = 0
    for e in tl['moves']:
        if e.get('skip') and start(e) - 1 <= p <= start(e) + length(e) + 1:
            keep = [s for s in e['skip'] if abs(start(e) + s - p) > .3]
            restored += len(e['skip']) - len(keep)
            if keep: e['skip'] = keep
            else: e.pop('skip')
    with contextlib.redirect_stdout(io.StringIO()):
        ok = job.clean(tl, p - 2, p + 2) and job.amplify_peak(seconds) and not (set(job.gates()) - before)
    if ok:
        notes = job.render()[0]['notes']
        print(f'  {seconds}: burst replaced ({restored} figure beats restored);', music_peaks.assess(notes, seconds, job.beat)[1][:110])
    else:
        job.timeline = saved; print(f'  {seconds}: could not amplify cleanly; burst kept')
with contextlib.redirect_stdout(io.StringIO()):
    after = job.gates()
print('gates after', after)
if not after or set(after) <= before:
    path.write_text(json.dumps(job.timeline, ensure_ascii=False, indent=1) + '\n', encoding='utf-8'); print('written')
