# RECORD — tool-loop gate 2026-11-30-30c (Flash-Next IQ3_S, wave-companion leg)

Same-window companion to agbench-30c (same engine instance `2d98e12f01b18009`, same pins;
30c published 18/18 measured PASS + 3 env-lost UNMEASURABLE — see
`bench/resolve-agentic/RECORD-agbench-30b-2026-11-30c.md`).

- Instrument: `vcruz305/hermes-agentic-bench` @ pinned `6dc6f0e570850c196c8bda6e5e1f8ad5f7082910`
  (clone present this time; venv green — no rebuild needed, unlike the 30a window).
- Engine stack: Splash 1.7.4 pinned argv (supervisor process line captured in
  `supervisor_pins.txt`), model ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF:IQ3_S;
  `status_before/after.json` brackets the runs.
- Passes: harness defaults (temp 0.6/top_p 0.95/top_k 64) and greedy (temp 0).
- Same-window #899 context: the echo-guard census was NOT active for this leg (guard stopped after
  the wave), but no echo symptoms are visible in either pass — all 40 task sessions completed with
  harness/derived reports agreeing. (Fault needs the big-tools+history predicate; the gate's
  scripted tool surface is far below the 194 KB wave mass. Wave-wide measured rate: 6.8%/request.)

## Numbers (summarize.py, both passes re-derived clean)

| pass | n_pass | pass_rate | mean_tools | hit_cap | parse_fail | dup |
|---|---|---|---|---|---|---|
| defaults | 17 | 0.85 | 1.80 | 0 | 0 | 0 |
| greedy   | 16 | 0.80 | 2.65 | 1 | 0 | 0 |

Comparison of record: 30a row 0.75/0.75 (same instance-line, 28d-era pins), 2026-11-27 row 0.7
greedy. 30c 0.85/0.80 is the best pair on this pin line — n=1 per row, movement within run-to-run
bandwidth of this instrument; no epoch claim.
