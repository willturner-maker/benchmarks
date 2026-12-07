# SETTINGS A/B ANALYSIS — agbench-35a (Arm A, official point) vs agbench-35b (Arm B, greedy) — 2026-12-06

**Operator question:** "compare if the settings have improved agentic reasoning and increased any of
the agentic, hermes or tau2 grades." Settings under test: `--sampling-default temperature=1.0
top_p=0.95 top_k=20` + `--default-reasoning-effort=high` (the engine flags wire-verified this
session).

## The two comparisons, and what each can answer

### 1. Settings (Arm A / 35a) vs the pre-settings baseline (34a/34b) — CANNOT show a settings effect
The settings are a **wire-verified behavioral no-op on Qwen4**: the QWEN_SAMPLING family table
supplies exactly temperature 1.0 / top_p 0.95 / top_k 20 to requests that carry no sampling fields
(opencode sends none), and effort `high` renders as native high — the same value the medium→high
alias gave 34a/34b. There is no settings delta to measure against 34a/34b by construction.

Observed 35a vs 34a/34b deltas (all within the noise bands established below):

| Instrument | 34a (official behavior) | 34b | 35a (official settings, 5.14.1) | Delta reading |
|---|---|---|---|---|
| Wave grader | 21/21 | 21/21 | **20/21** (T3r2 genuine trap miss) | single trap-arm variance; T3 passed 6/6 on the same behavior in 34a/34b |
| hermes def/greedy | 0.80/0.85 | — | **0.75/0.80** | gate pins sampling in-harness → arm-invariant; run variance |
| tau2 p¹/p²/p³ | 0.8571/0.7731/0.7143 | — | **0.8726/0.7941/0.7395** | temp-0-pinned streams → arm-invariant; variance (noise floor ~±0.01-0.015 p¹) |

The only real stack delta vs 34b is MCP 5.7.18→5.14.1 (action-enum schemas; surface mass
198,407→218,517 B, +10.1%). No grade-family degradation from the surface change is evident
(echo 0/21 ×2 waves, confab signature unchanged, #409 clean ×2, repair-ism dead ×2).

### 2. Official point (35a) vs greedy (35b) — the ONLY causal settings contrast available
Only the **wave grader** is sensitive to the engine sampling flags (opencode sends no sampling
fields → the engine flags supply them). hermes pins sampling per pass (defaults temp 0.6 / greedy
temp 0) and tau2 pins temp 0 on agent+sim streams — both arm-invariant by construction.

| Instrument | Arm A (temp 1.0) | Arm B (temp 0.0) | Arm-sensitive? | Reading |
|---|---|---|---|---|
| Wave grader | 20/21 | **21/21** | YES | greedy ≥ official by ONE trap arm (T3r2); n=1/arm → NOT significant; T3 is tier-specific and intermittent (the same official behavior passed T3 6/6 in 34a/34b) |
| hermes def/greedy | 0.75/0.80 | 0.85/0.90 | no (harness-pinned) | 35b fail-sets are strict subsets of 35a's on both passes (never fails a task 35a passed) — direction consistent, attributable to RUN VARIANCE, not the arm. Stable core {06,17} fails all 4 runs (Qwen4 signature); {05,08} intermittent |
| tau2 p¹ | 0.8726 | 0.8670 | no (temp-0-pinned) | Δ = 4 sims of 714 — pure noise floor; p²/p³ flat |
| Wave walls (p50) | 240 s | **384 s** | (cost side) | greedy ~60% SLOWER p50 (both companion-loaded); draft-acceptance comparable (43.8% vs 42.4%) → not an acceptance collapse; mechanism unconfirmed |

## Verdict

1. **The settings did not "improve" grades vs the prior baseline — and could not have**: they are
   behaviorally identical to what 34a/34b ran (verified, not assumed). Their value is
   self-documentation + immunity to family-table changes + one switchable place for the A/B program.
2. **Greedy did not measurably improve agentic reasoning either**: the only arm-sensitive instrument
   (wave grader) favors greedy by one trap arm at n=1/arm — within variance — while greedy costs
   ~60% more wall time per trial. No quality signature (echo, confab, fabs, repair-ism, #409) differs
   between arms.
3. **The grade landscape is dominated by run variance + the MCP surface move, not these settings.**
   This A/B's durable product is a measured NOISE FLOOR: identical-config instruments drifted
   ±0.05 (hermes, n=20) and ±0.006 (tau2, n=714) across arms — future single-arm deltas smaller
   than that are not attributable without repeats.
4. **Recommendation**: keep the official point as the daily default (model-card parity, no measured
   greedy gain, greedy ~60% slower). The T3r2-class trap miss is variance to watch across repeats,
   not a settings signal. If a causal sampling question matters later, run ≥3 repeats per arm
   (the grader's trap families are the discriminating surface; hermes/tau2 cannot see the flags).

## Incidental findings (this window)
- **Grader `--wave` invocation gotcha (bit both waves' first grading pass)**: `--wave` expects the
  wave DIRECTORY; passing the wave NAME silently degrades T8 to the post-hoc live-read fallback
  (documented churn: comp_count reads 0 after project load) → 6 artifact FAILs ("comp count 0 != 1").
  Driver snapshots proved the comps (count 1, "Composition 1", agent read-backs); re-graded PASS via
  the fix-1 snapshot path with the correct path. **Hardening candidate: fail-closed when --wave is
  not a directory containing sessions/.**
- **davinci-resolve-cli first live use** (5.14.0 surface): rearm-shell teardown via
  `project_manager delete --params {...} --yes` succeeded in the chain — the CLI path works for
  wrapper-grade deletes.
- **Chain pattern validated**: the detached fail-closed chain (wait-for-legs → engine swap → battery
  → dispatch → EXIT-trap restore) executed a full unattended A/B arm end-to-end; the engine
  returned to official settings with argv verification + post-restore gate PASS. Reusable for
  future arms.
- Engine restored + verified 22:42:20 PST (official trio + effort high, gate PASS 48,224 resident).