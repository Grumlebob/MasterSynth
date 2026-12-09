# Cue-First Master progress

Statuses are recorded separately for offline validation and actual headset playback. “Headset pending” means the package has not been imported and started in the game.

| Order | Song | Grid / signature timings | Source | Draft audit | Headset Start and play | Published |
|---:|---|---|---|---|---|---|
| 1 | Last Summer | Checked: 85.995 BPM, anchor 0.586 s; all 9 title hits and second bass entry at 83.800 s pass cue checks. | Complete; phrase-led timeline, three repeated climbs trade the lead. | Passed: 620 targets, 225 rails, cue, peak, strong-hit, source flow, movement, package and integer-tick audits. | Pending; not imported or started in game. | Yes — `Songs/Johnny Orlando - Last Summer (Master).synth`, SHA-256 `7df5c92e99ca5ff1399df262b3f3cacd515a2c0a06d01d1dcccf6342f961487e`. |
| 2 | POWER | Provisional 77 BPM, anchor 0.181 s; 16-bar kick medians +22.8 ms then +6.9 ms. Title peaks at 25.108 and 62.508 s align within 8–11 ms of the grid. Opening cue attacks and exclamations still need final audition. | In prep; exact Ogg and cover hashes match manifest; song-analysis and peak files refreshed. | Pending. | Pending. | No. |
| 3 | Annie's Song | Pending. | Not started. | Pending. | Pending. | No. |
| 4 | Freestylo | Pending. | Not started. | Pending. | Pending. | No. |
| 5 | Move Me (Gravagerz Remix) | Pending. | Not started. | Pending. | Pending. | No. |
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

## POWER timing record

- Exact Ogg and PNG hashes match `upcoming.json`. Analysis uses 77 BPM and the 0.181 s anchor. `analysis/L53gjP-TtGE-bars.txt` shows +22.8 ms median kick phase in bars 0–15 (27 hits, wide IQR), +6.9 ms in bars 16–31 (54 hits); the final 16-bar kick sample is sparse. Manifest bass checks are +48.6, +4.1, and +2.3 ms across its opening, middle, and late windows.
- The 25.108 s and 62.508 s title attacks land 8–11 ms before grid beats at 25.116 and 62.519 s. Music peaks also mark 1.751, 7.987, 11.733, 37.575, 73.603, and 78.127 s.
- Next design pass: make the first chant demanding from 0.181 s, use 154 BPM subdivisions for compact replies, keep the 25.108/62.508 title step recognizable with the opposite upper hand on return, and separate the 44.958/57.534 s exclamations from the 34.465/84.329 s sample answers.

