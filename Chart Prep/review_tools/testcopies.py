"""Write the two cover/mapper test copies under file names the headset has never seen."""
import sys
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, r'C:/Users/jgrum/Documents/Programming/synth/Chart Prep')
import build_dance as bd
import pack_synth

OUT = Path(r'C:/Users/jgrum/Documents/Programming/synth/Headset test')
jobs = [('HBr8N-MyU_w', 'The White Panda - Hustlin’ Pirates (Grumbo test A).synth', 'utf-8'),
        ('pPw_izFr5PA', '6ix9ine - GOOBA (Grumbo test B).synth', 'utf-16')]
for video_id, name, encoding in jobs:
    track = bd.manifest_track(video_id)
    timeline = bd.load_timeline(video_id) if hasattr(bd, 'load_timeline') else None
    import json
    timeline = timeline or json.loads((Path(bd.PREP) / 'dance' / f'{video_id}.timeline.json').read_text(encoding='utf-8-sig'))
    with patch.object(pack_synth, 'TRACK_DATA_ENCODING', encoding):
        failed = bd.build(video_id, timeline, track, OUT / name, source_path=OUT / f'{video_id}.check.json')
        failed += bd.review_package(OUT / name, timeline.get('musicalCues', ()))
    (OUT / f'{video_id}.check.json').unlink(missing_ok=True)
    print(name, 'FAILED' if failed else 'ok', failed)
