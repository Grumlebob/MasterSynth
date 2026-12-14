# Cue-First Master Choreography and Full Catalog Review

Build 15 original Master charts around the sounds the player will remember. Give each recording a recognizable movement for its main hook, a distinct response to its sharpest sound or transition, and a return the player can recognize by feel. Use the [Synth Riders mapping guide](../../AGENTS.md) for movement and packaging checks.

## Full catalog goal

Finish and verify all **34 installed Master exports** in `Songs/`, including Too Easy V2. The 15-song Cue-First work below is part of this goal. Use the [catalog pass](Master%20Catalog%20Choreography%20Pass.md) as the prior review and [current Cue-First progress](Cue-First%20progress.md) for the latest versions of the 15 charts.

Review the six editable beat-led charts identified below 90%: Under Control, I Dare You, Dead Wrong Intro, Yale Yale, Beggin’, and BLKKK SKKKN HEAD. Aim for 90% on exported ticks where the added drum replies serve the music and leave room for the next move. Keep the 80% floor for beat-led releases, the acoustic and protected-chart exceptions, and the final-song guard. Publish one current package per chart directly in `Songs/`. Use temporary files for any offline drafts. Finish and verify the whole catalog before requesting any play feedback.

The full catalog passed offline verification on December 11. All 34 current packages are in [Songs](../../Songs/). The 29 beat-led charts cover 90.00–95.00% of detected strong hits, and all five acoustic and protected charts pass their applicable 75% floor. The [release record](Master%20Catalog%20Choreography%20Pass.md#full-catalog-follow-up) lists the revisions and verified checks.

## Prep ready for authoring

- The [upcoming manifest](../../Chart%20Prep/upcoming.json) lists the original uploads, untrimmed Oggs, covers, hashes, durations, analysis files and future package names. Eleven recordings have provisional fixed grids. Four have absolute-time guides with 981 timed beats, subdivisions, and free-time passages.
- The prep player has **62 Signature moments** across the 15 tracks and 29 comparisons of earlier and later phrases. Each signature moment includes an audition window, evidence, candidate times where useful, and a movement idea. Caption and on-screen lyric times locate phrases. Measured waveform attacks still need checking against the intended syllable or instrument.
- **Last Summer** has three matching candidate attacks in each of three choruses. **Outside** has two matching title calls in two passes. **Be Alright** has caption markers for its chopped vocal and waveform timings at the drops. The briefs below link the recordings and timing references.
- Launch `python "Chart Prep/dance_preview.py" --upcoming` from the workspace root. Select a recording or append `#VIDEO_ID` to the URL printed by the server. Loop Signature moments, compare the returns, and use the click for fixed or variable timing.

## The quality reference is Too Easy

Use the first echo run at **57.285, 57.835, 58.380 s** and its return at **127.105, 127.655, 128.195 s**. In the packaged chart, the first run's right-hand contacts rise through roughly **−0.14, 0.34, 0.58** game units. The player leans left, right, left. On the second run the left hand takes the rising contacts and the player leans right, left, right. The six target times differ from their checked vocal cues by about 0–4 ms. The repeated rhythm, increasing height and side changes together give the three echoes a playable shape. [Editable timeline](../../data/dance/zOVkU-P3SyA.timeline.json) · [Master package](../../Songs/Connor%20Price%20%26%20Nic%20D%20-%20Too%20Easy%20%28Master%29.synth)

1. Preview the first run from 55.8 s with hand travel on. Trace the approach of both hands, the lean changes, and the exit after the third echo.
2. Preview the return from 125.8 s. Identify the shared rhythm and the different lead. Evaluate new hooks by those criteria.
3. For each new signature phrase, write down the specific audible event and the player's response. A repeated title, stutter, shout, or chord pickup can carry a short sequence with a deliberate change of height, direction, or hand. Use walls when the phrase calls for the lean and the open-side contact is clear.
4. Tie the key event to its exact Ogg time. Preserve its identity through later edits, including the approach and exit that let the player read the gesture.

## Order of work

| Pass | Songs | Acceptance check |
| --- | --- | --- |
| 1. Vocal pilot | Last Summer | All three chorus passes have the same recognizable three-contact rhythm. |
| 2. Hard opening pilot | POWER | The chant is demanding from its first phrase, both title hooks have a recognizable step, and the exclamations have room. |
| 3. Variable timing pilots | Annie’s Song and Freestylo | A three-beat waltz survives conversion into the editor grid, and the live performance preserves its two pulses and free middle. |
| 4. Remaining short songs | Move Me, Your Lips Are My Cigarette, Outside, BoJack guitar ending, I Don’t Sleep | The first playable phrase already requires a full-size figure, fast hand exchange, or strong side step. |
| 5. Remaining full-length songs | Be Alright, Просто рядом иди, Grease, Son of Man, Sweet Dreams, Shooting Superstars | Each track receives its own signature movement, sustained dance passages, and a distinct finish. |

Complete one track's cue design and review before decorating the next. Complete the offline catalog review before asking for headset feedback.

## 1. Stage the exact recording and timing

1. Read the current `AGENTS.md`, the manifest entry, and the song brief. Record the video ID and SHA-256 in the working notes. Compare the prepared Ogg's hash with the manifest, check it decodes, and check the matching PNG is present.
2. Start the prep player. At 1×, review an early phrase, a middle repeat, and the finish. Turn on the grid click in three percussion or guitar passages. If a click follows the correct subdivision with a constant error, adjust the anchor. If the error grows, remeasure BPM or use the variable timing path below. For video intros, estimate the grid from the musical section and use elapsed Ogg time for isolated intro cues.
3. For a fixed-tempo chart, choose the final BPM and anchor. Run `song_analysis.py` with both values and inspect its early, middle, and late onset tables. Keep the same values in the timeline and analysis. Audit phase against a stable musical layer if a kick-based drift window is sparse or dominated by syncopation.
4. At authoring time, copy or update only this ID's manifest row in `Chart Prep/timing.json`, which the builder uses. Check `artist`, `title`, `audio`, `output`, `durationSeconds`, `sha256`, `bpm`, `beatAnchorSeconds` and the recording's `explicit` field. Retain the upcoming entry as the research record.
5. Create one `Chart Prep/dance/<id>.timeline.json`. Set `videoId`, positive `bpm`, nonnegative `anchor`, compatible `feel`, `movementProfile`, `sections`, `moves`, and `accents`. Set `finishSeconds` after the last intended rail tail and before the audio ends. Follow Under Control's field types, including `gx` and `gy` in grid units for explicit accents. Let the builder write the resolved `<id>.json`. [Reference timeline](../../data/dance/E2oArmXzPfo.timeline.json)
6. Add bookmarks for the opening, primary signature phrase, strongest return, contrasting break, and finish. Give each bookmark enough lead-in to see or hear what starts the move. Plan in source seconds and convert to `bar` and `beat` when writing the timeline.

### Variable tempo and non-four-beat meter

The four variable guides use true elapsed Ogg seconds. The current generator and package use an affine, fixed-BPM tick grid. Keep the audio at original speed and preserve the musical meter in the choreography.

1. Open `analysis/<id>-timing.json`. Read each segment's `beats`, `subdivisions`, and the guide's `freeTiming`. Use the guide's physical beat or bar labels while planning. The beat counter restarts in independently measured segments. Use individual Ogg timestamps for free-time attacks.
2. Select a positive reference BPM near the busiest charted passage for the editor and a representative anchor. Starting points are about 88 for **Your Lips Are My Cigarette**, 138 for **Freestylo**, 110 for **Grease**, and 147 for **Annie’s Song**. These values organize editor ticks. Elapsed times come from the timing guide or the checked attack. Record the chosen pair in the timeline and the active manifest. Check whether the current generator supports a compatible timed path before adding code.
3. For an original figure on a changing pulse, place its intended heads and rail waypoints in musical coordinates. Translate each to elapsed seconds using the surrounding measured subdivisions within that segment. Interpolate between consecutive measured times if a waypoint falls between them. Place the resulting events as explicit fractional positions with the builder's `accents` and `rail` fields. A whole phrase may use a library move if its rendered head and rail times already agree with the attended rhythm.
4. Convert elapsed seconds `t` with `p = (t - anchor) * bpm / 60`, `bar = floor(p / 4)`, and `beat = 1 + p - 4 * bar`. Keep at least six decimal places in fractional positions and compare the rendered seconds after loading. Negative bars are valid for pickups when the resulting time is nonnegative. For Annie’s Song, compose in sets of **three** and convert each note, rail waypoint and bookmark independently.
5. To carry a library move into a larger changing-tempo section, materialize its `dance_moves.place` event list one phrase at a time. Divide its game-unit coordinates by `dance_moves.G` for `gx` and `gy`. Keep each rail attached to its original target, preserve its ordered waypoints and hand, and leave the elapsed interval between subphrases available for travel. The renderer densifies the rail and rounds its segments for packaging.
6. Use a fixed-grid beat report as an editor aid on variable tracks. Use the prepared onset and timing guides to choose targets. Check each signature as elapsed time from the rendered chart and again from the package. Test the first, middle, and last warp before extending it across the whole track. For Freestylo, also check both sides of the gap between its independent segments.
7. If a warped figure fails a publish gate, inspect its rendered geometry, note-to-note contacts and rail transitions. Choose or resize the affected phrase in its musical context. Record the tested export BPM and the audit result so reruns use the same conversion.

## 2. Design the moments before filling the song

1. In the prep player, open **Signature moments** and choose the primary cue. Loop the supplied window and identify the attack, syllable, audible rise, or silence you want to choreograph. Listen once for the vocal or lead instrument and once for bass and percussion. Check the same moment at 1× after using slower playback.
2. Find an exact head timing with the Ogg and the onset candidate. Use caption and lyric video times to identify the phrase. When two bands spike nearby, compare which sound the player should follow and check for delayed accompaniment. For a held or rising sound note the onset, desired crest, and release.
3. Mark the earliest cue that gives the player a readable approach. Sketch each hand's entry, contact sequence, and exit over roughly one to four beats on either side. For repeats, keep the same core rhythm and choose one deliberate variation such as opposite lead, higher ending, or a stronger body step. For three-call hooks give every call a distinct contact. Verify that every middle contact is reachable from both neighboring contacts at song speed.
4. Make two short takes for the primary phrase. Keep the same timestamps and change geometry, such as a traveling step versus a crossing rise. Inspect them at 1× and keep the clearer movement with stronger dance travel. Save the comparison timeline in temporary storage during authoring. Use the better take as the source for the repeat.
5. Map the first hook, at least one return, the signature transition or standout isolated hit, and the first hard opening before placing verse filler. In quieter passages use sustained movement, exposed pickups, or short recovery space where the recording supports it.
6. Put checked cues in `musicalCues` with a name, absolute `time`, `hand`, and `kind`. A `hit` needs contact within 25 ms. A `rise` needs a rail climbing at least 0.20 units by the cue. A `dodge` needs the side wall within 60 ms and the matching open-side target within 120 ms with at least 0.27 units of lateral clearance. Include `minY` if the intended response needs a specific height. For an exposed peak with both hands, check the exported visual shape separately.
7. For songs of **2:30 or less**, put a demanding figure or fast weight shift on the first clear phrase, with a readable setup. Review the first eight seconds against the hardest later phrase. Use clear picking, vocal, or bass attacks in a quiet opening. In **I Don’t Sleep**, use the first bass entrance at 7.387 s as the first hard landing and use the quiet pickup only where it gives the movement a cue. Aim for the existing short-song figure target around 25% where the music supports it.
8. Fill the intervening sections with a consistent groove and audible reasons for changes of step and height. Keep long, plain holds for exposed sustained sound or brief recovery. Put visible targets at important rail turning points. Give each half an eight-second dance passage outside the opening and keep both stacked crossing directions readable.
9. Review every standout peak with `music_peaks.py`. Give it a distinct shape or impact with room to read. Reuse the cue move when it already answers the peak. Add a `peakWaivers` time and precise reason only when the music calls for leaving that hit open. For a new chart, use the publish gates as the baseline. The mapping guide reserves style waivers for feedback on a played and liked chart.
10. Use `recraft.py --dry-run` to find candidate swaps after the song-specific cues, transitions and original figures are in place. Inspect each proposal near a signature or wall lean. Keep cue accents, intentional space and recognizable returns through the movement pass. Use `--fit BAR` when you need a legal larger replacement at an existing start. [Move definitions](../../mastersynth/moves/dance_moves.py)

## 3. Check and export one song at a time

Use the workspace virtual environment. The example uses Last Summer. Substitute the current ID, anchor, BPM, and half-open bar range.

```powershell
$chartPython = 'Chart Prep/.venv/Scripts/python.exe'
$songId = 'rPTLckV6caA'
& $chartPython -B -X utf8 'Chart Prep/song_analysis.py' $songId --bpm 85.995 --anchor 0.586
& $chartPython -B -X utf8 'Chart Prep/music_peaks.py' $songId
& $chartPython -B -X utf8 'Chart Prep/build_dance.py' $songId --check-only --bars 20 24 --cues
& $chartPython -B -X utf8 'Chart Prep/build_dance.py' $songId
& $chartPython -B -X utf8 'Chart Prep/dance_preview.py'
```

1. Inspect the opening phrase, primary hook, repeat, strongest transition, each long break, and final release. Show hand travel and trace from each earlier rail tail into the next hit. Keep the hands apart through the center, give wide reversals time, and trace the open side before every wall. Review quiet bars in the `--check-only` output against the sound.
2. After an edit, run `--check-only --bars START STOP --cues` for the affected bars and neighboring movement. Use `--compare PATH` while evaluating two timelines. Check the complete chart whenever an anchor, BPM, or global shape setting changes.
3. Make an offline playtest package with `--output` outside `Songs/`. Run the movement audit on that package. The runner below also executes the packaged challenge and cue checks used by `--publish`.

```powershell
$chartDraft = Join-Path ([System.IO.Path]::GetTempPath()) "$songId-playtest.synth"
& $chartPython -B -X utf8 'Chart Prep/build_dance.py' $songId --output $chartDraft
& $chartPython -B -X utf8 'Chart Prep/audit_charts.py' --package $chartDraft --details
@'
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path('Chart Prep').resolve()))
from build_dance import review_package
song_id, package = sys.argv[1:]
timeline = json.loads((Path('Chart Prep/dance') / f'{song_id}.timeline.json').read_text(encoding='utf-8-sig'))
raise SystemExit(bool(review_package(Path(package), timeline.get('musicalCues', ()))))
'@ | & $chartPython -B -X utf8 - $songId $chartDraft
```

4. Read the gate report. Check early travel and side changes, both full-size crossover routes, the two outside-opening dance passages, heights, reaches, figures, yellow targets, rail shape and speed, wall clearance, accidental overlaps, and the reported match rate to strong kick and snare attacks. The published hard minimum is 15% figures and 4% yellow targets. The short-song figure goal is 25%. Correct issues on the source timeline and retest the changed ranges and final ticks.
5. Confirm the archive has matching Ogg bytes and song-named art, a single populated Master difficulty, integer target and timeline keys, and playable start and end bounds. `pack_synth.verify(..., compatible=True)` and the publish command enforce the archive form. Note the final timeline path and draft path in the progress log.
6. Use `build_dance.py <id> --publish` to make the one current Master package for the song. Record the final hash and keep its editable timeline. Keep needed older drafts in the project history.
7. Finish and verify every catalog release. If game import or headset play happens after the catalog release, record Start, track-list cover, playback, and feedback separately from the offline checks. A useful note has `timestamp → what it felt like → one concrete change`.

## Song briefs

Times are elapsed in the exact prepared Ogg. A list of times names a place to listen or a measured attack as indicated. Confirm the sound and exact mapping before using it as a checked cue.

### 1. Charli XCX — Move Me (Gravagerz Remix) · `kc7WnIPIMsw`

- **Opening, 0:00–0:05.** Use the vocal pickup to set the direction and the measured **1.891 s** kick to land a wide paired sweep. Be moving through a pendulum or fast height trade before the opening phrase finishes.
- **Title, around 6.68 and 13.28 s.** Use the recurring title vocal for a repeatable height change. The automatic captions identify the phrase. Measure the main vocal accent independently from the bass.
- **Break and return, 0:52–1:04.** Fold the movement low at the break, expand on the re-entry near **57.3 s**, and place a distinct landing on **61.889 s**. Compare **60.88 → 100.60 s** for the repeating bass phrase. Use the other upper hand on the return.
- **Finish.** Give the last accents direction, then release on the thinning texture around 2:01.3. [Requested remix and captions](https://www.youtube.com/watch?v=kc7WnIPIMsw)

### 2. cursedcry — Your Lips Are My Cigarette · `JntPGNh-6kI`

- **Opening, 0:00–0:08.** Begin with high-low tonal pickups near **0.065 s** and a traveling cross at the first kick around **2.873 s**. Use **7.039 s** for the first strong directional reset. Take the quick replies from the measured subdivisions of the evolving half-time grid.
- **Title returns near 31.47 and 75.22 s.** Try a short vocal curl and give its held ending room. Use the same core rhythm for the later phrase and check the adjusted time between its contacts against the timing guide.
- **Short vocal group, 0:51.6–0:56.** The lyric reference marks a group near **52.65 s**. Verify the spacing. If the three sounds read distinctly, make a three-contact height climb with one preparatory shift, and use the later bass entry to send the hands out again.
- **Finish.** Preserve the quicker pressure toward the last section and let the last tonal hits near 1:38 fall away. [Requested audio](https://www.youtube.com/watch?v=JntPGNh-6kI) · [Synced lyric reference](https://lrclib.net/api/get/36036056)

### 3. Ernar Kaldynov — Freestylo · `r2QlrxIkwjw`

- **Opening strums, 0:00.55–0:08.70.** The slower pulse is around 95 BPM. Start with alternating wide hand travel, add fast replies on clear intermediate plucks, and give **1.806** and **6.790 s** contrasting heights.
- **Loose middle, 0:08.70–0:24.89.** Use the prepared free-time attacks around **9.024, 12.063, 17.281, 22.414, 24.365 s** as the first candidates. Follow the rhythm the live performance gives each contact. Use steps and curls with enough room across the gaps.
- **Fast entrance at 24.888 s and lift at 32.666 s.** Bring the original strum pattern back at the faster rate, about 139 BPM locally, and turn the later lift into an opposite-side landing.
- **Finish, 0:48–0:54.** Give **50.256 s** a visible weight shift, then use measured strums in the slowing exit. [SuperStar KZ performance](https://www.youtube.com/watch?v=r2QlrxIkwjw)

### 4. Stonebank feat. EMEL — Be Alright · `bv-behb83H8`

- **Opening and first vocal, 0:00–0:23.** Carry the early beat through a compact step. The opening low attacks give it shape. Make room for the first vocal as the texture changes.
- **First refrain near 45.227 s.** Use a rising hand path for the vocal lift. Find the held ending near **54.5 s** and connect it with a curved rail that releases into the next phrase.
- **Chopped vocal and drop, 1:18–1:33.** The captions mark truncated vocal calls around **80.433, 83.200, 85.967, 88.733 s**. Confirm the chopped attacks in the Ogg. Repeat a catch-and-cut motion, tighten the last pickup, and give **90.410 s** the largest landing in this phrase.
- **Middle and final drops.** Use **135.587** and **158.171 s** to distinguish the next lift and the hard re-entry. Compare the first drop with the measured return at **225.941 s**. Keep the hook step, trade the rail lead, and close the final drop with a different rotation. [Requested lyric video](https://www.youtube.com/watch?v=bv-behb83H8)

### 5. Вирус — Просто рядом иди · `0HsybYhItKI`

- **Intro and title, around 0:14.3.** Audition the early pickup near **0.993 s** and the quiet lead-in. Give the title around **14.559 s** a compact side step and high reply. The main bass grid starts near **14.274 s**.
- **Title return near 1:22.1.** Keep the same rhythmic shape and reverse the lead. Identify the sung accent separately from the fuller drums using the Russian captions as a location aid.
- **Break and return, 2:04.9–2:18.1.** Pull the hands inward across the quieter pocket, then open into a fuller side landing on the measured **138.051 s** return.
- **Last lift, around 2:59.2.** Compare the early and late matched excerpts **40.96 → 178.00 s**. Use the recurring figure and widen its closing return through the fade setup. [Requested upload and captions](https://www.youtube.com/watch?v=0HsybYhItKI)

### 6. Frankie Valli — Grease · `8gqiyqu1GVE`

- **Opening and groove.** Establish the disco step on **0.349 s** and brighten it with an upward point at **8.057 s**. Use the snare as the answering hand and the kick for the body lead. Fit the tempo changes from the variable guide.
- **Title call and backing answer, around 0:53.0–0:54.0.** Use a recognizable `disco_point` shape for the lead phrase and a short return for the backing answer. Locate the exact sung attacks in the requested upload. A remaster and synced lyric timing place the call, with timing drift relative to this upload.
- **Returns, around 1:30, 2:16 and 2:48.** Keep the point-and-answer rhythm. Swap lead on the second chorus. Use the low accent at **167.973 s** for the widened late reprise. Compare the matched groove around **57.08 → 94.20 s**.
- **Finish, around 3:08–3:10.** Use the last clearly audible accented phrases and taper movement into the fade. [Requested upload](https://www.youtube.com/watch?v=8gqiyqu1GVE) · [Waveform comparison remaster](https://www.youtube.com/watch?v=ZC7v2gFsCz0) · [Synced lyric reference](https://lrclib.net/api/get/16482055)

### 7. Koda — Outside · `GY_SePY0EPI`

- **Opening, 0:00.42 onward.** Use the low pulse to start a full sway with quick syncopated replies. Mark the first two title calls near **7.413 and 8.571 s**. Send the second call to the other side and keep the spacing.
- **Question and response, 0:35.8–0:44.1.** Let one hand hold through the vocal line and give the answer a distinct contact. Compare the paired peaks near **36.826 and 41.486 s** with the printed vocal timing.
- **Title repeats near 54.012 and 55.175 s.** Bring the opening sway back with opposite lead and higher finish. The two measured pairs are about 1.16 seconds apart within each pass. The lyric video identifies which repeated calls they belong to.
- **Reduced texture and ending.** Give the sparse material around 1:15 room to reset. Audition the later calls around **119.259 and 120.451 s** and scale the shape down for the fade. [Requested lyric video](https://www.youtube.com/watch?v=GY_SePY0EPI)

### 8. Alex Heflin — Back in the 90’s guitar ending · `DhjtT3ojvFU`

- **Opening plucks, 0:00–0:05.6.** Start the hand exchanges with the first clear picking near **0.080 s** and make **4.151 s** the first wide landing. Light instrumentation leaves room for precise, demanding hands.
- **Picking repeats.** Compare **4.76 → 14.12 s** and **18.92 → 28.28 s**. The pick figure recurs about 9.36 seconds later. Use closely spaced taps along moving rail arcs and trade the lead on the return. Check on eighths and distinguish the full-beat accents.
- **Middle and ending.** Give **19.376** and **23.796 s** two different visible turning points, then use a sharp pickup into the chord around **37 s**. Let the last note ring. [Requested credits excerpt](https://www.youtube.com/watch?v=DhjtT3ojvFU)

### 9. Sarcastic Sounds — I Don’t Sleep · `9nvytHNsz5M`

- **First bass entrance, 7.387 s.** Use the first low hit as a hard side landing and the early **8.137 s** snare for a high answering reach. Use the 161 BPM subdivision layer for quick contacts over the 80.5 BPM step.
- **Voice and first title, 0:16.5–0:22.2.** Audition the spoken pickup near **17.10 s**, the sung title around **18.73 s**, and the measured reply at **19.306 s**. Give the title a distinctive low-high response that the player can recognize when it returns.
- **Returns near 30.49, 54.79 and 78.59 s.** Keep the same sung rhythm. Switch the lead or side of the response when the mix opens. Use **31.234** and **78.936 s** as measured checks against the reference windows.
- **Finish near 1:39.5.** The video shifts to separate end-card material after a gap. Audition the quiet remainder of the main fade and choose its finish. The peaks near **107.371** and **112.449 s** sit under that end card. [Requested video](https://www.youtube.com/watch?v=9nvytHNsz5M) · [Synced lyric reference](https://lrclib.net/api/get/4922293)

### 10. Phil Collins — Son of Man · `tiBaBca7-rY`

- **Opening drums, around 0:00.48–0:16.** Begin with alternating upper and lower drum responses. Use the measured attacks at **11.040** and **16.148 s** to distinguish the early lift and the vocal backing.
- **Climb and title refrain, 0:34–0:48.** Follow the upward lyric around **34.8–38 s** with a rising rail and use the title refrain around **41.8 s** for a high-contact payoff over a side step. Confirm the precise crest and let the next phrase carry the release.
- **Refrain returns around 82.4 and 130 s.** Reuse the contour, exchange the high hand on the second pass, and make the last exit wider. The lyric video waveform aligns to this Ogg with a 0.124 s offset in five sampled windows. Its displayed text gives phrase windows.
- **Closing vocal calls, around 2:27–2:34.** Time separate contacts to the calls and let the drum accents drive the other hand. Reserve the largest final reach for the strongest checked attack. [Prepared soundtrack upload](https://www.youtube.com/watch?v=tiBaBca7-rY) · [Waveform-aligned lyric video](https://www.youtube.com/watch?v=cixCzJQhCx0) · [Synced soundtrack lyric reference](https://lrclib.net/api/get/9184651)

### 11. Johnny Orlando — Last Summer · `rPTLckV6caA`

| Title pass | Three waveform candidates in the lyric windows | Movement test |
| --- | --- | --- |
| First | **59.190, 60.248, 61.286 s** | Climb through three positions with a change of side on the second call. |
| Second | **103.844, 104.892, 105.939 s** | Keep the climb and second side change. Switch lead or exit through the other hand. |
| Final | **137.328, 138.380, 139.428 s** | Use the fullest travel for the same sequence and let the final sound resolve into the outro. |

- **Start around 0:00.586.** Establish a readable pulse and add a compact side push into the measured **17.331 s** peak. Keep space around the vocal pickup to each title sequence.
- **Prototype the first chorus before the rest.** Loop 0:58.2–1:02.6. Each title candidate is approximately 1.05 seconds from the next. Match the vocal syllables at 0.75×, then confirm at 1×. Compare a left/right/left body path with three rising contacts that use a short curved rail on the held ending. Keep the one that best matches the words and leaves the next verse entrance comfortable.
- **Repeat the movement and preserve the three calls.** The video shows each title entry separately. The Ogg onset candidates repeat in each chorus at consistent offsets. Run the packaged cue check for all nine contacts after the gesture has been shaped at each energy level. [Official lyric video](https://www.youtube.com/watch?v=rPTLckV6caA)

### 12. Beyoncé — Sweet Dreams · `JlxByc0-V40`

- **Video intro and opening call.** The sound design and vocal pickup are part of this edit. Audition the scream near **24.973 s** for a rising rail, then give the first switch call near **33.827 s** a sharp, distinct movement.
- **Title and switch gestures.** Give the title refrain near **73.471 s** a traveling high-low pair. Use **74.042 s** as a nearby measured hook accent. Audition the switch near **80.921 s**, then compare its returns near **144.126** and **191.375 s**. Keep the switch recognizable when the main hook swaps lead.
- **Bridge and payoff.** Give the vocal near **168.659 s** a held hand path with a later handoff, then bring the full traveling hook back near **183.608 s**. For the ending around **238.352 s**, try a falling or closing version of the switch motion and check the last audible release. [Official video captions and audio](https://www.youtube.com/watch?v=JlxByc0-V40)

### 13. Kanye West — POWER · `L53gjP-TtGE`

- **Chant from about 0:00.18.** Set a demanding wide chant step immediately and use selected 154 BPM subdivisions for compact inside replies. Give **1.751**, **7.987** and **11.733 s** different visible landings on the way into the verse.
- **Title hook at 25.108 and 62.508 s.** Use the recurring vocal rhythm for one recognizable body shape. Reuse the same timing idea and put the opposite hand on the upper route at the return. Both title starts have caption and waveform support.
- **Exclamations and sample.** Compare the exclamations around **44.958** and **57.534 s**. Choose the exact attack from the audio, leave space around it, and try a dodge if the syllable and approach can support it. Give the angular sample near **34.465** and **84.329 s** its own short reply with the same shape each time.
- **Finish.** Use the exact music-video edit and release into the main musical tail near 1:30. Give the last contact a clear ending before the end card. [Official video edit and captions](https://www.youtube.com/watch?v=L53gjP-TtGE)

### 14. John Denver — Annie’s Song · `RNOTF-znQyw`

- **Opening waltz.** Begin around **0.938 s** on the recurring guitar bass. Give the three beats different roles, with a step on the bass and two flowing hand changes. Audition the first vocal arc in 0:08–0:11 and give **8.935 s** a payoff where it fits.
- **Verse recurrence and held ending, 0:37–0:46.** Use **38.552** and **43.446 s** as waveform landmarks around the tracked vocal line. Bring back the waltz step, then let its held ending lower the rail into the next line. Compare the late verse around **126 s** with the opening shape.
- **Breath and restart, 2:30–2:34.** Place the short attacks at **150.443, 151.760 and 152.868 s** by elapsed time, then restart the waltz from the separately anchored phrase at about **153.803 s**. Keep the three-beat count audible through the end of the structured section.
- **Cadence.** Give **170.592 s** its own visible landing. Check the softer final attack near **171.695 s** and allow the ring to release. [Requested official audio](https://www.youtube.com/watch?v=RNOTF-znQyw) · [Published waltz meter reference](https://www.musicnotes.com/sheetmusic/john-denver/annies-song/MN0204169_D5) · [Synced lyric reference](https://lrclib.net/api/get/12568365)

### 15. The White Panda — Shooting Superstars · `ho7wc9PGGE0`

- **Recognizable synth, 0:00.424 and 0:04.265.** Teach the synth shape early with a high-low hand change that feels the same when the figure comes back. Add body travel as the breakbeat fills in.
- **Full entry, 0:23.462–0:28.745.** Keep the synth gesture and give the rap its own answering accents. The stronger entry deserves a full side sweep with room to reverse. Compare how it feels around **23.84 → 39.20 s**.
- **Low break and late lift.** Give the thinner texture around **111–116 s** a short voice-led recovery. Make **150.204 s** a broad push and compare the later repeat around **173.64 s** before choosing the final synth response.
- **Finish.** Keep the recognizable synth hand pattern until the thinner last phrase and make the final physical release clear. [Requested version](https://www.youtube.com/watch?v=ho7wc9PGGE0) · [The White Panda’s upload identifies the mashup layers](https://www.youtube.com/watch?v=jGskWuz7Rwg)

## Progress and release checks

For each song, record `grid checked`, `signature timings checked`, `source complete`, `draft audit passed`, and `published`. Keep a short record of the exact cue times, chosen gesture, variation on the return, and build hash.

The release is the completed catalog in `Songs/`, verified offline against the exact recordings and source timelines. Any hands-on feedback is a follow-up to the completed release.
