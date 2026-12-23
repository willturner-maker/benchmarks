# SWE-bench Pro Stage 3 — scored comparison RECORD (2026-12-22)

**Verdict: Muse Glimmer wins this subset on both axes — higher resolved rate
(46/48, 95.8%) and ~1.6× faster (106 min vs 174 min) than Qwen4 (43/48, 89.6%)**
on the same 48-task Ansible-only Python subset, same `opencode-v2` 2.6.6 agent,
same Harbor 0.30.0 harness. Caveat: first-50 V2 ordering is Ansible-heavy and
tractable (Stage 2 already showed 18/18 on this family), so discrimination is
limited — this is a pilot-scale comparison, not a general SWE-bench Pro ranking.

## Provenance

- Detached runner `stage3-runner-2026-12-22.sh` (Scratch), launched 11:35 PST
  2026-12-22: Muse leg → `start.sh --Qwen4 --headless` swap → Qwen4 leg →
  trap swap-back to Muse default. Both legs completed; engine back on Muse.
- Dataset: `datasets/swebenchpro-stage3` (50 tasks, `--language python --limit 50`,
  first-20 verified identical to gate20; `write_test_patch_files.py` applied
  50/50). Exclusions via `--exclude-task-name`: `ansible-185d41` + `ansible-1c06c4`
  (oracle-confirmed broken, re-verified 0/3 on regeneration — see PILOT-SCOPE
  Stage 3 prep entry). **Scored set: 48 tasks.**
- Agent: `opencode-v2` pinned `--ak version=2.6.6` + `base_url` +
  `opencode_config` `package: aisdk:@ai-sdk/openai-compatible` overlay (pilot-v2b
  fix). `-k 1 -n 2`, `--agent-timeout-multiplier 0.6` (1800 s cap).
- Raw results (local/untracked): `jobs/stage3-muse-2026-12-22/2026-12-22__11-35-31/`,
  `jobs/stage3-qwen4-2026-12-22/2026-12-22__13-21-57/`; engine status snapshots in
  `jobs/stage3-runner-logs/`.

## Results (recomputed from per-trial `result.json` verifier rewards; denominator 48)

Harbor's own eval `mean` undercounts (0.9565 Muse / 0.9189 Qwen4) because its
eval set drops some exception trials; the table below counts every trial.

| leg | resolved | wall | agent median | agent mean | input tok | cached | output tok |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Muse Glimmer 1.5 30B INT4-Q4_K** | **46/48 (95.8%)** | 106.1 min | 1.6 min | 2.1 min | 54,217,700 | 52,821,696 | 269,679 |
| **Qwen4-35B-A3B UD-Q4_K_XL** | **43/48 (89.6%)** | 173.8 min | 3.2 min | 5.1 min | 129,742,653 | 127,715,104 | 493,173 |

- Same two tasks failed on both legs: `ansible-984216`, `ansible-a20a52`
  (reward 0.0; clean on one leg, websearch-exit-1 on the other) — consistent
  task difficulty, not model-specific luck.
- Qwen4-only losses: `ansible-935528` (1800 s timeout, the only timeout in
  Stage 3), `ansible-0ea40e` (unscored — websearch error classified as
  `AgentAuthenticationError`), `ansible-a7d2a4` (unscored — install-time DNS
  failure `raw.githubusercontent.com` during nvm bootstrap, transient).

## Instrumentation finding: websearch exit-1 noise

22 Muse + 30 Qwen4 trials end in `NonZeroAgentExitCodeError` (exit 1) despite
finishing their work and scoring reward 1.0. The agent output's last event is
`{"type":"error","message":"Cancelled a request for input this run cannot answer:
Web Search"}` — the agent attempted a Web Search call in non-interactive mode.
The verifier still runs and scores correctly in all but 2 cases, so this is
measurement noise, not the Stage 2 hang (agents now exit promptly; Muse max
agent_execution 7.1 min). **Fix for future runs:** `--ak disable_web_search=true`
(opencode-v2 supports it; requires ≥2.0.29 — satisfied by the 2.6.6 pin).

## Go / no-go (Stage 3 scope)

Stage 2's go/no-go was NOT passed on clean finishes (0/18, all timeouts).
Stage 3 on `opencode-v2` restores prompt agent exit; remaining "errored"
trials are the websearch exit-1 artifact above. The scored comparison itself
is valid: both legs ran the identical 48-task set under identical harness
settings, differing only in served model. Next steps are a decision, not a
gate: expand beyond the Ansible-heavy first-50 (language expansion / larger
Python subset) only if a harder discrimination signal is wanted.
