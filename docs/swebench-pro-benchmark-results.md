# SWE-bench Pro — containerised, test-oracle agent tasks

Scale AI's SWE-bench Pro (V2 public set, Apache 2.0): real enterprise-repo
issues scored by fail-to-pass + pass-to-pass verifier tests inside Docker.
Run through Harbor's `swebenchpro` adapter with the `opencode-v2` agent
against the local Splash engine (`host.docker.internal:8000`). This suite
answers one question the Resolve waves cannot: **does the model fix real
bugs in repos it has never seen, in languages beyond Python?**

## Configuration (Stages 1–4, all pins as run)

| Item | Value |
|---|---|
| Runner | Harbor **0.30.0** (PyPI, via `uv tool install harbor`) + ported sticky-mount patch — v0.30.0 `environments/base.py` still has 3 `chmod 777` sites (lines 778/802/841); port `archive/bench/terminal-bench/instrument/patches/tb-log-dirs-sticky.patch` (harbor#4469, fix PR #4510 still merge-blocked) |
| Dataset | SWE-bench Pro **V2 pinned explicitly** (HF default now loads 642 tasks, not the original 731) |
| Adapter | Harbor `swebenchpro`, language-filtered, `--task-dir` on the bench volume (droppable) |
| Agent | `opencode-v2` pinned `--ak version=2.6.6` + `opencode_config` `package: aisdk:@ai-sdk/openai-compatible` overlay (pilot-v2b fix) |
| Models | Splash **1.9.1** — Muse Glimmer 1.5 30B INT4-Q4_K (daily) and Qwen4-35B-A3B UD-Q4_K_XL (`start.sh --Qwen4 --headless` swap) |
| Runtime | OrbStack / Docker 29.8.2; `host.docker.internal` allow-listed in `start.sh` |
| Run shape | `-k 1 -n 2`, `--agent-timeout-multiplier 0.6` (1800 s cap) |
| Websearch | Stages 1–3: enabled (exit-1 noise, see below). **Stage 4+: `--ak disable_web_search=true`** |
| Scoring | Recomputed from per-trial `result.json` verifier rewards; denominator = scored set after oracle exclusions |

Local adapter fixes (recorded, not upstream): `write_test_patch_files.py`
writes `tests/test_patch.patch` from `config.json` (the adapter parses
`test_patch` but never wrote the file — oracle trial 1 scored 0.0 until
fixed, then 1.0 in 46 s). Raw trial dirs stay local/untracked; RECORDs,
gate counts and the patch port are committed.

## Stages

### Stage 0 — plumbing proof (2026-12-21)

Oracle reward **1.0** (46 s) after the two local fixes; OpenCode trial
reached splash (24 requests), 19 steps, on-target edits — ended only by
the 900 s plumbing cap. Per-trial agent timeout must be ≥1800 s.

### Stage 1 — oracle gate (2026-12-21)

20 Python tasks, oracle ×3: **60/60 completed, 53/60 at reward 1.0**
(17/20 tasks perfect). Two broken tasks excluded with recorded reasons:
`ansible-185d41` (corrupt `test_patch` at line 31) and `ansible-1c06c4`
(gold patch applies; same 3 `test_yaml_dump_iterables` tests missing on
all 3 attempts).

### Stage 2 — agent pilot (2026-12-21/22)

18 tasks (Stage 1 set minus the 2 exclusions), Muse, `opencode`
1.19.6 (Harbor's floating `opencode-ai@latest`): **18/18 reward 1.0,
393/393 tests passed** — but **18/18 trials errored with
`AgentTimeoutError`** at exactly 3000 s: every agent finished its fix in
2–7 min, then hung idle 43–48 min before the kill. Verdict: capability
on this easy single-repo subset proved; the hang (Harbor/OpenCode
process-exit, root cause: `opencode-ai@latest` frozen at 1.19.6 — filed
upstream as harbor#4992) made a scored comparison unsafe. Do not re-run
Stage 2 as-is.

### Stage 3 — scored comparison (2026-12-22)

48 tasks (Python first-50 minus the 2 broken exclusions), `opencode-v2`
2.6.6 pin restores prompt agent exit. **Muse Glimmer 46/48 (95.8%) in
106.1 min vs Qwen4 43/48 (89.6%) in 173.8 min.** Same two tasks failed
on both legs. Websearch exit-1 noise: 22 Muse + 30 Qwen4 trials ended
in `NonZeroAgentExitCodeError` despite reward 1.0 (agent attempted a Web
Search call in non-interactive mode) — measurement noise, fixed in
Stage 4 by `disable_web_search=true`.

### Stage 4 — language expansion (2026-12-23/24)

Predeclared in `bench/swebench-pro/PREP-stage4-2026-12-24.md`. Oracle
gate first: Python 43/50 (86%), JS-TS 22/30 (73.3%), Go 27/30 (90%) —
18 broken tasks excluded. Scored sets: **Python 43** (Ansible +
OpenLibrary, new tasks only), **JS-TS 22** (NodeBB), **Go 27**
(flipt-io). 92 tasks/leg, k=1, n=2, 1800 s cap, `disable_web_search=true`.

| Leg | Python | JS-TS | Go | Total |
|---|---:|---:|---:|---:|
| **Muse Glimmer 1.5 30B INT4-Q4_K** | **42/43** (97.7%) | **22/22** (100%) | **24/27** (88.9%) | **88/92 (95.7%)** |
| **Qwen4-35B-A3B UD-Q4_K_XL** | **42/43** (97.7%) | **22/22** (100%) | **22/27** (81.5%) | **86/92 (93.5%)** |

Agent medians: Python 117 s (Glimmer) vs 181 s (Qwen4); JS-TS 162 vs
295 s; Go 1,348 vs 1,782 s. Input tokens 162.2M vs 345.3M. **Every Go
failure in both legs is an `AgentTimeoutError` at exactly 1800 s**
(Glimmer 3, Qwen4 5; three tasks timed out on both) — Go separates the
models on time, not capability. Zero non-timeout exceptions in any leg:
the websearch fix worked. Full per-trial table in
`bench/swebench-pro/RECORD-stage4-2026-12-24.md`.

## Reading

- Python and JS-TS are exact ties; the only scored difference anywhere
  is Go time. k=1 only (no pass³ signal); each language subset is a
  single repo from the first-100/30 V2 ordering — a pilot, not a
  ranking. A k=3 Go-only follow-up would separate timeout luck from
  capability.
- Oracle failures cluster (NodeBB 8/30, Ansible 7/50) — the public
  set still carries broken tasks; the oracle gate is load-bearing.
- Wall estimates: Stage 4 legs ran 99 min (Glimmer Python) to 8 h
  (Qwen4 Go). First-pass image pulls dominate the oracle gate.
