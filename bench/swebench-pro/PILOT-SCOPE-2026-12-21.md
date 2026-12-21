# SWE-bench Pro pilot — scope (2026-12-21)

Status: **Stage 0 PASSED (2026-12-21); Stages 1–2 held for 2026-12-24/25.**
Stage 0 verdict: oracle reward **1.0** (46 s) after the two local fixes; OpenCode trial
reached splash (24 requests), 19 trajectory steps, on-target edits (`VarsWithSources`
`__or__`/`__ror__`) — ended only by the 900 s plumbing cap (AgentTimeoutError at 17:15;
verifier then ran). **Stage 2 implication: per-trial agent timeout must be ≥1800 s**
(~37 s/step observed; a 60-step task ≈ 37 min). Do not reuse the 900 s cap.
Stage 0 findings so far: Harbor 0.30.0 installed via `uv tool`; OrbStack/Docker 29.8.2,
31.36 GiB / 30 CPU (pin unchanged). Sticky patch ported to v0.30.0 `environments/base.py`
(all 3 `chmod 777` sites → 1777 + parents; `harbor-0.30.0-sticky.patch` in this dir).
Adapter needs Python 3.12 (pyarrow has no 3.15 wheel). 1 Python task generated
(Ansible, V2 642-task default). **Oracle trial 1: reward 0.0** — gold patch applied, but
`tests/test_patch.patch` missing: the adapter parses `test_patch` into `config.json` and
never writes the file (present in v0.30.0 AND main). Local fix
`write_test_patch_files.py` → **oracle trial 2: reward 1.0 (46 s)**. OpenCode trial 1:
splash 403 on `host.docker.internal` → `--allowed-host host.docker.internal` added to
`start.sh` (dry-run verified) + engine restarted `--headless` (ready, Muse, pressure
normal); opencode trial 2 running. Terminal-Bench stays retired; this pilot tests whether
SWE-bench Pro is a viable long-horizon instrument on the local stack. The pilot's job is
to answer one question cheaply: *does the oracle gate pass cleanly, and do agent trials
finish inside budget with non-zero discrimination?* A full scored wave is a separate
decision, gated on this pilot passing.

## Why this suite

- Long-horizon, repo-level coding (Python / JS-TS / Go), test-oracle scoring
  (`fail_to_pass` + `pass_to_pass`). Resolved rate degrades gracefully with decode speed —
  a slow agent scores 0 on a task, it does not invalidate the wave the way 30/57 timeouts
  did in Terminal-Bench (2026-11-27 retirement).
- Harbor `swebenchpro` adapter is faithful to the original (parity: 36.3 vs 35.7 on
  100 tasks) and Harbor supports the `opencode` agent natively.
- Open on Hugging Face (`ScaleAI/SWE-bench_Pro`, Apache 2.0); task images public on
  DockerHub (`jefzda/sweap-images`).
- Discriminates at a level our current suites do not reach for long-horizon coding
  (best 61.5% publicly). Avoid SWE-bench *Verified* (deprecated Feb 2026: contamination).

## Pins (read from running artifacts, not version strings — gate-2C discipline)

| item | value |
|---|---|
| runner | harbor **0.30.0** (PyPI, via `uv tool install harbor`) + **ported sticky-mount patch** — v0.30.0 `environments/base.py` still has 3 `chmod 777` sites (lines 778/802/841); port `archive/bench/terminal-bench/instrument/patches/tb-log-dirs-sticky.patch` (harbor#4469, fix PR #4510 still merge-blocked) |
| dataset | SWE-bench Pro **V2 pinned explicitly** (HF default now loads 642 tasks, not the original 731 — pin the version/config at generation time and record it) |
| adapter | Harbor `swebenchpro`, language-filtered, `--task-dir` on the bench volume (droppable) |
| agent | `opencode` (Harbor native agent) → splash **1.9.1**, Muse Glimmer INT4-Q4_K daily model |
| runtime | OrbStack / Docker 29.8.2; VM cap re-verify (was 31.36 GiB / 30 CPU on 2026-11-25) |
| scoring concurrency | **-n 2** for both gate and pilot (concurrency is a measured variable — gate at the scoring concurrency, never retry-rescue) |

## Stage 0 — plumbing proof (no model tokens, ~30 min)

1. `uv tool install harbor`; OrbStack up; `docker info` pin capture.
2. Port sticky patch to Harbor 0.30.0; grep-verify `chmod 1777` at the three sites.
3. Generate a 1-task Python task dir; run `harbor trial` with the `oracle` agent, then
   with `nop`. Proves: image pull, mount fix (reward file written), Harbor → opencode →
   splash endpoint wiring (single no-op trial against the live engine).
4. **Abort condition:** any reward-file missing/error → fix plumbing here, not later.

## Stage 1 — oracle gate (zero model tokens)

- Subset: **20 Python tasks** (`swebenchpro --language python --limit 20`, deterministic
  first-20 of the pinned V2 ordering; record instance IDs).
- Run: `harbor run -p datasets/swebenchpro-subset --agent oracle -k 3 -n 2`.
- Pass bar (gate-2C standard, adapted): **all 60 trials run, 0 errored, 0 retries,
  0 missing reward files; all 20 tasks reach reward 1 on all 3 attempts** (independent
  recount from reward files, not the summarizer).
- Wall estimate: 6–12 h detached (image pulls dominate first pass; test suites heavier
  than Terminal-Bench verifiers). Disk: monitor image cache; prune between stages.
- Exclusions: any task failing the oracle gate is excluded with a recorded reason
  (broken task design / verifier overreach — Harbor's own audit found ~1/3 of the hardest
  tasks broken). Exclusions copied into the pilot RECORD; never silently dropped.
- Zero-token proof: engine counters before/after + ≥600 s request-free windows in the
  engine log (gate-2C method).

## Stage 2 — agent pilot (Muse, k=1)

- Same 20-task subset, `--agent opencode`, Muse, `-k 1 -n 2`, per-trial time budget
  declared in the RECORD before launch (default Harbor timeout if unset — record it).
- Record: resolved rate, clean-finish rate (completed without timeout/error), wall per
  trial, engine-window draft acceptance + token totals.
- **Go / no-go (pre-declared):** proceed to a scored comparison only if (a) oracle gate
  passed, and (b) majority of agent trials clean-finished inside budget AND ≥2 tasks
  resolved (discrimination exists). 0 resolved with timeouts dominant = stop, as in
  Terminal-Bench; a non-zero but low rate with clean finishes = proceed.

## Stage 3 — scored comparison (only if Stage 2 passes)

- Muse vs Qwen4 backup (`--Qwen4`), Python subset **50**, k=1 first; k=3 only if
  pilot stability (pass¹ vs pass³ spread) justifies it. Language expansion
  (JS-TS/Go) is a separate decision.

## Measurement discipline (carried from gate 2C / Terminal-Bench)

- Pins from running artifacts; tree purity (`git status` clean under task dirs).
- Concurrency is a measured variable; gate at scoring `-n`; no retry-rescue.
- Rewards compared numerically from files; claims from reward files, never agent reports.
- Raw trial dirs stay local/untracked; RECORD + gate counts + patch port committed.
- No `start.sh` / engine pin changes for the pilot (no `--kv-format`, no lane changes).
  If the pilot ever needs them, that is a separate declared stack move.

## Explicitly out of scope

Full 642-task set, k=3 scored waves, JS-TS/Go, Terminal-Bench revival, GAIA/WebArena/
OSWorld (saturated or harness-heavy), Commit0/PaperBench (extreme horizon, days/task).

## Open unknowns to resolve in Stage 0

- Harbor `opencode` agent's exact splash endpoint wiring (base URL / model selector /
  config file) — prove with the `nop` trial before any oracle run.
- Harbor 0.30.0 `harbor run` flag surface for timeouts/retries (`-r`, `--timeout`) —
  confirm at install, record in the pilot RECORD.
- V2 dataset ordering stability for `--limit` selection (record instance IDs, not just
  the count).
