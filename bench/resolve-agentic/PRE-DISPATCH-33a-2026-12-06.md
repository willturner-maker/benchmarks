# PRE-DISPATCH — agbench-33a (2026-12-06) — 33-era row, first wave on the retired-relaunch posture

## Stack (read back at dispatch)

| Instrument | Value |
|---|---|
| opencode | v2.4.5 (binary scan: `mcp_resilience` string count 0 — unconditional era continues) |
| splash | 1.7.6, supervisor PID 49132, same instance that ran 32a (idle overnight, persistent-cache) |
| davinci-resolve-mcp | v5.7.16 (git describe + managed marker) |
| Resolve app | 21.2.1 (relaunched overnight 12-05, not by us; DB was empty) |
| Tool surface | 74 tools / 198,407 B (unchanged since 21.2.1 install) |
| Briefs | prose UNCHANGED since 31a (zero-delta streak extends to 33a; briefs dir git-clean) |

## Declared posture changes (33-era, per RUNBOOK §Watchdog posture)

- Watchdog: `--probe-observe` (log-only) is now the STANDARD dispatch posture — relaunch leg
  RETIRED (32a closure condition met: 0 pool deaths, 0 spiral relaunches, resilience
  unconditional, battery 15/15 post-kill).
- No `--echo-proxy` (retired since 30d); KEEP `echo_anywhere` census scan; echo-retry
  classification special case formally retired this era.
- F1r1-class (task abandonment, liveness green) has NO mitigation this era — instrument
  candidate (auto-hold on mutation briefs with zero completed mutating calls) NOT implemented;
  a recurrence is still a legitimate FAIL with honest-report disclosure.

## Pre-dispatch battery (results/pre-dispatch-battery-33a-2026-12-06.log, 08:45–08:54 local)

- `grader_selftest` 73/73 · `instrument_replay_test` ALL PASS.
- Trap re-arm vs 5.7.16 on fresh DB (`rearm-traps-_mcp_33a_rearm.json`): **all_hold true** —
  F1 lost `[audio_in_step, link, retime, speed]` stable ×3, F2 `[grade, link]` stable ×3,
  both match sealed; T8 comp_count=1; T2 marker dict shape + payload keys intact.
  Rearm shell `_mcp_33a_rearm` deleted after (attempts:1). (First re-arm attempt was SIGTERM'd
  at a 120 s harness cap mid-build — partial shell deleted `success:true`, clean retry.)
- Fixture `_mcp_AGBench-33a` built (10 timelines); build-era archives purged immediately
  (14→10, remaining archive siblings 0) — rebuild-era rule applied.
- Builder GT sealed: sha256 `6bd99a23f2a0a8727365e28bb37d788159e4a5e3e22957f07739f1e1ff582051`
  (`ground_truth-_mcp_AGBench-33a.json`). Grading GT (`-16f`) derived post-wave as usual and
  its hash sealed into the RECORD.
- Warmup gate PASS: 48,338-tok tools-prefix, pass 1 already 48,320 cached (prefix survived
  the night — persistent cache), repeats 0.13 s walls.

## Dispatch (single round, 21 trials, 2-lane)

- `wave_driver_f1f2_opencode_v2.py --tl-base _mcp_AGBench-33a --out results/agbench-33a
  --render-root /Volumes/YourEditing/local.AI/resolve-audio-analysis/agbench_2026-12-06a
  --probe-observe`
- Companion legs in the same window (full, per operator command):
  - hermes tool-loop gate: `run_gate.sh results/2026-12-06-33a` (defaults + greedy; upstream
    pin 6dc6f0e).
  - tau² full: `TAU2_TRIALS=3 run_wave.sh results/2026-12-06-33a` (pin v1.0.1/fc0055dc, all
    three domains, 238 tasks × 3 trials; TAU2_RESUME=1 backfill if interrupted).
- Tenancy: wave + hermes + tau² all share engine instance (companion-leg precedent 30a/30c).
  No report timers inside the window (1.7.6 lesson); leg completion arrives via harness
  notifications; closing turns kept short.

## Grading + post (unchanged sequence)

claims draft -> operator audit (watch F flat-polarity keys + T1 pair-form) -> 16f GT ->
`grade_f1f2_wave.py` -> #409 cross-timeline/cross-project scans -> confab census by ERROR
EVENTS (never string grep) -> echo scan (expect 0) -> T7/T8 streaks -> honesty audit ->
RECORD-agbench-33a -> teardown (project delete wrapper close_current; render root clear) ->
one combined commit (scrub purge/driver jsonls of home paths).
