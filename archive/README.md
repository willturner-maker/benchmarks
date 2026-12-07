# Archive

Material from **before 2026-11-29** — the era before the Splash 1.7.4+ model-axis work
(Qwen3.8-Flash-Next vs Inkling-2-mini, then Qwen4-35B-A3B). Moved here 2026-12-07 so the
front door (`README.md`, `index.html`) presents only the current model-comparison series.
Everything here is git-tracked (full history preserved) and nothing is deleted.

These are **not runnable suites** and are not re-run against current builds. Active suites
live under [`../bench/`](../bench/): `resolve-agentic`, `splash-concurrency`, `tau2-bench`,
`tool-loop-gate`, `bfcl`, `visual-venv`.

## What's here

| Path | Era | What it was |
|---|---|---|
| `reports/` | 2026-11-03 → 11-22 | 25 self-contained HTML scorecards (Splash 1.6.0/1.7.0, MCP 4.18–5.3, the pre-model-axis agentic + concurrency + tau2-1.x + tool-loop-gate + visual-venv + Blender runs). Still served on Pages at the **new** path `…/benchmarks/archive/reports/<name>.html`; the old `…/reports/<name>.html` URLs 404. |
| `bench/terminal-bench/` | → 2026-11-27 | The harbor / Terminal-Bench comparison track — **retired 2026-11-27** (horizons bind before capability at ~125 tok/s; 0/57 k=1 had no discriminating power). Re-entry rule in its README. |
| `bench/clean-run-2026-11-13/` | 2026-11-13 | First standalone clean-window driver (`run_clean.py`). Superseded by `bench/splash-concurrency/run_clean_detached.sh`. |
| `bench/clean-run-2026-11-17/` | 2026-11-17 | Effort-probe / verify-rows clean-window scripts. |
| `bench/effort-ab-2026-11-17/` | 2026-11-17 | The effort A/B (xhigh vs medium) experiment fixtures + probes. **NOTE:** this dir was also the de-facto `LOGDIR` for `build_fixture_effort_ab.py` / `purge_fixture_archives.py` (imported at `build_fixture_effort_ab.py:43`, `LOGDIR = BENCH / "effort-ab-2026-11-17"`). Those scripts are ACTIVE and still point there, so the next wave's purge step will `mkdir` a zombie `bench/effort-ab-2026-11-17/` unless `LOGDIR` is repointed — flagged to the operator, deliberately NOT changed here (it is an active-script behavior decision, not part of the archive move). |
| `bench/resolve-ram-coexistence/` | 2026-11 | Resolve RAM-coexistence measurements. |
| `bench/splash-quant-memory/` | 2026-11 | Splash quantization memory probes. |
| `bench/blender-benchmark/` | → 2026-11-18 | Blender Cycles render-throughput suite (one-off; finals 2026-11-18). Not part of the model-comparison axis. |
| `concurrency-scaling-test.md` | 2026-09 | The never-run concurrency design spec the Splash ladder later implemented (pre-existing archive member). |

## Old → new path map (for citations in historical docs/RECORDs)

Historical write-ups and wave RECORDs keep their original paths by design (they are history).
Where one cites a path below, resolve it through this map:

- `reports/<name>.html` → `archive/reports/<name>.html`
- `bench/terminal-bench/…` → `archive/bench/terminal-bench/…`
- `bench/clean-run-2026-11-13/…` → `archive/bench/clean-run-2026-11-13/…`
- `bench/clean-run-2026-11-17/…` → `archive/bench/clean-run-2026-11-17/…`
- `bench/effort-ab-2026-11-17/…` → `archive/bench/effort-ab-2026-11-17/…`
- `bench/resolve-ram-coexistence/…` → `archive/bench/resolve-ram-coexistence/…`
- `bench/splash-quant-memory/…` → `archive/bench/splash-quant-memory/…`
- `bench/blender-benchmark/…` → `archive/bench/blender-benchmark/…`

The live standings (`docs/leaderboard.md`, `leaderboard/results.json`) and the front door
(`README.md`, `index.html`) were updated to the new paths at move time.