# τ²-bench — Results (suite debut 2026-11-19)


> **Interactive charts** — hover any graph for exact values: [dashboard.html](../dashboard.html) (tau² 2.x baseline + frozen 1.x history).

**Instrument:** `sierra-research/tau2-bench` @ **`v1.0.1`** = `fc0055dc4e0a316c3f83133267fbd6faaa770992`,
**unmodified**, cloned outside this repo (this host's clone:
`/Volumes/YourVolume/local.AI/bench/tau2/tau2-bench` since 2026-11-23; the moved `.venv` was
deleted — rebuild with `uv sync`, deps rebuild from the committed `uv.lock`, record the
resulting lock revision as a comparability fact). **Engine:** Splash 1.7.0 serving
`ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF:IQ3_S`, the same launch as splash wave `19b`
(`--queue-size=64`, `--thinking-token-budget=32768`, `--default-reasoning-effort=medium`,
`--persistent-cache`), **not restarted**. **Wave:** 2026-11-19a, 238 tasks × 2 trials = **476 simulations,
all scored, 0 infrastructure errors**, 2 h 26 min, effectively single-tenant.

Headline: **airline pass^1 0.870 / pass^2 0.820 · retail (74-task judge-free subset) 0.791 / 0.676 ·
telecom 0.873 / 0.772.** And the number that matters most for reading the others: **45 of 238 tasks
(18.9 %) flipped between two `temperature 0` trials.* **Three trials now exist (wave 2026-11-20-pass3): pass^3 is airline 0.780 / retail 0.635 /
telecom 0.693, and the flip *rate* replicated (65/238 at 3 trials) while the flip *list* largely did not
(overlap with 19a: 24 of 45) — see the three-trial-wave section.**

**Uncertainty bands (added 2026-11-22, after the determinism probe).** These are point estimates of a
*stochastic process*, not deterministic measurements. The empirical wave-to-wave spread across every full-238
medium configuration measured so far (19a, 20-pass3, both same-seed arms, the epoch replay): aggregate
**pass^1 0.8445–0.8824 (±2 pts around 0.85), pass^3 0.6933–0.7059 (±1 pt around 0.70)**. The determinism
probe says why: at temperature 0 a single agent request re-decodes to the same action only ~half the time
(45–55 %; full messages including thinking only 10–20 %),
so every published number is a draw from the engine's action lottery, and the environment's absorption of
that lottery is what produces task-level stability. Read any single-wave domain delta under ~5 pts as noise;
read aggregates within the band as "reproduced." This does not make the scores less comparable to the
board's (their hosted submissions decode near-deterministically at temp 0; ours sample a distribution) —
both are estimates of expected task success; only the variance differs, and we disclose it instead of
hiding it.

## Contents

- [Why this instrument, and why pinned at 1.0.1](#why-this-instrument-and-why-pinned-at-101)
- [The scores](#the-scores-238-tasks--476-simulations)
- [Judge-free scope: the one deviation](#judge-free-scope-the-one-deviation)
- [Stability: pass^1 − pass^2 *is* the flip count](#stability-pass1--pass2-is-the-flip-count)
- [Flip triage: where the 45 flips first appear](#flip-triage-where-the-45-flips-first-appear)
- [Width control: batching is not the mechanism](#width-control-batching-is-not-the-mechanism)
- [Reading tau2's own output correctly](#reading-tau2s-own-output-correctly)
- [Engine findings: a prefix-cache workload, not a KV-stress workload](#engine-findings-a-prefix-cache-workload-not-a-kv-stress-workload)
- [Comparability rules](#comparability-rules)
- [Running it on your own machine](#running-it-on-your-own-machine)
- [Three-trial wave 2026-11-20 — pass^3 published](#three-trial-wave-2026-11-20--pass3-published-and-the-stability-story-corrected-raw-benchtau2-benchresults2026-11-20-pass3)
- [Effort A/B 2026-11-21 — agent at xhigh](#effort-ab-2026-11-21--agent-at-reasoning_effort-xhigh-user-simulator-unchanged-raw-benchtau2-benchresults2026-11-21-pass3-xhigh)
- [Same-seed repeat 2026-11-21 — the flip floor is the engine](#same-seed-repeat-2026-11-21--the-flip-floor-is-the-engine-not-user-resampling-raw-benchtau2-benchresults2026-11-21-sameseed-pair)
- [Pass^3 replay 2026-11-21 — the new epoch reproduces the headline](#pass3-replay-2026-11-21--the-new-engine-epoch-reproduces-the-old-epoch-headline-raw-benchtau2-benchresults2026-11-21-pass3-replay)
- [Retail-40 closure 2026-11-21 — the judge gap measured without a judge](#retail-40-closure-2026-11-21--the-judge-gap-measured-without-a-judge-raw-benchtau2-benchresults2026-11-21-retail40-env)
- [Determinism probe 2026-11-22 — byte-identical requests are a ~50 % action coin flip; messages never reproduce](#determinism-probe-2026-11-22--byte-identical-requests-are-a-50-action-coin-flip-messages-never-reproduce-raw-benchtau2-benchresults2026-11-21-determinism-probe-benchtau2-benchresults2026-11-22-determinism-probe-telecom)
- [Thinking-budget chain 2026-11-22 — an inert manipulation, published as the noise floor](#thinking-budget-chain-2026-11-22--an-inert-manipulation-published-as-the-noise-floor-raw-benchtau2-benchresults2026-11-22-thinkbudget-chain)
- [Splash 1.7.1 epoch 2026-11-23 — the lottery is version-stationary; pass^3/flip replicate; pass^1's lowest draw is unresolved](#splash-171-epoch-2026-11-23--the-lottery-is-version-stationary-pass3flip-replicate-pass1s-lowest-draw-is-unresolved-raw-benchtau2-benchresults2026-11-23-epoch171)

## Why this instrument, and why pinned at 1.0.1

τ² is an **environment-graded** agent benchmark: an agent and a user simulator talk over scripted tools with
a real database, and the reward comes from the end state, not from an opinion. That makes it the most
demanding thing this machine can run that **another machine can still reproduce** — no footage, no Resolve,
no container, no VM, no GPU toolchain.

Version discipline (the repo has 14 tags and `main` declares `version = "2.0.0"` while carrying an
`[Unreleased]` changelog section, so **pin a tag or commit, never a version string**):

| pin | why (not) this one |
|---|---|
| `v1.0.1` (2026-07-16) | **our pin.** Last 1.x tag. Airline/telecom grade with no LLM judge; retail mostly short-circuits the judge |
| `pre-v1.0.1` | the reproducibility pin for *old* `banking_knowledge` numbers only |
| `v2.0.0` / `main` | not comparable to 1.x by their own words: *"Scoring change — scores are not comparable with 1.0.1"*, *"No flag combination reproduces 1.0.1 inputs exactly."* 50 reviewed retail + 50 telecom task replacements **under the same ids**, communication checks LLM-judged by default, user-simulator prompts gain language/persona blocks. Leaderboard keeps separate 1.x and 2.0 tabs |

Within 1.x only `banking_knowledge` re-grades at 1.0.1 (upstream says moves are **upward**, up to ~9 points
pass^1, except `task_074`'s gold refund $8.00 → $14.50 which moves the other way). Airline / retail /
telecom are unaffected, and grading is identical at every `main` commit back to April 2026 — but most 1.0.1
fixes landed on `main` **without a version bump**, which is why the tag, not the string, is the pin.

## The scores (238 tasks × 476 simulations)

| domain | tasks | **pass^1** | **pass^2** | both-pass | trials disagree | all-trials-fail | tool calls | mean/sim | median sim | termination |
|---|---|---|---|---|---|---|---|---|---|---|
| airline | 50 | **0.8700** | **0.8200** | 41 | 5 | 4 | 746 | 7.46 | 48 s | 100 `user_stop` |
| retail (judge-free) | 74 of 114 | **0.7905** | **0.6757** | 50 | 17 | 7 | 1,030 | 6.96 | 39 s | 148 `user_stop` |
| telecom | 114 | **0.8728** | **0.7719** | 88 | 23 | 3 | 3,553 | 15.58 | 58 s | 227 `user_stop`, 1 `max_steps` |
| total | 238 | — | — | 179 | **45 (18.9 %)** | 14 | 5,329 | — | — | 0 `agent_error` |

Volume: 12,088 completions, **78,251,808 prompt tokens**, 2,086,415 completion tokens. Telecom is the heavy
one — 15.6 tool calls per session and 57.6 M prompt tokens (74 % of the wave).

**Re-derivation agrees on all three domains.** `summarize.py` recomputes mean reward, pass^1 and pass^2 and
matches the `Average Reward / Pass^1 / Pass^2` block τ² printed (0.8700/0.870/0.820, 0.7905/0.791/0.676,
0.8728/0.873/0.772), and independently reproduces τ²'s DB-match and annotated-action counts (airline
177/182 read, 78/98 write; retail 428/458, 193/228; telecom 956/988 write). `--from-rows` does the same from
the published `tasks.jsonl` alone.

## Judge-free scope: the one deviation

The reward path is judge-free only for part of the suite. Census of the pinned task files:

| domain | `reward_basis` | tasks needing an LLM judge |
|---|---|---|
| airline (50) | `[DB, COMMUNICATE]` ×50 | **0** — all 50 *define* `nl_assertions`, but the `ALL` evaluator runs the NL judge only when `NL_ASSERTION ∈ reward_basis` |
| retail (114) | `[DB, NL_ASSERTION]` ×112, `[DB]` ×2 | **40** — the other 74 have an empty `nl_assertions` list and short-circuit with *"No nl_assertions to evaluate"* |
| telecom (114 base) | `[ENV_ASSERTION]` ×112, `+ACTION` ×2 | **0** — in-process env-assertion replay |

Those 40 retail tasks are excluded, and the exclusion is a property of the grading path, not of difficulty.
*(Update 2026-11-21: the gap is closed as an **ENV-component-only** measurement — see “Retail-40 closure”
below. The exclusion still governs the scored pass^k rows; nothing published as a headline row includes
the 40.)*
On v1.0.1 there is no way to point the judge at a local model: `DEFAULT_LLM_NL_ASSERTIONS` is a constant in
`src/tau2/config.py` (no `getenv` anywhere in that file), `cli.py` has no judge flag, and the engine takes a
single `--model` with no alias — so an alias would mean a relaunch, which this suite deliberately avoids.
The smoke run (before the wave) showed what happens if you don't exclude them: `litellm.NotFoundError:
model gpt-4.1-2025-04-14 not found`, **3 retries each**, then `termination_reason: infrastructure_error`,
`reward: null`, **0 messages** — the finished dialogue is thrown away. 3 of 5 smoke retail tasks died that
way, which is why the wave was scoped rather than run whole.

Selection used upstream's own `--task-ids` (74 ids, listed in `run_wave.sh`); **no task data was edited**.
Warning against a tempting shortcut: retail's `train`/`test` split is also 74/40, but it is a **different**
74/40 (set-compared), so `--task-split-name train` is *not* a judge-free switch.

Not run: `banking_knowledge` (retrieval framework, its own 1.0.1 grading break), the voice domains, and
`mock` as a scored row (plumbing check only — 4/4, 13 s).

## Stability: pass^1 − pass^2 *is* the flip count

τ²'s `pass^k` is per task `C(n_pass, k) / C(n_trials, k)`, averaged over tasks. With 2 trials that reduces to
"both trials passed", so the gap between the two published numbers **is** the disagreement count and carries
no extra information:

| domain | pass^1 | pass^2 | flips / tasks |
|---|---|---|---|
| airline | 0.8700 | 0.8200 | 5 / 50 (10.0 %) |
| retail | 0.7905 | 0.6757 | 17 / 74 (23.0 %) |
| telecom | 0.8728 | 0.7719 | 23 / 114 (20.2 %) |

The looser **independent-trials** variant (`mean p^k`) would print **0.845 / 0.733 / 0.822** — 2.5 to 5.7
points higher. `summarize.py` prints both; a row that quotes one without saying which is defective.

Per-task structure is in `tasks.jsonl` (task id, trial, seed, reward, `reward_breakdown` per basis, DB match,
action/assertion counts, tool calls, depth, duration).

## Flip triage: where the 45 flips first appear

Triaged the day after publishing, with `bench/tau2-bench/triage_flips.py` over the local transcripts
(published aggregate: `results/2026-11-19a/flip_triage.json` — 45 rows: first-difference position and role,
component, tool-call counts, no dialogue). The discriminator is **who produces the first differing
message**: up to that point the two trials are identical by construction.

| first difference produced by | flips | share |
|---|---|---|
| **user simulator** (33 of them at the opening turn, message index 1) | **37** | 82 % |
| agent (identical prefix, then a different tool call or reply) | **8** | 18 % |
| length-only (identical prefix, one run just goes longer) | 0 | — |

| domain | flips | agent-first | user-first | median onset |
|---|---|---|---|---|
| airline | 5 | 0 | 5 | 0.04 |
| retail | 17 | 3 | 14 | 0.06 |
| telecom | 23 | 5 | 18 | 0.02 |

Component view: `ENV_ASSERTION` flipped 23 times, `DB` 21, `COMMUNICATE` 1 — and direction is near
symmetric (24 down, 21 up), which is what sampling looks like and not what drift looks like.

**A trap worth naming.** τ² does derive a different seed per trial (the records show `626729` for trial 0
and `373753` for trial 1 under `--seed 300`), and it puts that seed into the request body. The tempting
explanation — "the two trials replay different conversations because the user simulator was reseeded" —
**does not hold on this stack**: at `temperature 0` the engine produced byte-identical output for both
seeds (3/3 unloaded probes, `42` / same reasoning text), so the seed has no observable effect here and no
seeded replay exists. Since this wave is self-play, **both** roles are served by the engine under test, so
every flip traces back to an engine call either way. What the triage establishes is the *location*: the
majority become visible in the simulated user's wording, and only **8 of 238 tasks (3.4 %)** diverge in the
agent's own turn under an identical prefix.

**Corrected mechanism claim, and then the control that settled it.** The first version of this row
attributed the 18.9 % to greedy non-reproducibility under batching (`--max-concurrency 3`, decode width up
to 3 under `maximum_batch_width = 4`). That was tested and **did not survive**: see the width control below.

## Width control: batching is not the mechanism

Scorecard: [the width-control report](https://willturner-maker.github.io/benchmarks/archive/reports/2026-11-19-tau2-width-control.html)

`results/2026-11-19b-width-control/` — 8 of the 45 flipping tasks, two trials per arm, same seed, run
**detached with the operator idle** and sampled at 10 s so the condition is proven from the engine rather
than from the flag we passed.

| arm | τ² flag | decode batches in the window (lifetime deltas) | peak in flight | co-tenant samples | flips among the 8 |
|---|---|---|---|---|---|
| **c1** | `--max-concurrency 1` | **b1 19,439 · b2 0 · b3 0 · b4 0** | **1** | **0** | **3 / 8** |
| **c3** | `--max-concurrency 3` | b1 1,757 · b2 1,347 · **b3 5,115** | 3 | 0 | **3 / 8** |

The c1 arm is a real never-batched condition: every decode batch was width 1, one request in flight, nobody
else attached. "Co-tenant samples" counts in-flight requests over 20,000 prompt tokens: inside the arm windows
the largest in-flight prompt is **11,488 tokens** (τ² scale), while an operator session on this stack runs at
~200 k, and the only over-threshold sample in the whole 15-minute file is a **197,507-token prefill at
`00:47:04`, three seconds before the first arm started**. So zero co-tenant traffic inside the windows. It still flipped 3 of 8
— **the same count as the width-3 replication**, and only **one task (retail 90) is unstable in all three
passes**. Flip identity is not a stable task property either: across all six simulations of these tasks the
`reward == 1` counts run 2/6 to 5/6.

What does survive: in the never-batched arm the two trials' **user-simulator turns are still essentially
never byte-identical** (airline 0/4, 0/4, 0/7 identical; retail 0/6, 1/5, 1/7 — telecom higher only because
its scripted confirmations repeat verbatim). Same input, `temperature 0`, no batching, single tenant →
different greedy output, first visible in the user role. **The candidate that survives is long-context
numerical state** — the same persistent prefix cache that served 97.3 % of the wave's prompt volume — not
batch composition. Candidate, not proven: the 2026-11-17 `verify_rows` A/B saw no divergence on a short
greedy prompt (1/5 distinct = all identical), so the effect shows up at 10–16 k-token contexts and not at
~100-token ones. Isolating it further needs a fresh-cache-vs-warm-cache arm on the same tasks.

**A discarded attempt, recorded.** The first run of this control was thrown out before analysis: the
decode-width delta across its own window is **b1 14,329 · b2 8,190 · b3 409**, i.e. **8,599 batches wider
than b1 during a run we had passed `--max-concurrency 1` to** — the operator session was on the engine, so the
flag described the τ² runner, not the engine. That run had no 10 s sampler, which is itself part of why it is
unusable for engine claims; its status edges are published alongside this record
(`discarded_attempt_status_{before,after}.json`) so the 8,599 figure is checkable. Its 5/8-agree number is used
nowhere, and the reason is written down instead of the files being deleted.

## Reading tau2's own output correctly

Three traps we hit and now publish:

1. **`DB Match` is informational for telecom.** The wave prints `db_match 57/227` (25 %) for telecom while
   its reward is 0.8728 — because `DB` is not in telecom's `reward_basis`, only `ENV_ASSERTION`. Airline's
   90/100 and retail's 117/148 *are* scored components. `summarize.py` labels which is which; a row that
   quotes a bare "DB Match" across domains is wrong.
2. **`reward: null` ≠ `reward: 0`.** Unscored (infrastructure-error) sims must be excluded from the mean and
   counted separately. Our published wave has 0 of them; the smoke had 3 and says so.
3. τ²'s `usage` record does not carry `completion_tokens_details`, so **thinking tokens are not separable in
   τ²'s own records**. "reasoning_tokens = 0" derived from them means *not recorded*, not *no thinking* — the
   raw endpoint does report them (`reasoning_tokens: 48` of 85 in the plumbing probe).

## Engine findings: a prefix-cache workload, not a KV-stress workload

**Depth (the question this suite was partly meant to settle).** Per-call `prompt_tokens` — median 5,702
(airline) / 5,420 (retail) / 7,075 (telecom), **max 16,341 = 0.105× the 155,648-token KV budget, 0.062× the
262,144-token window.** τ² walks one context per session across 20–60 turns, which is genuine held-context
*depth*, but an order of magnitude below the wall. Their own `--max-concurrency 3` also keeps decode width
under our `maximum_batch_width = 4`. So τ² will not trip KV: it is a turn-count and cache-behaviour workload.

**The prefix cache is the story.** 78.25 M prompt tokens were requested; the engine prefilled
**2,790,208 rows**. `cache.reused_tokens` **+76,108,064** — **97.3 % of the requested prompt volume served
from KV state it already had** — with `cache.hits` +12,179 and **hit rate 0.7223 → 0.9671** over the window.
τ² re-sends a session's whole context every turn; persistent KV caching turns that into ~3.6 % real prefill.

Independent cross-check between two instruments: engine `decode_output_tokens` **+2,098,867** vs τ²'s own
2,086,415 completion tokens = **0.6 % agreement**.

Window rates (lifetime-counter deltas; the engine was not restarted): decode **≈310 tok/s** (2,098,867 /
6,783.96 s decode wall), `decode_tokens_per_second` 218.0 → 287.4, `itl_ms` p50 7.94 → 9.68,
**`ttft_ms` p50 172.5 ms / p95 365.7 ms**. Speculative decoding on a real agent loop: `drafted_tokens`
+2,358,289, `accepted_draft_tokens` +1,506,035 → **63.9 % acceptance in-window** (lifetime 0.6556 → 0.6418).
Do **not** read the window prefill figure (2,790,208 rows / 1,900.3 s prefill wall ≈ 1,468 tok/s) as a
prefill-throughput claim: it is cache-hit-dominated with tiny prefills and block-probe overhead
(`cache.probe_hashed_blocks` +2,572,508), and it is not comparable to wave 19b's flat 3,485–3,499 tok/s.

**First non-zero admission counters on this engine.** Waves 19-ext/19b showed `admission.* = 0` at every
width — the synthetic ladder never engaged the admission path, and the queue we measured was the scheduler
prefill queue. Here `admission.waiting` peaked at **1**, `waiting_memory` **1**, `restoring` **2**
(`waiting_concurrency`, `held_behind_refusal`, `suspended` stayed 0). A real agentic workload — 3 concurrent
~15 k-token sessions plus a spill-mode co-tenant — did what 48 concurrent 55 k-token synthetic requests did
not. `queued` max 2, `prefilling` max 2, `decoding` max 4.

**Width 3 is the dominant decode width for the first time:** `decode_batches_by_width` lifetime high-water
`b1 59,969 / b2 35,920 / b3 179,929 / b4 5,801`, with the sampler's benchmark-concurrency histogram at
exactly 3 in 831 of 878 samples.

**Spill/demote and disk churn.** Benchmark traffic was **100 % `kv_mode: resident`** (2,575 request-samples,
376–15,629 tokens); peak residency 3,025 pages = 96,800 tokens = **0.62× KV budget**. Yet
`disk.kv_demotions` +6,156, `kv_demotions_refused` +1,009, `kv_restores` +15,988, spill moves +30,
suspensions 0. The persistent cache store churned hard: `disk.written_bytes` **+428.7 GB in 2 h 26 m**
(last-hour counter 60.8 → 201.3 GB), `disk.read_bytes` +89.2 GB, and `disk.kv_blocks` fell 520,304 → 35,692
(**206.4 GB of KV blocks reclaimed**). `capacity_failures` 0, `metal_failures` 0. If you run this suite on a
laptop, that write volume is the thing to know about.

**Tenancy.** 878 samples at 10 s over 146 min. Benchmark request-samples 2,575 (all resident, ≤15,629
tokens); co-tenant request-samples **3** — the operator's own chat session at up to 87,043 tokens in `spill`
mode, ~30 s of the window. The smoke run two days earlier was the opposite case: there the operator session
(221,058 tokens) accounted for **94 % of peak residency and all the spill/demote deltas**, which is why every
engine-side claim in this row comes from the wave, not the smoke.

## Comparability rules

- **1.x vs 2.x is a hard boundary.** Upstream keeps separate leaderboard tabs; no flag combination reproduces
  1.0.1 inputs. Closest 2.0 text run is `--communicate-scorer substring`, still explicitly different.
- **Pin tag + commit in the row**, and name `uv sync` drift (ours: `uv.lock` `revision 3→5`,
  `version 1.0.0→1.0.1`) — tool drift, not a patch, but it should be named.
- **Same trial count** before comparing pass^2, and quote which pass^k definition you used.
- **Same task scope.** A 238-task judge-free row is not comparable to a row that judges the 40 retail tasks
  with a cloud model, nor to a `banking_knowledge` or voice row.
- **Self-play vs cross-model** must be stated; both exist on the leaderboard but not against each other.
- **Tenancy and `--max-concurrency`** travel with the row: τ²'s default 3 sits inside this engine's
  `maximum_batch_width = 4`; raising it changes the decode-width regime and the KV story.

## Running it on your own machine

```bash
git clone https://github.com/sierra-research/tau2-bench ~/tau2-bench
cd ~/tau2-bench && git checkout v1.0.1 && uv sync        # not on PyPI; uv-managed, python >=3.12,<3.14
~/benchmarks/bench/tau2-bench/run_wave.sh ~/my-wave
python3 ~/benchmarks/bench/tau2-bench/summarize.py --wave-dir ~/my-wave \
  --domains "airline retail telecom"
```

Point it at any OpenAI-compatible endpoint via `TAU2_LLM_ARGS`; LiteLLM splits the model string at the
**first** `/`, so ids containing `/` and `:` survive. `--max-steps 200` is the upstream default — the smoke's
2 telecom `max_steps` came from my `--max-steps 60`, not from the model. `tau2 run` binds no port, so
`src/tau2/config.py: API_PORT = 8000` (used only by `api_service/simulation_service.py`) does not collide
with an engine on 8000.

## Three-trial wave 2026-11-20 — pass^3 published, and the stability story corrected (raw: `bench/tau2-bench/results/2026-11-20-pass3/`)

Same 238 judge-free tasks, same pin (`v1.0.1` = `fc0055d`), same seed 300, `--num-trials 3` → **714 sims**,
all scored, upstream re-derivation agrees per domain.

| domain | tasks × trials | pass^1 | pass^2 | **pass^3** | always pass | disagree | never |
|---|---|---|---|---|---|---|---|
| airline | 50 × 3 | 0.8667 | 0.8200 | **0.7800** | 39 | 7 | 4 |
| retail (judge-free) | 74 × 3 | 0.8243 | 0.7162 | **0.6351** | 47 | 24 | 3 |
| telecom | 114 × 3 | 0.8596 | 0.7602 | **0.6930** | 79 | 34 | 1 |
| **all** | **238 × 3** | **0.8501** | **0.7591** | **0.6933** | **165** | **65** | **8** |

Two corrections to how 19a's flip finding should now be read:

1. **The rate replicates; the task list does not.** 65/238 (27.3 %) flip at least once over 3 trials, vs 45/238
   (18.9 %) over 2 — but **only 24 tasks** are in both unstable sets. Across all five trials, **152 tasks
   (64 %) never flip**; task-level "unstable" labels are weak evidence (only `retail/90`, 3/5, keeps holding).
   The reproducible claim is the *rate*: ~19 % of tasks flip within 2 trials, 27 % within 3, 36 % across 5.
2. **First-mover holds up directionally.** 130 flipping trial-pairs triaged: **user-simulator-first 96 (74 %),
   agent-first 34 (26 %)** — 19a was 82/18 — with the same early onset (median 0.02–0.06). The seed caveat
   seed caveat — superseded by the 2026-11-21 same-seed pair below: with identical seeds the transcripts
   *still* all diverged, so the micro-divergence is engine decode nondeterminism, not user resampling.

Engine side: τ² calls peak at **0.122× KV budget**, and the retail window's one foreign sample was this
session's own 133,473-tok request — `pages_active` 0.86× of the pool *on its own*, `kv_demotions` +5,301 — an
unintended but exact live corroboration of the [tenancy A/B](splash-engine-benchmark-results.md). Run incidents
(wrapper path bug, zsh word-splitting, one quarantined contaminated sim, sampler truncation by a continuation —
airline/telecom windows are tenancy-by-protocol, disclosed) are itemized in the wave RECORD.

## Effort A/B 2026-11-21 — agent at `reasoning_effort: xhigh`, user simulator unchanged (raw: `bench/tau2-bench/results/2026-11-21-pass3-xhigh/`)

The published rows run at engine-default (medium) reasoning; frontier leaderboard rows run at high/xhigh. This
paired wave changes **one** thing: `--agent-llm-args` gains `"reasoning_effort":"xhigh"`. The user simulator
keeps the baseline args and seed, so the delta is agent-attributable. Effort verified live: an idle probe
returned a 3,084-char reasoning block at `medium` vs 3,790 at `xhigh`, and per-sim completion tokens shift in
both directions on the same task+seed (airline task 0 seed 373753: 1,377 → 2,751 tok).

| domain | pass^1 med → xh | pass^2 med → xh | pass^3 med → xh |
|---|---|---|---|
| airline | 0.8667 → **0.8867** | 0.8200 → **0.8333** | 0.7800 → **0.8000** |
| retail (74, judge-free) | 0.8243 → 0.8153 | 0.7162 → 0.7117 | 0.6351 → **0.6486** |
| telecom | 0.8596 → **0.8860** | 0.7602 → **0.7924** | 0.6930 → **0.7193** |
| **all 238 × 3** | 0.8501 → **0.8641** | 0.7591 → **0.7759** | 0.6933 → **0.7143** |

- **airline +2.0 / telecom +2.6 to +3.2 points** — several whole tasks each, above per-wave noise. **Retail is
  a wash** (−0.9 at pass^1 is under one task on 74, and retail carries the highest flip rate); no claim there.
- **Uncertainty note (added 2026-11-22):** the observed medium-configuration wave-to-wave spread (pass^1
  0.8445–0.8824) overlaps the xhigh arm's pass^1 (0.8641) — the aggregate +1.4 pts at pass^1 is **within the
  medium band** and should be read as directional, not established. The stronger xhigh signal is at pass^3
  (0.7143 vs 0.6933/0.7059 across the two medium 3-trial waves) — above both, but n=1 xhigh wave.
  A defensible verdict would need a second xhigh wave; the honest published claim is "xhigh did not hurt and
  plausibly helped ~1-2 pts at aggregate."
  **RESOLVED same day by the replication wave** (`results/2026-11-22-pass3-xhigh2/`, 714 sims, exit=0):
  xhigh pass^1 0.8753 is still **inside** the medium band → pass^1 effect remains **not established**
  (though both xhigh waves now order above both medium waves). But pass^3 **replicated**: 0.7143 / 0.7311
  (xhigh) vs 0.6933 / 0.7059 (medium), same at pass^2 — the settled effect is **consistency, not ceiling**:
  always-pass tasks rise 165→170→175 across the four waves while never-pass stays 5–8, and flip rates stay
  ~24–27 % regardless of effort. xhigh was again ~free (220 min vs the medium replay's 227).
- **The negative result is the headline: effort does not move the flip rate.** xhigh flips 63/238 (26.5 %) vs
  medium 65/238 (27.3 %) — the pass^k decay floor is user-simulator sampling, exactly as rule 9 and the
  first-mover triage predict. Roster overlap across the two 3-trial waves: 146 tasks stable in both, 56 in
  exactly one, 36 flip in both.
- **It was ~free:** 3 h 42 m vs 3 h 47 m wall, −1.6 % prompt tokens, −1.1 % completion tokens — deeper
  per-decision thinking paid back in fewer wrong turns. Workload-shaped, not a law.
- Engine tenancy over this window is the *benign* tenancy case: all 3,919 benchmark request-samples stayed
  `kv_mode=resident` while one 214,460-tok operator co-tenant pushed `pages_active` to 1.45× the pool and
  absorbed its own spill (+2,496 moves, +7,839 demotions, 0 suspensions/refusals).
- Incident disclosed in the RECORD: `summarize.py`'s fallback glob was unscoped (`wave-*-{dom}`) and first
  scored airline/telecom off the *medium* wave's sims; caught by the tool's own upstream re-derivation check,
  fixed to scope by wave dir with a multi-match warning, and the stats gate still passes byte-identically.

## Same-seed repeat 2026-11-21 — the flip floor is the engine, not user resampling (raw: `bench/tau2-bench/results/2026-11-21-sameseed-pair/`)

The last open mechanism experiment: two waves of all 238 judge-free tasks with `--num-trials 1 --seed 300`,
which makes tau2 draw the **same trial seed (626729) for every sim in both arms** — verified from the rows.
Same pin, same model args (medium), self-play, temperature 0; first runs on the post-restart engine epoch.

| measure | value |
|---|---|
| byte-identical A-vs-B transcripts | **0 / 238 (0.0 %)** |
| first divergence role | user 174 (73 %) · agent 64 (27 %) — median onset 0.045 |
| **reward-diverging tasks** | **36 / 238 (15.1 %)** — airline 4, retail 17, telecom 15; 21 up / 15 down |

**Correction, published openly:** the 19a and pass^3 records read the flips as *user-simulator sampling*
(fresh seed per trial). With the seed held identical the transcripts **still all diverged** — at temperature
0 the micro-divergence is the engine's own greedy decode nondeterminism at conversation depth, the
mechanism the 19b width control pointed at. Corrected decomposition: the identical-seed reward-flip floor
(15.1 %) accounts for ~80 % of the 2-trial flip rate (18.9 %); changing seeds adds roughly the rest, and
more trials more draws. "User-first" stays valid as *where divergence surfaces first*, not as *cause*; why
user turns move first ~3:1 is a new open question. Rule 9 also gains its mechanism: micro-divergence is
near-universal, reward flips are a per-task lottery — rates replicate, rosters don't.
*(Refinement, same night: the determinism probe below shows the instability is **per-request** — a byte-identical
single agent prompt at temperature 0 re-decodes to the same action only ~half the time (45–55 %; full messages
only 10–20 %) — so "at conversation depth" described where it surfaces, not its scale.)*

Both windows were the tenancy-cleanest τ² runs here: 0 co-tenant samples, 0 spill, 0 suspensions
(new-epoch counters; `disk.kv_demotions` +3,345/+2,726 is persistent-cache churn, informational). Disclosed
confound: this is the first pair on the new epoch and both telecom arms (+3.5/+4.4 pts over the medium
wave) sit high on single-trial waves; no epoch effect is claimed. Not a scored row — the per-arm pass^1
values (0.857 / 0.882 pooled) are context, and `pass^2` is undefined at one trial.
*(Update, same day: the epoch confound was tested by the pass^3 replay below — no epoch effect.)*

## Pass^3 replay 2026-11-21 — the new engine epoch reproduces the old-epoch headline (raw: `bench/tau2-bench/results/2026-11-21-pass3-replay/`)

The 2026-11-20-pass3 headline predates the 05:03Z engine restart, and the same-seed pair's telecom
arms ran high on the new epoch. The old epoch is unrecoverable, so the epoch question is settled by
rerunning the **exact wave** (238 judge-free tasks × 3 trials, seed 300, medium, same argv-pinned
server) on the new epoch — instance `08d662f6`, 227 min, 714/714 scored, upstream re-derivation
agrees in every domain.

| domain | pass^1 | pass^2 | pass^3 | Δ vs old epoch (pts) |
|---|---|---|---|---|
| airline | 0.8933 | 0.8533 | 0.8200 | +2.7 / +3.3 / +4.0 |
| retail (judge-free) | 0.7703 | 0.6396 | 0.5541 | −5.4 / −7.7 / −8.1 |
| telecom | 0.8713 | 0.8041 | 0.7544 | +1.2 / +4.4 / +6.1 |
| **all 238** | **0.8445** | **0.7633** | **0.7059** | **−0.6 / +0.4 / +1.3** |

**Verdict: no epoch effect.** Telecom returns to its old-epoch level (0.871 vs 0.860 pass^1, far below
the same-seed pair's ~0.92 arms) — that elevation was arm-level sampling noise. The aggregate deltas
(≤1.3 pts) sit inside the run-to-run band the flip rates themselves predict (15–27 %); retail's
−5.4/−7.7/−8.1 is the suite's noisiest domain moving within its own trial-disagreement spread
(29/74 tasks disagree across trials in this very wave). The published pass^3 headline
(0.8501 / 0.7591 / 0.6933) stands unadjusted.

Tenancy: 45 co-tenant request-samples (this agent's own session), Δ261 spill moves, Δ10 suspensions —
lighter than the old-epoch window, and far from the invalidation threshold (rule: sustained co-tenant
pressure invalidates; this was not sustained).

## Determinism probe 2026-11-22 — byte-identical requests are a ~50 % action coin flip; messages never reproduce (raw: `bench/tau2-bench/results/2026-11-21-determinism-probe/`, `bench/tau2-bench/results/2026-11-22-determinism-probe-telecom/`)

The mechanism probe the same-seed pair demanded: capture every wire request (agent AND user-sim) through a
transparent logging proxy during normal waves (the only deviation is `api_base` for the capture waves), then
re-POST sampled bodies **verbatim** — 3 repeats solo (`seq`) and 3 repeats batched with fresh mates (`mix`) —
comparing **actions** (content + tool-call name/arguments; thinking-text churn excluded) and **full messages**.
Airline: 430 captured requests; telecom: 1,049 (the longest-conversation domain, median agent prompt 21.9 k chars).

Corrected numbers (n=40 per cell; two metric bugs found and fixed mid-flight, bug trail kept in both records):

| arm · agent calls | identical action (airline / telecom) | identical full message |
|---|---|---|
| solo | **50.0 % / 52.5 %** | 10–15 % |
| batched | **55.0 % / 45.0 %** | 12.5–15 % |

User-sim calls: identical action 30 % (airline) vs 57.5–62.5 % (telecom — more templated turns); full
messages 10–20 % everywhere.

**The nondeterminism is per-request.** A byte-identical agent prompt at temperature 0, alone on the engine,
reproduces its own action only about **half** the time; divergence appears at median char ~17–27 (often char ~0).
Counting thinking text, identical messages drop to 10–20 % — and that is the level that compounds across a
40-turn conversation, which is why transcripts are one-off documents. **Depth does NOT deepen the action
lottery**: telecom's far longer prompts match airline's agent identity (the earlier "depth makes it worse"
reading and the "~85 % action flip" headline were inflated by bug #2 below). Batch width changes nothing
(airline 50 vs 55, telecom 52.5 vs 45 — within noise; matching the 19b width control: three independent
exclusions). Task-level reward flips (the 15.1 % floor) are the environment **absorbing** a ~50 %-unstable
agent-call stream.

The two metric bugs, published openly because they are traps for anyone else measuring determinism on this
stack: (1) telecom's user simulator **has its own tools** — classifying roles by tool presence empties the
user cell (fix: classify by system prompt, `e39566b`); (2) the engine mints **random `call_<hex>_<idx>`
tool-call ids per request** (function+arguments byte-stable across repeats, ids never) — counting ids turns
every tool call into a false action change and depressed the first published airline numbers 3–4× (`f496bd1`).

Not established: the engine-internal cause (int8 cached-KV vs bf16 prefill precision and the drafter verify
path remain candidates; solo repeats 2–3 reuse the cache repeat 1 built and still disagree, arguing against
a pure cache-vs-prefill story). Single engine instance (`19a70e8c…`) across both domains, drafter on
(ablation impossible on 1.7.0, see the splash-engine doc). Suite rule 9 gains the per-request floor:
determinism gets quoted at request level from now on.

## Retail-40 closure 2026-11-21 — the judge gap measured without a judge (raw: `bench/tau2-bench/results/2026-11-21-retail40-env/`)

**Informational component score — not a pass^k row and not comparable to the published retail numbers.**
The 40 judge-dependent retail tasks ran 2 trials × seed 300 (same pin, args, self-play) scored with
`EvaluationType.ENV` — DB end-state + env-assertion components only; the NL evaluator is never entered
and no judge is called. The seam is `runner.run_tasks(..., evaluation_type=ENV)` called as a library;
`run_domain` cannot do this because it never forwards `evaluation_type` (attempt 1 learned that the hard
way: the judge re-engaged and all 80 sims died `infrastructure_error` — postmortem kept in the wave dir).

| measure (40 tasks, ENV components) | value |
|---|---|
| **ENV-component pass^1** | **0.6625** |
| ENV-component pass^2 (adjacent trials) | 0.5500 |
| trial split | both-pass 22 · disagree 9 · never 9 |
| flip rate | 9/40 = 22.5 % — another independent replication of the 15–27 % band |

Two honest caveats: the number mixes a different task set (the 40, plausibly the harder retail half)
with a different scoring basis (no COMMUNICATE credit), so it brackets context rather than measuring a
delta. And if a gpt-4.1-class judge ever becomes available, these sims' transcripts (kept local) can be
rescored `ALL_WITH_NL_ASSERTIONS` without rerunning a single conversation.

Engine: same instance as the replay (`08d662f6`), drafter **on** (Δdrafted 332,715 over the wave —
the drafter-off comparison is a separate arm). Wave 20:17:08Z → 20:38:34Z, 80/80 scored, 0 infra errors.

## Thinking-budget chain 2026-11-22 — an inert manipulation, published as the noise floor (raw: `bench/tau2-bench/results/2026-11-22-thinkbudget-chain/`)

Three waves of the 238 judge-free tasks, one per engine-level `--thinking-token-budget` value — **8192,
65536, and the pinned 32768 relaunched last so a mid-chain failure still leaves the engine pinned and the
last wave doubles as a same-session control**. Each arm is an identity-gated engine relaunch, and each
arm's budget is read off the **live supervisor argv** (`supervisor_pins.txt`), not off what the chain
script intended. 714 sims, 0 unscored, all `user_stop`.

**The arms could not differ, and the reason is arithmetic, not measurement.** The harness sends
`max_tokens: 4096`, and thinking tokens are counted *inside* `completion_tokens` on this stack — measured
the same day: `max_tokens=16` → `completion_tokens=16` with `reasoning_tokens=16` and `content=null`; the
same prompt at 200 answered correctly with 23 reasoning tokens. So no completion can exceed 4096, and
**every arm's budget (8,192 / 32,768 / 65,536) was above the ceiling the model was allowed to reach.**
Observed maxima confirm it from the other side: largest agent completion 3,106 / 2,781 / 4,096, with
**exactly one agent message at the cap** across 8,986 agent turns (control arm; the 8,900 user-simulator
turns are reported separately and were not cap-checked). Derived thinking (estimate: completion −
visible chars/4) means 153.4 / 162.5 / 157.6 tokens, share of completion 0.646 / 0.664 / 0.657.

| arm | pass^1 | airline | retail | telecom | any-pass tasks | tool calls |
|---|---|---|---|---|---|---|
| 8192 | 0.8782 | 0.900 | 0.811 | 0.912 | 209 | 1,531 |
| 65536 | 0.8697 | 0.860 | 0.824 | 0.904 | 207 | 1,518 |
| **32768 control** | 0.8403 | 0.860 | 0.784 | 0.868 | 200 | 1,480 |

With `--num-trials 1` the per-task flip counts *are* the noise floor of an inert manipulation:

| pair | both pass | both fail | only first | only second | flip rate | sign test |
|---|---|---|---|---|---|---|
| 32768 vs 8192 | 183 | 12 | 17 | 26 | 18.1 % | p = 0.222 |
| 32768 vs 65536 | 180 | 11 | 20 | 27 | 19.7 % | p = 0.382 |
| 8192 vs 65536 | 187 | 9 | 22 | 20 | 17.6 % | p = 0.878 |

**What this suite should take from it:** at 238 tasks × 1 trial, **pass^1 spread of 3.8 points and 17.6–19.7 %
task flips come from changing nothing**, and it sits on the same band as the two independent measurements —
the same-seed flip floor (15.1 %) and the 2-trial flip rate (18.9 %). So **±4 points of single-wave pass^1
(≈19 flips) is noise**: this is the bound to read against the flat effort A/B (16/18 in both arms) and any
other one-wave comparison here. A real budget A/B needs the harness cap above the budget under test, or
budgets **below 4096**, which do bind — worth doing, since observed thinking tops out around 150–3,500 tokens
and the pinned 32,768 has never been the binding constraint in this suite.

**Engine side, the arms that served** (`pages_active` max 752 / 816 pages = 24,064 / 26,112 tokens =
**0.155× / 0.168×** of the 155,648-token KV budget; `queued` max **1**, so single-tenant waves never touch
the queue and the `--queue-size 64` move is invisible to this suite; decode width high-water
**b3 87,684 / 88,028 with b4 never reached** — the suite's own `--max-concurrency 3` showing up in the
engine's counters; spill 0, suspensions 0, `kv_demotions` +3,164 / +2,595). The **65536 arm's samples are
excluded from the engine join**, not averaged in: its directory was re-entered by a stalled re-run, so that
file shows 30/552 samples with live requests, `queued` max 32 and `max_new_tokens` `[8, 32768]` against the
harness's declared 4096. Its outcome data is verified intact; only its console and engine evidence degraded,
and the stall, the operator tenancy sample, and a teardown mistake of ours are recorded in
`results/2026-11-22-thinkbudget-65536/TENANCY.md`.

Four analyzer bugs are documented in the record because each one would have printed plausible numbers:
reward lives under `reward_info.reward` (reading `reward` scores every arm 0.0000); **task ids are numeric
per domain**, so keying on `task_id` alone merged airline task 3 with retail task 3 (the "207 tasks,
trials [1, 2]" artifact); the thinking-crowdout detector counted **642/655/689 tool-call turns** as
truncations until it required no tool calls, after which crowd-out is **0 in every arm**; and deriving the
harness cap from engine samples is wrong for a contaminated arm (it reported 8) — the declared cap is
authoritative and a disagreement is now reported as evidence of foreign traffic. Regenerate with
`python3 bench/tau2-bench/thinkbudget_summary.py`.

## Splash 1.7.1 epoch 2026-11-23 — the lottery is version-stationary; pass^3/flip replicate; pass^1's lowest draw is unresolved (raw: `bench/tau2-bench/results/2026-11-23-epoch171/`)

The operator upgraded the engine (pinned argv verified on the replacement supervisor, `ane_ffn` still
**off** so 1.7.1's int8-FFN "outputs can differ" clause never engaged, int8 MoE prefill scoped to resident
MLX while we are GGUF-streamed). Two measurements rode one 1.7.1 instance, no restarts:
(1) **determinism corpus re-run** — the same captured wire bodies re-POSTed into 1.7.1: agent identity
airline 50→55/55→57.5 %, telecom 52.5→42.5/45→37.5 % (mean −2.5 pts, inside the n=40 bands);
cross-epoch match-to-original sits on the same ~60 % plateau. **The ~50/50 action lottery is version-
stationary** — 1.7.1 also now prints "greedy and seeded outputs can differ from run to run" in its boot
banner, corroborating the probe from the engine side.
(2) **238×3 replay** — pass^3 **0.6891** (vs 0.6933 old-epoch, 0.7059 new-epoch-1.7.0: replicated),
pass^2 0.7521, flips 64/238 = 26.9 % (band intact), cleanest window ever (0 co-tenant, 0 spill,
0 suspensions), drafter acceptance 63.7 % (in-line), wall 224 min vs 227 — the shared-head cache yields no
τ² win because 1.7.0's persistent cache already covered those heads. **pass^1 came in at 0.8109, the lowest
single draw on record** — so the pre-registered tiebreaker ran same day (`2026-11-23-pass3-171-confirm/`):
**0.8403 / 0.7731 / 0.6933, flips 64/238** — pass^3 exactly equals the old-epoch 0.6933, flips are 64 in
*both* 1.7.1 waves, but both 1.7.1 pass^1 draws sit below both 1.7.0 draws (epoch means 0.8256 vs 0.8634,
−3.8 pts ≈ 1.2 SE at n=2 per epoch). Epoch verdict as published: **no distribution-shape change (pass^2/3,
flip rates, request-level lottery all replicate); the possible 2–4 pt pass^1 dip was put to a
pre-registered n=3 tiebreaker (`2026-11-23-pass3-171-n3/`: **0.8613**, top of the 1.7.0 range) and
**closed as noise** — six draws per-epoch-side, one overlapping 0.81–0.87 band.** Epoch bookkeeping: rows before 2026-11-22T22:30Z are 1.7.0-epoch,
after are 1.7.1-epoch; the determinism corpus is now the standard ~25-min first measurement after any
engine upgrade.

## Splash 1.7.3 epoch (2026-11-27) — band-top row, no tiebreaker needed (`2026-11-27-epoch173/`)

Standard replay on the pinned 1.7.3 instance: **238 x 3, seed 300, conc 3 — 714/714 scored, 0
unscored, upstream rewards re-derived and AGREED; wall 3 h 45 m.** AGG
**0.8656 / 0.7787 / 0.7143, flips 62/238 (26.1 %)** — top of the historical band on all three
pass^k (prior bests 0.8655/0.7731/0.7059) but only +0.6-0.8 pts, claimed band-consistent, not
improved; flip rate mid-band. Domain rosters churned in opposite directions (telecom p1 0.9240
best-ever; retail p2/p3 0.6306/0.5405 worst-ever; retail p1 ties 21-replay exactly) — the rule-9
signature of lottery noise at n=50-114 with a stationary aggregate. No 1.7.1-style anomaly to
test: that dip was already closed 11-23 as noise, and the same-day Tier-1 transition probes show
1.7.1->1.7.3 quiet, so no tiebreaker was pre-registered. Window quality disclosed: not the
zero-co-tenant standard (45 co-tenant samples, max 173k tok = operator agent-session traffic,
unambiguously size-separated from the <=18.6k benchmark prompts; spill/demote/suspension deltas
recorded) — no expected reward-path effect. Evidence: `RECORD.md` + `summary.txt` in the wave dir.

To publish a row, follow the numbered rules in `bench/tau2-bench/README.md` and send a PR — see
[Community runs](leaderboard.md#community-runs--your-numbers).

### Cross-model row — unsloth/Qwen3.8-27B-GGUF:UD-Q4_K_M (2026-11-28, `2026-11-28-27b/`)

Same v1.0.1 pin and judge-free scope, 238 x **k=2** (deviation from the k=3 baselines,
disclosed), seed and concurrency unchanged: **airline 0.9100, retail 0.9054, telecom 0.8947
pass^1** (AGG mean 0.9034). **Erratum (2026-11-29):** the published deltas vs the 1.7.3 epoch
compared per-domain numbers against the epoch173 wave's **AGG p1/p2/p3 triple**
(0.8656/0.7787/0.7143) instead of its per-domain pass^1 columns (airline 0.8733 / retail
0.7703 / telecom 0.9240). Correct deltas: airline **+3.7** (band-edge), retail **+13.5**
(clears the band), telecom **−2.9** — the 27B *loses* telecom to Flash-Next. Trial-disagreement 25/238
(10.5%) vs 26.1% flips at k=3 — k=2 pairs under-count long-tail instability; treat as
provisional. Depth profile shifts: max per-call depth 16,097 tok on telecom (vs 14,403-class
for Flash-Next) — same KV headroom order. 1 airline sim unscored (`infrastructure_error`
termination). Wiring bug note: the first chain's tau2 stage died on `run_wave.sh`'s default
`TAU2_DIR=$HOME/tau2-bench` (clone lives on the bench volume); `TAU2_DIR=` override fixed it.
Summarizer quirk logged in the RECORD: upstream cross-check section KeyErrors on `pass2` for
2-trial waves; domain sections print first, distillation done per-domain.

### Cross-model row — unsloth/Inkling-2-Mini-GGUF:UD-Q4_K_M (2026-11-29, `2026-11-29-inkling/`)

Same v1.0.1 pin and judge-free scope, 238 x **k=2 x 2 replay arms** (27B-row basis). Per arm
(pass^1 / pass^2): airline 0.790/0.720 and 0.810/0.780; retail 0.885/0.838 and 0.845/0.770;
telecom 0.833/0.746 and 0.803/0.693 — **AGG pass^1 0.840 / 0.817** (238-task weighted). vs the
27B (same k=2 basis): −6 to −10 pts per domain — the mini model pays on τ² even where agbench
was at parity. vs 1.7.3 epoch173: arm1 sits band-mid, arm2 at the band-bottom edge of the
unified 0.81–0.87 pass^1 band; telecom is Inkling's weakest domain (20 and 25 disagreeing
trials of 114 vs the 27B's 14) — its pass^1→pass^2 drop, not pass^1, is the weak number.
Self-play caveat applies (the model drives its own user simulator). Instrument note: the
chain's `summarize.py` invocations omitted `--tau2-dir` (stale `$HOME` default) and printed
"no record found" in-chain; re-run with the correct dir on 2026-11-29 re-derives and AGREES
with upstream printed rewards in all six domain-arms (`summary-r1/r2.txt`). Depth profile
benign: max 26,266 tok/call (0.17× KV budget), zero suspensions.

## tau2 2026-11-30-30a (2026-11-30) — 1.7.4-era band row: pooled 0.8655/0.8787*/0.7311, pass^1 identical to the 1.7.3 top-of-band

*(note: p2 pooled = 0.7871)* Flash-Next IQ3_S, published protocol 238×3 seed 300 conc 3,
companion to the agbench-30a window (`bench/tau2-bench/results/2026-11-30-30a/RECORD.md`).

- **Band-consistent at the top:** airline 0.860/0.813/0.780, retail 0.815/0.712/0.635,
  telecom 0.901/0.825/0.772 → pooled **0.8655/0.7871/0.7311** vs the 1.7.3 row's
  0.8656/0.7787/0.7143 — pass^1 identical, pass^2/3 +0.8/+1.7 pts, inside single-wave noise.
- **Flips:** 68 attributed (user-simulator-first 56 / agent-first 12), same structure as
  every prior row; early median onset.
- **Engine:** 1.43× KV-budget residency absorbed by spill (demote +40K, restores +120K,
  suspensions 0, refusals 0); conc-3 held (b3 1,172/1,246 samples); cache hit-rate climbed
  to 0.974 as predicted for self-play re-sends; speculative accept 63.6% in-window.
- **Provenance:** `~/tau2-bench` found missing host-side; rebuilt at pinned `fc0055dc`
  unmodified before the run (pin + clean `git status` in `supervisor_pins.txt`).
