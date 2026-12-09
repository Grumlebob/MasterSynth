"""Batch scores. Coordinates are left/right pairs in the game's playfield.

Each section specifies its audio start, bookmark, beats per phrase, phrase order,
width, height, optional onset layer, and movement brief. A tilde mirrors a phrase.
Gesture rows give a beat offset, L/R/P, and x/y for each hand. A rail adds its
length in beats, x/y for each tail, and an optional vertical arc in game units.
"""

SCORES = {
    'zOVkU-P3SyA': {
        'anchor': 17.479, 'finish': 129.840, 'checks': [(22, 'bass', 2), (63, 'bass', 2), (118, 'bass', 2)],
        'replay': [39.30, 59.00], 'headset': [113.47, 122.20],
        'lights': [17.475, 43.650, 69.840, 113.470], 'effects': [113.470],
        'walls': [(45.015, 'left'), (114.835, 'right')],
        'marks': [(104.625, 'Audition cue: vocal pickup')],
        'sections': [
            (1.66, 'Vocal sample', 8, 'sample ~sample', .73, -.05, 'voice', 'Half-time vocal fragments lead left, with small shoulder rolls.'),
            (17.475, 'Bass and drums', 8, 'bounce ~bounce answer bounce', 1, 0, 'bass', 'Bass starts the right-led bounce; the left punctuates clause ends.'),
            (39.295, 'Hook approach', 8, 'answer', .96, .05, 'voice', 'Right pickup climbs to shoulder height before the pair lands.'),
            (43.650, 'First hook', 8, 'hook ~hook lift ~hook', 1, 0, 'bass', 'Both hands land left, rise through a high-low split and answer right.'),
            (61.110, 'Light reset', 8, 'sample ~answer', .72, -.07, 'voice', 'One hand sits out while alternating vocal lines bring the arms down.'),
            (69.840, 'Groove returns', 8, '~bounce bounce answer ~bounce', .93, -.03, 'bass', 'Low left lead reestablishes the bass bounce.'),
            (87.290, 'Vocal handoff', 8, '~answer bounce answer ~answer', .83, .06, 'voice', 'Left leads the handoff; short offbeat right taps answer.'),
            (104.750, 'Pre-hook', 8, 'sample lift', .84, .04, 'voice', 'A restrained left roll gives way to a paired lift.'),
            (113.470, 'Final hook', 8, '~hook hook ~lift lift', 1.07, .035, 'bass', 'Mirrored side bounce resolves outward on the last answer.'),
        ],
        'phrases': {
            'sample': '''
                0 L -.34 -.19 3/4 -.19 -.04 .07
                3/2 R .31 -.09
                3 L -.26 .18
                4 R .36 .15 1 .22 -.12 .11
                6 L -.39 -.17
                7 R .28 -.20
            ''',
            'bounce': '''
                0 R .36 -.19
                1 L -.39 -.10
                3/2 R .40 .01
                2 P -.30 .18 .27 .15
                3 L -.42 -.12
                7/2 R .31 -.17
                4 P -.36 -.11 .18 -.24
                5 R .42 -.04
                11/2 L -.30 .15
                6 R .27 .24
                7 L -.38 .19 1/2 -.25 .03 .06
            ''',
            'answer': '''
                0 P -.25 -.02 .42 -.18
                1 R .48 .04
                7/4 L -.24 .16
                5/2 R .31 .22
                3 L -.41 -.05
                4 R .27 -.22 3/4 .43 -.10 .08
                9/2 L -.49 -.19
                11/2 L -.29 .01
                6 R .22 .28
                27/4 L -.35 .28
                15/2 R .22 .16
            ''',
            'hook': '''
                0 P -.58 -.02 -.16 -.30
                1 P -.36 .30 .06 -.17
                2 P .16 .08 .62 .24
                3 R .47 -.08
                7/2 L -.03 .32
                4 P .21 -.20 .58 .02
                5 P -.14 -.24 .29 .28
                6 P -.63 .10 -.12 .25
                7 L -.48 -.13 1/2 -.30 .16 .02
                15/2 R .28 .12
            ''',
            'lift': '''
                0 P -.56 -.18 -.15 .08
                1 P -.28 -.29 .24 .14
                2 P .08 .08 .54 .18 1 .23 .21 .62 .38 .12
                7/2 L .02 .23
                4 P -.14 .28 .46 .00
                5 P -.45 .05 .02 -.27
                6 P -.63 -.02 -.18 .30
                7 R .26 .10
                15/2 L -.40 .12
            ''',
        },
        'accents': [(129.840, '0 P -.52 .23 .52 .27')],
    },
    'vLim2Uxn5DM': {
        'anchor': 7.726, 'finish': 175.345, 'checks': [(17, 'bass', 2), (51, 'bass', 2), (163, 'bass', 2)],
        'replay': [34.39, 53.42], 'headset': [104.87, 112.49],
        'lights': [7.723, 38.200, 76.291, 106.770, 160.109], 'effects': [38.200, 160.109],
        'walls': [(39.505, 'right'), (108.075, 'left'), (161.410, 'right')],
        'marks': [(38.200, 'First kick pickup'), (106.770, 'Return kick pickup')],
        'sections': [
            (1.05, 'Compact opening', 8, 'rest ~roll', .68, -.045, 'voice', 'Vocal syncopation tips the shoulders left and right while the feet settle.'),
            (7.723, 'Rolling full beat', 8, 'roll ~roll answer roll', .94, 0, 'bass', 'Right starts a down-low roll and left answers before center.'),
            (23.438, 'Vocal call and response', 8, 'answer ~answer roll ~rest', .83, .045, 'voice', 'Left vocal call opens to narrow right answers; keep the hips loose.'),
            (36.296, 'Rise into first drop', 4, 'rise', 1, 0, None, 'Two rising rails show where the right-side landing will be.'),
            (38.200, 'First drop', 8, 'step ~step hook ~step', 1, 0, None, 'Both land right, split high-low, and pass left on the kick answer.'),
            (53.915, 'Drop reprise', 8, '~step hook step ~hook', 1, .05, 'bass', 'The same hip turn leads left with a lift on the delayed answer.'),
            (69.393, 'First release', 8, 'rest ~rest', .78, -.03, 'voice', 'A loose falling rail releases the right shoulder and frees the left.'),
            (76.291, 'Drums return', 8, '~roll answer roll ~answer', .92, -.035, 'bass', 'The left-led roll returns with a compact offbeat response.'),
            (92.487, 'Vocal reset', 8, 'rest ~answer ~rest', .74, .03, 'voice', 'Longer left-hand space lets the right trace the vocal.'),
            (104.868, 'Rise into second drop', 4, '~rise', .97, .035, None, 'Mirrored rise points down and across toward the left kick.'),
            (106.770, 'Second drop', 8, '~step step ~hook step', 1.02, .04, None, 'The same turn starts left with a higher split.'),
            (122.487, 'Drop develops', 8, 'hook ~step ~hook roll', .98, -.015, 'bass', 'Rail answers and lower poses turn the drop into a groove.'),
            (145.344, 'Audition cue: late vocal response', 8, '~answer rest answer', .84, 0, 'voice', 'Hand-to-hand call tightens toward the last buildup.'),
            (158.201, 'Final buildup', 4, 'rise', .90, .02, None, 'A plain paired lift holds one direction before the widest swing.'),
            (160.105, 'Final drop', 8, 'step ~hook ~step hook', 1.08, .045, None, 'The rightward arrival expands through a long outward finish.'),
        ],
        'phrases': {
            'rest': '''
                0 L -.43 -.16 5/4 -.18 .02 .09
                2 R .35 .02
                3 R .45 -.14
                4 P -.21 .08 .32 -.22
                5 L -.42 .02 3/2 -.26 -.20 .12
                7 R .30 -.02
            ''',
            'roll': '''
                0 R .48 -.24
                3/4 L -.38 -.14
                3/2 R .43 -.01
                2 P -.44 .02 .27 .21
                3 L -.50 -.19
                7/2 R .13 -.11
                4 P -.38 -.22 .22 -.27
                5 R .44 -.14 3/4 .54 .05 .04
                11/2 L -.25 .21
                13/2 R .46 .32
                7 L -.43 .04
            ''',
            'answer': '''
                0 L -.42 -.07
                3/4 R .29 -.17
                3/2 L -.29 .21
                2 L -.47 .07
                11/4 R .49 -.02
                7/2 L -.28 -.13
                4 P -.32 -.20 .34 -.03
                19/4 R .51 .16
                11/2 R .35 .28
                6 L -.45 .23 3/4 -.19 .10 .10
                7 R .38 -.14
            ''',
            'rise': '''
                0 P -.30 -.26 .30 -.29 2 -.14 .26 .43 .40 .04
                5/2 L .02 .18
                3 R .51 .21
            ''',
            'step': '''
                0 P .20 -.19 .64 .04
                1 P -.16 -.31 .22 .38
                2 P -.63 .13 -.21 .27
                3 P -.51 .30 -.17 -.22
                4 P -.53 .04 -.14 -.26
                5 P -.25 .35 .16 -.28
                6 P .15 .10 .61 .32
                13/2 R .50 .15
                7 L .03 -.12
                29/4 R .49 -.10
            ''',
            'hook': '''
                0 P .16 -.11 .61 .16
                1 P -.19 -.27 .17 .37
                2 P -.64 .12 -.18 .29 1 -.43 .24 -.03 .03 .08
                7/2 L -.28 -.07
                4 P -.43 -.24 .03 -.25
                5 P -.21 .24 .28 -.17
                6 P .09 .08 .57 .10
                7 R .52 .32 1/4 .41 .23 .025
                7 L -.16 .23
            ''',
        },
        'accents': [(175.345, '0 P -.52 .18 .52 .25')],
    },
    'tK1k3IYmlUE': {
        'anchor': .045, 'finish': 228.865, 'checks': [(8, 'bass', 2), (104, 'bass', 2), (222, 'bass', 2)],
        'replay': [32.90, 55.76], 'headset': [145.76, 158.61],
        'lights': [32.90, 38.61, 114.80, 152.90, 199.08], 'effects': [152.90],
        'sections': [
            (1.470, 'Opening drums', 8, 'pulse ~pulse answer pulse', .78, -.055, 'bass', 'Low alternating drums set a gentle left-led sway.'),
            (17.185, 'Audition cue: first vocal lift', 8, 'answer ~pulse answer ~answer', .84, .01, 'voice', 'Left draws out the sung ending and gives the next tap to the right.'),
            (32.90, 'Opening vocal swell', 12, 'answer', .95, .04, 'voice', 'One-hand sustains open the chest before the chorus arc.'),
            (38.61, 'First shared arc', 8, 'arc ~arc petal arc', .97, .03, 'voice', 'Both hands open and lift, then right sustains while left marks the drum taps.'),
            (64.33, 'Texture brightens', 8, '~answer petal ~pulse answer', .89, .04, 'voice', 'Right carries a held answer above the left pulse.'),
            (88.61, 'Reset', 8, 'pulse ~answer ~pulse answer', .81, -.07, 'bass', 'Narrow low steps give the voice more space again.'),
            (109.09, 'Vocal swell returns', 12, '~answer', .92, .025, 'voice', 'Mirrored sustained lead announces the arc return.'),
            (114.80, 'Shared arc returns', 8, '~arc arc ~petal arc', 1, .02, 'voice', 'Same opening arc with the left sustaining above the right-hand drum.'),
            (130.045, 'Bridge', 8, 'still ~still still ~petal', .70, -.10, 'voice', 'Alternating long releases use less range with more room between strikes.'),
            (145.28, 'Bridge rises', 8, '~still petal', .84, .035, 'voice', 'The left lifts first and the final right tail points toward the swell.'),
            (152.898, 'Full return', 8, 'arc petal ~arc arc ~petal', 1.12, .06, 'voice', 'Broad opening arc has more lift and ends on the sustained answer.'),
            (184.805, 'Late arc', 8, 'petal ~arc arc', 1.02, .035, 'voice', 'Long left and right answers bring the biggest swell toward release.'),
            (199.090, 'Closing pulse', 8, '~pulse still pulse ~still', .73, -.05, 'bass', 'Settle the steps and soften the reach while the drums keep moving.'),
            (221.470, 'Outro release', 8, 'still ~still', .68, -.075, 'voice', 'Open slowly through the last sustained paths and final pulse.'),
        ],
        'phrases': {
            'pulse': '''
                0 L -.39 -.22
                1 R .37 -.20
                2 L -.32 -.08
                3 R .48 -.04
                4 P -.42 -.19 .29 -.24
                5 L -.47 .04 3/4 -.28 .13 .07
                6 R .37 .10
                7 R .29 -.19
            ''',
            'answer': '''
                0 L -.39 -.04 3/2 -.22 .25 .09
                1 R .42 -.24
                2 R .31 -.02
                3 L -.37 .14
                4 R .42 .07 3/2 .50 .31 .09
                9/2 L -.34 -.18
                6 L -.53 -.05
                7 R .29 .19
                8 P -.32 .13 .38 .10
                9 L -.56 .24 3/2 -.31 .32 .10
                11 R .41 .31
            ''',
            'arc': '''
                0 P -.27 -.16 .27 -.16 3/2 -.59 .29 .59 .29 .09
                2 L -.49 .30
                5/2 R .56 .18 7/4 .24 -.05 .17
                3 L -.39 .11
                4 L -.52 -.17
                5 P -.54 .06 .18 -.10
                6 P -.38 .39 .38 .15 1 -.24 .17 .55 .28 .10
                15/2 R .38 .08
            ''',
            'petal': '''
                0 P -.36 .03 .44 .07
                1 L -.53 .20 3/2 -.31 .40 .07
                3/2 R .45 -.02
                3 R .28 -.22
                4 P -.25 .18 .32 -.11 3/2 -.54 -.07 .56 .23 .09
                6 R .50 .20
                7 L -.35 -.14
            ''',
            'still': '''
                0 L -.43 -.16 7/4 -.22 .15 .09
                5/2 R .31 -.13
                4 R .44 -.12 3/2 .43 .25 .06
                6 L -.32 .01
                7 L -.45 -.10
            ''',
        },
        'accents': [(228.865, '0 P -.34 .04 .34 .04')],
    },
    'q604eed4ad0': {
        'anchor': 55.286, 'finish': 186.960, 'checks': [(35, 'bass', 3), (80, 'bass', 3), (155, 'bass', 3)],
        'replay': [51.60, 70.06], 'headset': [163.0, 179.0],
        'lights': [3.835, 55.286, 92.176, 136.595, 168.025],
        'effects': [55.286, 136.595],
        'omissions': [(25.955, 'right'), (167.945, 'left')],
        'marks': [(55.445, 'First return: following triplet attack'), (136.595, 'Final return: low percussion answer')],
        'sections': [
            (1.49, 'Compact percussion pickup', 8, 'pose', .68, -.045, 'voice', 'One hand marks the breath while the other settles low for the drum.'),
            (3.835, 'First heavy percussion', 8, 'stomp ~stomp roll stomp', .94, 0, 'bass', 'Low alternating hits put the weight into the drum pattern.'),
            (26.220, 'Vocal verse', 8, '~stomp roll stomp ~voice', .91, -.045, 'bass', 'Left-led stomps and short right answers follow the line endings.'),
            (51.597, 'Audition cue: triplet lead-in', 8, 'roll', .86, 0, 'bass', 'Keep the drum thirds near the shoulders before widening.'),
            (55.286, 'First heavy return', 8, 'drive ~drive roll drive', 1, 0, 'bass', 'Both hands stamp left; a staggered high split carries them right.'),
            (71.415, 'Vocal bridge', 8, 'voice ~voice roll', .82, .02, 'voice', 'Right tracks the vocal and left catches the short answer.'),
            (82.945, 'Break and release', 8, 'pose ~pose', .72, -.05, 'voice', 'Drop both hands and leave room for the returning drum.'),
            (92.176, 'Second heavy return', 8, '~drive drive ~roll drive', .98, -.015, 'bass', 'The same step begins on the right, with a tighter triplet answer.'),
            (107.085, 'Second verse', 8, 'roll ~voice stomp ~roll', .90, .035, 'bass', 'Staggered diagonals and smaller midline movement follow the vocal.'),
            (129.520, 'Audition cue: final buildup', 8, '~roll voice', .92, .05, 'voice', 'Left leads the rolling accents and raises the exit.'),
            (136.595, 'Final heavy return', 8, 'drive ~drive drive roll', 1.10, .02, 'bass', 'Largest stomp travels left with a higher separated right hand.'),
            (151.650, 'Bridge reprise', 8, '~voice roll voice', .86, .015, 'bass', 'Use the opposite leading arm and shorten the vocal responses.'),
            (168.025, 'Repeated vocal ending', 8, 'pose ~pose voice pose', .72, -.02, 'voice', 'Small repeated poses release the shoulders before the final lift.'),
        ],
        'phrases': {
            'stomp': '''
                0 L -.48 -.27
                2/3 R .31 -.16
                1 R .48 -.25
                2 L -.39 -.17
                8/3 R .31 .06
                3 P -.38 .04 .43 -.18
                4 R .47 -.23
                14/3 L -.35 -.13
                5 L -.52 -.22
                6 P -.41 -.10 .41 .12
                7 R .49 .26
            ''',
            'drive': '''
                0 P -.61 -.13 -.17 -.28
                2/3 L -.48 -.20
                1 P -.28 -.29 .12 .35
                5/3 R .39 .09
                2 P .16 .03 .62 -.14
                3 R .48 -.20 2/3 .35 -.02 .04
                10/3 L .02 .27
                4 P .17 -.10 .54 .05
                14/3 R .35 .06
                5 P -.19 .26 .24 -.19
                6 P -.63 -.12 -.17 -.25
                20/3 L -.54 .03
                7 R .14 .27
            ''',
            'roll': '''
                0 R .46 -.24 2/3 .36 .01 .04
                1 L -.45 .05
                5/3 R .30 .13
                2 L -.54 -.15
                8/3 R .46 -.11
                10/3 L -.36 .22
                4 P -.36 -.06 .42 -.25
                14/3 R .47 .13
                5 L -.49 -.20
                17/3 R .30 .22
                6 L -.39 .13 2/3 -.20 .30 .03
                7 P -.29 .33 .38 -.06
            ''',
            'voice': '''
                0 L -.42 -.23
                2/3 R .31 -.08
                4/3 L -.26 .18
                2 R .46 .15 2/3 .27 .29 .07
                10/3 L -.39 .24
                4 P -.39 -.06 .39 -.19
                5 R .49 .03
                17/3 L -.33 -.17
                20/3 R .36 .19
                7 L -.44 .14
            ''',
            'pose': '''
                0 P -.34 -.18 .30 -.19
                4/3 L -.37 .02
                8/3 R .32 .03
                4 P -.36 -.08 .34 -.10
                16/3 L -.35 .07 1 -.26 .27 .05
                7 R .35 .21
            ''',
        },
        'accents': [(186.960, '0 P -.38 .33 .38 .30')],
    },
    'mHodVJy4eXQ': {
        'anchor': 44.412, 'finish': 139.420, 'checks': [(14, 'bass', 2), (55, 'bass', 2), (128, 'bass', 2)],
        'replay': [36.674, 52.15], 'headset': [88.900, 98.60],
        'lights': [9.850, 44.410, 91.070, 123.705], 'effects': [123.705],
        'omissions': [(58.914, 'right'), (78.255, 'right'), (90.834, 'right')],
        'marks': [(44.650, 'Bright answer after first bass'), (90.825, 'Audition cue: return downbeat')],
        'sections': [
            (1.895, 'Light opening line', 8, 'air ~air', .73, .03, 'voice', 'Right rises over the light line, left takes the falling answer.'),
            (9.850, 'Opening lift', 8, 'call ~call air call', .91, .015, 'bass', 'Compact left-right lines turn on the short lead.'),
            (22.180, 'Second opening phrase', 8, '~call air call', .86, .04, 'voice', 'Right leads the clipped answer over a lower pulse.'),
            (36.674, 'Build and anticipation', 8, 'lift ~lift', .91, 0, 'voice', 'Rail lifts on the left before the low bass takes both hands sideways.'),
            (44.410, 'First bass drop', 8, 'skip ~skip top skip', 1, 0, None, 'A low rail takes both hands left; right breaks upward on the bright half-beat.'),
            (59.160, 'Drop changes', 8, '~skip top skip ~call', .97, .035, 'bass', 'Shift the motif up and bring the contrast back down between turns.'),
            (78.385, 'Audition cue: lower drop variation', 8, 'top ~skip call', .93, -.045, 'bass', 'Same clipped answer under a low, softer shoulder turn.'),
            (88.900, 'Break before return', 4, 'air', .70, -.055, None, 'One compact right rail suspends the opening gesture.'),
            (91.070, 'Second bass answer', 8, '~skip skip ~top skip', 1.02, .04, None, 'Mirrored clipped accent opens to a larger left-side sweep.'),
            (106.550, 'Contrast', 8, 'air ~call ~air lift', .84, -.025, 'voice', 'Smaller opening arcs give the bass entrance space.'),
            (123.705, 'Late fuller return', 8, 'top ~skip skip ~top', 1.10, .025, 'bass', 'A higher paired accent and low clipped bounce set up the final hit.'),
        ],
        'phrases': {
            'air': '''
                0 R .29 -.03 3/2 .45 .23 .07
                1 L -.33 -.17
                5/2 L -.42 .11
                4 P -.28 .20 .40 .25
                5 L -.42 .06 1 -.25 -.20 .10
                7 R .36 -.13
            ''',
            'call': '''
                0 L -.42 -.03
                1 R .46 -.15
                3/2 L -.31 .20
                5/2 R .30 .21
                3 P -.32 .07 .45 .14
                4 R .51 -.16
                9/2 L -.46 -.16
                11/2 L -.37 .12
                6 R .31 .32 3/4 .43 .14 .04
                7 L -.34 .23
            ''',
            'lift': '''
                0 L -.42 -.19 3/2 -.35 .26 .11
                1 R .43 -.22
                3 R .48 .03
                4 P -.26 -.12 .30 -.12 2 -.48 .26 .45 .35 .10
                7 L -.39 .13
            ''',
            'skip': '''
                0 L -.58 -.21 3/2 -.30 -.28 .04
                0 R -.11 -.12
                1/2 R .13 .13
                3/2 R .34 .34
                2 P -.09 .08 .52 .16
                3 P .14 -.14 .63 -.05
                7/2 R .51 .13
                4 P .14 .29 .59 .20
                5 P -.23 .31 .20 -.19
                6 P -.58 .01 -.15 -.27
                7 R .22 .06
                15/2 L -.42 .22
            ''',
            'top': '''
                0 P -.53 .04 -.09 .27
                1 R .24 .37 5/4 .57 .12 .07
                3/2 L -.24 -.04
                3 P .13 -.13 .59 .07
                4 P .11 .22 .57 .30
                9/2 L -.10 .34
                5 R .37 .13
                6 P -.51 -.16 -.08 -.28
                7 L -.53 .12
                15/2 R .16 .17
            ''',
        },
        'accents': [(139.420, '0 P -.51 .24 .51 .27')],
    },
    '6xoB4ZiKKn0': {
        'anchor': 19.716, 'finish': 268.335, 'checks': [(34, 'bass', 2), (140, 'bass', 2), (264, 'bass', 2)],
        'replay': [29.15, 48.02], 'headset': [189.60, 201.74],
        'lights': [19.715, 33.194, 73.645, 133.645, 189.640, 224.320],
        'omissions': [(73.528, 'right'), (242.530, 'right')],
        'marks': [(18.515, 'Vocal pickup'), (267.640, 'Last vocal answer')],
        'sections': [
            (9.625, 'Audition cue: opening atmosphere', 8, 'air ~air', .69, -.02, 'voice', 'Sparse left-hand atmosphere points toward the first vocal.'),
            (19.715, 'First drum pulse', 8, 'walk ~walk', .91, -.03, 'bass', 'Right-led low side step follows the half-time drums.'),
            (33.195, 'Vocal phrase', 8, 'line ~line answer line', .98, .01, 'voice', 'Both carry the low word ending to the left; left lifts while right holds.'),
            (56.000, 'New vocal run', 8, '~answer walk answer', .87, .025, 'voice', 'Right leads the vocal run through compact answers.'),
            (73.645, 'Hook pulse', 8, 'line ~walk', 1.01, -.02, 'bass', 'Use the wide chorus transfer over the stronger kick.'),
            (84.100, 'Short pocket', 8, 'air', .70, -.055, 'voice', 'Leave the right hand at rest for the first sung answer.'),
            (86.844, 'Pocket exit', 8, '~walk answer walk', .92, -.02, 'bass', 'Let the left lead out of the pocket in a low diagonal.'),
            (100.610, 'Vocal phrase returns', 8, '~line line answer', 1, .035, 'voice', 'Reprise the same step from the right with a higher sustained answer.'),
            (115.365, 'Lighter passage', 8, 'air ~answer', .76, -.05, 'voice', 'Reduce shoulder width during the voice and bass reset.'),
            (125.546, 'Audition cue: bass builds back', 8, 'walk ~walk', .88, -.015, 'bass', 'Bring back the side step before the hook.'),
            (133.645, 'Hook family', 8, 'line ~line walk answer ~line', 1.01, 0, 'bass', 'Alternate whole-body transfers and held vocal ends.'),
            (162.635, 'Hook pulse returns', 8, '~line walk', 1.04, .01, 'bass', 'Same low transfer with the other arm leading the lift.'),
            (173.090, 'Second pocket', 8, '~air', .73, -.05, 'voice', 'One rail carries the right arm while the drums breathe.'),
            (175.838, 'Groove returns', 8, 'walk ~answer ~walk', .93, -.01, 'bass', 'Right leads the step back into the verse.'),
            (189.640, 'Vocal phrase reprise', 8, 'line answer ~line', 1.07, .015, 'voice', 'The original left transfer returns with a broader open accent.'),
            (204.350, 'Final pocket', 8, 'air', .71, -.07, 'voice', 'A soft one-handed answer releases into the late verse.'),
            (207.518, 'Audition cue: late bass answer', 8, '~walk answer walk', .88, -.025, 'bass', 'Left takes the bass response while the right stays at chest height.'),
            (224.320, 'Late verse', 8, 'answer walk ~answer line', .95, .02, 'voice', 'Favor the left lead and give selected short endings a second hit.'),
            (243.165, 'Audition cue: instrumental release', 8, 'release ~release walk release', .92, .025, 'bass', 'Keep the body step, stretching both arms into the outro.'),
            (267.135, 'Final drum and vocal answers', 8, 'air', .69, .03, None, 'Leave the last syllable enough space for a settled single-hand finish.'),
        ],
        'phrases': {
            'air': '''
                0 L -.33 -.17 1 -.24 .09 .07
                2 R .31 .05
                4 L -.44 -.06 3/2 -.25 -.21 .08
                7 R .30 -.13
            ''',
            'walk': '''
                0 R .47 -.23
                1 L -.45 -.25
                2 P -.48 -.11 .22 -.06
                3 R .44 .12
                7/2 L -.29 .17
                4 R .44 -.20
                5 L -.44 -.07
                6 P -.29 .15 .50 .15
                7 R .44 -.03
            ''',
            'line': '''
                0 P -.57 -.16 -.13 -.27
                1 L -.49 .10
                2 P -.29 .29 .20 -.15
                3 R .42 .05 3/2 .57 .23 .10
                7/2 L -.15 -.11
                5 P .08 .02 .52 .22
                6 P -.29 .22 .26 -.13
                7 L -.53 -.07 1/2 -.37 .14 .04
            ''',
            'answer': '''
                0 L -.42 -.20
                1 R .42 -.16
                3/2 L -.31 .14
                2 L -.46 .03 3/4 -.31 .27 .05
                5/2 R .49 .15
                4 P -.35 -.11 .34 -.19
                5 R .47 -.08
                11/2 L -.47 -.01
                6 R .36 .27 1 .48 .18 .09
                7 L -.31 .13
            ''',
            'release': '''
                0 P -.35 -.19 .37 -.20 2 -.53 .17 .54 .19 .08
                3 R .44 .15
                4 L -.47 .04 3/2 -.22 .23 .10
                5 R .42 -.13
                6 P -.31 .28 .43 .06
                7 R .37 -.13
            ''',
        },
        'accents': [(268.335, '0 L -.32 .18')],
    },
    'vHbnvS3Dxk8': {
        'anchor': 1.904, 'finish': 293.760, 'checks': [(18, 'bass', 2), (89, 'bass', 2), (244, 'bass', 2)],
        'replay': [65.33, 84.19], 'headset': [150.0, 180.0],
        'lights': [1.900, 70.470, 97.900, 137.785, 166.470, 235.040, 260.755],
        'effects': [166.470, 235.040],
        'walls': [(71.870, 'left'), (167.870, 'left'), (236.440, 'right')],
        'omissions': [(137.329, 'left'), (193.900, 'left'), (183.410, 'right')],
        'marks': [(13.91, 'Audition cue: early break'), (221.335, 'Kick releases'), (289.900, 'Final percussion')],
        'sections': [
            (1.900, 'Kick entry', 8, 'warm', .78, -.04, 'bass', 'Two bars of spaced whole-body preparation begin on the right.'),
            (5.328, 'Kick and bass alternate', 8, 'pulse ~pulse rebound', .92, -.02, 'bass', 'Kick moves the hips and the offbeat bass answers with the opposite arm.'),
            (15.615, 'Groove returns', 8, '~rebound pulse ~pulse rebound', .95, 0, 'bass', 'Start on the left with short rebounding shapes.'),
            (27.615, 'Kick phrase changes', 8, 'rebound ~pulse pulse ~rebound', 1, .01, 'bass', 'Roll through lower and higher answers over the extended kick.'),
            (56.755, 'Break and build', 8, 'air ~air climb ~climb', .84, -.035, 'voice', 'Unweight the beat, stretching the right rail toward the build.'),
            (70.470, 'Main paired sweep', 8, 'sweep ~sweep rebound ~sweep', 1, 0, 'bass', 'Left lean releases through center to a raised right landing.'),
            (97.900, 'Breakdown opens', 8, 'air ~air warm', .74, -.065, 'mid', 'Long isolated curves leave the wide groove room to fall away.'),
            (111.615, 'Audition cue: breakdown texture', 8, '~air warm air climb', .82, -.02, 'mid', 'Introduce a higher answer and switch the lead each phrase.'),
            (137.785, 'Build layers', 8, 'climb ~rebound warm ~climb', .89, .035, 'voice', 'Left leads a more articulated climb as new layers enter.'),
            (152.705, 'Late buildup', 8, '~climb rebound climb ~pulse', .96, .06, 'voice', 'Sharper paired and half-beat answers lift the shoulders.'),
            (166.470, 'Four-on-the-floor return', 8, 'sweep rush ~rush ~sweep rebound', 1.10, .01, 'bass', 'The widest move starts left, then drops through compact percussion.'),
            (194.000, 'Audition cue: late dance phrase', 8, '~pulse rush ~rebound sweep', 1.01, -.02, 'bass', 'Start lower while kick and bass take turns.'),
            (221.335, 'Late release', 8, 'air ~warm ~climb climb', .80, -.02, 'bass', 'Recover through the early break and lift toward the return.'),
            (235.040, 'Main sweep returns', 8, '~sweep sweep ~rebound rush', 1.04, .025, 'bass', 'Same broad paired move starts right with a higher exit.'),
            (260.755, 'Final dance variation', 8, 'rush ~sweep rebound ~rush', .98, .01, 'bass', 'Keep the sweep in the heavy passage and trade the rebound hand.'),
            (286.470, 'Clean release', 8, 'warm ~air', .83, -.045, 'bass', 'Take the arms back into a small step for the last percussion.'),
        ],
        'phrases': {
            'warm': '''
                0 R .42 -.22
                1 L -.45 -.17
                2 P -.41 -.06 .31 .02
                3 R .49 .22
                4 P -.31 -.29 .36 -.24
                5 L -.47 .01 1 -.32 .19 .08
                7 R .42 -.12
            ''',
            'pulse': '''
                0 R .45 -.23
                1/2 L -.41 -.23
                1 R .40 -.06
                2 P -.44 -.05 .28 .11
                5/2 L -.47 .15
                3 R .43 .17
                7/2 L -.32 -.04
                4 P -.29 -.21 .36 -.25
                5 R .49 -.10
                11/2 L -.43 -.16
                6 R .43 .25
                13/2 L -.34 .16
                15/2 R .30 -.07
            ''',
            'rebound': '''
                0 L -.46 -.20
                1/2 R .42 -.20
                3/2 L -.32 .22
                2 R .45 .08 3/4 .54 .24 .06
                5/2 L -.40 -.04
                7/2 R .40 .30
                4 P -.37 -.19 .31 -.05
                9/2 L -.51 -.07
                5 R .44 .06
                6 P -.48 .19 .39 .23
                7 L -.34 .32
                15/2 R .39 .00
            ''',
            'air': '''
                0 R .34 -.13 2 .52 .20 .11
                3 L -.41 .01 3/2 -.23 .26 .09
                5 P -.36 .14 .42 .21
                6 R .43 -.12 1 .29 -.17 .05
            ''',
            'climb': '''
                0 L -.47 -.27 3/2 -.33 .07 .07
                1 R .42 -.18
                2 R .46 .17
                3 L -.34 .20
                4 P -.36 -.14 .36 -.11 3/2 -.50 .26 .50 .31 .08
                6 L -.37 .32
                13/2 R .38 .37
                7 P -.30 .19 .30 .20
            ''',
            'sweep': '''
                0 P -.58 -.14 -.11 -.28
                1 P -.37 .17 .10 -.26
                2 P .01 .29 .37 -.07
                3 P .17 .09 .60 .14
                7/2 R .54 .27
                4 P .14 -.12 .56 .17 1 -.19 -.26 .31 .32 .06
                11/2 L -.34 .02
                6 P -.57 -.04 -.12 .22
                7 R .18 .09
                15/2 L -.29 -.01
            ''',
            'rush': '''
                0 P -.42 -.18 .43 -.25
                1/2 R .50 -.13
                1 L -.48 -.05
                3/2 R .38 .13
                2 P -.42 .17 .33 .24
                5/2 L -.33 .31
                3 R .46 .12
                4 P -.46 -.19 .29 -.25
                9/2 R .44 -.11
                5 L -.40 -.03
                11/2 R .40 .12
                6 P -.32 .22 .35 .28
                7 L -.48 .07 1/2 -.38 -.14 .04
            ''',
        },
        'accents': [(293.760, '0 P -.45 .10 .45 .12')],
    },
    'HBr8N-MyU_w': {
        'anchor': 36.974, 'finish': 124.665, 'checks': [(16, 'kick', 1), (66, 'kick', 1), (110, 'kick', 1)],
        'replay': [33.315, 51.60], 'headset': [93.68, 115.18],
        'lights': [3.495, 36.975, 51.610, 95.510, 110.150], 'effects': [51.610, 110.150],
        'marks': [(37.110, 'First chopped-vocal answer'), (95.650, 'Return chopped-vocal answer')],
        'sections': [
            (3.495, 'Orchestral entry', 8, 'rock ~rock brass rock', .93, -.01, 'voice', 'Long diagonal brass accents set up a steady rap rock.'),
            (18.682, 'Audition cue: rap response', 8, '~brass rock ~rock brass', .90, -.04, 'bass', 'Right tracks the rap endings over a lower left-hand bounce.'),
            (33.315, 'Vocal buildup', 8, 'wind', .91, .02, 'voice', 'One left rail winds in and gives the right room for the first chop.'),
            (36.975, 'First chopped hook', 8, 'chop ~chop switch chop', .89, 0, None, 'Compact alternating hits trace the cuts after the early low attack.'),
            (51.610, 'Orchestral hook opens', 8, 'march ~march brass', 1, .035, 'bass', 'Both hands move right then left with the broad orchestral accents.'),
            (63.950, 'Lighter verse', 8, '~rock brass ~wind rock', .79, -.055, 'voice', 'Single-hand responses with longer arcs free the opposite shoulder.'),
            (93.680, 'Chopped hook pickup', 4, '~wind', .84, .015, 'voice', 'The mirrored rail gives notice before the second run of chops.'),
            (95.510, 'Chopped hook returns', 8, '~chop chop ~switch ~chop', .95, .025, None, 'Same short vocal attacks start from the left with a new exit.'),
            (110.150, 'Orchestral hook returns', 8, '~march march ~brass march', 1.07, .035, 'bass', 'Repeat the two-hand step in the other direction and open the exit.'),
            (122.490, 'Late accent', 8, 'brass', .89, .005, 'voice', 'Finish the orchestral answer on a distinct final attack.'),
        ],
        'phrases': {
            'rock': '''
                0 P -.45 .27 .35 -.18
                1 R .49 -.10
                7/4 L -.31 .08
                5/2 R .39 .21
                3 L -.48 -.21
                4 R .49 -.18
                5 L -.39 -.02 3/4 -.28 .22 .06
                6 P -.26 .29 .42 .16
                7 R .49 -.08
            ''',
            'brass': '''
                0 P -.47 -.10 .41 .27
                1 L -.55 .09 1 -.28 .31 .11
                3 R .44 .02
                4 P -.26 .07 .46 -.19
                5 R .56 -.04 1 .37 .24 .08
                6 L -.41 .20
                7 L -.30 -.13
            ''',
            'wind': '''
                0 L -.52 -.08 7/4 -.24 .33 .10
                1 R .42 -.20
                2 R .30 .00
                3 P -.25 .25 .34 .20
                4 L -.44 .06
                5 R .48 -.15
                6 P -.40 -.13 .27 -.18
                7 L -.30 .22
            ''',
            'chop': '''
                0 R .40 -.17
                3/10 L -.37 -.22
                3/4 R .31 .08
                5/4 L -.25 .17
                7/4 R .44 .22
                9/4 L -.42 .02
                11/4 R .52 .03
                13/4 L -.45 -.20
                4 P -.34 -.19 .33 -.19
                9/2 R .44 -.08
                5 L -.28 .20
                11/2 R .31 .19
                6 P -.40 .27 .45 .25
                7 L -.39 -.07
                15/2 R .36 -.04
            ''',
            'switch': '''
                0 L -.50 -.13
                1/2 R .42 -.25
                1 L -.35 .11
                3/2 R .32 .10
                2 P -.36 .25 .48 .23
                3 R .44 -.06
                7/2 L -.46 -.16
                4 P -.50 -.05 .28 .17
                5 L -.32 .27
                11/2 R .45 .22
                6 P -.32 .08 .45 -.08
                7 R .31 -.16
            ''',
            'march': '''
                0 P .14 -.21 .59 .10
                1 P -.11 -.28 .36 .32
                2 P -.55 .02 -.10 .27
                3 L -.52 .25 1 -.34 .04 .07
                7/2 R .18 .27
                9/2 P -.34 -.09 .19 -.20
                11/2 P .02 .14 .48 .16
                13/2 R .51 -.07
                7 L -.12 .24
            ''',
        },
        'accents': [(124.665, '0 P -.45 .18 .45 .22')],
    },
    'zrFI2gJSuwA': {
        'anchor': 22.777, 'finish': 216.935, 'checks': [(33, 'bass', 2), (112, 'bass', 2), (200, 'bass', 2)],
        'replay': [28.35, 43.26], 'headset': [142.30, 159.10],
        'lights': [22.930, 32.075, 76.725, 143.700, 184.630, 199.515],
        'omissions': [(157.205, 'left')],
        'marks': [(14.16, 'First sung pickup'), (216.470, 'Last vocal accent')],
        'sections': [
            (14.16, 'Exposed singing', 8, 'plea ~plea', .72, .025, 'voice', 'Left draws a few broad sung gestures through the video intro.'),
            (22.930, 'Full bass pulse', 8, 'funk ~funk plea', .91, -.045, 'bass', 'The low bass and backbeat start a right-led bounce.'),
            (32.075, 'Vocal hook', 8, 'reach ~reach open reach', .98, 0, 'bass', 'Both arms scoop forward, then the held line carries them high and out.'),
            (46.515, 'Verse backbeat', 8, 'funk ~funk reply funk ~reply', .91, -.025, 'bass', 'Low bass and backbeat swap lead at the quicker answers.'),
            (76.725, 'Vocal hook returns', 8, '~reach open reach ~reach', 1.02, .02, 'bass', 'Recognizable scoop now leads with the left and rises higher.'),
            (92.500, 'Texture thins', 8, '~plea reply plea', .78, -.05, 'voice', 'Narrow the vocal gestures and carry the answering sound on the right.'),
            (107.910, 'Verse returns', 8, '~reply funk reply ~funk', .92, .005, 'bass', 'Trade short high accents against a low steady groove.'),
            (143.700, 'Vocal hook reprise', 8, 'reach ~open ~reach open', 1.07, .035, 'bass', 'The scoop resolves up and outward through the longer line.'),
            (157.590, 'Break and rebuild', 8, 'plea ~plea reply ~funk', .81, -.045, 'voice', 'Right answers lightly, then the bass draws the arms toward the late chorus.'),
            (184.630, 'Late hook', 8, '~reach open ~reach reach', 1.03, .025, 'bass', 'Keep the previous shape with a right-side lift on the answering line.'),
            (199.515, 'Final hook', 8, 'open reach ~open reach', 1.09, .04, 'bass', 'Carry the raised line widest before returning to center for the last phrase.'),
            (213.360, 'Outro', 8, 'plea', .83, -.025, 'voice', 'A soft rail and a paired finish punctuate the musical ending.'),
        ],
        'phrases': {
            'plea': '''
                0 L -.38 -.12 3/2 -.48 .26 .10
                1 R .39 -.19
                5/2 R .43 .12
                4 P -.35 .10 .37 .20
                5 R .42 .22 3/2 .29 -.09 .09
                7 L -.44 -.08
            ''',
            'funk': '''
                0 R .44 -.26
                1 L -.45 -.19
                3/2 R .33 -.09
                5/2 L -.39 .22
                3 R .47 .15
                4 P -.39 -.24 .34 -.20
                5 R .50 -.12
                11/2 L -.48 .02
                13/2 R .36 .25
                7 L -.37 .18
                15/2 R .45 .07
            ''',
            'reply': '''
                0 L -.48 -.17
                3/4 R .32 -.21
                3/2 L -.28 .11
                2 R .45 .11 3/4 .48 .28 .07
                3 L -.44 -.08
                4 P -.28 -.21 .45 -.15
                5 L -.49 .00
                11/2 R .38 .16
                13/2 L -.43 .25
                7 P -.29 .10 .40 .08
            ''',
            'reach': '''
                0 P -.52 -.09 .50 -.14
                1 P -.28 -.26 .21 -.26
                2 R .40 -.10
                5/2 L -.34 -.08
                3 P -.37 .07 .35 .11 3/2 -.58 .32 .53 .40 .12
                5 L -.54 .19
                11/2 R .46 .27
                6 P -.31 -.10 .44 -.02
                7 R .49 .12
                15/2 L -.37 .20
            ''',
            'open': '''
                0 P -.46 -.02 .51 -.02
                1 P -.31 -.22 .27 -.29
                3/2 R .38 -.10
                5/2 L -.40 .04
                3 R .46 .12 7/4 .57 .37 .12
                4 L -.50 .20
                5 L -.38 .32 1 -.28 .08 .09
                6 R .42 .18
                7 P -.44 -.03 .41 -.01
            ''',
        },
        'accents': [(216.935, '0 P -.49 .20 .48 .16')],
    },
    'pPw_izFr5PA': {
        'anchor': 5.484, 'finish': 134.760, 'checks': [(12, 'bass', 4), (82, 'bass', 4), (127, 'bass', 4)],
        'replay': [24.36, 45.92], 'headset': [76.0, 91.0],
        'lights': [5.490, 27.065, 80.995, 104.590, 124.145], 'effects': [80.995, 124.145],
        'omissions': [(4.817, 'right')],
        'marks': [(104.760, 'Bass answer after vocal cue')],
        'sections': [
            (2.120, 'Audition cue: opening pickup', 8, 'hold', .72, -.05, 'voice', 'Small left hand cue ahead of the low paired hit.'),
            (5.490, 'Two-beat bass bounce', 8, 'low ~low dip low', .97, -.025, 'bass', 'Right leads the low bounce; the second beat carries a paired answer.'),
            (27.065, 'Compact vocal run', 8, 'quick', .85, .01, 'voice', 'Small alternating hits mark the fast vocal accents.'),
            (31.955, 'Vocal answer', 8, '~dip low quick ~low', .93, .02, 'voice', 'Left leads, with broad pairs at selected line endings.'),
            (59.250, 'Short body move', 8, 'dip hold', .94, -.03, 'bass', 'A compact right drop punctuates the heavy bass.'),
            (70.210, 'Held answer', 8, '~hold ~dip', .83, -.01, 'voice', 'A left rail extends the answer above the low backbeat.'),
            (80.995, 'Bass bounce returns', 8, '~low low ~dip', 1.01, -.02, 'bass', 'The two-beat bounce resumes on the left.'),
            (90.440, 'Vocal textures change', 8, '~quick dip ~hold', .90, .02, 'voice', 'Focused staggered responses give both shoulders room to reset.'),
            (101.230, 'Audition cue: late buildup', 8, 'hold', .88, .04, 'voice', 'One hand rises while the other leaves room for the strong vocal.'),
            (104.590, 'Late strong vocal attack', 8, 'quick ~low ~quick dip', 1, .025, 'voice', 'Compact upper accents fall back into the low bass poses.'),
            (124.145, 'Late bass strike', 8, 'dip ~low late', 1.09, .005, 'bass', 'Largest low pair sinks into a short raised answer and a cut on bass.'),
        ],
        'phrases': {
            'low': '''
                0 P -.43 -.24 .38 -.32
                1 R .48 -.18
                3/2 L -.45 -.13
                2 P -.54 -.22 -.06 -.29
                3 R .29 -.13
                7/2 L -.34 .14
                4 P -.20 -.09 .44 -.24
                5 L -.43 -.22
                11/2 R .40 .16
                6 P -.47 -.22 .21 -.25
                7 R .48 -.08
            ''',
            'dip': '''
                0 P -.53 -.29 .21 -.32
                3/4 L -.42 -.09
                3/2 R .44 -.17
                2 P -.27 .03 .48 -.09
                3 L -.45 .14
                4 P -.43 -.16 .35 -.24
                5 R .47 -.07 3/4 .37 .24 .05
                11/2 L -.38 -.05
                6 P -.29 .12 .43 .12
                7 L -.42 -.16
            ''',
            'quick': '''
                0 L -.42 -.11
                1/4 R .35 -.17
                3/4 L -.28 .08
                1 R .44 .03
                3/2 L -.39 .20
                7/4 R .34 .20
                9/4 L -.45 .04
                5/2 R .45 .10
                3 P -.36 -.17 .42 -.18
                4 R .40 -.08
                9/2 L -.36 .01
                5 R .34 .17
                11/2 L -.44 .21
                6 P -.34 .11 .43 .19
                7 R .45 -.12
            ''',
            'hold': '''
                0 L -.41 -.21 5/4 -.27 .15 .10
                3/2 R .41 -.13
                2 R .46 .09
                3 L -.41 -.07
                4 R .43 -.18 3/2 .51 .19 .09
                5 L -.47 -.24
                6 P -.33 .09 .44 .20
                7 L -.41 .18
            ''',
            'late': '''
                0 P -.41 -.23 .47 -.25
                1 R .49 -.12 1 .46 .17 .07
                3/2 L -.41 .06
                3 P -.45 .20 .45 .20
                4 L -.38 -.11
                5 R .45 -.19
                6 P -.37 -.14 .37 -.17
            ''',
        },
        'accents': [(134.760, '0 P -.47 .07 .44 .12')],
    },
    'DkWqeSZYl1c': {
        'anchor': 68.681, 'finish': 205.430, 'checks': [(20, 'bass', 2), (79, 'bass', 2), (174, 'bass', 2)],
        'replay': [63.54, 80.68], 'headset': [160.0, 175.0],
        'lights': [14.45, 40.190, 68.680, 96.26, 164.680, 192.26], 'effects': [68.680, 164.680],
        'omissions': [(135.360, 'left')],
        'marks': [(69.110, 'First drop answer'), (165.110, 'Second drop answer')],
        'sections': [
            (2.250, 'Audition cue: airy opening', 8, 'haze ~haze', .73, -.015, 'mid', 'Wide, slow arcs pick up the first sustained texture.'),
            (14.450, 'Vocal punctuation', 8, 'speech ~speech haze speech', .84, .005, 'voice', 'Alternate compact vocal lead with open held answers.'),
            (40.190, 'Repeated vocal lines', 8, 'sing ~sing speech sing', .94, .03, 'voice', 'Right answers the repeated sung phrase on a rising rail.'),
            (63.540, 'Audition cue: suspense lead-in', 12, '~haze', .68, -.045, 'voice', 'Keep the hands narrow and let the last held sound clear the drop.'),
            (68.680, 'First drop', 8, 'split ~split cut split ~cut', 1, 0, None, 'Wide low pair stamps first; the left sweeps upward around bright right taps.'),
            (96.260, 'Drop release', 8, 'haze ~haze', .73, -.055, 'mid', 'Let the left wrist coast and open more space before the pulse.'),
            (107.050, 'Light groove', 8, '~speech haze speech', .80, -.02, 'bass', 'Alternate lightly around the half-time beat.'),
            (123.360, 'Lead vocal returns', 8, '~speech sing speech ~haze', .91, .025, 'voice', 'Rising response returns in the other hand.'),
            (136.190, 'Repeated vocal lines return', 8, '~sing sing speech ~sing', .95, .04, 'voice', 'Lift each answer through a slightly higher contour.'),
            (161.685, 'Final buildup', 8, 'haze', .73, -.04, 'bass', 'One rail stays close to the torso before the wider bass.'),
            (164.680, 'Second drop', 8, '~split split ~cut ~split cut', 1.08, .02, None, 'Same sweep starts on the other hand; the drop lands wider.'),
            (192.260, 'Closing release', 8, 'haze ~speech haze', .79, -.045, 'voice', 'Return to a soft body pulse and leave room for the closing line.'),
            (202.550, 'Audition cue: closing line', 8, '~haze', .72, .005, 'mid', 'A short inward curve leaves room for the last soft tail.'),
        ],
        'phrases': {
            'haze': '''
                0 L -.37 -.12 2 -.48 .23 .07
                5/2 R .38 -.10
                4 R .41 -.03 7/4 .36 .26 .09
                6 L -.34 .14
                7 L -.25 -.09
            ''',
            'speech': '''
                0 L -.40 -.10
                1 R .47 -.18
                7/4 L -.37 .12
                5/2 R .35 .22
                3 L -.45 .04
                4 P -.37 -.17 .33 -.19
                5 R .42 -.08 3/4 .51 .14 .08
                6 L -.43 .20
                7 R .37 .28
            ''',
            'sing': '''
                0 R .42 -.25 7/4 .51 .22 .08
                1 L -.40 -.12
                5/2 L -.31 .18
                3 R .39 .23
                4 P -.38 -.11 .30 -.04
                5 L -.46 .07 3/2 -.41 .28 .11
                6 R .43 .30
                7 P -.31 .24 .32 .12
            ''',
            'split': '''
                0 P -.53 -.23 .52 -.27
                1 L -.49 -.10 3/2 -.31 .31 .12
                1 R .47 -.08
                7/4 R .42 .16
                5/2 R .52 .27
                13/4 L -.37 .31
                4 P -.48 .14 .29 -.13
                19/4 R .42 -.19
                11/2 L -.36 -.13
                6 L -.47 -.05
                25/4 R .44 .24
                7 P -.35 .16 .48 .13
            ''',
            'cut': '''
                0 P -.44 -.16 .51 -.21
                3/4 L -.48 .12
                5/4 R .45 .03
                2 P -.53 .25 .35 .21
                11/4 R .45 .13 3/2 .57 -.15 .08
                7/2 L -.37 .13
                4 L -.51 -.16
                19/4 R .50 -.14
                11/2 L -.31 .07
                6 P -.32 .24 .47 .17
                7 R .43 -.04
                15/2 L -.47 .12
            ''',
        },
        'accents': [(204.470, '0 P -.28 .11 .30 .13 56/25 -.39 .04 .43 .08 .06')],
    },
    '6IePXKswTmU': {
        'anchor': 55.203, 'finish': 188.905, 'checks': [(18, 'kick', 1), (63, 'kick', 1), (157, 'kick', 1)],
        'replay': [51.268, 67.01], 'headset': [138.0, 156.0],
        'lights': [8.00, 37.685, 55.205, 86.713, 141.758, 188.905],
        'effects': [55.205, 141.758],
        'marks': [(55.445, 'Bright layer after first kick'), (142.000, 'Bright layer after return kick')],
        'sections': [
            (1.110, 'Audition cue: opening side pull', 8, 'pull ~pull', .74, -.025, 'voice', 'Start a small sideways pull before the steady kick entrance.'),
            (8.000, 'Early vocal and kick groove', 8, 'tide ~tide pull ~tide', .88, -.045, 'kick', 'Low right rock trades with small left vocal accents.'),
            (37.685, 'Rising vocal build', 8, 'foam ~foam pull ~foam', .91, .025, 'voice', 'Let the sung line stretch the leading arm up toward the first wave.'),
            (51.268, 'Audition cue: final rise', 8, '~foam', .90, .045, 'voice', 'One long path lifts the left and tips the torso ahead of the kick.'),
            (55.205, 'First drop kick', 8, 'wave ~wave crest wave', 1, 0, None, 'One hand high and one low sweep left, through center, and right.'),
            (70.943, 'Wave develops', 8, 'crest ~wave wave ~crest', .98, .01, 'kick', 'Short bright strikes answer the kicks inside the same smooth step.'),
            (86.713, 'First drop releases', 8, '~pull pull ~tide', .80, -.055, 'voice', 'Narrow the arc to make room for the voice.'),
            (93.445, 'Voice and kick return', 8, 'tide ~pull ~tide pull', .87, -.025, 'kick', 'Restore the low step while leaving space for the returning line.'),
            (124.245, 'Second build', 8, '~foam pull foam ~foam', .92, .035, 'voice', 'Switch to the high left answer and hold the final wave cue.'),
            (141.758, 'Final drop kick', 8, '~wave crest wave ~crest', 1.08, .025, None, 'The same wave starts right with a higher split and a longer outward answer.'),
            (165.365, 'Late wave variation', 8, 'crest ~wave ~crest wave', 1.04, .03, 'kick', 'Carry the weight change in opposite directions before widening again.'),
            (181.105, 'Final outward accents', 8, '~crest wave', 1.06, .005, 'kick', 'Answer the high hand under the last kick and settle both hands outward.'),
        ],
        'phrases': {
            'pull': '''
                0 L -.43 -.12 3/2 -.26 .23 .08
                1 R .38 -.20
                5/2 R .47 .10
                3 L -.37 .09
                4 P -.46 -.07 .21 -.25
                5 R .39 -.17 1 .47 .10 .04
                6 L -.34 .22
                7 R .42 .21
            ''',
            'tide': '''
                0 R .46 -.25
                1 L -.43 -.24
                3/2 R .41 -.07
                2 P -.43 .04 .36 .02
                3 L -.49 -.13
                7/2 R .26 -.15
                4 P -.32 -.20 .35 -.24
                5 R .50 -.09
                11/2 L -.41 -.05
                13/2 L -.31 .25
                7 R .44 .19
            ''',
            'foam': '''
                0 R .45 -.22 2 .29 .33 .09
                1 L -.39 -.17
                2 L -.45 .06
                3 R .35 .30
                4 P -.35 -.13 .33 -.17 2 -.50 .31 .52 .39 .08
                7 L -.39 .20
            ''',
            'wave': '''
                0 P -.57 .19 -.16 -.26 3/2 -.26 .38 .16 -.16 .06
                2 P -.12 .31 .32 -.19
                3 P .14 -.12 .59 .24 5/4 .22 -.06 .59 .38 .07
                5 R .48 .34
                11/2 L -.04 -.18
                6 P -.33 -.21 .22 .24
                7 P -.57 .02 -.10 -.21
            ''',
            'crest': '''
                0 P -.56 .14 -.12 -.27
                1 R .15 -.14
                3/2 L -.39 .28 1 -.18 .23 .07
                2 R .35 -.04
                3 P .09 -.12 .58 .23 3/2 .12 -.23 .59 .35 .09
                5 R .47 .30
                11/2 L -.08 -.08
                6 P -.30 .25 .22 -.22
                7 P -.58 .14 -.15 -.14
            ''',
        },
        'accents': [(188.905, '0 P -.51 .19 .53 .23')],
    },
}
