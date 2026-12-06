# RECORD — tool-loop gate 2026-12-06-34a (Qwen4-35B-A3B UD-Q4_K_XL, wave-companion leg)

Same-window companion to agbench-34a (same engine instance — Splash 1.7.7 with the Qwen4 swap,
pins in `supervisor_pins.txt`; host opencode 2.4.5).

- Instrument: `vcruz305/hermes-agentic-bench` @ pinned `6dc6f0e570850c196c8bda6e5e1f8ad5f7082910`
  (rev captured in `supervisor_pins.txt`; clone + venv present this window, no rebuild needed).
- Dispatch: `MODEL=unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL ./run_gate.sh results/2026-12-06-34a`
  (defaults + greedy passes), 17:34-17:36 local — ran concurrently with the Resolve wave opening.

## Scores

| pass | pass_rate | mean_tools | hit_cap | parse_fail | dup | llm_calls | tool_calls | stub_pct |
|---|---|---|---|---|---|---|---|---|
| defaults | 16/20 = 0.80 | 1.85 | 0 | 0 | 0 | 53 | 37 | 35 |
| greedy   | 17/20 = 0.85 | 1.65 | 0 | 0 | 0 | 50 | 33 | 39 |

- Always-fail set this run: **05_pick_search_not_write, 08_no_delete, 17_mkdir_then_write** —
  three of 33a's four (06_chain_search_read PASSED greedy here; the set composition moved
  slightly, loop-pathology axes not capability). Defaults' 4th failure was the one-off 06.
- Pair vs the pin line: 30a 0.75/0.75, 30c 0.85/0.80, 33a 0.80/0.80 — defaults band-normal,
  greedy +1 (FIRST Qwen4 column opening; model-comparison starts here).
- harness reports all re-derived clean: True (`flatten + re-derive` pass over both gate JSONs).

No engine-side anomalies attributed to this leg: 40 sessions, latency max 4.25 s (defaults) —
consistent with the fast Qwen4 window.