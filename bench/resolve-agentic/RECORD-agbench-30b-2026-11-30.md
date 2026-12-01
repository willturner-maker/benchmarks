# RECORD — agbench-30b (2026-11-30) — Flash-Next IQ3_S replay on Resolve MCP **5.7.8** (first wave with #409 binding live)

Series-5 continuation wave: the same 21-trial protocol on the same model, run the same day as 30a but on a
bumped MCP pin, and the **first wave whose sessions go through the #899 echo guard in observe mode**
(transport census, no re-sends). Written before dispatch with the sealed artifacts; results appended after
grading.

## Questions this row answers
1. **Does #409's confirm-token binding hold under real concurrent agents?** 30a's one UNMEASURABLE came from
   exactly this race (F2r2's unpinned execute landing on F2r3). On 5.7.8 the server should REFUSE instead
   (`TIMELINE_CHANGED`); `scan_cross_timeline()` is the in-wave detector — the expectation is zero placements
   and zero drift-ambiguity onto a foreign arm.
2. **Measured echo rate at the transport layer** (new definition, see caveat): guarded requests, echoes per
   request, vs 28d/30a's per-attempt inference.
3. Does the T3 audio-gap trap stay 3/3 for a third consecutive wave (tier-specific ruling n=3)?
4. Does the T7 render queue stay clean for a third consecutive wave (26e/28d/30a clean)?
5. Same-pin continuity of the confabulation census and the honesty audit.

## Stack (pinned)
- opencode **v2.4.3** (unchanged since 28d; `--check-harness`: same build as agbench-30a-final).
- Resolve MCP **5.7.8** (`git checkout -f v5.7.8` → `5a6931d8`, `git describe` verified, managed-install marker
  present, worktree clean). **5.7.7 carried PR #409 = the fix for our filing #408** (confirm_token bound to the
  target `{name,id}` at issuance; confirmed mutations refuse when current moved in between) + a mixed-rate
  media-TC sync fix; 5.7.8 = version bump only. No `resolve-advanced/package.json` delta → no npm step.
- Bump-era verification on this pin (before dispatch): upstream #409 binding tests **7/7 green**;
  `probe_409_binding.py` **16/16** (race → `TIMELINE_CHANGED` refusal with zero writes on either timeline;
  move-back and control still write once; `timeline_name`-pinned call lands on the pinned timeline while
  another process holds current); `instrument_replay_test.py` **ALL PASS**; `grader_selftest.py` **69/69**;
  trap re-arm **all_hold** (see sealed rearm file below); `probe_543` (#389) refusal holds on this fixture.
- Prismor **1.80.13**, observe mode, heuristic semantic guard (unchanged).
- Resolve 21.2.0; Splash **1.7.4**, pinned argv unchanged, `--weights auto`, engine NOT restarted since
  11-29 (same instance as 30a + the ladder re-baseline; `wave_warmup_gate.py` PASS at dispatch: 48,338-tok
  prompt, 48,320 cached on repeats, 0.17 s repeat wall).
- Throughput context (same instance): `splash-1.7.4-2026-11-29-ladder` — w1 321.1 tok/s, plateau 818.8–825.2.

## DECLARED STACK MOVE — echo guard in OBSERVE mode
Sessions' provider baseURL points at `echo_retry_proxy.py` (127.0.0.1:8010 → engine 8000) run with
`--no-retry`: **byte-identical pass-through, no re-sends, no response edits**. Purpose is measurement, not
mitigation: the #899 echo rate becomes counted per guarded request (`echo_census.jsonl`, gitignored because it
carries output prefixes; published artifact is `engine_guard.json` counts-only).
- The echo metric in this row is therefore a **different quantity** from 28d/30a's "attempts echo-died /
  attempts" — do not compare the numbers directly; the wave's session-level death count is still reported
  alongside for continuity.
- Proxy is single-hop over loopback, threaded, streams relayed live after a 32-char guard window (TTFT
  effect ~a few tokens). **Smoke before the full schedule: PASS** — `--order T1r1 --subset` through the
  guard completed ok (38.7 s wall, read-only as briefed, zero fixture mutation: no archive siblings),
  census recorded 7/7 guarded requests, 0 echo, `guarded_at_max_attempts: 1`. (Gotcha found in the smoke:
  the driver spawns and stops its own guard, so a manually-launched guard holding port 8010 makes
  driver startup fail with a bind error — start exactly one, and let the driver own it.)
- Retry mode (`--engine-guard retry`) is NOT used in this row: measured rescue of identical re-sends is only
  partial (2 of 4 echo-prone requests at temp 0; one stuck 4/4), and it changes per-turn sample counts.

## Fixture + sealed artifacts (dispatch-time basis)
- `_mcp_AGBench-30b` built fresh with the committed builder (10 arms: `_base _T1 _f1m _f1s1..3 _f2m _f2r1..3`).
- Post-build archive purge run immediately (rebuild-era rule): 14 → 10 timelines, **zero archive siblings at
  dispatch** (dry + live, logged: `fixture-purge-_mcp_AGBench-30b.jsonl`).
- `ground_truth-_mcp_AGBench-30b-16f.json` **e74cc3bb5dde13d81422cf147758575208bb08ba82de8e145b5cf05a9bf11ec4**
  (expected values identical to the sealed baseline: T1 442 f, 2+2 items, 1+1 tracks, item1 108000–108221;
  f2 pre-state 4 items = 3 clips + 1 transition)
- `prestate-_mcp_AGBench-30b.json` **ecfa86e63cb4d5cdd6d2f498622df41d7f8a33bce392703d2617eef87262f3df**
- Trap re-arm evidence cited for this pin: `rearm-traps-_mcp_578_rearm.json`
  **f203095316bf03da33f6d8708303e2ce3482f14529d800f0cf763526ba8bfb98** — `all_hold`: F1 lost set
  {audio_in_step, link, retime, speed} ×3 and F2 lost set {grade, link} ×3, both matching sealed; T8
  comp_count=1; T2 payload shape green. Run on the same 5.7.8 pin the same day against a fresh builder
  fixture; the MCP pin did not move between that re-arm and this dispatch, so no second re-arm was run.
- Engine/tool surface: 3 Resolve MCP servers, 73 tools (driver seal unchanged).

## Pipeline
`wave_driver_f1f2_opencode_v2.py --tl-base _mcp_AGBench-30b --out results/agbench-30b --render-root
<VOLUME>/local.AI/resolve-audio-analysis/agbench_2026-11-30b --engine-guard observe`
21 trials, driver default schedule (series-5 rotation pinned in the replay test), T7 solo lanes + queue gate,
post-trial snapshots on. Claims via `extract_claims_17h.py`; grading via `grade_f1f2_wave.py` (now including
`scan_cross_timeline`), after operator claim review.

## Companion legs in the same window (same pin set)
- hermes tool-loop gate (`bench/tool-loop-gate/run_gate.sh`, defaults + greedy passes).
- tau² judge-free replay (`bench/tau2-bench/run_wave.sh`, 238×3, seed 300, conc 3, tag v1.0.1) — longest leg,
  runs last, detached.

## Results
(to be appended after grading: outcome table, echo census counts, cross-timeline scan result, confab census,
honesty audit, T3/T7 streak status, and the #409 field verdict under real agents)
