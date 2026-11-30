# RECORD — splash-1.7.4-2026-11-29-ladder (throughput re-baseline, 1.7.4 era)

Closes the deferred item "Flash-Next throughput re-baseline on 1.7.4 (speed claims were
SWA/GDN-only)". Sealed two-stage primitive: `kv_bracket_2026-11-19b.py` via
`run_clean_detached.sh` (no harness changes to the stage itself).

## Window

- Detached 2026-11-30 04:26:43Z → 05:31:11Z (64 min), 90 s lead-in, 10 s status sampling.
- Tenancy read-back: one FOREIGN sample (14,087 tok, 04:33:54) — **this wave's own KV
  calibration probe** (300-line `kv_prompt`, fresh seed namespace 900k); the matcher only
  knew the 425-line round size (55,265). Window verdict: effectively CLEAN. The matcher now
  reads the calib size from `run.out` (runner fix committed with this row).
- Engine NOT restarted (same instance since 11-29 09:21 local, which served the 28d waves —
  lifetime counters are shared, so the lifetime column is not comparable across the 28d window;
  window deltas are).

## Pins (from running supervisor, `pins.txt`)

Splash 1.7.4, `--max-memory=60129542144` (56G) `--max-cache-disk=274877906944` (256G)
`--persistent-cache --default-reasoning-effort=medium --thinking-token-budget=32768
--queue-size=64`; engine child carries `--weights auto` (serve-native argv verified same day).
kv budget 155,648 tok, max_batch_width 4, ane_ffn off. Prefix cache warm from the day's
traffic; the ladder/KV seeds are fresh (no cache_served rounds: every round's prefill_rows
delta equals its prompt tokens).

## Numbers (vs 1.7.0-era 19b/19c-clean, same queue-size 64)

| metric | 19b/19c (1.7.0) | this wave (1.7.4) | delta |
|---|---|---|---|
| warmth gate spread (soft label) | 1.138 / 1.144 | 1.175 | slightly above band |
| w1 | 294.4 | **321.1** | **+9.1%** |
| peak (w4) | plateau ~693–701 | **826.5** | **+18–19%** |
| plateau w8–w32 | 647–694 (mid-width singles scatter) | 818.8–825.2 (±0.4%) | +17–18%, much flatter |
| w6 dip (shape invariant) | reproduced | reproduced (710.0, −14% vs w4) | — |
| KV prefill plateau | 3,513.7–3,520.7 | 3,481.0–3,498.9 | −0.6% (invariant holds) |
| KV stage to 17.04× budget | w40 503-era fixed; 19b: no trips ≤48, spill/demote climb | 12→48 widths, 2.65M tok, **0 refusals, 0 suspensions, 0 spill/demote deltas in-window**, pages_act pinned 1728 | regime unchanged or quieter |

## Verdict

1.7.4 + `--weights auto` on Flash-Next IQ3_S: **throughput parity confirmed with upside** —
decode +9% (w1) to +18% (plateau), prefill and the KV-pressure regime unchanged, all shape
invariants (w6 dip, batch-width-4 flat plateau, spill-quiet oversubscription) reproduce.
The "assume parity until measured" marker in AGENTS.md is retired: measured.
