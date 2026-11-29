# RECORD — tau2 27B wave (2026-11-28) — cross-model row, k=2

Cross-model comparison chain (scratch `crossmodel-27b-2026-11-27`, chain3 P6). tau2-bench v1.0.1
clone pinned (supervisor_pins.txt), same judge-free task scope as the 1.7.3 baseline waves,
`TAU2_MODEL=openai/unsloth/Qwen3.8-27B-GGUF:UD-Q4_K_M` against the local Splash 1.7.3 engine
(model verified serving the 27B pre-stage; supervisor status before/after captured in the wave dir).

- **k=2 trials, not the k=3 of the 1.7.3 baselines** (run_wave.sh default; disclosed deviation —
  pass^1 stays comparable, pass^2 has fewer trial pairs).
- First chain (chain.sh) failed this stage on a wiring bug: `run_wave.sh` defaults `TAU2_DIR` to
  `$HOME/tau2-bench`, which no longer exists (clone lives on the bench volume). Fixed by env
  override; no measurement impact.
- Airline: 1 `infrastructure_error` termination (1 unscored sim of 100) — driver-side, disclosed.
- Deltas vs the 1.7.3 Flash-Next baselines (0.8656/0.7787/0.7143 pass^1): airline +4.4 pts,
  retail +12.7, telecom +18.0. Retail/telecom exceed the single-wave noise band; airline sits
  inside/near it (baseline band-top). Trial-disagreement rates (6-12%) are far below the 1.7.3
  flips (26.1%) — with only k=2 pairs, read the stability claim as provisional.
- summarize.py crash note: the upstream cross-check section KeyErrors on 'pass2' for a 2-trial
  wave (`up['pass2']` absent); domain sections print fine before the crash — distillation done
  per-domain. Instrument fix candidate for the next edit session.

## ERRATUM (2026-11-29)
The "Deltas vs the 1.7.3 Flash-Next baselines (0.8656/0.7787/0.7143 pass^1)" line compares
per-domain 27B numbers against the epoch173 wave's **AGG p1/p2/p3 triple**, not its per-domain
pass^1 columns (airline 0.8733 / retail 0.7703 / telecom 0.9240 — see
`../2026-11-27-epoch173/RECORD.md` table header). Correct deltas: airline **+3.7** (not +4.4),
retail **+13.5** (not +12.7), telecom **−2.9** (not +18.0) — the 27B loses telecom to
Flash-Next. Airline/retail conclusions unchanged; telecom reverses.
