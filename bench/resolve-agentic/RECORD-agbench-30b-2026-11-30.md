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
- Resolve 21.2.0; Splash **1.7.4**, pinned argv unchanged, `--weights auto`. **CORRECTION made
  post-dispatch**: the stack line here originally claimed "engine NOT restarted since 11-29 (same
  instance as 30a + the ladder re-baseline)" — WRONG: the live instance `2d98e12f01b18009` started
  **13:56:49 on 2026-11-30**, while 30a's sessions ran 09:03–09:09 on the previous instance. 30b is
  therefore an engine-instance change relative to 30a (disclosed confound class: cold cache tiers on
  fresh instances, 26b/28d precedent). `wave_warmup_gate.py` PASS at dispatch: 48,338-tok prompt,
  48,320 cached on repeats, 0.17 s repeat wall.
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

**STATUS: wave INVALID as a scored row — environmental echo collapse, diagnosis in progress (2026-11-30 eve).**

What happened: the 21-trial dispatch ran 18:29–18:39 and **12/21 sessions died with the #899 echo as
their final text** (echo-XML final results on T1r1, T1r2, T2r3, T3r1..3, F1r1, F1r2, T7r1, T8r1, F2r1,
F2r3). No grading was performed; arms from dead sessions made partial/no mutations. Fixture stays up
for diagnosis until the disposition decision.

**First-ever transport-measured echo rate (observe census, counts-only from `engine_guard.json`
pattern):** 128 guarded chat requests, **12 echo requests = 9.4% per request** (11/107 history-bearing,
1/21 no-history). Every observed echo killed its session — opencode treats the XML-text turn as a
final answer, no engine-side or harness re-sample. Echo prefixes match #899 exactly
(`<tool_call> <function=davinci-resolve-…`).

**Census bug found and fixed** (`echo_retry_proxy.py`): in observe mode (`--no-retry`, attempts=1) the
retry-loop `echo_seen` flag never fired, so `engine_guard.json` reported **0 echoes while 12 were
actually recorded in attempts_meta**. Summary now derives echo_detected from the per-attempt clean
flags. The 30b published summary would have been wrong — caught only because the raw census was read.

**Why 30b looks worse than 30a (candidate causes under test, none yet confirmed):**
1. **Engine instance changed between 30a and 30b — RECORD stack line was WRONG and is corrected here**:
   current instance `2d98e12f01b18009` started **13:56:49 today**; 30a sessions ran 09:03–09:09 on the
   previous instance. The stack note "engine NOT restarted since 11-29 / same instance as 30a" was
   false at dispatch time. Cold-tier/cache-state confound on fresh instances is a disclosed issue in
   this series (26b/1.7.3, 28d/1.7.4) — an instance swap mid-day is exactly that class.
2. **Guard in the path** (byte-identical pass-through but fresh upstream TCP connection per request):
   no known mechanism to raise echo probability, but not yet excluded. An A/B probe (direct vs through
   observe-guard, same instance, same 193 KB + history surface, temp 0) is running to separate this
   from (1). Earlier same-session hints are contradictory at n=4 (direct 1/4 first-attempt echo at
   full-mass+history vs through-guard 4/4 first-attempt) — deliberately not leaned on.
3. **MCP 5.7.8 schema mass +1,241 bytes**: session tool blocks measured **194,702 B** in the census vs
   the probe/wave-doc 193,461 B (the #409 pin params grew the confirm-gated mutator schemas). Small,
   but the dose-response curve is steep near this region.
   4. Chance at small n (28d 7/28, 30a 8/29 restart-deaths vs 30b 12/21 first-dispatch deaths — but
   30a's "0 echo finals" is a RETRY-MERGE artifact: the -final dir only contains survivors, so the
   honest 30a comparison is 8/29 attempts, not 0/21).

**Metric definitions this row establishes (keep for future waves):** per-request echo rate (census) is
the primary #899 metric from now on; per-attempt session-death rates remain the continuity metric.
The two are NOT interchangeable. Session death per echo observed: 12/12 (opencode never retries an
XML-as-text turn).

Next: A/B probe verdict → decide disposition (engine restart + fixture rebuild + re-dispatch, with or
without retry mode) — operator decision required before re-dispatch.

**A/B verdict (run after the wave, same engine instance, back-to-back legs, probe temp 0, n=4/case):**
direct 8000 = **1/24** echoes (A full-mass+history 1/4); through the observe guard 8011 = **3/24**
(A 3/4), all three flagged in the census with the exact #899 prefix. 1-vs-3 of 24 is small-n noise
(Fisher p≈0.6); BOTH legs echo only at full-mass+history — signature intact either way. **The guard is
not implicated.** Also visible: the A-case rate is wildly run-correlated at temp 0 (1/4, 3/4 across
legs — stickiness: one prefix draw per run clusters outcomes), which is the honest reading of 30b's
12/21: #899 within band, amplified by run-level correlation on a fresh engine instance — not a new
fault introduced by the bump or the proxy. MCP 5.7.8 schema growth (+1,241 B) stays open as a small
dose-response contributor; no isolation test run.
**Disposition (operator-confirmed 2026-11-30 eve):** 30b stays ungraded as an environmental-collapse
row (census + session logs kept as evidence; the fixture project is torn down as contaminated
partial-mutation state). Scored re-dispatch runs as **agbench-30c** on the same day/pin line with the
**protocol-identical posture: observe-mode guard (measurement only) + session-level retry-merge** for
echo-killed arms, exactly the 28d/30a loop. Retry mode explicitly NOT used.
