# Cue-First Master progress

Statuses are recorded separately for offline validation and actual headset playback. “Headset pending” means the package has not been imported and started in the game.

| Order | Song | Grid / signature timings | Source | Draft audit | Headset Start and play | Published |
|---:|---|---|---|---|---|---|
| 1 | Last Summer | Checked at 85.995 BPM and a 0.586 s anchor. All 19 cues pass, including the 9 title calls and the second bass entry. | Complete. Reviewed for timing and variety. | Passed with 574 targets, 194 rails and 79.9% strong-hit coverage. | Pending. | `Songs/Johnny Orlando - Last Summer (Master).synth`, SHA-256 `f4f3656e06be088342b79d4f2c801c7649234452588d258226d7dccbb26572d2`. |
| 2 | POWER | Checked at 77 BPM and 0.181 s anchor; all 11 musical cues and eight standout peaks pass. | Full-chart rewrite: cross-punches and rotations in the rap, a returning title-hook hand trade, distinct sample phrases, opposite vocal dodges, and kick/snare contacts across the mapped section. | Published with 317 targets, 109 rails, 32.73% figures, 0.91% plain-pair windows, 6.62% yellow targets, 0.90% rail-only windows and 80.2% strong-hit coverage. Source flow, package movement audit and challenge checks pass. | Pending. | `Songs/Kanye West - POWER (Master).synth`, SHA-256 `98f9bd4b08a168d09e7b6c5d5c19e075fced7f200c7144c5ff29c8c45cac7072`. |
| 3 | Annie's Song | Checked at 147 BPM and a 0.9429 s anchor. All 13 cues and 19 standout peaks pass. | Three-beat stacked hand exchange leads at 8.935 s and returns mirrored at 126.100 s. A 126.806 s left-hand pickup restores the nearby kick. | Published with 882 targets, 230 rails, 16.59% figures, 6.58% yellow targets, and 75.1% strong-hit coverage. Source and package movement audits are clear. | Pending. | `Songs/John Denver - Annie's Song (Master).synth`, SHA-256 `54D1740FA9DF24F33A5201760CB8BB4C1B6129E9C387C9B8BDD3143EB862C7DE`. |
| 4 | Freestylo | Checked at 138 BPM with a 0.537274 s grid anchor. The opening strums measure about 95.24 BPM, the middle is freely timed, and the later groove returns near 138 BPM. Twelve cues and five standout peaks pass. | Wide alternating high/low strums, exposed one-hand calls and answers, crossed upper-lane exchanges, a long curl through the backing gap, then a tighter groove with windmills and pendulum swings. The opening step returns with the lead reversed. | Published with 219 targets, 41 rails, 16.39% figures, 5.02% yellow targets, and 95.0% strong-hit coverage. Source flow and packaged movement audits are clear. | Pending. | `Songs/Ernar Kaldynov - Freestylo (Master).synth`, SHA-256 `211a19c3b168dae9f96e9a565bd5ecc4170362efae1c5e917c9579039b6923f2`. |
| 5 | Move Me (Gravagerz Remix) | Prepared recording and analysis are available. Confirm the grid and title syllables in the Ogg. | Recovered editable draft after the crash. | Source reports hand-speed jumps. | Pending. | No export recovered. |
| 6 | Your Lips Are My Cigarette | Pending. | Not started. | Pending. | Pending. | No. |
| 7 | Outside | Pending. | Not started. | Pending. | Pending. | No. |
| 8 | Back in the 90’s (BoJack Horseman Guitar Ending) | Pending. | Not started. | Pending. | Pending. | No. |
| 9 | I Don't Sleep | Pending. | Not started. | Pending. | Pending. | No. |
| 10 | Be Alright | Pending. | Not started. | Pending. | Pending. | No. |
| 11 | Просто рядом иди | Pending. | Not started. | Pending. | Pending. | No. |
| 12 | Grease | Pending. | Not started. | Pending. | Pending. | No. |
| 13 | Son of Man | Pending. | Not started. | Pending. | Pending. | No. |
| 14 | Sweet Dreams | Pending. | Not started. | Pending. | Pending. | No. |
| 15 | Shooting Superstars | Pending. | Not started. | Pending. | Pending. | No. |

## Last Summer offline record

- Exact recording hash: `4f087de8a6564409542994f7c2454f568de9cd47a013709b78a99ce5358448d9`.
- Matching cover hash: `68bb619619b25a733d9e074b8f82b94fb1074f03deb036ffbcc2c2f6980f235b2`.
- The repeated three-call figure begins at 59.190, 103.844, and 137.328 s. Returns switch the lead; the final pass has the widest travel.
- Profile is `phrase-led`: the vocal call pattern leads the chart. The chart clears its travel and both upper-hand crossover challenge checks; the permitted phrase-led profile relaxes the crossed-time and swap-rate floors.
- The staged package and published package passed `pack_synth.verify(..., production=True, compatible=True)`, `audit_charts.py --package --details`, and `review_package`. Headset import and playback remain unconfirmed.

### Dec 9 choreography review

- The opening now follows the pitched attacks with curved rails, a stacked hand trade at 1.641 s and opposite side leans at 2.694 and 3.382 s. Opening travel is 1.24 units/s across five side changes. The previous version averaged 1.60 units/s over the same window.
- A one-hand rail leads into the early groove. The first chorus release opens into a vocal ribbon and a scoop pendulum. The second release uses a low hip sweep. A butterfly leads into the last chorus, and alternating rail leads follow the softer outro. The three title climbs keep their original rhythm and leads.
- The left hand picks up the 74.376 s kick during the crossing fill. Paired contacts fell from 91.8% to 84.3%. Figures occupy 31.5% of the chart, and both later dance passages pass their travel and side-change checks.
- Headset copy is in `Headset test/Cue-First reviews/`. Check the first 8 seconds, the 1:14 crossing fill and the softer releases. The source and package before this pass are in `history.zip` under `revisions/cue-first-review-2026-12-09/last-summer/before/`.

## POWER offline record

- **Crash recovery (2026-12-10):** The current timeline and preview reproduce the 317-target release below. The newer unpublished rewrite survives in `Chart Prep/history.zip` under `revisions/crash-recovery-2026-12-10/power/unpublished/`. Its export attempt failed `handgap_mean`, `gap_beat_pct`, `rail_bulge` and `rail_height`.

- Exact prepared Ogg and cover SHA-256 values match the manifest: `afb773ed80ab9a7c348dee878bf1bd60118ace80bd3972a01a19a3cbee8c80de` and `088530c2e490090280a25be0b9372c3098a1157d94b11d8be289e59a4d0b4845`. The editable timeline uses 77 BPM and a 0.181 s anchor.
- **2026-12-10 full-chart rewrite:** The title motif returns at 25.108 and 62.508 s with the upper hand reversed. The first angular sample leads with the left hand at 34.465 s; the later sample returns on the right at 84.329 s and carries across the marked stop. Vocal accents at 44.958 and 57.534 s use opposite wall dodges.
- Added kick/snare contacts across the mapped sections. Coverage rose from 35.9% to 80.2%. The first eight seconds travel 1.70 units/s across five side changes; the later first-half and second-half passages travel 1.39 and 1.34 units/s with four side changes each.
- The published Master has 317 targets, 109 rails, 3.63 targets/s, 32.73% figure windows, 0.91% plain-pair windows, 6.62% yellow targets and 0.90% rail-only windows. It passes all 11 cue checks, all eight standout peaks, source flow, the packaged movement audit and every publish gate. `pack_synth.verify(..., production=True, compatible=True)` and `audit_charts.py --package --details` both pass. The complete package uses the phrase-led profile; headset import and play remain pending.
- Published package: `Songs/Kanye West - POWER (Master).synth`, SHA-256 `98f9bd4b08a168d09e7b6c5d5c19e075fced7f200c7144c5ff29c8c45cac7072`. The working draft replaced by this pass is archived at `Chart Prep/history.zip` → `revisions/user-review-2026-12-10/power/before/L53gjP-TtGE.timeline.json`. The previous published package and source remain under `revisions/user-review-2026-12-09/power/before/`.

## Annie's Song offline record

- The exact Ogg and cover hashes are `612ff02581d31b6bcf36938e2ccf4e900d81c24964d9aba50648048d18cd3621` and `ed797894edd646147d8dd46dc4f4ae3ed643f606c096e526357a908e1ebf16c1`. The packaged names are `Annies Song.ogg` and `Annies Song.png` to satisfy the archive filename rule.
- The three-beat stacked exchange starts on the 8.935 s vocal payoff and returns at 126.100 s with the upper hand reversed. The added left-hand pickup at 126.806 s sits just after the rail tail and restores strong-hit coverage to 75.1%.
- Reworking the converging paired rails leaves 230 rails and clears all 51 source close-hand flags. The exported-tick audit is also clear after small timing nudges at 50.502 and 119.067 s.
- Package metrics: 882 targets, 26.08% rails, 16.59% figures, 7.35% plain pairs, 6.58% yellow targets, 2.08 units/s travel, 0.47 hand gap, and rail reach/bulge/height of 0.93/0.25/0.44. The two stacked crossover directions and all source/package challenge checks pass.
- Current timeline: `Chart Prep/dance/RNOTF-znQyw.timeline.json`. The prior draft is preserved in `Chart Prep/history.zip` at `revisions/cue-first-review-2026-12-09/annies-song/before/RNOTF-znQyw.timeline.json`. The published package passed `pack_synth.verify(..., compatible=True)`, cue/peak review, and `audit_charts.py --package --details`. Headset import and playback remain pending.

## Freestylo offline record

- The exact Ogg and cover SHA-256 values are `08cd0758ec543827ecf8a6e025d40931440c88cf3d73c2c2c201f62f5e1c380d` and `90253c6b776b32883e660981e6b47ffde2429327178c8ef7e0d77743e5198519`. The package contains `Freestylo.ogg` and its song-named cover.
- Timing analysis separates the opening strums at 0.547–8.702 s (about 95.24 BPM), the loose middle at 8.702–24.885 s, and the returning groove at 24.885–53.581 s (about 138 BPM easing to 136.89). The 138 BPM editor grid uses a 0.537274 s anchor; events in the free section follow measured audio time.
- The opening high and low strum peaks land as joined targets. One-hand calls and answers lead into crossed upper-lane exchanges at 12.063 and 14.068 s. A long left-hand curl carries through the backing drop. The faster return brings back the opening step with the lead reversed, followed by three full windmill runs, two consecutive pendulum swings, a reversed windmill, and the closing burst at 50.256 s.
- The published chart has 219 targets, 41 rails, 1.84 units/s travel, 16.39% figure windows, 5.02% yellow targets, 2.46% plain pairs, and 95.0% strong-hit coverage. It clears three rotation runs, three windmills, one pendulum swing run, all 12 cues, all five standout peaks, source flow checks, and the packaged movement audit. All challenge metrics pass; the 84.95% parallel-motion score sits just below its 85% review ceiling.
- The local trajectory preview played through at 1× and was checked at the opening, groove return, reversed windmill, and finish. The package passed `pack_synth.verify(..., production=True, compatible=True)`, `audit_charts.py --package --details`, and `review_package`. Published SHA-256: `211a19c3b168dae9f96e9a565bd5ecc4170362efae1c5e917c9579039b6923f2`. Headset import and playback remain pending.

