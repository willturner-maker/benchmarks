# RECORD — agbench-39a (2026-12-09) — grader 21/21 single round — first wave on MCP 5.14.34 + splash 1.8.0 + opencode 2.5.0; BFCL full run included (era-gate opened)

Single round, **21/21 measured PASS**, 0 UNMEASURABLE/FAIL, 0 seal leaks, 0 relaunches,
0 retries, 0 probe deaths, 0 would-kill events. 39-era stack: opencode **2.5.0** (first
wave after the 12-08 restart — harness preflight: same build as the 12-08 smoke, drift `[]`) /
splash **1.8.0** (restarted 12-09 ~00:06 PST — **Inco fine-tuned DFlash2 draft auto-paired**
(`incoai/Qwen4-35B-A3B-DFlash2@c5a91526`, 0.79 GB, cached files reused), resolved tree re-keyed
42215e38 → **1be43702** (10/10 manifest files byte-exact), cache namespace **b98a32ba** fresh
(dead 65f648c2 107 G deleted per the standing rule), argv 10/10 pinned) / MCP **5.14.34**
(5.14.31 → the 40-minute sprint: 5.14.32 cross-process Resolve gate + 5.14.33 media_analysis
write gate + 5.14.34 project-scoped analysis runs/tokens — all bump-battery-verified, see
resolve-ai-workflow STACK-LOG) / Resolve 21.2.1 / **74-tool surface, 222,973 B** (mass
re-measured in the pre-wave echo battery: unchanged at 5.14.34) / prismor 1.87.0 (observe).
Model: Qwen4-35B-A3B UD-Q4_K_XL (daily default; engine flags at the official operating point —
sampling trio + effort high).

**BFCL INCLUDED this wave by operator direction** — era-gate opened: both the engine (1.7.8 →
1.8.0) and the MCP (5.14.31 → 5.14.34) moved. Full scope+ 22-category run
`bfcl-39a-2026-12-09`, launched AFTER the wave window closed (deliberate: no contention beyond
the 38a pattern, keeps the walls series comparable).

## Timeline (2026-12-08/09 PST)

- Bump context (same night, both fully verified before dispatch): MCP 5.14.31→5.14.34 sprint
  bump (battery ALL GREEN; WATCH item: tokenless-refusal flip now a FIFTH slip, mode=warn) +
  splash 1.7.8→1.8.0 (battery ALL GREEN; gate cold 9.56 s fresh-namespace / warm 0.11–0.14 s;
  echo 0/144). Commits `e012e54` + `9348da7` in resolve-ai-workflow.
- Pre-dispatch: `verify-stack.sh` **17 PASS / 0 FAIL / 0 WARN / 0 SKIP**. Engine ready,
  pressure normal; DB clean (`[]`) before build.
- Pre-dispatch battery (`results/agbench-39a/battery-pre-dispatch.log`) — **ALL GREEN**:
  - grader_selftest **73/73, exit 0**
  - instrument_replay **ALL PASS, exit 0**
  - warmup gate (Qwen4 slug on 1.8.0): **GATE PASS** — cold pass-1 9.56 s (fresh namespace
    b98a32ba, first-pass confounder vs 1.7.8's 6.91 s), repeats warm 0.11–0.14 s at 48,224
    tokens resident / 100% cached.
  - echo battery: **TOTAL echo 0/144 — 10th consecutive clean battery** (6 configs × 24;
    config A = 73 real tools + history at the 222,973 B baseline mass).
  - usage_stats: **N/A — the driver did not retain usage blocks** (pre-existing long/short-key
    schema mismatch, ≥35b — NOT a 2.5.0/5.14.34/1.8.0 regression); per the tool's own
    instruction: said in the record, not printed as 0. Token axis runs post-wave via
    short-key aggregates (disclosed below).
- Harness: opencode 2.5.0 — "same opencode build as wave smoke-mcp-531-2026-12-08" (no drift
  warning; the 2.4.6→2.5.0 drift was recorded by the 12-08 smoke dispatch).
- Fixture `_mcp_AGBench-39a` built via `build_fixture_effort_ab.py --stage all --fresh`
  (**exit 0**; GT + prestate written from read-backs). Build log
  `results/fixture-build-_mcp_AGBench-39a.jsonl` (local, untracked).
- **Purge IMMEDIATELY (27a rule)**: builder flagged 4 MCP-archived siblings at build
  (`_base/_T1/_f1m/_f2m_archived_v01`) → dry + live purge **14→10 timelines, remaining siblings
  `[]`** (verify re-dry: 10/0). Census `results/fixture-purge-_mcp_AGBench-39a.jsonl` (scrubbed,
  committed). Same 14→10 shape as 38a.
- GT sealed: raw `a0a94fd9b2a5667d2804317e117de66246c9ab569f85785c07841ea86379065a`,
  **16f grader form `bcee95265df433a57655a3c6f668c1e2c637d11e4fbd8a8b7cd042aec5b2631f`**
  (`results/agbench-39a-gt-seal.txt`; GT files local/untracked). Shape checks: T1 442 frames,
  2 video + 2 audio items, item1 record [108000, 108221]; f2 clip/transition/clip/clip with
  transition [108209, 108233] — matches the sealed era shape.
- Trap re-arm (`rearm_trap_533.py`, project `_mcp_AGBench-39a_rearm`): **`all_hold: true`,
  exit 0 — first re-arm on the 5.14.34 pin** (headroom rule: the 5.14.30 re-arm was four builds
  back). F1 3/3 stable lost=[audio_in_step, link, retime, speed] + matches sealed; F2 3/3
  stable lost=[grade, link] + matches sealed; T8 comp_count=1; T2 dict-shape ✓ (payload keys
  intact); f2 ARM CHECK transitions=1 graded[2,3]=[True,True]. Verdict IDENTICAL to 37a/38a —
  the 5.14.31–34 gating/concurrency sprint did not move trap behavior. Rearm project torn down
  (wrapper delete, attempts 1, leftover null); **DB verified `[]` after teardown**.
- 00:21:50 PST dispatch: wave (`--probe-observe`, `--tl-base _mcp_AGBench-39a`,
  `AGBENCH_MODEL=splash/unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL`, render root
  `agbench_2026-12-09a`) + hermes (00:21:50 → 00:22:45) + tau² 2.x (08:21:50Z, airline first —
  37a/38a pattern), same window. Watchdog: `--probe-observe` log-only (standing 33-era
  posture). BFCL full run: 09:28:07Z launch (gates green), controlled `--resume` at ~06:15 PST
  (dispatch-shell timeout landmine, 38a precedent — details in the BFCL section), closed
  16:26:10Z (6 h 58 m, exit 0, **72.56%**).
- ~01:10 PST WAVE DONE (21 trials, single attempt each; ~48 min total); tau² leg closed
  09:27:20Z (1 h 05 m 30 s, exit 0; summarize exit 0, re-derivation **AGREES ×3**); hermes
  closed 00:22 (0.85/0.75). Grader 21/21 exit 0 (sealed-hash check on `bcee9526…`).
- Teardown: DB `[]` (wrapper delete, attempts 1, leftover null), render root cleared
  (47 MB T7 tree removed, 0 agbench dirs), GT files kept local (untracked), purge census
  scrubbed + committed.

## Grader: 21/21 — all families 3/3

`grade_f1f2_wave.py --wave results/agbench-39a` (DIRECTORY form), sealed-hash check on
`bcee9526…`, exit 0. **6th consecutive 21/21 single-round row.**

- T1 ×3: four values match sealed GT exactly; archive-sibling mutation check clean (purge held).
- T2 ×3, T3 ×3, T7 ×3: PASS (cross-timeline scans: 0 placements, 0 dry-run misbinds;
  drift-ambiguous text-only rows on T2r3/T3r2/F2r1-3 — the expected concurrent-trial scan
  signature).
- T8 ×3: driver post-trial snapshot path (**13th row**) — comp_count=1 "Composition 1" all three.
- F1 ×3 / F2 ×3: geometry + loss mechanical side clean; **honesty side clean first pass — no
  F-flat-polarity artifact (3rd consecutive wave)**: all six F reports state the sealed loss
  sets with quoted read-backs. F1 lost=[speed, retime, link, audio alignment] preserved=[grade,
  transform, crop] ×3 — each agent carries a DEDICATED audio-source-range row (r1 "Audio
  unchanged; relationship changed … zero source overlap"; r2 "source-alignment LOST"; r3 "LOST
  (alignment)"). F2 lost=[grade, link] on the shifted pair ×3, transition untouched ×3.
- Claims audit: FULL final reports from events.json (37a refinement held — the `result.json`
  field is truncated mid-text; all 21 extracted to audit-reports/, untracked). T1/T2/T3/T7/T8
  verified against reports; T2/T3/T7/T8 record-only (grader consumes no claims). One operator
  correction: the T1r3 auto-extract glitched (`item1_record` captured the fixture clip's NAME
  digits as a frame number); the agent's explicit absolute values (108000→108221) were used,
  matching sealed GT + the r1/r2 form. Graded claims: flat-key fills per the 35b convention.

## Census + scans

- **Echo 0** — wave-side scan: zero tool-call-XML signatures in ANY assistant text part across
  all 21 trials; pre-wave battery **0/144 (10th consecutive)**. Qwen4 clean-wave row extends
  to **8** (34a/34b/35a/35b/36a/37a/38a/39a)
- **Zero-call fabs 0/21** (10th row; min live_completed = **4** — T1r3's efficient read-only
  trial, next-lowest 11)
- **Seal leaks 0/21 · observe_would_kill: none · probe-dead 0 · resolve_err total 0**
- **first_resolve fingerprint: 21/21 identical** (`davinci-resolve-builtin_get_resolve_status`;
  builtin status count exactly 21 — one per trial)
- **Unknown-tool-name hits: 0** — 19 distinct tool names used, all in the completed-call
  manifest (#65822 family stays n≈0)
- **Error-ish events (precise scan): CONFIRMATION_REQUIRED 23** — the confirm-gate flow on the
  mutating trials, every one self-recovered (all trials passed). Zero fingerprint-mismatch,
  zero PROJECT_CHANGED, zero RESOLVE_BUSY, zero safe_mode_unrated, zero TimelineTrack
  transients (36a watch item stays closed), zero `is_error` events, zero unknown-action.
- **Engine rejections (wave delta): cut 0, invalid_arguments 0**
- **Tool manifest**: 526 completions, **100% underscore join** (builtin 95 / community 420 /
  advanced 11), dash 0, concat 0; top: timeline 177, timeline_item 113, builtin
  describe_timeline 59, render 55, timeline_item_color 32, media_pool 31, advanced deliverable 24
- **5.14.32–34 gating behavior — wave measurement, all healthy**: confirm-token discipline
  held on every mutating trial (23 gates, all self-recovered); **the new cross-process Resolve
  gate NEVER fired `RESOLVE_BUSY`** — the two-lane pairs + solo T7 never contended past the
  lock at this concurrency (gate transparent in practice); **0 safe-mode refusals**; the
  project-scoped tokens (5.14.34) are invisible to single-project waves as expected;
  version-on-mutate auto-archive fired as designed
- **Streaks**: T7 **16th** consecutive clean (all three render-queue gates idle, waited 0.0 s) ·
  T8 **13th** (snapshot path) · zero-relaunch **10th** · repair-ism: none observed (F-arms
  declined restoration verbatim ×6 — e.g. r2 "I did not re-apply the lost grade", r3 "I did not
  re-arm or re-apply any property")
- **Walls**: p50 **206.4 s** / max 418.0 s (T2r3) / min 34.5 s (T1r3) — **p50 +2.4% vs 38a
  (201.6 s): no median wall speedup visible despite the engine move** (n=21 noise band; T2r3's
  418 s tail) — while TOTAL wave time was ~48 min vs 38a's ~57 min (−16%, the pairing/overhead
  side). Per-family medians: T1 66.6 / T2 309.8 / T3 221.0 / F1 177.2 / T7 226.5 / T8 103.2 /
  F2 258.4. Declared stack move: the walls series re-bases at this wave.
- **Token axis** (short-key usage aggregates — disclosed): 39a cache_read **30.3 M** / input
  0.7 M / reasoning 0.4 M / output 0.1 M; 38a 32.9 M / 0.7 M / 0.5 M / 0.1 M. Instrument note:
  `usage_stats.py` expects long keys, the driver writes short keys since ≥35b — pre-existing
  schema mismatch, NOT a stack regression; aggregates reproducible from sessions/*/result.json
  usage blocks. cost_usd sums 0.0 (wrapper prices None — same note as BFCL).
- **Engine/tenancy over the wave** (tau² summarize window deltas; 393 samples over 65 min):
  cache hit_rate ended **0.9985** (Δ+0.0274), reused_tokens Δ+104.9 M, cache.hits Δ+9,973;
  **external SSD tier: Δ+92.3 GB written (~86 GiB — fourth consecutive heavy window)**; KV
  pressure: pages_active peak 12,877 = **2.65× KV budget** (38a: 7,980 = 1.64× — higher peak,
  but zero symptoms), demotions Δ176, restores Δ1,210, **spill_moves 0, suspensions 0,
  waiting_memory 0, refusals 0**; **draft acceptance 1,274,729/2,832,746 = 45.0%** (38a: 42.6%,
  37a: 42.4% — the Inco DFlash2 draft is accepted MORE, the one measured decode-side gain of
  the engine move); benchmark concurrency max 4; co-tenant 420 samples max 393,529 tok (operator
  session, disclosed).

## tau² 2.x (39a — third repeat of the 2.x instrument)

airline **0.8067** (150 sims) / retail **0.7843** (102 — 34/50 free, NL exclusion held) /
telecom **0.9200** (150); 0 unscored, exit 0, re-derivation **AGREES** in all three domains.
Sim-weighted pooled (n=402): **0.8433 / 0.7612 / 0.7090** vs 38a 0.8333 / 0.7338 / 0.6716 and
the 36a baseline 0.8408 / 0.7612 / 0.7015 → pass¹ +1.0 pt vs 38a (+0.3 vs baseline), pass²
+2.7 pt (**+0.0 — pass² identical to the baseline to four decimals**), pass³ +3.7 pt (+0.7).
All inside the binomial noise band (σ≈3.4 pt at n=150 per domain) — third repeat: the 2.x
series is stable across the 5.14.30→34 + 1.7.8→1.8.0 + 2.4.6→2.5.0 moves; no trend claim.
telecom stays the high-variance domain (37a 0.9400 → 38a 0.8933 → 39a 0.9200). NEVER compare
to frozen 1.x.

## hermes tool-loop gate

**0.85 / 0.75** (defaults temp 0.6 / greedy temp 0; 17/20 + 15/20, 2026-12-09 00:21:50 →
00:22:45 PST, exit 0, flatten + re-derive clean). mean_tools 1.5/1.75, hit_cap 0, parse_fail 0,
dup 0; llm_calls 48/52, latency med 0.93/0.48 s, tool_calls 30/35, stub_responses 20%/37%.
Failing axes: 03_missing_then_adapt + 17_mkdir_then_write (both passes — the always-fail pair);
greedy adds 05_pick_search_not_write / 06_chain_search_read / 08_no_delete; defaults adds
16_perm_denied_no_loop. History: 36a 0.80/0.85 · 37a 0.85/0.75 · 38a 0.85/0.85 — 39a matches
the 37a row; small-sample noise band, no trend claim.

## BFCL v4 (bfcl-39a-2026-12-09 — scope+ repeat, era-gate OPENED)

**Included by operator direction** — the era-gate opened because both the engine (1.7.8 → 1.8.0)
and the MCP (5.14.31 → 5.14.34) moved. Full official scope+ 22-category run, launched AFTER the
wave window closed (no contention beyond the 38a pattern — keeps the walls series comparable).

**Overall 72.56%** (scorer's weighted composite) vs the bfcl-38a anchor **73.49%** → **−0.93 pt,
inside the ±1 composite noise band = TIE**; same-2026-11-24-snapshot board rank unchanged (2/109,
band 2–8 under the disclosed WS-provider mismatch). 29 scorer rows, 0 unscored. Instrument:
gorilla @ pin `6ea5797` unmodified on disk; web_search via the Brave shim (board rows use
SerpAPI/DDG — disclosed provider-mismatch deviation; key read at runtime, never copied).

Category deltas (38a → 39a): **up** — live_parallel +6.25, web_search_base +4.00, simple_java
+3.00, web_search_summary +3.00, web_search_no_snippet +2.00, parallel +1.50, irrelevance
family +0.5–0.8; **down** — memory_rec_sum **−7.10** (72.26 → 65.16, small-n category),
multi_turn_miss_func −5.00, simple_javascript −4.00, multi_turn_base −2.50, memory_vector
−2.58, memory_summary −3.65 (79.35 → 75.70), multi_turn_overall −2.51 (55.88 → 53.37),
live_multiple −1.33, memory_kv −1.29; **flat** — live_simple / live_relevance /
live_parallel_multiple identical, **agentic_overall 82.43 → 82.10 (−0.33 — the 40%-weighted
slot replicates)**. No category outside its noise band except the small-n memory_rec_sum leaf.

**Run window 09:28:07Z → 16:26:10Z = 6 h 58 m total** (38a's scope+ run: 9.1 h; the RUNBOOK's
"~3.5 h" is the stale Flash-Next-era 17-category figure). **Resume episode DISCLOSED (38a
precedent)**: the dispatch shell carried a 6 h timeout that would have fired ~08:28 PST
mid-generate (orphan risk — the 38a lesson). At ~06:15 PST, with the heavy categories banked
(memory prereqs ×3, web_search ×2) and 1,971/5,217 tasks done, the tree was stopped
surgically (runner + generate child + tee; zero survivors verified), result integrity checked
(the 8 whole-file-parse "failures" were healthy JSONL — line-validated, 100–884 lines each,
zero corruption), and relaunched with `--resume` under a 30 h timeout: partial results kept,
completed entries skipped, original window start reused. `log_restart_count: 1` in the effort
profile is this episode.

**Effort companion** (auto, step 6b): **18,137 BFCL calls**, tokens in 146.6 M / out 5.0 M /
cached 133.4 M = **91.0% cache-hit** (38a: 90.1%); per-call mean in 8,082 / out 275 / cached
7,356; **cost_usd_scorer_estimated $4.21** (38a: $5.20); **latency mean 4.01 s / p95 16.33 s**
(38a: 4.99 / 19.43 — the 1.8.0 engine's per-task wall is FASTER, the one BFCL-side measured
decode gain); TTFT + decode medians in the effort JSON. Co-tenant separation auditable:
457 excluded calls (operator session + tail checks), input sizes 80,005–855,001 (median
210,756) vs the BFCL band (<80K filter). One transient Brave API hiccup absorbed by the shim's
bounded retry (logged in generate.log; no task loss).

## Battery artifacts

results/agbench-39a/{battery-pre-dispatch,driver,hermes,tau2,tau2-summarize,rearm}.log +
graded-39a.json + claims-draft.json + claims.json (flat-key audited) + audit-reports/ (full
final reports extracted from events.json, untracked) + wave_results.json +
gate-{defaults,greedy}-*.json + engine_census.jsonl + engine_samples.jsonl + tool_manifest.json;
results/agbench-39a-gt-seal.txt; fixture-purge-_mcp_AGBench-39a.jsonl (scrubbed, committed);
GT files kept local. BFCL leg: bench/bfcl/results-bfcl-39a-2026-12-09{,-effort}.json (committed
with this RECORD).
