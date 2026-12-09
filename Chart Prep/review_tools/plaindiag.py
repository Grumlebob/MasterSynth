"""Run recraft's first passes on a timeline and list where plain-pair windows remain."""
import copy, json, math, sys
sys.path.insert(0, r'C:\Users\jgrum\Documents\Programming\synth\Chart Prep')
import numpy as np
import recraft, dance_metrics as dm
vid = sys.argv[1]
tl = json.load(open(f'dance/{vid}.timeline.json', encoding='utf-8'))
job = recraft.Recraft(vid, copy.deepcopy(tl))
job.timeline['moves'].sort(key=recraft.start)
with recraft.quiet():
    job.answer_peaks(); job.add_runs(); job.add_figures()
source, _ = job.render()
notes = sorted(source['notes'], key=lambda n: n['time'])
beat = job.beat
# re-run the window logic to list plain window starts
orig = dm.figure_windows
singles = [n for n in notes if n['hand'] in ('left', 'right')]
f, p, q = dm.figure_windows(notes, beat)
print(f'figure {f:.1f} plain {p:.1f} paired {q:.1f}')
# brute force: test each beat window
t0 = notes[0]['time']
from collections import Counter
where = Counter()
for k in range(int((notes[-1]['time'] - t0) / beat)):
    lo = t0 + k * beat
    sub = [n for n in notes if lo - 4 * beat <= n['time'] < lo + 6 * beat]
    inside = [n for n in notes if lo <= n['time'] < lo + 2 * beat]
    if len(inside) < 6: continue
    if any(n.get('rail') and n['time'] < lo + 2 * beat and n['rail'][-1][0] > lo for n in sub): continue
    groups = {}
    for n in inside:
        groups.setdefault(round(n['time'] / .03), set()).add(n['hand'])
    if all(g == {'left', 'right'} for g in groups.values()) and len(groups) >= 3:
        pos = job.position(lo)
        entry = next((e for e in job.timeline['moves'] if recraft.start(e) <= pos < recraft.start(e) + recraft.length(e)), None)
        if entry:
            reason = 'held' if job.held(entry) else 'quiet' if job.quiet_bar(entry) else 'plain-move' if job.plain(entry['move']) else 'not-plain'
            where[(entry.get('bar'), entry['move'], reason)] += 1
for key, count in sorted(where.items(), key=lambda kv: (kv[0][0] or 0)):
    print(count, key)
