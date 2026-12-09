# Dance-first Master chart batch

## Deliverables and working files

- Build one original **Master-only** Synth Riders chart for every row in the track sections below. Export the playable files as `Songs/Artist - Title (Master).synth`. Use the audio from the requested upload, with the approved intro cut for “BLKKK SKKKN HEAD.” Keep the prepared audio fixed through v1 and subsequent timing comparisons.
- Start with [AGENTS.md](../AGENTS.md). Use “Dragostea Din Tei” around **0:25** to study how both hands travel sideways together, pass through a high/low transition, and settle into the next gesture. Use the other references for specific problems such as vocal phrasing, approaches to drops, and longer holds. Write distinct gestures for each new song. [Favorite reference chart](https://synthriderz.com/beatmaps/5785)
- [Timing and audio manifest](../Chart%20Prep/timing.json) lists the prepared audio path, exact video ID, proposed tempo and grid anchor, candidate landmarks, duration, and SHA-256 for each track. Resolve its `audio` paths relative to the manifest and use audio-relative seconds in the chart source. Use the same percussion layer at three widely separated windows to refine the grid. Check bar starts and pickups separately.
- Save editable event data as `Chart Prep/charts/<video-id>.json` for each chart. Keep the prepared audio, working files, and the comparison copy of “Under Control” in `Chart Prep/`. Use `Songs/` for playable builds and `Plans/` for Markdown plans and reports.
- Use “Too Easy” to prove the workflow first. Next do “Whine Dat” for the whole-body dance baseline, then “I Dare You” for a sustained, lighter chart. Finish the remaining songs independently, using those three as checks for variety. Continue building while headset feedback is pending.

## Pass 1 — Prove the grid and identify the accents

1. Pick one video ID from the manifest, check the Ogg hash, and set the proposed BPM and anchor. The grid for beat `n` is `anchor + n × 60 / BPM`. Subtract intervals for pickups before the anchor. Keep fractional BPM where given, especially on the “BLKKK SKKKN HEAD” video edit. [Audio-grid tool](../Chart%20Prep/audio_grid.py) decodes the hash-checked Ogg and reports percussion phase and confidence around each candidate landmark. Use localized checks for low-confidence windows and write unresolved starts as audition cues.
2. Compare the grid against audible kick, clap, or snare attacks in at least three widely separated windows. Use the same percussion layer at each comparison. If all hits feel early or late by a similar amount, correct the anchor. If the error grows by time, refine BPM or calculate local anchors for sections that actually drift. Preserve intentional swing and triplet placements. Recheck all three windows after an adjustment.
3. Step through each candidate landmark below. Place section bookmarks at the audible change. Mark any last-beat pickup separately from the next downbeat. Label any section the audio analysis cannot confidently identify as an audition cue until it has been checked.
4. For each section, write a one-line brief with its pulse, feature sound, lead hand, and how the body moves. Mark at least one distinctive cue in each substantial phrase, such as a sung syllable, clap pair, bass pickup, fill, or a note that can carry a rail. Mark the final playable sound and the next natural moment to stop placing targets.

## Pass 2 — Build the hook and both transitions

1. Author an excerpt of roughly **8–16 bars** that includes a lead-in, the first hook or drop, and the first move out. Start with the first strong strike of each phrase and the important musical response. Fit the smaller hits after these landmarks work.
2. Lay out both hands explicitly. Where it fits the music, put both targets to the left on one accent, travel through a split or centered position, then put both targets to the right on the answer. Keep the two hands separated at different heights through a crossover. For sustained sounds, start a rail where the hand lands and aim its tail toward the following hit.
3. Preview the excerpt with the exact Ogg at normal speed. Trace both hands through it while the pulse plays or review an offline trajectory with sound. Check that the gesture resolves on the feature sound, the hands have travel time, and the opening positions make the move readable. Fix the excerpt before extending it.
4. Build the first hook return. Keep at least one recognizable movement or rhythmic shape from the first hook. Change something the music changes, such as the leading hand, register, end accent, or length of the gesture. Use the same two short excerpts as a before/after comparison when tuning the full chart.

## Pass 3 — Extend, then do a dedicated flow pass

1. Map the first entrance and quietest section. Leave room for the first object to approach. Match the opening sound with a simple readable gesture and use the quiet section to release the shoulders or change which hand leads.
2. Build the remaining sections in short phrases. Use drums for the pulse, vocals or a riff for the response, and rails for audible sustains. Let a few heavy notes, diagonals, or paired moves carry difficulty where the music is broad. Use tightly spaced strikes only when the corresponding audible accent rewards them.
3. Review every pair that moves to the same side and each hand's final position at the bar line. Check the actual rail tail to the next hit, especially around fast retriggers and section changes. Flag fast long reaches and close hand passes for a second look. Keep ordinary hits off an active rail for the same hand.
4. Add side walls after the hands flow. Use a wall where the player is already cued to transfer weight and the next targets are on the clear side. Keep the exact parts of the favorites that are useful as movement references, such as the weight shifts in “Dragostea Din Tei” and left/right answers in “Grace Kelly,” through original timing and geometry. Use lights or effects on audible structural changes when they support readability.
5. Preview the whole song once and relisten at the first entrance, quietest beat, densest fill, first hook, hook return, and last strike. In long tracks identify a lighter phrase, the principal movement motif, a release, and a late payoff. Revisit any long section built from the same unvaried rhythm or the same hand motion.

## Pass 4 — Export and verify

1. Use the official editor or the included [Master packer](../Chart%20Prep/pack_synth.py). The packer accepts `title`, `artist`, `bpm`, `notes`, optional `offsetMs`, `mapper`, `explicit`, `audioSha256`, `bookmarks`, `walls`, `lights`, and `effects`. Each note is `{ "time": 12.5, "hand": "left", "x": -0.42, "y": 0.1 }`. A rail adds `"rail": [[12.625, -0.36, 0.18], [12.75, -0.24, 0.23]]`, in `[absolute second, x, y]` order. Bookmarks use `{ "time": 12.5, "name": "Hook" }` and walls use `{ "time": 14.0, "side": "left" }` with optional position values. `lights` and `effects` take arrays of seconds. The helper supplies plain cover art unless a PNG is supplied.
2. Feed `time` as absolute time in the packaged Ogg. `offsetMs` sets the editor grid reference. The helper derives timeline ticks from absolute seconds. Valid hands are `left`, `right`, `both` for a single two-hand target, and `either` for a free-hand target. A pair of separate targets uses one `left` and one `right` note at the same time.
3. From the workspace root, use the commands below. Omit the video ID to audit or export the batch and the Under Control comparison chart. The packer alone needs `pyzipper`. The timing and batch checks also use NumPy, SciPy, and FFmpeg.

   ```powershell
   python -m pip install -r 'Chart Prep/requirements.txt'
   python 'Chart Prep/audio_grid.py' zOVkU-P3SyA
   python 'Chart Prep/build_charts.py' zOVkU-P3SyA
   python 'Chart Prep/audit_charts.py' zOVkU-P3SyA --details
   python 'Chart Prep/preview.py'
   ```

4. The batch build reads existing editable JSON first. To re-expand a track from its [timing and section score](../Chart%20Prep/choreography.py) and [revised movement score](../Chart%20Prep/dance_phrases.py), pass its ID with `--regenerate`. This replaces the event JSON, including manual edits. The packer writes a song-specific audio filename, whole timeline ticks, and the prepared PNG cover. Use the auditor to check the archive, audio hash and decode, Master-only events, matching source geometry, and movement flags. In the local preview, play each hook with its approach and exit. Confirm a representative package opens and starts in Synth Riders before calling the format game-tested.
5. Leave a short status entry per track with the file, the best phrase to replay, one timestamp still worth headset scrutiny, and which checks actually ran. A chart ready for playtest includes the whole song and a checked package. [First batch results](#first-batch-results)

## Track sections

Times below are **seconds in the prepared Ogg**, approximate unless the sentence gives an exact edit. Treat section labels as authoring instructions and validate candidate starts against the audio before locking individual hits.

### Connor Price & Nic D — Too Easy

[Requested official video](https://www.youtube.com/watch?v=zOVkU-P3SyA)

1. Set **110 BPM**, using the first full beat near **17.46** as the anchor. Check **43.65** and **113.47** against it. Start with the vocal sample and restrained hits in **0–17.46**. Bring in a distinct paired move when the bass and drums arrive.
2. In **17.46–43.65**, let the bass establish a repeated shoulder-level bounce. Give a clear vocal clause-ending hit to the opposite hand. Introduce the hook move in **43.65–61** with both hands traveling together to one side, then answering from the other. Give the repeated pickup a small upward flick or short rail.
3. Keep the lighter reset near **61–70** readable. Use the rapper handoffs and pep near **87–105** for a switched lead and an offbeat that follows the vocal, then return to the same hook in **113.47–129.8** with a larger last move. Listen for the quick spoken video tail after the musical finish and leave it free of gameplay objects.
4. First headset check **43–52**, then **113–122**. The second hook should be recognizable from its movement alone, with enough travel to feel like a bounce.

### Kanye West — BLKKK SKKKN HEAD

[Requested explicit video](https://www.youtube.com/watch?v=q604eed4ad0) · [Album audio used to locate the music entrance](https://www.youtube.com/watch?v=LXeQ6bmV7oU)

1. Use the prepared **explicit** file with the first **32.310 seconds** of the long video intro removed. The audible music opening remains. The timeline below already accounts for the cut. Set **about 130.128 BPM** on the video edit and audition the repeated drum and vocal figures near **55.36**, **92.24**, and **136.51**. Keep the strong **triplet** gestures in thirds of a beat and verify the subdivision by listening. The album is useful for identifying the entrance. The prepared audio comes from the requested video.
2. For the restrained musical opening, cue one or two compact gestures leading to the strong percussion near **3.8**. Use **26–55** for a low alternating stomp and selective vocal-end hits. On the first heavy return at **55.36**, widen to both hands driving to the same side, then trade the lead side. Use short arcs on the rolling drums.
3. Use **71–83** to let the vocal rhythm take over. Let the break around **83–92** release tension before the next heavy return. In **107–136.5**, tighten and stagger the diagonals. At **136.51**, bring the stomp back with a larger accent, then deliberately clear space for the increasingly repeated vocal around **168**. Use repeated small poses, a final lift, and a last hit at the actual cutoff near **187.2**.
4. First headset check **51–63** for triplet flow and **163–179** for fatigue and readability. Separate both hands in height on fast crossings and keep the first playable move clear after the trim.

### Aerovibe — Yale Yale

[Requested artist audio](https://www.youtube.com/watch?v=mHodVJy4eXQ)

1. Use **about 124.10 BPM**. Try the drop landmark around **44.47** and the repeat at **90.88** for bar placement. Check the strong offbeat onsets around **44.41 / 44.66** and **91.07** before setting the exact hits. Confirm the final fuller return near **124**. Small phase differences between instruments are audible placement choices.
2. Let **0–9.8** introduce the light opening line. In **9.8–36**, build a compact call-and-answer with a turn at the repeating lead. Use **36–44.5** for anticipation and open the floor on the bass at **44.5** with a lift into a two-hand side step. Let one hand sustain while the other traces the clipped accents. Evolve the same motif across **59–87** with low and high versions.
3. Preserve the pocket around **88.9** so the **90.9** return registers physically. Let **106–123.8** settle and answer with smaller arcs. Use the late fuller return through **139** for the strongest variation and resolve on the last meaningful strike.
4. First headset check **42–52** and **88–98**. The move should open on the bass entrance and leave the hands room to separate on the bright offbeats.

### Sidhu Moose Wala — The Last Ride

[Requested official video](https://www.youtube.com/watch?v=6xoB4ZiKKn0)

1. Use **89 BPM** with first solid drum pulse near **19.70**. Keep the linked video timing, including its initial quiet stretch. Place sparse gestures on the audible opening around **9.6–18.4** only if they have clear cues. Use the slower pulse as the body groove, with the faster subdivision available for actual percussion and vocal accents.
2. Let a low, relaxed side step carry the long vocal phrases. Set lines off with small lead-hand gestures, then draw out the ends with rails. Audition repeated vocal shapes around **33–45**, **100.6–113**, and **189.6–202**. Give those returns the same broad hand travel with different answers. Try a related move around the stronger pulse near **73.63** and **162.62**.
3. Use the lighter pockets near **84–87**, **115–125**, **173–176**, and **204–207** to reduce width or leave a hand at rest. Build energy back on the return of the bass or vocal. Give the late verse around **224–241** its own lead-hand emphasis, then use an open, sustained release in the mostly musical outro through the final hits around **267–269**.
4. First headset check **33–45**, **115–132**, and **189–202**. Repeated vocals should be legible through movement, with enough quiet between them for a four-minute chart.

### DJ Fabio & Moon — Money For Nothing

[Requested upload](https://www.youtube.com/watch?v=vHbnvS3Dxk8)

1. Use **140 BPM**. Start from the first strong kick near **1.90** and compare **70.47**, **166.47**, and **235.04**. Use the half-beat kick and bass alternation for pulse, and pick a handful of syncopated lead accents. Audition which events are beat one after each break.
2. Establish two quiet bars of readable full-body motion before expanding into the repeated kick phrases in **2–57**. Put accented pairs on a side-step path and use brief rebounds in the answering hand. Mark the quick breaks near **14** and **28**. Around **57–70**, unweight the kick groove and use the build to cue the next direction.
3. Around **70.47–98**, establish the signature paired sweep and retain its shape when the groove returns around **235.04**. In the long **98–166** breakdown, follow the evolving audio with several lower-density movements. Use the early space for easy-to-read sustained paths, then build sharper accents as layers return around **138–153**. Save the largest motion for the actual four-on-the-floor return near **166.47**.
4. Keep **166–221** energetic by changing movement shape every several phrases. Use the dip near **221** and the build before **235** for a recovery. Treat **235–286** as a final dance block, with one late variation at **261** and a clean release around **290–294**. First headset check the full **150–180** transition and the end of the last block for stamina.

### The xx — I Dare You

[Requested artist audio](https://www.youtube.com/watch?v=tK1k3IYmlUE)

1. Use **126 BPM**. Check the repeating percussion cycle from about **0.042** against **38.61**, **114.80**, and the emphatic return near **152.90**. Follow the actual vocal lead within the meter, including entries that precede a downbeat.
2. Keep the opening smaller and low, with alternating arms tracing the drum pulse. When the arrangement widens around **33–48**, let both arms open in a shared arc. One hand should hold the tail of a vocal line while the other provides small drum taps. Repeat the recognizable motif around **109–123**.
3. Let the changes in texture around **64–89** switch the lead hand or height. Reduce the size and frequency of hand movement in the **130–152.9** pocket and rebuild visibly into the **152.90** hit. Around **153–199**, return to the earlier arc and give the biggest swell its full width. Use the repeating closing pulse through **229** to soften and resolve.
4. First headset check **129–161** and **38–55**. Retain danceable space in the vocal lines, with a clear difference between the bridge and the return.

### The White Panda — Hustlin’ Pirates

[Requested Versus upload](https://www.youtube.com/watch?v=HBr8N-MyU_w)

1. Use **131.20 BPM**, with the main hook anchor around **37.11** and matching return around **95.65**. Check the strong lead-in attacks at **36.98** and **95.51** as accents that precede that grid point. Time the rap and orchestral hits as separate layers in the mashup.
2. Position the early orchestral accents around **3.5** as diagonal reaches. Keep **4–33** in a repeatable rock, with the opposite hand punctuating the ends of vocal phrases. In **33–37.1**, prepare both hands for the first chopped-vocal run. Keep the important chops as a short alternating pattern that flows into the next hit.
3. Use **37.1–51.7** for tight alternating motion and **51.7–64** for a bigger, repeated two-hand step. Give the open section near **64–92** one-handed responses and longer arcs. Bring back both moves in the same order near **95.65** and **110.28**, then cap the final check around **122.5–125** on the last clear attack.
4. First headset check **33–58** and **93–115**. The chops and orchestral layers should each have a recognizable gesture.

### Kongsted feat. Andre “GC” Fennell — Whine Dat

[Requested official video](https://www.youtube.com/watch?v=vLim2Uxn5DM)

1. Use **126 BPM**. Try **7.615** as the beat anchor and compare **38.20 / 38.68** with **106.77 / 107.25**, which expose the recurring kicks. Audition the syncopated first vocal and leave the first full-body move room to approach.
2. Use **0–7.6** to introduce a compact pulse, then give **7.6–23** a rolling left/right rhythm. Use **23–36** for vocal call-and-answer with a narrow arm spread. In the buildup near **36–38.2**, lift a rail into a pair. Follow it with a strong same-side travel, a centered high/low transition, and a travel to the opposite side on the answer.
3. Keep the short repeat around **53.8** recognizable. Use the breaks around **69–76** and **92–105** for loose rails and smaller movement, and bring back the paired pattern around **107** and **122.4**. Change the final phrase near **158–160** by using a simpler cue into the biggest step. Resolve around the audible finish near **176** before the video tail.
4. First headset check **34–54** and **103–123**. The turns should naturally move the torso and hips, with time to see the next accent. This is the closest batch candidate for testing the dance feel of #5785.

### Madcon — Beggin’

[Requested Madcon video](https://www.youtube.com/watch?v=zrFI2gJSuwA)

1. Use **129 BPM**, starting with the body of the song around **22.79**. Confirm the repeated hook material around **32.09**, **76.74**, and **143.72**. The video opening includes crowd and other sounds. The singing before the full beat gives a natural place for a few broad introductory gestures on audible cues.
2. For **23–46**, carry the groove low and move both arms with the vocal hook. Start open, reach forward on the first repeated line, and let the next held line pull the hands up and outward. Build the groove in **46–76** from the bass and backbeat, with a change of lead hand at the quicker vocal passages.
3. Reprise the hook around **76.74** and **143.72** with the corresponding vocal contour. At **92–108** and **157–181**, give the quieter or evolving material a smaller movement and save width for the next strong return. Use **184.65** and **199.53** as checkpoints for late hook variations and resolve with the musical ending near **213–217**.
4. First headset check **31–46** and **142–159**. The repeated vocal phrase should feel like an invitation to make the same move, with a clear change in the exit gesture.

### 6ix9ine — GOOBA

[Requested official video](https://www.youtube.com/watch?v=pPw_izFr5PA)

1. Use **89 BPM** as the body pulse, with the double-time subdivisions available for audible drum and vocal runs. Anchor the first big strike around **5.495**, then confirm the similar return around **81.00** and another attack around **124.15**. Keep the requested explicit recording and identify the music cutoff near **135** before authoring the finish.
2. Keep the spoken and pickup sound at **0–5.5** brief in gameplay. Use **5.5–27** for a low two-beat bounce with paired hits on selected heavier accents. Let the faster vocal responses near **27–32** use compact alternating strikes. In **32–59**, vary the lead hand and reserve larger pairs for the ends of lines.
3. Use the changes near **59**, **70.2**, and **80–81** to alternate a shorter body move with a held gesture. Bring back the opening bounce from **81** and use the energetic changes near **101–105** and **124** for the most distinct late variations. Finish on an audible hit before the silent tail.
4. First headset check **24–36** and **76–91**. Make the compact hits readable after the wide accents and let the repeated bass retain its pulse.

### DROELOE — Only Be Me

[Requested official audio](https://www.youtube.com/watch?v=DkWqeSZYl1c)

1. Set **140 BPM** with a comfortable half-time body feel when the drums suggest it. The strongest attack of each drop is around **68.68 / 164.69**, with the next attack around **69.11 / 165.12**. Use these pairs in context rather than hitting at the center of the smoothed energy marker around **68.9 / 164.9**. Confirm the swung or delayed accents separately by ear.
2. Use a short airy sweep in **0–14**, then vocal punctuation with an alternating lead in **14–40**. In the repeated lines across **40–65**, give the sung answer a rising rail. Let the hesitation around **65–68.7** hold the hands close before the first wide pair and the answering layered hits.
3. Use **68.7–96** for the most syncopated movement. Let one hand sweep while the other hits a distinct percussion layer. In **96–137**, restore longer paths and lighter density, then build with the returning sung lines. Put the recognizable first drop shape into **164.7–192** with a shifted lead and stronger last landing. Give the closing line around **194–205** a shorter release.
4. First headset check **64–79** and **160–175**. Sharp edits in the music should feel intentional without forcing a quick jump from an extended rail tail.

### KREAM feat. ZOHARA — Water

[Requested House Nation audio](https://www.youtube.com/watch?v=6IePXKswTmU)

1. Use **122 BPM**. Compare the repeating drop landmarks **55.39** and **141.95**. The low attacks immediately before them are near **55.205** and **141.758** and can carry an audible pickup or the first big accent depending on the surrounding groove. Check earlier phase against the pulse near **8**.
2. Introduce a steady side pull in **0–8**, then make **8–37.7** a low rolling groove with the vocal and kick trading roles. Use **37.7–55.2** to stretch and lift a rail on the rising line. At the drop, trace a smooth two-hand wave with one arm high and one low, then swap through the middle into the next side. Keep that move continuous and use the kick for weight changes.
3. Develop the drop movement through **86.9** and give **87–124** a narrower range with more room for the returning voice and pulse. Revisit the build at **124–141.8**. Let the final **141.8–189** return expand the earlier wave, changing the rail length and final outward accent while keeping its contour. Time the last paired hit or tail to the real cutoff near **189**.
4. First headset check **51–65** and **138–156**. Both entries should draw the player into the same recognizable wave while allowing comfortable side travel.

## Under Control comparison build

- [Current Master build](../Songs/Sebastian%20Gampl%20-%20Under%20Control%20%28Master%29.synth) uses the previous audio and cover. Try the hooks around **1:00**, **2:00**, and **4:00**. Follow the low crossing hand, then the mirrored lead. The instrumental passages around **2:40** and **3:00** use long crossing rails with fewer strikes.
- [Game-confirmed v2 comparison](../Chart%20Prep/Under%20Control%20%28Master%20v2%20headset%20baseline%29.synth), [v1 comparison](../Chart%20Prep/Under%20Control%20%28Master%20v1%20baseline%29.synth), and [current editable event source](../Chart%20Prep/charts/E2oArmXzPfo.json) are kept with the prep files.

## Headset feedback and revisions

1. Play the active “Under Control” build and then the first new build that is ready. Test each completed v1 at normal Master speed. The headset player supplies the physical feel that the editor and package checks cannot establish.
2. Record `song | timestamp or bookmark | what felt wrong or great | one change to try`. One line for a great move is valuable because it gives the next chart a concrete reference. Timing complaints should say early or late and whether it happens throughout the song or in one pocket.
3. Fix a localized issue in the editable event source. Preview the phrase, its approach, and its exit. Use timing corrections across the whole chart only when widely separated sections show the same timing problem. Export and verify again. Keep one current playable file per song in `Songs` so two builds are difficult to confuse in-game.

## First batch results

The headset run found that Under Control v2 opened and showed its artwork. The 12 new files did not open. See [Compatibility and choreography revision](#compatibility-and-choreography-revision) for the current builds. The checks and recordings below describe the first pass.

All 12 exports passed archive integrity, audio SHA-256, full Vorbis decode, Master-only, source-to-export matching, rail ordering, and offline movement checks. The prepared audio matched the cached upload in three waveform windows per track within one sample at 12 kHz after applying the approved cut where required. Every chart ran from start to finish at 1× in the browser preview using the prepared Ogg. Frame checks covered the first entrance, a sparse passage, the first hook, its return, a dense passage, and the finish. The timing review used waveform attacks and percussion phase. Audition cues in the bookmarks mark section changes that still need an ear check. Official editor import and headset play are pending.

The shared kick grid for “Whine Dat” moved from 7.615 to 7.726 seconds. Its first two paired entries land on the low attacks at 38.200 and 106.770. “Water” uses the low attacks at 55.205 and 141.758, and “Hustlin’ Pirates” places the main hook entrances on the early attacks at 36.975 and 95.510. “BLKKK SKKKN HEAD” retains the trimmed explicit audio and 130.128 BPM. Its bass triplet grid uses a 55.286-second anchor, with residuals from −4 to 0 ms across three windows. Each editable chart records its measurement windows and section briefs.

| Master export | Phrase to replay | Headset focus |
| --- | --- | --- |
| [Too Easy](../Songs/Connor%20Price%20%26%20Nic%20D%20-%20Too%20Easy%20%28Master%29.synth) | 0:43–0:59, paired shoulder bounce | 1:53, mirrored hook entrance |
| [BLKKK SKKKN HEAD](../Songs/Kanye%20West%20-%20BLKKK%20SKKKN%20HEAD%20%28Master%29.synth) | 0:51–1:10, triplet lead-in into the stomp | 2:48, readability of the repeated ending vocal |
| [Yale Yale](../Songs/Aerovibe%20-%20Yale%20Yale%20%28Master%29.synth) | 0:37–0:52, opening lift and delayed bright answer | 1:31, leftward return after the pocket |
| [The Last Ride](../Songs/Sidhu%20Moose%20Wala%20-%20The%20Last%20Ride%20%28Master%29.synth) | 0:33–0:45, low vocal step and sustained answer | 3:10, whether the step still reads on the late reprise |
| [Money For Nothing](../Songs/DJ%20Fabio%20%26%20Moon%20-%20Money%20For%20Nothing%20%28Master%29.synth) | 1:10–1:24, paired sweep over the kick and bass | 2:46, recovery from the breakdown into the wide landing |
| [I Dare You](../Songs/The%20xx%20-%20I%20Dare%20You%20%28Master%29.synth) | 0:38–0:55, shared arc and held right-hand response | 2:33, space between the bridge and full return |
| [Hustlin’ Pirates](../Songs/The%20White%20Panda%20-%20Hustlin%E2%80%99%20Pirates%20%28Master%29.synth) | 0:37–0:55, vocal chops into the orchestral step | 1:35, early attack and alternating chops on the return |
| [Whine Dat](../Songs/Kongsted%20-%20Whine%20Dat%20%28feat.%20Andre%20%E2%80%9CGC%E2%80%9D%20Fennell%29%20%28Master%29.synth) | 0:36–0:53, rail lift into a two-hand side step | 0:39, hip turn and clearance at the first side wall |
| [Beggin’](../Songs/Madcon%20-%20Beggin%E2%80%99%20%28Master%29.synth) | 0:32–0:46, vocal scoop into an outward hold | 2:38, release from the lifted hook into the break |
| [GOOBA](../Songs/6ix9ine%20-%20GOOBA%20%28Master%29.synth) | 0:24–0:36, low bounce into compact vocal accents | 1:21, weight transfer returning to the bass |
| [Only Be Me](../Songs/DROELOE%20-%20Only%20Be%20Me%20%28Master%29.synth) | 1:04–1:20, suspense into the split and percussion answer | 2:45, mirrored drop and the first rail exit |
| [Water](../Songs/KREAM%20-%20Water%20%28feat.%20ZOHARA%29%20%28Master%29.synth) | 0:51–1:07, rising line into the high-low wave | 2:22, fluidity of the mirrored wave at the return |

## Compatibility and choreography revision

The packer now follows the game-confirmed Under Control file on two differences shared by the failed exports. Beatmap keys and event times use integer ticks, and each map names its own Ogg inside the archive. Rounding moves a timestamp by at most half a tick, about 5.3 ms at 89 BPM. Under Control retains its existing Ogg member name and logo. The 12 new charts use covers from their requested video uploads. All 13 exports preserve their original prepared audio bytes.

All 13 revised exports passed the archive and movement audit. An independent beatmap reader parsed every target after archive extraction, and all 13 covers decoded. The browser preview checked six checkpoints and started the hook at 1× for each chart. The **Show hand travel** toggle displays the approach from each prior hit or rail tail.

The revised movement scores give each song a different mix of body steps, reversals, lifts, rails and vocal answers. Under Control went from **6% to 45%** cross-body colored targets and **0 to 163** pairs where the left target is to the right of the right target. Whine Dat went from **13% to 42%** and **0 to 137**. These measurements describe the changes in reach and hand order. The physical feel and game import of the revised files still need a headset check.

| First headset checks | What to feel |
| --- | --- |
| Under Control **1:00–1:20**, then **2:00–2:20** | The lower hand passes under the higher hand during the side step. The return switches which shoulder leads. |
| Whine Dat **0:38–0:54**, then **1:46–2:03** | The initial lean follows the wall cue. The split stance opens into a cross and the return mirrors it. |
| Too Easy **0:43–0:59**, then **1:53–2:09** | A low crossover rebounds into the opposite-side answer on the hook. |
