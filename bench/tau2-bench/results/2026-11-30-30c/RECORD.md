# RECORD — tau2 judge-free replay 2026-11-30-30c (Flash-Next IQ3_S, wave-companion leg)

Companion leg of the agbench-30c window (same engine instance `2d98e12f01b18009`, Splash 1.7.4
pinned argv, pins in `supervisor_pins.txt`). 30c published 18/18 measured PASS + 3 env-lost
UNMEASURABLE — see `bench/resolve-agentic/RECORD-agbench-30b-2026-11-30c.md`.

- Protocol: 238 judge-free tasks x 3 trials (714 sims), seed 300, conc 3, temp 0, pinned tag
  `v1.0.1` = `fc0055dc4e0a316c3f83133267fbd6faaa770992` (clone present this window, venv green).
- **Protocol deviation (disclosed):** the first dispatch ran the runner DEFAULT of 2 trials
  (476 sims, `wave.log` 07:14-09:30Z); caught post-summarize vs the sealed 3-trial protocol and
  backfilled trial 3 via `TAU2_TRIALS=3 TAU2_RESUME=1` into the same sim files
  (`-wave-trial3.log`, 09:36-10:46Z, resume added exactly 50/74/114 sims). Final state: complete
  238x3 = 714 sims, all scored, 0 unscored, 0 infrastructure_error.
- #899 echo-fault watch: guard census not active on this leg (litellm -> engine direct), but the
  fault's predicate (big tools block + tool-history) is absent on the tau2 surface (max prompt
  16,411 tok = 0.105x KV budget); no echo symptoms: 714/714 scored clean, both passes re-derive
  AGREE per domain.

## Scores (714 sims, 714 scored, 0 unscored, 0 infrastructure_error)

| domain | pass^1 | pass^2 | pass^3 | all-pass | disagree | all-fail |
|---|---|---|---|---|---|---|
| airline (50)   | 0.893 | 0.853 | 0.820 | 41 | 6  | 3 |
| retail (74)    | 0.766 | 0.613 | 0.500 | 37 | 34 | 3 |
| telecom (114)  | 0.886 | 0.810 | 0.754 | 86 | 26 | 2 |
| **pooled (238)** | **0.8501** | **0.7577** | **0.6891** | | | |

Upstream-printed values re-derived AGREE per domain.

vs the same-instance neighbor 30a (0.8655/0.7871/0.7311): pooled -1.5 / -2.9 / -4.2 pts. Band
context (epoch table in `docs/tau2-bench-benchmark-results.md`): pass^1 0.850 sits at the low
edge of the 0.861-0.866 epoch band; pass^3 0.689 is below the 0.714-0.731 band, driven by
retail pass^3 0.500 (vs 0.635 in 30a) where 34/74 tasks split across trials — variance-dominated
domain, n=1 wave. NOT claimed as an engine regression; single-wave movement inside a
high-dispersion instrument.

## Flip attribution (rule 3; `flip_triage.json`, local artifact)

132 attributed flips (trial pairs, >=3 trials): **user-simulator-first 98 vs agent-first 34**,
len-only 0, median onset early (airline 0.07, retail 0.05, telecom 0.02) — same
user-simulator-dominant structure as the 30a wave (56 vs 12 at its pair set). Seeds per trial
differ by design, so pass^k samples a fresh user simulator per trial; engine-nondeterminism
share needs a same-seed repeat, not this table.

## Engine telemetry over the wave

815 samples / 136 min main leg (+ backfill leg sampled separately): all 2,393 benchmark
request-samples `kv_mode=resident`, 0 suspensions, concurrency histogram dominated by 3/3
(771 samples), pages_active max 0.98x KV budget, spill_moves delta 1,342 / kv_demotions 7,158
(disk tier cycling, no benchmark impact), co-tenant samples 7 (own summarize/sampler traffic).
