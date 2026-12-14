# Song corrections

Every piece of headset feedback so far, what we learned from it, and what is still open, song by song. [AGENTS.md](AGENTS.md) holds the rules and gates that came out of this feedback. This file keeps the history behind them and the open corrections. Read a song's section before reworking it, and add new feedback at the top of that section as **date, round: timestamp → what it felt like → change to try**.

- **Done** means built and passing the offline checks.
- **Played** means confirmed on the headset.
- **Open** means not done yet.

Only headset play confirms a change.

## Status

| Song | ID | State | Open corrections |
| --- | --- | --- | --- |
| Too Easy | `zOVkU-P3SyA` | **Final** (2026-12-09) | None. Never change it again. |
| Beggin' | `zrFI2gJSuwA` | Reopened and rebuilt (2026-12-10) | Headset check for the late hook rebound and yellow vocal accents |
| BLKKK SKKKN HEAD | `q604eed4ad0` | Reopened and rebuilt (2026-12-10) | Headset check for the chorus accents and late offbeat swing |
| Yale Yale | `mHodVJy4eXQ` | Reopened and rebuilt (2026-12-10) | Headset check for the bridge offbeats and opening chant |
| Hustlin' Pirates | `HBr8N-MyU_w` | **Final** (2026-12-09) | Headset check for the final brass slash |
| GOOBA | `pPw_izFr5PA` | Reopened and rebuilt (2026-12-10) | Headset check for the late crossing rail and earlier kick answers |
| POWER | `L53gjP-TtGE` | Reworked and published (2026-12-11) | Headset check for the opening leans, title return and late drop |
| I Dare You | `tK1k3IYmlUE` | Reopened (2026-12-10) | Review the full chart for musical fit and variety, including the two previously varied passages |
| Under Control | `E2oArmXzPfo` | Reworked and published | Headset check for vocal and instrumental contrast |
| The Last Ride | `6xoB4ZiKKn0` | **Dropped** | None. The user is deleting it because they don't care for the song, not because of its dance |
| Whine Dat | `vLim2Uxn5DM` | Reworked and published | Headset check for the first build-up and drop |
| Water | `6IePXKswTmU` | Reopened and rebuilt (2026-12-10) | Headset check for the two mirrored pickups and straight windmills |
| Money For Nothing | `vHbnvS3Dxk8` | **Dropped** | None. Same reason as The Last Ride |
| Only Be Me | `DkWqeSZYl1c` | No song-specific feedback | Only system-wide feedback applies |

A **final** timeline carries `"final": {"date", "reason"}`. `recraft.py` skips it, and `build_dance.py --publish` refuses when the built notes, rails, walls or crouches differ from the published package. Remove `final` only when the user asks to reopen the song.

## Feedback rounds

The rounds are in the order the user played them. All dates are 2026.

- **Dec 8: Codex's first charts.** "Insanely boring", "we never really swap left and right", "basically having left and right arm same place and you win". The user asked for moves like Dragostea's, with walls and nodes coming left and right so the body sways, and for Stronger's quick up/down and left/right rotations. The packages also would not start in the game (see [Packages](#packages-cover-and-mapper)).
- **Dropped:** The Last Ride and Money For Nothing (2026-12-09). The user doesn't care for those songs; their dances were not the problem.
- **Dec 9, start.** The user played the existing charts and asked for system fixes: harder, bigger moves, bouncing rails, a target on GOOBA's HUH, wall dodges on Too Easy's "easy" chant, the double windmill and rotations, yellow targets, Grumbo as the mapper, and the cover in the song list. "Rework all 13 songs." Too Easy and Water: "I like it, clean it up."
- **Round 1:** GOOBA and Yale Yale after the first recraft.
- **Round 2:** Yale Yale's ending, Hustlin' Pirates, GOOBA and Too Easy.
- **Round 3:** Water, The Last Ride, Beggin', Under Control, the openings, Yale Yale's chant.
- **Round 4:** the fourth build. Five songs are to be finalized, and there is new feedback on Under Control, The Last Ride and Whine Dat.

---

## Too Easy (`zOVkU-P3SyA`), final

- **Dec 9, start:** "When it says 'easy, easy, easy…' it kinda suits the left right fast paced wall dodges, kinda like Dragostea." → Done and played: `dodge` cues, with a side wall and a target on the open side for each "easy".
- **Dec 9, start:** "Actually fun to play, even though it is kinda easy and simple, I like it. Not that we should base the whole system on this song." → Cleanups only.
- **Round 2:** "Yes, it was really nice."
- **Round 4:** finalized, "should not be changed again". → Done: `final` is set.
- **One change since the played build:** the crooked `compact_roll` windmills at 1:07.7 and 1:38.2 became `double_windmill` when the crooked moves were removed from the library.
- **Waivers:** the plain-pair, figure and yellow gates, because the user liked it as it is.

## Too Easy (V2), separate Master export

- **Dec 10, separate version.** The original final timeline, preview, and export match their previous bytes. V2 uses the same prepared recording and cover. Its internal title is **Too Easy (V2)**.
- **Opening and first hook.** The sampled pickup at 0:03.183–0:04.380 opens high on the right, scoops low on the left, and travels across the body. The thinner beat at 0:41.585 gets staggered low and high replies before the joined landing at 0:43.661.
- **Echoes and return.** The three rising dodges at 0:57.285–0:58.380 and 2:07.105–2:08.195 retain their checked contacts and opposite leads. The first approach sweeps together with the left hand lower. The return lets the left hand curl high over the right-hand scoop. The final hook at 1:53.477 starts with a left lead, then switches to crossing punches around 2:00–2:02.
- **Checks.** Strong-hit coverage rose from 128/166 (77.1%) to 153/166 (92.2%) and retained every covered strong hit from the original. Figures cover 39.2% of the chart, up from 15.1%. The 21 cues and every export gate pass without waivers. Browser comparison ran at 1× with hand paths and hit clicks. Direct listening confirmation, game import, and headset play are pending.
- **Dec 11 release.** The catalog audit measured 151/164 (92.07%) on the exact packaged ticks. [V2 timeline](Chart%20Prep/dance/zOVkU-P3SyA-v2.timeline.json) · [V2 package in Songs](Songs/Connor%20Price%20%26%20Nic%20D%20-%20Too%20Easy%20%28V2%20Master%29.synth)

## Beggin' (`zrFI2gJSuwA`), reopened

- **Dec 11, catalog release.** Strong-hit coverage reached 336/371 (90.57%). The right hand replies after joined vocals at 0:33.234 and 3:12.308. The hands trade the final drum replies at 3:27.189 and 3:28.122. All 40 joined vocals and earlier covered strong hits remain. All 53 cues and 19 standout peaks pass on exported ticks.

- **Dec 10, reopened.** Strong-hit coverage rose from 281/371 (75.7%) to 304/371 (81.9%). The late hook opens out at 3:04.865 with a right-hand offbeat, a left-hand answer, and a paired rebound at 3:07.654 before the next joined vocal. All 40 yellow BEG targets and the three reaching rails from Dec 9 remain. The export passes all 49 musical cues and the movement audit. Previewed against the prepared recording at 1×. Game import and headset play are pending.

- **Dec 9, final pass — Done.** Added or reshaped reaching rails at 0:34.405, 1:18.591 and 2:25.568. The recurring midrange attacks and the 40 existing joined BEG cues guided the placement. All 40 cues pass on the export. Density remains 5.50 targets/s, and the variety scan found no three-bar run of one gesture. Check the sung phrasing at song speed in the headset.

- **Dec 9, start:** "Can be made a bit harder, a bit more distance sometimes between nodes and more clear moves sometimes… it is not really that bad as in the beginning."
- **Round 3:** "This boring move at about 3 min and 05 secs left that is the straight nodes." → Done: `hip_lift` was removed from the library. It tapped a row of low targets while its rails scooped out, with no alternation.
- **Round 3:** "It should be more clear some nodes on the B of Beggin when they sing that node, and in general match the song more." → Done: each of the 40 sung "beg"s gets a yellow joined target (`"shape": "joined"` cues). The two that are also standout peaks are lifted high: 1:27.9 at grid (2, 5) and 3:23.3 at (0, 4).
- **Round 4:** the BEG targets and the density: "Yes yes."
  - Beggin' went from 4.10 to 5.50 targets per second in that build, and the user is happy with it.
## BLKKK SKKKN HEAD (`q604eed4ad0`), reopened

- **Dec 11, catalog release.** Strong-hit coverage reached 227/248 (91.53%). Joined targets land on the descending swing at 0:24.544, 0:26.390 and 1:21.719. The 0:43.751 joined accent rises above its neighbours. All stomp walls retain their timing. All nine cues and 16 standout peaks pass on exported ticks.

- **Dec 10, reopened — Done.** Strong-hit coverage rose from 187/248 (75.4%) to 206/248 (83.1%). The two closing yellow swings and their butterfly shift onto all 12 drum offbeats from 2:59.013 to 3:04.087. The 0:55 sustain scoop and 1:02.852 snare still use separate gestures. All stomp walls and all 16 measured standout windows keep their recovered placements. Five cues and the exported movement audit pass. The late figure has no rail shorter than one eighth beat. Previewed at 1×. Game import and headset play are pending.

- **Dec 9, final pass — Done.** Removed all 13 exported rail stubs and kept every stomp wall. Deepened the left scoop at 0:55.286 over the Chorus A sustain. Raised the 1:02.852 snare contact as Chorus B starts. The variety scan found intentional runs of stomp leans and yellow swings, plus the recurring chorus choreography. The new accents give the two chorus textures distinct gestures.

- **Dec 8:** one of the two songs to "hyperfocus" on with Under Control, after Codex's boring version.
- **Round 4:** make it final, "really nice and clean". Keep it difficult, and "give them a bit juice" if they feel too samey.
- **What we learned:** the fourth build's rail splits left 13 rails shorter than ⅛ beat. Two fell below the cutoff only after rounding. `recraft.drop_stubs()` now uses the exported tick lengths.

## Yale Yale (`mHodVJy4eXQ`), reopened

- **Dec 11, catalog release.** Strong-hit coverage reached 173/187 (92.51%). Alternating replies at 0:54.691 and 0:55.304 sit under and after the rail stack. Both hands land at 1:46.573, and the left hand picks up the drum at 1:59.344 under the held lead. All 11 cues and 12 standout peaks pass on exported ticks.

- **Dec 10, reopened.** Strong-hit coverage rose from 149/187 (79.7%) to 160/187 (85.6%). The four yellow swing targets at 1:21.410, 1:21.904, 1:22.383 and 1:22.862 now land on the offbeats. The last left reach comes in slightly to set up the next right-hand sweep. The opening dodges, high chant, pre-drop suspension and 1:42.188 flap remain. The export passes all seven musical cues and the movement audit. Previewed against the prepared recording at 1×. Game import and headset play are pending.

- **Dec 9, final pass — Done.** Published the 1:42.188 flap fix. At 2:07.326, the right hand rises and the left stays near its reset before the fist pump. Removed both rail stubs. The opening gets right, left and right dodges at 0:03.816, 0:05.735 and 0:08.885. The played high chant at 0:13.5 stays in place. The late yellow run opens into a broader arc around 1:54. The calm pre-drop keeps its suspension and marks three audible attacks at 1:28.654, 1:29.132 and 1:29.492.

- **Round 1:** "When the nodes flip top/bot/top/bot… it often feels more fun if they are cleanly rotated top and bottom above each other, right now they are often a bit off-shoot like a bit crooked." → Done: `straightenFlips` lines stacked flips up in one column. The crooked moves were removed.
- **Round 2:** "Near the end I don't like those where I have to do many nodes that are basically straight up same path if you ignore the small rails, they are a bit too easy." → Done: the same-spot gate (at most 3%), and `chain()` puts a target at every peak and bottom of a rail figure.
- **Round 2:** "The yellow left bottom right repeat: left and right could be a bit further apart." → Done: `yellow_swing` is wider.
- **Round 2:** "I kinda like the fist pump one."
- **Round 2:** "There is one where it basically just has rails going across fast that could be done more interestingly." → **Open:** the move was not identified. Ask for a timestamp if it is still there.
- **Round 2:** "We need more variety in general, more dance patterns." → Done for the system: new figure moves (listed in AGENTS.md) and recraft's figure passes. Yale Yale still has the least variety of the 13: 25 move kinds and 6 figure kinds.
- **Round 3:** "There should be some significant move to the 'When you call my name…' high chant that comes right after the first yale yales." → Done and played: `hands_up_wave` at bar −16 (0:13.5), with two high chant cues.
- **Round 4:** "The chant works." "There was a single weird spot in Yale Yale that felt kinda impossible." Keep the difficulty and finalize.
- **What we learned about the impossible spot:**
  - **By the numbers:** Yale Yale is inside the reference charts' range on every physical measure: acceleration, speed of both hands, crossing, closing speed, jump speed, turns, density, reach and swap pressure. Its busiest passages are the fist pumps, at about 16 direction changes per second.
  - **The most likely spot is 1:42.19.** A standout-peak answer there threw both hands out wide in the middle of a seesaw flap, which broke the flap's alternation. A sudden change of pattern feels impossible even when each reach is legal.
  - **Fix:** `recraft.amplify_peak` answers the peak with the flap's own targets, pushed to the extremes: left (−0.48, +0.55) and right (+0.27, −0.55). All gates pass on the published build.
  - If the impossible spot or the fast rail passage still feels wrong, capture its timestamp in the headset.

## Hustlin' Pirates (`HBr8N-MyU_w`), final

- **Dec 9, final pass — Done.** Added a higher left-hand slash at 2:03.285 on the last brass phrase. Added a 0:54.350 hit and two attacks at 1:32.300 and 1:33.213 in the beatless pickup. The long windmill-sway runs and all 62 wall segments carry over from round 4.

- **Dec 9, start:** "When it repeats 'hustlin' hustlin' hustlin'…' can we try some windmills that sway with left right walls for a while… see if that move is possible to dance and fun." → Done: the `windmill_sway` experiment.
- **Round 2:** "So much more fun." → Played. Follow-ups:
  - "At 55 secs left it did it without walls, which it should do." → Done: all six `windmill_sway` entries carry walls (0:37.4, 0:41.1, 0:48.4, 1:04.0, 1:35.5, 1:46.9).
  - "The hustlin' chant starts a bit earlier than what the nodes feel like." → Done: the sway starts with the chant (0:37.4).
  - "It is okay to do the windwall sequence a bit longer, it is a short song after all. Our short songs should feel more intense." → Done: longer runs. Songs of 2:30 or less aim for a 25% figure share.
- **Round 4:** "It is a fun workout." Finalize it with last touches.
## GOOBA (`pPw_izFr5PA`), reopened

- **Dec 10, reopened — Done.** Strong-hit coverage rose from 202/248 (81.5%) to 215/248 (86.7%). A right-left-right set of contacts at 2:02.122, 2:02.462 and 2:03.479 gives the late crossing rails their drum accents. The early kick answers, all 12 measured standout windows including the HUH, and all wall placements carry over. The export passes all three new cues and the movement audit. Previewed at 1×. Game import and headset play are pending.

- **Dec 9, final pass — Done.** Added four alternating kick answers from 0:11.249 to 0:13.275 along the open hand paths. Compared every standout-peak contact against round 4, including the HUH answer. All peak contact times and positions match.

- **Dec 9, start:** "It says 'dumb stupid, HUH'. That HUH feels like it should have a clear matching node, so the high points and low points of songs match." → Done and played: the standout-peak gate (`music_peaks.py`). A peak needs a target that stands out from its neighbours.
- **Round 1:** "Nice with windmills, they add variety with clean performed dance moves, but… plenty of two pair nodes very close to each other followed up by plenty more pairs with close distance and short arm movement, those are not truly dance moves and more just flow." → Done: the figure and plain-pair gates, and the rail figures (`fist_pump`, `seesaw_flap`, `arm_circles`, …).
- **Round 2:** "Having just a yellow single rail for a while is very easy and should be used only if an easy break is needed and sparingly, same with just two long simple rails." → Done: the rail-only gate (at most 10% of the chart).
- **Round 2:** "The fist pump action could have some notes on peaks and bottoms so it is not just rail but more possible to fail." → Done: `chain()` targets.
- **Round 4:** "We should also finalize GOOBA, do last touches." The mirror on bar 7's `pendulum_sway` was cleared.

## POWER (`L53gjP-TtGE`), reworked and published

- **2026-12-11, exported tick follow-up — Done offline.** The low reply at 0:40.558 and the drum contact inside the arm circle at 0:49.498 make those moves match the rap rhythm. The right hand prepares the dodge on the drum near 0:57.464. The late slam now lands within 2 ms of 1:18.127. The current build covers 118/131 strong drum hits (90.08%) and passes all 16 cues, eight exported peaks and the hand-path audit. Headset play remains pending.
- **2026-12-11, full-chart follow-up — Done offline.** The opening windmill leans left then right at 0:03.298 and 0:04.077. The overhead restart cuts into a left chop at 0:38.208. The late slam rebounds left before the right-hand snap at 1:19.090, the crossed punches reset at 1:20.647, and the left scoop catches 1:23.016. Both sample stops leave room after their slashes. The export covers 115/131 strong drum hits (87.79%, up from 111/131), passes 13 cues and eight standout peaks, and clears the movement audit. Six browser excerpts ran at 1× with hand paths visible. Game import, direct listening and headset play are pending.
- **2026-12-10, full-chart pass:** Whole chart → “That Power song was a disappointment, no variety, no real cool moves, no real feeling of the song’s beats.” → rebuild the phrases around varied dance figures and the recording’s kick/snare hits, title calls, angular samples and vocal accents.
- **Done offline:** The opening mixes cross-punches, a floor slam and full rotations. The title hook returns with the upper hand reversed; the two sample calls use different leads and phrase endings; the vocal exclamations get opposite wall dodges. Targets now answer 80.2% of strong kick and snare hits.
- The 317-target package passes all 11 cue checks, eight standout peaks, source flow, the exported movement audit and the short-song challenge passages. The full-chart rewrite is published; headset play remains pending.

## Under Control (`E2oArmXzPfo`), reworked

- **Dec 11, catalog follow-up — Done offline.** The left replies at 1:06.105 and 1:06.404 under the chorus rail, then at 1:26.404 and 1:27.027 under the synth. Lower-priority subdivisions leave space between these drum phrases. All three cross-and-duck returns keep their wall timing. The current export covers 372/402 strong drum hits (92.54%) while retaining all 322 previously covered attacks. All 14 cues, exported peaks, and movement checks pass. Headset play remains pending.
- **Dec 10, Agent 1 pass — Done.** Raised strong-hit coverage from 305/402 (75.9%) to 322/402 (80.1%). The midrange entrance climbs at 0:52.110, the low drum answers at 1:29.527 and the solo pickup lifts at 3:35.156. The vocal return opens into separate parts at 3:41.098. The three cross-and-duck returns and their wall placements carry over. All three original upper synth cues pass. The exported movement audit is clear. Game import and headset play are pending.

- **Dec 9, correction pass — Done.** The second hook gets a looped pickup near 1:58. The final hook keeps the double cross and duck, climbs into the pickup near 3:58 and exits through a rail rebound. At 2:40 and 3:00, a rail rebound and a brass sweep give the instrumental its own motion. The lead riff at 3:35 and the vocal return at 3:40 split the five-bar yellow run into distinct shapes. Added percussion contacts at 1:05.780, 1:29.370, 3:09.990 and 3:19.630. Travel is 1.62 units/s versus 1.66 in round 4. All challenge, cue and package gates pass.
- **Review tool — Done.** `music_changes.py` compares move families and rendered height, density and obstacles. It flags local midrange entries, drum fills and stops as audio candidates. At song speed, review the candidates near 0:52.11 and 1:29.91 and the vocal return at 3:40.48. The heuristic still flags those three for review.

- **Dec 8:** the user's own copy was the only package that started in the game. It became the reference for the package format.
- **Round 3:** "With 4 min 12 secs left there is a sequence of nodes in a row with some rails going out, remove that move, it is too simple, there should at least be some kind of alternation." → Done: `hip_lift` was removed.
- **Round 4:** "Cool, but kinda repetitive and sometimes lacks some of the more significant changes in voice, beats and feeling. I like its difficulty." → See the correction pass above.
- **What we learned (first pass of `Chart Prep/music_changes.py`):**
  - After the drums enter at 0:18, the mix stays at about the same loudness until 4:38 (bar loudness 0.50–0.59). The changes are in the voice and the texture, not the volume.
  - The 4-bar novelty check found 7 section changes. All of them count as "answered", because the chart starts a move it hasn't used in the last four bars at almost every bar. No four-bar block repeats another move for move.
  - So the repetition is not copied bars. It comes from the formula:
    - Hook 2 (1:58) and the final hook (3:58) open with the same chain: `side_circle`, `peak_lift`, a windmill, `double_cross`, `upper_hook_return`.
    - Each duck-and-step section (1:08, 2:08, 4:08) opens with `duck_step`.
  - The density doesn't follow the voice:
    - The instrumental at 2:38–3:08 is among the densest passages, with 41–64 targets per 4 bars.
    - The lead riff at 3:28–3:38 has 19, all from `yellow_swing`. About five yellow swings run back to back from 3:20 to 3:40 because the yellow pass placed them in pairs.
  - The stretches with the voice out (1:18–1:48 and 2:38–3:08) get the same kinds of moves as the sung ones.
- **Mapper:** see [Packages](#packages-cover-and-mapper).

## The Last Ride (`6xoB4ZiKKn0`), dropped

- Dropped by the user on 2026-12-09 because they don't care for the song, not because of its dance. Its moves stay in the library: the car moves `window_arm`, `finger_guns`, `b_boy_cross` and `steering_wheel`, and the `figurePool` / `figureGoal` idea, can serve other songs. The notes below are kept as lessons.

- **Round 3:** "Should be muuuuch harder and also make one feel like one is waving a gun out the window of a car or something, like some more gangster moves." → Done: four car moves (`window_arm`, `finger_guns`, `b_boy_cross`, `steering_wheel`), its own `figurePool`, and `figureGoal` 50.
- **Round 4:** "It can be harder." → Superseded by the decision to drop the song.
- **What we learned:**
  - It has 3.98 targets per second.
  - Its hands travel 1.59 units per second, the lowest of the 13.
  - The average gap between the hands is 0.549, close to its limit.
  - Figures make up 50% of it.
  - So it is busy with figures, but each one travels little.
- **Changes to try:**
  - Raise `figureGoal` to about 65.
  - Make it larger with `stretch` or `widen`.
  - Add more travel in the same direction, such as the car window sweeping across.
  - Add walls and dodges on the hard-hitting lines.
  - Keep the hand gap and the hard-spot checks in range.

## Whine Dat (`vLim2Uxn5DM`), reworked

- **Dec 9, correction pass — Done.** Replaced the first suspended buildup with rising, alternating snare hits. Four sixteenth-note targets at 0:36.293–0:36.654 lead into a joined target on the recorded 0:36.771 call. Two single-hand answers shape the space before the existing low two-hand drop at 0:38.198, followed by the side lean and windmill. The packaged cue check passes all six new cues.
- **Build-up review — Done for this batch.** Scanned active charts for the shared suspension-to-lift template. Yale Yale's later pickup has three new attacks over its retained suspension. Hustlin' Pirates has two new targets on its rising pickup, where the band scan finds voice and no comparably strong kick or snare. Only Be Me has no matches for the template.

- **Round 4:** "There is a first build up where it says Whine dat! and then some drums that are significant, I feel like we don't fully match the song's vibe." → See the correction pass above.
- **What we learned from the onset table** (confirm by ear):
  - The build-up is bars 12–15 (0:30.6–0:38.2), with a snare roll on every half beat.
  - At 0:36.30 four kicks hit on sixteenths. Their strength (1.6, 1.0, 1.1, 0.9) is the strongest kick burst of the build.
  - At 0:36.77 the mix drops out (loudness 0.28) and the voice band spikes (1.7). This is most likely the "Whine dat!" call in the stop. More voice hits follow at 0:37.6 and 0:37.97.
  - The drop lands at 0:38.20 with the section's strongest kicks (2.4, then 2.2).
- **What round 4 did:**
  - The build is calm and rail-led: `vocal_ribbon` (bar 13), `suspended_wave` (bar 14), then `side_lift` (bar 15, a slow lift from a close low pair).
  - The four-kick burst gets one pair at 0:36.30.
  - The call at 0:36.77 gets no target.
  - The drop opens with a yellow peak target at 0:38.20, then `hip_sweep`.
- **System finding:** the same calm `suspended_wave` → `side_lift` pair, with identical targets, comes before a drop in Whine Dat (bar 14), Yale Yale (bar 22) and Hustlin' Pirates (bar 29). The build-ups follow a template, not their songs. Check every build against its music, especially the snare rolls, kick bursts and stops.

## Water (`6IePXKswTmU`), reopened

- **Dec 10, reopened.** Strong-hit coverage rose from 86/167 (51.5%) to 140/167 (83.8%). The side-step pickups at 0:59.984 and 2:26.542 and the crossed pickups at 1:07.856 and 2:34.414 mirror each other on the drum attacks. New contacts follow the existing paths through the rail phrases, and the 0:50.795 snare fix and straight windmills carry over. Figures cover 20.05% and rail-only windows fell from 14.40% to 9.69%. The strong-hit, figure and rail-only waivers are cleared. The plain-pair and yellow waivers keep the played pair steps and separate hand routes. The export passes all ten musical cues and the movement audit. Previewed against the prepared recording at 1×. Game import and headset play are pending.

- **Dec 9, final pass — Done.** Retimed a left target from 0:50.779 to 0:50.794 for the snare at 0:50.795. Package comparison found one target changed. The choreography, waivers and straight windmills carry over from round 4. Their musical fit is pending headset confirmation.

- **Dec 9, start:** "Same with Water as Too Easy, I like it, clean it up."
- **Round 3:** "I don't like those windmills that are not directly bottom top and are crooked." The user then said: "All those crooked windmills, remove that move from our library." → Done: `shoulder_roll`, `shoulder_roll_trip`, `center_propeller` and `compact_roll` were removed and replaced.
- **Prior waivers:** plain pairs, figures, yellow targets, rail-only windows and strong hits.
- Not replayed since then.
- **Round 4:** "We should also cleanup Water and finalize it." → See the final pass above.

## I Dare You (`tK1k3IYmlUE`), reopened

- **Dec 11, catalog follow-up — Done offline.** The swing answers on opposite sides at 0:57.913 and 0:58.866. A right-left-right drum reply at 1:47.670–1:48.863 gives the quieter handoff a distinct shape. The existing vocal arcs, bridge and obstacles carry over. The export retains all 287 previously covered hits and adds 23 (91.72%). All 16 cues, 20 exported peaks, and movement checks pass. Headset play remains pending.
- **Dec 10:** The user reopened I Dare You for the choreography review. The Dec 9 export is the comparison build.
- **Dec 9, correction pass — Done.** Broke the two three-bar yellow runs with a scoop pendulum near 0:55.8 and a bow exchange near 2:53.9. Added two exposures of the backbeat at 0:16.970 and 0:52.430. Travel is 1.82 units/s versus 1.83 in round 4, and the variety scan finds no three-bar run of one gesture.

- **Round 4:** "I Dare You is also cool, and should be made a bit less repetitive and then also finalized, so final touch-ups." → See the Dec 9 correction pass.
- Already done: its `cross_punch` at bars 26 and 86 became `seesaw_flap`, because the hands passed too close.

## Money For Nothing (`vHbnvS3Dxk8`), dropped

- Dropped by the user on 2026-12-09 because they don't care for the song, not because of its dance. Its moves stay in the library.

## Only Be Me (`DkWqeSZYl1c`)

- No song-specific feedback.

---

## Packages, cover and mapper

- **Dec 8, "none of them worked":** a broken package still shows in the song list with its cover, but does not start. The cause was the Ogg zip entry's `external_attr`, which must be `0x81B60000` like the user's working Under Control. It was not the JSON key order, which was blamed first.
  - Diff new packages against a game-confirmed one, down to the zip attributes.
- **Testing rounds:** at most 4 files, each testing one thing, with what each result would mean. Report exactly what the user tested. They once tested only 2 of 3 files.
- **The cover in the list:** the cover was renamed after the song, with the same attributes as the Ogg.
  - In round 4 the list showed the art (our reading of "it says codex on list and the art").
- **"Mapped by Grumbo":**
  - The song page says Grumbo, but the list still says Codex.
  - A byte-identical copy under a file name the headset had never seen (`Headset test/Sebastian Gampl - Under Control (Grumbo).synth`) still says Codex in the list. So the list's cache is not keyed by file name.
  - **Dec 9 — Test package ready.** `Headset test/Mapper encoding/Sebastian Gampl - Under Control (UTF-16 mapper test).synth` re-encodes `track.data.json` from the exact tested Grumbo copy. Its decoded metadata and the other members match the control. Reimport the UTF-16 file by itself and check the mapper on the list and the song page. Record both readings and whether the file starts.

---

## What we learned for every song

Each piece of feedback became a gate, a move or a tool, so new charts get it too. AGENTS.md lists the current values.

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

## Validation and hand-over

- Nine changed packages passed all applicable publish gates, cue checks and the packaged movement audit. `review_tools/checkpackages.py` passed on all 14 packages in `Songs/`. Seven timelines were marked final after publishing.
- The workflow and final-guard suites passed 50 tests, including regressions for detaching a contact, amplifying a peak, dropping stubs at exported tick lengths, and comparing move families. The move library passed its 102-move baseline self-check.
- The browser preview loaded the chart, audio and bookmarks for all nine songs. Automated playback at 1× confirmed the animation clock followed the audio through the changed excerpts. Cue placement used the prepared Ogg's onset and band analysis. Audition and headset play are pending.
- The pre-correction packages and timelines are in `history.zip` under `revisions/song-corrections-2026-12-09/before/`. The two dropped songs still have local files. Their removal and any related cleanup belong to the separate deletion noted above.
- The published corrections and the mapper variant await headset confirmation.

**Rules for future batches:**

- Codex is preparing 15 new songs with the same tools (`Plans/Cue-First Master Choreography.md`, `upcoming.json`). Its first new timeline is `rPTLckV6caA`. Before running `recraft.py` or writing `history.zip`, check that no Codex recraft or publish is running.
- Edit shared files with exact-match edits.
- Publish only the songs that changed, then run `review_tools/checkpackages.py`. It checks the entries, the song-named cover, the `0x81B60000` attributes, Grumbo, and that only Master is populated.

**Steps to finalize one song** (run from `Chart Prep`, with `.venv/Scripts/python.exe`):

Finalizing means **making the targets truly match the music, with small corrections only**. Keep the moves, their difficulty and the choreography the user played.

- **Allowed:**
  - moving a target onto the audible attack;
  - adding a tap accent on a missed kick, snare or sung syllable, on the free hand's existing path;
  - splitting a rail onto a hit;
  - answering a peak with the running figure's own targets (`amplify_peak`);
  - fixing a target that sits on silence.
- **Not allowed:** swapping whole sections or adding new figure passes.
- **Inputs:**
  - the missed strong hits (`music_peaks.hit_coverage(notes, hits, missed)`);
  - the onset columns of `build_dance.py <id> --check-only --bars A B --cues`, which print kick, bass, voice, snare and hat beside the targets;
  - `analysis/<id>-bars.txt`.
- **Check timing:** a cue's target within 25 ms, a strong hit within 50 ms.
- **How to listen:** play the changed phrase in `dance_preview.py` at song speed, then compare it with the phrases before and after.

1. `review_tools/spikes.py <id>` lists the hardest spots against the reference ranges.
2. `review_tools/barview.py <id> <first bar> <last bar>` shows the moves, accents, walls and rendered targets of those bars.
3. `music_changes.py <id>` shows the music changes and repeated four-bar blocks. Look up the onset tabs in `analysis/<id>-bars.txt`.
4. Edit the timeline, then run `build_dance.py <id> --check-only --bars A B --cues`.
   - If a peak answer breaks a figure, use `review_tools/reamplify.py <id> <seconds…>` to swap it for amplified figure targets.
   - Run `drop_stubs` with a small driver like `reamplify.py`.
5. Run `build_dance.py <id> --publish`, then `review_tools/checkpackages.py`.
6. Run `review_tools/mark_final.py <id> "<reason>"`. Do this only after publishing.
7. Add a line to this file.

**Tools in `Chart Prep/review_tools/`:** analysis scripts from this session, copied out of a temporary folder.

| Script | Use |
| --- | --- |
| `spikes.py`, `hardscan.py`, `effort.py` | Hard-spot scans |
| `structscan.py`, `swapscan.py`, `densescan.py` | Structure, swap and density scans |
| `songstats.py id=path …` | Played-vs-current stats |
| `barview.py` | Moves and targets bar by bar |
| `reamplify.py` | Swap a peak answer for amplified figure targets |
| `mark_final.py` | Mark a song final |
| `checkpackages.py`, `zipattrs.py` | Package checks |

The rest are one-off calibration and diagnosis scripts from the gate work, kept for reference. They expect to run from `Chart Prep` and import the live modules there.

## Reopened chart headset rounds (2026-12-10)

The five copies in these two folders match the current packages in `Songs/`. Use these dated rounds for the reopened charts. Game import, direct listening confirmation and headset play are pending.

| Folder | Song | What to check |
| --- | --- | --- |
| `Headset test/2026-12-10 Reopened - Round 1` | BLKKK SKKKN HEAD | Contrast the rising sustain at 0:55.577 with the 1:02.852 snare. Replay the offbeat swings and butterfly at 2:59–3:04. |
| Round 1 | Beggin' | Check the first chorus reach at 0:34–0:35 and the late hook rebound at 3:04.865–3:07.654. |
| Round 1 | Yale Yale | Check the 0:13.5 chant, then the bridge offbeats at 1:21.410–1:22.862 and the sweep that follows. |
| `Headset test/2026-12-10 Reopened - Round 2` | GOOBA | Compare the existing 0:11–0:13 kick answers with the new crossing-rail contacts at 2:02.122–2:03.479. |
| Round 2 | Water | Compare the mirrored steps at 0:59.984 and 2:26.542 and the crossed pickups at 1:07.856 and 2:34.414. |

## Headset rounds ready

Each folder contains the listed copies from `Songs/`. Record the files actually played and the timestamp of any issue.

| Local folder | Song | Purpose |
| --- | --- | --- |
| `Headset test/Corrections - Round 1` | Yale Yale | Check whether the spots at 1:42.19 and 2:07.33 flow into the next move |
| Round 1 | Under Control | Check whether the instrumental and vocal return around 2:40 and 3:40 feel distinct |
| Round 1 | Whine Dat | Check the first build, call and drop at 0:32–0:40 |
| Round 1 | Beggin' | Check the reach after the BEGs in the first chorus at 0:34–0:35 |
| `Headset test/Corrections - Round 2` | BLKKK SKKKN HEAD | Check the contrast between the sustain and snare choruses at 0:55 and 1:03 |
| Round 2 | Hustlin' Pirates | Check the left-hand brass slash at 2:03.285 |
| Round 2 | GOOBA | Check the new kick answers around 0:11–0:13 |
| Round 2 | I Dare You | Check the new arm paths around 0:56 and 2:54 |
| `Headset test/Corrections - Round 3` | Water | Check the straight windmills around 1:05 and 1:27 |
| `Headset test/Mapper encoding` | Under Control UTF-16 | Check the list mapper against the earlier UTF-8 result |

Use the mapper file as a separate import. Both Under Control test files carry the same song metadata, and the song list may use that metadata to identify the song.

## Coverage and phrase-contrast rollout · 2026-12-10

The owner chose the Shooting Superstars Breakbeat version and approved offline release. Six beat-led charts gained kick and snare coverage. Under Control, I Dare You, Be Alright and Move Me received smaller phrasing changes. The [rollout record](Plans/Master%20Chart%20Quality%20and%2080%20Percent%20Coverage.md#installed-rollout--2026-12-10) has the exact packages, timestamps and verification.

## Remaining catalog choreography · 2026-12-10

The follow-on pass reviewed the 23 catalog charts outside the first rollout. It revised 16 songs, adding 175 covered attacks while keeping their checked cues. It retained the two protected finals, the three acoustic charts, Girls Like and Freestylo. See the [catalog review](Plans/Master%20Catalog%20Choreography%20Pass.md) for the per-song changes and package hashes.
