"""Grid-snapped dance move library for Master charts.

Every move is an original arrangement of a technique studied in the reference charts
(see AGENTS.md for references). Use the moves as
building blocks in a song timeline; do not copy reference charts note-for-note.

Coordinates are in editor grid steps: x = gx * G, y = gy * G with G = 0.1367.
Usable range: gx -6..6 (sides at +-3..+-5), gy -4..5 (low -3, shoulder 0..1, high 4..5).
Beats are relative to the start of the move. Hands: 'L', 'R', 'B' (one two-hand target).

Event forms inside MOVES[...]['events']:
    ('note', beat, hand, gx, gy)                       a single target
    ('note', beat, hand, gx, gy, rail)                 rail = [(beat, gx, gy), ...] waypoints
    ('note', beat, hand, gx, gy, None, 'opt')          optional: dropped if the audio is silent there
    ('wall', beat, 'left' | 'right' | 'center')        'left' blocks the left half (body goes right)
    ('crouch', beat)                                   crouch wall (packaged by build_dance.pack_dance)

'follow' says what may come next without a bridge: 'same' (repeat it as is), 'mirror'
(alternate with mirror=True), or 'both'. Anything else needs a connecting move or a gap.

Transforms accepted by place(): mirror (swap hands and sides), vflip (y -> -y),
lift (add grid steps to y), shift (add grid steps to x).

Run `python -m mastersynth moves` to self-check every move at 96 and 130.128 BPM.
"""

import math

G = 0.1367
X_RANGE = (-6, 6)
REACH_X = .815  # units: a curve or widened target stays inside the audit's 0.82 side reach (6 columns is 0.8202)
BOUNCE_SPEED = 4.8  # units/s: a bounced rail stays under the 5.5 audit limit after tick rounding
Y_RANGE = (-4, 5)


def pair(beat, left, right, rail_left=None, rail_right=None):
    """Two separate targets at the same time. left/right are (gx, gy)."""
    return [('note', beat, 'L', *left, rail_left), ('note', beat, 'R', *right, rail_right)]


def chain(hand, turns, bend=0.0, lead=.25, reach=.6, then=None):
    """Targets at every turning point of one hand's path, joined by short curved rails.

    turns: [(beat, gx, gy)]. Each target but the last carries a rail that bows `bend` grid steps to the left
    of its direction of travel (negative: right) and stops `lead` beats before the next turn, `reach` of the
    way there, so the next turn is a short visible reach to hit (a quarter beat keeps the 90 ms gap the flow
    check needs up to 165 BPM). This is Dragostea's pumping fist: the
    targets sit close and the rails do the moving, yet every peak and bottom can be missed (GOOBA feedback,
    2026-12-09: a rail figure with targets only at its start was too easy).
    """
    out = []
    # then: where a repeated move starts again, so its last target also gets a rail
    for (b0, x0, y0), following in zip(turns, list(turns[1:]) + [then]):
        rail = None
        if following is not None:
            b1, x1, y1 = following
            end = b1 - lead
            ex, ey = x0 + (x1 - x0) * reach, y0 + (y1 - y0) * reach
            dx, dy = ex - x0, ey - y0
            size = math.hypot(dx, dy) or 1.0
            mx, my = (x0 + ex) / 2 - dy / size * bend, (y0 + ey) / 2 + dx / size * bend
            rail = [(round((b0 + end) / 2, 4), round(mx, 3), round(my, 3)), (round(end, 4), round(ex, 3), round(ey, 3))]
        out.append(('note', b0, hand, x0, y0, rail))
    return out


def chains(left, right, bend=0.0, loop=None, **options):
    """chain() for both hands; the right hand bows the mirrored way. loop: the move's length in beats, to
    rail each hand's last target toward its first one again."""
    def again(turns):
        return (turns[0][0] + loop, *turns[0][1:]) if loop else None
    return (chain('L', left, bend, then=again(left), **options)
            + chain('R', right, -bend, then=again(right), **options))


def flat(*parts):
    """Flatten nested lists of event tuples (pair() returns a list; comprehensions nest them)."""
    out = []
    for part in parts:
        if isinstance(part, list):
            out.extend(flat(*part))
        else:
            out.append(part)
    return out


T1, T2 = 1 / 3, 2 / 3

MOVES = {
    # ---- Locked-pair travel: the whole body sways because both hands go the same way ----
    'pendulum': {
        'follow': 'both', 'beats': 2, 'feel': 'straight', 'energy': 2,
        'technique': 'Dragostea 0:22: locked pair swings side to side through a low centre dip.',
        'events': flat(pair(0, (3, 0), (5, 0)), pair(.5, (-1, -3), (1, -3)),
                       pair(1, (-5, 0), (-3, 0)), pair(1.5, (-1, -3), (1, -3))),
    },
    'pendulum_sway': {
        'follow': 'both', 'beats': 2, 'feel': 'straight', 'energy': 2,
        'technique': 'pendulum plus a side wall on each side landing: a sway run.',
        'events': flat(pair(0, (3, 0), (5, 0)), ('wall', 0, 'left'), pair(.5, (-1, -3), (1, -3)),
                       pair(1, (-5, 0), (-3, 0)), ('wall', 1, 'right'), pair(1.5, (-1, -3), (1, -3))),
    },
    'pendulum_roll': {
        'follow': 'both', 'beats': 2, 'feel': 'straight', 'energy': 2,
        'technique': 'Dragostea 0:24: side pair, then a high/low split in the centre that swaps '
                     'which hand is on top: the hands rotate up/down <-> left/right.',
        'events': flat(pair(0, (3, 0), (5, 0)), pair(.5, (0, -3), (0, 5)),
                       pair(1, (-5, 0), (-3, 0)), pair(1.5, (0, 5), (0, -3))),
    },
    'pendulum_roll_trip': {
        'follow': 'same', 'beats': 2, 'feel': 'triplet', 'energy': 2,
        'technique': 'pendulum_roll in shuffle time: sides on the beat, split on the last triplet.',
        'events': flat(pair(0, (2, 0), (4, 0)), pair(T2, (0, -3), (0, 4)),
                       pair(1, (-4, 0), (-2, 0)), pair(1 + T2, (0, 4), (0, -3))),
    },
    'pair_step': {
        'follow': 'mirror', 'beats': 4, 'feel': 'straight', 'energy': 1,
        'technique': "We Didn't Start the Fire 1:31: the pair steps across one beat at a time.",
        'events': flat(pair(0, (-5, -1), (-3, -1)), ('wall', 0, 'right'), pair(1, (-2, 1), (0, 1)),
                       pair(2, (0, -1), (2, -1)), pair(3, (3, 1), (5, 1)), ('wall', 3, 'left')),
    },
    'rail_swing': {
        'follow': 'same', 'beats': 4, 'feel': 'any', 'energy': 2,
        'technique': 'Dragostea 1:05: both hands ride rails across the body through a low scoop, '
                     'land on the far side, and swing back.',
        'events': flat(
            pair(0, (3, 0), (5, 0), [(.5, 3, -2), (1, -1, -3), (1.5, -5, 0)], [(.5, 5, -2), (1, 1, -3), (1.5, -3, 0)]),
            ('wall', 0, 'left'),
            pair(2, (-5, 0), (-3, 0), [(2.5, -5, -2), (3, -1, -3), (3.5, 3, 0)], [(2.5, -3, -2), (3, 1, -3), (3.5, 5, 0)]),
            ('wall', 2, 'right')),
    },
    'side_shimmy': {
        'follow': 'same', 'beats': 8, 'feel': 'straight', 'energy': 2,
        'technique': 'Dragostea 0:26: park the pair on one side and alternate which hand is high '
                     'on every 8th, then jump to the other side.',
        'events': flat(
            [pair(k / 2, (3, -1), (5, 2)) if k % 2 == 0 else pair(k / 2, (3, 2), (5, -1)) for k in range(7)],
            ('wall', 0, 'left'), ('wall', 2, 'left'),
            [pair(4 + k / 2, (-5, 2), (-3, -1)) if k % 2 == 0 else pair(4 + k / 2, (-5, -1), (-3, 2)) for k in range(7)],
            ('wall', 4, 'right'), ('wall', 6, 'right')),
    },
    # ---- Wall sway: one target per beat, a wall per beat, the body swings every beat ----
    'wall_sway': {
        'follow': 'both', 'beats': 4, 'feel': 'any', 'energy': 1,
        'technique': 'Dragostea 0:33: a side wall every beat from alternating sides, one hand '
                     'reaching to the open side (across the body on beat 2), then a pair lands '
                     'on the open side and rails up toward the centre.',
        'events': flat(
            ('note', 0, 'L', -4, 2), ('wall', 0, 'right'),
            ('note', 1, 'L', 4, 0), ('wall', 1, 'left'),
            ('note', 2, 'L', -4, -2), ('wall', 2, 'right'),
            pair(3, (3, 1), (5, -1), [(3.5, 0, 3)], [(3.5, 2, 1)]), ('wall', 3, 'left')),
    },
    'wall_sway_other': {
        'follow': 'both', 'beats': 4, 'feel': 'any', 'energy': 1,
        'technique': 'wall_sway with the other hand leading, still opening on the left: '
                     'the right hand crosses the body on beats 1 and 3.',
        'events': flat(
            ('note', 0, 'R', -4, 1), ('wall', 0, 'right'),
            ('note', 1, 'R', 4, -1), ('wall', 1, 'left'),
            ('note', 2, 'R', -4, -2), ('wall', 2, 'right'),
            pair(3, (3, 1), (5, -1), [(3.5, 0, 3)], [(3.5, 2, 1)]), ('wall', 3, 'left')),
    },
    # ---- Rotations: up/down <-> left/right and circles ----
    'propeller': {
        'follow': 'both', 'beats': 2, 'feel': 'straight', 'energy': 2,
        'technique': 'Stronger / Dragostea rotation: the pair turns 90 degrees every 8th, '
                     'side-by-side -> stacked (right on top) -> side-by-side -> stacked (left on top).',
        'events': flat(pair(0, (-3, 1), (3, 1)), pair(.5, (0, -3), (0, 5)),
                       pair(1, (-3, 1), (3, 1)), pair(1.5, (0, 5), (0, -3))),
    },
    'windmill': {
        'follow': 'same', 'beats': 2, 'feel': 'straight', 'energy': 3,
        'technique': 'Stronger 1:50: the right hand draws a circle in 16ths while the left hand '
                     'is pinned low on the right on a held rail.',
        'events': flat(
            [('note', i / 4, 'R', x, y) for i, (x, y) in
             enumerate([(-3, 3), (-1, 4), (1, 3), (2, 1), (1, -1), (-1, -2), (-3, -1), (-4, 1)])],
            ('note', 0, 'L', 3, -3, [(1.5, 3, -2)])),
    },
    'windmill_trip': {
        'follow': 'same', 'beats': 2, 'feel': 'triplet', 'energy': 3,
        'technique': 'windmill in triplets: six points per circle, one circle per two beats.',
        'events': flat(
            [('note', i / 3, 'R', x, y) for i, (x, y) in
             enumerate([(-4, 2), (-1, 4), (2, 2), (2, -1), (-1, -2), (-4, -1)])],
            ('note', 0, 'L', 3, -3, [(1.5, 3, -2)])),
    },
    'diagonal_flick': {
        'follow': 'both', 'beats': 2, 'feel': 'any', 'energy': 2,
        'technique': 'Stronger 2:35 flicks: each hand snaps a short rail from low-inside to '
                     'high-outside on its own side, alternating every beat.',
        'events': [('note', 0, 'R', 1, -3, [(.5, 5, 3)]), ('note', 1, 'L', -1, -3, [(1.5, -5, 3)])],
    },
    'pump_flick': {
        'follow': 'both', 'beats': 2, 'feel': 'straight', 'energy': 3,
        'technique': 'Dragostea 1:08: the pair lands on a side on the beat and one hand flicks '
                     'to the top centre on the "and".',
        'events': flat(pair(0, (3, 0), (5, 0)), ('note', .5, 'L', 0, 5),
                       pair(1, (-5, 0), (-3, 0)), ('note', 1.5, 'R', 0, 5)),
    },
    'cross_over_under': {
        'follow': 'same', 'beats': 2, 'feel': 'any', 'energy': 2,
        'technique': 'Open wide, then cross with the right hand clearly on top (5 steps of '
                     'vertical gap); repeat to uncross.',
        'events': flat(pair(0, (-4, -2), (4, 3)), pair(1, (3, -2), (-3, 3))),
    },
    # ---- Vocal phrasing ----
    'triplet_arc': {
        'follow': 'both', 'beats': 4, 'feel': 'triplet', 'energy': 2,
        'technique': 'Grace Kelly 0:45: one hand runs a triplet arc down its side and under, ends '
                     'on a short rail; the other hand answers mirrored.',
        'events': [('note', 0, 'L', -3, 2), ('note', T1, 'L', -4, 0), ('note', T2, 'L', -3, -2),
                   ('note', 1, 'L', 1, -3, [(1 + T2, -2, 2)]),
                   ('note', 2, 'R', 3, 2), ('note', 2 + T1, 'R', 4, 0), ('note', 2 + T2, 'R', 3, -2),
                   ('note', 3, 'R', -1, -3, [(3 + T2, 2, 2)])],
    },
    'stomp_step': {
        'follow': 'mirror', 'beats': 2, 'feel': 'triplet', 'energy': 2,
        'technique': 'Heavy low pair on one side with a wall, then a triplet pickup that hands the '
                     'weight to the other side (use with the mirrored copy next).',
        'events': flat(pair(0, (-5, -3), (-3, -3)), ('wall', 0, 'right'),
                       ('note', 1, 'L', -2, -1), ('note', 1 + T1, 'R', 1, 2), ('note', 1 + T2, 'L', 0, -1)),
    },
    # ---- Sustained / quiet ----
    'slow_wave': {
        'follow': 'mirror', 'beats': 4, 'feel': 'any', 'energy': 1,
        'technique': 'I Dare You / Blinding Lights flow: both hands ride three-beat rails in a '
                     'shared wave from left to right; the mirrored copy brings them back.',
        'events': flat(pair(0, (-4, 1), (-2, -1), [(1, -2, 3), (2, 0, 1), (3, 2, -1)],
                            [(1, 0, 1), (2, 2, -1), (3, 4, 1)])),
    },
    'arc_open': {
        'follow': 'same', 'beats': 2, 'feel': 'any', 'energy': 1,
        'technique': 'Shared arc: start low together in the centre and open both rails up and out.',
        'events': flat(pair(0, (-1, -2), (1, -2), [(.75, -3, 1), (1.5, -5, 3)], [(.75, 3, 1), (1.5, 5, 3)])),
    },
    # ---- Drops ----
    'dip_rise': {
        'follow': 'both', 'beats': 4, 'feel': 'any', 'energy': 3,
        'technique': 'Drop entrance: duck under a crouch wall onto one low two-hand target, spring '
                     'up wide, then both hands scoop low on the left and sweep together to the '
                     'right on rails, ready for rail_swing or any move that starts on the right.',
        'events': flat(('note', 0, 'B', 0, -3), ('crouch', 0), pair(1, (-4, 4), (4, 4)),
                       pair(2, (-5, -2), (-3, -2), [(2.75, -1, 0), (3.5, 3, 1)], [(2.75, 1, 0), (3.5, 5, 1)])),
    },
    'uncross': {
        'follow': 'same', 'beats': 2, 'feel': 'any', 'energy': 2,
        'technique': 'cross_over_under started from the crossed pose (right hand high-left, left '
                     'hand low-right). The clean exit from windmill / windmill_trip.',
        'events': flat(pair(0, (3, -2), (-3, 3)), pair(1, (-4, -2), (4, 3))),
    },
    'long_rail_with_accents': {
        'beats': 4, 'feel': 'straight', 'energy': 2, 'follow': 'both',
        'technique': 'A low rail travels under a higher riff.',
        'events': flat(
            ('note', 0, 'L', 3, -3, [(1.25, 2, -3), (2.25, 1, -3), (3.25, -4, -2)]),
            [('note', beat, 'R', x, y) for beat, x, y in [
                (0, -3, 3), (.75, 1, 4), (1, 3, 2), (1.75, -1, 1),
                (2, -3, 3), (2.75, 0, 3), (3, 2, 1), (3.5, -1, 0),
            ]],
        ),
    },
    'arc_handoff': {
        'beats': 4, 'feel': 'any', 'energy': 1, 'follow': 'mirror',
        'technique': 'A high arc, a low pair, and an opposite-hand arc.',
        'events': flat(
            pair(0, (2, 2), (4, 0), [(.5, -1, 4), (1, -4, 1)]),
            pair(1.5, (-2, -2), (0, -2), [(2.25, -5, -3)], [(2.25, -3, -3)]),
            ('note', 2.5, 'R', -3, -1, [(3, -4, 2), (3.5, -2, 2)]),
        ),
    },
    'vocal_rail_answer': {
        'beats': 8, 'feel': 'triplet', 'energy': 1, 'follow': 'same',
        'technique': 'A short vocal hold and answer with two low support accents.',
        'events': flat(
            pair(0, (3, -3), (5, -3)),
            ('note', 1, 'R', 3, 0),
            ('note', 2 + T1, 'R', 1, 2),
            ('note', 3, 'R', 1, -1, [(3 + T2, 3, 1), (4 + T1, 2, 1)]),
            ('note', 4, 'L', 1, -2),
            ('note', 5, 'R', 2, -2),
            ('note', 5 + T1, 'L', -1, 1),
            ('note', 6, 'L', -3, 0),
            ('note', 6 + T1, 'R', -2, -3),
            ('note', 7 + T1, 'L', -3, -2),
        ),
    },
    # Keep crossings near the center with enough height separation to uncross.
    'center_cross': {
        'beats': 2, 'feel': 'any', 'energy': 2, 'follow': 'same',
        'technique': 'Open the arms, then cross near the center with a high-low split.',
        'events': flat(pair(0, (-3, -1), (3, 1)), pair(1, (1, -2), (-2, 2))),
    },
    'center_release': {
        'beats': 2, 'feel': 'any', 'energy': 2, 'follow': 'same',
        'technique': 'Open from the compact crossed position into the next phrase.',
        'events': flat(pair(0, (1, -2), (-2, 2)), pair(1, (-3, -1), (3, 1))),
    },
    'riff_rail_exchange': {
        'beats': 4, 'feel': 'straight', 'energy': 2, 'follow': 'both',
        'technique': 'Start with a low rail and a high riff, then trade roles on the answer.',
        'events': [
            ('note', 0, 'L', -2, -2, [(.75, -1, -3), (1.75, 1, -2), (2.25, 1, -2)]),
            ('note', 0, 'R', 2, 2), ('note', .75, 'R', 2, 3),
            ('note', 1, 'R', 3, 2), ('note', 1.75, 'R', 2, 2),
            ('note', 2, 'R', 2, 2, [(2.75, 1, 3), (3.5, -1, 1)]),
            ('note', 2.75, 'L', -1, -2), ('note', 3, 'L', -2, -1), ('note', 3.5, 'L', -3, -1),
        ],
    },
    'side_circle': {
        'beats': 2, 'feel': 'straight', 'energy': 3, 'follow': 'same',
        'technique': 'One hand rolls on its own side over a short low hold, then the low hand answers.',
        'events': flat(
            [('note', i / 4, 'R', x, y) for i, (x, y) in enumerate(
                [(1, 2), (2, 3), (3, 2), (3, 1), (2, 0), (1, -1), (0, 0), (0, 1)]
            )],
            ('note', 0, 'L', -2, -2, [(.75, -1, -2), (1, -1, -1)]),
            ('note', 1.5, 'L', -2, -1),
        ),
    },
    'side_circle_trip': {
        'beats': 2, 'feel': 'triplet', 'energy': 3, 'follow': 'same',
        'technique': 'A compact triplet roll on one side with a short low hold and an answer.',
        'events': flat(
            [('note', i / 3, 'R', x, y) for i, (x, y) in enumerate(
                [(1, 2), (3, 3), (4, 1), (3, -1), (1, -2), (0, 0)]
            )],
            ('note', 0, 'L', -2, -2, [(.75, -1, -2), (1, -1, -1)]),
            ('note', 1.5, 'L', -2, -1),
        ),
    },
    'shoulder_flick': {
        'beats': 2, 'feel': 'straight', 'energy': 3, 'follow': 'both',
        'technique': 'The side pair lands together, then one hand flicks upward near center.',
        'events': flat(pair(0, (3, 0), (5, 0)), ('note', .5, 'L', 0, 4),
                       pair(1, (-5, 0), (-3, 0)), ('note', 1.5, 'R', 0, 4)),
    },
    'rounded_flick': {
        'beats': 2, 'feel': 'any', 'energy': 2, 'follow': 'both',
        'technique': 'Each hand brushes outward on a compact diagonal before the other takes over.',
        'events': [('note', 0, 'R', 1, -1, [(.5, 3, 2)]), ('note', 1, 'L', -1, -1, [(1.5, -3, 2)])],
    },
    'triplet_vocal_sweep': {
        'beats': 4, 'feel': 'triplet', 'energy': 2, 'follow': 'both',
        'technique': 'A same-side sweep follows the triplet syllables and releases back toward center.',
        'events': [
            ('note', 0, 'L', -3, 1), ('note', T1, 'L', -4, 0), ('note', T2, 'L', -3, -2),
            ('note', 1, 'L', 0, -2, [(1 + T1, -1, -1), (1 + T2, 0, 0)]),
            ('note', 2, 'R', 3, 1), ('note', 2 + T1, 'R', 4, 0), ('note', 2 + T2, 'R', 3, -2),
            ('note', 3, 'R', 0, -2, [(3 + T1, 1, -1), (3 + T2, 0, 0)]),
        ],
    },
    'triplet_scoop': {
        'beats': 4, 'feel': 'triplet', 'energy': 2, 'follow': 'same',
        'technique': 'Alternating weight shifts carry the long sound on two shallow rails.',
        'events': flat(
            pair(0, (3, 1), (5, 1),
                 [(.25, 2, -.5), (.5, 1, -2), (.75, -.5, -2), (1, -2, -2), (1.25, -3.5, -.5), (1.5, -5, 1)],
                 [(.25, 4, -.5), (.5, 3, -2), (.75, 1.5, -2), (1, 0, -2), (1.25, -1.5, -.5), (1.5, -3, 1)]),
            ('wall', 0, 'left'),
            pair(2, (-5, 1), (-3, 1),
                 [(2.25, -4, -.5), (2.5, -3, -2), (2.75, -1.5, -2), (3, 0, -2), (3.25, 1.5, -.5), (3.5, 3, 1)],
                 [(2.25, -2, -.5), (2.5, -1, -2), (2.75, .5, -2), (3, 2, -2), (3.25, 3.5, -.5), (3.5, 5, 1)]),
            ('wall', 2, 'right'),
        ),
    },
    'stomp_stride': {
        'beats': 2, 'feel': 'triplet', 'energy': 2, 'follow': 'mirror',
        'technique': 'Land the low paired stomp while the triplet pickup moves toward the next side.',
        'events': flat(pair(0, (-5, -2), (-3, -2)), ('wall', 0, 'right'),
                       ('note', 1, 'L', -2, -1), ('note', 1 + T1, 'R', 1, 1), ('note', 1 + T2, 'L', 0, -1)),
    },
    'wall_step': {
        'beats': 4, 'feel': 'any', 'energy': 1, 'follow': 'both',
        'technique': 'Both hands lead the alternating lean, then release together toward center.',
        'events': flat(pair(0, (-5, 1), (-3, -1)), ('wall', 0, 'right'),
                       pair(1, (3, -1), (5, 1)), ('wall', 1, 'left'),
                       pair(2, (-5, -1), (-3, 1)), ('wall', 2, 'right'),
                       pair(3, (3, 1), (5, -1), [(3.25, 1, .5), (3.5, -1, 0)],
                            [(3.25, 3, -1), (3.5, 1, -1)]), ('wall', 3, 'left')),
    },
    'compact_handoff': {
        'beats': 4, 'feel': 'any', 'energy': 1, 'follow': 'mirror',
        'technique': 'A shared low sweep prepares the answering hand near the center.',
        'events': flat(
            pair(0, (1, 1), (3, 0), [(.5, -1, 3), (1, -3, 1)]),
            pair(1.5, (-2, -2), (0, -2), [(2.25, -4, -2)], [(2.25, -2, -2)]),
            ('note', 2.5, 'R', -2, -1, [(3, -2, 1), (3.5, 0, 1)]),
        ),
    },
    'lean_lift': {
        'beats': 2, 'feel': 'any', 'energy': 1, 'follow': 'same',
        'technique': 'Lift both hands toward the side where the hook starts.',
        'events': pair(0, (-1, -2), (1, -2), [(.75, 0, 0), (1.5, 2, 2)], [(.75, 2, 0), (1.5, 4, 2)]),
    },
    'resolve_lift': {
        'beats': 2, 'feel': 'any', 'energy': 1, 'follow': 'same',
        'technique': 'Close the opening arc back toward center for the last two-hand hit.',
        'events': pair(0, (-3, 1), (3, 1), [(.75, -2, 2), (1.5, -1, 0)], [(.75, 2, 2), (1.5, 1, 0)]),
    },
    # Straight-time phrases with room for a measured melodic cue and a distinct answer.
    'chorus_bloom': {
        'beats': 4, 'feel': 'straight', 'energy': 2, 'follow': 'both',
        'technique': 'Rise into a broad opening, gather on one side, then travel to the other.',
        'events': flat(
            pair(0, (-1, -2), (1, -2), [(.75, -3, 1), (1.25, -4, 2)], [(.75, 3, 1), (1.25, 4, 2)]),
            pair(2, (-4, -1), (-2, 1)), pair(2.5, (-1, -2), (2, 2)),
            pair(3, (2, -1), (5, 1)), pair(3.5, (0, -2), (2, 3)),
        ),
    },
    'diagonal_turn': {
        'beats': 4, 'feel': 'straight', 'energy': 2, 'follow': 'both',
        'technique': 'Pull the rail diagonally across as the other hand traces a lower beat.',
        'events': flat(
            pair(0, (-4, 1), (-2, -1), None, [(.75, -1, 2), (1.5, 2, 3)]),
            ('note', 1, 'L', -2, -2), pair(2, (1, -1), (3, 2)),
            ('note', 2.75, 'L', 0, 1), pair(3.5, (-3, -1), (-1, 1)),
        ),
    },
    'cross_glide': {
        'beats': 4, 'feel': 'straight', 'energy': 2, 'follow': 'both',
        'technique': 'Two separated rails cross near the center, then uncross into the traveling answer.',
        'events': flat(
            pair(0, (2, -2), (4, 1), [(.75, 0, -2), (1.25, 1, -2), (1.75, -2, -2)],
                 [(.75, 1, 2), (1.25, -1, 3), (1.75, 0, 2)]),
            pair(2, (-4, -1), (-2, 1), [(2.75, -2, -3), (3.5, 1, -1)], [(2.75, 0, -1), (3.5, 3, 1)]),
        ),
    },
    'vocal_ribbon': {
        'beats': 4, 'feel': 'straight', 'energy': 2, 'follow': 'both',
        'technique': 'A rising line on one hand, a lower answering pulse, and a rail on the other.',
        'events': [
            ('note', 0, 'L', -4, 0), ('note', .75, 'L', -2, 2, [(1.5, -1, 1)]), ('note', 1.5, 'R', 2, -1),
            ('note', 2, 'R', 3, 1, [(2.5, 4, 3), (3.25, 1, 1)]), ('note', 3, 'L', -2, -2),
        ],
    },
    'upper_answer': {
        'beats': 4, 'feel': 'straight', 'energy': 2, 'follow': 'both',
        'technique': 'Give the high line room to land before the low hand answers.',
        'events': flat(
            pair(0, (-2, -2), (2, 4), None, [(.75, 3, 3), (1.5, 1, 2)]),
            ('note', .75, 'L', -3, -1), ('note', 2, 'R', 3, 4), ('note', 2.5, 'L', -2, 0),
            ('note', 3, 'L', -3, -2), ('note', 3.5, 'R', 2, 2),
        ),
    },
    'upper_hook_return': {
        'beats': 4, 'feel': 'straight', 'energy': 2, 'follow': 'both',
        'technique': 'Lead into a late high accent, then let its rail fall into the answer.',
        'events': flat(
            pair(0, (-2, -2), (2, 2)), ('note', .75, 'R', 3, 3), ('note', 1, 'L', -3, -1),
            ('note', 1.5, 'R', 2, 4, [(2.25, 4, 3)]), ('note', 2.5, 'L', -2, 0),
            ('note', 3, 'L', -3, -2), ('note', 3.5, 'R', 2, 2),
        ),
    },
    'peak_lift': {
        'beats': 2, 'feel': 'straight', 'energy': 2, 'follow': 'both',
        'technique': 'Give the bright pickup a high rail while both hands prepare the next side.',
        'events': [
            ('note', 0, 'L', -1, -2, [(.75, 1, 0), (1.5, 2, 2)]),
            ('note', .25, 'R', 3, 4, [(.75, 3, 3), (1.5, 4, 2)]),
        ],
    },
    'tilt_cross': {
        'beats': 4, 'feel': 'straight', 'energy': 2, 'follow': 'both',
        'technique': 'Stagger the pickup and draw a high-low turn around the midpoint.',
        'events': flat(
            pair(0, (-4, -1), (-2, 0)), ('note', .5, 'L', -2, -2), ('note', .75, 'R', 1, 3),
            ('note', 1, 'L', 0, -2), pair(1.5, (1, -1), (-1, 3)), pair(2, (2, -2), (4, 1)),
            ('note', 2.5, 'L', 1, 0), ('note', 2.75, 'R', 2, 2), ('note', 3, 'L', -2, 2),
            pair(3.5, (-4, -1), (-2, 1)),
        ),
    },
    'heel_turn': {
        'beats': 4, 'feel': 'straight', 'energy': 2, 'follow': 'both',
        'technique': 'Travel on the beat, lift through the outside accent, and sweep back low.',
        'events': flat(
            pair(0, (-4, -2), (-2, -2)), pair(.5, (0, -2), (2, 1)), pair(1, (3, -1), (5, 1)),
            ('note', 1.5, 'R', 4, 3), pair(2, (1, 1), (3, -1)), pair(2.5, (-3, 0), (-1, 2)),
            pair(3, (-5, -1), (-3, 0)), pair(3.5, (-1, -2), (1, 1)),
        ),
    },
    'spring_step': {
        'beats': 4, 'feel': 'straight', 'energy': 2, 'follow': 'both',
        'technique': 'Drive across two kicks with a low rebound and a high release.',
        'events': flat(
            pair(0, (-5, -1), (-3, 1)), pair(.5, (0, 1), (3, 2)),
            pair(1, (3, -2), (5, 0)), pair(1.5, (-1, -2), (1, 3)),
            pair(2, (-5, 1), (-3, -1)), pair(2.5, (0, -2), (2, -2)),
            pair(3, (3, 1), (5, 0)), pair(3.5, (-1, 3), (1, 0)),
        ),
    },
    'crossing_scoop': {
        'beats': 4, 'feel': 'triplet', 'energy': 2, 'follow': 'same',
        'technique': 'Step through a low underpass and a high overpass, then scoop back together.',
        'events': flat(
            pair(0, (3, 1), (5, 1),
                 [(.5, 2, -1), (1, 1, -3), (1.5, -1, -3)],
                 [(.5, 3, 2), (1, 0, 2), (1.5, -2, 1)]),
            pair(2 + T1, (-4, -1), (-2, 1),
                 [(2 + T2, -2.5, -2), (3 + T1, 1, -1), (3 + T2, 3, 1)],
                 [(2 + T2, -.5, 0), (3 + T1, 3, 0), (3 + T2, 5, 1)]),
        ),
    },
    'scoop_lift': {
        'beats': 4, 'feel': 'triplet', 'energy': 2, 'follow': 'same',
        'technique': 'The scoop returns low, then the upper hand lifts out of it and both finish on the other side.',
        'events': flat(
            pair(0, (3, 1), (5, 1),
                 [(.5, 1, -2), (1, -2, -3), (1.5, -4, -2)],
                 [(.5, 3, 1), (1, 0, 2), (1.5, -2, 2)]),
            ('note', 2, 'L', -3, -2),
            ('note', 2 + T1, 'R', 0, 4, [(2 + T2, 1, 3.5), (3, 2, 2.5), (3.5, 4, 0)]),
            ('note', 3, 'L', 0, -3, [(3.5, 2, -2)]),
        ),
    },
    'triplet_rebound': {
        'beats': 4, 'feel': 'triplet', 'energy': 2, 'follow': 'same',
        'technique': 'The first shoulder drops as the other answers high, then both make a low step and rebound.',
        'events': flat(
            pair(0, (2, 0), (4, -1)),
            ('note', T1, 'R', 3, 1),
            ('note', T2, 'L', 0, -3),
            ('note', 1 + T1, 'R', 1, 3),
            pair(1 + T2, (-3, -2), (-1, 2)),
            pair(2 + T1, (-4, 0), (-2, 1)),
            ('note', 3, 'L', -1, -2),
            ('note', 3 + T1, 'R', 1, 2),
            pair(3 + T2, (1, -1), (3, 1)),
        ),
    },
    'rail_rebound': {
        'beats': 4, 'feel': 'straight', 'energy': 3, 'follow': 'mirror',
        'technique': 'A low rail carries the step across while the free hand marks the riff, then the hands trade jobs.',
        'events': flat(
            pair(0, (-4, -2), (-2, -1), [(.75, -3, -3), (1.5, -1, -2), (2.25, 1, -1)]),
            ('note', .75, 'R', 0, 0), ('note', 1.5, 'R', 2, 2),
            ('note', 2, 'R', 3, 1, [(2.5, 4, 0), (3.25, 4, -1)]),
            ('note', 2.75, 'L', 1, -2), ('note', 3.25, 'L', 2, -2),
        ),
    },
    'bow_exchange': {
        'beats': 4, 'feel': 'any', 'energy': 1, 'follow': 'mirror',
        'technique': 'One hand draws a descending bow and the other takes over with a rising stroke.',
        'events': flat(
            pair(0, (-3, -2), (0, 3), None, [(.75, 2, 4), (1.5, 4, 2), (2, 4, 0)]),
            ('note', 1, 'L', -2, -3),
            ('note', 2, 'L', 0, -2, [(2.75, 1.5, -1), (3.5, 0, 2)]),
            ('note', 3, 'R', 3, -2),
        ),
    },
    'vocal_curl': {
        'beats': 4, 'feel': 'triplet', 'energy': 1, 'follow': 'both',
        'technique': 'Leave a space in the first triplet, curl into a hold and answer with three close syllables.',
        'events': [
            ('note', 0, 'L', -3, 1), ('note', T2, 'L', -3, -1),
            ('note', 1, 'L', -2, -2, [(1 + T2, 0, -2), (2 + T1, 1, 0)]),
            ('note', 2, 'R', 4, -2), ('note', 2 + T1, 'R', 3, 0), ('note', 2 + T2, 'R', 2, 1),
            ('note', 3, 'R', 0, 1, [(3 + T1, 1, 0), (3 + T2, 2, 0)]),
        ],
    },
    'stack_and_glide': {
        'beats': 4, 'feel': 'any', 'energy': 2, 'follow': 'same',
        'technique': 'Step to the opposite side through a high-low stack, then ride a low paired rail back.',
        'events': flat(
            pair(0, (-4, -1), (-2, 1)), pair(1, (0, -3), (-1, 2)),
            pair(2, (2, -1), (4, 1),
                 [(2.5, .5, -2), (3.1, -2, -2), (3.65, -4, -1)],
                 [(2.5, 2.5, 0), (3.1, 0, 0), (3.65, -2, 1)]),
        ),
    },
    'double_cross': {
        'beats': 4, 'feel': 'straight', 'energy': 3, 'follow': 'same',
        'technique': 'Cross to the far side, change which hand is high, and cross back into the opening step.',
        'events': flat(
            pair(0, (-4, -1), (-2, 1)),
            pair(1, (1, -2), (-1, 2), [(1.25, 2, -2)], [(1.25, 1, 2)]),
            pair(1.5, (2, -1), (4, 1)),
            pair(2, (2, 1), (4, -1)), pair(2.5, (1, 2), (-1, -2)),
            pair(3, (-2, 1), (0, -1)), pair(3.5, (-5, -1), (-3, 1)),
        ),
    },
    'power_chant': {
        'beats': 4, 'feel': 'straight', 'energy': 3, 'follow': 'mirror', 'shaped': True, 'figure': True,
        'technique': 'POWER opening chant: a full-width side landing alternates with a tight high-low stack. '
                     'The pair steps left, centre, right, centre on the 154 BPM pulse; the stacked hand trades '
                     'height before the next side landing.',
        'events': flat(
            chain('L', [(0, -5, -1), (.5, 0, 4), (1, 3, 1), (1.5, 0, -3)],
                  bend=1.8, lead=.14, reach=.62),
            chain('R', [(0, -3, 1), (.5, 1, -2), (1, 5, -1), (1.5, 0, 4)],
                  bend=-1.8, lead=.14, reach=.62),
            ('note', 2, 'B', 0, -4),
            chain('L', [(2.5, 0, 4), (3, 3, -1), (3.5, 0, -3)],
                  bend=1.8, lead=.14, reach=.62),
            chain('R', [(2.5, 1, -2), (3, 5, 1), (3.5, 0, 4)],
                  bend=-1.8, lead=.14, reach=.62),
        ),
    },
    'power_chant_return': {
        'beats': 4, 'feel': 'straight', 'energy': 3, 'follow': 'same', 'shaped': True, 'figure': True,
        'technique': 'Return to the opening chant from the right-side landing. The hands drop into a low '
                     'centre stack, burst wide overhead on the vocal peak, then cross back out to the left.',
        'events': flat(
            chain('L', [(0, 5, -1), (.5, 0, -3), (1, -3, -1), (1.5, 0, -4)],
                  bend=-1.8, lead=.14, reach=.70),
            chain('R', [(0, 3, 1), (.5, 1, 4), (1, -5, 1), (1.5, 0, -1)],
                  bend=1.8, lead=.14, reach=.70),
            pair(2, (-5, 4), (5, 4)),
            chain('L', [(2.5, 0, 3), (3, -5, 4), (3.5, 0, -3)],
                  bend=-1.8, lead=.14, reach=.69),
            chain('R', [(2.5, 1, -3), (3, -3, -1), (3.5, 0, 4)],
                  bend=-1.8, lead=.14, reach=.69),
        ),
    },
    'power_hook': {
        'beats': 4, 'feel': 'straight', 'energy': 3, 'follow': 'same', 'shaped': True, 'figure': True,
        'technique': 'Reach across from a low side landing, trade the centre stack, and drive to the far side.',
        'events': flat(
            pair(0, (-5, -1), (-3, 5), None, [(.5, -1, 5)]),
            ('note', .75, 'R', 0, 3),
            ('note', 1.25, 'L', -1, -3, [(1.75, 0, 1)]),
            ('note', 1.75, 'R', 2, 2, [(2, .5, -.5)]),
            pair(2.25, (0, 3), (0, -2)),
            ('note', 2.75, 'L', 2, 2), ('note', 3.25, 'R', 4, -1),
            pair(3.5, (4, -2), (4, 2)),
        ),
    },
    'power_title_step': {
        'beats': 4, 'feel': 'straight', 'energy': 3, 'follow': 'same', 'shaped': True, 'figure': True,
        'technique': 'POWER title call: land low and high on the far left, carry the upper hand through a '
                     'cross-body exchange, trade the centre stack, then drive the pair to the far right.',
        'events': flat(
            pair(0, (-5, -1), (-3, 5), None, [(.5, -1, 5)]),
            ('note', .75, 'R', 0, 4),
            ('note', 1, 'R', 2, 2),
            ('note', 1.25, 'L', 2, -3, [(1.75, 0, 1)]),
            ('note', 1.75, 'R', 4, 2, [(2, 1, -.5)]),
            pair(2.25, (0, 4), (0, -2)),
            ('note', 2.5, 'R', 1, 3), ('note', 2.75, 'L', -2, 3),
            ('note', 3, 'L', -5, 2), ('note', 3.25, 'R', -1, -1),
            pair(3.5, (-5, -2), (-3, 2)), ('note', 3.8125, 'L', -5, 2),
        ),
    },
    'power_hook_return': {
        'beats': 4, 'feel': 'straight', 'energy': 3, 'follow': 'same', 'shaped': True, 'figure': True,
        'technique': 'Return to the title step from the right, with the left hand taking the upper route. '
                     'Keep the vocal rhythm, drop through a reversed centre stack, and finish by driving left.',
        'events': flat(
            pair(0, (5, 5), (3, -1), [(.5, 1, 5)], None),
            ('note', .75, 'L', 0, 4),
            ('note', 1.25, 'R', -2, -3, [(1.75, -1, 1)]),
            ('note', 1.75, 'L', -4, 2, [(2, -1, -.5)]),
            pair(2.25, (0, -2), (0, 5)),
            ('note', 2.75, 'R', 2, 3), ('note', 3, 'R', -2, 0),
            ('note', 3.25, 'L', -5, -1), pair(3.5625, (-5, 2), (-3, -2)),
        ),
    },
    'power_double_cross': {
        'beats': 4, 'feel': 'straight', 'energy': 3, 'follow': 'same', 'shaped': True, 'figure': True,
        'technique': 'A four-beat cross-and-return: paired steps cross close to centre with one hand clearly high, '
                     'then single-hand jabs catch the offbeat snare before the pair drives back across the floor.',
        'events': flat(
            pair(0, (-4, -1), (-2, 1)),
            ('note', .25, 'L', -1, 3), ('note', .75, 'R', -2, -3),
            pair(1, (1, -2), (-1, 2)), ('note', 1.25, 'R', 1, 4),
            pair(1.5, (2, -1), (4, 1)),
            pair(2, (2, 1), (4, -1)), ('note', 2.25, 'L', 5, 4),
            pair(2.5, (1, 2), (-1, -2)),
            pair(3, (-2, 1), (0, -1)), ('note', 3.25, 'R', 1, 4),
            pair(3.5, (-5, -1), (-3, 1)),
        ),
    },
    'power_fist_pump': {
        'beats': 4, 'feel': 'straight', 'energy': 3, 'follow': 'mirror', 'shaped': True, 'figure': True,
        'technique': 'Pump both fists on the eighths, and let the left hand catch the sixteenth-note vocal and '
                     'snare replies inside the pump before it snaps toward the next sample.',
        'events': flat(
            chain('L', [(0, -2, 0), (.5, -3.5, 3), (.75, -2.5, 1), (1, -2, 0),
                        (1.25, -2.5, 1), (1.5, -3.5, 3), (2.0625, -1.5, 0),
                        (2.5, 0, 3.5), (3, -1.5, 0), (3.25, -.5, 1.75),
                        (3.5, 0, 3.5), (3.8125, -4, 0)], bend=.8, lead=.125, reach=.55),
            chain('R', [(0, 2, 0), (.5, .5, 3.5), (.75, 1.5, 1.5), (1, 2, 0),
                        (1.25, 1.5, 1.5), (1.5, .5, 3.5), (2.0625, 1.5, 0),
                        (2.25, 2, 1.5), (2.5, 3.5, 3), (3, 1.5, 0),
                        (3.5, 3.5, 3)], bend=-.8, lead=.125, reach=.55),
        ),
    },
    'power_dodge': {
        'beats': 2, 'feel': 'straight', 'energy': 3, 'follow': 'same', 'shaped': True,
        'technique': 'Answer the vocal exclamation with a side-wall lean and an open-side jab. The lead hand '
                     'snaps up; the other hand follows low, then both recoil toward the open side.',
        'events': [
            ('note', 0, 'L', -5, 0, [(.25, -5, 2), (.42, -4, 4)]),
            ('note', .5, 'R', -4, -2, [(.75, -2, -1)]),
            ('note', 1, 'L', -3, 4, [(1.25, -4, 2)]),
            ('note', 1.5, 'R', -1, -2, [(1.75, -3, 0)]),
        ],
    },
    'power_dodge_phrase': {
        'beats': 4, 'feel': 'straight', 'energy': 3, 'follow': 'same', 'shaped': True, 'figure': True,
        'technique': 'Four quick vocal pickups sweep down the open left side, then the left hand strikes on the '
                     'right-wall dodge. The answering hand recoils low after the shout.',
        'events': flat(
            ('note', 0, 'L', -1, 1),
            chain('L', [(.568, -5, -2), (1.01, -3, 3), (1.463817, -5, 0),
                        (3.26, -3, 4), (3.83, -3, 0)], bend=1.8, lead=.14, reach=.62),
            ('note', .805, 'R', -1, -3), ('note', 1.266, 'R', 0, -2),
            ('note', 2.264, 'R', 1, -2), ('note', 3.51, 'R', 2, -1),
        ),
    },
    'power_dodge_phrase_return': {
        'beats': 4, 'feel': 'straight', 'energy': 3, 'follow': 'same', 'shaped': True, 'figure': True,
        'technique': 'Repeat the vocal run on the right, keeping the left hand low on the opposite hip as the '
                     'right hand punches out past the left-side wall.',
        'events': flat(
            ('note', .64, 'L', 0, -2), ('note', 1.26, 'L', 0, -1),
            ('note', 1.52, 'L', 1, -3),
            chain('L', [(2.31, -2, 2), (3.83, -3, 2)], bend=-1.8, lead=.14, reach=.62),
            chain('R', [(1.01, 5, 2), (1.603017, 5, 0), (2.125, 4, -2),
                        (2.58, 3, 2), (3.26, 3, 4)],
                  bend=1.8, lead=.14, reach=.62),
        ),
    },
    'power_rap_exchange': {
        'beats': 4, 'feel': 'straight', 'energy': 3, 'follow': 'same', 'shaped': True, 'figure': True,
        'technique': 'A syncopated rap figure: the left hand cuts across on the eighths while the right answers '
                     'in the sixteenth gaps. Both paths trade high and low, and the midpoint steps from hip to hip.',
        'events': flat(
            chain('L', [(0, -5, -1), (.5, -2, 4), (1, 3, 1), (1.5, 2, -3),
                        (2, -5, 1), (2.5, -1, -3), (3, 5, 0), (3.5, 1, 4)],
                  bend=.34, lead=.22, reach=.76),
            chain('R', [(.25, -3, 1), (.75, 0, -2), (1.25, 5, 1), (1.75, 0, 4),
                        (2.25, -3, -1), (2.75, 0, 4), (3.25, 5, -2), (3.75, 0, 4)],
                  bend=-.34, lead=.22, reach=.76),
        ),
    },
    'power_rap_return': {
        'beats': 4, 'feel': 'straight', 'energy': 3, 'follow': 'same', 'shaped': True, 'figure': True,
        'technique': 'Return to the rap exchange from the other side. The right hand leads the low route, the '
                     'left answers high, and both hands cross out on the second phrase.',
        'events': flat(
            chain('L', [(0, 5, 1), (.5, 1, -3), (1, -4, -1), (1.5, -1, 4),
                        (2, 5, -2), (2.5, 0, 4), (3, -5, 1), (3.5, -1, -3)],
                  bend=-.3, lead=.22, reach=.76),
            chain('R', [(.25, 3, -1), (.75, 0, 4), (1.25, -5, 0), (1.75, -1, -3),
                        (2.25, 3, 1), (2.75, 0, -3), (3.25, -5, -1), (3.75, -1, 4)],
                  bend=.3, lead=.22, reach=.76),
        ),
    },
    'power_drop_exchange': {
        'beats': 4, 'feel': 'straight', 'energy': 3, 'follow': 'same', 'shaped': True, 'figure': True,
        'technique': 'Open the drop with a wide overhead V on the peak, then trade rapid low and high strikes '
                     'across the floor on the syncopated kick and snare.',
        'events': flat(
            pair(0, (-5, 5), (5, 5)),
            chain('L', [(.5, -2, 0), (1, 3, 3), (1.5, 0, -3), (2, -5, 1),
                        (2.5, -1, -3), (3, 5, 0), (3.5, 1, 4)], bend=.34, lead=.22, reach=.76),
            chain('R', [(.25, 4, 3), (.75, 0, -2), (1.25, 5, 1), (1.75, 0, 4),
                        (2.25, -3, -1), (2.75, 0, 4), (3.25, 5, -2), (3.75, 0, 4)],
                  bend=-.34, lead=.22, reach=.76),
        ),
    },
    'power_peak_burst': {
        'beats': 2, 'feel': 'straight', 'energy': 3, 'follow': 'same', 'shaped': True, 'figure': True, 'peak': 0,
        'technique': 'Burst into the exposed overhead V, then mark the two quick drum accents as the hands scoop '
                     'through chest height and land together low.',
        'events': flat(
            pair(0, (-5, 5), (5, 5),
                 [(.35, -4, 4), (.65, -3, 3)], [(.35, 4, 4), (.65, 3, 3)]),
            pair(.8, (-2, 2), (2, 2), [(1.08, -1, 0)], [(1.08, 1, 0)]),
            pair(1.25, (-1, -2), (1, -2), [(1.35, -1, -3)], [(1.35, 1, -3)]),
            pair(1.5, (-1, -3), (1, -3)),
        ),
    },
    'power_chop_fill': {
        'beats': 2, 'feel': 'straight', 'energy': 3, 'follow': 'same', 'shaped': True, 'figure': True,
        'technique': 'Trade a rising chop with a low guard, then cut through the three late drum pickups into the '
                     'next side throw.',
        'events': flat(
            ('note', 0, 'L', -1, 3), ('note', 0, 'R', 0, -3),
            ('note', .25, 'R', 3, 1),
            ('note', 1, 'R', 1, 3), ('note', 1, 'L', 0, -3),
            ('note', 1.25, 'L', -1, 1), ('note', 1.5, 'R', 4, -1),
            ('note', 1.83, 'L', -2, -2),
        ),
    },
    'power_bass_pocket': {
        'beats': 4, 'feel': 'straight', 'energy': 2, 'follow': 'same', 'shaped': True,
        'technique': 'Keep the low bass pair and hip rock, with clipped hand answers on the offbeat snare '
                     'attacks; the hands stay low until the line opens.',
        'events': flat(
            pair(0, (-5, -3), (-3, -3)),
            ('note', .75, 'L', -4, 1), ('note', 1, 'R', 2, 2),
            ('note', 1.5, 'L', -1, -2), pair(2, (1, -3), (5, -2)),
            ('note', 2.25, 'R', 4, -1), ('note', 2.75, 'R', 3, 1),
            ('note', 3, 'L', -1, 1), ('note', 3.25, 'L', 3, -2),
            ('note', 3.5, 'R', 1, -1), pair(3.75, (-2, -1), (0, -1)),
        ),
    },
    'power_hip_sweep': {
        'beats': 4, 'feel': 'straight', 'energy': 2, 'follow': 'same', 'shaped': True, 'figure': True,
        'technique': 'A grounded left-to-right hip sweep with short upper-hand slashes on the syncopated snare. '
                     'The pair steps wide on the bass, then the free hand cuts back through centre.',
        'events': flat(
            pair(0, (-5, -2), (-3, 0)),
            ('note', .5, 'R', -4, 3), ('note', .75, 'L', -2, -2),
            pair(1, (-3, -2), (-1, 2)), ('note', 1.25, 'R', 1, -2),
            ('note', 1.5, 'R', 1, 3), pair(2, (0, -2), (3, 1)),
            ('note', 2.25, 'L', 3, -2),
            pair(3, (2, 1), (5, -1)), ('note', 3.5, 'L', 2, -1),
            ('note', 3.75, 'R', 3, -2),
        ),
    },
    'power_yellow_swing': {
        'beats': 4, 'feel': 'straight', 'energy': 2, 'follow': 'same', 'shaped': True, 'figure': True,
        'technique': 'Keep the yellow bottom-centre / high-side pendulum, and flick the free hand into the '
                     'sixteenth pickup before each swing lands.',
        'events': [
            ('note', 0, 'B', 0, -3), ('note', .25, 'L', -2, 2),
            ('note', .75, 'R', 3, 1), ('note', 1, 'B', 5, 3),
            ('note', 1.5, 'L', 3, -2), ('note', 2, 'B', 0, -3),
            ('note', 2.25, 'R', 2, 2), ('note', 2.75, 'L', -3, 1),
            ('note', 3, 'B', -5, 3), ('note', 3.25, 'R', -4, 2),
            ('note', 1.25, 'L', 4, 2), ('note', 3.5625, 'R', 0, -2),
        ],
    },
    'power_lift_after': {
        'beats': 1, 'feel': 'straight', 'energy': 2, 'follow': 'same', 'shaped': True,
        'technique': 'Three clipped hand changes finish the lift on the exposed sixteenth-note fill.',
        'events': [
            ('note', .25, 'L', -4, 2), ('note', .5, 'R', 0, -3),
            ('note', .75, 'L', 1, -2), ('note', .83, 'R', 0, -2),
        ],
    },
    'power_slam_sync': {
        'beats': 2, 'feel': 'straight', 'energy': 3, 'follow': 'same', 'shaped': True, 'figure': True,
        'technique': 'Land the low joined slam, rebound to opposite sides, then punch across on the offbeat '
                     'before trading the top route.',
        'events': flat(
            ('note', 0, 'B', 0, -4),
            ('note', .25, 'L', -5, -1), ('note', .75, 'R', 5, 2),
            pair(1, (-5, 1), (5, -2)),
            ('note', 1.25, 'L', 0, 4), ('note', 1.5, 'R', -1, -3),
            ('note', 1.75, 'L', -1, 0),
        ),
    },
    'power_cross_sync': {
        'beats': 2, 'feel': 'straight', 'energy': 3, 'follow': 'same', 'shaped': True, 'figure': True,
        'technique': 'A short cross-punch run with one extra hit on the late syncopation before the return step.',
        'events': flat(
            chain('L', [(0, 2, 0), (.5, 1, 4), (1, 5, 4), (1.25, 4, -2), (1.75, -3, -1)],
                  bend=.3, lead=.18, reach=.72),
            chain('R', [(0, 5, 0), (.5, 0, -3), (1, -5, -2), (1.5, -2, 4)],
                  bend=-.3, lead=.18, reach=.72),
        ),
    },
    'power_cross_punch': {
        'beats': 2, 'feel': 'straight', 'energy': 3, 'follow': 'same', 'shaped': True, 'figure': True,
        'technique': 'A compact double cross: both fists strike through the centre with a clear high-low gap, '
                     'then the left hand catches the late syncopation before the return punch.',
        'events': flat(
            chain('L', [(0, -2, 0), (.5, 1.5, 3), (1, -2, 0), (1.25, 0, 1),
                        (1.5, 1.5, 3)], bend=.55, lead=.125, reach=.70, then=(2, -1, -3)),
            chain('R', [(0, 2, 0), (.5, -1.5, -2), (1, 2, 0), (1.5, -1.5, -2)],
                  bend=-.35, lead=.125, reach=.70, then=(2, 1, -3)),
        ),
    },
    'power_slam_rebound': {
        'beats': 2, 'feel': 'straight', 'energy': 3, 'follow': 'same', 'shaped': True, 'peak': 0,
        'technique': 'Slam both fists down, land compact to the left on the bass, then snap the right hand up '
                     'on the delayed snare while the left curls back to guard.',
        'events': flat(
            ('note', 0, 'B', 0, -4),
            pair(1, (-4, -1), (-2, -1), [(1.26, -4, 1.5), (1.55, -2.5, 2), (1.72, -2, 1)]),
            ('note', 1.267, 'R', -1, 3),
        ),
    },
    'power_cross_return': {
        'beats': 2, 'feel': 'straight', 'energy': 3, 'follow': 'same', 'shaped': True, 'figure': True,
        'technique': 'Punch across with the left high, hold the return to guard until the offbeat, then '
                     'punch across with the right high and step out to the left.',
        'events': flat(
            pair(0, (-2, 0), (2, 0), [(.235, .10, 1.8)], [(.235, -.10, -1.2)]),
            pair(.5, (1.5, 3), (-1.5, -2), [(.79, -.6, 1.5)], [(.79, .6, -1)]),
            pair(1.265, (-1.3, -1), (1.3, 1)),
            pair(1.5, (1.5, -2), (-1.5, 3), [(1.74, -.6, -.9)], [(1.74, .6, 1.3)]),
        ),
    },
    'power_final_rebound': {
        'beats': 4, 'feel': 'straight', 'energy': 3, 'follow': 'same', 'shaped': True,
        'technique': 'Scoop from the left hip into a short raised snare contact as the right hand rides '
                     'the other side of the phrase. Fold down before the sample slash.',
        'events': flat(
            pair(0, (-4, -2), (-2, -1), [(.6, -4, -3.6), (1.25, -2.5, -2.4),
                                       (1.85, -1, 1.4), (2.05, -.6, 1.5)]),
            ('note', .75, 'R', 0, 0), ('note', 1.5, 'R', 2, 2),
            ('note', 2, 'R', 3, 1, [(2.5, 4, 0), (3.25, 4, -1)]),
            ('note', 2.305, 'L', -.2, 1), ('note', 3.25, 'L', 2, -2),
        ),
    },
    'power_drop_crash': {
        'beats': 2, 'feel': 'straight', 'energy': 3, 'follow': 'same', 'shaped': True, 'peak': 0,
        'technique': 'Open in a high V on the beat return. The left arm cuts down first on the quick kick '
                     'while the right keeps its longer arc. Catch the next beat low together.',
        'events': flat(
            pair(0, (-4, 5), (4, 5), [(.32, -5.3, 3), (.65, -4.4, .1)],
                 [(.5, 5.5, 2.5), (1, 2.5, -1)]),
            ('note', .80, 'L', -3.8, -1.6),
            pair(1.5, (-2, -2), (2, -2)),
        ),
    },
    'power_finish_land': {
        'beats': 1, 'feel': 'straight', 'energy': 2, 'follow': 'same',
        'technique': 'Finish to the right with the left hand high and the right hand low as the music decays.',
        'events': pair(0, (4, 2), (5.5, -2.5)),
    },
    'sample_snap': {
        'beats': 4, 'feel': 'straight', 'energy': 2, 'follow': 'same', 'shaped': True,
        'technique': 'Snap through syncopated high replies, land in a split, and finish with alternating jabs.',
        'events': flat(
            ('note', 0, 'R', -3, 0), ('note', .5, 'R', -1, 3), ('note', .75, 'L', -5, -1),
            ('note', 1, 'R', 4, 3), pair(1.5, (-3, -3), (2, -1)),
            ('note', 2, 'L', 0, 3), ('note', 2.5, 'L', -4, 2),
            ('note', 3, 'R', -4, -2), ('note', 3.5, 'L', -1, -1),
        ),
    },
    'power_sample_stop': {
        'beats': 4, 'feel': 'straight', 'energy': 2, 'follow': 'same', 'shaped': True,
        'technique': 'Hit the exposed angular sample once, cut a short diagonal rail, and release into the '
                     'stop. The sample return uses the same answer from the other hand.',
        'events': [
            ('note', 0, 'L', -5, -1, [(.2, -4, 2), (.42, -2, 3)]),
        ],
    },
    'power_lift': {
        'beats': 2, 'feel': 'straight', 'energy': 3, 'follow': 'same', 'shaped': True,
        'technique': 'Gather at centre, open up on the chorus peak, then rebound to a low stance.',
        'events': flat(pair(0, (-1, -1), (1, -1)), pair(.5, (-2, 1), (2, 1)),
                       pair(1.225, (-3, 5), (3, 5)), pair(1.75, (-3, -2), (3, -2))),
    },
    'power_wide_lift': {
        'beats': 2, 'feel': 'straight', 'energy': 3, 'follow': 'same', 'shaped': True,
        'technique': 'Prepare low and close, drive both hands wide overhead on the late chorus lift, then gather '
                     'back to the chest.',
        'events': flat(pair(0, (-1, -2), (1, -2)), pair(.5, (-2, 1), (2, 1)),
                       pair(1.225, (-5, 5), (5, 5)), pair(1.75, (-4, -2), (4, -2))),
    },
    'power_pickup': {
        'beats': 2, 'feel': 'straight', 'energy': 2, 'follow': 'same', 'shaped': True,
        'technique': 'Step out of the verse on a low pair, send the free hand up, then arrive on the refrain side '
                     'with the left hand already high.',
        'events': flat(pair(0, (-4, -1), (-2, 1)), ('note', .5, 'R', 0, 3),
                       pair(1, (2, -2), (4, 1)), ('note', 1.5, 'L', 3, 4)),
    },
    'power_release': {
        'beats': 4, 'feel': 'straight', 'energy': 1, 'follow': 'same', 'shaped': True,
        'technique': 'Close on the final hit, then let the hands fall along separated, crossing rails: the left '
                     'hand finishes just right of centre as the right hand keeps travelling toward the far side.',
        'events': flat(pair(0, (-5, -3), (-1, 2),
                            [(.5, -4, -2), (1.5, -1, -3), (2.75, 2, -3)],
                            [(.5, 0, 1.5), (1.5, 2, 0), (2.75, 5, -1)])),
    },
    'annie_waltz_cross': {
        'beats': 3, 'feel': 'any', 'energy': 3, 'follow': 'same', 'shaped': True, 'figure': True,
        'technique': 'A joined high pickup leads into one-column crossed stacks. Trade the upper hand on each '
                     'waltz beat and curve the lower hand around the outside between contacts.',
        'events': flat(
            ('note', 0, 'B', 0, 4),
            pair(.5, (1, 5), (0, -1), [(.75, 1.4, 2)], [(.75, -.4, 2)]),
            pair(1, (1, -1), (0, 5), [(1.5, 1.4, 2)], [(1.5, -.4, 2)]),
            pair(2, (1, 5), (0, -1)),
        ),
    },
    'duck_step': {
        'beats': 4, 'feel': 'straight', 'energy': 3, 'follow': 'both',
        'technique': 'Lower both hands into a duck, move sideways while low, and rise into the next step.',
        'events': flat(
            pair(0, (2, -1), (4, 1)),
            pair(1, (1, -1), (3, 0)), pair(1.5, (-1, -2), (1, -2)),
            pair(2, (-2, -3), (0, -3), [(2.25, -3, -3), (2.5, -4, -2)],
                 [(2.25, -1, -3), (2.5, -2, -2)]), ('crouch', 2),
            pair(3, (-5, -1), (-3, 1)),
            pair(3.5, (-3, 1), (-1, 2)),
        ),
    },
    'hip_sweep': {
        'beats': 4, 'feel': 'straight', 'energy': 2, 'follow': 'mirror',
        'technique': 'Settle the hip into a low side pair, turn through a stacked pickup, and rebound on the other side.',
        'events': flat(
            pair(0, (-5, -1), (-3, 1)), pair(1, (-3, -2), (-1, 2)),
            ('note', 1.5, 'R', 1, 3), pair(2, (0, -2), (3, 1)),
            pair(3, (2, 1), (5, -1)), ('note', 3.5, 'L', 2, -1),
        ),
    },
    'brass_sweep': {
        'beats': 4, 'feel': 'any', 'energy': 2, 'follow': 'mirror',
        'technique': 'Catch the low attack, push a pair of rising rails across, and release into a high and low answer.',
        'events': flat(
            pair(0, (-5, -2), (-3, -2)), pair(1, (-3, -1), (-1, 0),
                 [(1.75, -1, 0), (2.5, 2, 2)], [(1.75, 1, 1), (2.5, 4, 3)]),
            pair(3, (2, -1), (4, 2)),
        ),
    },
    'bass_pocket': {
        'beats': 4, 'feel': 'any', 'energy': 2, 'follow': 'both',
        'technique': 'Two grounded hits rock the body while short opposing accents answer the space between them.',
        'events': flat(
            pair(0, (-4, -2), (-2, -2)), ('note', .75, 'L', -3, 1), ('note', 1, 'R', 1, 2),
            pair(2, (1, -3), (4, -2)), ('note', 2.75, 'R', 3, 1), ('note', 3, 'L', -1, 1),
            pair(3.5, (-1, -1), (1, -1)),
        ),
    },
    'suspended_wave': {
        'beats': 4, 'feel': 'any', 'energy': 1, 'follow': 'mirror',
        'technique': 'One hand rises ahead of the other, then both hang on the melodic ending and release to the next side.',
        'events': flat(
            ('note', 0, 'L', -4, -1, [(1, -3, 2), (1.75, 0, 3), (2.5, 2, 1)]),
            ('note', 1, 'R', 0, -2, [(1.75, 2, -2), (2.5, 4, -1)]),
            pair(3, (2, -1), (4, 0)),
        ),
    },
    'side_lift': {
        'beats': 4, 'feel': 'any', 'energy': 1, 'follow': 'both',
        'technique': 'Lift slowly from a close low pair, then settle to the side that receives the next kick.',
        'events': flat(
            pair(0, (-2, -2), (1, -1), [(.75, -1, 0), (1.5, 0, 2), (2.25, 2, 2)],
                 [(.75, 2, 1), (1.5, 3, 3), (2.25, 4, 3)]),
            pair(3, (2, -1), (4, 1)),
        ),
    },
    'skate_turn': {
        'beats': 4, 'feel': 'straight', 'energy': 2, 'follow': 'same',
        'technique': 'A staggered shoulder dip carries the pair left to right, then a late answer sends it back.',
        'events': flat(
            pair(0, (-4, -1), (-2, 1)), ('note', .5, 'L', -3, -3), ('note', .75, 'R', 0, 2),
            pair(1.25, (-1, -2), (1, 2)), pair(2, (2, -1), (4, 1)),
            ('note', 2.5, 'L', 1, 1), ('note', 2.75, 'R', 2, -1),
            pair(3.5, (-4, 1), (-2, -1)),
        ),
    },
    'mellow_handoff': {
        'beats': 4, 'feel': 'any', 'energy': 1, 'follow': 'mirror',
        'technique': 'A narrow lift passes between the hands and resolves into a joined side step.',
        'events': flat(
            pair(0, (-3, 0), (-1, -2), [(1, -2, 2), (1.5, 0, 1)]),
            ('note', 1, 'R', 0, -2, [(1.75, 1, -1), (2.5, 3, 0)]),
            ('note', 2, 'L', 0, 1), pair(3, (1, -1), (3, 0)),
        ),
    },
    'lateral_sweep': {
        'beats': 4, 'feel': 'straight', 'energy': 3, 'follow': 'same',
        'technique': 'Push off one side, sweep both hands across on rails, then rebound low toward the opening side.',
        'events': flat(
            pair(0, (-5, -1), (-3, 1)),
            pair(.5, (-3, -2), (-1, 0),
                 [(.9, -1.5, -2.5), (1.3, .5, -1.5), (1.7, 2.5, -1)],
                 [(.9, .5, -.5), (1.3, 2.5, .5), (1.7, 4.5, 1)]),
            pair(2, (3, -1), (5, 1)), pair(2.5, (2, 1), (4, 2)),
            pair(3, (0, -2), (2, -1)), pair(3.5, (-2, -1), (0, 1)),
        ),
    },
    'cross_step': {
        'beats': 4, 'feel': 'straight', 'energy': 3, 'follow': 'same',
        'technique': 'Cross into a side step, change height on the landing, then cross back with the other hand on top.',
        'events': flat(
            pair(0, (-5, -1), (-3, 1)), pair(1, (1, -3), (-1, 2)),
            pair(1.5, (2, -2), (3, 1)), pair(2, (3, 1), (5, -1)),
            pair(3, (1, 2), (-1, -2)), pair(3.5, (-2, 1), (0, -1)),
        ),
    },
    'shoulder_step': {
        'beats': 4, 'feel': 'straight', 'energy': 3, 'follow': 'same',
        'technique': 'Drop one shoulder on the way out, change shoulders on the turn, and take a low step back.',
        'events': flat(
            pair(0, (-5, -1), (-3, 1)), pair(.5, (-3, 1), (-1, -1)),
            pair(1, (0, -2), (2, -1)), pair(1.5, (2, -2), (4, 0)),
            pair(2, (3, 0), (5, 1)), pair(2.5, (1, 2), (3, -1)),
            pair(3, (-2, 1), (0, -1)), pair(3.5, (-4, -1), (-2, 1)),
        ),
    },
    'side_stride': {
        'beats': 4, 'feel': 'straight', 'energy': 3, 'follow': 'mirror',
        'technique': 'Take three side steps on successive beats, using a low or tilted pair to prepare each reversal.',
        'events': flat(
            pair(0, (-5, 1), (-3, -1)), pair(.5, (-2, -2), (0, -1)),
            pair(1, (2, -1), (4, 1)), pair(1.5, (0, 1), (2, -1)),
            pair(2, (-4, 1), (-2, 0)), pair(2.5, (-1, -2), (1, 0)),
            pair(3, (3, -1), (5, 1)), pair(3.5, (2, 1), (4, -1)),
        ),
    },
    'pendulum_rails': {
        'beats': 4, 'feel': 'any', 'energy': 2, 'follow': 'same',
        'technique': 'Both hands ride across a low dip, land on the side, and use the next beat to carry the weight back.',
        'events': flat(
            pair(0, (-5, -1), (-3, 1),
                 [(.5, -3, -2), (1, 0, -1), (1.6, 3, 1)],
                 [(.5, -1, 0), (1, 2, 1), (1.6, 5, 2)]),
            pair(2, (3, 1), (5, 2),
                 [(2.5, 1, -1), (3, -2, -2), (3.6, -4, -1)],
                 [(2.5, 3, 0), (3, 0, 0), (3.6, -2, 0)]),
        ),
    },
    'sweep_exchange': {
        'beats': 4, 'feel': 'straight', 'energy': 3, 'follow': 'same',
        'technique': 'Sweep into a high and low landing, then trade the lead as you step back across.',
        'events': flat(
            pair(0, (-5, 0), (-3, -1), [(.5, -3, 1), (1, 0, 2), (1.45, 2, 1)]),
            ('note', .5, 'R', -1, -2), ('note', 1, 'R', 2, -1),
            pair(1.75, (3, -1), (5, 1)),
            pair(2.25, (1, -2), (3, 1), None, [(2.9, 1, 0), (3.5, -2, 0)]),
            ('note', 3, 'L', -2, -2, [(3.5, -4, -1)]),
        ),
    },
    'rail_cross_step': {
        'beats': 4, 'feel': 'straight', 'energy': 3, 'follow': 'same',
        'technique': 'Sweep through a low crossover, land out wide, then cross back with the other hand below.',
        'events': flat(
            pair(0, (-5, -1), (-3, 1),
                 [(.55, -2, -2.5), (1, 1, -2.5), (1.4, 2, -2), (1.75, 3, -1)],
                 [(.55, -2, 2), (1, 0, 2.5), (1.4, 2.3, 2.5), (1.75, 5, 1)]),
            pair(2, (3, -1), (5, 1),
                 [(2.55, 2, 1.5), (3, 1, 2.5), (3.35, -1, 1.5), (3.7, -4.3, .5)],
                 [(2.55, 4, -.6), (3, 0, -2.5), (3.35, -1.6, -2), (3.7, -2.2, -1)]),
        ),
    },
    'offbeat_stride': {
        'beats': 4, 'feel': 'straight', 'energy': 3, 'follow': 'mirror',
        'technique': 'Set up low on the downbeat, then travel between compact pairs on the offbeats.',
        'events': flat(
            pair(0, (-5, -2), (-3, -1)), pair(1.5, (3, 0), (5, 2)),
            pair(2.5, (-5, 0), (-3, 2)), pair(3.5, (3, -2), (5, 0)),
        ),
    },
    'echo_step': {
        'beats': 4, 'feel': 'straight', 'energy': 3, 'follow': 'both',
        'technique': 'Sweep into a low pickup on one side, then rebound through three rising steps.',
        'events': flat(
            pair(0, (2, -1), (4, 1),
                 [(.35, 0, -2), (.72, -3, -2)], [(.35, 2, 0), (.72, -1, -1)]),
            pair(1 + .05, (-4, -3), (-2, -1)),
            pair(2, (-1, 0), (1, 2)),
            pair(3 + .05, (2, 2), (4, 4)),
        ),
    },
    'side_rebound': {
        'beats': 4, 'feel': 'straight', 'energy': 3, 'follow': 'same',
        'technique': 'Keep the hands close, push off a low side landing, and rebound through the opposite hip.',
        'events': flat(
            pair(0, (-5, -2), (-3, -2)), pair(.5, (-4, 0), (-2, -1)),
            pair(1, (-1, -2), (1, -1)), pair(1.5, (1, -1), (3, 1)),
            pair(2, (3, 0), (5, 0)), pair(2.5, (2, 1), (4, 0)),
            pair(3, (0, -2), (2, -2)), pair(3.5, (-3, -1), (-1, 0)),
        ),
    },
    # ---- Full-size gestures (2026-12-09). Reference charts use grid rows -4..4, step 0.6+ units between
    # targets about half the time, and bend their rails into scoops and arches. 'peak' is the beat whose
    # target answers a standout hit: place the move so that beat lands on the peak music_peaks.py reports.
    'sky_burst': {
        'beats': 2, 'feel': 'any', 'energy': 3, 'follow': 'same', 'peak': 0, 'shaped': True,
        'technique': 'Burst both hands up into a wide overhead V on the hit, let them fall down the outside, '
                     'and gather low for the next burst.',
        'events': flat(
            pair(0, (-4, 5), (4, 5), [(.5, -5.5, 2.5), (1, -2.5, -1)], [(.5, 5.5, 2.5), (1, 2.5, -1)]),
            pair(1.5, (-2, -2), (2, -2)),
        ),
    },
    'floor_slam': {
        'beats': 2, 'feel': 'any', 'energy': 3, 'follow': 'same', 'peak': 0, 'shaped': True,
        'technique': 'Slam both hands together onto one low centre target, spring wide, and lift for the next slam.',
        'events': flat(
            ('note', 0, 'B', 0, -4),
            pair(1, (-4, 0), (4, 0), [(1.25, -4, 2)], [(1.25, 4, 2)]),
        ),
    },
    'punch_rise': {
        'beats': 4, 'feel': 'any', 'energy': 3, 'follow': 'mirror', 'peak': 0, 'shaped': True,
        'technique': 'Punch both hands overhead to one side on the hit, curl back down across the body, '
                     'and step low toward the side that punches next.',
        'events': flat(
            pair(0, (1, 5), (4, 3), [(.5, -1, 4), (1, -4, 1), (1.5, -3, -3)],
                 [(.5, 5, 0), (1, 3, -3), (1.5, -1, -4)]),
            pair(2, (-5, 0), (-2, -2)),
            pair(2.5, (-2, -3), (0, -1)),
            pair(3, (-5, -1), (-3, 1)),
            pair(3.5, (-3, -3), (-1, -2)),
        ),
    },
    'scoop_carry': {
        'beats': 4, 'feel': 'any', 'energy': 3, 'follow': 'same', 'shaped': True,
        'technique': 'Carry the pair out through a deep low scoop, then bring it back over a high arch.',
        'events': flat(
            pair(0, (-5, 1), (-3, 2), [(.5, -4, -2), (1, -1, -4), (1.5, 2, -2), (1.75, 3, 0)],
                 [(.5, -2, -1), (1, 1, -3), (1.5, 4, -1), (1.75, 5, 1)]),
            pair(2, (3, 1), (5, 0), [(2.5, 1, 4), (3, -2, 4), (3.5, -4, 2), (3.75, -4, 1)],
                 [(2.5, 4, 3), (3, 1, 4), (3.5, -1, 3), (3.75, -2, 2)]),
        ),
    },
    'bounce_walk': {
        'beats': 4, 'feel': 'straight', 'energy': 3, 'follow': 'same', 'shaped': True,
        'technique': 'Walk the pair across on rails that dip on every eighth, then come back along the top.',
        'events': flat(
            pair(0, (-5, 1), (-3, 2),
                 [(.25, -4, -1), (.5, -3, 1), (.75, -2, -1), (1, -1, 1), (1.25, 0, -1), (1.5, 1, 1), (1.75, 2, 0)],
                 [(.25, -2, 0), (.5, -1, 2), (.75, 0, 0), (1, 1, 2), (1.25, 2, 0), (1.5, 3, 2), (1.75, 4, 1)]),
            pair(2, (3, 2), (5, 1),
                 [(2.25, 2, 4), (2.5, 1, 2), (2.75, 0, 4), (3, -1, 2), (3.25, -2, 4), (3.5, -3, 2), (3.75, -4, 3)],
                 [(2.25, 4, 3), (2.5, 3, 1), (2.75, 2, 3), (3, 1, 1), (3.25, 0, 3), (3.5, -1, 1), (3.75, -2, 2)]),
        ),
    },
    'loop_lead': {
        'beats': 2, 'feel': 'any', 'energy': 3, 'follow': 'mirror', 'shaped': True,
        'technique': 'One hand draws a full loop on its own side while the other marks the beat low, wide and high.',
        'events': flat(
            ('note', 0, 'R', 1, 1, [(.25, 3, -1), (.5, 5, 1), (.75, 3, 3), (1, 1, 1)]),
            ('note', 0, 'L', -3, -3), ('note', .5, 'L', -5, 0), ('note', 1, 'L', -3, 3),
        ),
    },
    # ---- Rotations (2026-12-09). The comfort pass had swapped the full-size Dragostea windmill for
    # shoulder_roll; with reference-calibrated reach limits the real one is playable again.
    'double_windmill': {
        'beats': 2, 'feel': 'straight', 'energy': 3, 'follow': 'same', 'peak': 0,
        'technique': 'Dragostea 0:24: on every eighth the pair goes side, stack, other side, stack with the other '
                     'hand on top. Each hand draws a full circle, the two turning in opposite directions.',
        'events': flat(pair(0, (-5, 0), (-3, 0)), pair(.5, (0, -3), (0, 5)),
                       pair(1, (3, 0), (5, 0)), pair(1.5, (0, 5), (0, -3))),
    },
    'chop_rotation': {
        'beats': 2, 'feel': 'any', 'energy': 3, 'follow': 'same', 'shaped': True,
        'technique': 'Stronger 1:36 rotation: one hand rises near the centre and slashes down to its own side '
                     'while the other waits low; on the next beat they trade, so top and bottom swap every beat.',
        'events': [
            ('note', 0, 'L', -1, 3, [(.35, -3.5, 1), (.75, -3, -3)]), ('note', 0, 'R', 0, -3),
            ('note', 1, 'R', 1, 3, [(1.35, 3.5, 1), (1.75, 3, -3)]), ('note', 1, 'L', 0, -3),
        ],
    },
    'swoop_rotation': {
        'beats': 2, 'feel': 'any', 'energy': 3, 'follow': 'same', 'shaped': True,
        'technique': 'Stronger 1:39 rotation on the other axis: each hand in turn swoops in from its side to the '
                     'low centre while the other holds near the middle, so left and right trade every beat. '
                     'The first hold sits at the shoulder: from row 2 a repeat had to jump from the low centre '
                     'to it in under half a beat (Too Easy 1:13, 4.4 units/s).',
        'events': [
            ('note', 0, 'R', 4, 1, [(.3, 3, -2), (.6, 0, -3)]), ('note', 0, 'L', 1, 0),
            ('note', 1, 'L', -4, 1, [(1.3, -3, -2), (1.6, 0, -3)]), ('note', 1, 'R', -1, -2),
        ],
    },
    'scoop_pendulum': {
        'beats': 4, 'feel': 'any', 'energy': 3, 'follow': 'same', 'shaped': True,
        'technique': 'Lights (Bassnectar remix) 1:03.6, rail version of the pendulum: the pair drops to the '
                     'bottom centre, rides rails up to a high landing on one side, then drops and scoops to the other.',
        'events': flat(
            pair(0, (-1, -3), (1, -3), [(.3, -2.5, -2.5), (.6, -4, -1), (.75, -4.5, 0)],
                 [(.3, -.5, -2), (.6, -1.5, 1), (.75, -2, 2)]),
            pair(1, (-5, 2), (-2, 4)),
            pair(2, (-1, -3), (1, -3), [(2.3, .5, -2), (2.6, 1.5, 1), (2.75, 2, 2)],
                 [(2.3, 2.5, -2.5), (2.6, 4, -1), (2.75, 4.5, 0)]),
            pair(3, (2, 4), (5, 2)),
        ),
    },
    # One-beat connectors: line a peak move up with a hit on any beat of the bar.
    'gather': {
        'beats': 1, 'feel': 'any', 'energy': 1, 'follow': 'both',
        'technique': 'Draw both hands in low before a burst.',
        'events': pair(0, (-1, -3), (1, -3)),
    },
    'lift_gather': {
        'beats': 1, 'feel': 'any', 'energy': 1, 'follow': 'both',
        'technique': 'Raise both hands close together before a slam.',
        'events': pair(0, (-1, 3), (1, 3)),
    },
    'side_land': {
        'beats': 1, 'feel': 'any', 'energy': 2, 'follow': 'mirror',
        'technique': 'Land the pair on one side; mirror it to land on the other.',
        'events': pair(0, (-5, -1), (-3, 1)),
    },
    # ---- Rail figures: both hands keep travelling along rails in one motion the player can name ----
    # The figure_pct gate counts these (and the rotation and swing runs); recraft.py puts them in place of
    # plain pair-after-pair flow. Each is an original arrangement of a reference technique.
    'fist_pump': {
        'beats': 4, 'feel': 'straight', 'energy': 3, 'follow': 'mirror', 'shaped': True, 'figure': True,
        'technique': 'Dragostea 0:18.9: both fists pump from the chest to overhead on every eighth, twice up to '
                     'one side, then twice up to the other. A target sits at every peak and every bottom, joined '
                     'by short rails that bow out on the way up and in on the way down.',
        'events': chains([(0, -2, 0), (.5, -3.5, 3), (1, -2, 0), (1.5, -3.5, 3), (2, -1.5, 0), (2.5, 0, 3.5),
                          (3, -1.5, 0), (3.5, 0, 3.5)],
                         [(0, 2, 0), (.5, .5, 3.5), (1, 2, 0), (1.5, .5, 3.5), (2, 1.5, 0), (2.5, 3.5, 3),
                          (3, 1.5, 0), (3.5, 3.5, 3)], bend=.6),
    },
    'seesaw_flap': {
        'beats': 2, 'feel': 'any', 'energy': 3, 'follow': 'same', 'shaped': True, 'figure': True,
        'technique': 'Dragostea 2:19.9: the arms pump in turn, one up while the other drops, a target at each '
                     'peak and each bottom. (Before 2026-12-09 both hands tapped one spot by the centre every '
                     'beat with the rails flapping out and back, which Yale Yale showed to be too easy.)',
        'events': chains([(0, -2, -1.5), (.5, -3.5, 2.5), (1, -1.5, -1.5), (1.5, -3, 2.5)],
                         [(0, 3.5, 2.5), (.5, 2, -1.5), (1, 3, 2.5), (1.5, 1.5, -1.5)], bend=.5),
    },
    'side_throw': {
        'beats': 2, 'feel': 'any', 'energy': 3, 'follow': 'same', 'shaped': True, 'figure': True,
        'technique': 'Dragostea 1:12.3: the pair lands low by one hip and throws up and out on short rails, then '
                     'lands by the other hip and throws the other way.',
        'events': flat(
            pair(0, (0, -2), (2, -2), [(.25, 1, -1.5), (.55, 2, 1.5)], [(.25, 3, -1.5), (.55, 4, 1.5)]),
            pair(1, (-2, -2), (0, -2), [(1.25, -3, -1.5), (1.55, -4, 1.5)], [(1.25, -1, -1.5), (1.55, -2, 1.5)]),
        ),
    },
    'arm_circles': {
        'beats': 4, 'feel': 'any', 'energy': 2, 'follow': 'same', 'shaped': True, 'figure': True,
        'technique': 'Dragostea 2:18: both arms circle outward from the centre over two beats, then the other '
                     'way round, like a breaststroke. A target marks each quarter of the circle.',
        'events': flat(chains([(0, -1, 0), (.5, -2.75, 2.5), (1, -4.5, 0), (1.5, -2.75, -2.5)],
                              [(0, 1, 0), (.5, 2.75, 2.5), (1, 4.5, 0), (1.5, 2.75, -2.5)], bend=-.7),
                       chains([(2, -1, 0), (2.5, -2.75, -2.5), (3, -4.5, 0), (3.5, -2.75, 2.5)],
                              [(2, 1, 0), (2.5, 2.75, -2.5), (3, 4.5, 0), (3.5, 2.75, 2.5)], bend=.7)),
    },
    'butterfly': {
        'beats': 2, 'feel': 'any', 'energy': 3, 'follow': 'same', 'shaped': True, 'figure': True,
        'technique': 'Both arms open wide and close in on every eighth, crossing their own path, so each hand '
                     'draws a bow tie: low centre, wide high, high centre, wide low.',
        'events': chains([(0, -1, -1.5), (.5, -5, 1.5), (1, -1, 1.5), (1.5, -5, -1.5)],
                         [(0, 1, -1.5), (.5, 5, 1.5), (1, 1, 1.5), (1.5, 5, -1.5)], bend=.4),
    },
    'cross_punch': {
        'beats': 2, 'feel': 'straight', 'energy': 3, 'follow': 'same', 'shaped': True, 'figure': True,
        'technique': 'Boxing combination: both fists punch across the centre at once, one high and one low, '
                     'snap back to guard, then punch again with the heights swapped. The high and low punches '
                     'keep the rails three rows apart where they cross (the first version crossed at one height '
                     'and the packaged audit found the hands 0.15 units apart, GOOBA 2026-12-09).',
        'events': chains([(0, -2, 0), (.5, 1.5, 3), (1, -2, 0), (1.5, 1.5, -2)],
                         [(0, 2, 0), (.5, -1.5, -2), (1, 2, 0), (1.5, -1.5, 3)], bend=.3, loop=2),
    },
    'dead_wrong_pick_roll': {
        'beats': 4, 'feel': 'any', 'energy': 2, 'follow': 'mirror', 'shaped': True,
        'technique': 'Reach around the two guitar contacts while the other hand follows the bass underneath. '
                     'The picked phrase folds across the center and passes to the other hand on the answer.',
        'events': [
            ('note', 0, 'L', -2, 1, [(.27, -4.1, 1.8), (.56, -3.4, 3.9), (.77, -2.05, 2.9)]),
            ('note', 0, 'R', .65, -2.45, None),
            ('note', .5, 'R', -.45, -1.65, None),
            ('note', 1, 'L', -1.15, 2.35, [(1.26, -.8, 3.25), (1.55, .7, 4.2), (1.78, 1.95, 1.9)]),
            ('note', 1, 'R', .7, -2.65, None),
            ('note', 1.5, 'R', 2.85, -1.8, None),
            ('note', 2, 'L', 1.7, .8, None),
            ('note', 2, 'R', 3.55, 1.85, [(2.27, 4.65, 3.95), (2.54, 2.9, 4.15), (2.77, 1.3, 2.9)]),
            ('note', 2.5, 'L', .35, -1.9, None),
            ('note', 3, 'R', 1.35, 2.0, [(3.27, 2.95, .6), (3.53, 3.45, -1.6), (3.7, 1.65, -1.92)]),
            ('note', 3, 'L', -1.35, -2.15, None),
            ('note', 3.5, 'L', -2.55, -1.3, None),
        ],
    },
    'disco_point': {
        'beats': 4, 'feel': 'any', 'energy': 2, 'follow': 'same', 'shaped': True, 'figure': True,
        'technique': "Stayin' Alive: one arm points high out to its side while the other rests on the hip; on "
                     'each beat they swap, swinging through a curved rail. The last point reaches across.',
        'events': flat(chain('L', [(0, -4, 4), (1, -1.5, -2.5), (2, -4.5, 3), (3, -1.5, -2.5)], 1, reach=.8),
                       chain('R', [(0, 1.5, -2.5), (1, 4, 4), (2, 1.5, -2.5), (3, 4.5, 3)], -1, reach=.8)),
    },
    # ---- Car and gangster figures (The Last Ride, 2026-12-09: "much harder", "like waving a gun out the
    # window of a car"). Each has a target on every eighth for at least one hand.
    'window_arm': {
        'beats': 4, 'feel': 'any', 'energy': 3, 'follow': 'mirror', 'shaped': True, 'figure': True,
        'technique': 'Cruising with one arm out of the car window: the right arm waves the piece up and down on '
                     'every eighth far out to its side while the left hand steers low near the chest; a wall on '
                     'the far side leans the body out of the window. Mirrored, the other arm takes the window.',
        'events': flat(chain('R', [(0, 4, .5), (.5, 4.5, 3.5), (1, 5.5, 0), (1.5, 4.5, 3), (2, 5, .5),
                                   (2.5, 4, 3.5), (3, 5.5, 0), (3.5, 3, 1)], .4, lead=.22, then=(4, -.5, -2)),
                       chain('L', [(0, .5, -2), (1, 2, -.5), (2, .5, -2.5), (3, 2, -.5)], -.6, lead=.22),
                       ('wall', 0, 'left'), ('wall', 2, 'left')),
    },
    'steering_wheel': {
        'beats': 4, 'feel': 'any', 'energy': 2, 'follow': 'same', 'shaped': True, 'figure': True,
        'technique': 'Both hands on a big wheel at nine and three: turn it right until the left hand is straight '
                     'over the right, back, then left until the right hand is on top; a target on every eighth.',
        'events': chains([(0, -3, 0), (.5, -2, 2.5), (1, 0, 3.5), (1.5, -2, 2.5), (2, -3, 0), (2.5, -2, -2.5),
                          (3, 0, -3.5), (3.5, -2, -2.5)],
                         [(0, 3, 0), (.5, 2, -2.5), (1, 0, -3.5), (1.5, 2, -2.5), (2, 3, 0), (2.5, 2, 2.5),
                          (3, 0, 3.5), (3.5, 2, 2.5)], bend=-.5, loop=4, lead=.22),
    },
    'finger_guns': {
        'beats': 2, 'feel': 'any', 'energy': 3, 'follow': 'same', 'shaped': True, 'figure': True,
        'technique': 'Both hands point and fire low out to one side, kick high with the recoil, then swing '
                     'across to fire at the other side and kick again.',
        'events': chains([(0, -4, 0), (.5, -2.5, 3), (1, 1, .5), (1.5, 2, 3.5)],
                         [(0, -1, .5), (.5, 0, 3.5), (1, 4, 0), (1.5, 4.5, 3)], bend=.3, loop=2, lead=.22),
    },
    'b_boy_cross': {
        'beats': 2, 'feel': 'any', 'energy': 3, 'follow': 'same', 'shaped': True, 'figure': True,
        'technique': 'B-boy stance: the arms cross in an X in front of the chest, then fling out wide; the next '
                     'cross puts the other hand on top and the arms fling out low.',
        'events': chains([(0, 1.5, 1), (.5, -3.5, 2.5), (1, 1.5, -1.5), (1.5, -3.5, -.5)],
                         [(0, -1.5, -1.5), (.5, 3.5, 2.5), (1, -1.5, 1), (1.5, 3.5, -.5)], bend=.2, loop=2, lead=.22),
    },
    'hands_up_wave': {
        'beats': 4, 'feel': 'any', 'energy': 3, 'follow': 'same', 'shaped': True, 'figure': True,
        'technique': 'Hands in the air for a high chant (Yale Yale 0:13.5, "when you call my name"): both hands '
                     'wave together overhead: high left, a dip through the middle on the and, high right, then '
                     'one long sweep back across the top to the left; twice per bar.',
        'events': chains([(0, -4, 3.5), (.5, -1.5, 1.5), (1, 1, 3.5), (2, -4, 3.5), (2.5, -1.5, 1.5), (3, 1, 3.5)],
                         [(0, -1, 3.5), (.5, 1.5, 1.5), (1, 4, 3.5), (2, -1, 3.5), (2.5, 1.5, 1.5), (3, 4, 3.5)],
                         bend=.4, loop=4, lead=.22),
    },
    'yellow_swing': {
        'beats': 4, 'feel': 'any', 'energy': 2, 'follow': 'same', 'shaped': True, 'figure': True,
        'technique': 'One yellow two-hand target per beat swings bottom centre, top right, bottom centre, top '
                     'left, a pendulum hung upside down. The body dips at the bottom and reaches wide up on each '
                     'side (widened after the 2026-12-09 headset round); two in a row count as a swing run.',
        'events': [('note', 0, 'B', 0, -3), ('note', 1, 'B', 5, 3), ('note', 2, 'B', 0, -3), ('note', 3, 'B', -5, 3)],
    },
    'windmill_sway': {
        'beats': 2, 'feel': 'straight', 'energy': 3, 'follow': 'same', 'shaped': True, 'figure': True,
        'technique': "Hustlin' Pirates experiment (2026-12-09): the double windmill with a side wall on each side "
                     'landing, so the body sways left and right under the circling arms, as pendulum_sway does '
                     'for the pendulum. Enable its walls on the entry ("walls": true) when the timeline turns '
                     'move walls off.',
        'events': [('note', 0, 'L', -5, 0), ('note', 0, 'R', -3, 0), ('wall', 0, 'right'),
                   ('note', .5, 'L', 0, -3), ('note', .5, 'R', 0, 5),
                   ('note', 1, 'L', 3, 0), ('note', 1, 'R', 5, 0), ('wall', 1, 'left'),
                   ('note', 1.5, 'L', 0, 5), ('note', 1.5, 'R', 0, -3)],
    },
    'twin_loop': {
        'beats': 2, 'feel': 'any', 'energy': 2, 'follow': 'same', 'shaped': True, 'figure': True,
        'technique': 'Stronger 2:44: both hands hold one two-hand rail that loops across the body every two beats.',
        'events': [('note', 0, 'B', 2, 0, [(.35, .5, -2.5), (.7, -2, -2.5), (1.05, -3, .5), (1.4, -1, 3),
                                           (1.75, 1.5, 2)])],
    },
}


# Removed after headset play on 2026-12-09; do not bring them back: center_propeller, shoulder_roll,
# shoulder_roll_trip and compact_roll made crooked windmills (crossed stacks a column or two apart), and
# hip_lift tapped the hips while its rails scooped out. Use double_windmill, propeller, pendulum_roll or
# chop_rotation for a straight top-bottom windmill.
REMOVED = ('center_propeller', 'shoulder_roll', 'shoulder_roll_trip', 'compact_roll', 'hip_lift')


def move(name):
    """A move's definition by name."""
    return MOVES[name]

# These variants preserve the same underlying gesture.
MOVE_FAMILIES = {
    'pendulum_sway': 'pendulum',
    'pendulum_roll_trip': 'pendulum_roll',
    'wall_sway_other': 'wall_sway',
    'windmill_trip': 'windmill',
    'uncross': 'cross_over_under',
    'double_windmill': 'pendulum_roll',
    'swoop_rotation': 'chop_rotation',
    'scoop_pendulum': 'pendulum',
}

PREFERRED_VARIANTS = {
    'cross_over_under': 'center_cross', 'uncross': 'center_release',
    'long_rail_with_accents': 'riff_rail_exchange', 'windmill': 'side_circle', 'windmill_trip': 'side_circle_trip',
    'pump_flick': 'shoulder_flick', 'diagonal_flick': 'rounded_flick', 'triplet_arc': 'triplet_vocal_sweep',
    'rail_swing': 'triplet_scoop', 'stomp_step': 'stomp_stride',
    'wall_sway': 'wall_step', 'wall_sway_other': 'wall_step', 'arc_handoff': 'compact_handoff',
}
MOVE_FAMILIES.update({replacement: MOVE_FAMILIES.get(original, original)
                      for original, replacement in PREFERRED_VARIANTS.items()})


def clamp(value, low, high):
    return max(low, min(high, value))


def stretched(gy, stretch):
    """Scale a height away from the shoulder line; targets stay on whole grid rows -4..4."""
    if stretch == 1 or abs(gy) >= 4.5:
        return gy
    return clamp(round(gy * stretch), -4, 4)


def widened(gx, widen):
    """Push a position beyond two columns from centre further out; the centre (and its crossings) stays.

    widen 1.5 turns columns 3, 4 and 5 into 3.5, 5 and 6.5 (kept inside +-5.5, the side reach). Crossed pairs sit within
    two columns of centre, so the 0.42-unit crossed-width limit still holds.
    """
    if widen == 1 or abs(gx) <= 2:
        return gx
    return math.copysign(min(5.5, round((2 + (abs(gx) - 2) * widen) * 2) / 2), gx)


def bounced(way, amplitude, period):
    """Bend a rail [(beat, x, y), ...] (units) into beat-synced scoops, keeping both ends in place.

    Each period the hand swings away from the rail's straight line and back. A level or diagonal rail
    dips (or lifts when it runs low in the reach); an upright rail bows outward, away from the other
    hand. Bowing inward made the two rails of an opening pair meet in the middle.
    """
    start, end = way[0][0], way[-1][0]
    if amplitude <= 0 or end - start < .5:
        return way
    dense = [way[0], *catmull_rom(way, period / 8)]
    (_, x0, y0), (_, x1, y1) = dense[0], dense[-1]
    chord = math.hypot(x1 - x0, y1 - y0)
    mid_x = sum(point[1] for point in dense) / len(dense)
    mid_y = sum(point[2] for point in dense) / len(dense)
    if chord < 2 * G:  # a loop or a hold in place: swing vertically
        normal = (0.0, 1.0 if mid_y < -1.5 * G else -1.0)
    else:
        normal = (-(y1 - y0) / chord, (x1 - x0) / chord)
        if abs(normal[1]) >= .3:
            flip = (normal[1] > 0) != (mid_y < -1.5 * G)  # dip, or lift a low rail
        else:
            flip = normal[0] * mid_x < 0  # upright rail: bow outward
        if flip:
            normal = (-normal[0], -normal[1])
        # A rail that already arcs keeps its side: pushing an overhead arc into a dip sent it
        # through the other hand's low path (Beggin bar 6, sweep_exchange).
        offsets = [(x - x0) * normal[0] + (y - y0) * normal[1] for _, x, y in dense]
        existing = max(offsets, key=abs)
        if abs(existing) >= G and existing < 0:
            normal = (-normal[0], -normal[1])
    out = []
    for beat, x, y in dense:
        part = (beat - start) / (end - start)
        swing = (math.sin(math.pi * (beat - start) / period) ** 2
                 * math.sqrt(max(0.0, math.sin(math.pi * part))) * amplitude * G)
        out.append((beat, clamp(x + normal[0] * swing, -REACH_X, REACH_X),
                    clamp(y + normal[1] * swing, Y_RANGE[0] * G, Y_RANGE[1] * G)))
    return out


def place(name, start, mirror=False, vflip=False, lift=0, shift=0, stretch=1, bounce=0, bounce_period=1,
          widen=1, beat_seconds=None):
    """Return beat-based events for one move placed at `start` (in beats from the anchor).

    stretch scales heights (1.33 turns rows -3..3 into -4..4); widen pushes the outer columns out
    (see widened); bounce adds a dip of that many grid steps to each rail of at least half a beat,
    once per bounce_period beats. With beat_seconds, a bounce that would push a rail past
    BOUNCE_SPEED is halved, then dropped.
    """
    move = MOVES[name]
    notes, walls, crouches = [], [], []

    def xy(gx, gy, head=False):
        gx = widened(-gx if mirror else gx, widen)
        gy = stretched(gy, stretch) if head else (gy if stretch == 1 or abs(gy) >= 4.5
                                                  else clamp(gy * stretch, -4, 4))
        gy = -gy if vflip else gy
        return clamp(gx + shift, *X_RANGE) * G, clamp(gy + lift, *Y_RANGE) * G

    for event in move['events']:
        kind = event[0]
        if kind == 'wall':
            side = event[2]
            if mirror and side != 'center':
                side = 'left' if side == 'right' else 'right'
            walls.append({'beat': start + event[1], 'side': side})
        elif kind == 'crouch':
            crouches.append({'beat': start + event[1]})
        else:
            _, beat, hand, gx, gy, *extra = event
            rail = extra[0] if extra else None
            optional = len(extra) > 1 and extra[1] == 'opt'
            if mirror and hand != 'B':
                hand = 'L' if hand == 'R' else 'R'
            x, y = xy(gx, gy, head=True)
            note = {'beat': start + beat, 'hand': {'L': 'left', 'R': 'right', 'B': 'both'}[hand],
                    'x': round(x, 4), 'y': round(y, 4), 'move': name}
            if optional:
                note['optional'] = True
            if rail:
                way = [(start + beat, x, y), *((start + b, *xy(rx, ry)) for b, rx, ry in rail)]
                shaped = bounced(way, bounce, bounce_period)
                if beat_seconds and shaped is not way and rail_peak_speed(shaped, beat_seconds) > BOUNCE_SPEED:
                    shaped = bounced(way, bounce / 2, bounce_period)
                    if rail_peak_speed(shaped, beat_seconds) > BOUNCE_SPEED:
                        shaped = way
                if shaped is not way:
                    note['plain'] = [[round(b, 6), round(px, 4), round(py, 4)] for b, px, py in way[1:]]
                note['rail'] = [[round(b, 6), round(px, 4), round(py, 4)] for b, px, py in shaped[1:]]
            notes.append(note)
    for note in notes:  # keep a bounce only where it leaves room for the other hand
        plain = note.pop('plain', None)
        if plain and closest_other(note, note['rail'], notes) < BOUNCE_ROOM <= closest_other(note, plain, notes):
            note['rail'] = plain
    return notes, walls, crouches


def straighten_flips(notes):
    """Put both hands of a flipping stack in one column; return how many stacks moved.

    When two stacked pairs (three or more rows apart, two columns or fewer apart) at most two beats apart swap
    which hand is on top, each goes to its middle column, rounded toward the centre; crossed arms keep one
    column of crossing so the crossover still reads. A crooked flip played
    harder and less clean than a straight top-bottom swap (Yale Yale, 2026-12-09). Works on placed notes
    (beats, units), so flips that span two moves are straightened too.
    """
    by_beat = {}
    for note in notes:
        if note['hand'] in ('left', 'right'):
            by_beat.setdefault(round(note['beat'], 6), {})[note['hand']] = note
    stacks = []
    for beat, hands in sorted(by_beat.items()):
        if len(hands) == 2:
            left, right = hands['left'], hands['right']
            if abs(left['y'] - right['y']) >= 3 * G - .01 and abs(left['x'] - right['x']) <= 2 * G + .01:
                stacks.append((beat, left, right, left['y'] > right['y']))
    flipping = set()
    for (beat, *_, top), (later, *_, later_top) in zip(stacks, stacks[1:]):
        if later - beat <= 2.05 and top != later_top:
            flipping.update((beat, later))
    moved = 0
    for beat, left, right, _ in stacks:
        if beat not in flipping:
            continue
        column = (left['x'] + right['x']) / 2 / G
        if left['x'] > right['x'] + .001:  # crossed arms keep a one-column crossing: still a readable crossover
            placed = (round((column + .5) * G, 4), round((column - .5) * G, 4))
        else:
            column = math.copysign(math.floor(abs(column) + .01), column) if abs(column % 1 - .5) < .01                 else round(column)
            placed = (round(column * G, 4),) * 2
        if (left['x'], right['x']) != placed:
            left['x'], right['x'] = placed
            moved += 1
    return moved


def rail_peak_speed(way, beat_seconds):
    """Fastest segment of a [(beat, x, y), ...] rail in units per second."""
    return max((math.dist(a[1:], b[1:]) / max((b[0] - a[0]) * beat_seconds, 1e-6) for a, b in zip(way, way[1:])),
               default=0)


BOUNCE_ROOM = .25  # units between a bounced rail and the other hand; the audit flags hands closer than 0.215


def closest_other(note, rail, notes):
    """Smallest distance from a rail to the other hand's path inside the move, travel between contacts included."""
    if note['hand'] == 'both':
        return math.inf
    path = sorted(point for other in notes if other['hand'] not in (note['hand'], 'both')
                  for point in [(other['beat'], other['x'], other['y']), *map(tuple, other.get('rail', ()))])
    if not path:
        return math.inf
    best = math.inf
    for beat, x, y in rail:
        if not path[0][0] - .25 <= beat <= path[-1][0] + .25:
            continue
        later = next((i for i, point in enumerate(path) if point[0] >= beat), len(path) - 1)
        first, second = path[max(0, later - 1)], path[later]
        ratio = 0 if second[0] == first[0] else min(1, max(0, (beat - first[0]) / (second[0] - first[0])))
        best = min(best, math.dist((x, y), (first[1] + (second[1] - first[1]) * ratio,
                                            first[2] + (second[2] - first[2]) * ratio)))
    return best


def catmull_rom(points, step):
    """Densify [(t, x, y), ...] (first point = the target) into rail segments after the target."""
    out = []
    padded = [points[0], *points, points[-1]]
    for i in range(1, len(padded) - 2):
        p0, p1, p2, p3 = padded[i - 1], padded[i], padded[i + 1], padded[i + 2]
        count = max(2, math.ceil((p2[0] - p1[0]) / step))
        for k in range(1, count + 1):
            u = k / count
            t = p1[0] + (p2[0] - p1[0]) * u
            coords = []
            for axis in (1, 2):
                a, b, c, d = p0[axis], p1[axis], p2[axis], p3[axis]
                coords.append(.5 * (2 * b + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u * u
                                    + (-a + 3 * b - 3 * c + d) * u ** 3))
            out.append([round(t, 6), round(coords[0], 4), round(coords[1], 4)])
    return out


def on_ticks(head, rail, bpm, spacing=.03):
    """Resample a dense rail [[t, x, y], ...] after `head` (t, x, y) at packaged tick times.

    pack_synth rounds every rail point to a 1/64-beat tick. On 27 ms segments that rounding sped rails
    up by as much as 40% (Water, 2026-12-09). Points at least `spacing` seconds (and four ticks) apart
    that already sit on ticks make the packaged path match the source the audit checked.
    """
    ticks_per_second = bpm * 64 / 60
    gap = max(4, math.ceil(spacing * ticks_per_second))
    # the tail rounds down so the reach to the next target never gets shorter
    first, last = round(head[0] * ticks_per_second), math.floor(rail[-1][0] * ticks_per_second + 1e-6)
    if last - first < 2:
        return rail
    path = [list(head), *rail]
    ticks = list(range(first + gap, last, gap))
    if ticks and last - ticks[-1] < gap / 2:
        ticks.pop()
    out, index = [], 0
    for tick in ticks:
        t = tick / ticks_per_second
        while index + 2 < len(path) and path[index + 1][0] < t:
            index += 1
        (t0, x0, y0), (t1, x1, y1) = path[index][:3], path[index + 1][:3]
        ratio = 0 if t1 <= t0 else min(1, max(0, (t - t0) / (t1 - t0)))
        out.append([round(t, 6), round(x0 + (x1 - x0) * ratio, 4), round(y0 + (y1 - y0) * ratio, 4)])
    out.append([round(last / ticks_per_second, 6), rail[-1][1], rail[-1][2]])
    return out


def to_seconds(notes, walls, crouches, bpm, anchor):
    """Convert beat-based events to the pack_synth source format (absolute seconds)."""
    beat = 60 / bpm
    step = min(beat / 12, .05)
    out_notes = []
    for note in notes:
        seconds = anchor + note['beat'] * beat
        item = {'time': round(seconds, 6), 'hand': note['hand'], 'x': note['x'], 'y': note['y']}
        if note.get('rail'):
            way = [(seconds, note['x'], note['y'])] + [(anchor + b * beat, x, y) for b, x, y in note['rail']]
            if (not all(math.isfinite(value) for point in way for value in point)
                    or any(p[0] >= q[0] for p, q in zip(way, way[1:]))):
                raise ValueError(f'{note["hand"]} {note.get("move", "target")} at {seconds:.3f}s '
                                 'needs finite, increasing rail waypoints')
            # The spline can overshoot its waypoints; keep the rail inside the reach envelope.
            dense = [[t, round(clamp(x, -REACH_X, REACH_X), 4), round(clamp(y, Y_RANGE[0] * G, Y_RANGE[1] * G), 4)]
                     for t, x, y in catmull_rom(way, step)]
            item['rail'] = on_ticks(way[0], dense, bpm)
        out_notes.append(item)
    out_walls = [{'time': round(anchor + w['beat'] * beat, 6), 'side': w['side']} for w in walls]
    out_crouches = [{'time': round(anchor + c['beat'] * beat, 6)} for c in crouches]
    return out_notes, out_walls, out_crouches


def check_sequence(notes, walls, bpm, label, max_speed=4.6, min_gap=.09):
    """Return human-readable problems for an already-rendered sequence (seconds)."""
    problems = []
    for hand in ('left', 'right'):
        objs = sorted((n for n in notes if n['hand'] in (hand, 'both')), key=lambda n: n['time'])
        for a, b in zip(objs, objs[1:]):
            end = a['rail'][-1] if a.get('rail') else [a['time'], a['x'], a['y']]
            gap = b['time'] - end[0]
            if gap < min_gap:
                problems.append(f'{label}: {hand} hand has {gap * 1000:.0f} ms from {end[0]:.3f}s to {b["time"]:.3f}s')
                continue
            speed = math.dist(end[1:], (b['x'], b['y'])) / gap
            if speed > max_speed:
                problems.append(f'{label}: {hand} hand jumps at {speed:.1f} units/s into {b["time"]:.3f}s')
    by_time = {}
    for n in notes:
        by_time.setdefault(round(n['time'], 4), {})[n['hand']] = n
    for t, hands in by_time.items():
        if 'left' in hands and 'right' in hands:
            left, right = hands['left'], hands['right']
            if left['x'] > right['x'] + .02 and abs(left['y'] - right['y']) < 2 * G - .01:
                problems.append(f'{label}: crossed pair without 2 grid steps of height gap at {t:.3f}s')
            if math.dist((left['x'], left['y']), (right['x'], right['y'])) < .2:
                problems.append(f'{label}: hands closer than 0.2 at {t:.3f}s')
    for wall in walls:
        blocked = -1 if wall['side'] == 'left' else 1 if wall['side'] == 'right' else 0
        for n in notes:
            if blocked and abs(n['time'] - wall['time']) <= .08 and blocked * n['x'] > .05:
                problems.append(f'{label}: target at {n["time"]:.3f}s sits behind a {wall["side"]} wall')
    for n in notes:
        if abs(n['x']) > 6 * G + .001 or not -4 * G - .001 <= n['y'] <= 5 * G + .001:
            problems.append(f'{label}: target outside the reach envelope at {n["time"]:.3f}s')
    return problems


RAIL_SPEED = 5.5  # units/s between rail points; audit_charts.RAIL_SPEED


def rail_speed_problems(notes, label):
    problems = []
    for note in notes:
        path = [(note['time'], note['x'], note['y']), *note.get('rail', ())]
        for first, second in zip(path, path[1:]):
            speed = math.dist(first[1:], second[1:]) / max(second[0] - first[0], 1e-3)
            if speed > RAIL_SPEED:
                problems.append(f'{label}: {note["hand"]} rail at {note["time"]:.3f}s moves {speed:.1f} units/s')
                break
    return problems


def close_hand_problems(notes, walls, label):
    """The packaged audit's close-hands flag on a rendered sequence: two moving hands' rails that pass within
    0.215 units (the first cross_punch crossed at one height, GOOBA 2026-12-09)."""
    from mastersynth.gates.audit_charts import movement

    return [f'{label}: hands {distance:.2f} apart at {seconds:.3f}s while both move'
            for kind, seconds, distance in movement({'notes': notes, 'walls': walls}) if kind == 'close active hands']


def self_check():
    failures, enlarged = 0, []
    for bpm in (96, 130.128):
        for name, move in MOVES.items():
            for mirror in (False, True):
                # build_dance never bounces a shaped move: its rails are the choreography
                for scale in ({}, {'stretch': 1.33, 'bounce': 0 if move.get('shaped') else 2}):
                    # Render the sequences the move declares safe: itself again and/or its mirror.
                    follow = move['follow']
                    parts = [place(name, 0, mirror, **scale)]
                    if follow in ('same', 'both'):
                        parts.append(place(name, len(parts) * move['beats'], mirror, **scale))
                    if follow in ('mirror', 'both'):
                        parts.append(place(name, len(parts) * move['beats'], not mirror, **scale))
                    notes = [n for p in parts for n in p[0]]
                    walls = [w for p in parts for w in p[1]]
                    rendered, rwalls, _ = to_seconds(notes, walls, [], bpm, 0)
                    label = f'{name}{" mirrored" if mirror else ""}{" enlarged" if scale else ""} @ {bpm}'
                    problems = (check_sequence(rendered, rwalls, bpm, label) + rail_speed_problems(rendered, label)
                                + close_hand_problems(rendered, rwalls, label))
                    if move['feel'] == 'triplet' and bpm == 96:
                        problems = []  # triplet moves are meant for the 130 BPM triplet song
                    if scale:
                        enlarged.extend(problems)
                        continue
                    for problem in problems:
                        print('  ' + problem)
                    failures += len(problems)
    print(f'{len(MOVES)} moves checked at 96 and 130.128 BPM: '
          f'{"OK" if not failures else str(failures) + " problem(s)"}')
    unsafe = sorted({problem.split(':')[0].split(' ')[0] for problem in enlarged})
    print(f'With stretch 1.33 and bounce 2: {len(MOVES) - len(unsafe)} moves clear'
          + (f'; review before enlarging {", ".join(unsafe)}' if unsafe else ''))
    return failures


def markdown():
    """The library as a Markdown reference; docs/moves.md is this output."""
    def kinds(move):
        found = ['figure'] if move.get('figure') else []
        events = move['events']
        if any(e[0] == 'note' and len(e) > 5 and e[5] for e in events):
            found.append('rails')
        if any(e[0] == 'note' and e[2] == 'B' for e in events):
            found.append('yellow')
        if any(e[0] == 'wall' for e in events):
            found.append('walls')
        if any(e[0] == 'crouch' for e in events):
            found.append('duck')
        if move.get('peak'):
            found.append('peak answer')
        return ', '.join(found)

    lines = ['# Move library', '',
             '<!-- Generated by `python -m mastersynth moves --markdown`; a test fails when it is out of date. -->', '',
             f'{len(MOVES)} moves, {sum(1 for m in MOVES.values() if m.get("figure"))} of them figures. '
             'Beats is the length of one pass; feel is the subdivision the move suits (`any` fits both); energy runs '
             'from 1 (calm) to 3 (loud). `follow` says how a repeat continues: `same` repeats as written, `mirror` '
             'swaps sides on each pass and `both` works either way. A variant shares its family\'s gesture, and '
             '`build --fit BAR` lists the larger moves that fit a slot.', '',
             '| Move | Beats | Feel | Energy | Follow | Has | Family | What it does |',
             '|---|---:|---|---:|---|---|---|---|']
    for name, move in MOVES.items():
        technique = ' '.join(move['technique'].split()).replace('|', '\\|')
        lines.append(f"| `{name}` | {move['beats']:g} | {move['feel']} | {move['energy']} | {move['follow']} | "
                     f"{kinds(move)} | {MOVE_FAMILIES.get(name, '')} | {technique} |")
    return '\n'.join(lines) + '\n'


def main():
    import argparse
    parser = argparse.ArgumentParser(description='Self-check every move at 96 and 130.128 BPM: rail speed, '
                                                 'close hands and joins between repeats.')
    parser.add_argument('--markdown', action='store_true', help='Print the library as Markdown instead.')
    if parser.parse_args().markdown:
        print(markdown(), end='')
        return 0
    return 1 if self_check() else 0


if __name__ == '__main__':
    raise SystemExit(main())
