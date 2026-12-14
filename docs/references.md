# Reference charts

These community charts are what the moves imitate and the gates were measured on. Study a passage at song speed in
the game, then build an original arrangement of the technique; never copy a chart note for note. To measure a folder
of reference packages the way the gates do:

```sh
python -m mastersynth metrics --references "<folder of .synth files>"
```

## Dragostea Din Tei, the first reference

**O-Zone — Dragostea Din Tei** by JustLookWhoItIs & Sodapie ([Synthriderz #5785](https://synthriderz.com/beatmaps/5785)).
Its rails carry the dance: the targets sit close together and each rail does the moving, yet a target marks every
peak and bottom.

| Time | What happens | Moves |
| --- | --- | --- |
| 0:18.9 | Both fists pump from chest to overhead. | `fist_pump` |
| 0:22.6–0:24 | The locked pair swings side, bottom centre, other side, bottom centre on every eighth note. | `pendulum`, `pendulum_sway` (with walls) |
| 0:24–0:26 | Paired side landings alternate with stacked centre targets; the high hand changes on each pass through centre, so each hand draws a full circle: a double windmill. | `double_windmill`, `windmill_sway` (a side wall on each landing) |
| 0:26.3 | The pair settles onto a sustained hold. | |
| 1:04–1:09 | Two single-hand leads open into repeated paired travel. | `stack_and_glide`, `crossing_scoop` (the triplet over-under version) |
| 2:18 | Both arms circle outward. | `arm_circles` |
| 2:19.9 | The arms pump in turn. | `seesaw_flap` |

Build a figure like these with `dance_moves.chain`, which puts a target at each turning point and joins the targets
with short curved rails.

## Others

| Chart | What to study |
| --- | --- |
| Ellie Goulding — Lights (Bassnectar remix) | At 1:03.6, the rail version of the pendulum: `scoop_pendulum`. |
| Stonebank feat. Emel — Stronger ([Artanis, #3728](https://synthriderz.com/beatmaps/3728)) | Compare the space near 2:41 with the second drop at 3:49: the first long moving rail lasts about 2.1 s while the other hand marks shorter accents, and at 4:11.6 the other hand takes it (`rail_rebound`). At 1:36–1:44 the hands trade top and bottom on every beat, one rising near centre and slashing out while the other waits low (`chop_rotation`; `swoop_rotation` for the left-right version). At 1:55 a low pair scoops up from the hips on rails, and at 2:44 both hands share one rail that loops across the body (`twin_loop`). |
| Mika — Grace Kelly ([DonJuannelly & RedPanda, #6325](https://synthriderz.com/beatmaps/6325)) | At 0:45.7–0:47.6 a left-hand triplet run drops into a one-beat rail and the right hand answers; at 1:36–1:40 the chorus returns as lower, staggered rails (`vocal_curl`). |
| Lindsey Stirling — Transcendence | At 1:23–1:26 a long right-hand arc carries sparse accents; at 2:57.6–3:03.3 the rail lead passes between the hands (`bow_exchange`); the fast runs at 0:48–0:52 return at 3:13–3:17. The Excession chart (#4863) shifts weight without side walls. |
| Billy Joel — We Didn't Start the Fire ([Oneill, #1657](https://synthriderz.com/beatmaps/1657)) | Around 1:31, paired targets move together from side to side: a repeatable step under busy music. |
| The Weeknd — Blinding Lights ([Fasty, #1009](https://synthriderz.com/beatmaps/1009)) | In Expert around 1:03, two short rails lead into a lift and a longer two-handed gesture. |
| Queen — Don't Stop Me Now ([Teebo, #368](https://synthriderz.com/beatmaps/368)) | At 0:27.9–0:32.6 four spaced right-hand accents end in a curling rail and give way to a quicker left-hand reply (`vocal_curl` for triplets, `vocal_ribbon` for straight time); at 1:09 the louder return starts with paired travel. |
| Kanye West — BLKKK SKKKN HEAD (our chart) | The stomp and rebound: compact pairs whose midpoint moves well to either side carry the body across the floor. |
| Sebastian Gampl — Under Control (our chart) | The local comparison chart: the upper synth cues, a double cross, side step and overhead duck on the chorus returns at 1:03–1:10, 2:03–2:10 and 4:03–4:10. |

Ignore the game's own song "Tonight" as a reference.

## What the measurements showed

Across the references, at least 28% of same-hand steps reach 0.60 units, target heads span about a metre of height,
rails bend and climb, two-hand pairs land on at most about 80% of targets, and 3–28% of two-beat windows are figures.
The first generated charts sat far below on all of these: hands parked in the same place, straight rails and pair
after pair. [Metric gates](metrics.md) gives each range, and [publish checks](gates.md) explains how they became
gates.
