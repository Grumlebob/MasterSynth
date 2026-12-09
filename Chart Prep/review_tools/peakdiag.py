import copy, json, sys
sys.path.insert(0, r'C:\Users\jgrum\Documents\Programming\synth\Chart Prep')
import recraft, music_peaks
vid, times = sys.argv[1], [float(t) for t in sys.argv[2:]]
tl = json.load(open(rf'C:\Users\jgrum\Documents\Programming\synth\Chart Prep\dance\{vid}.timeline.json', encoding='utf-8'))
job = recraft.Recraft(vid, copy.deepcopy(tl))
src, _ = job.render()
notes = src['notes']
for t in times:
    near = [n for n in notes if abs(n['time'] - t) <= music_peaks.MATCH]
    exact = job.position(min(near, key=lambda n: abs(n['time'] - t))['time'] if near else t)
    grid = round(exact * 4) / 4
    position = grid if abs(grid - exact) * job.beat <= .02 else round(exact, 6)
    middle = job.neighbours(notes, job.seconds(position))
    entries = [e for e in tl['moves'] if recraft.start(e) <= position < recraft.start(e) + recraft.length(e)]
    print(f'== {t} beat {position} entry {entries} walls near', [w for w in tl.get('walls', []) if abs(recraft.start(w) - position) < 2],
          'cues near', [c['name'] for c in tl.get('musicalCues', []) if abs(job.position(c['time']) - position) < 2])
    before = job.flags(job.timeline, position - 3, position + 3)
    for window in (.5, .75):
        for name, shape in job.shapes(middle, 0):
            cand = job.cleared(job.timeline, position, window)
            for hand, gx, gy in shape:
                cand['accents'].append(recraft.at(position, hand=hand, gx=gx, gy=gy, peak=True))
            after = job.flags(cand, position - 3, position + 3)
            if after is None:
                print('  ', window, name, 'render fails'); continue
            new_p = [p for p in after[0] if p not in before[0]]
            new_w = [w for w in after[1] if w not in before[1]]
            ok, why = music_peaks.assess(after[2]['notes'], t, job.beat)
            print('  ', window, name, 'problems', [p[:70] for p in new_p][:2], 'flags', [(w[0], round(w[1], 2), round(w[2], 2)) for w in new_w][:3], 'assess', ok, '' if ok else why[:80])
