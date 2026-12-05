# RECORD — tau2 judge-free replay 2026-12-06-33a (Flash-Next IQ3_S, wave-companion leg)

Companion leg of the agbench-33a window (same engine instance, Splash 1.7.6, supervisor pins
in `supervisor_pins.txt`). 33a published grader 20/21, operator-adjudicated 21 PASS + 1 flag —
see `bench/resolve-agentic/RECORD-agbench-33a-2026-12-06.md`.

- Protocol: 238 judge-free tasks x 3 trials (714 sims), seed 300, conc 3, temp 0, pinned tag
  `v1.0.1` = `fc0055dc4e0a316c3f83133267fbd6faaa770992` (clone present this window, venv green).
  `TAU2_TRIALS=3` set at dispatch (30c protocol gotcha applied) — single clean pass, no resume.
- Window: airline 16:55->17:52Z, retail ->18:38Z, telecom ->20:28Z (all exit=0). 3.5 h; ran
  concurrently with the 21-trial Resolve wave + hermes gate in the same engine window
  (30a/30c companion precedent).
- Echo-fault watch (#899 family): guard not active on this leg (litellm -> engine direct), but
  the fault's predicate (big tools block + tool-history) is absent on the tau2 surface (max
  prompt 17,373 tok = 0.092x KV budget); no echo symptoms: 714/714 scored clean, all domains
  re-derive AGREE.

## Scores (714 sims, 714 scored, 0 unscored, 0 infrastructure_error)

| domain | pass^1 | pass^2 | pass^3 | both-pass | disagree | all-fail |
|---|---|---|---|---|---|---|
| airline (50)   | 0.860 | 0.800 | 0.760 | 38 | 9  | 3 |
| retail (74)    | 0.784 | 0.649 | 0.554 | 41 | 30 | 3 |
| telecom (114)  | 0.892 | 0.810 | 0.746 | 85 | 28 | 1 |

Pooled: **pass^1 0.8516 / pass^2 0.7577 / pass^3 0.6891** — pass^1 inside the pin-line band
(30a 0.8655, 30c 0.8501). Retail remains the noisiest split (30/74 trials-disagree ~ 41%), and
its pass^3 0.554 is a recovery from 30c's 0.500 outlier. termination census: user_stop 341 +
max_steps 1 (telecom) — nominal. Upstream printed rewards re-derived and AGREE per domain.

## Flip attribution (rule 3; `flip_triage.json`, local artifact)

134 attributed flips (trial pairs, all pairs over 3 trials): **user-simulator-first 110 vs
agent-first 24**, len-only 0, median onset early (airline 0.08, retail 0.05, telecom 0.02) —
same user-simulator-dominant structure as 30c (98 vs 34) and 30a (56 vs 12). Seeds per trial
differ by design, so pass^k samples a fresh user simulator per trial; engine-nondeterminism
share needs a same-seed repeat, not this table.

## Engine telemetry over the wave

1,278 samples / 213 min: all 3,792 benchmark request-samples `kv_mode=resident` (concurrency
histogram peaks at 3/3: 1,191 samples); co-tenant 401 samples (the Resolve wave + hermes +
operator turns — spill 278 of those, 1.7.6 active-KV profile, max co-tenant prompt 186,016 tok);
pages_active max 6,297 = 1.29x KV budget; lifetime-window deltas over the leg: spill_moves
32,126 / kv_demotions 17,907 / suspensions 136 — all attributable to the interleaved wave/hermes
traffic (tau2's own calls stayed resident), admission peaks waiting_memory 1 /
held_behind_refusal 3 — no material refusals. Zero engine-side tool-call rejections on the wave
census (0 invalid_arguments, 0 cut).
