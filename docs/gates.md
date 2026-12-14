# Publish checks

`build <id> --publish` replaces a package in `Songs/` only when every check below passes on the **exported** chart,
after times are rounded to the game's 1/64-beat ticks. `build <id> --output FILE` runs the same checks for a
package written elsewhere, and `build <id> --check-only` shows most of them while you edit. Each rule came from headset feedback or
from measuring 26 community charts in December 2026 ([references](references.md)); the
[song corrections](../songCorrections.md#what-we-learned-for-every-song) table traces each one to the round that
asked for it.

## Flow

The source must have no `PROBLEM` lines. A hand may not get less than 90 ms from one rail end or target to its next
target, nor reach faster than 4.6 units/s. A two-hand pair may not cross without two grid rows between the hands, nor
put them closer than 0.2 units. A target may not sit behind a wall within 80 ms of it, leave the grid (columns −6 to
6, rows −4 to 5) or run outside the recording. Moves may not overlap, and a move's rail must end inside the move.

The movement audit then follows both hands along the exported paths: rails up to 5.5 units/s, moving hands kept
apart, no repeated hits with the arms held across one another. The 4.6 and 5.5 caps match the references; earlier caps of
2.9 and 3.2 kept every move small and every chart too easy.

## Challenge

- **Opening:** the first eight seconds of play average at least 1.15 units/s of hand travel with three side changes.
  Charts used to open with a calm sweep; the player wanted to dance from the first phrase.
- **Each half:** an eight-second passage outside the opening with at least 1.30 units/s and four side changes.
- **Crossovers:** a readable stacked crossover with the left hand on top, and one with the right hand on top.

## Size, shape and figures

[Metric gates](metrics.md) lists every metric with its range; these carry the most weight:

- **Size.** At least 28% of same-hand steps reach 0.60 units, target heads span 0.90 units of height with at least 3%
  high (row 4 and up) and 8% low (row −3 and lower), and there are 28 one-beat moves of 0.90 units per minute.
- **Rails** travel 0.85 units per beat, bend 0.25 units away from a straight line and climb or drop 0.40. Straight
  rails felt dead next to Dragostea's bouncing ones, hence the timeline `bounce`.
- **Runs.** Two full-size rotation runs (`double_windmill`, `chop_rotation` or the full `pendulum_roll`) and one
  pendulum swing: side, bottom, other side, bottom, back. `swoop_rotation` trades sides, not the top hand, so it adds
  variety but no run.
- **Figures, not flow.** The gates look at two-beat windows that hop one beat. A *figure* window sits inside a
  rotation or pendulum run, or has both hands on rails for 60% of it with at least two direction changes. A *plain
  pair* window has three or more hits, all two-hand pairs, and no rails. At most 9% plain pairs and at least 15%
  figures. The references show 3–28% figures (median 9; Dragostea 26): 15% is a house rule above the median, because
  figures are what we want. The rule came from GOOBA (2026-12-09): "pair after pair with short arm movement is flow,
  not dance moves".
- **Same spot.** At most 3% of a hand's targets land on its previous target's spot within a beat after that target's
  rail: tapping one place while only the rail moves. Yale Yale's flaps did this.
- **Rail-only.** At most 10% of the chart rides rails for two beats with no new target. A single held yellow rail is
  an easy break; use one only where the music rests.
- **Yellow.** At least 4% of targets are yellow two-hand targets. The references use 0–12.4% (median 5.8); our early
  charts used 0.2–2.5%.

## Strong hits

The recording's strong kick and snare hits are band peaks at least 1.5 times that band's 97th-percentile level and
0.15 s apart, cached in `data/analysis/<id>-hits.json`. A hit counts as covered when a target head lands within
50 ms. Beat-led charts need **80% on the exported ticks**; aim for 90% where the contacts support the groove and the
player still has room to recover. Acoustic recordings and protected finals can use 75% through the track's
`strongHitFloorException` in `timing.json`. Most missed hits fall on the "and" of a beat.

## Standout peaks

`python -m mastersynth peaks <id>` lists the recording's standout hits: strong across the kick, bass, voice and snare
bands, and much louder than the half second before. About one per 12 s is kept, at least 3 s apart, plus loud hits
after a much quieter stretch. Each needs a target within 40 ms that stands out from the targets around it:

- **extreme:** a head at row 4 or the floor, higher or lower than every head within a beat;
- **joined:** a yellow two-hand target with no other one within a beat;
- **burst:** a pair at least 0.95 units apart and 1.4 times wider than the pairs around it.

GOOBA's shouted "HUH" is the example: a target that only looks like its neighbours fails. Answer a peak with
`sky_burst`, `floor_slam`, `punch_rise` or `side_land`, or inside a running figure with `reamplify`. A `peakWaivers`
entry leaves one unanswered on purpose.

## Musical cues

Every `musicalCues` entry must be answered: a `hit` within 25 ms (yellow for `joined`), a `rise` climbing 0.20 units
by its time, a `dodge` with a wall within 60 ms and the hand out on the open side. See the
[timeline reference](timeline.md#musical-cues).

## Waivers and finals

A chart that was played and liked as it is can keep its style: `gateWaivers` waive `plain_pair_pct`, `figure_pct`,
`yellow_pct`, `same_spot_pct`, `rail_only_pct` or `strong_hit_pct`, each with a reason. Too Easy breaks the plain-pair
and yellow gates and stays as the player approved it. Other gates can't be waived: a style the player liked doesn't
excuse a hand that can't get there.

A `final` timeline may be repackaged, but `--publish` refuses any build whose targets, rails, walls or ducks differ
from the published package.

## Removed moves

After headset play on 2026-12-09, `shoulder_roll`, `shoulder_roll_trip`, `center_propeller` and `compact_roll` were
removed: their stacked hands swapped top and bottom a column or two apart, which looked like crooked windmills in
Water. `hip_lift` tapped a row of low targets while its rails scooped out. Use `double_windmill`, `propeller`,
`pendulum_roll` or `chop_rotation`. The library's self-check (`python -m mastersynth moves`) runs the audit's
close-hands test on every move; it caught the first `cross_punch` passing its hands 0.14 units apart.
