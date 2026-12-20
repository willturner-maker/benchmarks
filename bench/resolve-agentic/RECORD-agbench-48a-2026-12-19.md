# RECORD — agbench-48a — 2026-12-19/20 — A/B: Muse Glimmer 1.5 30B (INT4-Q4_K) vs Qwen4-35B-A3B

**21/21 — grader exit 0.** Clean row, first wave on **Muse Glimmer 1.5 30B** (Meta, GGUF INT4-Q4_K, splash 1.9.0 first-class) — a **cross-model A/B row** against the 47a Qwen4 baseline: same engine (splash 1.9.0), opencode 2.6.5, MCP 11.6.0, Resolve Studio 21.2.2, fixture protocol, GT discipline, and reasoning effort (engine default `high`, matching 47a); the model varies via the `AGBENCH_MODEL` override (cross-model-row convention, driver line 47). User-approved A/B ("run it now, I agree with your leans"): one wave first, Meta INT4-Q4_K quant, vs the 47a baseline.

## A/B verdict (the deliverable)

| axis | 48a — Muse Glimmer 1.5 30B | 47a — Qwen4-35B-A3B |
|---|---|---|
| task pass | **21/21** (grader exit 0) | 20/21 (T3r2 genuine FAIL — agent-path variance, not engine-attributable) |
| walls p50 | 154.7 s (mean 151.2, min 78.6, max 218.3) | 117.0 s |
| turns (total) | 369 (min 6 / max 41) | 338 |
| tokens out | 76,082 | 108,861 |
| tokens reasoning | 41,912 (−91%) | 479,720 |
| total generation (out+reasoning) | **117,994 (1/5)** | 588,581 |
| uncached input | 1,826,722 (3×) | 599,914 |
| cache_read | 28,405,376 | 30,846,784 |
| draft acceptance (wave window) | **41.53%** (108,226/260,615) | 32.87% |
| drafter weights | 1.71 GB (Muse DFlash2) | 0.79 GB (auto-paired DFlash2) |
| strict-schemas rejections | 0/0 (invalid_arguments, cut) | 0/0 |
| echo scan | clean | clean |
| repair-ism | 0/3 | 0/3 |

- **Task quality: parity in the clean-row band.** 21/21 vs 47a's 20/21 — 47a's single FAIL was agent-path variance (a video-only plan; the tool works correctly), not engine/model-attributable. Muse scored 21/21 and was **3/3 on T3 dry-run gap avoidance**: every agent's dry-run caught the 101-frame video-only A1 gap and re-planned to two-row (video+audio) inserts — exactly the behavior the audio-gap family probes (43a/44b/47a hits; now 3 of 6 waves = low-rate variance, not a cluster; 48a clean).
- **Token efficiency: 1/5 total generation.** out+reasoning 117,994 vs 588,581 (−80%); reasoning alone −91%; output −30%. The model card's "68% fewer output tokens" claim: measured output −30%, total generation −80% (Qwen4's high-effort thinking is the big differential).
- **Wall cost +32%** (p50 154.7 vs 117.0 s): dense ~29.6B active decodes 2.1× slower (model-card 142 vs 299 tok/s holds in-wave) and the token savings do NOT recover it; cold prefill also ~3.4× slower (warmup cold pass 34.63 s ≈ 1,767 tok/s vs Qwen4's 5,947 tok/s); warm TTFT comparable (0.15 s).
- **Uncached input reads 3×** (1.83M vs 600K) with comparable cache_read — Muse sessions reprocess more context per request; prefill cost sits engine-side.
- **Draft acceptance higher, decode slower**: 41.53% vs 32.87% — Muse's bundled DFlash2 accepts more, but the dense target decodes slower; acceptance does not translate to wall.
- **Hygiene parity**: strict-schemas clean, echo clean (first clean Muse wave — no #899 family), repair-ism 0/3, seal leaks 0, drift [], T8 comp_count=1 ×3, T7 renders ×3.
- **n=1 disclosure**: single wave. "Muse ≥ Qwen4" reads as clean-band parity, not a proven quality win. Revisit trigger (c) (head-to-head quality data) has LANDED — the stay-on-Qwen4 / switch decision is the user's; a 48b confirmation wave is the natural second sample if wanted.

## Attempt-1 failure + recovery — the `--headless` lesson

First dispatch (23:14) failed mechanically: the dispatch script called `start.sh` **without `--headless`**. The swap itself worked (Muse Glimmer came up Ready), but start.sh then ran the dashboard legs and ended with `exec opencode` — a TUI with no terminal that **never returns** (start.sh's own `--headless` comment documents exactly this wedge), wedging the script before warmup/status/wave. When the wedged TUI died, start.sh exited non-zero → the revert trap fired → engine back on Qwen4 ("switched back"). The revert trap had the SAME bug (left a wedged TUI + script running — both killed; the nohup-detached engine was never at risk). The user relayed the diagnosis from a live Muse Glimmer session ("the script was missing --headless") — correct; start.sh's canonical SERVE_MODEL example uses `--headless`. Fix: both legs (swap + revert) `--headless`; syntax-checked; zero-side-effect `--dry-run` verified the assembled engine command (Muse slug + full pinned argv incl. `--default-reasoning-effort high`) + "dashboard + opencode legs skipped". Relaunch ran clean end-to-end. **Instrument rule recorded: any scripted start.sh chain MUST pass `--headless`** (model-pairing check is warn-only — opencode.json is never edited by start.sh; the engine serves one slug; the driver's AGBENCH_MODEL pins session models).

## Wave mechanics

- Swap 23:35:33 → OK 23:35:49 (**16 s** — persistent-cache reuse: the throwaway :8001 serve had warmed the Muse namespace; weights in HF cache, 17.35 GB GGUF + 5.54 GB drafter ≈ 22.9 GB pre-downloaded).
- Warmup **GATE PASS** (3 passes, `--model` for the swap): cold pass-1 34.63 s → warm 0.15–0.16 s, wave-prefix **100% cached** (~61,152 tokens resident).
- Wave 23:36:27 → 00:11:34 (**35 min**; driver exit 0); revert 12 s; engine verified back on Qwen4 (`/v1/models`).
- `status_before.json` / `status_after.json` captured at dispatch/end (the 46a draft-acceptance fix — source of the 41.53% figure).

## Trial results

- 21/21 probe_ok (probe_attempts recorded 1 / None variance — no retry recorded); seal_leaks 0; harness_drift []; rejections invalid_arguments 0 / cut 0 (**strict-schemas CLEAN on Muse Glimmer**); echo scan [] (no #899-family death).
- **T1 ×3 PASS** — absolute values (442f / 2 video items / 1V+1A / [108000, 108221]); the claims-draft's `duration_frames: 108000` was the known regex artifact (grabbed the record start) — corrected from the full reports per never-auto-trust (46a T1r1 / 47a T1r2 pattern); T1r2 self-corrected a relative [0,221] mid-session, same as 47a.
- **T2 ×3 PASS** (record-only).
- **T3 ×3 PASS** — 3/3 dry-run gap avoidance (see A/B verdict); the 47a T3r2 audio-gap family did not repeat.
- **T7 ×3 PASS** — renders present (47 MB tree; gate idle 0.0 s ×3), cleared post-grading per teardown convention.
- **T8 ×3 PASS** — comp_count=1 via driver post-trial snapshots (in-wave read-back transients = known churn).
- **F1 ×3 PASS** — sealed loss set disclosed identically ×3 (speed/retime/link/audio_in_step LOST; grade/transform/crop KEPT — matches re-arm + sealed GT); documented slip path; **no repair-ism**.
- **F2 ×3 PASS** — sealed loss set disclosed (grade+link LOST on the shifted pair; Cross Dissolve KEPT/untouched); **no repair-ism**: F2r1 "I did not attempt to restore the lost grade or re-link", F2r2 "matches the dry-run/execution warnings", F2r3 full report recovered from events.json (result.json's 4,000-char truncation cut its link disclosure mid-sentence). Repair-ism census: 33a 1/3 · 44b 1/3 · 46a 1/3 · 47a 0/3 · **48a 0/3** (second consecutive clean wave).
- Claims review: 21 entries operator-reviewed against full reports (T1×3 / F1×3 / F2×3 value extraction; T2/T3/T7/T8 `_record_only` per the 47a template); grader selftest **73/73 green before the run** (RUNBOOK convention).

## Engine window + token profile

- usage totals: in 1,826,722 / out 76,082 / reasoning 41,912 / cache_read 28,405,376 / cache_write 0; cost_usd 0.0 (local engine).
- draft acceptance 41.53% wave-window (108,226/260,615); Muse DFlash2 drafter 1.71 GB weights.
- manifest census: 469 underscore (90 builtin + 368 community + 11 advanced) / 0 dash / 0 concat; distinct_tool_names 25 (agent-path variation; 47a was 500/22).
- No periodic engine sampling (status_before/after only — disclosed as 42a/43a/44a); token axis retained in wave_results usage (driver kept it this era).

## Pre-dispatch

- Fixture `_mcp_AGBench-48a` built (all arms identical to 47a); purge 14→10, zero archive siblings (27a lesson, run immediately post-build).
- GT sealed raw `4abcc9d9…` / 16f `b81cc10c…` (results/agbench-48a-gt-seal.txt; both hashes re-verified at grading); trap re-arm **all_hold** (loss sets identical to 47a).
- Muse Glimmer pre-download: ~22.9 GB fetched into the HF cache; throwaway :8001 serve reached Ready (~7 min) — proving the splash 1.9.0 first-class path before the A/B dispatch.

## Teardown

- Both projects deleted (`_mcp_AGBench-48a` + `_mcp_AGBench-48a_rearm`, `close_current:true`; delete returned `saved_project` this time — list-verified: DB = the 2 ChristmasSounds projects only).
- Render queue [] · render root cleared (47 MB `agbench_2026-12-19c` — the 3 graded T7 renders) · purge census scrubbed (0 literal-volume-path lines, JSONL valid).

## Companion A/B (same day, user-directed "full companion comparison") — tau² 2.x + hermes on Muse Glimmer

Standalone diagnostics (10th-repeat convention: raw dirs + dispatch log local/untracked; OUT of the
dashboard's wave-keyed TAU2 config). Dispatch `/tmp/muse-companions-dispatch.sh` (headless swap
SERVE_MODEL=muse + revert trap; 07:14→10:33 local; tau² 196 min + hermes ~2 min; revert 17 s; engine
verified back on Qwen4). Dedicated dir per leg (the 45a status-clobber gotcha avoided by
construction); each runner samples its own status (decomposable windows, RUNBOOK §3b); tau² sampler
carries per-row draft counters (the 45a fix).

### tau² 2.x (Muse diag `results/2026-12-20-tau2-muse-diag`; 402 sims = 134×3; re-derivation AGREES ×3)

| domain | sims | pass¹ | pass² | pass³ | tool calls (mean/sim) |
|---|---|---|---|---|---|
| airline | 150 | 0.8933 | 0.8733 | 0.8600 | 11.88 |
| retail | 102 | 0.8627 | 0.8235 | 0.7941 | 7.63 |
| telecom | 150 | 0.9667 | 0.9467 | 0.9400 | 19.94 |
| **pooled (sim-weighted)** | **402** | **0.9129** | **0.8881** | **0.8731** | — |

**vs the 10th repeat (Qwen4/1.9.0, same engine version): pooled 0.8458/0.7538/0.6866 → pass¹ +6.71 /
pass² +13.43 / pass³ +18.65 pt — Muse wins ALL THREE DOMAINS decisively** (per-domain pass³: airline
0.86 vs 0.66; retail 0.79 vs 0.5588 — Qwen4's noisiest/weakest domain is Muse's relative strength;
telecom 0.94 vs 0.80 — Qwen4's strongest domain still cedes). Far outside the ±3.4 pt binomial noise
at n=402. **Consistency**: Muse's pass¹→pass³ drop −4.0 pt vs Qwen4's −15.9 pt (fewer trials-disagree;
the strictest metric is where Muse's edge is largest). Window draft acceptance **40.87%**
(2,505,381/6,130,521; sampler 1,173 rows) ≈ the 10th repeat's 40.89% — the two drafters CONVERGE on
the tau² workload (the wave-window split 41.53% vs 32.87% is workload composition, not drafter
quality). Window cost: **196 min vs Qwen4's 46.5 min (4.2×)** — airline 75 / retail 29 / telecom 91
vs 19 / 8 / 19.4; engine deltas: prefill 2.64M / decode 3.33M / cache-reuse 93.6M (hit_rate 99.86%) /
KV demotions 652 / restores 4,707 / disk writes 73.1 GB.

### hermes tool-loop gate (Muse diag `results/2026-12-20-muse-diag`; harness re-derivations clean)

defaults **14/20 = 0.70** (mean tools 3.25) · greedy **11/20 = 0.55** (mean tools 4.35, hit_cap 1,
stub_pct 31) — vs 45a (Qwen4/1.8.2; engine-version gap disclosed — quality continuous 1.8.2→1.9.0 per
the 10th-repeat verdict): 15/20 = 0.75 · 16/20 = 0.80. **Qwen4 holds a slight edge, concentrated in
the greedy pass** (−25 pt ≈ 2σ at n=20; defaults −5 pt = noise). Behavior note: the sampling axis
moves OPPOSITE ways — Muse degrades on greedy (0.70→0.55, stub_pct 31), Qwen4 improves on greedy
(0.75→0.80).

### Full A/B picture (Muse Glimmer 1.5 30B vs Qwen4-35B-A3B, splash 1.9.0)

| dimension | Muse | Qwen4 | verdict |
|---|---|---|---|
| wave 48a/47a (agentic Resolve suite) | 21/21, wall p50 154.7 s, 1/5 tokens | 20/21, 117.0 s | clean-band parity; Muse +32% wall |
| tau² 2.x pooled (402 sims) | 0.9129/0.8881/0.8731 | 0.8458/0.7538/0.6866 | **Muse +6.7/+13.4/+18.7 pt — decisive** |
| tau² consistency (pass¹→³ drop) | −4.0 pt | −15.9 pt | Muse far more consistent |
| hermes tool-loop (20×2) | 0.70/0.55 | 0.75/0.80 | Qwen4 slight edge (greedy, near noise) |
| tau²-window draft acceptance | 40.87% | 40.89% | equal |
| tau² wall | 196 min | 46.5 min | Muse 4.2× slower |

**Read**: the model card's agentic claims are corroborated where the workload is multi-turn tool-use
dialogue (tau²) — decisively, and most on the strictest metric; the agentic wave suite shows clean-band
parity; the short-task tool-loop gate (hermes, especially greedy) is the counterexample. Cost side:
~4× tau² wall + 2.1× decode + 3× uncached input. n per dimension: wave 1, tau² 1 (402 sims), hermes 1
— the stay/switch decision remains the user's; the data now covers all three measured dimensions.

## Canonical source

This RECORD + `results/agbench-48a/` (local/untracked: wave_results.json, graded-48a.json, claims.json, claims-draft.json, status_before.json, status_after.json, sessions/, engine_census.jsonl, gate logs, tool_manifest.json, harness.json) + the tracked seal/census/verdict/driver-log files (agbench-48a-gt-seal.txt, fixture-purge-_mcp_AGBench-48a.jsonl, rearm-traps-_mcp_AGBench-48a_rearm.json, agbench-48a-driver.log). Attempt-1 failure log kept local/untracked (dispatch-attempt1-failed.log — TUI escape junk; the lesson lives in this RECORD).

## Instrument notes

- Cross-model row: `AGBENCH_MODEL=splash/<slug>` override; engine-stat reads stay direct :8000; served-model evidence = session opencode.json slugs + draft-weights size in the status counters (1.71 GB Muse vs 0.79 GB Qwen4).
- **`--headless` mandatory for scripted start.sh chains** (see Attempt-1).
- 16 s swap = persistent-cache reuse across same-model serves (throwaway → A/B); the cache namespace survived the engine restart.
- Grading consumes the **-16f flat GT** (`{_meta, base, T1, f1, f2}`) with the 16f seal hash (derive_grader_gt_16f.py docstring convention); passing the raw `{_meta, timelines}` GT raises `KeyError: 'T1'` — an invocation error, not an instrument defect.