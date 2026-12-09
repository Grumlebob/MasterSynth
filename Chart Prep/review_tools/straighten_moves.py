"""Replace the crooked compact rotations with straight full-size windmills in every timeline."""
import contextlib, copy, io, json, sys
from pathlib import Path
sys.path.insert(0, r'C:/Users/jgrum/Documents/Programming/synth/Chart Prep')
import build_dance as bd
from dance_moves import MOVES

CANDIDATES = {
    'shoulder_roll': ['pendulum_roll', 'propeller', 'double_windmill', 'chop_rotation'],
    'center_propeller': ['propeller', 'pendulum_roll', 'double_windmill', 'chop_rotation'],
    'shoulder_roll_trip': ['pendulum_roll_trip', 'side_throw', 'rounded_flick', 'diagonal_flick'],
    'compact_roll': ['double_windmill', 'propeller', 'pendulum_roll', 'chop_rotation'],
}
DANCE = Path(r'C:/Users/jgrum/Documents/Programming/synth/Chart Prep/dance')

def problems(video_id, timeline, track):
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return bd.render_source(video_id, timeline, track)[3]
    except SystemExit as error:
        return [f'render: {error}']

for video_id in sys.argv[1:]:
    path = DANCE / f'{video_id}.timeline.json'
    timeline = json.loads(path.read_text(encoding='utf-8-sig'))
    track = bd.manifest_track(video_id)
    base = set(problems(video_id, timeline, track))
    for index, entry in enumerate(timeline['moves']):
        if entry['move'] not in CANDIDATES:
            continue
        old = entry['move']
        done = False
        for name in CANDIDATES[old]:
            for flip in (False, True):
                candidate = copy.deepcopy(timeline)
                new = candidate['moves'][index]
                new['move'] = name
                if flip:
                    new['mirror'] = not new.get('mirror', False)
                follow = MOVES[name]['follow']
                if new.get('repeat', 1) > 1:
                    if follow == 'same':
                        new.pop('alternate', None)
                    elif follow == 'mirror':
                        new['alternate'] = True
                found = set(problems(video_id, candidate, track))
                if not found - base:
                    timeline = candidate
                    print(f'{video_id} bar {entry["bar"]} beat {entry["beat"]}: {old} -> {name}{" (mirrored)" if flip else ""}')
                    done = True
                    break
            if done:
                break
        if not done:
            print(f'{video_id} bar {entry["bar"]} beat {entry["beat"]}: {old} KEPT, no straight move fits')
    path.write_text(json.dumps(timeline, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
