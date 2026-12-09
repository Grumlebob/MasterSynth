import sys; sys.path.insert(0, '.')
import json, contextlib, io, time
import recraft
vid = sys.argv[1]
t = json.load(open(f'dance/{vid}.timeline.json', encoding='utf-8-sig'))
with contextlib.redirect_stdout(io.StringIO()):
    job = recraft.Recraft(vid, t)
t0 = time.time(); before = job.hit_share()
with contextlib.redirect_stdout(io.StringIO()):
    n = job.tap_hits()
    g = job.gates()
print(vid, f'{before:.1f}% -> {job.hit_share():.1f}%;', job.notes_log[-2:], 'gates', g, f'{time.time() - t0:.0f}s')
