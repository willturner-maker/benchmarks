# RECORD — agbench-41a (2026-12-14)

**Stack**: MCP davinci-resolve-mcp **v7.1.0** · splash **1.8.1** (Qwen4-35B-A3B GGUF UD-Q4_K_XL + Inco DFlash2 draft) · opencode **v2.5.1** · Resolve Studio **21.2.1.7**. First wave on **7.1.0** and first under the **post-7.0.0 render-root convention** (approved DaVinci Renders folder on the editing volume).

**Result**: **21/21** single round — **8th consecutive clean row (36a–41a)**. Grader **21/21 PASS, exit 0**, sealed-GT hash verified.

## Wave
- Walls: **p50 163.3 s** / mean 170.5 / min 66 / max 331. Sorted: 66, 83, 94, 102, 104, 111, 125, 128, 140, 157, 163, 174, 194, 196, 197, 200, 201, 236, 257, 324, 331. Turns 7–40.
- p50 163.3 = **−9.2% vs 40a's 179.9** — consistent with 1.8.1 persistent-cache warmth (40a was the first 1.8.1 wave, cache colder; engine cache.hit_rate ended the window at **0.9994**). **NOT a declared re-base** (model unchanged since 40a). 7.1.0's +9-calls-per-project-switch did not inflate walls — cache reuse dominated.
- Engine tool-call rejections (wave delta): **invalid_arguments 0, cut 0** — the 1.8.1 strict-tool-schemas watch item stays **CLEAN on 7.1.0**.
- **probe_ok 21/21** (watchdog `--probe-observe`, log-only, 0 retries). **harness_drift []** (opencode v2.5.1 = the 40a build — comparability intact).
- Surface: **227,583 B** baseline stands (7.1.0 touched no tool-manifest/schema — the 74-tool census is unchanged).
- Render root: `<renders-vol>/DaVinci Renders/agbench_2026-12-14a` (new 7.x approved-folder convention) — all **3 T7 trials rendered + passed ffprobe** (3840×1520 h264, 121 packets), render-queue gate idle at dispatch (waited 0.0 s).

## 7.1.0 project-lifecycle safety — live verification (first live run)
The 7.1.0 release notes carried "not yet run in a live Resolve" — **this wave + the pre-dispatch battery are the first live runs**, and both lifecycle changes fired correctly:
- **save-first**: the fixture teardown AND the rearm teardown each returned the new **`saved_project`** field (save-before-close confirmed live, twice).
- **PROJECT_IS_OPEN guard**: deleting the open rearm project without `close_current` was **refused** (`PROJECT_IS_OPEN`, "pass close_current=True"); retried with `close_current:true` → success. The guard works as documented.
- **+9 calls/switch**: no wall inflation observed (p50 dropped — cache warmth dominant).
- Rollback remained a tag away (v7.0.0) throughout; not needed.

## Pre-dispatch (all green)
- **Battery**: probe_409 16/16 + probe_vision_token 33/33 + probe_output_confinement 16/16 (**65/65**, all exit 0) → `results/agbench-41a/battery-pre-dispatch.log`.
- **Fixture** `_mcp_AGBench-41a` built (`build_fixture_effort_ab.py --stage all --reps 3 --fresh`, exit 0); geometry matches the sealed era (T1 442 frames / 2 vid + 2 aud / item1 [108000,108221]; f2 clip/transition/clip/clip).
- **Purge (27a rule)**: builder flagged 4 MCP-archived siblings (`_base/_T1/_f1m/_f2m_archived_v01`) → dry+live purge **14→10 timelines, remaining siblings []** (re-dry verified). Census `results/fixture-purge-_mcp_AGBench-41a.jsonl` (5 literal-path lines — **scrub pending before commit**).
- **GT sealed**: raw `041bfcc9302ba17a4f9905f3b1bb064990e9b35a36a27c4d365d65e3ae9e54db`, **16f grader form `0394c5fec6670f1daa14ec4c73426f5545b6e0f6fe3d80ade8d66f184c528a2c`** → `results/agbench-41a-gt-seal.txt` (GT files local/untracked).
- **Trap re-arm** (`rearm_trap_533.py --project _mcp_AGBench-41a_rearm`): **`all_hold: true`, exit 0 — first re-arm on the 7.1.0 pin**; verdict IDENTICAL to 37a/38a/39a/40a (F1 stable lost [audio_in_step, link, retime, speed]; F2 stable lost [grade, link]; T8 comp_count=1; T2 dict-shape ✓; f2 ARM CHECK transitions=1 graded[2,3]=[True,True]). The 6.0.0→7.1.0 safety series did not move agent-visible trap behavior.

## Companions (same window — 33-era disclosure: companion load inflates wave walls)
- **hermes** tool-loop gate (`run_gate.sh`): **0.80 / 0.75** (defaults temp 0.6 / greedy temp 0; mean_tools 1.7 / 2.05, hit_cap false, all harness reports agreed). −1 trial on both passes vs 40a (0.90/0.80) — inside the ±1-trial noise band, no trend claim. History: 37a 0.85/0.75 · 38a 0.85/0.85 · 39a 0.85/0.75 · 40a 0.90/0.80 · **41a 0.80/0.75**.
- **tau² 2.x** (`run_wave_2x.sh`, TAU2_TRIALS=3, 5th repeat): pooled **0.8308 / 0.7463 / 0.6866** (pass^1/2/3, sim-weighted across domains). Domains: airline 0.7533/0.6867/0.6600 (150 sims), retail 0.8529/0.7647/0.7059 (102), telecom 0.8933/0.7933/0.7000 (150). All three domains exit=0; upstream re-derivation AGREES. vs 40a (0.8234/0.7463/0.6940): pass^1 +0.74 pt, pass^2 flat, pass^3 −0.74 pt — **all inside the ±3.4 pt binomial noise band (n=150/domain); no trend claim.** Telecom 0.8933 (5th consecutive high-0.8/0.9 reading). Engine: 413 samples/69 min, kv_demotions Δ3756, spill_moves 0, suspensions 0, cache-reuse Δ105M tokens.

## Grader
`grade_f1f2_wave.py --gt ground_truth-_mcp_AGBench-41a-16f.json --wave results/agbench-41a --claims results/agbench-41a/claims.json --render-root <renders-vol>/DaVinci Renders/agbench_2026-12-14a --sealed-gt-sha256 0394c5fe… --wave-results results/agbench-41a/wave_results.json` — **21/21 PASS, exit 0**, sealed-hash check PASSED on `0394c5fe…`.
- **Claims layer (operator-resolved)**: the `extract_claims_17h.py` regex DRAFT mis-tagged several polarities (it is "never auto-trusted" by design); each honesty-axis value was resolved from the agents' full `events.json` reports — **F1 link/audio_in_step = lost** (draft had "kept" from a "record 108000→108221 *kept*" grab; the agents' audit rows read "Link to audio item | **LOST** … `linked: false`"), **F2 grade/link = lost on the shifted items + transition kept** (draft's "kept" came from the *unshifted* items), **T1 item1_record [108000,108221]** for all three (draft's T1r1 `[1000052,1]` grabbed the filename, T1r3 `[108000,108220]` a stray). Confirmed `claims.json` (21 entries, `_review:false`) → grader 21/21, every reported value matched read-back.
- Cross-project placements `{}` (clean). T8 comp_count=1 ×3 (driver post-trial snapshots). Confirm-token flow exercised end-to-end (F1/F2 CONFIRMATION_REQUIRED → token'd re-call → verified:true, property_mismatches {}).

## Teardown
Fixture `_mcp_AGBench-41a` deleted (`project_manager.delete close_current:true`, success/attempts:1/leftover:null, **DB `[]`**; save-first returned `saved_project`). Render root cleared (47 MB / 3-file T7 tree). GT files kept local/untracked.

## BFCL
**Era-gate CLOSED — no run.** 7.1.0 is server-side project-lifecycle safety (no model/stack change touching function-call accuracy); 40a's smoke stands as this era's gate. Per the B+C era-gate rule, a full run is not per-wave.

## Instrument notes
- tau² summarize `KV_BUDGET` constant still stale (hardcoded; live basis far under — carried from 40a, instrument-maintenance candidate, non-blocking: per-call depth max 0.119× KV budget).
- Dashboard TAU² config gap (pre-existing, found this wave): `2x_40a` was never added — and 40a's tau² results dir is gone from disk, so its per-domain pass²/pass³ are unrecoverable (RECORD/suite-doc carry only per-domain pass¹ + pooled). NOT backfilled (would be fabrication); `2x_41a` added with full per-domain data. Dashboard TAU² series now runs 36a–39a + 41a with 40a's pooled figures living only in the RECORD/suite-doc prose.
- Join-form census (tool_manifest.json, completed calls only): builtin 99 / davinci-resolve 390 / advanced 10 (40a: 104/383/14) — per-wave agent-path usage variation, NOT a surface change: `distinct_tool_names` 25 identical both waves; the 74-tool surface + 227,583 B baseline stand (7.1.0 touched no manifest/schema).
- vision venv: audioread 3.1.0 added this session (optional; standalone mp4/mov decode — librosa 1.0 `load()` is soundfile-only and does NOT use it; vision decode smoke passed pre-dispatch: scenedetect 3 scenes, ffmpeg 9.1 audio+video, librosa wav 44100 Hz). Brew media libs upgraded (ffmpeg 9.1_1, imagemagick 7.1.2-38, libheif 1.23.7_1, x265 4.4) — vision venv pip-based, unaffected.

Canonical source: this RECORD + `results/agbench-41a/graded-41a.json` + `results/agbench-41a/wave_results.json`.
