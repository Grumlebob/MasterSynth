"""Mark a timeline final: python mark_final.py <id> "<reason>" """
import json, sys
from pathlib import Path
vid, reason = sys.argv[1], sys.argv[2]
path = Path(r'C:/Users/jgrum/Documents/Programming/synth/Chart Prep/dance') / f'{vid}.timeline.json'
t = json.loads(path.read_text(encoding='utf-8-sig'))
out = {'videoId': t['videoId'], 'final': {'date': '2026-12-09', 'reason': reason}}
out.update({k: v for k, v in t.items() if k not in out})
path.write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print(vid, 'final:', reason)
