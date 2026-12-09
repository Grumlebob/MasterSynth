"""Structural trouble in a packaged chart: python structscan.py <package.synth> [more]"""
import math
import sys
from pathlib import Path

sys.path.insert(0, r'C:/Users/jgrum/Documents/Programming/synth/Chart Prep')
import dance_metrics as dm

SONGS = Path(r'C:/Users/jgrum/Documents/Programming/synth/Songs')


def mmss(t):
    return f'{int(t // 60)}:{t % 60:05.2f}'


def scan(path):
    chart = dm.load(path)
    notes = sorted(chart['notes'], key=lambda n: n['time'])
    found = []
    for hand in ('left', 'right'):
        own = [n for n in notes if n['hand'] in (hand, 'both')]
        for a, b in zip(own, own[1:]):
            end = a['rail'][-1][0] if a['rail'] else a['time']
            gap = b['time'] - end
            if gap < .12:
                dist = math.dist((a['rail'][-1][1:] if a['rail'] else (a['x'], a['y'])), (b['x'], b['y']))
                found.append((b['time'], f'{hand}: next target {gap * 1000:.0f} ms after the last path point, {dist:.2f} units away'))
    singles = [n for n in notes if n['hand'] in ('left', 'right')]
    for n in notes:
        if n['hand'] != 'both':
            continue
        near = [s for s in singles if abs(s['time'] - n['time']) < .2]
        for s in near:
            found.append((n['time'], f'yellow target {abs(s["time"] - n["time"]) * 1000:.0f} ms from a {s["hand"]} target {math.dist((s["x"], s["y"]), (n["x"], n["y"])):.2f} apart'))
    lefts = [n for n in notes if n['hand'] == 'left']
    rights = [n for n in notes if n['hand'] == 'right']
    for l in lefts:
        for r in rights:
            dt = r['time'] - l['time']
            if abs(dt) < .25 and abs(dt) > .02 and math.dist((l['x'], l['y']), (r['x'], r['y'])) < .2:
                found.append((max(l['time'], r['time']), f'left and right targets {abs(dt) * 1000:.0f} ms apart on the same spot ({l["x"]:+.2f},{l["y"]:+.2f})'))
            if abs(dt) <= .02 and l['x'] - r['x'] > .35:
                found.append((l['time'], f'crossed pair {l["x"] - r["x"]:.2f} wide at ({l["x"]:+.2f},{l["y"]:+.2f}) / ({r["x"]:+.2f},{r["y"]:+.2f})'))
    for wall in chart['walls']:
        for n in notes:
            if abs(n['time'] - wall['time']) < .25:
                side = {0: 'right', 1: 'left'}.get(wall['type'])
                if side == 'right' and n['x'] > .2 or side == 'left' and n['x'] < -.2:
                    found.append((n['time'], f'{n["hand"]} target at x {n["x"]:+.2f} within {abs(n["time"] - wall["time"]) * 1000:.0f} ms of a {side} wall'))
    for c in chart['crouches']:
        for n in notes:
            if abs(n['time'] - c) < .3 and n['y'] > .2:
                found.append((n['time'], f'{n["hand"]} target high (y {n["y"]:+.2f}) at a duck wall'))
    return sorted(set(found))


for arg in sys.argv[1:]:
    path = SONGS / arg if (SONGS / arg).exists() else Path(arg)
    found = scan(path)
    print(path.stem, len(found), 'items')
    for t, text in found:
        print(f'  {mmss(t)} ({t:7.3f}s) {text}')
