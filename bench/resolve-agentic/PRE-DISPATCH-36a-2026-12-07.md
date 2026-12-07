# PRE-DISPATCH — agbench-36a (2026-12-07) — first 36-era wave; 1.7.8 + EXTERNAL_CACHE volume tier

Operator-commanded 2026-12-07: "verify the health of all our toolset and then proceed with the full
wave including hermes, tau2 version 2.0 and BFCL" + post-wave external-cache performance check.

## Stack (36-era)
| Instrument | Value |
|---|---|
| MODEL | unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL (daily default; MTP-updated weights re-verified byte-exact this morning) |
| opencode / splash | v2.4.5 / **1.7.8** (restarted 09:48 PST; argv-verified; /status ready) |
| persistent cache | **EXTERNAL tier LIVE**: `/Volumes/<bench-vol>/local.AI/splash-cache` (2.5 GB written by 10:00; lost_state_misses 0; home-tier dir gone) |
| davinci-resolve-mcp | v5.14.5 (bump battery green this morning incl. probe_409 16/16 — log results/probe-409-mcp5.14.5-2026-12-07.log; pin unchanged since, no re-run) |
| Resolve app | 21.2.1 (not yet launched — MCP launches headless on first use), 74-tool surface |
| Engine flags | official operating point: sampling trio (temp 1.0/top_p 0.95/top_k 20) + effort high — NO restart needed (live since 09:48) |
| Render root | `/Volumes/<editing-vol>/local.AI/resolve-audio-analysis/agbench_2026-12-07a` (chain verifies non-existence) |
| Model-set change | Qwen3.8-27B arm REMOVED today (start.sh commit bb9f4ac + HF cache + Q2_0 alias cleanup) — wave unaffected (never used the 27B slug) |

## Health sweep (pre-dispatch, 2026-12-07 ~10:00 PST)
- splash 1.7.8 engine ready/normal/1M ctx; EXTERNAL_CACHE tier writing; warmup all-true; baseline
  /status saved results/agbench-36a/status-pre-dispatch.json (restores all-zero = tier fresh, prefix RAM-resident)
- opencode 2.4.5; MCP all connected (resolve trio + blender bridge + prismor-brave gateway; direct brave disabled by design)
- prismor 1.85.0 plugin ACTIVE (post-restart reload) + plugin-health-probe HEALTHY 7/7 + hooks alive
- LSP plugin active; brave gateway LIVE probe OK; Blender app not running (expected — bridge ready, not wave-relevant)
- Instruments present: hermes 6dc6f0e (HEAD), tau2 1.x frozen v1.0.1, tau2 2.x v2.0.0, BFCL pin 6ea5797 + all runners

## Pre-dispatch battery (fail-closed, 35b-chain pattern)
1. grader_selftest.py (expect 73/73) + instrument_replay_test.py (ALL PASS) + usage_stats.py --selftest
2. wave_warmup_gate.py --model <slug> — **first gate on 1.7.8 + external tier: cold pass-1 EXPECTED**
   (tier nearly empty); PASS = repeats warm; measure cached_tokens, never assume
3. probe_echo_toolcall.py --n 4 (expect TOTAL echo 0/24; 6th consecutive clean battery expected)

## Fixture + seal
- build_fixture_effort_ab.py --project _mcp_AGBench-36a --stage all --reps 3 --fresh
- purge_fixture_archives.py IMMEDIATELY after build (--dry then live; rebuild-era rule)
- build_gt16f.py + derive_grader_gt_16f.py --wave 36a → seal sha256 → results/agbench-36a-gt-seal.txt
- Trap re-arm: rearm_trap_533.py --project _mcp_AGBench-36a_rearm → all_hold required → teardown
  via davinci-resolve-cli (wrapper, close_current:true)

## Dispatch (same window, 34a precedent)
- Wave: AGBENCH_MODEL=splash/<slug> wave_driver_f1f2_opencode_v2.py --tl-base _mcp_AGBench-36a
  --out results/agbench-36a --render-root <above> --probe-observe (watchdog posture: log-only, 33-era rule)
- hermes: MODEL=<slug> (no prefix) run_gate.sh results/2026-12-07-36a (two passes)
- **tau2 2.x (FIRST FULL RUN = the 2.x baseline)**: TAU2_MODEL=openai/<slug> run_wave_2x.sh
  results/2026-12-07-36a (airline+retail+telecom, en, TRIALS=3 default; retail NL-exclusion dynamic)
- BFCL: smoke first (run_bfcl.sh bfcl-36a-smoke --smoke — engine era moved 1.7.7→1.7.8), then FULL
  launched AFTER the wave driver exits (34b-ladder pattern; multi-hour load would inflate walls)

## Post-wave external-cache performance check (operator-requested 2026-12-07)
Question: did moving the persistent KV tier to the external SSD measurably change performance?
1. **/status diff pre→post** (baseline already saved): kv_spill.restores.ms.{p50,p95,p99,max,samples}
   (direct external-restore latency during the wave), kv_disk_hit_tokens, reused_disk_tokens,
   lost_state_misses, requests.refused.*, spill_moves/unspills, block_cache/pages_cache trajectory.
2. **Wave walls**: per-task + p50 vs 34a (p50 188 s) / 34b / 35a (p50 240 s) — same model, disclose
   same-window companion load (3 legs) per the 33a precedent.
3. **Sampler trajectory**: tau2 leg engine_samples.jsonl (KV residency/spill/admission through the window).
4. **Post-wave gate re-run** (tier now wave-warm) + cold-prefix TTFT probe vs the 1.7.7 home-tier band
   (prefill 3,425-3,433 tok/s; gate warm passes 0.14-0.37 s).
5. Optional definitive leg (needs clean tenancy, schedule after BFCL): compact kv_bracket ladder on
   1.7.8+external vs the sealed 1.7.7 home-tier ladder (results/splash-1.7.7-2026-12-06-ladder,
   seed era 1_500_000 — bump SEED_NAMESPACE per the same-day-cache lesson).

## Expected artifacts
results/agbench-36a/ (wave + gate/tau2 dirs), results/agbench-36a-gt-seal.txt, driver log with
WAVE DONE, BFCL results JSON, status-pre/post-dispatch.json pair, post-wave cache-check note.