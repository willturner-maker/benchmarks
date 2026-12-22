# SWE-bench Pro Stage 2 — agent pilot RECORD (2026-12-21/22)

**Verdict: the job COMPLETED, but the go/no-go clean-finish leg FAILED.**
18/18 trials ran to completion and every verifier reward is 1.0 (393/393 selected
tests passed, independently recounted from `verifier/output.json` + `reward.txt`),
yet **18/18 trials errored with `AgentTimeoutError`** — each agent did its work in
1.7–6.9 minutes, emitted a final `step_finish` (reason `stop`), then sat silent
until Harbor's 3000 s deadline killed it. Clean-finish rate **0/18**. This is a
harness/exit-path failure, not a model-capacity signal. **Do not re-run the same
config; Stage 3 stays held pending a hang diagnosis** (see below).

## Provenance

- Job `stage2-2026-12-21`, id `e9d20646-a11d-495c-8fae-11e43ac8b6ff`, raw results
  (local/untracked, droppable) at
  `/Volumes/<bench-vol>/local.AI/bench/swebench-pro/jobs/stage2-2026-12-21/`.
- Started **2026-12-21 22:59:13 PST**, finished **2026-12-22 06:48:51 PST**
  (~7 h 49 m). Launched 3 minutes after the Stage 1 gate commit (`5a643e6`,
  22:56:19) — the scope's "Stage 2 held for 2026-12-24/25" was superseded by
  launching it that night. The Mac power-reset crash (boot 2026-12-22 09:56:34)
  hit ~3 h **after** the job finished; nothing was interrupted. No RECORD was
  written before the crash — this file closes that gap.
- `result.json`: `n_total_trials` 18, `n_completed_trials` 18,
  `n_errored_trials` 18, `n_running_trials` 0, `n_pending_trials` 0,
  `n_retries` 0, mean reward 1.0, `exception_stats: AgentTimeoutError ×18`.

## Pins / config (read from running artifacts)

| item | value |
|---|---|
| runner | Harbor **0.30.0** (uv tool) + ported sticky-mount patch |
| dataset | `swebenchpro-stage2` — 18 Python tasks: the Stage 1 gate20 set minus the 2 broken-task exclusions (`ansible-185d41`, `ansible-1c06c4`) |
| agent | `opencode` **1.19.6** — Harbor's install command is `npm i -g opencode-ai@latest`, and npm's `opencode-ai@latest` has been frozen at 1.19.6 since 2026-11-17. This is **not** the local OpenCode 2.6.6. |
| model | splash **1.9.1**, Muse Glimmer 1.5 30B INT4-Q4_K, `http://host.docker.internal:8000/v1` |
| run shape | `-k 1 -n 2`, retries 0, `timeout_multiplier` 1.0 |
| agent timeout | **3000.0 s (Harbor default)** — `override_timeout_sec` null, `agent_timeout_multiplier` null. The scope's planned 2700 s was never set, and the timeout was not recorded before launch (scope required it). |

## Results (independent recount from verifier files)

Every trial: `reward.txt` = `1`, every selected test `PASSED`, `exception_info`
= `AgentTimeoutError: Agent execution timed out after 3000.0 seconds`,
`agent_execution` duration exactly 3000.0 s. Trajectory `final_metrics` sums
match the job-level counters exactly (13,600,251 prompt / 13,176,448 cached /
77,617 completion tokens).

| task | steps | active work | prompt | cached | completion | tests |
|---|---:|---:|---:|---:|---:|---:|
| ansible-0ea40e | 22 | 2.2 min | 469,406 | 452,128 | 2,947 | 16/16 |
| ansible-0fd887 | 16 | 2.2 min | 327,360 | 305,088 | 2,029 | 30/30 |
| ansible-106909 | 27 | 2.6 min | 968,357 | 938,944 | 4,441 | 9/9 |
| ansible-11c177 | 13 | 1.7 min | 233,002 | 217,664 | 1,699 | 1/1 |
| ansible-12734f | 23 | 2.0 min | 454,917 | 431,232 | 2,934 | 5/5 |
| ansible-164881 | 25 | 2.7 min | 468,915 | 457,984 | 3,636 | 15/15 |
| ansible-189fcb | 26 | 3.2 min | 805,463 | 780,672 | 5,843 | 13/13 |
| ansible-1bd7dc | 28 | 2.9 min | 879,150 | 848,192 | 5,125 | 39/39 |
| ansible-1ee70f | 13 | 1.8 min | 196,436 | 186,976 | 1,609 | 11/11 |
| ansible-29aea9 | 23 | 2.8 min | 571,787 | 553,952 | 3,141 | 14/14 |
| ansible-34db57 | 24 | 2.6 min | 696,254 | 671,424 | 2,574 | 3/3 |
| ansible-379058 | 22 | 2.4 min | 650,628 | 623,552 | 4,704 | 70/70 |
| ansible-3889dd | 23 | 2.6 min | 693,529 | 667,840 | 3,908 | 27/27 |
| ansible-395e5e | 42 | 3.4 min | 1,886,355 | 1,841,600 | 6,302 | 8/8 |
| ansible-39bd8b | 36 | 2.4 min | 833,588 | 814,784 | 5,249 | 4/4 |
| ansible-3b823d | 25 | 2.2 min | 696,373 | 669,024 | 4,289 | 31/31 |
| ansible-3db08a | 25 | 3.1 min | 490,905 | 479,264 | 4,241 | 49/49 |
| ansible-40ade1 | 35 | 6.9 min | 2,277,826 | 2,236,128 | 12,946 | 48/48 |
| **total** | **450** | **2.2–6.9 min each** | **13,600,251** | **13,176,448** | **77,617** | **393/393** |

Verifier phases were short (1–52 s each) and ran only after the timeout kill.
9 concurrent pairs × ~52 min each = the ~7 h 49 m wall — 100% of it was
post-completion silence, not agent work. (The Stage 0 wall estimate of
~37 s/step was badly pessimistic for this subset; the real pace was ~5–12 s/step
on a warm cache.)

## Hang investigation

**Pattern (18/18, uniform):** last `agent/opencode.txt` event is a
`step_finish` with reason `stop`, the agent's final summary text is present,
zero `error` events in any stream, and then **43–48 minutes of silence** until
the 3000 s deadline. No trial shows a partial/hung step, a failed tool call, or
a second `step_start` after the final answer.

**Local reproductions did NOT hang:**
- OpenCode **2.6.6** `run` (trivial prompt, shared service): exit 0 in <1 s.
- OpenCode **1.19.6** (npm `opencode-ai@1.19.6`, fresh XDG dirs, Harbor-style
  invocation incl. stdin instruction + `| stdbuf -oL tee`): trivial prompt
  exited in 7 s; a write-tool task (create file, then reply) exited in 8 s.

**Leading hypotheses (unproven — no container repro yet):**
1. A grandchild inheriting stdout (background server / LSP / shell) keeps the
   pipe open after the agent process exits; Harbor's `_compose_exec` waits for
   stdout EOF *and* process exit (`_read_stdout_and_wait`), so it blocks until
   the deadline. The local tests exercised neither a large Python repo (LSP
   indexing) nor the container's nvm/global install.
2. 1.19.6's shutdown path triggered by repo/tool state (git snapshots, LSP on
   the Ansible tree) that trivial tests don't exercise.

**Next diagnostic (before any re-run):** a container-side repro — one task image,
`opencode run` under `timeout` with a `ps` snapshot at hang time, or pin Harbor's
opencode install to a known-good build instead of floating `opencode-ai@latest`.
Until then, Stage 2's numbers are usable as a *quality* signal (18/18 fixed on
the first attempt, fast) and unusable as a *clean-finish* signal.

## Go / no-go (pre-declared, Stage 2)

- (a) Oracle gate passed — **yes** (Stage 1: 60/60 completed, 53/60 reward 1.0,
  17/20 tasks perfect; 2 broken tasks excluded with recorded reasons).
- (b) Majority of agent trials clean-finished inside budget **and** ≥2 resolved —
  **clean-finish: no (0/18)**; resolved: nominally yes (18/18 reward 1.0, all
  via timeout-errored trials). **Overall: NOT passed.** Stage 3 (50-task
  Muse vs Qwen4 comparison) stays held until the hang is diagnosed and a
  re-run achieves clean finishes.
