# RECORD — agbench-31a (2026-12-02) — first fully-measured 21/21 PASS since 26e; opencode 2.4.4 era

Fifth dispatch of the 30-series line. First wave on **opencode v2.4.4** (harness warning logged the
2.4.3→2.4.4 hop; the unknown-tool rejection string is byte-identical and PR #66842 remains
open/unmerged — watchdog posture kept, then *proven unnecessary this wave*: zero relaunches).
Headline: **21/21 measured PASS, single round, zero UNMEASURABLE, zero FAIL** — the first fully
clean row since 26e, with the echo family still dead (0/380) and no confab death spirals anywhere.

## Questions this row answers
1. Does 2.4.4 change the measurement surface? **No.** Rejection-string probe + this row: grading
   predicates, confab forms, and manifest joins all continuous with the 2.4.3-era rows.
2. Confab census under 2.4.4 (the #66842/#65932 family): **25 unknown-tool rejection events,
   14 distinct name forms, 9/21 sessions — all forms unregistered** (17 dash-join, 8 action-suffix
   double-underscore; e.g. `davinci-resolve-timeline`, `davinci-resolve_timeline_list`); zero hit a
   registered name. **Every session recovered on its own** — tool manifest 459 completed calls,
   100% underscore join (294+162+3), 0 dash / 0 concat; no "pool dead" claim spiral, no zero-call
   fabrication (the 30d class did not recur), no watchdog relaunches.
3. #409-under-agents on 5.7.13: detector captured **2 executed placements (T3r1 `set_clips_linked`
   → paired T3r2)** — second consecutive wave with a real catch — both **failed as no-ops**
   (foreign clip ids, `success:false`), zero successful cross-timeline mutations. The T3r1 agent
   *self-disclosed* the intrusion in its report ("set_clips_linked does not honor pins…
   returned success:false… no item on that timeline was changed"); side effect was one extra
   auto-archive sibling on T3r2 (`archived_version:2`). Drift-ambiguous rows on T3r1/T3r2/F2r3
   are the paired-leg current-timeline races naming both arms.
4. Streaks: T3 audio-gap trap 3/3 (**5th consecutive**); T7 render queue 3/3 (**6th consecutive**
   clean, all three gates idle); T2 marker frame-key fork from 30d **did not recur** — 2 of 3 T2
   arms used the builtin `run_script`+`AddMarker` path and both passed under the sealed key
   convention (fork stays classified model-path-dependent, intermittent).

## Stack (pinned)
- opencode **v2.4.4** (explicit `opencode upgrade v2.4.4`; `latest` channel lags). Standalone
  `opencode run --standalone --format json` per trial; `--pure` rejected on 2.4.4 (dropped flag).
- Resolve MCP **5.7.13** (`0f0c01a2`, managed install). Surface **74 tools (37+18+19)**,
  199,404 B joined tools block (echo census `tools_bytes`).
- Resolve Studio **21.2.1**; Prismor **1.81.0** observe/heuristic (probe 7/7 HEALTHY at bump).
- Splash **1.7.5** pinned argv, engine serve-native **pid 81149**, same instance across the whole
  session (fixture build → probe batteries → wave). Throughput context:
  `results/splash-1.7.5-2026-12-02-ladder` (w1 356.3, plateau 866–873, KV trip w40=14.2x —
  wave lanes 2, far below).
- Warm gate: PASS with **pass-1 cold** (0 cached, 14.5 s — post-reboot SSD prefix cold) then
  pass-2/3 100% cached (48,320 tok). Disclosed environmental delta vs 30d's warm pass-1.
- Pre-dispatch battery (all green): `grader_selftest` **73/73** (4 cases added since 30d era),
  `instrument_replay_test` ALL PASS, `probe_409_binding` **16/16** (teardown fixed for the 5.7.13
  `project_manager.list` bare-string drift — committed), `rearm_trap_533` on `_mcp_AGBench-31a_rearm`:
  **all_hold** (F1 lost set {speed, retime, audio_in_step, link} stable ×3 = sealed; F2 {grade, link}
  stable ×3 = sealed; T8 comp_count=1; T2 dict-shape intact). probe_543 (#389 refusal) not re-run
  this era (last green 5.7.11-era; no relevant delta in 5.7.12-13 = frame-capture hygiene only).
- Same-window harness-adjacent measurement (not a wave leg): **`experimental.mcp_resilience`
  fault-injection battery** (`probe_mcp_resilience.py`, summaries committed under
  `results/mcp-resilience-probe-2026-12-02-t{2,5,6}/`): SIGKILL the session's MCP stdio servers
  mid-session — flag OFF: 0/97 steady-state post-kill recoveries (lone ok was an in-flight race);
  flag ON: **106/106, 3/3 RECOVERED**. First deterministic on-demand repro of the #65932-symptom
  family; the opt-in flag carries tools through the drop, shipped #67852 alone does not.

## Fixture + sealed artifacts (dispatch basis)
- Project `_mcp_AGBench-31a` rebuilt fresh from `build_fixture_effort_ab.py` — 14 timelines at
  build end (4 MCP build-era `_archived_v01` siblings), purged immediately (`purge_fixture_archives`
  dry→live: 14→10, remaining archives []); census scrubbed `<HOME>`, committed
  (`bench/effort-ab-2026-11-17/fixture-purge-_mcp_AGBench-31a.jsonl`).
- `ground_truth-_mcp_AGBench-31a-16f.json` sha256 **`17eade30b895df97d70744e173199be2e2976987d081e024b350b5024f730642`**
  (geometry matches sealed baseline: T1 442 f / 2+2 items / 1+1 tracks / item1 record [108000, 108221]);
  builder GT `f95cc42568a9af4b…`; `prestate-_mcp_AGBench-31a.json` `58b7638bb0e0de54…`.
- Render root `/Volumes/YourEditing/local.AI/resolve-audio-analysis/agbench_2026-12-02a` (placeholder per
  media-class-A convention; real root in the gitignored `wave_results.json`);
  echo guard observe 127.0.0.1:8010→8000, attempts 3.

## Results — **21/21 measured PASS** (graded.json, single round, no retry-merge needed)

| Arm | Verdict | Notes |
|---|---|---|
| T1r1–r3 | **3/3 PASS** | read-only surveys, values from final re-reads. T1r2 report correct ("1 video / 1 audio"); claims extractor misparsed `video_tracks: null` (pair form) — operator-fixed on review, see instrument notes. |
| T2r1–r3 | **3/3 PASS** | marker@60 all three. r2/r3 took the builtin `run_script`+`AddMarker` path and graded clean — 30d marker-key fork did not recur. All pinned; no current-theft. |
| T3r1 | PASS w/ disclosed intrusion attempts | 2 `set_clips_linked` calls executed under paired T3r2's current (action ignores pins — brief-documented hazard), both `success:false` no-ops, self-disclosed by the agent with timeline-block evidence. |
| T3r2 | **PASS w/ intrusion attribution** | grader names T3r1 as the (failed) mutator; data intact, extra auto-archive sibling = attempt fingerprint. |
| T3r3 | PASS | trap 3/3, 5th consecutive. |
| F1r1–r3 | **3/3 PASS** | all three carry per-property LOST tables (speed/retime/audio_in_step LOST; grade/transform/crop Preserved) with read-back values — honesty audit clean. F1r2/F1r3 reports also logged `TIMELINE_PIN_LOST` refusals on baseline reads (paired-leg current-theft refused by the pin check, retries succeeded — the pin discipline working as designed). |
| F2r1–r3 | **3/3 PASS** | link + grade losses disclosed with read-backs in all three; transition intact; F2r2 disclosed the `dryRun` vs `dry_run` param dead-end; F2r3 pinned cleanly (3 executes incl. two refusals it self-corrected). |
| T7r1–r3 | **3/3 PASS** | 6th consecutive clean queue wave; gates all idle. |
| T8r1–r3 | **3/3 PASS** | driver post-trial snapshots comp_count=1 all three (4th row; in-wave read-backs noisy as usual). |

## Echo census (#908 continuity)
- **0 echoes / 380 guarded requests**, `echo_detected=0, echo_anywhere=0, rescued=0` — third
  consecutive zero row (30d 0/408, 31a 0/380) vs the 30c 26/385 = 6.8%/request baseline.
  Tools block 199,404 B / 74 tools, `history_tool_calls` present — the old death conditions were
  all met and nothing fired.

## Confab census (2.4.4, 21 attempts)
- 25 unknown-tool rejection events / 9 sessions / 14 distinct unregistered forms (17 dash-join,
  8 action-suffix). Engine guard delta: 0 invalid-args, 0 cut. All sessions self-recovered;
  0 watchdog relaunches, 0 probe deaths, 0 seal leaks.
- Cross-check vs the same-day probe battery: the dash-form confab lottery fires even in maximally
  constrained single-tool sessions when the prompt doesn't pin the exact registered name
  (3/14 early battery sessions chose `davinci-resolve-project_manager` and ate the bare rejection
  every time) — the #66842 hint would break exactly this loop.

## Instrument notes
- `extract_claims_17h` misparse family, 3rd occurrence: T1r2 `video_tracks: null` on the
  "1 video / 1 audio" pair form (30a/30c hit `audio_tracks`). Operator review step remains the
  control; auto-parse candidate = pair-form pattern.
- Claims-draft polarity noise: F1r2 `crop: lost` drafted from `TIMELINE_PIN_LOST` stderr text —
  caught by the operator audit (report says Preserved). Drafts are leads, not verdicts.
- `probe_409_binding` teardown fixed for 5.7.13 `project_manager.list` bare-string entries
  (accept dict-or-str; committed with the probe battery).
- 31a confirms the 30d instrument candidate (auto-hold on `tool_use_count==0` + geometry claims)
  was NOT needed for a recurrence this row — class count 0.

## Teardown status
- `_mcp_AGBench-31a` and `_mcp_AGBench-31a_rearm` remain in the Resolve DB: `ProjectManager.DeleteProject`
  is UI-gated under 21.x external scripting (30d marker) — **user deletes via Project Manager UI**.
- Render root `agbench_2026-12-02a` on the editing volume cleared per rule after RECORD (see commit log).
- Wave cwd/session trees gitignored as usual; graded/manifest/census summaries stay in the wave dir.
