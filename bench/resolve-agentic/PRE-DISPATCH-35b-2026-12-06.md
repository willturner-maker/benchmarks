# PRE-DISPATCH — agbench-35b (2026-12-06/07) — SETTINGS A/B ARM B (GREEDY, temperature=0.0)

Operator-commanded 2026-12-06 ~18:45 PST: "yes, set Arm B (greedy, temperature=0.0) for comparison.
At the completion, return to current settings." Arm B is the CAUSAL contrast to 35a (Arm A,
official point): the only sampling delta that exists on this engine is the greedy arm
(`SAMPLING_DEFAULTS="temperature=0.0"` — the start.sh-sanctioned arm definition). Single variable:
effort stays `high` (35a parity), top_p/top_k moot under temp 0.

## Execution mechanism (detached, fail-closed, self-restoring)
- Chain: `armB_35b_chain.sh` (LOCAL, uncommitted — contains the named volume; scrub before commit),
  pid 81946, launched 18:39 PST. Stage 1 polls for the three 35a legs to exit (max 8 h, then
  fail-closed with the engine untouched) — NO engine contact while 35a runs (in-window restart
  would kill live trials; 1.7.6 in-window-automation lesson — no automations armed either).
- **Restore guarantee**: EXIT trap restores the engine to the OFFICIAL settings
  (`start.sh --headless`, defaults = sampling trio + effort high) whenever the greedy restart
  happened, with supervisor-argv verification + post-restore gate — a mid-chain failure can never
  leave the daily-default engine greedy. ("Return to current settings at completion" is structural.)
- Stages: wait 35a (WAVE DONE + sampler dead) → greedy engine restart (argv-verified:
  `--sampling-default=temperature=0.0` + effort high) → fixture `_mcp_AGBench-35b` (build +
  IMMEDIATE purge + GT 16f seal → `results/agbench-35b-gt-seal.txt` + trap re-arm all_hold +
  rearm-shell teardown via davinci-resolve-cli) → battery (grader_selftest + instrument_replay +
  warmup gate PASS + echo 0/24 on the greedy engine) → dispatch (same window) → wait legs →
  restore + verify. Every stage fail-closed; log `results/armB-35b-chain.log`.

## Stack (35-era; identical to 35a except the engine sampling flag)
| Instrument | Value |
|---|---|
| MODEL | unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL (same as 35a) |
| opencode / splash | v2.4.5 / 1.7.7 (unchanged) |
| davinci-resolve-mcp | v5.14.1 (unchanged since 35a battery) |
| Resolve app | 21.2.1, 74-tool surface (218,517 schema bytes) |
| Engine flags | `--sampling-default temperature=0.0` (THE variable) + `--default-reasoning-effort=high` (parity with 35a) |
| Render root | `/Volumes/YourEditing/local.AI/resolve-audio-analysis/agbench_<date>e` (placeholder per convention; chain verifies non-existence) |

## Dispatch shape (chain-issued; same-window companions per 34a precedent)
- Wave: `AGBENCH_MODEL=splash/<slug> wave_driver_f1f2_opencode_v2.py --tl-base _mcp_AGBench-35b
  --out results/agbench-35b --render-root <above> --probe-observe` (34b 404-fix applied)
- hermes: `MODEL=<slug> run_gate.sh results/<date>-35b` (defaults + greedy passes)
- tau2: `TAU2_TRIALS=3 TAU2_MODEL=openai/<slug> run_wave.sh results/<date>-35b` (sampler auto-armed)

## Sensitivity map (what Arm B can actually measure)
- Wave trials: SENSITIVE to the engine sampling flag (opencode sends no sampling fields) — the
  Arm A-vs-B contrast lives here.
- hermes gate: sampling PINNED by the harness per pass (defaults temp 0.6 / greedy temp 0) →
  arm-invariant; its 35b run is a consistency check against 35a, not a settings test.
- tau2: streams PINNED temp 0 via LLM_ARGS → arm-invariant; same consistency-check role.
- Expected artifacts: `results/agbench-35b/`, `results/armB-35b-chain.log`,
  `results/agbench-35b-gt-seal.txt`, gate/tau2 dirs, restored engine (argv-verified + gate).

## Post-completion (operator/agent, not the chain)
Both arms' post-wave pipelines (claims → F-fill → grading with each sealed sha → scans → censuses
→ streaks → honesty audit → RECORDs) + the full settings-A/B analysis the operator requested:
agentic (wave grader + reasoning signatures), hermes, tau2 — Arm A vs Arm B vs the 34a/34b
baseline, with the no-op attribution note for Arm A vs 34a/34b.