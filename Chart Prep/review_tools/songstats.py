"""Difficulty and figure stats for timelines: python songstats.py id[=path] ..."""
import contextlib, io, json, sys
from collections import Counter
sys.path.insert(0, r'C:/Users/jgrum/Documents/Programming/synth/Chart Prep')
import build_dance as bd, dance_metrics as dm
from dance_moves import MOVES
for arg in sys.argv[1:]:
    vid, _, path = arg.partition('=')
    tl = json.load(open(path or f'C:/Users/jgrum/Documents/Programming/synth/Chart Prep/dance/{vid}.timeline.json', encoding='utf-8-sig'))
    with contextlib.redirect_stdout(io.StringIO()):
        src, _, _, problems = bd.render_source(vid, tl, bd.manifest_track(vid))
    chart = {'notes': [{**n, 'rail': n.get('rail', [])} for n in src['notes']], 'bpm': tl['bpm'],
             'walls': [], 'crouches': []}
    m = dm.measure(chart)
    used = Counter(e['move'] for e in tl['moves'])
    figures = sorted(n for n in used if MOVES.get(n, {}).get('figure'))
    print(f"{vid}: nps {m['nps']:.2f} travel {m['travel_per_s']:.2f} big/min {m['big_moves_per_min']:.0f} figure {m['figure_pct']:.1f} "
          f"plain {m['plain_pair_pct']:.1f} same {m['same_spot_pct']:.1f} railonly {m['rail_only_pct']:.1f} yellow {m['yellow_pct']:.1f} "
          f"walls {len(src['walls'])} problems {len(problems)} | {len(figures)} figure kinds, {len(used)} move kinds")
    print('   ', ', '.join(f'{n} {used[n]}' for n in figures))
