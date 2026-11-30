# RECORD — tool-loop gate 2026-11-30-30a (Flash-Next IQ3_S, wave-companion leg)

Same-window companion to agbench-30a (same engine instance, same pins).

- Instrument: `vcruz305/hermes-agentic-bench` @ pinned `6dc6f0e570850c196c8bda6e5e1f8ad5f7082910`
  (git rev-parse captured in `supervisor_pins.txt` pre-run). NOTE: `~/hermes-agentic-bench` was
  found MISSING at run time (host-side cleanup; first run attempt failed with `cd: No such file
  or directory` — recorded in `gate-defaults-20261130T091306.log`); the clone+venv were REBUILT
  per the README repro recipe at the same pin before the published runs.
- Wrapper fix (ours): `run_gate.sh` now absolutizes `WAVE` — the gate subshell `cd`s to the
  upstream dir, so relative `--output` paths failed with FileNotFoundError (second failed
  attempt logged). Previous published rows were evidently dispatched with absolute wave dirs.
- Engine stack: Splash 1.7.4 pinned argv, model ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF:IQ3_S;
  pins captured pre/post (`status_before/after.json`).
- Passes: harness defaults (temp 0.6/top_p 0.95/top_k 64) and greedy (temp 0).

## Numbers (summarize.py)

| pass | n_pass | pass_rate | mean_tools | hit_cap | stub_pct |
|---|---|---|---|---|---|
| defaults | 15 | 0.75 | 2.65 | 1 | 25 |
| greedy   | 15 | 0.75 | 2.95 | 0 | 32 |

median_pass_rate 0.75 both passes; "harness reports all re-derived clean: True".

Comparison of record: 2026-11-27 row greedy median_pass_rate 0.7 (14/20, hit_cap 1). This row
0.75/0.75 sits on the same line, n=1 per row — episodic not epoch.
