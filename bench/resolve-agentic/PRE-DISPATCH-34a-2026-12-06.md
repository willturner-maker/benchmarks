# PRE-DISPATCH — agbench-34a (2026-12-06) — FIRST QWEN4 ARM: unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL

First model change in the series line: everything prior is Flash-Next IQ3_S. 34a is the
Qwen4-35B-A3B trial wave the operator commanded ("test UD-Q4_K_XL with the entire wave
including hermes and tau2"). Model is the changed variable; stack/harness/briefs otherwise
continuous.

## Stack (34-era, per this morning's double bump)

| Instrument | Value |
|---|---|
| MODEL | **unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL** (36.2 GB on disk; vision; DFlash2 draft RadixArk 0.79 GB) — FIRST ROW |
| opencode | v2.4.5 (unchanged) |
| splash | 1.7.7 (same release as post-bump; model swap only) |
| davinci-resolve-mcp | v5.7.18 (verified this morning: 73/73 + replay + probe_409 16/16) |
| Resolve app | 21.2.1, 74-tool surface |
| Briefs | prose byte-identical to 31a/32a/33a — 4th wave, zero-delta streak continues |
| Engine | port 8000 via `SERVE_MODEL=... start.sh --headless` documented one-off; --max-memory=60129542144 (56G) UNCHANGED for comparability; KV budget will differ (model axis — fingerprint from wave telemetry, no pre-ladder) |
| opencode.json | Qwen4 entry ADDED (context limit capped at 262,144 for comparability with the Flash-Next row even though Qwen4 native is 1M — declared); default model flipped to `splash/unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL` at swap; Flash-Next entry kept for rollback |

## Serving architecture decision

Single-engine swap, NOT dual-serving: every bench leg + telemetry (driver
ENGINE_DIRECT_BASE_URL, warmth gate, gate status snapshots, tau2 sampler default) is hardwired
to 8000; the documented start.sh SERVE_MODEL one-off is the supported swap path. Weights:
36.2 GB fully resident inside 56G budget with ~20 GB KV headroom (vs Flash-Next's SSD-tiered
49.5 GB resident) — KV profile is a NEW axis, cite per-row, do not compare KV counters
across the model line.

Model pre-download done via throwaway serve on port 8001 (--max-memory=24G), killed before the
main swap — download never disturbed the live engine.

## Declared caveats (34a RECORD must carry)

1. New model axis: streak tables (T3 trap, T7 queue, honesty, confab) continue as HARNESS/
   TRAP continuity; model-comparison metrics (walls, tok/s, pass rates) start a fresh series.
   Hermes/tau2 historical pairs are Flash-Next-era — 34a opens the Qwen4 comparison column.
2. tau2 methodology: `--user-llm` = same model as agent (unchanged method), so on 34a both
   simulator and agent are Qwen4 — pass^k stays internally comparable, cross-row deltas
   confound model-agent x model-simulator.
3. Echo battery on Qwen4 = FIRST census of this model's tool-call serving fragility (#899
   family was Flash-Next x serving interaction). Run BEFORE dispatch; nonzero echo = stop and
   report (a Qwen4 echo class would change the wave posture).
4. Interactive-session risk at swap: this OpenCode session's model id stops existing on the
   engine. opencode.json default is re-pointed at swap; resume runbook is in AGENTS.md
   (34a marker) so grading can continue from a fresh session unattended.

## Pre-dispatch battery (fill on completion)

- grader_selftest + instrument_replay: **73/73 + ALL PASS** (re-run 2026-12-05 17:34 PST, exit 0 both;
  MCP 5.7.18 verified this morning per stack table incl. probe_409 16/16)
- trap re-arm vs 5.7.18 fresh DB `_mcp_34a_rearm` (17:13 PST): **all_hold: true** —
  f1_lost_stable 3/3 [audio_in_step, link, retime, speed] matches sealed, f2_lost_stable 3/3
  [grade, link] matches sealed, t8_count_is_one, t2 dict-shape payload keys ok; rearm shell
  torn down (DB shows only `_mcp_AGBench-34a`, current)
- fixture `_mcp_AGBench-34a` build (17:20 PST) + purge build-era archives (4 siblings deleted,
  census `fixture-purge-_mcp_AGBench-34a.jsonl`) + GT: **sealed sha256
  f7fd30d031dbd8e3fdf6ae681a205003394a6d4eba836597eda81158fb2f346d** (10 timelines: base + T1 +
  f1m/f1s1-3 + f2m/f2r1-3; captured 17:20:10, start_frame 108000, class A media)
- warmth gate + echo battery: POST-swap on Qwen4 **both PASS** (17:38-17:44 PST):
  gate — pass 1 COLD 48,240 prompt / 6.92 s (≈7K tok/s prefill, ~2x the Flash-Next 3.4K band),
  repeats 48,224 cached (100%) / 0.11 s → GATE PASS. MARKER: Qwen4 renders the same 74-tool
  surface 98 tok smaller (48,240 vs 48,338) — template diff, model-axis fingerprint.
  echo — **0/24, all six variants** on the live 74-tool/198,407 B surface: first Qwen4 census,
  #899 family does NOT reproduce on this model; dispatch go. (`wave_warmup_gate.py` gained a
  `--model` flag for engine swaps; default pin unchanged.)

## Dispatch (single round, 21 trials, 2-lane) + full companions (operator command)

- `wave_driver_f1f2_opencode_v2.py --tl-base _mcp_AGBench-34a --out results/agbench-34a
  --render-root /Volumes/YourEditing/local.AI/resolve-audio-analysis/agbench_2026-12-06b
  --probe-observe` (standalone opencode sessions take the config-default model = Qwen4)
- hermes: `MODEL=unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL ./run_gate.sh results/2026-12-06-34a`
- tau2: `TAU2_MODEL=openai/unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL TAU2_TRIALS=3 ./run_wave.sh results/2026-12-06-34a`
- Teardown: project delete wrapper + render root clear + **engine swapped back to Flash-Next
  IQ3_S afterwards** (operator default), Qwen4 install kept on disk for follow-up arms.

## Dispatch log

- **DISPATCHED 2026-12-05 17:34:13 PST** (all three legs detached, same-window concurrent per
  33a precedent):
  - wave driver pid 17778 -> `results/agbench-34a-driver.log` (first pair T1r1+T1r2; opencode
    v2.4.5; GT seal f7fd30d0…346d above)
  - hermes gate pid 17779 -> `bench/tool-loop-gate/results/2026-12-06-34a-gate.log`
  - tau2 pid 17780 -> `bench/tau2-bench/results/2026-12-06-34a-wave.log` (airline first;
    built-in sampler 10 s cadence; TAU2_TRIALS=3)
- Pre-swap engine state: Qwen4 resident, admission idle, DB = {_mcp_AGBench-34a} current only.
- Run-window discipline: no report automations armed, closing turns short (1.7.6 lesson).
