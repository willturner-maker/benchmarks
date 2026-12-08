# BFCL v4 — Results (suite debut 2026-11-24, wave bfcl-23a-2026-11-23)


> **Interactive charts** — hover any graph for exact values: [dashboard.html](../dashboard.html) (BFCL category accuracy).

**Purpose:** put the tool-calling axis that the [tool-loop gate](tool-loop-gate-benchmark-results.md)
measures privately onto the live public scoreboard — BFCL v4
([`ShishirPatil/gorilla`](https://github.com/ShishirPatil/gorilla),
`berkeley-function-call-leaderboard/`), the longest-running function-calling leaderboard, with an
explicit path for self-hosted OpenAI-compatible endpoints.

**Instrument:** pinned **commit `6ea57973c7a6097fd7c5915698c54c17c5b1b6c8`** (2026-03-23). The repo
publishes no tags, so the commit is the pin and clone-side drift is impossible to hide behind a
version string. The clone is **unmodified**: our model is registered at runtime
(`bench/bfcl/bfcl_splash.py` injects one `ModelConfig` entry into their mapping and calls their own
CLI) — the only inference-side addition; scoring code and all test data are theirs.

**Engine:** Splash 1.7.1, pinned argv unchanged, warm cache, served at `127.0.0.1:8000` over the
OpenAI-compatible API. `temperature 0`, `--num-threads 3` (inside the engine's
`maximum_batch_width = 4`). FC-mode build series: native `tools=` calls (the engine serves them
natively; reasoning stays on its separate stream, `content` is clean).

## The score (4,441 task-runs, 17 categories, 3 h 37 m)

**Overall 40.85%** — their scorer's composite **over the categories run** (non-live AST + live +
multi-turn + irrelevance/relevance). Note the live board's *Overall* column additionally folds in
**Web Search + Memory** (the two groups excluded here) — see board context below; 40.85 is not the
board's Overall formula.

| group | categories (acc %) | group acc |
|---|---|---|
| non-live AST | simple_python 94.5 · simple_java 60.0 · simple_javascript 66.0 · multiple 92.5 · parallel 92.5 · parallel_multiple 89.0 · irrelevance 79.2 | **86.88** |
| live (user-contributed) | simple 79.5 · multiple 78.0 · parallel 68.8 · parallel_multiple 58.3 (n=24) · irrelevance 75.6 · relevance 81.3 | **77.79** |
| multi-turn (state-graded envs) | base 64.0 · miss_func 53.0 · miss_param 47.5 · long_context 57.5 | **55.50** |

Infrastructure: **0 errors** across 4,441 entries (one empty model response counted as a miss);
engine samples normal/nominal with zero admission waits. Latency: their per-request mean 2.77 s /
p95 6.6 s; entry-level, multi-turn entries (20–30 env steps) run 16–60 s typical.

## What it says

1. **The tool-loop gate's predictions held at board scale.** The gate's two fixed weaknesses —
   error recovery after a failed call, and nested/multi-arg schema fill — are exactly the weakest
   board categories: `multi_turn_miss_param` 47.5 and `multi_turn_miss_func` 53.0. And the gate's
   clean abstention result shows as the *irrelevance* miss rate: the model still calls *something*
   ~23% of the time when the correct answer is no call at all.
2. **A clean language axis.** The same single-shot calling skill scores 94.5 in Python, 66 in
   JavaScript, 60 in Java — argument-type conventions (`int` literals, enum strings) are where the
   small quant trips, not call structure.
3. **Long-context cost at IQ3_S is mild:** long_context 57.5 vs base 64.0 — the multi-turn drop is
   mostly task difficulty, not context length.
4. **Board context (verified against live board data, fetched 2026-11-24; corrects our earlier
   secondary-source claim):** the live board (snapshot 2026-04-12, rows evaluated at their commit
   `f7cf735` = `bfcl-eval==2025.12.17` — a slightly older checkpoint than our pin `6ea5797`, so
   treat as approximate) is led by **Claude-Opus-4-5 at 77.47 overall**. Our earlier "~88.5%
   leader" line was wrong — that number is the leader's *non-live AST column*, not its overall.
   Apples-to-apples on the groups we share: **Non-Live AST (board def, `simple` pooled across
   languages n-weighted) 89.50 → ~7th of 109**, above the current leader's 88.58; **Multi-Turn
   55.50 → ~13th**; **Live 71.15 (4-AST-sub average; the board's column also folds live
   irrelevance/relevance case-weighted, which lifts us into the mid-70s → rank ~45–54)** — our
   genuinely weak board axis. Shared-three-group average **72.05 → ~15th of 110**, sitting between
   Claude-Haiku-4-5 (72.93) and Qwen3-32B (72.88). The 40.85-vs-77.47 gap is mostly *structural*:
   board Overall folds in Web Search + Memory (agentic group, **40% weight** — the scorer's
   formula is weighted `[non-live 10, live 10, irrelevance 10, multi-turn 30, agentic 40]`, not
   the "5-way average" this doc originally said), which crushes small models
   (Qwen3-8B: WS 12.0 / MEM 14.6 drag a ~70 profile to 42.6 overall). If we ever run those groups
   at Qwen3-8B class, our estimated board Overall ~48.6 (~rank 35).

## Comparability rules

- **Pin the commit, not a version** (no tags upstream). A wave's row carries: instrument commit,
  engine build + argv, venv note, handler class, FC-vs-prompt mode.
- **FC-mode and prompt-mode are different build series** — never compare rows across them.
- **Harness delta is one runtime registry entry** (documented in `bfcl_splash.py`); if upstream
  ever ships a custom-model path, retire the wrapper and record the series break.
- **Scope+ standing set (2026-12-08 scope-completion decision; supersedes the 23a exclusion rule):**
  the scored set is the original 17 categories **plus** `memory_kv/vector/rec_sum` **plus**
  `web_search_base/no_snippet` (22 categories). The old "exclusions are standing" rule is retired:
  the scorer zero-fills never-run categories into the **40%-weighted agentic slot** of the Official
  Overall (its own comment: "still considered 0 in the overall score calculation" — verified
  arithmetically on 37a and the board anchor, see §Board-method correction below), so a
  17-category row is formula-identical but structurally hole-filled and NOT board-comparable on
  the composite. `format_sensitivity` stays out — the harness declares it NON_SCORING (diagnostic
  only, never enters any Overall). Historical-scope reruns are possible via `BFCL_CATS=<17 cats>`;
  their rows must carry the zero-fill note (the runner writes it automatically).
- **web_search provider mismatch is a disclosed deviation:** our rows run the Brave shim
  (`bfcl_brave_search.py`, runtime monkeypatch — the clone tree stays byte-identical); board rows
  use SerpAPI/DuckDuckGo. Different index/ranking → the web_search leaf is provider-mismatched
  against board rows (still strictly better than the zero-fill). Live web content is
  non-reproducible across reruns — the board has the same property. The key is read at runtime
  from `~/.config/brave-keys.json` (field `search`), never copied into any repo/config/log.
- **Decode-regime disclosure travels with the row:** hosted rows decode near-deterministically at
  temp 0; our engine's temp-0 action lottery (documented in the
  [tau2 determinism probe](tau2-bench-benchmark-results.md)) means repeated waves would spread;
  single-wave deltas inside a category are noise: **measured band from the bfcl-24a repeat
  wave is ~±3.5 pts at n≥200** (multi-turn moves are block-correlated, not per-task), with
  the composite overall moving only ~±1 pt wave-to-wave. A future category delta must clear
  ~3.5 pts to count as real.
- **Their cost column is synthetic** for price=None rows; ours is self-hosted (marginal ≈ 0).

## Reproduce

See `bench/bfcl/RECORD-bfcl-23a-2026-11-23.md` relaunch block — clone, venv rebuild, one generate +
one evaluate command. The whole instrument (clone, venv, wrapper, smoke evidence) lives at
`<volume>/local.AI/bench/BFCL/` (layout and pins: that volume's `bench/README.md`).

## Wave index

| wave | date | scope | overall | notes |
|---|---|---|---|---|
| bfcl-23a | 2026-11-24 (launched 2026-11-23) | full v4 scoring set (17 cats, 4,441 runs) | **40.85%** | debut; memory cats deferred |
| bfcl-24a | 2026-11-24 | repeat of 23a, identical build — temp-0 band measurement | 40.12% (Δ-0.73 vs 23a) | band: ±3.5 pts/category at n≥200, ±1 overall; RECORD-bfcl-24a |

Row submission to the public board filed: **gorilla issue [#1400](https://github.com/ShishirPatil/gorilla/issues/1400)**
(artifacts gist + repro block; open questions on checkpoint `f7cf735` vs our pin, partial-row rendering,
handler form). If a re-run at their checkpoint is required, it's the same scripted ~4 h wave.

### Cross-model row — unsloth/Qwen3.8-27B-GGUF:UD-Q4_K_M (2026-11-28)

Same pinned gorilla clone, same build (temp 0, 3 threads, 17 cats, 4,441 runs), served model
swapped to the 27B via the same registry injection (`BFCL_REGISTRY_KEY`/`BFCL_SERVED_MODEL`
env overrides in `bfcl_splash.py`, defaults untouched). Inference + per-category scoring
completed (score JSONs on the bench volume under `splash-qwen38-27b-q4km-FC`):

| group | accuracy | note |
|---|---|---|
| Non-Live AST (7 cats) | **86.3** (1,199/1,390) | simple_python 92.5, parallel 94.0, multiple 93.0; java 61.0 the low |
| Live (6 cats) | **78.2** (1,761/2,251) | live_irrelevance 74.8 lowest-weight-adjusted |
| Multi-turn (4 cats) | **63.1** (505/800) | miss_func 54.5 / miss_param 52.0 — the tail that drags the 1.7.3 rows too |
| weighted overall (categories run) | **78.0%** (3,465/4,441) | board-formula Overall n/a — see crash note |

vs the 1.7.3-era Flash-Next rows: Non-Live ≈parity (86.3 vs 86.88, inside ±1 composite band),
Live +0.4, **Multi-turn +7.6** — beyond the ±3.5/category band: real. **Disclosed deviation:**
the wave's final leaderboard-CSV step crashed in gorilla's `generate_leaderboard_csv`
(model-name escaping, third-party bug — chain stage recorded "BFCL evaluate failed" but every
category score file was written before the crash); headline numbers above are recomputed
offline from the score JSONs, first-object accuracy/correct/total fields.

Upstream follow-up (2026-11-28): the CSV-step crash was reported upstream as **ShishirPatil/gorilla#1404**
(KeyError in `generate_leaderboard_csv` over unregistered score dirs; verified still present on main, and
the `_`→`/` name inversion is not a true inverse of the dir sanitization). A context comment was added to
the pending board submission gorilla#1400 citing it. Board-form Overall stays n/a for the 28a row until upstream fixes.

### Cross-model row — unsloth/Inkling-2-Mini-GGUF:UD-Q4_K_M (2026-11-29)

Same pinned clone/build (temp 0, 3 threads, 17 cats, 4,441 runs), served model swapped to the
mini model (registry key `splash-inkling2mini-q4km-FC`, score JSONs on the bench volume).
The gorilla#1404 CSV step crashed again as expected; headline recomputed offline from the
category score JSONs, same method as the 27B row.

| group | accuracy | note |
|---|---|---|
| Non-Live AST (7 cats) | **83.5** (1,161/1,390) | simple_python 92.8, parallel 91.0, multiple 90.5 hold up; java 46.0 / javascript 42.0 collapse |
| Live (6 cats) | **74.3** (1,673/2,251) | live_parallel_multiple 50.0 the low |
| Multi-turn (4 cats) | **40.1** (321/800) | miss_func 22.0 — the size cliff lives here |
| weighted overall (categories run) | **71.0%** (3,155/4,441) | board-form Overall n/a (same crash caveat) |

vs the 1.7.3-era Flash-Next FC row (recomputed from the `splash-qwen3.8-flash-iq3s-FC` score
JSONs: Non-Live 86.8 / Live 76.9 / Multi-turn 53.2): Non-Live **−3.3** (the java/js drop is far
outside per-category noise), Live **−2.6**, **Multi-turn −13.1 — decisively real**. The mini
model keeps single-shot calling nearly competitive but falls apart on stateful multi-step
calling, the same axis where the 27B *gained* over Flash-Next. Overall across the three rows:
27B 78.0 > Flash-Next 75.7 (weighted, same score-JSON method) > Inkling 71.0 — but the
interesting ordering is multi-turn: 63.1 / 53.2 / 40.1.

## Effort capture + board-method resolution (2026-12-07 — portfolio decision B+C)

**Decision**: BFCL is retained but **era-gated** — full runs happen on model/stack changes, not
per wave (~2 h of engine time reclaimed per wave); the smoke gate stays the per-era check. In
exchange, every full run now carries an **effort dimension** it never published before.

**What changed mechanically**:
- The scorer has always produced board-schema effort columns (`score/data_overall.csv`: Total
  Cost $, Latency Mean/StdDev/95th — per-TASK wall; `run_bfcl.sh` step 6 already copies the CSV
  to the wave scratch). They were simply never harvested. New `bench/bfcl/bfcl_effort.py`
  (runner step 6b, non-fatal) publishes them as a companion artifact
  `results-<label>-effort.json`, plus an engine-log token profile for the run window
  (BFCL calls classified as input < 80K — co-tenant separation auditable via the reported size
  histogram; log restart-count verified for the no-date log format).
- Data hygiene: the runner's `BFCL_URL` default was stale at "Splash 1.7.7" and the wrapper's
  fallbacks at the Flash-Next era — both now derive from the live engine/model (no more version
  rot in published rows).

**Board-method resolution (verified against the 109-row board snapshot, 2026-11-24)**: the
scorer's "Overall Acc" column IS the board-schema aggregate — same pipeline, same eval commit
(f7cf735). The board page's "unweighted average of sub-categories" wording does not describe the
scorer's actual task-weighting (neither group nor leaf columns average to the published Overall on
anchor rows); never re-derive by hand from displayed columns. **Correction (2026-12-08, zero-fill
discovery)**: "same formula" is not "scope-comparable" — the formula is a weighted
`[non-live 10, live 10, irrelevance 10, multi-turn 30, agentic 40]` average in which never-run
categories count as **0 without renormalization** (verified arithmetically: both the 37a row and
the anchor row recompute to their published Overall to the digit). A 17-category row therefore
carries a 40%-weight hole and sits ~0.4×(true agentic) points below its full-scope value — the
scope-completion decision (§Scope+ completion below) exists to close exactly this hole.

**37a effort row** (retro-harvested — the engine log survived the window): scorer **$1.46**
(estimate), latency mean **1.63 s**/task (σ 6.73, p95 4.39 — mean × 4,441 tasks ≈ the 7,324 s
window ✓); engine profile **13,421 calls** (66 co-tenant excluded: operator-session traffic,
min 81.7K/median 708K inputs vs BFCL's 6.4K mean), **85.77M input / 2.34M output tokens,
93.4% prefix-cache hit** (fresh prefill only ~5.6M tokens — the economics behind the cheap
$1.46 and 1.63 s/task), TTFT mean 0.19 s / p50 0.10 / p95 0.40, decode median 151.1 tok/s.

**Anchor comparison (superseded framing — see correction below)**: local Qwen4-35B-A3B
UD-Q4_K_XL (FC) **39.87% / $1.46 / 1.63 s** vs board **Qwen3-30B-A3B-Instruct-2507 (FC)
41.39% / $5.62 / 5.95 s**. **Correction (2026-12-08)**: the raw 1.52-pt "deficit" is an artifact
of the zero-fill, not a model deficit. Decomposing both rows with the scorer's exact weights
(verified to recompute both published values): ours = 8.48 + 7.73 + 7.46 + 16.20 + **0.00**
(agentic zero-filled); anchor = 8.58 + 7.79 + 7.99 + 9.00 + **8.03** (WS 22.5 / MEM 17.63).
On the scope-matched 60% both rows actually ran: **ours 66.46 vs anchor 55.60 — we lead by
~10.9 pts** (multi-turn +24 doing the heavy lifting). The raw-composite reading inverted the
model-axis conclusion; the scope-completion run (§below) produces the first genuinely
board-scope composite. Standing caveats: latency is infrastructure-bound (never compare across
without the note); the $ column is the scorer's estimate on both sides (wrapper registers prices
None); group-level deltas remain the sharper instrument.

## Scope+ completion (2026-12-08 decision — memory + web_search join the scored set)

**Decision**: the standing exclusion of `web_search_*` and `memory_*` is retired. The scored set
becomes 22 categories (17 original + memory_kv/vector/rec_sum + web_search_base/no_snippet),
because the scorer zero-fills never-run categories into the 40%-weighted agentic slot of the
Official Overall — a 17-category row is formula-identical but structurally hole-filled and cannot
be compared to board rows on the composite (the 37a-vs-anchor "deficit" was exactly this hole;
see §Board-method correction above). `format_sensitivity` stays out: the harness declares it
NON_SCORING (diagnostic deltas only, never in any Overall).

**Mechanics**:
- `memory_*`: zero new infrastructure — all backends were already in the BFCL venv (rank_bm25 /
  sentence_transformers+faiss / pure-Python rec_sum; MiniLM-L6-v2 encoder pre-pulled, dim 384,
  CPU). 155 cases with per-scenario prereq write-phase chains.
- `web_search_*`: the harness hardcodes SerpAPI (engine=duckduckgo); `bfcl_brave_search.py`
  monkeypatches `WebSearchAPI.search_engine_query` to the Brave Search API at runtime (same
  provider the prismor-brave gateway wraps), preserving the harness contract ({title, href, body}
  shape, `{"error": ...}` failure contract, show_snippet handling; `fetch_url_content` untouched).
  The clone tree stays byte-identical (pin check); the deviation is disclosed in every published
  row's `instrument` field. Rate-limited to >=1.1 s/call (Brave 1 rps tiers) with bounded 429
  retries; the subscription key is read at runtime from `~/.config/brave-keys.json`, never stored.
  **Provider-mismatch disclosure**: board web_search rows used SerpAPI/DDG results — our leaf is
  provider-mismatched against them (different index/ranking), but strictly better than the
  zero-fill. Live web content is non-reproducible across reruns (the board has the same property).
- Runner: `CATS` default is now the 22-category scope+ set (`BFCL_CATS` overrides for
  historical-scope reruns); `--smoke-scope` gate = one customer-scenario prereq chain per memory
  backend + 2 web_search entries per variant (37 entries); extractor publishes the agentic block
  (`data_agentic.csv` columns) and the zero-fill note on pre-scope+ sets.
- Era-gating interaction: scope+ is an instrument-scope change, not a model/stack change — the
  first scope+ full run is a one-off supplement (38a), and the 22-category set is the new standing
  scope for future era-gated full runs.

**First scope+ run**: `bfcl-38a-2026-12-08` (Qwen4 era, same stack as 37a). Results land in the
published set with the agentic block filled — the first board-scope composite this series has
produced; the anchor question (Qwen4 vs Qwen3-30B board rows) is answered on matched scope.

### bfcl-38a-2026-12-08 result — the first board-scope composite (73.49%)

**Overall 73.49%** (22 categories, 5,217 task-runs, window 06:33:26Z → 15:42:08Z = 9 h 09 m).
Formula re-verified a third time: 0.1×85.08 + 0.1×77.05 + 0.1×75.41 + 0.3×55.88 + 0.4×82.43 =
73.49 exactly. The 33.6-pt jump over 37a's 39.87 is entirely the previously zero-filled agentic
slot (40% weight): **agentic 82.43 vs the board anchor's 20.07**.

| group | 38a (Qwen4-35B, scope+) | anchor Qwen3-30B-FC | Δ |
|---|---|---|---|
| non-live AST | 85.08 | 85.77 | −0.69 |
| live | 77.05 | 77.94 | −0.89 |
| irrelevance (combined) | 75.41 | 79.90 | −4.49 |
| multi-turn | 55.88 | 30.00 | **+25.88** |
| **agentic (WS+MEM)** | **82.43** | **20.07** | **+62.36** |
| **Overall** | **73.49** | **41.39** | **+32.10** |

**The thread-opening question is answered**: "old Qwen3-30B rated higher than new Qwen4-35B" was
purely a zero-fill artifact — our exclusions counted as 0 into the 40% slot while the anchor's
carried real scores. On matched full scope the quantized local Qwen4-35B-A3B UD-Q4_K_XL leads by
+32.1 pts overall. Legacy-group stability vs 37a (85.08/77.05/75.41/55.88 vs 84.83/77.35/74.56/
54.00 — all inside the established band) confirms the timeout/resume episode did not perturb the
measurement.

**Agentic decomposition** (the +62.4 needs its two halves told apart):
- **memory 79.35** — fully local, provider-free, DIRECTLY board-comparable: vector 87.74 > kv
  78.06 > rec_sum 72.26 (sensible difficulty ordering; recursive summarization loses detail).
  vs anchor 17.63 → +61.7 on the cleanest evidence we have: faithful memory-write + recall is a
  Qwen4 strength the prior generation lacks.
- **web_search 85.50** (base 89.00 / no_snippet 82.00) — carries the **provider-mismatch
  disclosure**: board rows used SerpAPI/DuckDuckGo, ours Brave (different index/ranking). Part of
  the +63 vs anchor is model (multi-turn +25.9 corroborates), part is provider; do NOT attribute
  the whole delta to the model. This leaf is board-scope but not provider-matched.

**Effort row**: scorer **$5.20** est / latency mean **4.99 s**/task (σ 22.33, p95 19.43 — heavy
agentic tail); engine profile **18,066 calls, 139.4M in / 4.70M out, 90.1% prefix-cache hit**,
TTFT mean 0.93 / p50 0.10 / p95 3.0, decode median 144.1 tok/s, per-call mean 7,717 in / 260 out.
398 co-tenant calls excluded (separation auditable in the companion); midnight-crossing window
filter exercised for the first time (the run spans local midnight — `crosses_midnight: true`,
single-start log verified).

**Board-rank context (insertion into the 2026-11-24 snapshot, 109 rows — all full-scope, WS+MEM
scored)**: 73.49% would rank **2nd of 109** — behind only Claude-Opus-4-5 (FC) 77.47, ahead of
Claude-Sonnet-4-5 (FC) 73.24, Gemini-3-Pro-Preview (Prompt) 72.51, GLM-4.6 72.38. Our agentic
82.43 exceeds every top-10 row's (Opus-4.5 ~79.1; our memory 79.35 alone beats the best top-10
memory score, 73.76). The Qwen family's board best is Qwen3-235B-A22B-2507 (Prompt) 52.15 (rank
23) — a local quantized 35B-A3B (3B active) would sit ~21 pts / ~21 ranks above it. **Honest
banding**: the WS leaf is provider-mismatched (Brave vs the board's SerpAPI/DDG) and WS carries
20% of the Overall weight — if our WS under the board's provider scored 10/20/30 pts lower, the
Overall lands 71.49/69.49/67.49 ≈ ranks 5/6/8. Claim: **rank 2–8 band, centered at 2 under our
disclosed provider conditions**; the memory half is provider-free and reproducible. Snapshot-age
caveat (live board may carry newer rows) and the quantization caveat (UD-Q4_K_XL vs official
weights; tax unmeasured) travel with the rank. The board's own ranking mixes FC/Prompt rows
(our row is FC, like-for-like against the Sonnet/Opus FC rows).

**Run-episode disclosure**: the first dispatch exceeded its 6 h timeout; the generate child
survived as an orphan (4,221/5,217 at SIGTERM) and finished naturally; `--resume` (added for
this) completed the last 996 entries in 2 h 45 m through the harness's built-in skip. Window
covers both segments; engine-sample gap 12:33→12:57Z (sampler died with the first runner; bridge
sampler started late). Driver exits: GENERATE_EXIT=0 / EVALUATE_EXIT=0, both legs.
