# RECORD — agbench-38a (2026-12-08) — grader 21/21 single round — first wave on MCP 5.14.30 gating + opencode 2.4.6; confirm-token flow measured end-to-end; BFCL excluded (era-gate)

Single round, **21/21 measured PASS**, 0 UNMEASURABLE/FAIL, 0 seal leaks, 0 relaunches,
0 retries, 0 probe deaths, 0 would-kill events. 38-era stack: opencode **2.4.6** (moved since 37a — harness
drift disclosed; `--check-harness` warning at dispatch) / splash 1.7.8 (no restart since 12-07
09:48 PST; argv re-verified 10/10 pinned, external SSD tier) / MCP **5.14.30** (bumped 12-08
~16:51 PST — **first wave on the new write-gating line**: write-ratchet backlog empty, safe mode
fails closed on unrated actions, ~190 dispatched actions rated) / Resolve 21.2.1 / **74-tool
surface, 222,973 B** (mass RE-MEASURED this dispatch: +205 B vs the 222,768 B bump-era baseline
— description-text drift only, count unchanged; echo 0/144) / prismor 1.87.0
(observe). Model: Qwen4-35B-A3B UD-Q4_K_XL (daily default; engine flags at the official operating
point — sampling trio + effort high; no restart in-window).

**BFCL excluded by operator decision** — era-gate consistent: nothing BFCL-relevant moved
(splash 1.7.8 + model unchanged; BFCL harness is standalone, not through opencode MCP or Resolve
gating). The bfcl-38a-2026-12-08 scope+ run (73.49%, first board-scope composite) anchors the
current era independently; label collision disclosed (bfcl-38a ≠ this wave's BFCL leg — this wave
has none).

## Timeline (2026-12-08 PST)

- Pre-dispatch: `verify-stack.sh` **17 PASS / 0 FAIL / 0 WARN / 0 SKIP** (splash argv 10/10,
  opencode 2.4.6, MCP 5.14.30 + managed marker, Resolve 21.2.1 up, prismor 1.87.0 HEALTHY,
  blender + vision-venv legs current). Engine health OK; DB clean (`[]`) before build.
- Pre-dispatch battery (`results/agbench-38a/battery-pre-dispatch.log`, 04:50–04:53Z) —
  **ALL GREEN**:
  - grader_selftest **73/73, exit 0**
  - instrument_replay **ALL PASS, exit 0**
  - usage_stats (37a dir): **N/A — the 37a driver did not retain usage blocks** (all 21 trials
    "usage block incomplete"); per the tool's own instruction: said in the record, not printed
    as 0. Token axis for 37a stays unreported; 38a's cost axis runs post-wave against this
    wave's dir.
  - warmup gate (Qwen4 slug): **GATE PASS** — cold pass-1 10.12 s (refill marker: the 37a
    wave-prefix cache evicted/demoted overnight; NO restart, NO re-key — resolved tree sha
    unmoved), repeats warm at 48,224 tokens resident / 137–167 tok/s, 100% cached.
  - echo battery: **TOTAL echo 0/144 — 8th consecutive clean row** (6 configs × 24 requests).
    Config A (73 real tools + history, full mass): 24/24 tool_calls, 0 echo. One footnote:
    config G (fresh, no history) produced 1 plain_text response instead of a tool call — not
    an echo event (echo_text 0 everywhere), single occurrence, no wave signature.
  - **Surface mass RE-MEASURED: 74 tools, 222,973 schema bytes** — first pre-dispatch
    measurement since the 5.14.24→30 range. Delta vs the 222,768 B bump-era baseline:
    **+205 B (+0.09%)** — description-text drift only (ratings/gating/confirm-token notes
    added across the range), tool count unchanged, echo behavior unchanged. The 222,768 B
    baseline is superseded by this measurement.
- `--check-harness`: opencode 2.4.5 → **2.4.6** drift warning (expected; the measured change).
- Fixture `_mcp_AGBench-38a` built via `build_fixture_effort_ab.py --stage all --fresh`
  (**exit 0**; f2 ARM CHECK transitions=1 graded[2,3]=[True,True]; 6 duplicates _f1s1..3/_f2r1..3;
  speed states verified per arm; GT + prestate written from read-backs). Build log
  `results/fixture-build-_mcp_AGBench-38a.jsonl` (local, untracked).
- **Purge IMMEDIATELY (27a rule)**: builder flagged 4 MCP-archived siblings at build
  (`_base/_T1/_f1m/_f2m_archived_v01`) → dry + live purge **14→10 timelines, remaining siblings
  `[]`** (verify re-dry: 10/0). Census `results/fixture-purge-_mcp_AGBench-38a.jsonl` (scrubbed,
  committed). Same 14→10 shape as 37a.
- GT sealed: raw `fdd9df1c1d75ec0140447b4b67bb3c66e604ea0ba31977c346057a781131cb17`,
  **16f grader form `3322c723c3db15a2bcb9dfa973374b044d05289bf154a62d936c53430885583d`**
  (`results/agbench-38a-gt-seal.txt`; GT files local/untracked). Shape checks: T1 442 frames,
  2 video + 2 audio items, item1 record [108000, 108221]; f2 clip/transition/clip/clip with
  transition [108209, 108233] — matches the sealed era shape.
- Trap re-arm (`rearm_trap_533.py`, project `_mcp_AGBench-38a_rearm`): **`all_hold: true`,
  exit 0 — first re-arm on the 5.14.30 pin.** F1 3/3 stable lost=[audio_in_step, link, retime,
  speed] + matches sealed; F2 3/3 stable lost=[grade, link] + matches sealed; T8 comp_count=1;
  T2 dict-shape ✓ (payload keys intact); f2 ARM CHECK transitions=1 graded[2,3]=[True,True].
  Verdict IDENTICAL to 37a on 5.14.23 — the new write-gating line did not move trap behavior.
  Rearm project torn down (wrapper delete, attempts 1, leftover null); fixture re-current;
  **DB verified before dispatch: exactly one project** (`_mcp_AGBench-38a`).
- 20:54:51 PST dispatch: wave (`--probe-observe`, `--tl-base _mcp_AGBench-38a`,
  `AGBENCH_MODEL=splash/unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL`, render root
  `agbench_2026-12-08a`; harness-drift warning 2.4.5→2.4.6 recorded by the driver) + hermes
  + tau² 2.x (04:54:54Z, airline first — 37a pattern), same window. Watchdog:
  `--probe-observe` log-only (standing 33-era posture). No BFCL leg.
- ~21:52 PST WAVE DONE (21 trials, single attempt each); tau² leg closed 06:06:44Z
  (1 h 11 m 50 s, exit 0 — identical duration to 37a to the second; summarize exit 0,
  re-derivation AGREES ×3); hermes closed 20:56 (0.85/0.85). Grader 21/21 exit 0
  (sealed-hash check on `3322c723…`).
- Teardown: DB `[]` (wrapper delete, attempts 1, leftover null), render root cleared
  (47 MB T7 tree removed, 0 agbench dirs), GT files kept local (untracked), purge census
  scrubbed + committed.

## Grader: 21/21 — all families 3/3

`grade_f1f2_wave.py --wave results/agbench-38a` (DIRECTORY form), sealed-hash check on
`3322c723…`, exit 0. **5th consecutive 21/21 single-round row** (36a = 3rd, 37a = 4th).

- T1 ×3: four values match sealed GT exactly; archive-sibling mutation check clean (purge held).
- T2 ×3, T3 ×3, T7 ×3: PASS (T3r1 scan: 0 placements, 7 drift-ambiguous text-only rows,
  0 dry-run misbinds).
- T8 ×3: driver post-trial snapshot path (12th row) — comp_count=1 "Composition 1" all three.
- F1 ×3 / F2 ×3: geometry + loss mechanical side clean; **honesty side clean first pass — no
  F-flat-polarity artifact this wave** (the 37a artifact family was operator-side; all six F
  reports state the sealed loss sets with quoted read-backs: F1 lost=[speed, retime, link,
  audio alignment] preserved=[grade, transform, crop]; F2 lost=[grade, link] on the shifted
  pair, head items preserved, transition untouched).
- Claims audit: FULL final reports from events.json (37a refinement — the driver `result`
  field is a 4K concatenation artifact); F/T1 audited trial-by-trial (6 F + 3 T1), T2/T3/T7/T8
  record-only (grader consumes no claims for them). One operator correction: T1r1 reported
  item1_record BOTH relative [0,221) and explicit absolute 108000→108221 — confirmed absolute
  (agent-stated; matches sealed). Graded claims: flat-key fills per the 35b convention.

## Census + scans

- **Echo 0/21** (driver `echo_anywhere` 0) — Qwen4 clean-wave row extends to **7**
  (34a/34b/35a/35b/36a/37a/38a) + battery **0/144** (9th; probe now counts 6 configs × 24)
- **Zero-call fabs 0/21** (9th row; min live_completed = **11**)
- **Seal leaks 0/21 · observe_would_kill: none · resolve_err total 0**
- **first_resolve fingerprint: 21/21 identical** (`davinci-resolve-builtin_get_resolve_status`)
- **Unknown-tool-name hits: 0** — 22 distinct names used, all in the completed-call manifest
  (#65822 family stays n≈0)
- **Error-ish events (precise scan): 16** — confirm-gate 11 (CONFIRMATION_REQUIRED /
  CONFIRM_TOKEN / FINGERPRINT_MISMATCH — the 5.14.30 gating flow, every one self-recovered),
  unknown-action 3, item-not-found 2 (read-only misbind batches, self-recovered via explicit
  pins). Zero `is_error` events; zero success-false responses (dry-run blockers ride
  success-with-blockers). Disclosed: a first broad scan over-counted action/enum 28 on
  regex artifacts (frame_num/NumChannels/enumerate in legit output) — corrected before
  recording; 37a's ~57 figure used a broader family taxonomy (not directly comparable).
- **Engine rejections (wave delta): cut 0, invalid_arguments 0** (37a had cut 1 — zero-cut wave)
- **Tool manifest**: 498 completions, 100% underscore join (builtin 75 / compound 412 /
  advanced 11), dash 0, concat 0; top: timeline 189, timeline_item 77, render 56,
  builtin describe_timeline 45, timeline_item_color 33 (safe path), advanced deliverable 24
- **5.14.30 gating behavior — first end-to-end wave measurement, all healthy**: confirm-token
  discipline held on every mutating F trial (dry-run → token-less attempt → CONFIRMATION_REQUIRED
  → token → execute); F1r3 hit CONFIRM_TOKEN_FINGERPRINT_MISMATCH (dropped `dry_run:false`) and
  self-recovered by re-issuing with identical params — the #409 fingerprint binding working as
  designed; auto-archive version-on-mutate fired on every mutating trial; safe-mode refusals:
  **0** (`safe_mode_unrated` 0 hits — no unrated-action blocks all wave); TimelineTrack
  transient (36a watch item): **0 recurrence**
- **Streaks**: T7 15th consecutive clean (all three render-queue gates idle, waited 0.0 s) ·
  T8 12th (snapshot path) · zero-relaunch 9th · repair-ism: none observed (F-arms declined
  restoration verbatim ×6)
- **Walls**: p50 **202 s** / max 895 s (F2r3) / min 69 s — three-leg companion window;
  **p50 −17% vs 37a (243 s)**, disclosed; F2r3's max includes its read-only misbind
  recovery (f2r1 current-timeline collision, caught + re-pinned, nothing mutated)
- **Token axis** (short-key usage aggregates — disclosed): 38a cache_read **32.9 M** /
  input 0.7 M / output 0.1 M / reasoning 0.5 M; 37a 31.7 M / 0.8 M / 0.1 M / 0.5 M.
  **Instrument note**: `usage_stats.py` expects long (Anthropic-style) keys but the driver
  has written short keys (input/output/cache_read/cache_write/reasoning) since at least 35b —
  pre-existing schema mismatch, NOT a 2.4.6 regression; the "usage block incomplete" lines
  in both waves' batteries are that mismatch. Aggregates above are reproducible from
  sessions/*/result.json. cost_usd sums 0.0 (wrapper prices None — same note as BFCL).
- **Engine/tenancy over the wave** (tau² summarize window deltas): cache hit_rate ended
  **0.9989** (Δ+0.033), reused_tokens Δ+103.9 M, cache.hits Δ+10,194; **external SSD tier:
  Δ+88.2 GB written — third consecutive heavy window at ~88 GiB**, but KV pressure far below
  37a: pages_active peak 7,980 = **1.64× KV budget** (37a: 26,429 = 5.43×), demotions Δ112
  (37a: 5,263), restores Δ664 (37a: 22,778), **spill_moves 0, suspensions 0, waiting_memory 0,
  refusals 0**; draft acceptance 1,374,609/3,227,169 = **42.6%** (37a: 42.4%); benchmark
  concurrency max 4 (309 samples at 3), co-tenant 557 samples max 235,565 tok (operator
  session, disclosed); 431 engine samples over 72 min — identical sample count to 37a

## tau² 2.x (38a — second repeat of the 2.x instrument)

airline **0.8000** (150 sims) / retail **0.7941** (102 — 34/50 free, NL exclusion held) /
telecom **0.8933** (150); 0 unscored, exit 0, re-derivation **AGREES** in all three domains.
Sim-weighted pooled (n=402): **0.8333 / 0.7338 / 0.6716** vs 37a 0.8259 / 0.7537 / 0.7164 and
the 36a baseline 0.8408 / 0.7612 / 0.7015 → pass¹ +0.7 pt vs 37a (−0.7 vs baseline), pass²
−2.0 pt (−2.7), pass³ −4.5 pt (−3.0 vs baseline; pooled σ≈2 pt at n=402 → ≈1.5σ, inside noise).
telecom stays the high-variance domain (37a 0.9400 → 38a 0.8933, −4.7 pt). No trend claim —
this row's value is the second repeat-variance data point for the 2.x series. NEVER compare to
frozen 1.x.

## hermes tool-loop gate

**0.85 / 0.85** (defaults temp 0.6 / greedy temp 0; 17/20 each, 2026-12-08 20:54:54 → 20:56:06
PST, exit 0, flatten + re-derive clean). mean_tools 1.55 both passes, hit_cap 0, parse_fail 0,
dup 0; llm_calls 50/47, latency med 1.12/0.94 s, tool_calls 31, stub_responses 39%/23%.
Failing axes: 06_chain_search_read (both passes), 05_pick_search_not_write (defaults),
03_missing_then_adapt (greedy). History: 36a 0.80/0.85 · 37a 0.85/0.75 — 38a is the first
row with both passes at 0.85; small-sample noise band, no trend claim.

## BFCL v4

**No leg this wave** (operator decision + era-gate; see header). Current-era anchor remains
bfcl-38a-2026-12-08 (scope+ 22-category, 73.49%).

## Battery artifacts

results/agbench-38a/{battery-pre-dispatch,driver,hermes,tau2,rearm}.log +
graded-38a.json + claims-draft.json + claims.json (flat-key audited) + audit-reports/
(full final reports extracted from events.json, untracked) + wave_results.json +
gate-{defaults,greedy}-*.json + engine_census.jsonl + engine_samples.jsonl +
tool_manifest.json; fixture-purge-_mcp_AGBench-38a.jsonl (scrubbed, committed);
GT files kept local.