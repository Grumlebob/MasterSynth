import sys; sys.path.insert(0, ".")
import json, contextlib, io, math, sys
from collections import Counter
import recraft
from recraft import TAP_ROOM, start, length
vid = sys.argv[1]
t = json.load(open(f'dance/{vid}.timeline.json', encoding='utf-8-sig'))
with contextlib.redirect_stdout(io.StringIO()):
    job = recraft.Recraft(vid, t)
missed = []; share = job.hit_share(missed)
notes = job.render()[0]['notes']
why = Counter()
for sec in missed:
    best = None
    for hand, other in (('left', 'right'), ('right', 'left')):
        own = sorted((n for n in notes if n['hand'] in (hand, 'both')), key=lambda n: n['time'])
        before = [n for n in own if n['time'] < sec]; after = [n for n in own if n['time'] > sec]
        if not before or not after: r = 'edge'
        elif before[-1]['hand'] == 'both' or after[0]['hand'] == 'both': r = 'yellow'
        else:
            last, nxt = before[-1], after[0]
            end = last['rail'][-1] if last.get('rail') else (last['time'], last['x'], last['y'])
            if end[0] > sec - TAP_ROOM: r = 'on rail' if last.get('rail') and end[0] > sec else 'rail end/target just before'
            elif nxt['time'] < sec + TAP_ROOM: r = 'next target just after'
            else:
                f = (sec - end[0]) / (nxt['time'] - end[0]); x = end[1] + f * (nxt['x'] - end[1]); y = end[2] + f * (nxt['y'] - end[2])
                if any(abs(x - n['x']) <= .16 and abs(y - n['y']) <= .16 for n in (last, nxt)): r = 'same spot'
                else:
                    e = job.hand_at(notes, other, sec)
                    r = 'other hand close' if e is None or math.dist((x, y), e) < .25 else 'tap fits'
        best = r if best is None or r == 'tap fits' else best
        why[hand + ': ' + r] += 1
    why['BOTH-HANDS best: ' + best] += 1
pos = [job.position(s) for s in missed]
moves = Counter()
for e in t['moves']:
    lo, hi = start(e), start(e) + length(e)
    n = sum(lo <= p < hi for p in pos)
    if n: moves[e['move']] += n
print(vid, f'{share:.1f}%', 'missed', len(missed), 'hits total', round(len(missed) / (1 - share / 100)))
for k, v in sorted(why.items()): print(f'  {k:40s} {v}')
print('  missed hits by move:', moves.most_common(8))
print('  offbeat share:', round(100 * sum(abs(p * 2 - round(p * 2)) < .1 and round(p * 2) % 2 == 1 for p in pos) / len(pos)), '% on the "&"')
