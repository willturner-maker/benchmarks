# RECORD — tool-loop gate 2026-12-06-33a (Flash-Next IQ3_S, wave-companion leg)

Same-window companion to agbench-33a (same engine instance, same pins: opencode 2.4.5 host,
Splash 1.7.6, model ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF IQ3_S).

- Instrument: `vcruz305/hermes-agentic-bench` @ pinned `6dc6f0e570850c196c8bda6e5e1f8ad5f7082910`
  (rev captured in `supervisor_pins.txt`; clone + venv present this window, no rebuild needed).
- Dispatch: `run_gate.sh results/2026-12-06-33a` (defaults + greedy passes, absolute-wave-dir
  fix in place), 08:55-08:57 local — ran concurrently with the Resolve wave opening.

## Scores

| pass | pass_rate | mean_tools | hit_cap | parse_fail | dup | llm_calls | tool_calls | stub_pct |
|---|---|---|---|---|---|---|---|---|
| defaults | 16/20 = 0.80 | 2.05 | 1 | 0 | 0 | 57 | 41 | 24 |
| greedy   | 16/20 = 0.80 | 2.00 | 1 | 0 | 0 | 57 | 40 | 28 |

- always-fail set unchanged across the pin line: 03_missing_then_adapt, 06_chain_search_read,
  16_perm_denied_no_loop, 17_mkdir_then_write — same four as 30a/30c (loop-pathology axes, not
  capability). No new pathology signatures (no dup-call loops, no parse failures).
- Pair inside the pin-line band: 30a 0.75/0.75, 30c 0.85/0.80, 33a 0.80/0.80.
- harness reports all re-derived clean: True (`flatten + re-derive` pass over both gate JSONs).

No engine-side anomalies attributed to this leg: 40 sessions, latency max 18.85 s (defaults)
consistent with a shared-engine window.
