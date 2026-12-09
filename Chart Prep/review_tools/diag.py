import contextlib, io, json, sys
from pathlib import Path
sys.path.insert(0, r'C:\Users\jgrum\Documents\Programming\synth\Chart Prep')
import build_dance as bd
OUT = Path(r'C:/Users/jgrum/AppData/Local/Temp/claude/s/899236395428/scratchpad/out')
for vid in sys.argv[1:]:
    tl = json.loads((bd.PREP / 'dance' / f'{vid}.timeline.json').read_text(encoding='utf-8-sig'))
    track = bd.manifest_track(vid)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        try:
            failed = bd.build(vid, tl, track, OUT / f'{vid}.synth', source_path=OUT / f'{vid}.json')
            failed += bd.review_package(OUT / f'{vid}.synth', tl.get('musicalCues', ()))
        except SystemExit as e:
            print('SYSTEMEXIT', e)
    lines = [l for l in buf.getvalue().splitlines() if l.startswith(('  FAIL', '  review', '  PROBLEM', 'SYSTEMEXIT', '  ok   rail_pct', '  ok   handgap'))]
    print(vid, track.get('title', '')[:40])
    for l in lines: print('   ', l[:150])
