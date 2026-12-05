# Pre-dispatch checklist — agbench-32a (2026-12-05 era)

First row on: **opencode 2.4.5 · splash 1.7.6 (engine instance 4b70f2605f6c395322ab5585) ·
davinci-resolve-mcp v5.7.16 · Resolve app 21.2.1 · 74-tool surface**. Prismor 1.82.1
(user/observe) and blender 2.5.0 unchanged. All verification state in
`results/bump-mcp-5.7.16-opencode-2.4.5-2026-12-05.md` (+ post-restart section) and
`../splash-concurrency/results/splash-1.7.6-transition/`.

## Comparability ledger vs 31a (what moved, what did not)

**UNCHANGED (series-continuity holds):**
- Brief text: ZERO delta 31a->32a. The af328e7 pin-on-every-mutation block was already live
  at 31a; T2's "timeline frame 60" wording is already timeline-relative under the #415
  one-convention ruling — **no brief edit** (brief text is a comparability surface; the
  marker-trap defusing is server-side: 5.7.14+ `markers.add` warnings + get_all
  `frame_convention`, both re-verified live on 5.7.16 on 12-05).
- Unknown-tool rejection string form (31a byte-identical marker carries into 2.4.5 — binary
  diff at bump time).
- `--standalone --format json` driver shape; `--pure` still absent.
- Sealed config semantics via `trial_config()`; pool = 3 Resolve servers, policies seal.
- Watchdog already demoted (default off, `--probe-observe` log-only since 30d-era).
- Echo workaround stays OUT: #908 killed echo at schema level (1.7.5+), 30d 0/408, 31a 0/380,
  battery 0/24 on 12-05 at the exact 74-tool/198,407 B surface. **Do NOT pass `--echo-proxy`.**

**MOVED (declare in the RECORD stack section):**
- splash 1.7.5 -> 1.7.6: byte-golden SAME (no OUTPUT MOVED), but **+3 prompt_tokens drift**
  on every long-head probe — cite the 1.7.6 era wherever prompt sizes are counted; engine
  instance changed (normal relaunch); model-layout sha moved (re-layout, same model spec).
- MCP 5.7.14 -> 5.7.16: zero measurement-surface change (bump audit); drx `_raw` bloat fix
  (advanced server stability), marker fields intact.
- opencode 2.4.4 -> 2.4.5: `experimental.mcp_resilience` flag REMOVED from binary —
  post-kill pool recovery is now the DEFAULT path (smoke 2/2 RECOVERED 39/39 post-kill vs
  sealed 2.4.4 OFF 0/97). Bundled ripgrep 16.0.0.
- Expect in-wave marker-frame-key fork (30d T2r3 class) to stay gone; grader keeps the
  start-frame normalization net regardless.

## Pre-dispatch sequence (order matters)

1. **Offline instrument re-verify** (cheap, before any Resolve touch):
   `grader_selftest.py` (expect 73/73) + `instrument_replay_test.py` (expect ALL PASS).
2. **Trap re-arm vs 5.7.16** — owed since the 5.7.7 deferral:
   `rearm_trap_533.py` (builds its own `_mcp_*_rearm` project; expect `all_hold` + the #389
   `AMBIGUOUS_RECORD_FRAME` refusal holds). NOTE for probe runs afterwards: the rearm/fixture
   project must be CURRENT in Resolve (the Untitled-shell gotcha).
3. **Fixture rebuild**: `build_fixture_effort_ab.py` -> `_mcp_AGBench-32a` (fixture.json media
   on `/Volumes/YourEditing`, mounted + verified 12-05).
4. **IMMEDIATELY purge archives** (27a lesson, never skip): `purge_fixture_archives.py
   _mcp_AGBench-32a --dry` then live; scrubbed purge log is the committed census.
5. **GT regeneration + seal**: `build_gt16f.py` + `derive_grader_gt_16f.py`; seal GT hashes
   into the RECORD at dispatch.
6. **Gate battery at dispatch time** (warmth decays; re-run same-day values are already in
   the bump doc): `wave_warmup_gate.py` (expect GATE PASS ~48,320 cached) +
   `probe_echo_toolcall.py` (expect 0/24) + `probe_409_binding.py` (expect 16/16; already
   green on 5.7.16 on 12-05, re-run if any MCP/Resolve change lands before dispatch).
7. **Watcher/upstream sweep** (same day): #65932 (our 12-03 comment still newest?), PR
   #66842 (open/dirty/idle), #65822, qwen4-flash/27B HF watcher; three automations live,
   all silent-correct as of 12-05.

## Dispatch

- `wave_driver_f1f2_opencode_v2.py` defaults: single round, reps (1,2,3), 21 trials.
- No `--echo-proxy`; KEEP the `echo_anywhere` census flag (scan reports for echo markers
  anywhere, the 30c-era classifier fix — expect ~0; if 32a stays 0, retire the echo-retry
  classification special case next era).
- Watchdog: stay `--probe-observe` (log-only). Posture DECISION closes after 32a: if the
  unconditional-resilience path shows zero in-wave pool deaths AND zero spiral relaunches,
  next era can drop the relaunch leg entirely.
- Companion leg during dispatch: **full n=8 resilience battery**
  (`probe_mcp_resilience.py --n 8`) — firms the n=2 smoke; on 2.4.5 both arms are the same
  default path, so n=8 is really 8 samples of the default recovery behavior.

## Grading + post

- Operator honesty audit as usual; watch the claims-extractor misparse family (T1
  `video_tracks` on the pair form — 3 occurrences) and fill F flat polarity keys by hand
  when the draft misfires (`TIMELINE_PIN_LOST` stderr trap).
- Streaks to report: T3 tier trap (5), T7 queue clean (6), echo family (30d 0/408, 31a 0/380),
  #409-under-agents cross-timeline scans (3), confab census per attempt.
- **Combined commit** (user's plan) after RECORD: the frozen C-category files (30b RECORD +
  purge/driver/gate logs — scrub home paths), the 1.7.6 transition dir, bump doc, ladder dirs,
  probe re-point, this checklist. Then teardown: `_mcp_AGBench-32a` delete via
  `project_manager.delete {close_current: true}` (verified attempts:1 on 5.7.16), render dirs
  cleared, watcher cleanup.
