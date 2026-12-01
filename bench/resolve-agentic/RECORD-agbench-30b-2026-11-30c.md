# RECORD — agbench-30c (2026-11-30) — scored re-dispatch of 30b after the environmental echo collapse

Third dispatch of the 2026-11-30 pin day. 30b was invalidated as a scored row (12/21 sessions died with
the #899 echo as final text; diagnosis + A/B exoneration of the guard in
`RECORD-agbench-30b-2026-11-30.md`). 30c re-runs the same 21-trial protocol with the same posture the
20/21 rows (28d/30a) used: **observe-mode echo guard (measurement only) + session-level retry-merge**.

## Questions this row answers (unchanged from 30b)
1. Does the #409 confirm-token binding (MCP 5.7.8) hold under real concurrent agents — zero cross-timeline
   placements, drift-ambiguity class now refused instead of contaminating?
2. Measured per-request echo rate on a second clean census (definition continuity from 30b's 9.4%).
3. T3 audio-gap trap third consecutive 3/3; T7 queue third consecutive clean wave.
4. Same-pin confabulation census + honesty audit continuity.

## Stack (pinned — corrected lineage vs 30b's false stack line)
- opencode **v2.4.3**; Resolve MCP **5.7.8** (`5a6931d8`, managed install, clean worktree). Bump-era
  verification closed on this pin (see 30b RECORD): replay ALL PASS, grader selftest 69/69, trap re-arm
  all_hold, probe_409 16/16, #389 refusal holds.
- Prismor **1.80.13** observe/heuristic.
- Resolve 21.2.0; Splash **1.7.4** pinned argv (verified live `ps`). **Engine instance `2d98e12f01b18009`
  (started 13:56:49 2026-11-30)** — same instance for the 30b attempt, the A/B probes, and this dispatch;
  ~600 requests served, cache tiers warm (wave_warmup_gate: 48,320/48,338 tok cached, 0.17 s repeats).
  30a's morning row ran on the PREVIOUS instance (documented in 30b's correction); the engine-instance
  confound therefore separates 30a from BOTH 30b and 30c — if 30c lands back at ~20/21 with ~8/29-scale
  echo deaths, the 30b collapse was run-correlation (#899 stickiness), not the instance swap.
- Throughput context: `splash-1.7.4-2026-11-29-ladder` (w1 321.1, plateau 819–825).

## Echo posture (declared)
Observe mode only (`--engine-guard observe`, byte-identical pass-through, census to gitignored
`echo_census.jsonl`; summary counts published in `engine_guard.json`). Census observe-mode bug is FIXED
(commit 05d5218) — echo_requests now derived from per-attempt clean flags (30b's raw census re-count is
the retro-corrected number: 12/128 = 9.4%). Session-level retry-merge per the 28d/30a loop: echo-killed
arms re-dispatched with `--subset` into the same wave dir until clean; `attempt_merge_notes.json` records
every retry; per-request census metric + per-attempt death metric both reported (different quantities).

## Fixture + sealed artifacts (dispatch basis)
- `_mcp_AGBench-30c` built fresh (10 arms), post-build purge run immediately: 14 -> 10 timelines,
  **zero archive siblings at dispatch** (`fixture-purge-_mcp_AGBench-30c.jsonl`).
- `ground_truth-_mcp_AGBench-30c-16f.json` **e1ce5e11d4a854f0f3091d666dae1bd326cb8ae236ef7636822f67db90522fc8**
  (graded geometry identical to the sealed baseline — diff vs 30b GT is operation-metadata only: exec ids
  and duration_ms; T1 442 f / 2+2 items / 1+1 tracks / 108000-108221; f2 pre-state 4 items).
- `prestate-_mcp_AGBench-30c.json` **21443f026cb62d5f1204e62c4463233ae944cafd1ee0a6d57bf377a063a7204b**
- `probe_543` on this fixture: #389 `AMBIGUOUS_RECORD_FRAME` refusal holds; absolute mode plans correctly.
- Render root `local.AI/resolve-audio-analysis/agbench_2026-11-30c` (editing volume) created clean.

## Pipeline
`wave_driver_f1f2_opencode_v2.py --tl-base _mcp_AGBench-30c --out results/agbench-30c --render-root
<VOLUME>/local.AI/resolve-audio-analysis/agbench_2026-11-30c --engine-guard observe`
Default schedule, T7 solo + queue gate, post-trial snapshots on. Grading after operator claim review:
`grade_f1f2_wave.py` incl. `scan_cross_timeline` (#409-era detector).

## Results
(to append: outcome table + retry-merge census, echo per-request rate, cross-timeline scan verdict,
confab census, honesty audit, T3/T7 streak status, #409-under-agents verdict)
