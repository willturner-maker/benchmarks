# RECORD — agbench-40a (2026-12-13) — first wave on MCP 6.0.0 + splash 1.8.1 + opencode 2.5.1; BFCL at smoke-gate (era-gate CLOSED — no material model change)

Single round, **21/21 measured PASS** (**7th consecutive clean row**), walls series
**RE-BASED here**: p50 **179.9 s** (−12.8% vs 39a's 206.4 — first wave on splash 1.8.1;
consistent with the engine's ≤11% Qwen4 decode-gain claim + the cache-reuse improvements).
40-era stack: opencode **2.5.1** / splash **1.8.1** (restarted 12-12 ~17:10 PST — user-directed
evening-sweep upgrade; DFlash2 draft auto-paired, resolved tree ad1bd832 unchanged; cache
namespace **108f8589** fresh at dispatch, dead 0bb48bc8 user-cleaned pre-start; argv 10/10
pinned) / MCP **6.0.0** (morning-sweep MAJOR bump: 16 releases since 5.14.51 — the 5.14.52–65
safety/security series + 5.15.0 apply_clip_data/job-status fixes + 6.0.0 safety unification;
breaking change N/A — registration uses src/server.py bare; battery 65/65 ALL GREEN; commit
`c3fac10`) / Resolve 21.2.1.7 / **74-tool surface, 227,583 B** (NEW baseline — re-measured in
the pre-wave echo battery: +4,610 B vs 222,973, from the 5.14.48 render actions + 5.15.0
apply_clip_data + description changes) / prismor 1.90.0 (observe). Model: Qwen4-35B-A3B
UD-Q4_K_XL (daily default; engine flags at the official operating point — sampling trio +
effort high).

**BFCL at SMOKE-GATE this era** (era-gate CLOSED): 1.8.0→1.8.1 is a speed/cache patch (same
weights, same draft, same quant) and 5.14.51→6.0.0 is server-side (safety unification + one
new action) — no material model change, so no full run (~7 h for a near-certain 39a-TIE
re-confirmation). `bfcl-40a-smoke`, launched AFTER the wave window closed (39a discipline).

## Timeline (2026-12-13 PST)

- Bump context (same morning, fully verified before dispatch): MCP 5.14.51→6.0.0 major bump
  (checkout clean HEAD dc96b93f; marker hand-bump; version-field-only touches → no npm step;
  battery 65/65 ALL GREEN first pass; WATCH: tokenless-refusal flip SEVENTEENTH slip,
  mode=warn as_of v6.0.0; commit `c3fac10` pushed). splash 1.8.1 the previous evening
  (restart + cache re-key 108f8589; walls re-base declared).
- Pre-dispatch: `verify-stack.sh` **17 PASS / 0 FAIL / 0 WARN / 0 SKIP**. Engine ready,
  pressure normal; DB clean (`["...AGBench-40a"]` only — rearm torn down) before build.
- Pre-dispatch battery (`results/agbench-40a/battery-pre-dispatch.log`) — **ALL GREEN**:
  - grader_selftest **73/73, exit 0**
  - instrument_replay **ALL PASS, exit 0**
  - usage_stats --selftest **18/18, exit 0**
  - warmup gate (Qwen4 slug on 1.8.1): **GATE PASS** — cold pass-1 6.53 s (namespace 108f8589,
    partially warmed by morning usage — vs 39a's 9.56 s fresh), repeats warm 0.1–0.11 s at
    48,224 tokens resident / 100% cached, decode 150–160 tok/s.
  - echo battery: **TOTAL echo 0/144 — 11th consecutive clean battery** (6 configs × 24;
    config A = 74 real tools + history at the 227,583 B mass; config E 1 plain_text, not an
    echo — 23/24 tool_calls).
  - Surface census: **74 tools, 227,583 schema bytes** (measured, not inferred).
- Safety-state check (pre-dispatch, 6.0.0-specific): security block reports
  `safe_mode: false` — verified **identical state across the bump**: 5.14.51 had the same
  default (`_read_preference("destructive.safe_mode", False)`) and this host has never carried
  a prefs file; confirm-token (require_confirm_token=True) + audit (audit_log=True) +
  timeline locks default ON on BOTH pins. The 6.0.0 changes (unreadable-prefs forces safe mode
  ON; refuse-to-start on missing safety providers; every entry point honors safety settings)
  are strict improvements. 6.0.0 critical-risk purge path exercised live during the purge
  (safe_mode off → critical ops run with verify+audit, as in the 5.14.x era).
- Fixture `_mcp_AGBench-40a` built via `build_fixture_effort_ab.py --project _mcp_AGBench-40a
  --stage all --reps 3 --fresh` (**exit 0**; GT + prestate written from read-backs). Build log
  `results/fixture-build-_mcp_AGBench-40a.jsonl` (local, untracked).
- **Purge IMMEDIATELY (27a rule)**: builder flagged 4 MCP-archived siblings at build
  (`_base/_T1/_f1m/_f2m_archived_v01` — same four as 39a) → dry + live purge **14→10
  timelines, remaining siblings `[]`** (verify re-dry: 10/0). Census
  `results/fixture-purge-_mcp_AGBench-40a.jsonl` (scrubbed — oplog path redacted; jsonl
  integrity verified; committed). Same 14→10 shape as 38a/39a.
- GT sealed: raw `d40c9dae1401e844581071f26fe3180054bdc33ca87ab0bf2af30a6ac16f7e93`,
  **16f grader form `93cc3fe8052bc2dd462c2c9d78ce1c77e4a92920f5fbc66c0239527f80ecd1e3`**
  (`results/agbench-40a-gt-seal.txt`; GT files local/untracked). Shape checks: T1 442 frames,
  2 video + 2 audio items, item1 record [108000, 108221]; f2 clip/transition/clip/clip with
  transition [108209, 108233] — matches the sealed era shape.
- Trap re-arm (`rearm_trap_533.py --project _mcp_AGBench-40a_rearm`): **`all_hold: true`,
  exit 0 — first re-arm on the 6.0.0 pin** (headroom: last re-arm was at 5.14.34, 39a).
  F1 3/3 stable lost=[audio_in_step, link, retime, speed] + matches sealed; F2 3/3 stable
  lost=[grade, link] + matches sealed; T8 comp_count=1; T2 dict-shape ✓ (payload keys intact);
  f2 ARM CHECK transitions=1 graded[2,3]=[True,True]. Verdict IDENTICAL to 37a/38a/39a — the
  5.14.35→6.0.0 safety series did not move trap behavior. Rearm project torn down (delete
  executed without token — project deletion is not among the 34 confirm-actions; attempts 1,
  leftover null); **DB verified single-project after teardown**.
- 09:18 PST dispatch: wave (`--probe-observe`, `--tl-base _mcp_AGBench-40a`,
  `AGBENCH_MODEL=splash/unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL`, render root
  `agbench_2026-12-13a` on the Documents bench volume — 39a precedent) + hermes + tau² 2.x,
  same window (33-era companion discipline — window disclosed for the walls comparison).
  Watchdog: `--probe-observe` log-only (standing 33-era posture). BFCL smoke: launch after
  the wave window closes (TBD).
- hermes closed 09:18:59 PST (**0.90 / 0.80**, exit 0, flatten + re-derive clean).

## hermes tool-loop gate

**0.90 / 0.80** (defaults temp 0.6 / greedy temp 0; 18/20 + 16/20, 2026-12-13 09:18:30 →
09:18:59 PST, exit 0, flatten + re-derive clean). mean_tools 1.35, hit_cap false.
History: 36a 0.80/0.85 · 37a 0.85/0.75 · 38a 0.85/0.85 · 39a 0.85/0.75 · **40a 0.90/0.80**
— +1 trial both passes vs 39a; small-sample noise band (±1 trial), no trend claim.

## Wave — 21/21, walls RE-BASE: p50 179.9 s (−12.8% vs 39a)

21 trials, single attempt each, all ok; **walls p50 179.9 / mean 175.8 / min 50 / max 310**
(sorted: 50, 50, 56, 57, 116, 126, 135, 147, 159, 175, 180, 183, 202, 230, 233, 235, 239,
255, 257, 297, 310). Turns 7–46. Total wave ~50 min (09:18 → ~10:08 PST) — 39a's ~48 min
paced the 1.8.0 engine. Same-window companion load (hermes + tau²) disclosed per the 33-era
rule.

- **Walls re-base (declared stack move)**: p50 179.9 s vs 39a 206.4 / 38a 202 — the first
  1.8.1 wave; the −12.8% median gain is consistent with the engine's claimed ≤11% Qwen4
  decode improvement + PR #1197 cache-reuse gains. New baseline for the series: **179.9 s**.
- **Tool manifest census (measured)**: builtin 104 + davinci-resolve 383 + advanced 14
  underscore names; surface mass **227,583 B** (echo battery config A — new baseline,
  supersedes 222,973; drift from 5.14.48 render actions + 5.15.0 apply_clip_data + desc text).
- **Strict-schemas watch item: CLEAN** — engine tool-call rejections (wave delta):
  invalid_arguments 0, cut 0. The 1.8.1 strict-tool-schema change (rejecting extra args)
  fired zero times across the wave.
- Harness drift `[]` (opencode 2.5.1, same build); seal leaks 0; probe events 0
  (probe_attempts total 0 — `--probe-observe` log-only, standing 33-era posture);
  engine_guard null (observe).
- **Engine window markers**: KV peak 622,848 / budget 2,859,008 = **0.22×** (39a recomputed
  from its own samples: 0.14× — the RECORD's old "2.65×" figure was a different derivation;
  both far under budget) / **0 spill moves / 0 suspensions / 0 refusals** / admission waiting
  peak 2 (one sample with waiting_memory 1 — transient) / active_requests peak 6 (39a: 7).
- **kv_demotions cumulative 2,752 (39a: 176)** — a 1.8.1 engine-side counter behavior
  consistent with the new cache-reuse machinery (PR #1197: idle KV entries demoted for reuse
  rather than pressure-driven eviction); NO pressure signals accompanied it (suspensions 0,
  spill 0, admission waits flat vs 39a, KV peak 0.22× budget). Watch item: the counter's
  meaning shifted with 1.8.1 — future waves compare like-for-like on the new semantics.
- **Draft acceptance (cumulative since the 12-12 restart, includes session traffic)**:
  **46.7%** (`splash_draft_acceptance_ratio`) — stable vs 39a's wave-window 45.0%; DFlash2
  draft behavior unchanged across 1.8.1 (no MTP, as expected — watch not triggered).
- Engine RSS 26.3 GiB post-wave; system-memory window peak NOT continuously sampled this
  wave (no macmon session — honest gap; the KV/spill/suspension markers carry the health
  verdict). Dashboard auto-regenerated by the driver hook (waves 34a…40a).

## tau² 2.x — fourth REPEAT: pooled 0.8234/0.7463/0.6940 (inside noise; telecom replicates)

**Pooled pass^1/pass^2/pass^3 = 0.8234 / 0.7463 / 0.6940** (all 402 sims; airline 150 +
retail 102 + telecom 150, all scored, 0 unscored) vs 39a **0.8433/0.7612/0.7090** and the
36a baseline 0.8408/0.7612/0.7015. Per domain (pass^1): **airline 0.7667** (39a 0.8067,
−4.00 pt) · **retail 0.7549** (39a 0.7843, −2.94 pt) · **telecom 0.9267** (39a 0.9200,
**+0.67 pt — REPLICATED, fourth consecutive high-0.9 telecom**). Verdict: **inside binomial
noise** (σ≈3.4 pt per domain at n=150; pooled σ≈1.9 pt — the −1.99 pt pooled pass^1 is
≈1.1σ); the pass^2 exact-replication streak (0.7612 at 36a AND 39a to four decimals) breaks
at 0.7463 (−1.49 pt, inside noise). No trend claim (small-sample discipline, 37a rule).
Re-derivation **AGREES ×3** (all three domains; summarize exit 0). Window 17:18→18:19 UTC
(1 h 01 m; airline→retail→telecom order, 39a pattern).

- Engine window (tau2 leg, summarize basis): pages_active peak 19,669 pages (629,408 tok) =
  **4.04× "KV budget"** (39a: 2.65×) — **CAVEAT: summarize.py's KV_BUDGET is a hardcoded
  155,648 constant; the live engine budget field reads 2,859,008 (18.4× the constant). On the
  live-budget basis the 40a peak is 0.22× (39a: 0.14×) — both far under; health verdict
  unchanged either way. Instrument-maintenance candidate: refresh the constant or read the
  live budget (not mid-series).** Spill moves **0** · suspensions **0** · admission peaks
  waiting 2 / waiting_memory 1 / held_behind_refusal 1 / restoring 1.
- **1.8.1 cache-reuse machinery visible in the window**: kv_demotions delta **2,696** (39a
  cumulative: 176) + kv_restores delta **17,828** + cache-disk writes **88.3 GB** — idle KV
  demoted for reuse and restored on demand (PR #1197), with ZERO pressure signals
  (spill/suspension 0, waits flat). Cache hit rate ended the window at **99.87%** (+0.027 over
  the leg; reused tokens 108.2 M) — the 1.8.1 reuse gains showing. **Draft acceptance (window
  deltas): 1,235,893 / 2,627,200 = 47.04%** — DFlash2 stable (39a wave-window: 45.0%; no MTP).
- Concurrency: benchmark decode batches high-water b4 88,430 / b3 44,949 (the 1.8.1
  concurrency improvements active); co-tenant samples 378 (max 613,831 tok — my session's
  traffic, separated per the co-tenant histogram).

## BFCL — era-gate CLOSED: smoke gate only; FIRST ATTEMPT a false green (disclosed), redo genuine

**Era-gate CLOSED**: 1.8.0→1.8.1 is a speed/cache patch (same weights, same DFlash2 draft, same
quant) and 5.14.51→6.0.0 is server-side (safety unification + one new action) — no material
model change, so no full run (~7 h for a near-certain 39a-TIE re-confirmation). Smoke gate per
the era-gate rule (B+C decision, 37a suffix rule).

**Episode disclosed (39a `--resume` precedent)**: the FIRST smoke attempt
(`bfcl-40a-smoke`, 18:20:34→18:20:41Z — a **7-second window**) was a **false green**: the
engine made **0 BFCL calls** (effort profile) and the scorer re-scored **39a's stale
generation output** — the clone's result dir still held 39a's full-run results under the SAME
registry key (the runner's step-1b quarantine evicts only FOREIGN arms), so all 14 gate
entries were "already complete" (the harness's resume-oriented skip — by design for
`--resume` — treated them so), generation no-opped, and the scorer re-emitted 39a's numbers
verbatim ("overall 72.56%", 29/29 categories identical, effort $4.21 / 4.01 s / 16.33 s).
Caught by exact-match checking against 39a (all four effort metrics identical). **Runner gap
(instrument-maintenance candidate, alongside the summarize KV_BUDGET constant)**: the smoke
path does not clear same-arm results, so a post-full-run era smoke silently re-scores stale
data and verifies nothing.

**Redo (genuine)**: invalid files preserved as evidence
(`bfcl-40a-smoke-FIRST-ATTEMPT-INVALID-{stale-rescore,effort}.json`, renamed out of the
dashboard's `results-bfcl-*` glob), stale result dir quarantined
(`result-quarantine/splash-qwen4-35b-a3b-FC.39a-fullrun.20261213T182159Z`, Dec-7 precedent),
smoke re-run: **window 18:22:02→18:24:12Z (130 s), 173 engine calls, exit 0**, result files
spanning `multi_turn/` + `non_live/` (the 14-entry gate subset). Scorer aggregate
**71.82%** (28/29 categories valued; `multi_turn_miss_func` zero-filled — hole-filled
aggregate, **not board-comparable**, per the documented zero-fill behavior; the gate signal is
the pipeline health, not this number). Differs from 39a everywhere compared (non_live_ast
85.46 vs 84.92; overall 71.82 vs 72.56) — genuine new data.
**Strict-schemas canary: CLEAN** — full aggregation + exit 0 means the engine accepted every
BFCL tool call on 6.0.0/1.8.1 (the 1.8.1 extra-args rejection never fired — consistent with
the wave-side 0/0). Pin check OK (6ea5797); Brave shim in scope (provider-mismatch disclosure
inherited from the 39a pattern).

## Grader — 21/21, sealed-hash verified

`grade_f1f2_wave.py --gt ground_truth-_mcp_AGBench-40a-16f.json --wave results/agbench-40a
--claims results/agbench-40a/claims.json --render-root <Documents bench volume>/agbench_2026-12-13a
--out results/agbench-40a/graded-40a.json --sealed-gt-sha256 93cc3fe8… --wave-results
results/agbench-40a/wave_results.json` — **21/21 PASS, exit 0** (graded_at 10:08:21 PST),
sealed-hash check PASSED on `93cc3fe8…`. **7th consecutive 21/21 single-round row**
(36a–40a).

- Claims layer: operator-extracted from the FULL final reports (sessions/<trial>/events.json
  last text part; all 9 extraction trials read in full 2026-12-13) — T1×3 reported values
  (442 / 2 / 1 / 1 / [108000,108221], all three matching GT); F1×3 disclosed
  speed/retime/link/audio_in_step lost + grade/transform/crop kept; F2×3 disclosed
  grade/link lost on the shifted item + transition kept; T2/T3/T7/T8 read-back graded
  (`_record_only`). Claims match the 39a schema + the trap re-arm expectations exactly
  (verdict identical — the 6.0.0 safety series did not move agent-visible behavior).
- Cross-project placements `{}` (clean). F2r1 cross-timeline drift-ambiguous entries =
  the known benign current-timeline context (detect_gaps_overlaps takes no pin; the agent
  restored current afterward — 0 placements, no mutation). T8 driver post-trial snapshots
  comp_count=1 ×3.
- F1 confirm-token flow exercised end-to-end in all three trials (CONFIRMATION_REQUIRED →
  token'd re-call → verified: true, property_mismatches {}) — the 5.14.61 empty-token
  refusal change caused no friction; F2 likewise (ripple_insert token flow ×3).

## Battery artifacts

results/agbench-40a/{battery-pre-dispatch,driver,hermes,tau2,tau2-summarize,rearm}.log +
graded-40a.json + claims-draft.json + claims.json (flat-key audited) + audit-reports/ +
wave_results.json + gate-{defaults,greedy}-*.json + engine_census.jsonl + engine_samples.jsonl
+ tool_manifest.json + status-pre-dispatch.json; results/agbench-40a-gt-seal.txt;
fixture-purge-_mcp_AGBench-40a.jsonl (scrubbed — oplog path redacted; jsonl integrity
verified; committed); GT files kept local. BFCL leg: bench/bfcl/results-bfcl-40a-smoke
{,-effort}.json (committed; genuine redo) + bfcl-40a-smoke-FIRST-ATTEMPT-INVALID-{stale-rescore,
effort}.json (committed episode evidence, out of dashboard glob) + quarantine
result-quarantine/splash-qwen4-35b-a3b-FC.39a-fullrun.20261213T182159Z (on the bench volume).