# Master Chart Generator Upgrade and Two-Song Pilot

Make it easier to generate original Master charts that feel like dancing. Prove the workflow first on **Under Control** and **BLKKK SKKKN HEAD**, then use it to recraft the other songs. Follow the [mapping guide](../AGENTS.md). Use the [two-song rebuild](Dance%20Rebuild%20-%20BLKKK%20SKKKN%20HEAD%20and%20Under%20Control.md) for existing timelines and headset history, and the [batch plan](Dance-First%20Master%20Chart%20Batch.md) for later songs’ musical landmarks.

## Status and scope

- **Current work.** Shared package compatibility, repeatable generation, phrase diagnostics, and two pilot charts. Under Control tests straight-time paired travel. BLKKK SKKKN HEAD tests triplet phrasing, sparse vocals, and a trimmed recording.
- **Queued work.** Recraft the other 11 titles after the pilots prove the workflow. Apply the reference techniques according to each song’s arrangement.
- **Files.** On 2026-12-08, all 13 exports moved from `Songs/` to [the dated archive](../Chart%20Prep/archived-exports/2026-12-08/). Every destination SHA-256 matched its original. The prepared audio, covers, editable chart sources, and headset baselines remain available. The [BLKKK dance refinement](#blkkk-skkkn-head-dance-refinement) is the current local export.
- **Playback evidence.** Load test C started in the game and A did not. The historical comparison isolates the Ogg ZIP entry attributes. The two current dance headset packages match the working attribute and pass offline validation. Their latest documented game status is **playback unconfirmed**. [Headset test records](Dance%20Rebuild%20-%20BLKKK%20SKKKN%20HEAD%20and%20Under%20Control.md#status-log)

## Start here

Use **F** for [Under Control](../Chart%20Prep/dance/pilot-review/melody-pilot/Under%20Control/) and the [dance refinement](#blkkk-skkkn-head-dance-refinement) for BLKKK SKKKN HEAD. Under Control F follows the upper synth cues, opens the chorus into longer gestures, and uses 17 charted walls. The [E comparison](../Chart%20Prep/dance/pilot-review/comfort-pilot/) retains the earlier reach pass for both songs. [D](../Chart%20Prep/dance/pilot-review/variety-pilot/) keeps the variety test and [C](../Chart%20Prep/dance/pilot-review/system-pilot/) keeps the system pilot. **A** is the original v1 under [dance/headset](../Chart%20Prep/dance/headset/), and **B** is the [earlier three-move test](../Chart%20Prep/dance/pilot-review/2026-12-08/). The in-game titles are identical across variants, so keep one package per song installed for each pass.

| Work order | Status | Result |
| --- | --- | --- |
| 1. Baseline A and B | Verified offline | Both variants resolve to the intended assets. |
| 2. Shared writer | Implemented | Eleven automated checks passed, including reach and melodic cue regressions. Temporary repacks of all 13 archived maps preserved their audio, covers and chart events. |
| 3. Read-only diagnostics and staging | Implemented | Both timelines rebuild. Section checks show entry and exit, and strict preview rejects a missing variant. |
| 4. Compare the marked passages | F for Under Control, dance refinement for BLKKK | Both exports are clear in the movement audit. Game Start and headset feel are pending. |
| 5. Recraft Whine Dat, then the batch | Queued | Begin after the pilots confirm the workflow in the headset. |

The [test sheet](#5-stage-and-verify-the-two-song-pilot) has the earlier pilot packages and playback windows.

## BLKKK SKKKN HEAD dance refinement

The Master package is in [Songs](../Songs/Kanye%20West%20-%20BLKKK%20SKKKN%20HEAD%20%28Master%29.synth). This pass starts from comfort pilot E as the latest saved BLKKK chart. The [timeline](../Chart%20Prep/dance/q604eed4ad0.dance-refinement.timeline.json) and [resolved chart](../Chart%20Prep/dance/q604eed4ad0.dance-refinement.json) use the same explicit Ogg, 130.128 BPM and 55.286 s anchor. The grid analysis shows onset drift medians within 4 ms across the kick-rich sections. The earlier bookmarks are preserved and four mark the revised passages.

| Ogg playback window | Change to feel |
| --- | --- |
| **0:55–1:05**, **1:32–1:42**, **2:16–2:27** | Scoop across the sustained section, thread one hand below the other, land on the open side, then lift on the late triplet accent. Switch lead on the second chorus. Put the left hand high in the final crossing and let the right hand answer. The first staggered rebound follows the drums at **1:04.508**. |
| **1:13–1:18**, **2:34–2:39** | The right-hand call picks up on beat three. The first left-hand answer rises out of the low step at **1:15.574**. The reprise holds the higher accent at **2:37.647** and falls into the last taps. |
| **3:00–3:07** | Let a staggered rebound answer the shoulder rolls. Give the last high pair space to read at **3:06.388**. |

| Check | E | Dance refinement |
| --- | ---: | ---: |
| Master targets | 809 | 814 |
| Targets per second over mapped span | 4.38 | 4.41 |
| Rail heads | 153 | 157 |
| Wall segments | 114 | 98 |
| Modeled mean hand travel, units/s | 1.45 | 1.42 |
| Movement audit flags on exported ticks | 0 | 0 |

The existing phrase-led profile reports average travel as a review metric. The sustained sections alternate scoops, crossings and lifts. Each four-bar triplet chorus adds three targets and the last four bars give back nine. The package passes all other metrics, archive compatibility, and the movement checks in both the resolved chart and the export. The exact Ogg and cover decoded successfully. Package SHA-256 is `277715af584bb9add37a270f1a63d0f84c7fd88b86202fa01edc893fee278909`. Game import and headset feel are pending for this build.

Headless Chrome rendered seven playback windows at 1× with hand travel on. The windows covered the entrance, all three crosses, both vocal answers and the finish. Playback reported no buffering or media errors. The center crosses on exported ticks stay within 0.16 units of lateral overlap and keep at least 0.54 units of vertical separation. Notes and walls outside the edited passages match E.

```powershell
$chartPython = 'Chart Prep/.venv/Scripts/python.exe'
& $chartPython -B -X utf8 'Chart Prep/build_dance.py' q604eed4ad0 --variant dance-refinement --check-only --bars 2 4 --compare comfort-pilot --cues
& $chartPython -B -X utf8 'Chart Prep/dance_preview.py' --variant dance-refinement --require-variant --no-open
& $chartPython -B -X utf8 'Chart Prep/audit_charts.py' --package 'Songs/Kanye West - BLKKK SKKKN HEAD (Master).synth'
```

In the cue grid, scan the snare and voice bands independently of kick and bass. The values come from the full mix. Use the preview to hear which sound the movement should follow. Compare the same bars before and after each edit, then follow each hand from the preceding rail into the phrase and through its exit. Append `#q604eed4ad0` to the preview URL to open BLKKK directly.

## 1. Establish the baseline

1. Run commands from the workspace root with the existing Python environment.

   ```powershell
   $chartPython = 'Chart Prep/.venv/Scripts/python.exe'
   $chartBaselines = @(
       'Chart Prep/dance/headset/Sebastian Gampl - Under Control (Master).synth'
       'Chart Prep/dance/headset/Kanye West - BLKKK SKKKN HEAD (Master).synth'
   )
   & $chartPython -B -X utf8 'Chart Prep/dance_moves.py'
   if ($LASTEXITCODE -ne 0) { throw 'Move self-check failed' }
   & $chartPython -B -X utf8 'Chart Prep/dance_metrics.py' --sections @chartBaselines
   if ($LASTEXITCODE -ne 0) { throw 'Baseline metrics failed' }
   ```

2. Verify each prepared Ogg against `sha256` in [timing.json](../Chart%20Prep/timing.json). Read the exact BPM and anchor from the pilot timeline. The anchor expresses absolute song time. The editor offset expresses the same grid phase within one beat. Event timestamps stay on the original recordings.

   | Song | ID | Pilot baseline | BPM | Anchor |
   | --- | --- | --- | ---: | ---: |
   | Sebastian Gampl — Under Control | `E2oArmXzPfo` | [v1 timeline](../Chart%20Prep/dance/E2oArmXzPfo.v1.timeline.json) | 96 | 0.482 s |
   | Kanye West — BLKKK SKKKN HEAD | `q604eed4ad0` | [v1 timeline](../Chart%20Prep/dance/q604eed4ad0.v1.timeline.json) | 130.128 | 55.286 s |

3. Use BLKKK’s existing explicit recording with the 32.310 s source cut. Use bookmarks and audio positions measured in the packaged Ogg. At an unfamiliar cue, start with the per-beat analysis file and listen to the recording. An onset score only suggests that a sound occurred.
4. Record the baseline timeline and package hashes. Note any new headset evidence that changes the chosen comparison. The placement instructions below were tested against v1. If a different version becomes the baseline, locate the corresponding section and verify both neighboring phrases before applying the move.
5. Use the [game-confirmed Under Control v2](../Chart%20Prep/Under%20Control%20%28Master%20v2%20headset%20baseline%29.synth) as the compatibility control. Use the v1 packages under [dance/headset](../Chart%20Prep/dance/headset/) as choreography comparisons.

**Prep verified.** The 21 existing moves passed their self-check at 96 and 130.128 BPM. A and B matched the prepared audio hashes, both Oggs decoded fully using the existing `audio_grid.ffmpeg()` fallback, and both onset files matched the pilot BPM and anchor. A target counts are 1,251 and 798.

If the Python environment is missing, recreate the local environment using Python 3.13 and install [requirements.txt](../Chart%20Prep/requirements.txt). For a clean machine, the existing commands are `py -3.13 -m venv "Chart Prep/.venv"` and `& $chartPython -m pip install -r "Chart Prep/requirements.txt"`. If an onset file is missing or its BPM or anchor differs, regenerate by song. Back up the existing analysis file before replacing stale data.

```powershell
& $chartPython -B -X utf8 'Chart Prep/song_analysis.py' E2oArmXzPfo --bpm 96 --anchor 0.482
& $chartPython -B -X utf8 'Chart Prep/song_analysis.py' q604eed4ad0 --bpm 130.128 --anchor 55.286
```

For browser comparison, run the two commands in separate terminals. Append `#E2oArmXzPfo` for Under Control or `#q604eed4ad0` for BLKKK to the displayed localhost URL to open that chart directly. Select a nearby bookmark and play with **Show hand travel** on. Seek with the native audio control. The preview’s shortcut buttons may be disabled for dance sources that lack clip fields.

```powershell
& $chartPython -B -X utf8 'Chart Prep/dance_preview.py' --variant variety-pilot --require-variant --port 8811 --no-open
& $chartPython -B -X utf8 'Chart Prep/dance_preview.py' --variant comfort-pilot --require-variant --port 8812 --no-open
```

To confirm which source loaded, request `/charts/<actual-id>.json` and count `notes`. Expect **1,190 / 1,236** for Under Control and **747 / 809** for BLKKK, D first. `--require-variant` returns 404 when the requested source is missing. Keep it on for comparisons.

**Preview verified.** Headless Chrome played both E charts from the start to the audio end at 1×. Under Control reached **4:46.454** and BLKKK reached **3:12.903**, with zero seeks, waits, or player errors. Use §4.3 to judge musical fit in the headset.

## 2. Use one compatible writer for both generators

### 2.1 Reproduce the packaging difference

1. Open one archived package, one current dance headset package, and the v2 control with the project’s `pyzipper` reader. Find the Ogg member through `beatmap.meta.bin` → `AudioName`. Read `ZipInfo.external_attr`, compression, and AES settings from the archive itself.
2. Capture the metadata key order, supported difficulties, editor offset, and the Ogg, cover, and chart payloads. Compare parsed JSON for chart content and compare key order directly. Use payload or event comparisons for separate builds because AES changes the package bytes on each write.
3. Run [synth_diff.py](../Chart%20Prep/synth_diff.py) for JSON shape and member layout. It currently omits `external_attr`, so read that field separately until the checker is extended.

**Prep verified.** All 13 archived packages had Ogg `external_attr = 0x01800000`. The control and current dance headset packages had `0x81B60000`. Temporary repacks of the legacy BLKKK and Whine Dat sources using the dance writer passed verification and preserved the Ogg and cover bytes, note and rail events, walls, lights, effects, and bookmarks. Their editor offsets became **417 ms** and **107 ms** respectively. These were offline packaging tests.

### 2.2 Shared writer and regression checks

1. [pack_synth.py](../Chart%20Prep/pack_synth.py) owns ZIP layout, editor key order, and crouch serialization. The dance compiler still controls whether the source includes crouches. Both entry points use the same validated writer.
2. Keep the proven member order, song-specific Ogg name, AES-256, Ogg timestamp, deflate level 5, and `0x81B60000` attribute. The shared writer verifies a same-directory temporary package and checks crouches against the expected payload before it replaces a target.
3. Run the automated regression checks when changing packaging, timeline validation or the current pilot.

   ```powershell
   & $chartPython -B -X utf8 'Chart Prep/test_pilot_workflow.py' -v
   ```

4. Normalize the offset where `make_chart()` puts `Offset` into new metadata so source reconstruction and package verification agree. Keep the existing validation of the raw input. For valid inputs calculate `period_ms = 60000 / bpm`, round `offset_ms % period_ms`, and use zero if the rounded result reaches the next beat. Cover **482 ms at 96 BPM → 482**, **55,286 ms at 130.128 BPM → 417**, **7,726 ms at 126 BPM → 107**, and **1,951 ms at 123 BPM → 0**. Leave `tick(seconds)` and all event times in absolute audio seconds.
5. Add an opt-in compatibility verifier for newly written archives. Check the Ogg attribute on the member named by metadata. Compare key sequences directly and check encrypted member strength. Keep ordinary `verify()` able to read older layouts. Expose a row for the Ogg attribute in `synth_diff.py`. Its cross-song shape report can flag legitimate differences such as note types, so use identical content and explicit field assertions for the writer regression.
6. Exercise the **legacy wrapper** via `pack_synth.py pack` with `Chart Prep/charts/q604eed4ad0.json` or `vLim2Uxn5DM.json`, the matching Ogg and PNG, and a temporary output. Exercise the **dance wrapper** via `pack_dance()` on the generated v1 sources. Use a temporary output and the same title as A. Separately run one dance case from the existing crouch-enabled source or build to confirm all three Master crouches survive.
7. For the legacy comparison use the matching archived export. For the dance no-crouch comparison use A. Assert equality for `Track`, `Slides`, `Lights`, `Effects`, `Crouchs`, and `Bookmarks` with identically named inputs. Assert identical Ogg and cover bytes and the expected header offset. Ignore `ModifiedTime` and AES ciphertext in content comparisons. Assert AES strength, Ogg attribute, integer target keys and event ticks, and only Master populated for new output. Use `audio_grid.ffmpeg()` with `-v error -xerror -i <audio> -map 0:a:0 -f null -` for full Vorbis decode.
8. Use a focused regression test to make the temporary verification fail after writing. Start with a pre-existing destination containing known bytes. Require those bytes to survive and the temporary file to be cleaned up. Test both successful paths before changing the CLI.
9. Use `--stage NEW_FOLDER` for the pilot. The command keeps real titles and writes the package, timeline, and editable chart together after verification and zero failed gates. It refuses to overwrite an existing folder. `--publish`, `--release-copy`, `--stage`, and `--check-only` are mutually exclusive. Ordinary drafts retain their existing locations.

**Acceptance.** Both entry points produce the proven archive layout. The content comparisons and failure-path checks pass. Record the eventual game Start result independently.

## 3. Make local iteration repeatable

1. Use [dance_moves.py](../Chart%20Prep/dance_moves.py) as the move library and [build_dance.py](../Chart%20Prep/build_dance.py) as the timeline compiler. Draw timing and energy cues from [song_analysis.py](../Chart%20Prep/song_analysis.py). Reuse [dance_metrics.py](../Chart%20Prep/dance_metrics.py) and [audit_charts.py](../Chart%20Prep/audit_charts.py) for diagnostics.
2. Read the current timelines ([Under Control F](../Chart%20Prep/dance/E2oArmXzPfo.melody-pilot.timeline.json) and [BLKKK E](../Chart%20Prep/dance/q604eed4ad0.comfort-pilot.timeline.json)). To repeat staging from the workspace root, choose a new run directory. To change choreography, copy the timeline to a fresh variant and use that variant in the same commands.

   ```powershell
   $pilotStage = 'Chart Prep/dance/pilot-review/latest-rerun'
   & $chartPython -B -X utf8 'Chart Prep/build_dance.py' E2oArmXzPfo --variant melody-pilot --stage "$pilotStage/Under Control"
   if ($LASTEXITCODE -ne 0) { throw 'Under Control build failed' }
   & $chartPython -B -X utf8 'Chart Prep/build_dance.py' q604eed4ad0 --variant comfort-pilot --stage "$pilotStage/BLKKK SKKKN HEAD"
   if ($LASTEXITCODE -ne 0) { throw 'BLKKK build failed' }
   ```

   For a newly edited variant, an ordinary build without `--stage` writes its editable chart to the location used by the preview. Run the preview with `--require-variant`. The current preview sources are already in place.

### 3.1 Check flow without writing

```powershell
& $chartPython -B -X utf8 'Chart Prep/build_dance.py' E2oArmXzPfo --variant comfort-pilot --check-only --bars 74 76
& $chartPython -B -X utf8 'Chart Prep/build_dance.py' q604eed4ad0 --variant comfort-pilot --check-only --bars 10 12
& $chartPython -B -X utf8 'Chart Prep/build_dance.py' q604eed4ad0 --variant comfort-pilot --check-only --bars 54 56
```

1. The checker and build share the same rendering and source checks. The checker exits nonzero on invalid input or flow failures. Building handles the quantized ticks, archive checks, and chart-wide gates.
2. `--bars START STOP` includes the start, excludes the stop, and accepts negative bars. The command checks the whole source and always shows hard failures. The range limits the hand trace and advisory flags. The trace shows each hand’s entry and exit, rail tail, gap, and travel speed.
3. Use the regression checks in §2.2 to ensure the checker leaves disk untouched and identifies an unknown move, overlapping move, or rail tail after the cutoff.

### 3.2 Use the existing geometry and check the boundary cases

1. Call `audit_charts.movement()` on the generated candidate source for active-rail spacing, rail samples, and side-wall clearance. Its CLI defaults to legacy `charts/` and `Songs/` paths. Avoid that CLI for the B variants. Show stricter audit flags as review notes and compare them alongside the matching A window.
2. For same-hand transitions trace rail **tail → next target**, including both edges of an edited window. The existing build checks use **90 ms** minimum same-hand gap and **4.6 units/s** maximum jump. Check active rail samples against walls and the other hand. For a crossover, watch the vertical gap at the point where lateral order changes. Inferred travel between objects is a review signal because the player can choose a different path.
3. Check raw waypoint order and note/rail endpoints before time quantization. Validate that the final rail sample is earlier than the next object for its hand and fits inside the audio and the intended section boundary. The existing build’s `finishSeconds` check covers target heads. A long tail can cross a musical cutoff even when the head passes. Keep the package check on the actual tick-quantized archive.
4. Compare section pressure using **target count divided by fixed window duration** when comparing two versions of the same bars. The existing per-section density divides by active span and may differ. Use `dance_metrics.measure()` for diagnostic travel, crossing, and swaps. It models hand motion and gives no aesthetic verdict. Its short-window `None` result for fewer than eight targets means sparse data.
5. Use the smallest source change that fixes the observation. Do not remove a working quiet section just to improve whole-chart metrics. Keep working chart data for both flows and avoid adding batch-wide heuristics on the evidence of a single pilot.

### 3.3 Defer additional tooling until it earns its place

Use the two in-song windows for comparison first. For isolated audition only if needed, extend the existing sampler with selected move names and explicit timeline feel. The existing command guesses feel from BPM and samples the entire library. Keep its default behavior and check duration before writing a focused sampler.

**Acceptance.** A repeat run yields the same chart events. A faulty test phrase gets a local diagnosis with enough detail to fix it. The two pilot charts can be checked and previewed through the same documented commands.

## 4. Study the references and add three original moves

The local reference files under `Downloads/Synth Riders Custom Songs` start with `3728-`, `5785-`, and `368-`. Use the Master chart and chart-relative timestamps.

| Study window | Movement to adapt | Pilot |
| --- | --- | --- |
| Stronger **3:48.7–3:54.0**, reprise **4:11.3–4:16.6** | A long moving rail and short actions share the drop. The active role passes to the other hand on the return. [Artanis, #3728](https://synthriderz.com/beatmaps/3728) | Under Control riff and lead riff |
| Dragostea Din Tei **2:32.8–2:38.2** | A high arc, a short low shared sweep, and an arc handed to the other hand. [JustLookWhoItIs & Sodapie, #5785](https://synthriderz.com/beatmaps/5785) | Under Control instrumental answer, then the existing side step |
| Don’t Stop Me Now **0:27.9–0:34.8** | Spaced right-hand accents, a curling rail at **0:29.85**, then a left-hand answer with a faster rhythm. [Teebo, #368](https://synthriderz.com/beatmaps/368) | BLKKK SKKKN HEAD vocal bridge and reprise |
| Dragostea Din Tei **2:10.6–2:13.9** | Compact paired loops preserve lateral motion at a smaller scale. [JustLookWhoItIs & Sodapie, #5785](https://synthriderz.com/beatmaps/5785) | Later option for Whine Dat **1:09–1:16** |

### 4.1 Reuse the tested shapes

The three moves are installed in [dance_moves.py](../Chart%20Prep/dance_moves.py). Move event times are **zero-based beat offsets** inside a move. Coordinates use editor grid steps. The B timelines reproduce the original tests. C preserves Under Control and changes only the opening pair of BLKKK’s vocal answer at both appearances.

1. Run `dance_moves.py` after editing a move. Expect 41 moves and zero self-check failures, including the mirror transition for `arc_handoff` and the compact replacements used in E.
2. For B and C, the exact placements are below. To edit from A manually, replace the listed A records and **insert** the bar 75 record. Keep `beat: 1` and set `move`, `repeat`, `mirror`, and `alternate` explicitly. The bar 74 A record occupied both bars 74 and 75. B and C use one bar for each move.

   | Song | Replace records starting at bars | Ogg time | Move | Repeat | Mirror | Alternate |
   | --- | --- | --- | --- | ---: | --- | --- |
   | Under Control | 32, 80 | 1:20.482, 3:20.482 | `long_rail_with_accents` | 1 | false | false |
   | Under Control | 36, 84 | 1:30.482, 3:30.482 | `long_rail_with_accents` | 1 | true | false |
   | Under Control | 74 | 3:05.482 | `arc_handoff` | 1 | false | false |
   | Under Control | **Insert** 75 | 3:07.982 | `pendulum` | 2 | true | false |
   | BLKKK SKKKN HEAD | 10, 54 | 1:13.729, 2:34.880 | `vocal_rail_answer` | 1 | false | false |

3. In BLKKK C, the bar 10 and 54 move rows skip offset zero. At each bar’s beat 1, replace that pair with timeline accents at **left (2, −1)** and **right (4, −2)**. This keeps the timing and target count. The preceding rail tails and the rest of the vocal phrase are identical to B.
4. Keep the existing bookmarks when reproducing the candidates. Use chart time `anchor + (4 × bar + beat − 1) × 60 / BPM` for direct seeks. Check the riff and arc in separate windows so either can be kept or dropped on its own.

### 4.2 Refine against the music and adjacent phrases

1. **Under Control, bars 32–39 and 80–87.** Preview the preceding swing’s tail, the high riff above the low rail, the opposite lead at the second windmill slot, and the return to paired motion. B smooths four quarter-beat transitions in the original seed. Some flagged reaches and high targets in the surrounding rolls are inherited from A. If the entrance still feels abrupt, move the first accent nearer the previous rail tail and keep readable vertical separation. Check audible attacks before moving a note off its grid point.
2. **Under Control, bars 74–75.** Preview **3:03–3:13**. Check the transition out of `wall_sway`, the low handoff, the side step at bar 75 and the entrance to `side_shimmy`. The two-arc draft cut the modeled lateral movement sharply. B keeps one arc and uses a mirrored pendulum before the shimmy. If the step still feels planted, try nudging both low tails toward the next side before adding hits or a wall.
3. **BLKKK SKKKN HEAD, bars 10–11 and 54–55.** Audition the exact windows at 1×. Find the held sound for the right rail, then confirm the left-hand answer. The sparse-only experiment had zero modeled side changes in either window. B and C add two low right-hand accents at offsets **5** and **6 + T1**. The first is a bass-onset candidate and the second a voice-band onset candidate on both passes. C shortens both opening reaches. The left entry falls from about **3.98** to **2.65 units/s** and the right from **2.96** to **2.14 units/s**. Confirm that the shallower landing still accents the phrase.
4. Preview approaches, phrases, and exits at 1× with **Show hand travel** on. Also inspect the first playable entrance, the main hook and its repeat, and the finish on each pilot.
5. Change one aspect per pass. For a late reversal, adjust the rail endpoint or give the hand more travel time. For a bad crossing, separate the hands in height before they exchange lateral order. For a draggy phrase, restore a clear accent before increasing subdivision. For a wall issue, move or remove the wall after checking the cue and nearby active rail points.

### 4.3 Find and choose moves by what the music asks for

1. Select one cue and its reprise in the exact recording. Write down what each hand should follow and where the body should travel. For example, on the Under Control riff, test whether the moving low hand makes the high accents feel connected. Use the reference rail relationship as an idea for the move.
2. Mark the entrance, audible accent or sustain, tail, and next downbeat before choosing coordinates. If the recording has no held sound where a rail starts, align it to a real sustain or switch to a discrete hit. Keep gestures in the original map’s timing and geometry.
3. Make one variant against the current phrase. Change one choreography decision, such as a moving support hand, the opposite lead, or a gap before an answer. Mirror when the following motion supports it. If two edits affect the same transition, audition each first.
4. Play A then B from the same lead-in at 1×, through the next two beats. On the reprise, start with B to reduce order bias. Record **cue fit**, **body movement**, and **entry/exit comfort** as better, same, or worse than A, with one timestamp and observation for every “worse.”
5. Keep B if the cue reads more clearly or the movement feels better, with the other qualities at least as good. Keep A if B adds awkwardness or loses a groove that A already has. If listeners disagree, compare once more with one narrower change. Prefer the smaller intervention when both feel equally good.
6. Store a short example of any accepted pattern with song, bar, feel, musical layer, and a sentence about its entry and exit. On the next song, find matching audio cues before choosing that pattern again.

**Verified.** A and B have identical packaged events outside the selected edit ranges, and the same audio, cover, titles, editor offsets, and bookmarks. C preserves Under Control B’s full event payload. In BLKKK, C differs from B at exactly two ticks, changing only the positions of the two targets at each entry. The stricter audit flags neither entry in C. Both C archives passed the sequence and required-onset checks, all 18 dance gates, and full audio and cover decoding. Musical fit and physical feel remain to be judged in playback.

| Comparison | A | Staged B |
| --- | ---: | ---: |
| Under Control, total targets | 1,251 | 1,204 |
| Under Control, first riff, 20 s at bars 32–39 | 124 targets | 106 targets |
| Under Control, bars 74–75, modeled side changes per minute | 89.6 | 44.3 |
| Under Control, whole-song rail share | 10.07% | 10.47% |
| Under Control, whole-song crossed time | 7.74% | 6.27% |
| BLKKK SKKKN HEAD, total targets | 798 | 780 |
| BLKKK SKKKN HEAD, each two-bar rewrite | 20 targets | 11 targets |
| BLKKK SKKKN HEAD, same two-bar windows, modeled side changes per minute | 50.9 | 17.8 |

The Under Control result is close to the crossing and rail floors. Recheck both after an edit. Use section data to find problems and the song to decide how much movement that section earns.

### 4.4 Break up long runs while keeping the motif

1. Run `build_dance.py <id> --variant variety-pilot --check-only`. Read the `variety` lines. They flag adjacent uses of a gesture lasting three bars or longer, including mirrors and named variants with the same underlying movement. This is a review cue. A sustained chorus or a readable groove can earn the full repetition.
2. Compare C and D at the same musical cue. Keep a motif long enough to learn. Change the answer by replacing the movement, rhythmic subdivision, or body action. For a quiet phrase, an arc passed between hands adds variety without turning the break into a busy section.
3. Before keeping a change, check the approach, the next move, and the song-wide metrics. Inspect the remaining long runs by ear and record why they work. Spread changes at phrase boundaries.

| Pilot | C runs of three or more bars | D runs | First windows to compare |
| --- | ---: | ---: | --- |
| Under Control | 4 | 0 | **0:20–0:31** switches from quick swings to slower traveling steps. **2:40–2:51** lets the wall leans open into a rail and step. |
| BLKKK SKKKN HEAD | 11 | 3 | **0:03–0:26** alternates stomps, crossings, and a one-hand roll. **1:23–1:32** and **2:44–2:53** use a handoff in the sustained break. **2:53–3:07** changes the outro’s body action twice before the final rolls. |

Under Control’s longest local run went from four bars to two. BLKKK’s went from five to three. The three BLKKK runs that remain are the early wall groove with omitted hits (**0:18–0:24**) and two sustained chorus rails (**0:57–1:03** and **1:34–1:40**). The final chorus substitutes a lifted wave at the end. D preserves the earlier pilot’s vocal answer entrances and Under Control’s hook events.

### 4.5 Make crossings and holds comfortable across the whole song

The whole-chart pass found wide simultaneous crossings, repeated targets during an opposing rail, steep turns between sections, and brief rail-speed spikes introduced when the export rounded the timings. E uses new, explicit move definitions and local exits. Earlier timelines still rebuild using their original move geometry.

| What the player was asked to do | E changes |
| --- | --- |
| Hold a crossed rail and catch a rapid pattern at the opposite edge | In Under Control at **1:20** and **3:20**, start the low rail on its own side, keep the high accents nearby, then trade the rail between hands. At **2:30**, the roll stays on the tracing hand’s side, and the low hold releases before the response. |
| Reach into both opposite corners at once | In BLKKK, bring the over-under pairs near center. The early crossing at **0:08** previews the shape. The rolls around **0:15**, **0:52** and **2:09** keep the active hand tracing its own side while the second hand makes a shorter hold. |
| End a lift or pickup with the hands facing away from the next move | Under Control leads into the hooks at **1:00**, **2:00** and **4:00** with both hands traveling toward the first landing. Its final lift closes toward the last hit. BLKKK’s fast pickups set up the next wall, sustained wave, or outro accent. |
| Reverse quickly while following a rail or wall | Shorten the sharp diagonal flicks. Let both hands lead the alternating wall steps. BLKKK’s chorus rails carry the torso side to side together. Their added waypoints smooth speed between exported ticks. |

| Packaged movement audit | Under Control D → E | BLKKK D → E |
| --- | ---: | ---: |
| Wide crossed contacts | 24 → 0 | 54 → 0 |
| Opposing rails with repeated hits | 8 → 0 | 13 → 0 |
| All movement audit flags | 227 → 0 | 289 → 0 |
| Modeled side changes per minute | 49.95 → 56.43 | 45.83 → 57.53 |

The audit estimates reach from chart geometry. The headset player supplies the physical check. E preserves the audio, grid, cover, bookmarks, quiet breaks, and recognizable returns.

To recheck a revision, run the source flow check, stage it, then read the exported ticks. Inspect both sides of any flagged time before moving a target. Look for ways to bring a cross toward center, give the rail to the answering hand, or prepare the next side at the preceding rail tail.

```powershell
& $chartPython -B -X utf8 'Chart Prep/build_dance.py' E2oArmXzPfo --variant comfort-pilot --check-only --bars 32 40
& $chartPython -B -X utf8 'Chart Prep/build_dance.py' q604eed4ad0 --variant comfort-pilot --check-only --bars 4 8
Get-ChildItem -LiteralPath 'Chart Prep/dance/pilot-review/comfort-pilot' -Filter '*.synth' -Recurse | ForEach-Object {
    & $chartPython -B -X utf8 'Chart Prep/audit_charts.py' --package $_.FullName --details
    if ($LASTEXITCODE -ne 0) { throw "Movement audit flagged $($_.Name)" }
}
```

### 4.6 Under Control F follows the lead line and varies the leans

The headset feedback identified near-identical left/right pulses, predictable alternating walls, and high notes that did not read as accents. The [F timeline](../Chart%20Prep/dance/E2oArmXzPfo.melody-pilot.timeline.json) was re-authored across the intro, drum and vocal phrases, three chorus arrivals, both riffs, and the finish. The grid remains **96 BPM**, anchored at **0.482 s**. Across the mapped song, 16-bar kick drift medians stayed between **−0.5 and +1.3 ms**. The mixed recording’s upper bands informed where to place high accents and holds.

| What to listen for | Under Control F |
| --- | --- |
| **0:59, 1:59, and 3:59** | Each bright pickup gets an isolated high rail head at about **:59.385**, then the chorus opens outward on a widening pair. |
| **1:26.729 and 1:28.916** | Two high right-hand contacts answer the bright riff attacks. The lower hand leaves room between its replies. |
| **2:06.416 and 4:06.416** | The returning chorus places its high contact on the later bright stab. The lead hand changes between the two returns. |
| **2:32.979 and 3:27.354** | The higher accents give the instrumental rise and lead-riff crest their own emphasis. |
| **2:43–2:58** | A held sweep and diagonal turn give way to a few leans. Two walls in the same lane at **2:53.607** and **2:54.857** punctuate the backbeat instead of alternating every beat. |

| Under Control comparison | E | F |
| --- | ---: | ---: |
| Targets | 1,236 | 1,037 |
| Side walls | 176 | 17 |
| Alternating wall runs | 16 | 0 |
| Half-beat target intervals | 68.3% | 57.7% |
| Mean modeled hand spacing | 0.40 | 0.53 |
| Exported movement audit flags | 0 | 0 |

The F timeline suppresses walls embedded in reusable moves with `useMoveWalls: false` and lists 17 walls explicitly. Its `phrase-led` profile reports low whole-song hand travel and crossing share as review items. Wall count and alternating runs are review items for all profiles. Speed caps, overlap, wall clearance, and reach checks still apply. The selected high targets landed about **9–15 ms after** the nearby measured upper-band peaks in the export. Listen through the phrases in the headset to confirm the musical interpretation and the feel of their hand paths.

```powershell
& $chartPython -B -X utf8 'Chart Prep/build_dance.py' E2oArmXzPfo --variant melody-pilot --check-only --bars 32 40
& $chartPython -B -X utf8 'Chart Prep/dance_preview.py' --variant melody-pilot --require-variant --no-open
```

Open the displayed preview URL with `#E2oArmXzPfo`. The riff crests and final high pickup have bookmarks. For comparison, serve `comfort-pilot` on a second port. The shared writer produced the same Ogg, cover, grid, lights, and effects in E and F. F retained the existing section bookmarks and added three for the melodic cues. The exported movement audit was clear, and eight browser windows played at 1× from the opening through the finish.

## 5. Stage and verify the two-song pilot

1. Run the existing strict build. Review the whole-chart gates and section metrics. Resolve errors at their source. Log a musical reason for any retained low-onset warning. If audio, BPM, anchor, or trim needs revising, check the timing near the beginning, middle, and end against audible hits.
2. Compare the archived test against the preceding variant. For a local revision, confirm absolute timestamps and note contents outside its edit ranges match. The E pass changes moves across each song. For that pass, verify the audio, BPM, offset, landmarks, and section bookmarks against D. Include rails whose heads or tails straddle a section boundary in the movement review.
3. Start with the ready real-title packages below. Compare Under Control with E and BLKKK with D. For a rebuild, use a new staging folder and keep the package hash beside the variant name and test notes. Use the standard no-crouch option for the first round.
4. Verify the staged packages against the manifest hashes and run the compatibility check from §2. Verify PNG decoding, full Vorbis decode, integer ticks, Master-only, editor key order, and Ogg entry mode. Preserve the exact prepared files and editable sources so the build can be reopened in the editor.
5. Prepare one test sheet with the two intended build filenames and these short playback checks.

   | Song | Test in the headset | What to feel |
   | --- | --- | --- |
   | Under Control | Start playback. Check **0:57–1:08**, **1:25–1:30**, **2:43–2:58**, and **3:58–4:08**. | Do the higher accents hit the phrases you hear? Does the wall spacing feel less predictable? Are the larger chorus gestures easy to connect? |
   | BLKKK SKKKN HEAD | Start playback. Check **0:07–0:18**, **0:48–1:10**, **1:12–1:19**, and **2:53–3:07**. | Do the crossed accents stay near center? Can the free hand roll while the holding hand stays relaxed? Does the body still move with the chorus? |

6. On a failure to Start, confirm which build the game actually loaded. Compare the candidate Ogg entry and payload against the working control and log the symptom. If the control starts and the candidate still fails, change one package or chart variable at a time and verify offline again.
7. On a movement complaint, use `song | build | timestamp | what it felt like | one change to try`. Revise the indicated move and replay its entrance and exit.

**Pilot acceptance.** Both styles can be generated from editable timelines, validated, and previewed at 1×. Both candidate packages start in the game, and the headset player has assessed the revised passages and their transitions.

| Current staged export | SHA-256 |
| --- | --- |
| [Under Control F](../Chart%20Prep/dance/pilot-review/melody-pilot/Under%20Control/Sebastian%20Gampl%20-%20Under%20Control%20%28Master%29.synth) | `c8b07abbc808547b8aae0d4938b51682254865c348ad519b8d83b7d414758155` |
| [BLKKK SKKKN HEAD](../Chart%20Prep/dance/pilot-review/comfort-pilot/BLKKK%20SKKKN%20HEAD/Kanye%20West%20-%20BLKKK%20SKKKN%20HEAD%20%28Master%29.synth) | `ba4bed5c2dd3d231c0d09913f69d81a10d5f7589668cc3c09b6783cda5c8cbee` |

## 6. Recraft the batch after the pilots

1. Start with **Whine Dat** because it has a repeated step and a quieter break for the compact paired-loop study. Use its prepared audio and section cues in the batch plan. Find audible kick and vocal landmarks near the start, middle, and end before moving any chart event.
2. For each later song, write a brief for its hook, return, change in energy, and finish. Describe what each hand follows. Choose techniques the arrangement supports. Preserve the recognizable motion on the return and vary one element such as the leading hand, height, or release.
3. Generate one chart at a time through the validated workflow. Inspect quiet space, the biggest accent, rail exits, and walls. Run the same compatibility and preview checks before interpreting an improvement in the metrics.
4. Publish finished, verified builds to `Songs/` under `Artist - Title (Master).synth` when the rollout is requested and the applicable playback and review checks are met. For each release, record its audio ID, editable source, version, tested passage, and current headset status.
5. Keep the old packages available for comparison. [Archived exports](../Chart%20Prep/archived-exports/2026-12-08/) · [Prepared sources and audio manifest](../Chart%20Prep/timing.json)

| Queue | Song | Source ID |
| --- | --- | --- |
| Pilot | Under Control | `E2oArmXzPfo` |
| Pilot | BLKKK SKKKN HEAD | `q604eed4ad0` |
| First rollout | Whine Dat | `vLim2Uxn5DM` |
| Later | Too Easy | `zOVkU-P3SyA` |
| Later | Yale Yale | `mHodVJy4eXQ` |
| Later | The Last Ride | `6xoB4ZiKKn0` |
| Later | Money For Nothing | `vHbnvS3Dxk8` |
| Later | I Dare You | `tK1k3IYmlUE` |
| Later | Hustlin’ Pirates | `HBr8N-MyU_w` |
| Later | Beggin’ | `zrFI2gJSuwA` |
| Later | GOOBA | `pPw_izFr5PA` |
| Later | Only Be Me | `DkWqeSZYl1c` |
| Later | Water | `6IePXKswTmU` |

## Manual blocker

**Headset playback and movement feedback.** Once the latest packages are on the headset, start both charts and play the marked phrases at normal speed. For Under Control, record which high cue, transition, or wall felt off and its timestamp. The agent handles transfer if the headset exposes an accessible USB destination, plus packaging, verification, staging, and revisions.
