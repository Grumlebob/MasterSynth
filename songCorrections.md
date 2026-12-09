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
| Beggin' | `zrFI2gJSuwA` | Finalizing | Cleanup, an iconic chorus moment, a variety check, then mark it final |
| BLKKK SKKKN HEAD | `q604eed4ad0` | Finalizing | Remove 13 rail stubs, iconic moments, a variety check, then mark it final |
| Yale Yale | `mHodVJy4eXQ` | Finalizing | The fix for the "impossible" spot is in the source but not published. One more burst to check, two rail stubs, variety, the opening chant, then mark it final |
| Hustlin' Pirates | `HBr8N-MyU_w` | Finalizing | Last touches, a pirate moment, then mark it final |
| GOOBA | `pPw_izFr5PA` | Finalizing | Last touches (keep the HUH answer), then mark it final |
| I Dare You | `tK1k3IYmlUE` | Finalizing | Less repetitive, final touch-ups, then mark it final |
| Under Control | `E2oArmXzPfo` | Rework | Less repetitive, follow the changes in voice, beat and feeling, keep the difficulty |
| The Last Ride | `6xoB4ZiKKn0` | **Dropped** | None. The user is deleting it because they don't care for the song, not because of its dance |
| Whine Dat | `vLim2Uxn5DM` | Rework | Match the first build-up, the "Whine dat!" call and the drums after it |
| Water | `6IePXKswTmU` | Finalizing | Cleanup only (keep the choreography), then mark it final |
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

## Beggin' (`zrFI2gJSuwA`), finalizing

- **Dec 9, start:** "Can be made a bit harder, a bit more distance sometimes between nodes and more clear moves sometimes… it is not really that bad as in the beginning."
- **Round 3:** "This boring move at about 3 min and 05 secs left that is the straight nodes." → Done: `hip_lift` was removed from the library. It tapped a row of low targets while its rails scooped out, with no alternation.
- **Round 3:** "It should be more clear some nodes on the B of Beggin when they sing that node, and in general match the song more." → Done: each of the 40 sung "beg"s gets a yellow joined target (`"shape": "joined"` cues). The two that are also standout peaks are lifted high: 1:27.9 at grid (2, 5) and 3:23.3 at (0, 4).
- **Round 4:** the BEG targets and the density: "Yes yes."
  - Beggin' went from 4.10 to 5.50 targets per second in that build, and the user is happy with it.
- **Open for the final pass:**
  - Clean up the chart.
  - Find an iconic moment: "Put your loving hand out, baby/darling" right after the BEGs in each chorus line could get a reaching move, with a hand held out on a rail. This needs a timing check by ear or vocal-band analysis.
  - Check variety.
  - Mark it final.

## BLKKK SKKKN HEAD (`q604eed4ad0`), finalizing

- **Dec 8:** one of the two songs to "hyperfocus" on with Under Control, after Codex's boring version.
- **Round 4:** make it final, "really nice and clean". Keep it difficult, and "give them a bit juice" if they feel too samey.
- **What we learned:** the fourth build's recraft split 19 rails onto strong hits and added a `yellow_swing`. The splits left 13 rail stubs (rails shorter than ⅛ beat), which only add clutter. `recraft.drop_stubs()` removes them, but it has not been applied yet.
- **Open for the final pass:**
  - Remove the stubs.
  - Look for iconic moments: the screams, the heavy breathing, the sustained noise of Chorus A (0:55.3), the triplet snare of Chorus B (1:02.7). Its stomp walls work, so keep them.
  - Check variety.
  - Mark it final.

## Yale Yale (`mHodVJy4eXQ`), finalizing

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
  - **Fix (done in the source, not published):** `recraft.amplify_peak` answers the peak with the flap's own targets, pushed to the extremes: left (−0.48, +0.55) and right (+0.27, −0.55). All gates still pass.
  - **Open:** a second burst at 2:07.33, between a `seesaw_flap` and a `fist_pump`, could not be amplified cleanly and is still there. Check whether it reads the same way.
  - If the impossible spot was somewhere else, ask the user for a timestamp.
- **Open for the final pass:**
  - Remove the two rail stubs (0:59.65 and 2:18.93).
  - Add variety where the same gesture runs on.
  - Replace the calm pre-drop formula at bar 22 (1:25.6) if the music asks for more (see [Whine Dat](#whine-dat-vlim2uxn5dm-rework)).
  - Find an iconic moment: the first "yale yale" chant (bars −22 to −17, 0:01.9–0:13.5) could get Too Easy-style dodges. This needs the syllable times.
  - Publish, then mark it final.

## Hustlin' Pirates (`HBr8N-MyU_w`), finalizing

- **Dec 9, start:** "When it repeats 'hustlin' hustlin' hustlin'…' can we try some windmills that sway with left right walls for a while… see if that move is possible to dance and fun." → Done: the `windmill_sway` experiment.
- **Round 2:** "So much more fun." → Played. Follow-ups:
  - "At 55 secs left it did it without walls, which it should do." → Done: all six `windmill_sway` entries carry walls (0:37.4, 0:41.1, 0:48.4, 1:04.0, 1:35.5, 1:46.9).
  - "The hustlin' chant starts a bit earlier than what the nodes feel like." → Done: the sway starts with the chant (0:37.4).
  - "It is okay to do the windwall sequence a bit longer, it is a short song after all. Our short songs should feel more intense." → Done: longer runs. Songs of 2:30 or less aim for a 25% figure share.
- **Round 4:** "It is a fun workout." Finalize it with last touches.
- **Open for the final pass:**
  - Clean up the chart.
  - Pick one pirate moment: sword slashes on the orchestral brass hits (0:51.6 "Orchestral hook opens", 2:02.9 "Last brass accent"). This is an idea that has not been checked against the music yet.
  - Mark it final.

## GOOBA (`pPw_izFr5PA`), finalizing

- **Dec 9, start:** "It says 'dumb stupid, HUH'. That HUH feels like it should have a clear matching node, so the high points and low points of songs match." → Done and played: the standout-peak gate (`music_peaks.py`). A peak needs a target that stands out from its neighbours.
- **Round 1:** "Nice with windmills, they add variety with clean performed dance moves, but… plenty of two pair nodes very close to each other followed up by plenty more pairs with close distance and short arm movement, those are not truly dance moves and more just flow." → Done: the figure and plain-pair gates, and the rail figures (`fist_pump`, `seesaw_flap`, `arm_circles`, …).
- **Round 2:** "Having just a yellow single rail for a while is very easy and should be used only if an easy break is needed and sparingly, same with just two long simple rails." → Done: the rail-only gate (at most 10% of the chart).
- **Round 2:** "The fist pump action could have some notes on peaks and bottoms so it is not just rail but more possible to fail." → Done: `chain()` targets.
- **Round 4:** "We should also finalize GOOBA, do last touches." The mirror on bar 7's `pendulum_sway` was cleared.
- **Open for the final pass:** last touches, keep the HUH answer, mark it final.

## Under Control (`E2oArmXzPfo`), rework

- **Dec 8:** the user's own copy was the only package that started in the game. It became the reference for the package format.
- **Round 3:** "With 4 min 12 secs left there is a sequence of nodes in a row with some rails going out, remove that move, it is too simple, there should at least be some kind of alternation." → Done: `hip_lift` was removed.
- **Round 4:** "Cool, but kinda repetitive and sometimes lacks some of the more significant changes in voice, beats and feeling. I like its difficulty." → **Open.**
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
- **Change to try:**
  - Give the sections without voice their own body action, so the voice's return is felt: different heights, a rail lead, or walls.
  - Vary how each hook pass opens and ends. Keep one recognizable gesture per hook.
  - Break up the yellow-swing run.
  - Mark the stops and drum fills.
- **System follow-up:** make `music_changes.py` stricter. A change should count as answered only by a new move family, height, density or walls, not just a new move name. It also needs finer detection: vocal phrase entries, drum fills and stops inside a section.
- **Mapper:** see [Packages](#packages-cover-and-mapper).

## The Last Ride (`6xoB4ZiKKn0`), dropped

- Dropped by the user on 2026-12-09 because they don't care for the song, not because of its dance. Its moves stay in the library: the car moves `window_arm`, `finger_guns`, `b_boy_cross` and `steering_wheel`, and the `figurePool` / `figureGoal` idea, can serve other songs. The notes below are kept as lessons.

- **Round 3:** "Should be muuuuch harder and also make one feel like one is waving a gun out the window of a car or something, like some more gangster moves." → Done: four car moves (`window_arm`, `finger_guns`, `b_boy_cross`, `steering_wheel`), its own `figurePool`, and `figureGoal` 50.
- **Round 4:** "It can be harder." → **Open.**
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

## Whine Dat (`vLim2Uxn5DM`), rework

- **Round 4:** "There is a first build up where it says Whine dat! and then some drums that are significant, I feel like we don't fully match the song's vibe." → **Open.**
- **What we learned from the onset table** (confirm by ear):
  - The build-up is bars 12–15 (0:30.6–0:38.2), with a snare roll on every half beat.
  - At 0:36.30 four kicks hit on sixteenths. Their strength (1.6, 1.0, 1.1, 0.9) is the strongest kick burst of the build.
  - At 0:36.77 the mix drops out (loudness 0.28) and the voice band spikes (1.7). This is most likely the "Whine dat!" call in the stop. More voice hits follow at 0:37.6 and 0:37.97.
  - The drop lands at 0:38.20 with the section's strongest kicks (2.4, then 2.2).
- **What the chart does:**
  - The build is calm and rail-led: `vocal_ribbon` (bar 13), `suspended_wave` (bar 14), then `side_lift` (bar 15, a slow lift from a close low pair).
  - The four-kick burst gets one pair at 0:36.30.
  - The call at 0:36.77 gets no target.
  - The drop opens with a yellow peak target at 0:38.20, then `hip_sweep`.
- **Change to try:**
  - Let the build climb with the snare roll: alternating hits that rise and speed up through bars 13–14.
  - Punch the four kicks at 0:36.30.
  - Give the "Whine dat!" call its own shape at 0:36.77: a joined target, a dodge or a frozen pose in the stop.
  - Land a full-body move on the drop at 0:38.20.
- **System finding:** the same calm `suspended_wave` → `side_lift` pair, with identical targets, comes before a drop in Whine Dat (bar 14), Yale Yale (bar 22) and Hustlin' Pirates (bar 29). The build-ups follow a template, not their songs. Check every build against its music, especially the snare rolls, kick bursts and stops.

## Water (`6IePXKswTmU`), finalizing

- **Dec 9, start:** "Same with Water as Too Easy, I like it, clean it up."
- **Round 3:** "I don't like those windmills that are not directly bottom top and are crooked." The user then said: "All those crooked windmills, remove that move from our library." → Done: `shoulder_roll`, `shoulder_roll_trip`, `center_propeller` and `compact_roll` were removed and replaced.
- **Waivers:** the figure, yellow, rail-only and strong-hit gates.
- Not replayed since then.
- **Round 4:** "We should also cleanup Water and finalize it." → **Open.**
- **Open for the final pass:**
  - Clean up only: make targets match the music where a small correction does it, and fix obvious mistakes such as rail stubs, close hands, a reach that breaks the flow, or a missed standout peak. Keep the choreography and the waivers. The user liked it as it is.
  - Check that the `double_windmill`s that replaced the crooked windmills sit straight in one column and fit the music.
  - Do not run the figure, yellow or strong-hit passes on it.
  - Publish, then mark it final.

## I Dare You (`tK1k3IYmlUE`), finalizing

- **Round 4:** "I Dare You is also cool, and should be made a bit less repetitive and then also finalized, so final touch-ups." → **Open.**
- Already done: its `cross_punch` at bars 26 and 86 became `seesaw_flap`, because the hands passed too close.
- **Open for the final pass:**
  - Find the repeats: run `music_changes.py`, and look for one gesture running three bars or more (`review_tools/barview.py`).
  - Give each repeat a new hand path, body action or rhythm where the music changes. Keep the hook recognizable.
  - Keep the difficulty, publish, then mark it final.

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
  - Next test: a UTF-16 track-data variant (`pack_synth.TRACK_DATA_ENCODING`), or a look at the meta fields and IDs the list may cache.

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
| Repetitive, misses the changes (Under Control) | A new move name every bar doesn't feel varied when the formula repeats | `music_changes.py` (first pass), to be made stricter |
| The Whine Dat build-up doesn't match | Build-ups follow one calm template | Check builds against the music (open) |
| Finalized songs must not change (Too Easy) | | `final` field, recraft skip, publish guard |

**What the user liked, so keep it:**

- the windmills, the pendulum ("both left, bottom, right, bottom, left"), and the windmill sway between walls;
- the fist pump;
- the yellow BEG targets and the hands-up chant;
- Too Easy's dodges;
- difficulty. "I like them being difficult": don't lower it while cleaning up.

**Ignore:** the game's own song "Tonight" as a reference.

## Open checklist

1. **Yale Yale:**
   - check the burst at 2:07.33;
   - remove the stubs, add variety, add the opening-chant dodges;
   - publish, then mark it final.
2. **Beggin', BLKKK, Hustlin' Pirates, GOOBA, I Dare You, Water** (cleanup only for Water): clean up, add one iconic moment each, check variety, publish, mark them final.
3. **Under Control:** make `music_changes.py` stricter, then rework the hooks, the sections without voice and the yellow run.
4. **Whine Dat:** rework the first build-up and drop. Check the other songs' build-ups too.
5. **Mapper:** the next cache test.
6. **Next headset round:** at most 4 files, each with one purpose.

## Hand-over: state of the work (2026-12-09, end of session)

Read this before continuing. Nothing below has been played on the headset.

**Changed but not published or tested:**

- `Chart Prep/dance/mHodVJy4eXQ.timeline.json` (Yale Yale) holds the 1:42.19 fix. The package in `Songs/` is still the round-4 build.
- `Chart Prep/dance/zOVkU-P3SyA.timeline.json` (Too Easy) has `final` set. Its package is unchanged and must not be republished.
- `Chart Prep/recraft.py`:
  - `run()` skips a timeline with `final`.
  - `amplify_peak()` / `amplified()` answer a peak inside a figure by lifting the figure's own targets. The lift fades along a rail, and the rail is dropped if it would exceed 5.5 units/s.
  - `detach()` matches notes by hand and time.
  - `split_rail()` no longer leaves a stub.
  - `drop_stubs()` removes tap-accent rails shorter than ⅛ beat. It has **not** been run on any song yet: BLKKK has 13 stubs and Yale Yale 2.
- `Chart Prep/build_dance.py`: `chart_signature()` and `final_guard()`. `--publish` refuses to change a final song's chart.
- `Chart Prep/music_changes.py` (new, first pass): bar novelty from 24 bands, onsets and loudness, cached in `analysis/<id>-changes.json`. Its "answered" check is too lenient (see [Under Control](#under-control-e2oarmxzpfo-rework)).
- **Verified at the end of the session:** `test_chart_workflow.py` ran 42 tests, all OK, with the changes above in place. The `dance_moves.py` self-check passed (102 moves OK). The synth folder is not a Git repository, so nothing is committed. These files and `history.zip` are the only record.
- **Tests:** the final guard is covered by `Chart Prep/test_final_guard.py` and the recraft skip by its 4th test (all OK). Still to write: `detach`, `amplify_peak` and `drop_stubs`. Then run `test_chart_workflow.py` (42 tests passed before these changes) and the `dance_moves.py` self-check (102 moves passed).

**After the user deletes The Last Ride and Money For Nothing:**

- `Chart Prep/test_chart_workflow.py` refers to their IDs (`6xoB4ZiKKn0`, `vHbnvS3Dxk8`). Point those tests at a song that still exists, or remove them, and rerun the suite.
- `choreography.py`, `dance_phrases.py` and `timing.json` hold per-song entries for both. Unused dictionary entries are harmless, but remove them once nothing loads them.
- AGENTS.md still names The Last Ride as the example for `figurePool` / `figureGoal` and the car moves. The moves stay in the library; update that example to a song that uses them.
- Don't add their timelines to `history.zip` while Codex may be writing it. If they should be kept, archive them only after checking that no Codex process is running.

**Rules while finishing:**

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

**Suggested next headset round** (at most 4 files, each with one purpose):

1. **Yale Yale:** is the impossible spot gone?
2. **Under Control:** after the rework, does it follow the music?
3. **One of the songs being finalized**, for a last check before it is marked final.
4. **Whine Dat:** does the build-up match?

The mapper cache test goes in the first free slot.
