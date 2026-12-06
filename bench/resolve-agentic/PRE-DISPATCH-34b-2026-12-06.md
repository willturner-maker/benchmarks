# PRE-DISPATCH — agbench-34b (2026-12-06) — QWEN4 CONFIRMATION WAVE (unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL)

Second Qwen4 arm: 34a established the column (21/21 single round, first fully clean grader row
since 31a); 34b is the CONFIRMATION repeat — same model, same stack, fresh fixture, fresh engine
instance — to show 34a's row reproduces. Operator-commanded 2026-12-05 late PST ("full status
check … then the 34b confirmation wave followed by the expanded KV ladder"). No companion legs
(this row is wave-only; hermes/tau2 companions stay 34a's, available on request).

## Stack (34-era; zero pin drift — engine swap back to Qwen4 is the only operator move)

| Instrument | Value |
|---|---|
| MODEL | unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL (same as 34a) |
| opencode | v2.4.5 (unchanged) |
| splash | 1.7.7 (unchanged; engine RESTARTED 2026-12-05 22:58 PST for the swap back — fresh instance, lifetime counters zero, `--queue-size=64` argv verified from the running supervisor) |
| davinci-resolve-mcp | v5.7.18 (marker matches; verified this morning: 73/73 + replay + probe_409 16/16) |
| Resolve app | 21.2.1, DB empty at dispatch (34a teardown verified `[]`), 74-tool surface |
| Briefs | prose byte-identical to 31a/32a/33a/34a — 5th consecutive zero-delta wave |
| Engine | port 8000, `--max-memory=60129542144` (56G) UNCHANGED for comparability; opencode.json Qwen4 entry context cap 262,144 kept |
| Render root | `/Volumes/YourEditing/local.AI/resolve-audio-analysis/agbench_2026-12-06c` (placeholder per convention; volume verified mounted + empty — PRE-DISPATCH-34a's "YourEditing" was a placeholder too, and the actual volume name is scrubbed by the named-volume rule) |

## Pre-dispatch status check (all green, 2026-12-05 ~23:00 PST)

- Engine `/status`: ready, memory_pressure normal, 1,048,576 context, admission idle.
- Pins: splash 1.7.7 / opencode 2.4.5 / MCP 5.7.18 (managed marker matches) — identical to 34a.
- MCP surface: 3 resolve servers + blender + prismor-brave gateway connected; direct brave-search
  disabled (gateway path, as designed).
- Resolve: app running, `project_manager.list` = `[]`, render-root volume clean.
- Watchers: 3 active, all firing on schedule; next fires 05:42/05:52/09:05 PST Dec 6 — OUTSIDE
  both the wave window and the planned ladder window (no report automations armed).
- Offline gates: grader_selftest **73/73** + instrument_replay **ALL PASS** (re-run pre-dispatch).

## Pre-dispatch battery (all green, 2026-12-05 23:01-23:12 PST)

- grader_selftest **73/73** + instrument_replay **ALL PASS** (re-run pre-dispatch, exit 0 both).
- Fixture `_mcp_AGBench-34b` built 23:03-23:05 (builder `--stage all`, reps 3) + build-era
  archives purged IMMEDIATELY (4 siblings: base/T1/f1m/f2m `_archived_v01`; census
  `fixture-purge-_mcp_AGBench-34b.jsonl`; 14 -> 10 timelines, remaining siblings `[]`) —
  rebuild-era rule honored, purge before GT/dispatch.
- GT re-captured (10 timelines, start_frame 108000, class A media) + prestate + 16f derive:
  sealed **sha256 b256c9bc48539173e7a7d1c59cfba78afd9bbf9b9f8241d131eba5f0054e1bf8**;
  T1 geometry matches 34a (442 f / 2 video + 2 audio items / 1+1 tracks / [108000,108221]),
  F2 clip+transition+link structure as sealed.
- Trap re-arm vs fresh `_mcp_34b_rearm` (23:05-23:11): **all_hold: true** — f1_lost_stable 3/3
  [audio_in_step, link, retime, speed] matches sealed, f2_lost_stable 3/3 [grade, link] matches
  sealed, t8_count_is_one, T2 dict-shape payload ok. Rearm shell torn down (wrapper delete
  attempts:1; DB = {_mcp_AGBench-34b} current only).
- Warmth gate on Qwen4 (23:06, engine restarted since 34a — re-run required): **PASS** —
  pass 1 COLD 48,240 prompt / 6.89 s (~7K tok/s prefill; 34a read 6.92 s — fingerprint
  reproduces on the fresh instance), repeats 48,224 cached (100%) / 0.10-0.12 s. Same
  48,240-tok surface render (the 98-tok Qwen4 template diff vs Flash-Next's 48,338).
- Echo battery (23:06, SECOND Qwen4 census): **0/24, all six variants** on the live
  74-tool/198,407 B surface — #899 family does not reproduce on this model, twice now
  (0/24 + 0/24). Dispatch go. Log: `results/battery-34b-2026-12-06.log`.

## Dispatch (single round, 21 trials, 2-lane; wave-only, no companions)

- `wave_driver_f1f2_opencode_v2.py --tl-base _mcp_AGBench-34b --out results/agbench-34b
  --render-root "/Volumes/YourEditing/local.AI/resolve-audio-analysis/agbench_2026-12-06c"
  --probe-observe` (standalone sessions take config-default model = Qwen4; OUTPUT_TOKENS sealed
  16,384 default)
- After wave close: expanded KV ladder on the same engine (see ladder section below).

## Expanded KV ladder (after the wave)

- Instrument: `kv_bracket_2026-11-19b.py` via `run_clean_detached.sh` (clean-tenancy proof by
  request attribution; 10 s sampler; 90 s lead-in).
- Widths: **12,33,36,40,44,48,52,56,60** — the sealed 1.7.7 KV set (12,33,36,40,44,48) PLUS the
  expansion 52/56/60. Top width 60 < queue-size 64 (the script's self-saturation refusal rule;
  queue-size read from the live supervisor).
- Why expanded: Qwen4's live `memory_plan` reports **kv_capacity 2,859,008 tokens (89,344 pages)**
  vs Flash-Next's 155,648-token resident line — ~18x. The 1.7.7 Flash-Next ladder tripped at
  w36=13.77x and fail-closed; on Qwen4 the standard set tops out at ~1.0x its own capacity
  (~59.5k tok/request × 48 ≈ 2.86M), so the trip CANNOT be found without going past w48.
  60 widths ≈ 3.57M offered ≈ 1.25x capacity; if no trip through w60 the ceiling is reported
  CENSORED at the queue-64 cap (a queue-96 restart would extend it — operator decision, not taken
  unilaterally).
- Seed namespace: 1_500_000 (the 1.7.7 era, unchanged — Qwen4 has never seen these prompts; the
  script's prefill_rows cache_served self-detector is the guard, era cited per row).
- Out dir: `bench/splash-concurrency/results/splash-1.7.7-2026-12-06-ladder-qwen4/`
- Tenancy plan: ladder launches after the wave driver exits; operator turns kept minimal during
  the window (watcher fires are all scheduled after it).

## Dispatch log

- **FAILED DISPATCH 2026-12-05 23:07:49 PST (killed, artifacts preserved as
  `results/agbench-34b-aborted-404-20261205/`)**: dispatched WITHOUT `AGBENCH_MODEL`, so the
  driver's sealed default model slug (Flash-Next `ISTA-DASLab/...IQ3_S`, driver line 39) went
  into every trial config — and tonight's engine (fresh Qwen4 instance, NO `--served-model-name`
  alias) refuses foreign slugs: `frontend.py accepts_model` accepts only the served slug +
  explicit aliases; every trial 404'd `model_not_found` on its first request (zero tool calls →
  POOL DEAD relaunch loop on T1/T2). Driver killed after ~6 min; fixture verified untouched
  (10 GT-sealed timelines, zero mutations — dead sessions never reached Resolve); render root
  held only the empty pre-created T7 dirs; GT seal b256c9bc… still valid, no rebuild needed.
  Why 34a passed with the same default slug: its engine instance accepted the Flash-Next slug
  (alias mechanism — `model_names = (response_model, served model, *--served-model-name)`);
  tonight's launch carries no alias. Request-body slug is a routing label only — the engine
  served the same loaded model either way; re-dispatch names the served slug directly.
- **RE-DISPATCHED 2026-12-05 ~23:15 PST** with `AGBENCH_MODEL=splash/unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL`
  (the 28a/28b-sanctioned env override for model arms — DECLARED stack note: 34b trial configs
  name the Qwen4 slug where 34a's named the Flash-Next slug; same engine, same weights, same
  serving path). Wave driver -> `results/agbench-34b-driver.log`.

## Run-window discipline

No report automations armed; closing turns short (1.7.6 lesson); engine stays quiet between
stages; operator makes no Resolve calls until every agent in the wave has reported (RUNBOOK §2).

## Wave close + post-wave (2026-12-06)

- **WAVE DONE 23:47:30 PST** (23:10:22 -> 23:47:30, 37 min): 21/21 trials OK FIRST PASS,
  0 retries, 0 UNMEASURABLE. Walls min 44s / p50 149s / max 324s (faster than 34a's p50
  188s). 554 tool completions, manifest 100% underscore (98+447+9, 0 dash/concat).
  Engine rejections 0/0. T7 render-queue gate idle at all 3 T7 trials. AGENTS.md seal
  restored at close. The single `!!` log line is the benign AGENTS.md-already-renamed
  notice from the aborted dispatch. Grading/RECORD pipeline: **DONE 2026-12-06 — grader
  21/21 single round** (claims: draft -> operator verification -> flat-polarity fill; T1r2
  pair-form misparse corrected; GT hash b256c9bc verified at grading). See
  `RECORD-agbench-34b-2026-12-06.md`.
- **Expanded KV ladder (same engine, sequential)**: `splash-1.7.7-2026-12-06-ladder-qwen4`,
  widths 12,33,36,40,44,48,52,56,60, 23:47:47 -> 00:46:23 PST, exit 0. **NO TRIP** — w60 =
  3,571,620 in-flight tok = 1.25x the 2,859,008 resident budget, zero spill/demote/refuse/
  suspend lifetime; ceiling CENSORED at queue-64 cap (no relaunch without operator approval).
  w1 559.0 (+54.7% vs Flash-Next 361.3), peak w12 1,593.6, plateau w8-w32 ~1,549-1,594,
  prefill flat ~7,400 tok/s (~2.16x Flash-Next). Tenancy clean (2 FOREIGN = operator
  dispatch-turn, disclosed). Details: ladder NOTE.txt.
- **Cap change APPLIED post-tests (operator-requested, declared stack move)**:
  `~/.config/opencode/opencode.json` Qwen4 entry limit raised context 262,144 ->
  **1,048,576** (engine-native; resident KV 2.86M > 1M so full-depth sessions stay
  resident) and output 32,768 -> **65,536** (2x the engine's 32,768 thinking-token-budget,
  which counts against completion tokens — removes the full-budget-thinking truncation risk;
  RUNBOOK failure class). Flash-Next rollback entry untouched at its native 262,144/32,768.
  Wave driver keeps its own sealed per-wave defaults (CONTEXT 262,144 / OUTPUT 16,384,
  env-overridable) — wave comparability unaffected; 34-era rows note the change.