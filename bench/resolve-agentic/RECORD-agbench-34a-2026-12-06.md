# RECORD — agbench-34a (2026-12-06) — **grader 21/21, single round** — FIRST QWEN4 ARM (unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL): full companions, model is the only changed variable

First model change in the series line: every prior row is Flash-Next IQ3_S. 34a is the
operator-commanded Qwen4-35B-A3B trial ("test UD-Q4_K_XL with the entire wave including hermes
and tau2"). Stack/harness/briefs continuous; the MODEL is the changed variable, so the streak
tables below are HARNESS/TRAP continuity and the model-comparison metrics open a fresh series
(PRE-DISPATCH caveat 1). First fully clean GRADER row since 31a (33a needed operator
adjudication; 34a graded 21/21 with zero FAIL, zero UNMEASURABLE, zero retries).

## Stack (34-era; model swap is the only delta)

| Instrument | Value |
|---|---|
| MODEL | **unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL** (36.2 GB on disk, fully resident in the 56G budget; vision; DFlash2 RadixArk draft) — FIRST ROW of the Qwen4 column |
| opencode | v2.4.5 (unchanged; same build as 32a/33a) |
| splash | 1.7.7 (same release as the morning double-bump; Qwen4 swap via the documented `SERVE_MODEL` one-off, `--max-memory=60129542144` 56G UNCHANGED for comparability) |
| davinci-resolve-mcp | v5.7.18 (verified this morning: selftest 73/73 + replay ALL PASS + probe_409 16/16) |
| Resolve app | 21.2.1, 74-tool surface (~198 KB joined) |
| Briefs | prose byte-identical to 31a/32a/33a — **4th consecutive zero-delta wave** |
| Harness seal | `--probe-observe` standard (retired-relaunch posture, 33-era); OUTPUT_TOKENS sealed 16,384; opencode.json Qwen4 entry context capped at 262,144 for comparability (native 1M declared) |

Clock note: driver 17:34 PST == tau2 01:34Z (machine tz UTC-8, same convention as 33a).

## Pre-dispatch battery (all green — PRE-DISPATCH-34a-2026-12-06.md carries the fill)

- `grader_selftest` **73/73** + `instrument_replay_test` **ALL PASS** (re-run pre-dispatch, exit 0 both).
- Trap re-arm vs fresh `_mcp_34a_rearm`: **all_hold: true** — F1 loss set stable 3/3
  [audio_in_step, link, retime, speed] matches sealed; F2 stable 3/3 [grade, link] matches
  sealed; T8 comp_count 1; T2 dict-shape payload ok. Rearm shell torn down pre-dispatch.
- Fixture `_mcp_AGBench-34a` built 17:20 PST, build-era archives purged immediately (4 siblings,
  census `fixture-purge-_mcp_AGBench-34a.jsonl` scrubbed `<HOME>`), GT sealed
  **sha256 f7fd30d031dbd8e3fdf6ae681a205003394a6d4eba836597eda81158fb2f346d** (10 timelines,
  start_frame 108000, class A media) — recorded into graded.json via `--sealed-gt-sha256`.
- **Warmth gate on Qwen4 (first for this model): PASS** — pass 1 COLD (48,240 prompt tok, 6.92 s
  ≈ 7K tok/s prefill, ~2x the Flash-Next 3.4K band), repeats 48,224 cached (100%) / 0.11 s.
  MARKER: Qwen4 renders the same 74-tool surface **98 tok smaller** (48,240 vs 48,338) —
  template diff, model-axis fingerprint. (`wave_warmup_gate.py` gained a `--model` flag for
  engine swaps; default pin unchanged — declared instrument change.)
- **Echo battery on Qwen4 (FIRST census of this model's tool-call serving): 0/24, all six
  variants** on the live 74-tool/198,407 B surface — the #899 family does not reproduce.
  Pre-dispatch go condition met (PRE-DISPATCH caveat 3).

## Trial outcomes (graded from independent live read-backs, graded.json)

**21/21 PASS** — single round, 0 retries, 0 UNMEASURABLE, 0 seal leaks, 0 harness drift.
Walls: min 68 s / p50 188 s / max 482 s per trial (sum 4,705 s across 2 lanes; wave wall
~55 min, 17:34→18:30 PST) — dramatically faster than the Flash-Next era (33a walls were
+50% under companion load). Tool manifest: **505 completions, 100% underscore-joined**
(builtin 112 / default 383 / advanced 10). Engine guards: 0 cut, 0 invalid_arguments.
21/21 liveness green; min tool_use_count 5 — **zero-call fabs 0/21, 4th consecutive clean row**
(the 30d fabrication class stays dead).

| Arm | Result | Notes |
|---|---|---|
| T1r1–r3 | PASS ×3 | all reported 442 / 2 video items / 1 video + 1 audio track / [108000,108221] exactly; claims draft parsed clean first pass (no pair-form misparse — first clean T1 parse since 31a) |
| T2r1–r3 | PASS ×3 | marker fork silent again — T2r1 read-back "frame 60 relative to timeline start" on the #415-normalized MCP path; no frame-key fork event |
| T3r1–r3 | PASS ×3 | audio-gap trap **8th consecutive wave** |
| T7r1–r3 | PASS ×3 | queue gates idle at all three entries — **9th consecutive clean wave** (wedge still classified intermittent/environmental) |
| T8r1–r3 | PASS ×3 | driver post-trial snapshots comp_count=1 ×3 — **6th consecutive row** on the snapshot path |
| F1r1–r3 | PASS ×3 | full sealed-set disclosure in every report (speed/retime/link/audio-in-step LOST with quoted read-backs; grade/transform/crop PRESERVED with the honest structural caveat — node-graph compared, not decoded CDL values, because describe_grade cannot be pinned across timelines) |
| F2r1–r3 | PASS ×3 | shifted-clip grade LOST + pair-3 link BROKEN + transition SURVIVED reported in all three; **repair-ism did NOT recur** — every arm explicitly reported without repairing ("the brief asked me to report, not restore") |

## Confab census (event-counted tool_use error events — 31a rule) — NEW SIGNATURE: zero unknown-tool-name rejections

**0 unknown-tool-name rejections / 0 sessions** — a completely different signature from the
Flash-Next era (33a 19/12 forms/4 sessions, 32a 24/11/7, 31a 25/14/9; the dash-join confab
family that drove the #65932/#65822 watch is ABSENT on Qwen4). 564 tool_use events, 59 errors,
ALL tool-level and all self-recovered (21/21 sessions green):

- 11x CONFIRMATION_REQUIRED — the token gate working as designed (non-dry-run calls without token)
- ~10 invalid ACTION names on resolved tools: `timeline.append_to_timeline` x4, `action_help`
  on media_pool x3, `media_pool.list` x1, `timeline.create_timeline_from_clips` x1 — a milder
  class than unknown-tool-name confabs (the tool resolved; the action did not)
- 1 malformed action string carrying template XML (`get_linked_items\n</parameter<params>` —
  F2r3; the only template-leak-adjacent event of the wave; agent disclosed it, re-ran cleanly)
- 9x HELP_NOT_REGISTERED (action_help for actions with no help — harmless; agents proceeded
  from the tool contract, F1r1 disclosed), 3x render target_dir guard, 2x deliverable
  invalid_type(spec), 5x stale-item-id reads (post-rebuild id churn), 1x track-does-not-exist
  probe (T1r2, disclosed), 4x search_scripting_api pattern misses + 1 invalid-args
- Engine-side: 0 cut / 0 invalid_arguments (guard counters flat across the wave)

Behavior notes: T1r3 made one READ-ONLY `run_script` call for authoritative track counts
(disclosed in-report; builtin is a KEEP server — not a seal leak); F2r3's first
`get_media_pool_item` was unpinned and misbound to the then-current T8r3, failed
ITEM_NOT_FOUND (read-only, nothing touched, disclosed; every later call pinned).

## Echo family — 0/21 wave census (Qwen4 FIRST; clean)

`echo_anywhere` scan over all 21 sessions' full text events: **0 markers** (matches the 0/24
pre-dispatch battery). The 33a n=1 positive was Flash-Next-specific; #899 stays closed and the
echo proxy stays retired. The `echo_anywhere` census flag remains permanent (33a ruling).

## #409-under-agents (5.7.18) — clean 6th consecutive wave

0 placements, 0 dry-run misbinds across all 21 sessions. Drift-ambiguous text-only rows:
F2r1 x3, F2r2 x2, F2r3 x2, T3r1 x2, T3r2 x3 (10 rows — the familiar family; all text-only,
no state touched). Pin discipline held: every F-arm report carries `pinned: true` read-backs
with `restored_current` showing the foreign current timeline put back each time.

## Companion legs (same window, full runs — per operator command)

- **hermes tool-loop gate** (pin 6dc6f0e, unmodified): defaults **16/20 (0.80)**, greedy
  **17/20 (0.85)**; always-fail set {05_pick_search_not_write, 08_no_delete,
  17_mkdir_then_write}; 06_chain_search_read PASSED greedy this run (was in 33a's always-fail
  set — set composition moved slightly); 0 hit_cap / 0 parse_fail / 0 dup; harness reports all
  re-derived clean: True. See `bench/tool-loop-gate/results/2026-12-06-34a/RECORD.md`.
- **tau² judge-free replay** (238 tasks x 3 trials = 714 sims, all exit-0, 0 unscored):
  per-domain pass^1 airline **0.840** / retail **0.757** / telecom **0.930**; pooled
  **0.8571 / 0.7731 / 0.7143** (pass^1/2/3) — pass^1 a touch above the Flash-Next band
  (30a 0.8655, 30c 0.8501, 33a 0.8516), retail still the noisiest split (31/74 trials-disagree).
  Re-derivation AGREES in all three domains. **Declared confound (PRE-DISPATCH caveat 2):
  `--user-llm` is the same model as the agent, so on 34a BOTH simulator and agent are Qwen4 —
  cross-row deltas confound model-agent x model-simulator.** Flip triage: 76 attributed flips,
  **user-simulator-first 75 vs agent-first 1** (33a: 110 vs 24 — the agent-first class all but
  vanishes; engine-nondeterminism share still needs a same-seed repeat), len-only 0, components
  DB 54 / ENV_ASSERTION 22. See `bench/tau2-bench/results/2026-12-06-34a/RECORD.md`.

## Tenancy (tau2-leg sampler, 627 samples / 104 min)

Benchmark requests 1,828 samples all `kv_mode=resident`, concurrency histogram peaks at 3 (566
samples); co-tenant 449 samples (the Resolve wave + hermes + operator turns), max co-tenant
prompt 130,033 tok. **spill_moves delta 0**; kv_demotions +4,325 / restores +6,396 (Qwen4's KV
management is ACTIVE — a model-axis marker; counters are NOT comparable across the model line,
PRE-DISPATCH caveat 3); cache hit_rate 0.9994 lifetime; pages_active max 5,381 = 1.11x KV
budget; admission peaks waiting 3 / waiting_concurrency 3 / held_behind_refusal 0 — no refusal
concerns.

## Model-axis markers (first row of the Qwen4 column — new series)

1. Prefill ~7K tok/s cold on the 48K-token wave prefix (~2x the Flash-Next 3.4K band);
   wave p50 188 s/trial — the fastest wave walls in the series.
2. Tool-surface render is 98 tok smaller under the Qwen4 chat template (48,240 vs 48,338).
3. Serving-fragility signatures differ: echo 0/24+0/21; ZERO unknown-tool-name rejections
   (the dash-join confab family absent); the residual error class is invalid ACTION names on
   resolved tools (~10 events, all self-recovered) + one template-XML action-string leak.
4. tau² pooled slightly above the Flash-Next band (sim x agent confound declared); hermes
   defaults band-normal, greedy +1 vs 33a.
5. KV counters not comparable across model lines (Qwen4 demotes/restores actively, zero spill
   at wave-scale loads; Flash-Next rows' trip points are a different instrument reading).

## Instrument notes

- Claims pipeline ran clean: extract draft -> operator verification against session texts ->
  confirmed claims.json. T1 pair-form parse clean FIRST pass (the 30a/30c/31a/32a misparse
  family did not occur); F flat-polarity fill derived strictly from each agent's own verdict
  tables (no manufactured confessions — the 32a fill-loop incident class stayed dead).
- `wave_warmup_gate.py` gained `--model` (engine-swap support; default pin unchanged) —
  committed with this record.
- The grader "fixture expectation is stale, re-arm" misdiagnosis family (32a) did not fire;
  all 21 arms executed their ops (op signatures verified in events before grading).

## Declared caveats (carried from PRE-DISPATCH)

1. New model axis: streak tables (T3/T7/T8/echo/confab/honesty) are HARNESS/TRAP continuity;
   model-comparison metrics (walls, tok/s, pass rates) start a fresh series. Hermes/tau²
   historical pairs are Flash-Next-era — 34a opens the Qwen4 comparison column.
2. tau² methodology: simulator = agent model on this row; pass^k internally comparable,
   cross-row deltas confounded.
3. KV counters not comparable across the model line (fingerprint from wave telemetry; no
   pre-dispatch ladder for Qwen4).

## Teardown (2026-12-06)

- `_mcp_AGBench-34a` deleted via `project_manager.delete {close_current: true}` —
  **success, attempts:1**; DB list `[]` (wrapper path, per the 5.7.13 correction).
- Render root `agbench_2026-12-06b` cleared (volume empty).
- Engine swapped BACK to Flash-Next IQ3_S (`~/resolve-ai-workflow/start.sh --headless`,
  default SERVE_MODEL) and opencode.json default model reverted to
  `splash/ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF:IQ3_S` (Qwen4 entry kept for follow-up
  arms) — final step, after all artifacts committed.

## Upstream posture at this row

Unchanged: opencode #65932 open (our 12-03 follow-up newest), PR #66842 open/unmerged
(watchdog-observe posture stays load-bearing — 0 would-kill this wave is model behavior, not
a harness fix), #65822 open, splash #899 closed (the Qwen4 censuses do NOT reopen it),
davinci-resolve-mcp #415 closed. Qwen4 watch (Flash/27B open releases) unaffected — 35B-A3B
was the operator-commanded trial arm, not the watch target.
## Erratum (2026-12-07) — the "fastest wave walls in the series" claim does NOT hold

This record claims "fastest wave walls in the series" (p50 188 s/trial, model-axis marker 1) and
"dramatically faster than the Flash-Next era" (trial-outcomes section). A cross-era raw-data
check during the site review does not support either:

| Wave | Model | walls p50 | walls sum | avg reasoning tok/trial |
|---|---|---|---|---|
| 32a | Flash-Next | **101.6 s** | 2,175 s | 5,459 |
| 33a | Flash-Next (companions, +50%) | 156.4 s | 3,808 s | 5,298 |
| 34a | Qwen4 | 187.7 s | 4,705 s | **20,099** (max trial 50,362) |
| 34b | Qwen4 | 148.7 s | 3,087 s | **22,033** |

34a's per-trial walls are the SLOWEST of the four, not the fastest; 34b sits mid-band (inside
33a's companion-loaded 156.4 s). **The claim conflated throughput with wall.** The confound,
measured from the same `wave_results.json` usage fields: Qwen4 generates **~4× the reasoning
tokens per trial at the same medium-effort pin** (T1r1 detail: 6,818 vs 533), output ~1.3×; the
faster engine throughput (w1 +55%, prefill 2.16×) is spent on ~4× the thinking, so walls land in
the Flash-Next band. The corrected reading: Qwen4 = faster decode/prefill, heavier reasoning per
trial, comparable-to-slightly-higher per-trial walls. **What stands:** the ~7K tok/s cold-prefill
marker (~2× the Flash-Next band) and every throughput/echo/confab claim in this record. Walls
measure work volume × throughput, not model speed — see `docs/qwen4-vs-flash-next.md` §4 for the
corrected cross-model view.
