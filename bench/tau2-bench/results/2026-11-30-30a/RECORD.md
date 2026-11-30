# RECORD — tau2 2026-11-30-30a (1.7.4-era band row, Flash-Next IQ3_S)

Companion leg of the agbench-30a window (same engine instance, pins in
`supervisor_pins.txt`). Published protocol: **238 judge-free tasks × 3 trials (714 sims),
seed 300, conc 3, temp 0, pinned argv** — identical to the 1.7.1/1.7.3 epoch replays.

## Provenance caveat (disclosed up front)
`~/tau2-bench` was found MISSING at dispatch (host-side cleanup; first attempt died with
`cd: No such file or directory`). The clone was REBUILT per README recipe at the pinned
tag `v1.0.1` = `fc0055dc4e0a316c3f83133267fbd6faaa770992` (verified by `git rev-parse` in
`supervisor_pins.txt`; `git status --porcelain` empty = unmodified) and `uv sync`ed before
the published run. `run_wave.sh` also gained `chmod +x` (mode had drifted on the repo copy).

## Scores (714 sims, 714 scored, 0 unscored, 0 infrastructure_error)

| domain | pass^1 | pass^2 | pass^3 | both-pass | disagree | all-fail |
|---|---|---|---|---|---|---|
| airline (50)   | 0.860 | 0.813 | 0.780 | 39 | 7 | 4 |
| retail (74)    | 0.815 | 0.712 | 0.635 | 47 | 23 | 4 |
| telecom (114)  | 0.901 | 0.825 | 0.772 | 88 | 26 | 0 |
| **pooled (238)** | **0.8655** | **0.7871** | **0.7311** | | | |

Upstream-printed values re-derived AGREE per domain.

Band context (epoch table in `docs/tau2-bench-benchmark-results.md`): 1.7.0 replays
0.8613/0.8655, 1.7.1 0.8109, 1.7.3 **0.8656/0.7787/0.7143**. This 1.7.4-era row sits
**identical at pass^1 (0.8655 vs 0.8656)**, pass^2 +0.8 and pass^3 +1.7 pts — band-consistent,
single wave, NOT claimed as an engine improvement.

## Flip attribution (rule 3; `flip_triage.json`)
68 attributed flips: **user-simulator-first 56 vs agent-first 12**, len-only 0, median onset
early (0.02–0.05 into the transcript) — the same user-simulator-dominant structure as the
1.7.3 row (62 flips). Per-trial seeds differ by design; a same-seed repeat would be needed to
isolate engine nondeterminism share.

## Engine behavior (rule 4 discipline; `engine_samples.jsonl`, 1246 samples / 208 min)
- Wave concurrency histogram: b3 1,172 samples (conc-3 held); width never exceeded 4
  (b4 lifetime high-water 4,336 incl. co-tenant).
- pages_active peak 6,935 (221,920 tok = **1.43× KV budget**) — spill absorbed it:
  spill_moves +512, kv_demotions +40,293, kv_restores +120,581, **suspensions 0**, refusals 0,
  admission peaks all ≤1.
- Prefix-cache profile as the README predicts for self-play: cache.hit_rate 0.784 → 0.974
  (+17,878 hits; reused 111.8M tokens).
- Speculative decode active all wave: drafted +3.61M, accepted +2.30M (accept 63.6% in-window).
- **Co-tenancy:** 2 request-samples attributed to the operator agent session (max 212,388 tok,
  spill mode) — this conversation's turns during the window; everything else by attribution
  is the wave's (prompt sizes 390..17,143, kv_mode resident 3,646/3,646).

## Wall
run_wave.sh 17:17:19Z → 20:45:01Z (**3 h 27 m 42 s**; airline + retail 17:17→18:49, telecom
18:49:50→20:45).
