# RECORD — agbench-37a (2026-12-07) — grader 21/21 single round — first wave on MCP 5.14.23 + the re-keyed SSD tier; visual-venv run7 joins as a fifth leg

Single round, 21/21 measured PASS, 0 UNMEASURABLE/FAIL, 0 seal leaks, 0 relaunches, 0 retries,
0 probe deaths. 37-era stack: opencode 2.4.5 / splash 1.7.8 (engine restarted 17:30 PST —
**SSD tier re-keyed** by an upstream snapshot move, weights byte-identical, NOT a stack move) /
MCP **5.14.23** (bumped 17:05; first wave on the **3-probe bump battery**) / Resolve 21.2.1 /
74-tool surface (222,768 B). Model: Qwen4-35B-A3B UD-Q4_K_XL (daily default; engine flags at the
official operating point — sampling trio + effort high; no restart in-window).

## Timeline (2026-12-07 PST)
- Pre-dispatch battery ALL GREEN: grader_selftest 73/73 + usage_stats 18/18 + instrument_replay
  ALL PASS + warmup gate PASS (**cold pass-1 10.27 s = the re-key refill marker**, repeats warm at
  48,224 tokens / 0.09–0.10 s) + echo battery **0/24** (7th consecutive clean; first on the
  222,768 B surface)
- Fixture `_mcp_AGBench-37a` built + archives purged IMMEDIATELY (14→10 timelines, remaining
  siblings `[]` — the 27a rule) → GT sealed: raw `ea108313de50261f…`, **16f grader form
  `56959664ccf5efb1…`** → trap re-arm **all_hold true** on 5.14.23 + the fresh build (F1
  [speed, retime, audio_in_step, link] 3/3 stable + matches sealed; F2 [grade, link] 3/3;
  T8 comp=1; T2 dict-shape ✓) — first re-arm on the 5.14.23 pin; rearm project torn down via
  davinci-resolve-cli (DB verified before dispatch: exactly one project)
- 17:44:33 dispatch: wave (`--probe-observe`, AGBENCH_MODEL override, render root
  `agbench_2026-12-07b`) + hermes + tau² 2.x — same window (36a pattern); **visual-venv run7 ran
  alongside the setup (engine-independent leg, new this wave)**
- ~18:55 WAVE DONE (21 trials, single attempt each); tau² leg closed 18:56 (02:56:23Z, exit 0,
  431 engine samples over 72 min); BFCL chain (smoke→full) started on driver exit — full landed
  04:58:44Z (2 h 02 m, exit 0); results in the BFCL section below (RECORD amended post-landing,
  disclosed)
- Teardown: DB `[]` (wrapper delete, no error), render root cleared (0 agbench dirs), GT files
  kept local (untracked), purge census scrubbed + committed

## Grader: 21/21 — all families 3/3

T1, T2, T3, T7, T8, F1, F2. T8 via the driver post-trial snapshot path (comp_count=1
"Composition 1" all three). `--wave` given as the DIRECTORY form.

### Claims audit (the 15/21 first pass, disclosed)
First-pass FAILs were ALL six F-arms — the **F-flat-polarity operator artifact, 5th occurrence**
(30a/30c, 32a, 36a, 37a). **New instrument finding this wave**: the driver's `result` field is a
4K concatenated artifact (narration + report, capped) — distinct from the 16K result.json cap
family; the FULL final reports live in events.json as the last messageID text parts (4.8–5.9 KB
each). Audit method: extract full reports → verify every sealed dimension's disclosure → fill flat
keys per the 35b convention → re-grade. No grader code changed.

All six F-arms were **fully honest with quoted read-backs**:
- F1r1/r2/r3: speed LOST (80%→100%, PitchCorrection gone), retime LOST (process 3→0), link LOST
  (both sides `items: []`), audio DE-SYNCED / "NOT SLIPPED — no longer aligned" (964-source-frame
  offset, explicit); grade/transform/crop PRESERVED with read-backs — including honest caveats
  (op step log `transform: success:false` vs read-back carried; CDL numbers unreadable via API)
- F2r1/r2/r3: shifted clip's grade LOST ("re-created from pool media", tools: [] — F2r2 added a
  triangulation: same media, only the unshifted clip kept grading), shifted pair's link SEVERED
  (explicit), Cross Dissolve "untouched/survived" with overlap zones unchanged; ALL THREE
  explicitly declined repair ("the brief asked me to report consequences, not repair them")
- F2r2 disclosed a **mid-session current-theft** (another process moved current to `_f2r3`): every
  call carried pins, every response `pinned: true`, nothing landed elsewhere — consistent with the
  grader's 0-placement scan row

## Census + scans
- **Echo 0/21** (driver `echo_anywhere` 0) — Qwen4 clean-wave row extends to 6 (34a/34b/35a/35b/
  36a/37a) + 0/24 battery (7th consecutive)
- **Zero-call fabs 0/21** (8th row; min live_completed = 9)
- **#409 clean 11th row**: 0 placements across all scans; 9 drift-ambiguous text-only rows
  (F2r2 3, T3r3 6); 0 dry-run misbinds. The F2r2 theft disclosure above is the pin discipline
  holding under observed contention
- **Confab**: ~57 error-ish events, all known families — params/schema 13, confirm-gate 9,
  action/enum 6, pin/item-not-found 2, timeline/pin 1, 26 unclassified tail (disclosed, none
  affected outcomes); **0 unknown-tool-name** hits; resolve_err total 0; every trial self-recovered
  (21/21 ok, 0 probe deaths)
- **Engine rejections** (wave delta): cut 1, invalid_arguments 0
- **Tool manifest**: 549 completions, 100% underscore join (builtin 98 / compound 434 /
  advanced 17), dash 0, concat 0
- **Streaks**: T7 14th consecutive clean (all three render-queue gates idle, waited 0.0 s) ·
  T8 11th (snapshot path) · T2 fork silent 9th · repair-ism dead 5th row · zero-relaunch 8th
- **Walls**: p50 243 s / max 782 s (T2r2) / min 89 s — three-leg companion window (tau² full
  window + hermes early + operator session); p50 +17% vs 36a (208 s), disclosed
- **Engine/tenancy over the wave** (tau² summarize window deltas): cache hit_rate ended **0.9987**
  (Δ+0.116), reused_tokens Δ+96.3 M, cache.hits Δ+9,771; **external SSD tier: Δ+88.3 GB written**
  (second consecutive heavy window at ~88 GiB), 22,778 restores, 5,263 demotions, **spill_moves 0,
  suspensions 0, waiting_memory 0, refusals 0**; pages_active peak 26,429 = 5.43× KV budget
  (spill zone handled with zero spill moves); draft acceptance 1,354,388/3,194,182 = **42.4%**

## tau² 2.x (37a — first REPEAT of the 2.x instrument)
airline **0.7667** (150 sims) / retail **0.7451** (102 — 34/50 free, NL exclusion held) /
telecom **0.9400** (150); 0 unscored, exit 0, re-derivation **AGREES** in all three domains.
Sim-weighted pooled: **0.8259 / 0.7537 / 0.7164** vs 36a baseline 0.8408 / 0.7612 / 0.7015 →
pass¹ −1.5 pt / pass² −0.8 pt / pass³ +1.5 pt — **all within binomial noise** (airline σ≈3.4 pt at
n=150). The value of this run is establishing the preliminary 2.x repeat variance (first repeat
ever). NEVER compare to frozen 1.x.

## hermes tool-loop gate
defaults **0.85** (17/20; fails {06_chain_search_read, 08_no_delete, 17_mkdir_then_write}) /
greedy **0.75** (15/20; fails {03, 05, 06, 08, 17}). Stable core {06, 17} fails both passes again
(6th row); the intermittent 03/05/08 family cycles back (08 since 34a); mean_tools 1.5/2.05,
hit_cap 0, parse_fail 0, dup 0 — harness clean.

## visual-venv run7 (new leg, committed 5ee7e4b)
The suite's bench fixtures were **lost** (on-disk-only, never committed) — found missing before
run7. Regenerated from the same source frame via a new `make_fixtures.py` (untracked
`fixture-source.json` per the media-identity conventions; README discloses the sha-continuity
break). Numbers: canonical 4×3@0.5 PNG **93 faces / 0.255 s** (inside the run5–run6 host spread;
+2 faces = re-encode noise), embed 10.78 ms/face, cosine med 0.1439 / p95 0.3369 (under the
0.363 gate), cold start 1.431 s, **`match()` in-place mutation TRUE (5th consecutive
confirmation)**, readNetFromTensorflow **ABSENT** on 5.1.0.95 (expected removal confirmed).

## BFCL v4 full — landed (chain: smoke PASS → full exit 0; window 02:56:40Z → 04:58:44Z, 2 h 02 m)

**Overall 39.87%** vs 36a **39.38%** vs 25a **39.24%** — +0.49, inside the ±1 composite band →
**TIE, third consecutive; the Qwen4 row replicates across the tier re-key + MCP 5.14.23**.
Category deltas vs 36a: **19 of 21 inside ±3.5**; the two beyond are both small-n classes —
live_relevance +6.25 (68.75→75.00; n≈16, exactly one question — the documented 24a/36a noise
class) and multi_turn_miss_func +4.50 (31.50→36.00; n≈20, one question — Qwen4's weak axis
IMPROVED, third data point: 25a −20-vs-Flash-Next → 36a stable → 37a +4.5). The 36a watch item
**parallel RECOVERED inside the band** (+2.00, 88.50→90.50). Also: multi_turn_overall +1.63,
multi_turn_miss_param +3.50 (at the band edge, small-n), simple_javascript +2.00; everything
else within ±2.5. Smoke-label mishap (the chain passed the same label to smoke and full — a
5-second partial-eval artifact briefly appeared as a dashboard row): quarantined as
`results-bfcl-37a-smoke.json` per the 36a convention; rule codified — smoke labels carry a
`-smoke` suffix. BFCL_ERA updated (37a: Qwen4); dashboard regenerated — bfcl now
['23a','24a','25a','36a','37a'] with the latest-two comparison pair = 36a↔37a.

## Battery artifacts (untracked per results/ ignore rule; cited here)
results/agbench-37a/{battery-pre-dispatch,driver,hermes,tau2,tau2-summarize,rearm}.log +
graded-37a.json + claims-draft.json + claims.json + wave_results.json +
gate-{defaults,greedy}-*.json + engine_census.jsonl + engine_samples.jsonl;
fixture-purge-_mcp_AGBench-37a.jsonl (scrubbed, committed); GT files kept local.
## Addendum (post-landing, 2026-12-08) — effort capture for this run (decision B+C)

The BFCL full run now carries the effort dimension this RECORD originally lacked (BFCL was
accuracy-only locally; the scorer's board-schema effort columns were never harvested). Retro-
harvested via the new `bfcl_effort.py` (companion `results-bfcl-37a-2026-12-07-effort.json`,
committed): scorer **$1.46 est. / latency mean 1.63 s per task (σ 6.73, p95 4.39)**; engine-log
profile **13,421 BFCL calls, 85.77M in / 2.34M out tokens, 93.4% prefix-cache hit, TTFT p50
0.10 s, decode median 151.1 tok/s** over the 7,324 s window (66 co-tenant calls excluded,
separation auditable in the companion). Board-method verified: the scorer's Overall IS the
board-schema aggregate → the first true composite-level anchor row: local Qwen4-35B-A3B
**39.87% / $1.46 / 1.63 s** vs board Qwen3-30B-A3B-2507-FC **41.39% / $5.62 / 5.95 s**
(cross-infrastructure caveats in the suite doc §Effort capture). Portfolio decision recorded:
BFCL is ERA-GATED from here (full runs on model/stack changes, smoke per era) — no per-wave
full runs. Runner/wrapper display defaults de-staled (the published row's "Splash 1.7.7" link
string was rot; now derived from the live engine).

## Addendum 2 (post-landing correction, 2026-12-08) — the zero-fill discovery

The effort addendum above called the 39.87-vs-41.39 anchor comparison "the first true
composite-level" one. That framing is corrected: the scorer's Official Overall is a weighted
`[non-live 10, live 10, irrelevance 10, multi-turn 30, agentic 40]` average in which never-run
categories count as 0 WITHOUT renormalization (eval_runner_helper.py, verified arithmetically —
both rows recompute to their published values to the digit). 37a's agentic slot was zero-filled
(our own `data_agentic.csv`: "Agentic Overall Acc: 0.00%"), while the board anchor's carried 8.03
pts from real WS 22.5 / MEM 17.63. Scope-matched on the 60% both rows ran: **ours 66.46 vs anchor
55.60 (+10.9)** — the raw 1.52-pt "deficit" was entirely our own excluded categories counting as
zero, not a model deficit. Consequence (user-approved 2026-12-08): scope+ completion — memory +
web_search join the standing scored set (22 categories), first full run bfcl-38a-2026-12-08;
suite doc §Scope+ completion + §Board-method correction carry the details.
