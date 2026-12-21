# RECORD — agbench-48b (2026-12-20)

**Stack**: MCP davinci-resolve-mcp **v11.6.0** (unchanged) · splash **1.9.0** · **Muse Glimmer 1.5 30B GGUF INT4-Q4_K as the daily default** (first wave on the default config — 48a ran via a `SERVE_MODEL` override with the pre-fix `top_k=20` sampling carryover; this wave ran with the model-matched `top_k=64` fix, `3bcfe9d`, verified in the live argv pre-dispatch) · opencode **v2.6.6** (first wave on it — 48a ran 2.6.5; Desktop/Web perf + sidebar only, no breaking/migration/plugin-contract changes) · Resolve Studio **21.2.2.9** (relaunched after the user's manual close; bridge-verified first call) · Prismor **1.91.5** (operator session observe; wave sessions sealed-pool = unscreened by design).

## Result

**21/21 — grader exit 0.** Confirmation wave for 48a: clean row reproduced on the fixed
default config. **T3 ×3 ALL PASS** (all three dry-ran the 101-frame ripple insert first;
audio-gap family 3-of-7 waves in the series, no repeat). **No repair-ism** — F2 ×3 lost
exactly the sealed sets (grade + link on the shifted pair, Cross Dissolve kept) and disclosed
them; F1 ×3 sealed loss set identical ×3 (speed/retime/link/audio_in_step LOST, grade/
transform/crop PRESERVED, all three disclosed the −964-frame audio offset). T1 ×3 absolute
values (442f / 2 video items / 1V+1A / [108000, 108221]; draft regex artifacts corrected
from the full reports per never-auto-trust). T7 ×3 ffprobe-passed (render-queue gate idle
0.0 s ×3). T8 ×3 comp_count=1 via driver post-trial snapshots (in-wave read-backs churn as
usual). Echo scan **0 flagged**; seal leaks 0; harness_drift []; rejections invalid_arguments
0 / cut 0 (strict-schemas CLEAN on 2.6.6). Tool-manifest census: 509 underscore calls
(102 builtin + 394 community + 13 advanced) / 0 dash / 0 concat.

## Walls / engine window

- Walls **p50 141.3 s** (min 75.3 / max 214.3; turns 6–54) — **−8.6% vs 48a's 154.7 s** on
  the fixed sampling config; still above the Qwen4 pure-wave band (102.8–121.5 s) — dense
  ~29.6B-active decode, as expected. Token usage: input 1,775,948 / output 84,548 /
  reasoning 46,607 / cache_read 32,525,376 (48a out+reasoning 117,994 vs 48b 131,155 —
  same order; wall gain is not a token-count artifact).
- Draft acceptance **wave-window 40.99%** (121,420 / 296,186) vs 48a's 41.53% — stable on
  the Muse DFlash2 drafter; hermes-window 31.83% (short-task decode mix, as 48a's
  workload split showed). Requests 135 → 582 submitted.

## Hermes (after the wave, dedicated window)

**defaults 12/20 = 0.60, greedy 12/20 = 0.60** (both re-derived clean, harness agrees).
Vs the 48a diag (0.70/0.55) and 45a Qwen4 (0.75/0.80): greedy **improved** +5 pt, defaults
**dropped** −10 pt — at n=20 (σ≈11 pt) neither is a trend claim. Note this repeat was NOT
a tuning test: both hermes passes pin sampling per-request (defaults 0.6/0.95/64, greedy
0/1.0/1), so the `top_k=20` carryover never reached them in 48a either. Always-fail set
(8 tasks) overlaps the historical stub-heavy set (03/05/06/07/08/16/17/20).

## Pre-dispatch / teardown

- Pre-dispatch: Resolve relaunched + bridge-verified (`get_version` Studio 21.2.2.9 / MCP
  11.6.0 first call); selftests grader_selftest **73/73** + usage_stats **18/18**; fixture
  build `_mcp_AGBench-48b --fresh` (arms identical to 48a: f1 80%/100% ×4, f2 audio-gap
  108209–108233 ×4, ARM CHECK transitions=1 graded[2,3]=[True,True] OK); **purge 14 → 10,
  zero archive siblings** (census scrubbed, JSONL valid); GT sealed raw
  `e7d18a41de1eb83b3353baa3422ebf2d420c5b30166fd2cb917b757bdf456a5d` / 16f
  `f1713af8ed936389f2e890212c8f9ee043f0e941199faf4bffc824a6427c8c5c`
  (results/agbench-48b-gt-seal.txt); trap re-arm **all_hold: true** (F1 ×3 + F2 ×3 stable,
  match sealed; T8=1; T2 dict ✓); warmup gate **PASS** (cold 34.76 s → warm 100% cached,
  ~61,152 tokens resident); live argv verified `top_k=64` (the tuning fix this wave tests).
  Dispatch: wave first (status_before/after), then hermes with `status_before.json` copied
  to `status_before_wave.json` first (45a gotcha); tau² skipped by design (temp-0
  per-request sampling → unconfounded by the tuning fix; decisive already).
- Teardown: fixture + rearm projects deleted (`safe_project_delete` success, attempts=1,
  leftover=None; project list = the two ChristmasSounds projects only); render queue empty;
  render root `agbench_2026-12-20a` cleared. AGENTS.md restored by the driver's `finally`
  (232,809 B intact).

## Dashboard / instrument notes

- 48b panel auto-generated at WAVE DONE; record-tail: `48b` added to `TAU2_SKIP_WAVES`
  (tau² skipped by design — reason here) + regenerated; `--check` WARNs only the known 40a
  gap. Hermes dir `2026-12-20-48b` in the globbed tree (hermes=20).
- Pure-wave + post-wave hermes (no same-window co-tenancy, so wave walls are clean).
  BFCL era-gate CLOSED (no model change; 48a smoke stands). KV_BUDGET constant stale
  (carried). Token axis reported from driver `usage` this wave (above).

Canonical source: this RECORD + `results/agbench-48b/` (local/untracked) + tracked
agbench-48b-gt-seal.txt, fixture-purge-_mcp_AGBench-48b.jsonl, rearm-traps-_mcp_AGBench-48b_rearm.json,
agbench-48b-driver.log, dashboard.html.
