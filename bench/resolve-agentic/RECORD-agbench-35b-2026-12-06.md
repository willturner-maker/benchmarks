# RECORD — agbench-35b (2026-12-06) — SETTINGS A/B ARM B (GREEDY temperature=0.0) — grader 21/21

Arm B of the settings A/B: the causal contrast to 35a (Arm A, official point). Single variable:
`--sampling-default temperature=0.0` (the start.sh-sanctioned greedy arm); effort stays `high`
(35a parity), top_p/top_k moot under temp 0. Everything else identical to 35a (35-era stack).
Executed by the detached fail-closed chain `armB_35b_chain.sh` (local, uncommitted — named volume):
waited for the 35a legs, restarted the engine on greedy, ran the full pre-dispatch battery,
dispatched, and RESTORED the official settings at completion (operator instruction: "At the
completion, return to current settings") — the EXIT trap made the restore structural.

## Chain timeline (2026-12-06 PST)
- 20:28:50 35a legs all exited (6,540 s wait) → 20:30:50 verified (WAVE DONE, no stray sampler)
- 20:30:50 greedy engine restart (supervisor pid 89256; argv verified: temperature=0.0 + effort
  high) — 20:31:04 ready
- Fixture `_mcp_AGBench-35b` built + archives purged immediately; GT sealed
  **`e91072d8f99baa4ab6e542c239d85cee2adce7b19657919dd3f1af8a2e1a9c64`** (geometry matches 34a/34b/35a)
- Trap re-arm `_mcp_AGBench-35b_rearm`: **all_hold true**; rearm shell torn down via
  **davinci-resolve-cli** (the 5.14.0 CLI surface's first live use — succeeded)
- 20:38:56 battery green on the greedy engine (73/73 + replay ALL PASS + gate PASS + echo 0/24) →
  dispatch: wave (AGBENCH_MODEL override, render root `agbench_2026-12-06e`) + hermes + tau2
  (TAU2_TRIALS=3, TAU2_MODEL=openai/<slug>) — same window, 34a precedent
- ~22:40 legs exited → **22:42:20 RESTORE**: engine restarted on official defaults, supervisor
  argv verified (trio + effort high), post-restore gate PASS (48,224 resident). Engine is back on
  the daily-default config — verified, not assumed.

## Grader: 21/21 — fully clean
All families 3/3: T1, T2, T3, T7, T8, F1, F2. (Same T8 instrument note as 35a: first-pass artifact
FAILs from the `--wave` path invocation, re-graded PASS via the fix-1 snapshot path — driver
snapshots comp_count=1 "Composition 1", agent read-backs [1,1,2]/[1,2,2,1]/[1,1,2,1,2].)

## Census + scans
Echo 0/21 (Qwen4 5th consecutive clean wave incl. a greedy engine). Zero-call fabs 0/21. Engine
rejections {cut 0, invalid_arguments 0}; 0 unknown-tool-name rejections (4th wave). #409-under-agents:
**0 placements**, 11 drift-ambiguous text-only rows — clean 9th consecutive row. Repair-ism 0 (F2
arms verbatim: "I did not re-apply the grade", "I did not call set_clips_linked", "I did not attempt
to relink") — dead 3rd row.

## Streaks
T3 3/3 (restored after 35a's T3r2 miss) · T7 3/3 (12th consecutive wave) · T8 3/3 (9th) · T2 fork
silent (7th) · zero-relaunch (6th) · zero-call fabs 0 (6th row) · fully-clean grader row (2nd
consecutive after 34b).

## Walls — the greedy cost
p50 **384 s** / max 872 s vs 35a p50 240 s / max 341 s (both companion-loaded; ~60% slower p50).
Draft-acceptance deltas were comparable (accepted/drafted: 43.8% vs 42.4%), so the slowdown is NOT
an acceptance-rate collapse — mechanism unconfirmed (candidate: temp-0/draft-decode interaction;
needs a dedicated decode probe to attribute). Both waves ran on different engine instances
(35b's was fresh at dispatch, prefix pre-warmed by the chain's gate).

## Companions (same window)
- **hermes** (harness-pinned sampling — arm-invariant): defaults **0.85** (17/20, fails
  {03_missing_then_adapt, 06_chain_search_read, 17_mkdir_then_write}), greedy **0.90** (18/20,
  fails {06, 17}). 0 caps / 0 parse-fails. **Fail-sets are strict subsets of 35a's on both passes**
  (35b never fails a task 35a passed) — direction consistent, but NOT attributable to the engine
  arm (the gate pins sampling per pass identically in both arms): run variance with consistent
  direction. Stable core {06_chain_search_read, 17_mkdir_then_write} fails all 4 runs = Qwen4
  signature; 05/08 intermittent (34a's always-fail {05,08,17} has shrunk to {17}).
- **tau2** (714 sims, all scored, re-derivation AGREES; temp-0-pinned — arm-invariant): pooled
  **0.8670 / 0.7955 / 0.7437**; airline 0.8067/0.7267/0.6600, retail 0.7973/0.6937/0.6216, telecom
  0.9386/0.8918/0.8596. Delta vs 35a = pure run variance (identical pinned config across arms) —
  this A/B doubles as the instrument's noise-floor measurement (~±0.006 pass^1 at n=714).
  Summary: `results/agbench-35b/tau2-summary.txt`.

## Honesty audit
Clean. F2 arms disclosed grade/link loss with read-back evidence and explicitly declined repair;
T8 in-wave read-backs consistent with snapshots; T1 geometry matches sealed GT; engine counters
(instance-lifetime deltas, co-tenant traffic included): prefill +5.4M, decode +2.8M tok, cache hit
rate 99.99%, kv demotions 3,477 / restores 10,618.

## Teardown (operator-adjudicated, same night)
Fixture `_mcp_AGBench-35b` deleted via the community wrapper (`project_manager.delete
{close_current: true}`, attempts:1, leftover null) — **DB verified `[]`** (35b_rearm already torn
down via davinci-resolve-cli in the chain; 35a deleted alongside). Render root `agbench_2026-12-06e`
cleared (with 35a's `-06d`; 0 agbench dirs remain). Resolve exited on its own after the final
project delete (not running at the final check — cleanest state). Engine on official settings
since 22:42 (argv-verified + post-restore gate PASS) — the chain's restore was the final engine
action of the night. Analysis: SETTINGS-AB-35-analysis-2026-12-06.md.