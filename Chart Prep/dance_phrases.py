"""Second-pass choreography. Pairs are L x/y followed by R x/y.

The order of the two x coordinates can reverse. Their y separation carries the
hands past one another. Each section chooses its own movement and lead order.
"""

MOVES = {
    'switchback': '''
        0 P -.59 -.13 -.12 .17
        1/2 L -.43 -.28
        1 R -.17 .32
        3/2 P .26 -.24 .05 .35
        2 P .30 -.08 .49 .25
        5/2 R .62 .06
        11/4 L .11 .01
        3 R .40 -.17
    ''',
    'hip turn': '''
        0 P -.59 -.19 -.13 -.06
        1/2 L -.46 -.37
        3/4 R -.28 .25
        1 P -.14 -.35 -.22 .37
        3/2 P .24 -.28 -.09 .40
        2 L .40 -.19
        5/2 P .23 .07 .61 .09
        3 R .37 -.15
        7/2 L -.24 -.31
    ''',
    'over under': '''
        0 P -.46 .17 .44 -.20
        1/2 L -.17 .35
        1 P .17 .40 -.14 -.36
        3/2 P .47 .26 -.43 -.21
        2 R -.43 .04
        5/2 P .24 -.28 -.19 .32
        3 L -.13 -.30
        7/2 P -.34 -.06 .36 .15
    ''',
    'shuffle': '''
        0 L -.36 -.08
        1/4 R .31 -.16
        1/2 L -.13 .27
        3/4 R .03 -.21
        1 P .21 .31 -.13 -.27
        3/2 L .42 .17
        7/4 R -.30 -.12
        2 P .39 -.11 -.43 .04
        5/2 P .16 -.29 -.18 .30
        3 P -.18 -.27 .16 .30
        7/2 R .30 .10
    ''',
    'tidal braid': '''
        0 P -.53 .28 .41 -.23 3/2 .41 .31 -.42 -.23 .06
        2 P .47 .13 -.47 -.10
        5/2 R -.21 -.24
        11/4 L .16 .32
        3 P -.07 .29 .13 -.28
        7/2 L -.26 .18
    ''',
    'water curl': '''
        0 P -.59 .22 -.16 -.26 3/2 .23 .32 -.10 -.31 .065
        2 P .42 .19 .16 -.26
        5/2 R .49 -.19
        3 P -.04 -.18 .52 .10
    ''',
    'fold and rise': '''
        0 P -.48 -.28 .48 -.25
        1/2 L -.23 -.32
        1 R .05 .26
        3/2 P .22 -.25 -.19 .39
        2 P .30 -.20 -.32 .43
        5/2 R -.21 .49
        3 L -.18 .13
        7/2 P -.35 .25 .34 .36
    ''',
    'vocal ribbon': '''
        0 R .47 -.23 3/2 -.34 -.26 .075
        1/2 L -.10 .27
        1 L .22 .35
        3/2 L .39 .29
        2 P .35 .24 -.43 -.13
        5/2 P .17 .30 -.17 -.28
        3 P -.11 .29 .17 -.20
        13/4 L -.24 .17
    ''',
    'soft spiral': '''
        0 P -.34 -.20 .36 .27 2 .37 -.21 -.36 .33 .10
        5/2 P .35 -.12 -.33 .18
        3 L .09 -.25
        7/2 P -.20 -.23 .14 .24
    ''',
    'split swell': '''
        0 P -.47 .07 .45 -.23
        1/2 L -.18 .27
        1 P .15 .34 -.13 -.34 1 .48 .35 -.46 -.17 .09
        5/2 R -.31 -.31
        3 P .08 .31 -.06 -.35
        7/2 L -.21 .25
    ''',
    'kick sweep': '''
        0 P -.51 .12 -.11 -.25
        1/2 R -.27 -.31
        1 L -.16 .34
        3/2 P .19 .37 -.13 -.25
        2 P .45 .23 .13 -.15
        5/2 R .38 -.12
        3 P -.07 -.30 .59 .06
        7/2 R .38 .12
    ''',
    'counterpulse': '''
        0 P -.38 -.19 .44 .12
        1/2 R .16 .30
        1 P .18 -.30 -.15 .36
        3/2 L .38 -.20
        2 P .42 -.06 -.46 .00
        5/2 P .24 .29 -.26 -.24
        3 L -.08 .33
        7/2 R .25 -.19
    ''',
    'drum roll': '''
        0 P -.42 -.28 .43 -.25
        1/3 R .25 -.10
        2/3 L -.23 .14
        1 P -.07 .31 .05 -.30
        4/3 R -.14 -.35
        5/3 L .20 .33
        2 P .41 .20 -.42 -.23
        7/3 R -.32 -.05
        8/3 L .27 .12
        3 P .13 .30 -.12 -.26
        10/3 R .06 -.22
    ''',
    'stomp turn': '''
        0 P -.48 -.29 .43 -.29
        2/3 R .21 -.33
        1 P -.17 .22 -.02 -.33
        5/3 P .21 .27 -.36 -.26
        2 R -.48 -.19
        7/3 L .39 .07
        8/3 R -.29 .15
        3 P .21 -.25 -.14 .28
        7/2 R .10 .16
    ''',
    'street step': '''
        0 P -.40 -.26 .43 -.25
        1/2 L -.14 .07
        3/4 R .10 -.26
        1 P .11 .27 -.10 -.32
        3/2 L .36 .18
        2 P .39 -.16 -.43 .13
        5/2 R -.17 .34
        3 P -.16 -.27 .15 .26
        7/2 L -.33 -.15
    ''',
    'pendulum': '''
        0 P -.52 -.22 -.06 .04
        1 L -.22 -.26 1 .27 -.20 .06
        3/2 R -.21 .24
        2 R -.15 .35
        5/2 L .31 -.08
        3 P .19 -.02 .49 .17
    ''',
    'handoff': '''
        0 L -.36 -.15 3/2 .39 .28 .12
        1/2 R .30 -.28
        1 R .08 -.33
        3/2 R -.29 -.21
        2 P .46 .16 -.43 -.04
        11/4 L .15 .30
        7/2 P -.27 .13 .26 -.22
    ''',
    'double lift': '''
        0 P -.42 -.15 .42 -.22
        1/2 R .17 -.32
        1 P .16 .40 -.15 -.26
        3/2 P .42 .46 -.39 -.12
        2 L .37 .18
        5/2 R -.12 .30
        3 P -.15 -.27 .18 .35
        7/2 P -.36 -.09 .35 .23
    ''',
    'chopped turn': '''
        0 R .43 -.17
        3/10 L -.37 -.14
        3/4 R .12 -.30
        5/4 L .12 .28
        7/4 P .33 .20 -.29 -.22
        9/4 R -.45 -.07
        11/4 L .17 .33
        13/4 R -.13 -.22
        7/2 L -.16 .29
    ''',
    'brass switch': '''
        0 P -.46 -.24 .39 .23
        1/2 R .19 .34
        1 P .15 -.32 -.15 .39
        3/2 L .43 -.15
        7/4 R -.42 .26
        2 P .44 .06 -.43 -.05
        5/2 L .20 .31
        3 P -.17 .34 .15 -.29
        7/2 R .32 -.14
    ''',
    'syncopated cut': '''
        0 P -.44 -.28 .43 .25
        3/4 L -.08 -.30
        5/4 L .20 -.24
        3/2 R -.36 .23
        2 P .43 -.15 -.45 .06
        5/2 P .19 .21 -.20 -.24
        3 P -.13 .34 .16 -.31
        7/2 R .28 -.14
    ''',
    'curl and hit': '''
        0 P -.47 .28 .47 -.21 5/4 .35 .32 -.33 -.23 .08
        7/4 L .46 .22
        2 R -.47 -.23
        9/4 L .25 .34
        11/4 R -.17 -.27
        3 P -.12 .31 .06 -.28
        7/2 L -.29 .10
    ''',
    'turn and catch': '''
        0 P -.43 -.20 .41 .20
        1/2 P -.17 -.33 .14 .32
        1 P .17 -.36 -.16 .36
        3/2 R -.38 .22
        7/4 L .39 -.20
        9/4 P .24 -.12 -.21 .22
        3 B .01 .24
        7/2 P -.35 -.12 .39 -.10
    ''',
}

# Each row is the original section index and its successive four-beat moves.
# A tilde mirrors the next move and trades the lead hand.
REVISED_SECTIONS = {
    'zOVkU-P3SyA': {
        1: 'street_step -street_step shuffle -counterpulse',
        2: 'vocal_ribbon -switchback',
        3: 'switchback -hip_turn over_under -switchback hip_turn -over_under turn_and_catch -hip_turn',
        5: '-street_step switchback -shuffle counterpulse',
        6: 'shuffle -vocal_ribbon chopped_turn -shuffle',
        7: 'handoff -fold_and_rise switchback -shuffle',
        8: '-switchback hip_turn -over_under switchback -hip_turn double_lift -turn_and_catch fold_and_rise',
    },
    'vLim2Uxn5DM': {
        1: 'kick_sweep -hip_turn switchback -counterpulse',
        2: 'vocal_ribbon -handoff shuffle -pendulum',
        3: 'fold_and_rise',
        4: 'hip_turn -hip_turn counterpulse -kick_sweep switchback -over_under hip_turn -turn_and_catch',
        5: '-hip_turn kick_sweep -counterpulse hip_turn -switchback fold_and_rise -brass_switch',
        7: '-kick_sweep hip_turn -shuffle kick_sweep',
        8: 'soft_spiral -vocal_ribbon pendulum -soft_spiral',
        9: '-fold_and_rise',
        10: '-hip_turn hip_turn -counterpulse kick_sweep -switchback over_under -hip_turn turn_and_catch',
        11: 'switchback -tidal_braid hip_turn -kick_sweep',
        12: '-vocal_ribbon pendulum shuffle -counterpulse',
        13: 'double_lift',
        14: 'hip_turn -over_under double_lift -kick_sweep -hip_turn turn_and_catch -fold_and_rise hip_turn',
    },
    'tK1k3IYmlUE': {
        1: 'pendulum -handoff soft_spiral -pendulum',
        2: 'vocal_ribbon -split_swell soft_spiral',
        3: 'soft_spiral -tidal_braid split_swell -pendulum soft_spiral -vocal_ribbon',
        4: 'handoff -vocal_ribbon soft_spiral -split_swell',
        6: '-vocal_ribbon split_swell -soft_spiral',
        7: '-soft_spiral tidal_braid -split_swell pendulum -soft_spiral vocal_ribbon',
        9: 'pendulum -split_swell double_lift -soft_spiral',
        10: 'soft_spiral -tidal_braid -split_swell double_lift -soft_spiral tidal_braid',
        11: '-split_swell soft_spiral -double_lift pendulum',
        12: 'pendulum -soft_spiral -pendulum handoff',
    },
    'q604eed4ad0': {
        1: 'stomp_turn -drum_roll stomp_turn -stomp_turn',
        2: 'drum_roll -stomp_turn -shuffle stomp_turn',
        3: 'stomp_turn -drum_roll',
        4: 'drum_roll -stomp_turn -drum_roll stomp_turn -stomp_turn over_under drum_roll -turn_and_catch',
        5: '-handoff drum_roll stomp_turn -shuffle',
        7: '-drum_roll stomp_turn drum_roll -stomp_turn stomp_turn -over_under -drum_roll turn_and_catch',
        8: 'stomp_turn -drum_roll shuffle -stomp_turn',
        9: '-stomp_turn drum_roll fold_and_rise -drum_roll',
        10: 'drum_roll -stomp_turn over_under -drum_roll stomp_turn -double_lift drum_roll -turn_and_catch',
        11: '-handoff -drum_roll stomp_turn shuffle',
        12: 'stomp_turn -pendulum -stomp_turn handoff',
    },
    'mHodVJy4eXQ': {
        1: 'shuffle -curl_and_hit vocal_ribbon -counterpulse',
        2: '-chopped_turn split_swell -shuffle pendulum',
        3: 'vocal_ribbon -fold_and_rise double_lift -handoff',
        4: 'curl_and_hit -syncopated_cut water_curl -curl_and_hit counterpulse -double_lift',
        5: '-curl_and_hit syncopated_cut -water_curl double_lift',
        6: 'counterpulse -shuffle water_curl -syncopated_cut',
        8: '-curl_and_hit syncopated_cut -water_curl curl_and_hit -counterpulse double_lift',
        9: '-pendulum vocal_ribbon -soft_spiral handoff',
        10: 'water_curl -syncopated_cut curl_and_hit -double_lift -curl_and_hit turn_and_catch',
    },
    '6xoB4ZiKKn0': {
        1: 'pendulum -street_step -pendulum handoff',
        2: 'pendulum -vocal_ribbon street_step -pendulum handoff -counterpulse',
        3: '-street_step shuffle -handoff pendulum',
        4: 'pendulum -street_step -tidal_braid counterpulse',
        6: '-pendulum street_step -vocal_ribbon handoff',
        7: '-pendulum vocal_ribbon -street_step pendulum -handoff counterpulse',
        9: 'street_step -pendulum vocal_ribbon -counterpulse',
        10: 'pendulum -street_step handoff -tidal_braid',
        11: '-pendulum street_step tidal_braid -counterpulse',
        13: 'street_step -handoff pendulum -vocal_ribbon',
        14: 'pendulum -vocal_ribbon street_step -pendulum -handoff counterpulse',
        16: '-street_step vocal_ribbon -pendulum handoff',
        17: 'handoff -shuffle street_step -vocal_ribbon',
        18: 'soft_spiral -tidal_braid pendulum -handoff',
    },
    'vHbnvS3Dxk8': {
        1: 'kick_sweep -counterpulse hip_turn -shuffle',
        2: '-kick_sweep counterpulse -hip_turn shuffle',
        3: 'counterpulse -kick_sweep brass_switch -over_under',
        4: 'pendulum -soft_spiral vocal_ribbon -fold_and_rise',
        5: 'kick_sweep -kick_sweep counterpulse -switchback hip_turn -brass_switch turn_and_catch -kick_sweep',
        7: 'soft_spiral -pendulum -handoff vocal_ribbon',
        8: 'handoff -kick_sweep fold_and_rise -brass_switch',
        9: '-fold_and_rise counterpulse drum_roll -double_lift',
        10: 'kick_sweep -over_under counterpulse -hip_turn brass_switch -counterpulse turn_and_catch -kick_sweep',
        11: '-counterpulse kick_sweep syncopated_cut -brass_switch',
        12: 'soft_spiral -pendulum vocal_ribbon -double_lift',
        13: '-kick_sweep kick_sweep -counterpulse switchback -hip_turn brass_switch -turn_and_catch kick_sweep',
        14: 'brass_switch -counterpulse kick_sweep -over_under',
        15: 'pendulum -kick_sweep counterpulse -soft_spiral',
    },
    'HBr8N-MyU_w': {
        0: 'brass_switch -pendulum street_step -kick_sweep',
        1: '-handoff street_step -chopped_turn brass_switch',
        2: 'vocal_ribbon -chopped_turn',
        3: 'chopped_turn -shuffle chopped_turn -chopped_turn brass_switch -shuffle -chopped_turn shuffle',
        4: 'brass_switch -hip_turn -brass_switch kick_sweep',
        5: 'pendulum -vocal_ribbon street_step -soft_spiral',
        6: '-chopped_turn',
        7: '-chopped_turn shuffle -chopped_turn chopped_turn -brass_switch shuffle chopped_turn -shuffle',
        8: '-brass_switch hip_turn brass_switch -kick_sweep',
        9: 'double_lift -brass_switch',
    },
    'zrFI2gJSuwA': {
        1: 'street_step -kick_sweep fold_and_rise -street_step',
        2: 'fold_and_rise -vocal_ribbon -fold_and_rise double_lift fold_and_rise -turn_and_catch',
        3: '-kick_sweep shuffle street_step -brass_switch',
        4: '-fold_and_rise vocal_ribbon fold_and_rise -double_lift -fold_and_rise turn_and_catch',
        5: 'pendulum -handoff soft_spiral -street_step',
        6: 'street_step -shuffle -kick_sweep brass_switch',
        7: 'fold_and_rise -split_swell -fold_and_rise double_lift fold_and_rise -turn_and_catch',
        8: '-pendulum soft_spiral -handoff street_step',
        9: '-fold_and_rise tidal_braid fold_and_rise -vocal_ribbon',
        10: 'fold_and_rise -double_lift -fold_and_rise turn_and_catch',
    },
    'pPw_izFr5PA': {
        1: 'street_step -stomp_turn street_step -counterpulse',
        2: 'shuffle -chopped_turn syncopated_cut -shuffle',
        3: '-street_step shuffle -stomp_turn -shuffle',
        4: 'stomp_turn -street_step counterpulse -stomp_turn',
        5: '-handoff street_step vocal_ribbon -stomp_turn',
        6: '-street_step stomp_turn -street_step counterpulse',
        7: '-shuffle street_step -chopped_turn stomp_turn',
        9: 'shuffle -street_step -syncopated_cut stomp_turn',
        10: 'stomp_turn -street_step turn_and_catch -counterpulse',
    },
    'DkWqeSZYl1c': {
        1: 'handoff -vocal_ribbon soft_spiral -pendulum',
        2: 'vocal_ribbon -split_swell -handoff tidal_braid',
        4: 'syncopated_cut -curl_and_hit counterpulse -syncopated_cut curl_and_hit -over_under',
        6: 'pendulum -handoff soft_spiral -street_step',
        7: '-vocal_ribbon handoff -soft_spiral split_swell',
        8: '-vocal_ribbon split_swell handoff -tidal_braid',
        10: '-syncopated_cut curl_and_hit -counterpulse syncopated_cut -curl_and_hit double_lift',
        11: '-soft_spiral pendulum -vocal_ribbon handoff',
    },
    '6IePXKswTmU': {
        1: 'kick_sweep -pendulum street_step -water_curl',
        2: 'vocal_ribbon -soft_spiral handoff -split_swell',
        3: '-tidal_braid fold_and_rise',
        4: 'water_curl -tidal_braid -water_curl tidal_braid water_curl -counterpulse',
        5: 'tidal_braid -water_curl kick_sweep -tidal_braid',
        6: 'soft_spiral -pendulum vocal_ribbon -handoff',
        7: '-kick_sweep pendulum -street_step soft_spiral',
        8: '-vocal_ribbon soft_spiral -handoff split_swell',
        9: '-water_curl tidal_braid water_curl -tidal_braid -water_curl counterpulse',
        10: '-tidal_braid water_curl -kick_sweep tidal_braid',
        11: 'water_curl -tidal_braid double_lift -water_curl',
    },
}


PHRASES = {name.replace(' ', '_'): rows for name, rows in MOVES.items()}

# Leave the weaker hit out where the previous reach would cut off the next move.
RELEASES = {
    'zOVkU-P3SyA': [(129.570, 'left')],
    'q604eed4ad0': [(51.426, 'left'), (134.835, 'right'), (136.430, 'left'), (136.430, 'right')],
    'mHodVJy4eXQ': [(21.937, 'left'), (22.325, 'right'), (36.450, 'right'),
                     (58.914, 'left'), (58.914, 'right'), (88.780, 'right')],
    '6xoB4ZiKKn0': [(55.790, 'left'), (73.528, 'left'), (73.528, 'right'),
                     (124.803, 'left'), (189.321, 'right'), (204.134, 'left')],
    'vHbnvS3Dxk8': [(143.678, 'left'), (193.900, 'right'), (213.620, 'left')],
    'tK1k3IYmlUE': [(63.375, 'left'), (88.497, 'left'), (184.565, 'left'), (184.565, 'right'),
                     (198.615, 'left'), (221.352, 'left')],
    'HBr8N-MyU_w': [(18.580, 'right'), (61.115, 'left'), (112.340, 'right'),
                     (119.650, 'right'), (122.260, 'left')],
    'vLim2Uxn5DM': [(36.055, 'right'), (53.795, 'right'), (104.390, 'left'), (104.630, 'right'),
                     (122.246, 'right'), (122.365, 'left'), (157.965, 'right')],
    'zrFI2gJSuwA': [(76.515, 'left'), (92.305, 'left'), (115.701, 'right'), (130.585, 'right'),
                     (143.495, 'right'), (157.205, 'right'), (183.637, 'right')],
    'DkWqeSZYl1c': [(60.240, 'left'), (62.904, 'right'), (96.109, 'left'),
                     (135.789, 'left'), (192.109, 'left'), (192.109, 'right')],
    '6IePXKswTmU': [(54.945, 'right'), (92.615, 'right'), (93.352, 'left')],
}

SIDE_WALLS = {
    'zOVkU-P3SyA': [(43.940, 'right'), (113.760, 'left')],
    'vLim2Uxn5DM': [(38.470, 'right'), (107.040, 'left'), (160.375, 'right')],
    'vHbnvS3Dxk8': [(70.705, 'right'), (166.705, 'right'), (235.275, 'left')],
}


def revise(score, video_id):
    phrases = {**score['phrases'], **PHRASES}
    sections = list(score['sections'])
    for index, sequence in REVISED_SECTIONS[video_id].items():
        start, label, _, _, width, height, layer, brief = sections[index]
        sequence = ' '.join('~' + name[1:] if name.startswith('-') else name for name in sequence.split())
        movement = ', '.join(name.lstrip('~').replace('_', ' ') for name in sequence.split()[:3])
        sections[index] = (start, label, 4, sequence, min(width, 1.05), height, layer,
                           f'{brief} Movement begins with {movement}.')
    return {**score, 'phrases': phrases, 'sections': sections,
            'omissions': RELEASES.get(video_id, []), 'walls': SIDE_WALLS.get(video_id, [])}


COMPARISON = {
    'anchor': .46875, 'finish': 280.3125, 'checks': [(25, 'bass', 2), (125, 'bass', 2), (249, 'bass', 2)],
    'replay': [57.96875, 77.96875], 'headset': [237.96875, 257.96875],
    'lights': [20.46875, 60.46875, 120.46875, 160.46875, 200.46875, 240.46875],
    'effects': [60.46875, 160.46875, 240.46875],
    'walls': [(60.80, 'right'), (120.80, 'left'), (240.80, 'right')],
    'marks': [(57.96875, 'Lead in to first hook'), (237.96875, 'Lead in to final hook')],
    'phrases': PHRASES,
    'sections': [
        (2.96875, 'Synth intro', 4, 'soft_spiral ~pendulum tidal_braid ~soft_spiral',
         .82, -.015, 'mid', 'Long curves lead across the chest and reverse on the synth response.'),
        (20.46875, 'Drums enter', 4, 'kick_sweep ~street_step hip_turn ~counterpulse',
         .93, -.045, 'bass', 'Downbeat opens the hips and the backbeat pushes both hands past center.'),
        (40.46875, 'First vocal', 4, '~handoff pendulum vocal_ribbon ~street_step',
         .93, 0, 'voice', 'Trade which hand draws the sustained vocal over the kick.'),
        (57.96875, 'First lift', 4, 'fold_and_rise',
         .91, .015, 'voice', 'A tucked low stance opens up through the pickup.'),
        (60.46875, 'Hook: cross and turn', 4, 'hip_turn ~over_under ~hip_turn kick_sweep switchback ~tidal_braid turn_and_catch ~double_lift',
         1, .015, 'bass', 'Swing left, cross low under the other hand, then reverse with the other lead.'),
        (80.46875, 'Synth riff', 4, 'curl_and_hit ~tidal_braid counterpulse ~syncopated_cut',
         .98, -.02, 'mid', 'Chopped synth hits snap against rails that carry the arms to opposite sides.'),
        (100.46875, 'Second vocal', 4, 'vocal_ribbon ~shuffle ~handoff pendulum',
         .90, .015, 'voice', 'The vocal lead swaps, with small quick answers above the downbeat.'),
        (120.46875, 'Hook returns: opposite lead', 4, '~hip_turn over_under hip_turn ~kick_sweep ~switchback tidal_braid ~turn_and_catch double_lift',
         1.02, .02, 'bass', 'The shoulder turn starts in the other direction and opens higher on the answer.'),
        (140.46875, 'Hook lifts', 4, 'double_lift ~water_curl brass_switch ~over_under',
         .98, .04, 'bass', 'Climb through the second answer and swap height as the synth falls.'),
        (160.46875, 'Instrumental release', 4, 'soft_spiral ~vocal_ribbon pendulum ~tidal_braid',
         .84, -.045, 'mid', 'Release the fast accents while rails still take both hands through center.'),
        (180.46875, 'Instrumental answer', 4, '~soft_spiral handoff ~pendulum water_curl',
         .88, -.01, 'mid', 'The other hand leads the sustained turn and pulls into the brighter answer.'),
        (200.46875, 'Lead riff', 4, 'curl_and_hit ~syncopated_cut ~double_lift counterpulse',
         1, .015, 'mid', 'Quick registers trade above and below each other on the riff.'),
        (220.46875, 'Vocal returns', 4, '~vocal_ribbon pendulum ~handoff fold_and_rise',
         .94, .005, 'voice', 'The right side leads the opening and the pair rises on the pickup.'),
        (237.96875, 'Final lift', 4, '~fold_and_rise',
         .99, .015, 'voice', 'A mirrored crouch-like dip drives the shoulders into the last hook.'),
        (240.46875, 'Final hook: wide cross', 4, 'hip_turn ~over_under ~hip_turn double_lift over_under ~tidal_braid turn_and_catch ~kick_sweep',
         1.05, .025, 'bass', 'The original side turn now gets a full reversal, a high answer, and a catch.'),
        (260.46875, 'Last hook variation', 4, '~kick_sweep brass_switch ~hip_turn tidal_braid',
         .98, .012, 'bass', 'Rebound from the other lead into a wider crossed finish.'),
        (275.46875, 'Closing figure', 4, 'split_swell ~soft_spiral',
         .83, 0, 'mid', 'Let the final sweep open down into the last joint hit.'),
    ],
    'accents': [(280.3125, '0 B 0 .12')],
}
