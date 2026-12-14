# Song corrections

The current state of every song and the open notes for the songs being reworked. Add new headset feedback under the song in [Open notes](#open-notes) as **date: timestamp → what it felt like → change to try**. The rounds and per-song logs up to the settled catalog of 2026-12-14 are in [the history](docs/history/song-corrections-2026-12.md).

- **Done** means built and passing the offline checks.
- **Played** means confirmed on the headset.

Only headset play confirms a change.

## Status

On 2026-12-14 the owner settled the catalog: each song's package in `Songs/` is its final version, with no more A/B or test rounds. Too Easy keeps two versions, the original and V2. Every timeline carries `final`. The checks below were planned but never played; they are notes for whoever reopens a song.

| Song | ID | State | Unplayed checks |
| --- | --- | --- | --- |
| Too Easy | `zOVkU-P3SyA` | **Final** (2026-12-09) | None. Never change it again. |
| Too Easy (V2) | `zOVkU-P3SyA`, variant `v2` | **Final** (2026-12-14) | None |
| Beggin' | `zrFI2gJSuwA` | **Final** (2026-12-14) | The late hook rebound and yellow vocal accents |
| BLKKK SKKKN HEAD | `q604eed4ad0` | **Final** (2026-12-14) | The chorus accents and late offbeat swing |
| Yale Yale | `mHodVJy4eXQ` | **Final** (2026-12-14) | The bridge offbeats and opening chant |
| Hustlin' Pirates | `HBr8N-MyU_w` | **Final** (2026-12-09) | The final brass slash |
| GOOBA | `pPw_izFr5PA` | **Final** (2026-12-14) | The late crossing rail and earlier kick answers |
| POWER | `L53gjP-TtGE` | **Reopened** (2026-12-14), published | The side throw at 0:09.5, plus the older unplayed opening leans, title return and late drop |
| I Dare You | `tK1k3IYmlUE` | **Reopened** (2026-12-14), published | The overhead wave at 1:01, the twin loop at 3:25.8 and the closing sway with walls at 3:29–3:36 |
| Under Control | `E2oArmXzPfo` | **Reopened** (2026-12-14), published | The instrumental's twin loop at 2:40, the side throw at 3:18, the lead riff's disco point and butterflies at 3:30–3:40, the final hook's windmill sway at 4:18 and the butterflies at 4:33 |
| The Last Ride | `6xoB4ZiKKn0` | **Dropped** (2026-12-09) | None. Its data was removed on 2026-12-14. |
| Whine Dat | `vLim2Uxn5DM` | **Final** (2026-12-14) | The first build-up and drop |
| Water | `6IePXKswTmU` | **Final** (2026-12-14) | The two mirrored pickups and straight windmills |
| Money For Nothing | `vHbnvS3Dxk8` | **Dropped** (2026-12-09) | None. Its data was removed on 2026-12-14. |
| Only Be Me | `DkWqeSZYl1c` | **Reopened** (2026-12-14), published | The swoop opening the second verse pass (bar 7, 1:21) and the double windmill opening the third (bar 14, 1:33) |
| Be Alright | `bv-behb83H8` | **Reopened** (2026-12-14), published | The yellow swings at 2:46.7 and 3:19.2 in the verse returns |
| Save Me | `JUwRVQsLnrU` | **Reopened** (2026-12-14), published | The drum-fill cross punches at 1:08, the seesaw flap and pendulum sway at 1:12–1:14, the butterflies at 2:26.4 and the slow wave as the beat drops out at 2:54 |
| Dead Wrong Intro | `oofjc-hZni0` | **Reopened** (2026-12-14), published | The windmill sway at 1:06.8, the pendulum opening the thin break at 1:42 and the swoops at 2:31.6 |
| Every other song in `Songs/` | | **Final** (2026-12-14) | None recorded |

A **final** timeline carries `"final": {"date", "reason"}`. `recraft` skips it, and `build --publish` refuses when the built notes, rails, walls or crouches differ from the published package. Remove `final` only when the user asks to reopen the song.

## Open notes

### Under Control

- **Dec 14, reopened by the owner — Done offline, published.** For round 4's "repetitive, misses changes": the instrumental's beat-in at 2:40.48 now opens with a `twin_loop` (both hands on one looping rail, a shape no sung part uses) before the three free-hand step accents. The lead riff no longer runs four `yellow_swing`s: bar 84 (3:30.5) is a `disco_point` and bar 87 (3:38) two `butterfly`s; 10 tap accents on the old paths went. Strong hits 365/402 (90.8%), all 14 cues, peaks and the movement audit pass. `changes` still flags 0:37.5, 0:52.1 and the vocal return at 3:40.5. Not marked final; headset play pending.
- **Dec 14, second pass with `swap`.** Three stacks of one move went: bar 79 (3:18) throws out of the side circles (`side_throw`), the final hook's second rotation at bar 103 (4:18) is a `windmill_sway` with walls, and bar 109 (4:33) ends the last variation with `butterfly`s instead of a third seesaw flap. Strong hits 364/402 (90.6%), all cues pass, the audit is clear.

### POWER

- **Dec 14, reopened by the owner — Done offline, published.** The opening ran three `chop_rotation`s in five bars; bar 3 (0:09.5) is now a `side_throw`. Strong hits 118/131 (90.1%), all gates pass. **Lesson:** POWER sits on the edge of its gates (published 1.31 travel against the 1.3 phrase-led floor, 12.7% one-beat gaps against 12, reach 28.4 against 28, rail bend 0.25 against 0.25). Every other swap tried for bars 3, 5 and 7 (`b_boy_cross`, `windmill_sway`, `pendulum_sway`, `swoop_rotation`, `power_cross_punch` and `power_slam_sync`, among others) failed one of them. More variety here needs a broader rework that adds travel and curved rails, not single swaps. Not marked final; headset play pending.

### Be Alright

- **Dec 14, reopened by the owner — Done offline, published.** `changes` found 20 four-bar blocks that copy the first verse chain (`mellow_handoff`, `diagonal_turn`, `brass_sweep`, `stack_and_glide`, `bow_exchange`, `echo_step`) at bars 40–47, 113–119, 128–135 and 136–143. Bars 118 (2:46.7) and 141 (3:19.2) are now `yellow_swing`s; repeats fell to 16, strong hits 372/397 (93.7%). **Lesson for the system:** at 170 BPM, every other figure tried (`fist_pump`, `arm_circles`, `disco_point`, `scoop_pendulum`, `seesaw_flap`, `butterfly`, `double_windmill`, `hands_up_wave`) raised rail-speed or retrigger audit flags or hand jumps. Fast songs need half-time figure variants before their repeats can be broken properly. Not marked final; headset play pending.

### Save Me

- **Dec 14, reopened by the owner — Done offline, published.** Bars 32–38 played one chain twice (`double_cross`, `hip_sweep`, `offbeat_stride`) straight across the drum fill. Bar 34 (1:08) is now two `cross_punch`es on the fill, bar 36 a `seesaw_flap` pair and bar 37 a `pendulum_sway` with walls. Where the beat drops out (bar 88, 2:54), a `slow_wave` rail replaces the busy `compact_handoff`. A `vocal_ribbon` there straightened the rails below the 0.25 bend gate. Strong hits 296/328 (90.2%), the audit is clear. `changes` first missed both, because the song's moves start on a pickup (beat 2.56) just after those times; it now looks one beat further after a change and counts them. Not marked final; headset play pending.
- **Dec 14, `swap`.** The second of two bars of `seesaw_flap` pairs (bar 74, 2:26.4) is now `butterfly`s. Strong hits unchanged at 296/328.

### Only Be Me

- **Dec 14, reopened by the owner — Done offline, published.** `chop_rotation` made up 17 of 121 moves. The verse returns `side_stride` → two chops → `side_rebound` at bars 3, 7 and 14, and bars 44.3–46.1 chop four times in a row. Bar 14 beat 1 (1:33) is now a `double_windmill`. The `swap` command then moved bar 7 beat 1's accents with it and made it a `swoop_rotation` (1:21). The four-chop run at bar 45 takes no other figure without a flow problem, even with its accents cleared. Strong hits 285/316 (90.2%), the audit is clear. Not marked final; headset play pending.

### Dead Wrong Intro

- **Dec 14, reopened by the owner — Done offline, published with `swap`.** The chart leaned on rotations: 17 `double_windmill`s and 16 `chop_rotation`s in 115 moves. Bars 22–25 held six double windmills around one yellow swing, and bars 57–58 four in a row. Bar 25 beat 3 (1:06.8) is now a `windmill_sway` with walls, and bar 58 (2:31.6) a pair of `swoop_rotation`s. The thin break at bar 39 (1:42) opens on a `pendulum` instead of a third and fourth chop in a row. Also swapping its second half cost three accents and took packaged strong hits to 89.7%, so it stays a chop. Strong hits 280/311 (90.03%), the audit is clear. Not marked final; headset play pending.

### I Dare You

- **Dec 14, reopened by the owner — Done offline, published.** Less repetition in the closing pulse, which ran four `bass_pocket`s, two `stack_and_glide`s and the calm `suspended_wave`: bar 109 (3:25.8) is now one `twin_loop`, bar 111 a `pendulum_sway` and bar 113 a `wall_sway`, the song's fourth wall passage. The bright texture at 1:01 gets a `hands_up_wave` in place of a `bass_pocket`, which `changes` now counts as answered. Strong hits 307/338 (90.8%, was 91.7%); cues, peaks and the movement audit pass. `changes` still flags 0:31.9, 1:03.8, 2:05.8, 2:18.1 and the stop at 3:28.75. Not marked final; headset play pending.

## What we learned for every song

Each piece of feedback became a gate, a move or a tool, so new charts get it too. [Metric gates](docs/metrics.md) lists the current values.

| Feedback | What it showed | System change |
| --- | --- | --- |
| Too easy, small moves, hands in one place (Dec 8, Dec 9) | Audit speed caps of 2.9/3.2 units/s and compact "comfort" moves had shrunk every chart | Caps raised to the references' 4.6 (reach) and 5.5 (rails). Size, travel and opening gates calibrated on 26 reference charts |
| Straight rails (Dec 9) | Dragostea's rails bounce on the beat | Timeline `bounce` bends every rail of half a beat or more into scoops |
| GOOBA's HUH | A standout sound needs a target that looks different | Standout-peak gate; peak moves `sky_burst`, `floor_slam`, `punch_rise`, `side_land` |
| Double windmill and rotations missing | The references' signature figures were absent | `double_windmill`, `chop_rotation`, `swoop_rotation`, `pendulum`, `scoop_pendulum`, `pendulum_roll`. Two rotation runs and a pendulum swing are required |
| "Too easy" dodges | A chanted word can swing the body | `dodge` cues |
| Pairs and flow, not dance (GOOBA) | Close two-hand pairs with no rails read as flow | Plain pairs at most 9%, figures at least 15% (house rule above the references' median of 9%). Figure moves added |
| Crooked flips (Yale Yale), crooked windmills (Water) | Stacked hands must swap in one column | `straightenFlips`, four moves removed, a close-hands check on every move |
| Targets on one spot, only the rail moves (Yale Yale) | A rail figure without targets at its peaks can't be missed | Same-spot gate at most 3%, `chain()` |
| A held yellow rail is an easy break (GOOBA) | Use it only where the music rests | Rail-only gate at most 10% |
| Few yellow targets | We had 0.2–2.5%, the references 5.8% | Yellow gate at least 4%, `yellow_swing` |
| Row of taps with rails going out (Beggin', Under Control) | There must be alternation | `hip_lift` removed |
| Sung syllables and significant beats need targets (Beggin', Yale Yale) | Most missed strong hits fell on the "&" | Strong-hit gate at 75%, joined cues, high-chant cues |
| Every song starts slow | Not every intro should be a lull. `sweep_exchange` had opened 10 of 13 charts | Loud openings get figures in the first 16 s, using the moves other songs open with least |
| Short songs should feel more intense | | Songs of 2:30 or less aim for a 25% figure share |
| The Last Ride should feel gangster | A song's theme can pick the figures | `figurePool`, `figureGoal`, the car moves |
| A liked song shouldn't be pushed away by a gate | | `gateWaivers` per timeline, not weaker gates |
| A spot felt impossible (Yale Yale) | The physical measures were all in range. The problem was a sudden change of pattern inside a flowing figure | Answer a peak inside a figure by pushing the figure's own targets to the extremes (`amplify_peak`), not by inserting a different shape |
| Repetitive, misses the changes (Under Control) | A new move name every bar doesn't feel varied when the formula repeats | `music_changes.py` compares move families and rendered choreography and flags local audio changes |
| The Whine Dat build-up doesn't match | Build-ups follow one calm template | Review the snare roll, kick burst, vocal stop and drop as distinct phrases |
| Finalized songs must not change (Too Easy) | | `final` field, recraft skip, publish guard |

**What the user liked, so keep it:**

- the windmills, the pendulum ("both left, bottom, right, bottom, left"), and the windmill sway between walls;
- the fist pump;
- the yellow BEG targets and the hands-up chant;
- Too Easy's dodges;
- difficulty. "I like them being difficult": don't lower it while cleaning up.

**Ignore:** the game's own song "Tonight" as a reference.

## Packages, cover and mapper

- A broken package still shows in the song list with its cover, but does not start. The Ogg zip entry's `external_attr` must be `0x81B60000`; diff new packages against a game-confirmed one in `data/known-good/` down to the zip attributes (`python -m mastersynth diff`).
- The cover is named after the song, with the same attributes as the Ogg.
- **Open:** the song page says "Mapped by Grumbo", but the headset's song list may still show the cached "Codex". A renamed byte-identical copy still showed Codex, so the cache is not keyed by file name. Every package carries Grumbo; the next install shows whether the cache clears.
