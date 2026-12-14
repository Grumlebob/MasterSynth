# Master chart quality and 80% strong-hit coverage

Raise the release minimum for new and revised beat-led Master charts to **80% on the exported package**. Preserve recognizable musical gestures, open space, and playable transitions. Start with one pilot under the current tools. Use its result to set the standard for the remaining charts and then enforce the rule in the exporter.

The owner selected Shooting Superstars version B and authorized the rollout using offline acceptance. The installed results are recorded below.

## Baseline and scope

The installed library was measured from the exact published packages at local source commit `84d9fd4b172bfbe5216ed4c38f38b8559977a4fa` on 2026-12-10. There were **33 Master packages, 26,008 targets, and 447 passing musical cues**. All 33 reached 75%, 23 reached 80%, and median package coverage was 82.1%. Ten were below 80%. Six are beat-led candidates, two are acoustic review cases, and two are finalized. Recalculate against the installed package before editing if its hash has changed.

Use [the mapping guide](../../AGENTS.md) for movement and package rules, [Song corrections](../../songCorrections.md) for status and headset feedback, and the [Agent 1](Agent%201%20-%20Choreography%20Progress.md) and [Agent 2](Agent%202%20-%20Master%20Choreography%20Review.md) records for checked cues, comparisons, and package hashes. **Too Easy** and **Hustlin’ Pirates** are finalized. Apply their existing final guard. The two dropped tracks stay outside the active library. **Annie’s Song** and **Back in the 90’s** go through the acoustic review below. **I Wanted to Leave** is a useful acoustic reference because its heads follow the measured piano strikes.

A strong hit is an attack selected by the existing [onset detector](../../mastersynth/music/music_peaks.py). A target head covers it within **50 ms**. Measure on the packaged ticks, using the exact Ogg and the existing definition of the mapped span, which includes the last rail tail. Report covered hits, total detected hits within the span, the unrounded fraction used for the gate, and the package SHA-256. A detected attack in an acoustic recording can be a string or piano transient. Score a rail by its head under this metric and evaluate its sustain separately.

The separate Too Easy V2 playtest was committed at `8f4c17b` during plan preparation. Its documented 92.2% result illustrates a useful A/B comparison with more exposed rhythm contacts. It is a local playtest outside the installed library count, and the final original remains the protected reference. [Too Easy V2 record](../../songCorrections.md#too-easy-v2-local-playtest)

### Measured starting points

Times are elapsed seconds in the specific local Ogg. Candidate timestamps are uncovered signal peaks, each requiring musical and movement review. The extra-hit counts assume the same mapped span and no loss of existing hits.

| Order | Chart and ID | Exact package baseline | Extra hits to 80% | First windows and candidate attacks |
| --- | --- | ---: | ---: | --- |
| 1 | Shooting Superstars · `ho7wc9PGGE0` | 166/219 · 75.80% | 10 | **38.842–45.842** · 38.842, 40.283, 40.648, 41.610, 44.489, 45.447. **101.724–108.724** · 101.724, 102.093, 103.051, 105.929, 106.523, 106.887. Reserve **49.288–56.288** for a follow-up if the first two windows yield too few audible, playable contacts. |
| 2 | Dead Wrong Intro · `oofjc-hZni0` | 241/311 · 77.49% | 8 | **84.259–91.259** · 84.259, 86.209, 86.853, 87.162, 88.165, 88.364, 89.152, 89.467, 90.464. Then check **209.494–216.494**. Keep the guitar figure audible through the ending. |
| 3 | Whine Dat · `vLim2Uxn5DM` | 152/195 · 77.95% | 4 | **6.176–13.176** · 6.176, 6.530, 6.770, 8.446, 8.920, 9.992, 11.534. Then check **77.015–84.015**. Replay **30.6–38.2** to protect the known build and drop. |
| 4 | Sweet Dreams · `JlxByc0-V40` | 252/320 · 78.75% | 4 | **70.500–77.500** · 70.500, 71.592, 71.852, 72.834, 73.563, 75.523, 76.027, 76.845. The 73.563 candidate is close to an existing title cue. Leave it for A/B review. Then check **133.452–140.452**. |
| 5 | Only Be Me · `DkWqeSZYl1c` | 251/316 · 79.43% | 2 | **54.436–61.436** · 54.436, 56.147, 57.859, 59.575, 59.904, 60.323, 60.752, 61.286. Then check **143.574–150.574**. Preserve the lead rail and suspense before both drops. |
| 6 | Grease · `8gqiyqu1GVE` | 249/313 · 79.55% | 2 | **156.918–163.918** · 156.918, 158.265, 158.684, 159.986, 160.665, 160.944, 162.820, 163.653, 163.912. Then check **13.819–20.819**. Use measured elapsed attacks in the variable-tempo sections. |

For the pilot, the baseline package is `cf20985d87c2c46b881781cbacc7a8d2b0ece588023f7b32a295c92ad5cfe75c`. It maps 0.428–195.850 s, including the last rail tail. At the same denominator, **176/219 is the first passing count**. The first three pilot candidates have nearby heads at roughly +79 ms, +63 ms, and −69 ms relative to the attack. Those are places to audition a retime and check what the old head already answers.

The other five package fingerprints pin the candidate windows to the verified exports.

| ID | Baseline package SHA-256 |
| --- | --- |
| `oofjc-hZni0` | `6583930b9623607fd1b906257ed3ce82e999f7c098cceac05791f716a998bfd2` |
| `vLim2Uxn5DM` | `52fa245ee3849940456a3da1d911065cb3820ac997d5b05938d8e2862aef226b` |
| `JlxByc0-V40` | `2ae124c1e85122e19f199f6443e62fac986d6194cd38d52043970bca561288f3` |
| `DkWqeSZYl1c` | `c19f103c54c0d7eb3f22e405b877bec0d28ef20143d14633fb0cb45faf29d1e8` |
| `8gqiyqu1GVE` | `80442d27df116080689e66d3b66677e20ebda420151de81432105239088503ff` |

## 1. Prepare one isolated pilot

- [x] Check the primary checkout, open worktrees, and current ownership. At plan creation the primary checkout had a separate Too Easy variant in progress, including edits to `build_dance.py`. Use a dedicated worktree based on an agreed committed revision and leave that work intact. Recheck ownership before editing shared code.
- [x] Use the workspace Python environment and the same prepared Ogg, cover, and local editor key as the installed build. Keep the worktree’s `Songs/` and `history.zip` local. Keep audio, artwork, packages, archives, and the key out of Git.
- [x] Copy the current pilot export, editable timeline, and preview into an ignored comparison location. Record the source commit, package hash, Ogg hash, first head, last tail, and covered-hit set. Confirm the baseline reproduces before comparing geometry. If the installed package and the timeline disagree, identify which revision produced the package before editing.
- [x] Check all existing pilot `musicalCues`, including the opening synth shape and its repeat at **0.424** and **4.265**, the entrances at **23.462** and **28.745**, the thinner voice passage at **111–116**, the late pushes at **150.204** and **173.245**, and the release at **195.346**.
- [x] Compute a fresh list of uncovered times from the package. Mark the three worst non-overlapping stretches of about seven seconds. Use the prepared recording and cue evidence to identify the likely layer, the current hand path, and the nearest protected cue. Use the measured timestamps from the table as starting points when the package hash agrees.
- [x] Run the appropriate `--check-only --bars START STOP --cues` for each selected window and its neighbors. Calculate the bars from the timeline anchor and BPM. Stop is exclusive and negative pickup bars are valid. A cue sheet or `--fit` report supports a choice, and a 1× comparison confirms the placement.

## 2. Edit the pilot in small passes

- [x] Work one phrase at a time. Try retiming an existing head when it marks the same sound. Otherwise place a single contact on a free hand’s existing path. Use a short rail split only when the attack needs a new contact on that rail. Recompose the phrase when local retiming would flatten the gesture.
- [x] Before moving a head, check which onset, peak, or cue it currently covers. Keep the previous covered-hit set unless a specific musical reason is recorded and the new package still passes. Preserve deliberate breaths and the primary hook’s rhythmic shape. Keep the mapped start and finish fixed for the coverage comparison. Report both the old and new denominators if the music justifies changing them.
- [x] For each change, trace each hand from its previous head or rail tail through the changed target into the next target. Inspect the opposite hand at the same time. Check rail re-trigger spacing, arm crossing, approach into walls, unobstructed dodges, and room to recover after a broad reach.
- [x] Compare changed passages and adjacent joins on the same Ogg using 1× previews and the source path, cue and package checks. A drum accent should have a distinct motion while the synth lead retains its shape. Record the exact timing, what changed, and why the chosen variant reads better.
- [x] Build a staged package after the first few changes and score it again using the packaged heads. Compare missed-hit lists and cues, not just totals. Recheck all six phases of the song before chasing the remaining gap. Extend the search to the third candidate window if the first two passages reach their natural density.
- [x] Stop adding targets when the chart is clear at song speed and the package is at or above 80%. Escalate a genuinely musical reason for missing the floor using the exception process below. Leave a failed candidate in the comparison records with its concrete issue and use the verified installed export.

## 3. Run offline acceptance on the exact candidate

Run from `Chart Prep` in the task worktree. If the environment is in the primary checkout, set `$python` to that interpreter instead. The example uses a temporary playtest destination. During real work keep the candidate and its hash together in the local comparison folder.

```powershell
$python = (Resolve-Path '.venv/Scripts/python.exe').Path
$id = 'ho7wc9PGGE0'
$run = [guid]::NewGuid().ToString('N')
$candidate = Join-Path ([System.IO.Path]::GetTempPath()) "master-coverage-$id-$run.synth"
& $python build_dance.py $id --check-only --bars 19 25 --cues
if ($LASTEXITCODE -ne 0) { throw 'Source cue review failed' }
& $python build_dance.py $id --output $candidate
if ($LASTEXITCODE -ne 0) { throw 'Stage build failed' }
& $python audit_charts.py --package $candidate --details
if ($LASTEXITCODE -ne 0) { throw 'Package movement audit failed' }
$env:SYNTH_REVIEW_ID = $id
$env:SYNTH_REVIEW_PACKAGE = $candidate
@'
import hashlib
import json
import os
from pathlib import Path
import build_dance as bd
from dance_metrics import load_synth
from music_peaks import HIT_MATCH, chart_span, hit_coverage, strong_hits
import pack_synth

song = os.environ["SYNTH_REVIEW_ID"]
package = Path(os.environ["SYNTH_REVIEW_PACKAGE"])
track = bd.manifest_track(song)
timeline = json.loads(Path(f"dance/{song}.timeline.json").read_bytes())
metadata = pack_synth.verify(package, track["sha256"], production=True, compatible=True)
assert [level for level, notes in metadata["Track"].items() if notes] == ["Master"]
if bd.review_package(package, timeline.get("musicalCues", [])):
    raise SystemExit("Package cues, challenge checks, or movement audit failed")
notes = load_synth(package)["notes"]
missed = []
hits = strong_hits(song, track, save=False)
first, last = chart_span(notes)
total = sum(first - HIT_MATCH <= hit["time"] <= last + HIT_MATCH for hit in hits)
if not total:
    raise SystemExit("No detected attacks in the mapped span")
hit_coverage(notes, hits, missed)
covered = total - len(missed)
print(f"{covered}/{total} ({100 * covered / total:.4f}%) over {first:.3f}–{last:.3f}s")
print("Uncovered Ogg times:", missed)
with package.open("rb") as stream:
    print("Package SHA-256:", hashlib.file_digest(stream, "sha256").hexdigest())
if 5 * covered < 4 * total:
    raise SystemExit("Packaged coverage is below 80%")
'@ | & $python -B -
if ($LASTEXITCODE -ne 0) { throw 'Exact candidate acceptance failed' }
```

The embedded package check was run read-only against the installed Shooting Superstars baseline and Be Alright. It rejected 166/219 at the intended threshold and accepted 326/397 after the package checks passed.

- [x] Confirm the current publish gates for size, figures, standout peaks, cue timing, and movement still pass. The stage command and movement audit serve different purposes. The script runs the packaged challenge and cue checks and rejects missing hit data for an eligible package.
- [x] Confirm the archive includes the exact Ogg, the corresponding song-named cover, matching audio and art basenames, and only Master events. Compare chart events and bookmarks against a fresh render of the timeline using the repository packer. Record the package SHA-256 after every physical-test build.
- [x] Run the existing suite from `Chart Prep` with `python -m unittest discover` using the workspace environment. If the temporary playtest package passes, use `build_dance.py <id> --publish` in the task worktree, then rerun the packaged checks on the actual published copy. Packaging can change archive bytes across builds. Test and record the exact artifact intended for handoff.
- [x] Integrate one song at a time. Archive the prior package, preview, and timeline according to the existing repository workflow. Verify the installed hash and that packages for other songs match their pre-integration hashes. Record local integration separately from source validation.

## 4. Set and test the release rule

- [x] Verify both pilot exports and record the owner’s decision before using B as the reference for the other five. Keep 75% as the current tooling floor during the pilot and use the exact-package 80% check in this plan for acceptance.
- [x] Apply the same review to the other five in table order. Keep a separate song-sized change and evidence record for each. Combine source integration when that reduces administration while retaining the individual chart results.
- [x] Once the pilot demonstrates a better musical result and the six active candidates have been resolved, implement the automatic check before `build_dance.py` replaces a published file. Reuse the detector and scorer in `music_peaks.py`. Score the packaged head times from `dance_metrics.load_synth` and use the same result for a staged song build and publish. Keep the source score useful as an editing diagnostic.
- [x] Explicitly document the effective minimum in the report. Require 80% by default for beat-led releases. Keep the existing final guard on protected charts. Preserve the current numeric floor for identified acoustic charts and approved legacy exceptions unless there is an explicit waiver. Keep the list of such charts and reasons with the project’s existing chart metadata or waiver records. A new exemption needs a specific reason and review.
- [x] Make `recraft.py --dry-run` use the effective publish target for the chart’s suggestions. Review the existing call sites before changing the shared constant, including sampler output, tests, source previews, and the separate `--variant` playtest path. A sampler’s metrics remain informational. Preserve the variant path’s independent destination and the original chart’s final guard.
- [x] Add targeted regression checks for exactly 80%, a fraction below 80% that displays as 80.0%, package tick rounding that makes a source pass but the package fail, missing hit data, and an eligible build that leaves its prior package and preview intact on rejection. Cover a protected final repack and the acoustic or legacy rule. Run all existing tests plus these regression checks before integration.
- [x] Recompute the catalog report on the current packages. Confirm every beat-led chart entering the new release workflow reaches the floor or has a reviewed exception. Verify the finalized packages by hash. Update the mapping guide’s 75% description when the enforced behavior ships.

### Acoustic review and exceptions

For **Annie’s Song** and **Back in the 90’s**, identify the actual strum, bass note, picked attack, chord, sustain, and decay from the exact prepared recording. A single loud attack and a held note can need different movement. Check the first entrance, a repeated motif, the transition, and the final decay. Keep the numerical detector result visible and use the musical review to choose placements. Use **I Wanted to Leave** to calibrate the relationship between piano strikes and chart heads.

A proposed threshold exception record includes the track and exact package hash, covered and total hits, elapsed-time windows, which detector events are misleading or deliberately left open, and the clip used for review. Keep evidence for the original musical decision. A general preference for fewer targets or a missing asset is insufficient for a publication pass.

## 5. Improve phrase contrast after the coverage pilot

- [x] Start with actual feedback on **Under Control** and **I Dare You**. Compare Under Control at **0:52**, **1:29–1:30**, and **3:35–3:42**. For I Dare You, try **0:39**, **1:55**, and the **2:10–2:12** bridge handoff. Use the cue evidence and hand trajectories to check which changes already have distinct movements.
- [x] Use **Be Alright** for the focused variety pass. The current review found 20 matching four-bar windows and 15 candidate changes. Audition the fill at **1:07.8**, the stop at **1:28.98**, and the breakbeat passage at **1:51.5–1:52.8**. Change one fill or stop first, compare both versions, and keep the shared low landing across the measured drops at **90.410** and **225.941**.
- [x] On high-density charts such as **Move Me**, **Only Be Me**, and **Yale Yale**, test a short recovery where the player loses track of the lead or struggles to reset. Evaluate the whole phrase, the next attack, and the existing cues after the change. Use density, figures, and repetition as review signals.

## 6. Record acceptance

The owner selected version B and confirmed they did not want a headset playtest. Release acceptance uses the exact local packages, recorded timing and musical cues, movement audits, and 1× trajectory previews. Game import, by-ear listening and headset play are unverified. The new releases are offline-approved with editable timelines. The pre-existing final markers still record protected arrangements.

## Shooting Superstars pilot result · 2026-12-10

The pilot ran under the old 75% check. The rollout enforces 80% for beat-led charts. The aim is 90% or higher where the added contacts support an audible part and the movement reads at song speed. A higher score does not override the groove, space for recovery, or the player's judgment. At the pinned baselines, the other five candidates would need 39, 24, 36, 34, and 33 additional covered attacks respectively to reach 90% with the same mapped spans.

The pilot used an isolated worktree based on `8f4c17b`. The local `Headset test/Shooting Superstars AB/` folder holds both playtest packages. The canonical editable timeline is `Chart Prep/dance/ho7wc9PGGE0.timeline.json`. The published catalog title is **Shooting Superstars** and all packaged movements and bookmarks reproduce version B.

| Exact package | Covered | Targets | Rails | SHA-256 |
| --- | ---: | ---: | ---: | --- |
| A · Installed Master | 166/219 · 75.80% | 822 | 205 | `cf20985d87c2c46b881781cbacc7a8d2b0ece588023f7b32a295c92ad5cfe75c` |
| B · Breakbeat Playtest Master | 204/219 · 93.15% | 842 | 205 | `efc1a4f0b3e0beea823b830f8731eff0842aaac9f6c002ae5b3009cc1ce3051d` |

Both packages use Ogg SHA-256 `2dcca88802566bb72cf0c28360c34347d52bf2afa48ae896f7057b1edc65ffa8` and map 0.427620–195.849838 s including the last rail tail. B keeps all 166 attacks covered by A and adds 38. The first low two-hand contact at 55.145 s stays on the standout peak. The nearby 55.264 s detector event remains open. Other uncovered attacks are 44.489, 45.447, 49.288, 52.052, 59.854, 64.648, 80.008, 86.733, 87.691, 95.962, 136.185, 143.259, 165.105, and 170.817 s.

A and B reproduced their packed targets, rails, and bookmarks when rendered from their sources. B passed all publish metrics, 16 standout peaks, 14 packaged musical cues, the exact-package movement audit, and the production and compatibility checks. The unchanged mapper's full suite passed 50 tests from the asset-complete primary checkout. Both previews rendered and advanced on the same Ogg at 1× in the browser. The browser check was muted. The owner accepted B for release using the offline evidence.

| A/B window | What to feel in B |
| --- | --- |
| 0:18.7–0:22.0 | A low right kick, a higher left snare, and a second low right kick give the first breakbeat reply a knee bend and an upward answer before the joined catch. |
| 0:38.5–0:43.2 | A right-hand pickup leads into the familiar high synth answer. The left hip-level contact at 41.610 s prepares the next high catch. |
| 1:41.2–1:56.4 | The low breakbeat steps and staggered snare at 106.523 s should stay legible as the voice takes over. Check for space before and after the quieter handoff. |
| 2:30.0–2:36.4 and 2:50.8–2:54.8 | After the late low push, the drums trade low and high hand replies. The return adds a left-right-left snare fill at 171.800, 171.989, and 172.278 s before the mirrored landing. |
| 0:00.4–0:06.0 and 3:14.8–3:16.0 | Replay the mirrored high-to-low hook and the final two-hand release as musical anchors. |

The version B phrases guided the rollout. The six coverage revisions all preserve the mapped span and every previously covered onset.

## Acoustic and phrase-contrast baseline · 2026-12-10

These observations use the installed packages and the exact prepared recordings. The names of recorded instruments and the feel of each transition still need listening or headset confirmation.

| Acoustic chart | Exported coverage | SHA-256 | What to listen for |
| --- | ---: | --- | --- |
| Annie’s Song | 142/189 · 75.13% | `e4f0898077dca59abb2a9fc2fbbf7252fcca3b99ea634ecb1dbd30f954bf49c3` | At 0.938, 2.145, and 3.337 s, the low opening attacks already have heads within 2.2 ms and the kick/snare detector selects none. Compare the traveling stack at 8.935 s to its return at 126.100 s. Check the breath and restart at 150.443–153.800 s, then hear whether the final joined rail from 171.696–172.870 s gives enough room for decay. |
| Back in the 90’s | 51/65 · 78.46% | `2decbf38d81d1e07538fe185350b8c6e965bd564a857c4641d5bedc5f5b74dda` | The pluck at 0.080 s has a left head at 0.082 s. The picking phrase swaps rail leads at 4.764 and 14.118 s. The 37.537–39.038 s joined rail spans missed detector events at 37.809, 38.702, and 39.001 s. The signal remains present through 41 s and fades across 42–44 s. Listen through the end to decide whether those events are picked accents, sound from the credits, or part of the closing sustain. |
| I Wanted to Leave · piano reference | 262/278 · 94.24% | `c934920c8106279bcc76f4c53506f9e153a1db3059fc8d1d0532ac1394f61a6d` | All 813 packaged heads are within 2.771 ms of measured attacks. The piano's first upper notes at 2.3571 and 2.5367 s have separate right-hand heads. The final left contact is near 196.379 s and the recording runs to 203.918 s. Use this to compare attack placement and sustained space. |

The three archives passed production and compatibility verification against their manifest audio hashes. A fresh detection run on each Ogg reproduced its cached kick/snare events. Of the 47 missed events in Annie’s Song, nine are 50–100 ms from a head and ten of the remainder occur during a rail. In Back in the 90’s, one of the 14 misses is 50–100 ms from a head and seven of the remainder occur during a rail. These are audition groups. Moving a nearby head or recontacting an active rail requires evidence that it serves the music.

| Contrast chart | Exact current package | First comparison |
| --- | --- | --- |
| Under Control | `4fae19e2affb30df83add4d28d29fa184c3875590df460dba6ffd5a5cf6724fd` | At 52.106 s the right rail is already moving during the midrange entrance. Compare that rise with the low left contact at 89.531 s and the higher right returns at 215.156 and 221.094 s. Listen for distinct actions before changing any of the cross-and-duck returns. |
| I Dare You | `2eac205fcfcfd818677b0322cb02fe963b3821f5a6af7abcea972487d4dbe7c5` | Around 39 s the right hand has the rail, and around 115 s the left has it. Near 131 s the audio rises across the bridge while a right rail and low left reply carry the transition. Compare the two handoffs and check whether the bridge feels like enough of an arrival. |
| Be Alright | `80a6258b2a2c794dfc4d85ea952413d93388ccc8770d734f70926d73ff66756d` | The 67.802 s drum fill already has an upward shape. At the 88.979 s stop, the measured level falls by about 61% while the chart continues with four targets on each side in half-second windows. Audition that stop first for a small release. Preserve the mirrored low joined landings at 90.408 and 225.943 s. |

The current change scan found 20 matching four-bar blocks and 15 unanswered flags for Be Alright. Under Control and I Dare You have zero matching four-bar blocks, with three and eight unanswered flags respectively. The scan prioritizes listening windows. The selected changes follow the recorded feedback and the local arrangement evidence.

## Installed rollout · 2026-12-10

The ten chart commits begin at `1e79567c36dfc115184932ee0dec1e998d9c4b13` and end at `2eb6a49c1bf3c9e8cb29e8b96b6fc09af2a90d93`. The packaged coverage rule is in `8516e9b1d2b8fc476effd02a47a4b7311e095159`. Prior packages, previews and timelines are recorded in the local `Chart Prep/history.zip` under `revisions/master-coverage-80-2026-12-10/primary-before/`.

| Installed Master | Before | Delivered | Musical change | SHA-256 |
| --- | ---: | ---: | --- | --- |
| Shooting Superstars | 166/219 · 75.80% | 204/219 · 93.15% | Low–high–low drums into the first synth catch and a left–right–left fill before the late return. | `99e266809b8a1b8997be21be515367fa19c858a8ca509d63ef6706c5f8e34bd7` |
| Dead Wrong Intro | 241/311 · 77.49% | 268/311 · 86.17% | Separate low replies at 120.282 and 120.601 s under the guitar and keep the held picking in the outro. | `662d960c2326ad3e7aecffe4e1044f8f591ba7ad22e585fadd784c21e0e20175` |
| Whine Dat | 152/195 · 77.95% | 176/195 · 90.26% | Kick and snare replies in the opening and around 77–84 s. Retain the three distinct builds, call stops and drop leans. | `36820222216ced6d3858b3fe4bbbde4c1f97c0050fbcc0e600cff113a1f125e5` |
| Sweet Dreams | 252/320 · 78.75% | 272/320 · 85.00% | Retimed attacks from 70.500–76.027 s and in the later beat-led passages. Preserve the heartbeat, switches and high title curls. | `aa1f1e581050bcddc87b052e0f701ee65e35c59ed7efec7f9ad9dcc3baa092f3` |
| Only Be Me | 251/316 · 79.43% | 285/316 · 90.19% | Stagger the drum replies below the returning lead. Give the left hand the upper rhythm at 184.610 s and leave the right hand a count to reset. | `fd58232ec0dabac2e64bde6ec316f5abaf92ecde06b7d3039d789c7d2cfb10b8` |
| Grease | 249/313 · 79.55% | 275/313 · 87.86% | Time the pickups to the live pulse, including the late figures around 160–166 s. Preserve the broad rail bends and the matched disco points. | `4fa84be8bf2df0a1e66d8c3fd6066b304154e1b9f810d37396c1b62696ff36b6` |
| Under Control | 322/402 · 80.10% | 322/402 · 80.10% | Lower the second left drum answer at 89.857 s beneath the sustained synth. Preserve the cross-and-duck returns. | `cdf6a2730aa653107cef90bf5562104001b2aa7eb0cefa3083304a3ae47e8c90` |
| I Dare You | 287/338 · 84.91% | 287/338 · 84.91% | Deepen the left dip at 131.042 s before the measured bridge lift. Retain the mirrored vocal returns. | `18692c4d6e720f2d505bce68310b9ac2624fc94863ccb903e91d78c4333357d0` |
| Be Alright | 326/397 · 82.12% | 326/397 · 82.12% | Release the left hand at the 88.979 s stop and keep the mirrored low drops. | `41e3f0ec067736a7f5c370f571799f201d1d99be2da6b63c7b9d5c6655b13b9a` |
| Move Me | 93/114 · 81.58% | 93/114 · 81.58% | Let just the right hand carry the upper reply at 24.856 s before the joined snare. | `61fd409f9b2d444bf956c4e0a8f039555844743148c0c05687560bc318f32cf5` |

Dead Wrong Intro keeps its one-beat recovery gaps. Sweet Dreams keeps the tighter hand spacing and broad reachable gestures of the original. Grease keeps its curved rails. These movement constraints guided the choices where the 90% aim was less useful than preserving the dance. Yale Yale kept its existing after-peak handoff because the one-hand recovery trial raised a packaged movement flag.

All 33 catalog packages passed the applicable coverage floor, compatible archive verification, package movement checks and all 447 packaged musical cues. Each revised package reproduced its preview, heads, rails, obstacles, and bookmarks from source. The build’s existing source standout-peak check passed. A supplementary check against rounded package times reproduced the same advisory peaks as the earlier exports for the revised versions of Shooting Superstars (17.221 s), Dead Wrong Intro (100.053 and 173.092 s), and Sweet Dreams (150.767 s). The catalog-wide A/B prep reviewed 30 cue and movement windows on the ten revisions and exercised playback at 1× with muted audio.

The full suite passed 54 tests. The release tests exercise the exact 80% boundary, a failing fraction displayed as 80.00%, missing hits, acoustic and legacy floors, and a real staged package where a head rounds outside 50 ms. The rejection leaves both the previous file and preview in place. The original Too Easy and Hustlin’ Pirates passed a separate protected repack using their 75% rule. Their installed package hashes remain `1eaa35dd7dde7c2aa062d77ef78fcc9c646f2fc7ab5a3fe945dc07d49dd512b7` and `2be947f95e009ab7c98f0912253b69f91f9bb641bcb7cb39d9b946c05154e6cc`. Too Easy V2 passed the regular 80% rule at 151/164.

The installed catalog was verified on local `main` at `38cc2cbc8e55207c6fc22938c965cf2de510b747`. The 54-test suite passed again in the primary checkout. The 10 installed revisions match the verified bytes, and the other 24 local packages match their earlier hashes. The local `Headset test/Coverage rollout/verified-installed.json` contains all 33 catalog counts and package hashes. The finished `charts/80-percent-pilot` worktree and branch at `38cc2cbc8e55207c6fc22938c965cf2de510b747` were removed after the catalog and archive checks.
