"""Strong-beat coverage and opening density for reference charts and our timelines."""
import contextlib, io, json, sys, zipfile
import pyzipper
from pathlib import Path
import numpy as np
from scipy.signal import find_peaks
sys.path.insert(0, r'C:/Users/jgrum/Documents/Programming/synth/Chart Prep')
import song_analysis as sa, dance_metrics as dm, build_dance as bd, pack_synth
S = Path(r'C:/Users/jgrum/AppData/Local/Temp/claude/s/899236395428')
AUDIO = S / 'refaudio'; AUDIO.mkdir(exist_ok=True)
REFS = Path(r'C:/Users/jgrum/Downloads/Synth Riders Custom Songs')
PREP = Path(r'C:/Users/jgrum/Documents/Programming/synth/Chart Prep')

def strong_hits(onsets, level):
    """Kick or snare frames that peak above `level` (1.0 = the band's 97th percentile frame), 0.15 s apart."""
    curve = np.maximum(onsets.band['kick'], onsets.band['snare'])
    step = onsets.times[1] - onsets.times[0]
    peaks, _ = find_peaks(curve, height=level, distance=max(1, int(.15 / step)))
    return onsets.times[peaks], curve[peaks]

def stats(notes, onsets, offset=0.0):
    heads = np.array(sorted(float(n['time']) + offset for n in notes))
    first, last = heads[0], heads[-1]
    out = {}
    for level in (1.0, 1.5):
        times, _ = strong_hits(onsets, level)
        times = times[(times >= first - .05) & (times <= last + .05)]
        idx = np.searchsorted(heads, times)
        near = np.minimum(np.abs(heads[np.clip(idx, 0, len(heads) - 1)] - times),
                          np.abs(heads[np.clip(idx - 1, 0, len(heads) - 1)] - times))
        out[f'cover{level}'] = 100 * float(np.mean(near <= .05)) if len(times) else float('nan')
    total = (last - first)
    opening = np.sum(heads < first + 16) / 16
    out['open_ratio'] = opening / (len(heads) / total)
    n = min(len(onsets.times), len(onsets.rms))
    rms_t, rms = onsets.times[:n], onsets.rms[:n]
    loud_open = rms[(rms_t >= first) & (rms_t < first + 16)].mean()
    loud_all = rms[(rms_t >= first) & (rms_t <= last)].mean()
    out['open_loud'] = loud_open / loud_all
    return out

def reference(path):
    with pyzipper.AESZipFile(path) as z:
        z.setpassword(pack_synth.ZIP_PASSWORD)
        meta = json.loads(z.read('beatmap.meta.bin'))
        ogg = next(n for n in z.namelist() if n.lower().endswith('.ogg'))
        target = AUDIO / f'{path.stem}.ogg'
        if not target.exists():
            target.write_bytes(z.read(ogg))
    chart = dm.load(str(path))
    return chart['notes'], sa.Onsets(target), float(meta.get('Offset', 0) or 0) / 1000

rows = []
which = sys.argv[1] if len(sys.argv) > 1 else 'both'
if which in ('both', 'refs'):
    for path in sorted(REFS.glob('*.synth')):
        try:
            notes, onsets, offset = reference(path)
            rows.append(('ref', path.name[:34], stats(notes, onsets)))
        except Exception as error:
            print('skip', path.name[:30], type(error).__name__, error)
if which in ('both', 'ours'):
    for tl_path in sorted((PREP / 'dance').glob('*.timeline.json')):
        if '.pre-' in tl_path.name:
            continue
        vid = tl_path.name.split('.')[0]
        tl = json.loads(tl_path.read_text(encoding='utf-8-sig'))
        with contextlib.redirect_stdout(io.StringIO()):
            src = bd.render_source(vid, tl, bd.manifest_track(vid))[0]
        rows.append(('ours', vid, stats(src['notes'], sa.Onsets(PREP / 'audio' / f'{vid}.ogg'))))
for kind, name, st in rows:
    print(f"{kind:4s} {name:34s} cover>=1.0 {st['cover1.0']:5.1f}%  cover>=1.5 {st['cover1.5']:5.1f}%  opening density x{st['open_ratio']:.2f} (audio x{st['open_loud']:.2f})")
for kind in ('ref', 'ours'):
    vals = [st for k, _, st in rows if k == kind]
    if vals:
        for key in ('cover1.0', 'cover1.5', 'open_ratio'):
            arr = np.array([v[key] for v in vals]); arr = arr[~np.isnan(arr)]
            print(kind, key, 'min %.2f p25 %.2f median %.2f max %.2f' % (arr.min(), np.percentile(arr, 25), np.median(arr), arr.max()))
