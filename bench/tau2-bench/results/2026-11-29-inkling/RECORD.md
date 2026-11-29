# RECORD — tau2 Inkling-2-Mini wave (2026-11-29) — cross-model row, k=2 × 2 arms

Cross-model comparison chain (scratch `crossmodel-inkling-2026-11-28`, chain2 C4/C4b; scratch
since purged — raw simulations live in the pinned tau2 clone under
`/Volumes/YourVolume/local.AI/bench/tau2/tau2-bench/data/simulations/wave-tau2-inkling-wave{,-r2}`).
tau2-bench v1.0.1 clone pinned (supervisor pins captured pre-stage), same judge-free 238-task scope,
`TAU2_MODEL=openai/unsloth/Inkling-2-Mini-GGUF:UD-Q4_K_M` against the local Splash engine
(model identity pinned by `status-inkling-2.json` snapshot now kept in
`../../../resolve-agentic/results/agbench-28b/`).

- **k=2 trials × 2 replay arms** (same basis as the 27B row, `../2026-11-28-27b/`; the 1.7.3
  Flash-Next baselines are k=3 — pass^1 comparable, pass^2 over fewer pairs).
- chain2 ran `summarize.py` WITHOUT `--tau2-dir` (defaults to `~/tau2-bench`, which no longer
  exists): all six domain sections printed "no record found" in-chain. **Re-run with the correct
  dir 2026-11-29 (this RECORD's `summary-r1/r2.txt`): upstream printed rewards re-derived and
  AGREES in all six domain-arms** (rule-6 check). The `TAU2_DIR` env fix from the 27B chain worked;
  the summarize invocation inside chain2.sh was the miss — chain-script plumbing, not instrument.

## Results (pass^1 / pass^2 per arm)

| arm | airline | retail | telecom | AGG (238-task weighted p1/p2) |
|---|---|---|---|---|
| wave 1 (tau2-inkling-wave) | 0.790 / 0.720 | 0.885 / 0.838 | 0.833 / 0.746 | 0.840 / 0.769 |
| wave r2 (tau2-inkling-wave-r2) | 0.810 / 0.780 | 0.845 / 0.770 | 0.803 / 0.693 | 0.817 / 0.735 |

- vs 27B (same k=2 basis, `../2026-11-28-27b/`): −6 to −10 pts per domain at pass^1.
- vs 1.7.3 Flash-Next epoch173 (k=3, `../2026-11-27-epoch173/`): AGG pass^1 inside the unified
  0.81–0.87 epoch band (arm1 at band-mid, arm2 at band-bottom edge); telecom is the weakest
  domain for Inkling (20 and 25 disagreeing trials of 114 vs the 27B's 14).
- Self-play caveat applies: the model also drives its user simulator.
- Engine join (summary files): max per-call depth 26,266 tok (0.17× KV budget), zero suspensions,
  cache hit rate 0.92→0.95 across the arm pair.

## Correction to `../2026-11-28-27b/RECORD.md` (found while building this row)
The 27B RECORD's "Deltas vs the 1.7.3 Flash-Next baselines (0.8656/0.7787/0.7143 pass^1)"
compares per-domain 27B numbers against the epoch173 wave's **AGG p1/p2/p3 triple**, not the
per-domain columns (airline 0.8733 / retail 0.7703 / telecom 0.9240 at pass^1). Correct deltas:
airline **+3.7** (not +4.4), retail **+13.5** (not +12.7), telecom **−2.9** (not +18.0 — the 27B
*loses* telecom to Flash-Next).
