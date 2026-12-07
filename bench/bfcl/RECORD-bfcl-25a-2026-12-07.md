# Wave RECORD — bfcl-25a-2026-12-07 (Qwen4-era debut full wave — overall 39.24%)

**What:** first full BFCL v4 wave on the Qwen4 arm, and the first run of the COMMITTED runner
(`bench/bfcl/run_bfcl.sh`, wired as a companion leg 2026-12-07). Instrument: gorilla monorepo
clone @ `6ea57973c7a6097fd7c5915698c54c17c5b1b6c8` (pin verified fail-closed by the runner,
clean tree), wrapper `bench/bfcl/bfcl_splash.py` (runtime MODEL_CONFIG_MAPPING injection —
zero-delta clone), model registered as `splash-qwen4-35b-a3b-FC` → served slug
`unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL`.

**Engine:** Splash 1.7.7, Qwen4 daily-default instance (official operating point: sampling trio +
effort high; BFCL passes `--temperature 0` explicitly per request), `--num-threads 3` (same
decode-width rule as the tau2 default). Native `tools=` FC path, content clean (reasoning on the
separate stream — probe-verified this era).

**Window:** 2026-12-07T09:23:21Z → 11:35:21Z (generate 2 h 12 m, evaluate 4 s). **4,441 task-runs
— EXACTLY 23a's count** (same task set, full 17-category coverage). GENERATE_EXIT=0,
EVALUATE_EXIT=0, **0 infrastructure errors**. Tenancy: 264 engine samples, ALL `normal` pressure —
near-exclusive window (operator session idle).

## The score

**Overall 39.24%** — our scorer's composite over the categories run (NOT the board's Overall
formula, which folds Web Search + Memory — see the 23a doc for the established framing).

| group | 25a (Qwen4) | 23a (Flash-Next) | 24a | Δ vs 23a |
|---|---|---|---|---|
| non-live AST | **84.73** | 86.88 | — | -2.15 |
| live (our composite) | **76.17** | 77.79 | — | -1.62 |
| multi-turn | **52.0** | 55.50 | — | -3.50 |

Per-category (25a / 23a / 24a, Δ vs 23a; noise band ±3.5 pts at n≥200, ±1 composite — 23a/24a):
simple_python 93.25/94.5/94.5 (-1.25) · simple_java 54.0/60.0/60.0 (**-6.0**) ·
simple_javascript 58.0/66.0/64.0 (**-8.0**, n=50) · multiple 93.0/92.5/92.5 (+0.5) ·
parallel 92.0/92.5/92.0 (-0.5) · parallel_multiple 85.5/89.0/89.0 (-3.5, band edge) ·
irrelevance_nonlive 74.58/79.17/78.75 (-4.59, n=240) · live_simple 81.4/79.46/79.84 (+1.94) ·
live_multiple 75.02/77.97/77.4 (-2.95) · live_parallel 68.75/68.75/68.75 (0.00) ·
live_parallel_multiple 75.0/58.33/62.5 (**+16.67, n=24 — tiny-n, excluded from band claims per
the 24a precedent**) · live_irrelevance 76.47/75.57/76.02 (+0.9) · live_relevance 81.25/81.25/81.25
(0.00) · multi_turn_base 68.5/64.0/61.0 (**+4.5**) · **multi_turn_miss_func 33.0/53.0/49.5
(-20.0 — 5.7× the band, the wave's one clear outlier)** · multi_turn_miss_param
46.5/47.5/46.5 (-1.0) · multi_turn_long_context 60.0/57.5/56.0 (+2.5) ·
irrelevance_detection_combined 75.53/77.37/— (-1.84).

## Readings

1. **vs our own Flash-Next rows (same pin, same harness, same runner lineage — the clean
   comparison):** overall 39.24 vs 40.85/40.12 (-1.61/-0.88); shared-3-group on our-composite
   components 70.59 vs 71.18 (**-0.59 — within the composite band's order of magnitude**). The
   wave is a statistical tie at composite level with ONE clear behavioral outlier:
   **multi_turn_miss_func -20.0** (n=200, 5.7× the band) — Qwen4 recovers poorly from a missing
   function in multi-turn environments. The 23a doc had already flagged miss_func/miss_param as
   the gate-predicted weak axis; Qwen4 widens the miss_func gap while IMPROVING
   multi_turn_base (+4.5) and long_context (+2.5) — the multi-turn weakness is specifically
   error-recovery, not statefulness. Secondary movers: simple_java -6.0 / simple_javascript -8.0
   (n=100/50 — moderate n, but 23a/24a showed these categories stable, so likely real: the
   Java/JS argument-convention axis the 23a doc attributed to the small quant is wider on Qwen4
   UD-Q4_K_XL). live_parallel_multiple +16.67 is tiny-n noise (n=24).
2. **vs the public board (context only — established caveats):** the closest architectural
   relative, **Qwen3-30B-A3B-Instruct-2507 (FC)** (board row, official weights, eval commit
   f7cf735): non-live 85.77 (us 84.73, ≈tie) · live 77.94 (us 76.17, ≈tie) ·
   **multi-turn 30.00 (us 52.0 — +22 generational gain)** · overall 41.39 (theirs folds web 22.5
   + mem 17.6, which we exclude — not like-for-like). Qwen4-35B-A3B QUANTIZED (UD-Q4_K_XL, local)
   matches the prior-gen official-weights model on the static axes and beats it decisively on
   multi-turn. Caveats: board eval commit is older than our pin (incl. the Mar-2026 multi-turn
   scoring fix cf12f01 — multi-turn comparison approximate), board snapshot 2025-12-16 archive /
   2026-04-12 page (Qwen4-generation absent — weights public 12-04), quantization factor unmeasured.
3. **The multi-turn decode quirk held at baseline rates** (200/200, 200/200, 192/200, 200/200 —
   23a: 200/200/195/200): BFCL's `convert_to_function_call` crashes on text-response turns and
   the harness skips them — PRE-EXISTING under this pin (documented in AGENTS.md; do NOT fix
   mid-series). The multi-turn scores above are measured under this condition on both sides.

## Deviations (same as 23a)
web_search_* excluded by design (external engine), memory_* deferred, format_sensitivity excluded
(non-scoring). No smoke entries carried in (clean-start archiving — the 24a pattern; the runner's
full mode archived the smoke result dir).

## Wiring notes (first run of the committed runner)
Smoke gate passed same night (14 entries, 78 s — `results-smoke-qwen4-2026-12-07.json`; run-category
shape matches the 23a smoke within small-n noise). Two runner gotchas fixed during wiring
(documented inline): `--run-ids` is required for BFCL to read `test_case_ids_to_generate.json`
(without it the "smoke" generated the full set — an hour of aborted generation preserved in the
wave scratch); evaluate KeyErrors on unregistered registry keys found in ANY `result/`+`score/`
subdir → the runner quarantines foreign dirs (Nov 27-28 27B/inkling experiment dirs + 23a's own —
kept in `BFCL/result-quarantine/`, nothing deleted). Bench tree auto-detect (named-volume rule).

## Artifacts
Published: `results-bfcl-25a-2026-12-07.json` (+ smoke results) · wave scratch on the bench volume
(`waves/bfcl-25a-2026-12-07/`: driver.out, generate.log, evaluate.log, engine_samples.jsonl,
5 score CSVs) · quarantined foreign dirs + aborted-run artifacts preserved · comparison snapshot
(board CSV extract) in the scratch tree.