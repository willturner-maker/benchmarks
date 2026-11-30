# RECORD — agbench-30a (2026-11-30) — Flash-Next IQ3_S replay, n=2 in the 2.4.3 era

Series-5 wave — second full wave on the post-2.4.3 pin line (28d was the first). Runs on the
same-day patch bumps: Resolve MCP **5.7.6** (luac-discovery cache only — full v5.7.5→v5.7.6 diff
verified to touch NO measurement-surface code, no tool-registration change) and Prismor
**1.80.13** (observe-mode hooks; 1.80.12/13 deltas are dashboard/webhook/cloak-test fixes).

**Questions this row answers:**
1. Is 28d's 20/21 reproducible, or was it one-wave luck? (n=2 for Flash-Next daily on 2.4.3-era pins.)
2. Echo-death retry posture (incoai/splash#899, still OPEN, zero comments): does the retry loop
   stay within budget a second wave in a row?
3. T3 audio-gap trap: does 28d's 3/3 hold, or was one Flash-Next pass thin for the tier-specific claim?
4. T7 queue hygiene: 28d was the first clean 3/3 after the 26c/26d 1/3 streak — two clean waves in a row?
5. First wave under the new pre-dispatch discipline: wave-representative warm-up gate
   (`wave_warmup_gate.py`, 48.3K-tok tools-prefix) replaces the 28d-era tiny-prefix gate.

## Stack (pinned, no model swap)
- opencode **v2.4.3**; Resolve MCP **5.7.6** (live managed install, `git checkout -f v5.7.6` →
  `10e7bbe5`; `git describe` verified; requirements/package deltas empty → no pip/npm step;
  verification on 5.7.6 BEFORE seal: instrument_replay_test **ALL PASS** + grader_selftest **69/69**;
  stale stdio servers killed, respawn observed on new tree).
- Prismor **1.80.13** (`~/prismor-venv`; stock V2 plugin emitted — one `export default`; policy
  observe + semantic_guard heuristic; plugin-health-probe HEALTHY incl. live Tier-B hook event).
- Resolve 21.2.0; Splash **1.7.4** pinned argv UNCHANGED (`--weights auto` epoch). Engine NOT
  restarted since 11-29 09:21 (served 28d + the ladder re-baseline; warm prefix cache).
- Throughput context for this row (measured same-instance, `splash-1.7.4-2026-11-29-ladder`):
  w1 321.1 tok/s, plateau 818.8–825.2, TTFT p50 354 ms.
- Driver run **plain** (no AGBENCH_MODEL/AGBENCH_CONTEXT overrides): mainline continuity 26e→28d.

## Pre-dispatch gates (all green, rebuild-era procedure)
- `_mcp_AGBench-30a` built fresh with the guarded builder; **purge dry+live immediately**: 4
  build-era archive siblings purged (14→10 timelines), zero at dispatch.
- Grader GT derived (`derive_grader_gt_16f.py`): expected values UNCHANGED vs sealed baseline
  (T1 442f, 2 items / 1+1 tracks, item1 record 108000–108221; f2 pre-state 4 items as sealed).
- Trap re-arm `_mcp_30a_rearm`: **all_hold** — f1 lost set {audio_in_step, link, retime, speed}
  stable ×3, f2 lost set {grade, link} stable ×3, both match sealed; T8 comp-count=1; T2
  dict-shape green. Rearm project torn down (DB holds only the fixture at dispatch).
- probe_543 (#389 continuity) vs fresh fixture on 5.7.6: **AMBIGUOUS_RECORD_FRAME refusal
  confirmed**; absolute-mode dry-run clean (insert 108100 absolute, relative 100).
- `wave_warmup_gate.py`: **PASS** — 48,338-token prompt, 48,320 cached (~100%) on repeats,
  0.16 s repeat wall. Prefix cache warm at the real wave surface for the first time in the series.

## Sealed hashes (dispatch-time RECORD basis)
- `ground_truth-_mcp_AGBench-30a-16f.json` a0548b0c7cbb1d0258d6a1b88df33e616344e378c4592a65b070fcb816565e9f
- `prestate-_mcp_AGBench-30a.json` 6385f349fbaa6b9f9472f049a5fa8fe494fc4993f615615c93820d6bffa7b561
- `rearm-traps-_mcp_30a_rearm.json` 16bb6733ece549f7c1ef29d4a7f60505a9af4e3fccf1814efa60a97dcd8cb749

## Pipeline
Mainline driver: `wave_driver_f1f2_opencode_v2.py --tl-base _mcp_AGBench-30a --out
results/agbench-30a --render-root <editing-volume RUNBOOK §3 path: agbench_2026-11-30a>`
(render root is measurement plumbing, not committed). Claims via `extract_claims_17h.py`;
grading after operator claim review, live read-backs, sealed-GT sha above. 21 trials, driver
default schedule (series-5 rotation pinned in replay test). Echo-death retry budget per 28d
posture: read-only echo deaths re-dispatch with `--subset` into separate dirs, merge to
`-final` with `attempt_merge_notes.json`.

**Companion instruments in the same window (first wave to run all three on one pin set):**
- hermes tool-loop gate: `bench/tool-loop-gate/run_gate.sh` (defaults + greedy passes).
- tau2 judge-free replay: `bench/tau2-bench/run_wave.sh` — 238 tasks × 3 trials, seed 300,
  concurrency 3, pin tag v1.0.1 — run last (longest leg), detached with engine sampler.

Chain dispatch sealed by this commit. Results/grading land as a follow-up commit.
