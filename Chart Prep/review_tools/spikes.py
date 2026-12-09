"""The seconds of a song that ask most above its own usual level: python spikes.py <id>"""
import sys, json, math, contextlib, io
from pathlib import Path
import numpy as np
sys.path.insert(0, r'C:/Users/jgrum/Documents/Programming/synth/Chart Prep'); sys.path.append(r'C:/Users/jgrum/AppData/Local/Temp/claude/s/899236395428/scratchpad')
import dance_metrics as dm, build_dance as bd, recraft
from hardscan import hand_paths, sample
vid = sys.argv[1]
t = json.load(open(f'dance/{vid}.timeline.json', encoding='utf-8-sig'))
pkg = next(p for p in Path('../Songs').glob('*.synth') if bd.manifest_track(vid)['title'] in p.name) if False else None
with contextlib.redirect_stdout(io.StringIO()):
    src = bd.render_source(vid, t, bd.manifest_track(vid))[0]
notes = [{**n, 'rail': n.get('rail') or []} for n in src['notes']]
ps = hand_paths(notes)
lo = max(ps['left'][0][0], ps['right'][0][0]); hi = min(ps['left'][-1][0], ps['right'][-1][0])
step = .01; times = np.arange(lo, hi, step)
lx, ly = sample(ps['left'], times); rx, ry = sample(ps['right'], times)
ls = np.hypot(np.gradient(lx, step), np.gradient(ly, step)); rs = np.hypot(np.gradient(rx, step), np.gradient(ry, step))
# direction reversals per hand: sign changes of velocity along x or y with speed > 1
def reversals(x, y):
    vx, vy = np.gradient(x, step), np.gradient(y, step)
    r = np.zeros_like(x)
    for v in (vx, vy):
        s = np.sign(np.where(np.abs(v) > 1.0, v, 0))
        nz = np.nonzero(s)[0]
        flips = nz[1:][s[nz[1:]] != s[nz[:-1]]]
        r[flips] = 1
    return r
rev = reversals(lx, ly) + reversals(rx, ry)
win = int(1.0 / step)
k = np.ones(win)
travel = np.convolve((ls + rs) * step, k, 'same')
revs = np.convolve(rev, k, 'same')
peak = np.maximum.reduce([np.convolve(ls, np.ones(10) / 10, 'same'), np.convolve(rs, np.ones(10) / 10, 'same')])
peakw = np.array([peak[max(0, i - win // 2): i + win // 2].max() for i in range(len(peak))])
cross = np.convolve(np.where(lx - rx > 0, lx - rx, 0), k / win, 'same')
z = lambda v: (v - np.median(v)) / (np.percentile(v, 90) - np.median(v) + 1e-6)
score = np.maximum.reduce([z(travel), z(revs), z(peakw), cross / .25])
beat = 60 / t['bpm']
picked = []
for i in np.argsort(score)[::-1]:
    if len(picked) >= 6: break
    if all(abs(times[i] - times[j]) > 2 for j in picked): picked.append(i)
print(f'{vid}: medians travel {np.median(travel):.2f} u/s, reversals {np.median(revs):.1f}/s, peak speed {np.median(peakw):.2f}')
for i in picked:
    s = times[i]; pos = (s - t['anchor']) / beat
    moves = [f"{e['move']}" + (' x%d' % e['repeat'] if e.get('repeat', 1) > 1 else '') + (' mirror' if e.get('mirror') else '')
             for e in t['moves'] if recraft.start(e) - .01 <= pos + 2 and recraft.start(e) + recraft.length(e) > pos - 2]
    acc = sum(1 for a in t.get('accents', []) if abs(recraft.start(a) - pos) < 2)
    print(f"  {int(s // 60)}:{s % 60:05.2f} bar {pos / 4:6.2f}  score {score[i]:4.1f}  travel {travel[i]:.2f} reversals {revs[i]:.0f} peak {peakw[i]:.2f} cross {cross[i]:.2f} | {', '.join(moves)} | accents {acc}")
