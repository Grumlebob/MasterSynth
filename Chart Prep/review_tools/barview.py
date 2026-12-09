"""Moves and rendered targets per bar: python barview.py <id> <first bar> <last bar>"""
import sys; sys.path.insert(0, '.')
import json, contextlib, io
import build_dance as bd, recraft
vid, b0, b1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
t = json.load(open(f'dance/{vid}.timeline.json', encoding='utf-8-sig')); track = bd.manifest_track(vid)
beat = 60 / t['bpm']
for e in t['moves']:
    if b0 - 1 <= recraft.start(e) / 4 < b1 + 1:
        print('  move', e['bar'], e.get('beat', 1), e['move'], 'x%d' % e.get('repeat', 1), 'mirror' if e.get('mirror') else '', 'walls' if e.get('walls') else '', e.get('skip', ''))
for a in t.get('accents', []):
    if b0 <= a['bar'] <= b1: print('  accent', a['bar'], a.get('beat'), a['hand'], a['gx'], a['gy'], 'peak' if a.get('peak') else '', 'tap' if a.get('tap') else '', 'rail' if a.get('rail') else '')
with contextlib.redirect_stdout(io.StringIO()):
    src = bd.render_source(vid, t, track)[0]
lo, hi = t['anchor'] + b0 * 4 * beat, t['anchor'] + (b1 + 1) * 4 * beat
print('  walls', [(round(((w['time'] - t['anchor']) / beat) / 4, 2), w['side']) for w in src['walls'] if lo <= w['time'] < hi], 'crouches', [round(c['time'], 2) for c in src.get('crouches', []) if lo <= c['time'] < hi])
rows = {}
for n in src['notes']:
    p = (n['time'] - t['anchor']) / beat
    if b0 * 4 <= p < (b1 + 1) * 4:
        rows.setdefault(int(p // 4), []).append((round(p % 4 + 1, 2), n['hand'][0].upper() if n['hand'] != 'both' else 'Y', round(n['x'], 2), round(n['y'], 2), 'r' if n.get('rail') else ''))
for b in sorted(rows):
    print(f'  bar {b}:', ' '.join(f'{bt}{h}({x:+.1f},{y:+.1f}){r}' for bt, h, x, y, r in sorted(rows[b])))
