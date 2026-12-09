import sys
sys.path.insert(0, r'C:/Users/jgrum/Documents/Programming/synth/Chart Prep')
import dance_moves
from dance_metrics import figure_windows, same_spot, rail_only_windows
names = sys.argv[1:] or ['window_arm', 'steering_wheel', 'finger_guns', 'b_boy_cross']
def rendered(name, repeat, bpm, stretch):
    notes, ws = [], []
    for index in range(repeat):
        mirror = dance_moves.MOVES[name]['follow'] == 'mirror' and index % 2
        n, w, _ = dance_moves.place(name, index * dance_moves.MOVES[name]['beats'], mirror, stretch=stretch)
        notes += n; ws += w
    out = dance_moves.to_seconds(notes, ws, [], bpm, 0)
    return sorted(out[0], key=lambda n: n['time']), out[1]
for name in names:
    n, w = rendered(name, 4, 89, 1.33)
    beat = 60 / 89
    print(f"{name:15s} figure {figure_windows(n, beat)[0]:5.1f} same {same_spot(n, beat):4.1f} railonly {rail_only_windows(n, beat):4.1f} walls {len(w)} nps {len(n) / (n[-1]['time'] - n[0]['time'] + 1e-9):.1f}")
    for bpm in (89, 96, 130.128, 140):
        for st in (1, 1.33):
            nn, ww = rendered(name, 3, bpm, st)
            pr = dance_moves.check_sequence(nn, ww, bpm, name) + dance_moves.rail_speed_problems(nn, name)
            if pr: print('   ', bpm, st, len(pr), pr[:2])
