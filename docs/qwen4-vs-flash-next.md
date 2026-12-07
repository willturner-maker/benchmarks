# Qwen4-35B-A3B vs Qwen3.8-Flash-Next — the model axis, side by side

**Last updated 2026-12-07.** The first model change in the series line: every row through 33a is
Qwen3.8-Flash-Next IQ3_S; 34a/34b run **unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL**. This page is
the single comparison view — the raw rows live in the RECORDs and ladder NOTEs it points to.

> **Legend** (GitHub strips CSS colors from Markdown, so deltas are color-coded with symbols):
> 🟢 improvement / Qwen4 advantage · 🔴 regression or a Flash-Next limit · 🟡 partial · ⚪ neutral.
> Bold is unchanged. §4 (walls) is deliberately NOT colored — it is a confound table, not a
> better/worse table (see the note there). A real-color version of the throughput + outcome charts
> lives in the [interactive dashboard](../dashboard.html).

**Stack continuity (what did NOT change):** splash 1.7.7, the same 56G / queue-64 / medium-effort /
32,768-thinking-budget argv, opencode 2.4.5, davinci-resolve-mcp 5.7.18, Resolve 21.2.1, the
74-tool surface, byte-identical briefs (5th consecutive zero-delta wave), the same wave driver and
seals, the same grading pipeline. The MODEL is the only changed variable — with two declared
exceptions, both disclosed: the Qwen4 ladder ran EXPANDED widths (past the sealed set, because
its KV arena is 18.4× larger), and 34a/34b ran after the caps were raised to native 1M/65,536
(post-test; the waves themselves ran under the sealed 262,144/16,384).

## 1. Engine throughput — width ladder, same harness (aggregate tok/s medians)

Both rows: splash 1.7.7, `kv_bracket_2026-11-19b.py` under `run_clean_detached.sh`, two rounds
per width, median shown. Flash-Next = the sealed 2026-12-06 ladder; Qwen4 = the expanded
2026-12-06 ladder (same engine day, model swap between).

| width | Flash-Next IQ3_S | Qwen4-35B-A3B | Δ |
|---|---|---|---|
| 1 | 361.25 | **559.0** | 🟢 **+54.7%** |
| 2 | 576.4 | 938.85 | 🟢 +62.9% |
| 3 | 708.45 | 1,145.15 | 🟢 +61.6% |
| 4 | 861.2 | 1,554.6 | 🟢 +80.5% |
| 6 | 751.55 (0.87× w4) | 1,274.15 (0.82× w4) | 🟢 +69.5% |
| 8 | 875.85 | 1,560.65 | 🟢 +78.2% |
| 12 | 870.5 | **1,593.6** ← peak | 🟢 +83.0% |
| 16 | 880.1 ← peak | 1,578.05 | 🟢 +79.3% |
| 24 | 878.25 | 1,570.2 | 🟢 +78.8% |
| 32 | 876.8 | 1,549.1 | 🟢 +76.7% |

- **Plateau w8–w32: +77–83%** (Flash-Next 870.5–880.1; Qwen4 1,549.1–1,593.6). No collapse on
  either row; the stop rule never fired.
- **Prefill: 7,394–7,463 vs 3,425–3,433 tok/s — 2.16×**, flat across all KV widths on both.
- The **w6 dip persists across the model axis** (0.82× of w4 on Qwen4, 0.87× on Flash-Next) —
  shape feature, not model-specific.
- Cold tools-prefix render: **48,240 tok / 6.89 s (~7K tok/s)** on Qwen4 vs 48,338 tok on
  Flash-Next — the 98-tok-smaller Qwen4 chat template (the model-axis fingerprint).

## 2. KV-pressure behaviour — same load, different arena

| | Flash-Next IQ3_S | Qwen4-35B-A3B |
|---|---|---|
| Resident KV arena | 155,648 tok | 🟢 **2,859,008 tok (18.4×)** |
| KV cost | (baseline) | ~11 KB/tok int8 — hybrid attention, 10 layers / 2 kv heads |
| 1.7.7 trip | 🔴 **w36 = 13.77×** (2,142,540 tok: demote +4,578 / refused +198 / oldest_wait 0.81 s) | 🟢 — (no trip) |
| Expanded widths | 🔴 fail-closed at trip (w40+ not run) | 🟢 **NO TRIP through w60 = 1.25× arena** (3,571,620 tok; 60/60 ok everywhere; spill/demote/refused/suspend all 0) |
| Ceiling | 🔴 trip (governor) | 🟢 **CENSORED at the queue-64 cap** — the queue binds before KV at ~59.5K-tok prompts (the arena is not the limit) |

**The concrete comparison:** at w36 both models carry ~2.14M in-flight tokens. Flash-Next is in
refusal territory (13.77× its arena); Qwen4 is at **0.75×** — under three-quarters of its
resident arena, zero pressure events. The Flash-Next trip history across 1.7.5→1.7.7 (14.2× →
15.29× cold → 13.77×, refusals +1,729 → +85 → +198) has **no Qwen4 counterpart** at these
widths. **Comparability rule:** x-budget units are NOT comparable across models (18.4× arena
difference) — compare absolute token loads, as above, never the x numbers.

## 3. Agentic waves — outcomes

| Wave | Model | Grader | Notes |
|---|---|---|---|
| 31a | Flash-Next | 🟢 21/21 | first fully clean grader row since 26e |
| 32a | Flash-Next | 🔴 20/21 + 1 FAIL | F1r1 zero-tool-confab/abandonment class (liveness-green) |
| 33a | Flash-Next | 🟡 20/21, adjudicated 21 PASS + 1 flag | F2 repair-ism (disclose-then-repair); echo n=1 positive (ChatML, liveness-green) |
| **34a** | **Qwen4** | 🟢 **21/21, single round** | first Qwen4 arm; full companions (hermes + tau2) |
| **34b** | **Qwen4** | 🟢 **21/21, single round** | confirmation row; zero retries either wave |

**Behavior signatures (the comparison that matters most):**

- 🟢 **Unknown-tool-name rejections: 25 / 24 / 19 (31a/32a/33a) → 0 / 0 (34a/34b).** The dash-join
  confab family that drove the opencode #65932/#65822 watch is **absent on Qwen4 in both rows**;
  the residual error class is mild (invalid-action-names on resolved tools, arg-form slips, T7
  render-schema iteration) — all self-recovered, 21/21 sessions green either model.
- 🟢 **Echo: 33a n=1 positive → 0.** Qwen4 is 0/42 across two waves and 0/48 across two pre-dispatch
  batteries — the #899 family stays closed on this model (the 33a positive was Flash-Next-specific).
- 🟢 **Zero-call fabrication: 30d class (Flash-Next era) → 0/21 both Qwen4 rows** (min tool_use_count 8).
- 🟢 **F2 repair-ism: 33a n=1 → 0 in both Qwen4 rows** (every F arm explicitly reported without repairing).
- 🟢 **T2 marker representation fork: 30d event (Flash-Next era) → silent 5 waves running.**

## 4. Walls — the corrected reading (reasoning-volume confound)

Per-trial walls from the raw `wave_results.json` (same basis, all four rows):

| Wave | p50 | sum | avg output tok/trial | **avg reasoning tok/trial** |
|---|---|---|---|---|
| 32a (Flash-Next) | **101.6 s** | 2,175 s | 4,147 | 5,459 |
| 33a (Flash-Next, companions +50%) | 156.4 s | 3,808 s | 3,761 | 5,298 |
| 34a (Qwen4) | 187.7 s | 4,705 s | 4,958 | **20,099** (max trial 50,362) |
| 34b (Qwen4) | 148.7 s | 3,087 s | 5,244 | **22,033** |

**Qwen4 thinks ~4× more per trial at the same `--default-reasoning-effort=medium` pin** (T1r1
detail: 6,818 reasoning tokens vs 533 on 32a). Output volume is ~1.3×. So the faster engine
throughput (w1 +55%, prefill 2.16×) is spent on ~4× the thinking, and per-trial walls land in
the Flash-Next band — 34b's 148.7 s sits inside 33a's companion-loaded 156.4 s, while 32a's
101.6 s remains the fastest row. **Walls here measure work volume × throughput, not model
speed** — the throughput comparison is §1, the work-volume comparison is this table.

> **Erratum:** the 34a RECORD's "fastest wave walls in the series" claim does NOT hold against
> 32a's raw walls (101.6 s p50). The claim conflated throughput with wall. An erratum is appended
> to `RECORD-agbench-34a-2026-12-06.md`; the suite-doc row is corrected in place. (Found during
> the 2026-12-07 site review; raw-data check, not memory.)

## 5. Companions (34a only — declared sim × agent confound)

| Suite | 33a (Flash-Next) | 34a (Qwen4) |
|---|---|---|
| hermes tool-loop gate | ⚪ 0.80 / 0.80 (defaults/greedy) | ⚪ 0.80 / 0.85 (defaults band-normal, greedy +1; always-fail {05, 08, 17}) |
| τ²-bench (238×3 = 714 sims) | ⚪ pooled 0.8516 / 0.7577 / 0.6891 | 🟡 pooled **0.8571 / 0.7731 / 0.7143** — a touch above the Flash-Next band |

τ² caveat (standing): the 34a **user simulator also ran on Qwen4** — the sim × agent confound is
declared, not a clean model-vs-model delta. Flip triage moved user-first 110 → 75, agent-first
24 → 1 (the agent-first class all but vanishes on Qwen4).

## 6. Where the raw rows live

- Wave RECORDs: `bench/resolve-agentic/RECORD-agbench-34a-2026-12-06.md`,
  `RECORD-agbench-34b-2026-12-06.md` (34a carries the walls erratum); Flash-Next rows 31a/32a/33a
  alongside them.
- Engine ladders: `bench/splash-concurrency/results/splash-1.7.7-2026-12-06-ladder/NOTE.txt`
  (Flash-Next) and `.../splash-1.7.7-2026-12-06-ladder-qwen4/NOTE.txt` (Qwen4) — both committed;
  data dirs stay untracked per housekeeping.
- Suite docs: `docs/splash-engine-benchmark-results.md` (the 1.7.5→1.7.7 + Qwen4 ladder sections),
  `docs/resolve-agentic-benchmark-results.md` (the 34a/34b rows).
- Machine-readable: `leaderboard/results.json` → `suites.splash_engine` (16 rows, last five are
  the 1.7.4→1.7.7 + Qwen4 ladders with exact per-width medians).