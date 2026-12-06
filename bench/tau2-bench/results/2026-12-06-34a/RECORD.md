# RECORD — tau2 judge-free replay 2026-12-06-34a (Qwen4-35B-A3B UD-Q4_K_XL, wave-companion leg)

Companion leg of the agbench-34a window (same engine instance — Splash 1.7.7 with the Qwen4
swap, pins in `supervisor_pins.txt`). 34a published grader 21/21 single round — FIRST Qwen4
arm; see `bench/resolve-agentic/RECORD-agbench-34a-2026-12-06.md`.

- Protocol: 238 judge-free tasks x 3 trials (714 sims), seed 300, conc 3, temp 0, pinned tag
  `v1.0.1` = `fc0055dc4e0a316c3f83133267fbd6faaa770992` (clone present this window).
  `TAU2_TRIALS=3` set at dispatch (30c protocol gotcha applied) — single clean pass, no resume.
  `TAU2_MODEL=openai/unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL`.
- Window: airline 01:34->02:00Z, retail ->02:26Z, telecom ->03:18Z (all exit=0). 104 min; ran
  concurrently with the 21-trial Resolve wave + hermes gate in the same engine window
  (30a/30c/33a companion precedent).
- **Declared confound (34a-specific)**: `--user-llm` is the same model as the agent, so on this
  row BOTH the task simulator and the agent are Qwen4. pass^k stays internally comparable;
  cross-row deltas vs the Flash-Next pairs confound model-agent x model-simulator.
- Echo-fault watch (#899 family): guard not active on this leg (litellm -> engine direct); the
  pre-dispatch Qwen4 echo battery was 0/24 and the wave census 0/21 — no echo symptoms anywhere;
  714/714 scored clean, all domains re-derive AGREE.

## Scores (714 sims, 714 scored, 0 unscored, 0 infrastructure_error)

| domain | pass^1 | pass^2 | pass^3 | both-pass | disagree | all-fail |
|---|---|---|---|---|---|---|
| airline (50)   | 0.840 | 0.767 | 0.720 | 36 | 11 | 3 |
| retail (74)    | 0.757 | 0.617 | 0.527 | 39 | 31 | 4 |
| telecom (114)  | 0.930 | 0.877 | 0.833 | 95 | 18 | 1 |

Pooled: **pass^1 0.8571 / pass^2 0.7731 / pass^3 0.7143** — pass^1 a touch above the
Flash-Next band (30a 0.8655, 30c 0.8501, 33a 0.8516); retail remains the noisiest split
(31/74 trials-disagree ~ 42%, same shape as 33a's 30/74). termination census: user_stop 714 —
nominal (zero max_steps). Upstream printed rewards re-derived and AGREE per domain.

## Flip attribution (rule 3; `flip_triage.json`, local artifact per the 33a precedent)

76 attributed flips (adjacent trial pairs over 3 trials): **user-simulator-first 75 vs
agent-first 1**, len-only 0, median onset early (airline 0.03, retail 0.05, telecom 0.01) —
the agent-first class ALL BUT VANISHES vs 33a (110 vs 24) and 30c (98 vs 34); components that
flipped: DB 54 / ENV_ASSERTION 22. Seeds per trial differ by design, so pass^k samples a fresh
user simulator per trial; engine-nondeterminism share needs a same-seed repeat, not this table.

## Engine telemetry over the wave

627 samples / 104 min: all 1,828 benchmark request-samples `kv_mode=resident` (concurrency
histogram peaks at 3/3: 566 samples); co-tenant 449 samples (the Resolve wave + hermes +
operator turns — max co-tenant prompt 130,033 tok); pages_active max 5,381 = 1.11x KV budget;
**spill_moves delta 0**; kv_demotions +4,325 / restores +6,396 — Qwen4's KV management is
ACTIVE at these loads (model-axis marker; counters NOT comparable across the model line);
cache hit_rate 0.9994 lifetime; admission peaks waiting 3 / waiting_concurrency 3 /
held_behind_refusal 0 / suspensions 0 — no material refusals.