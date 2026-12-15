# RECORD — agbench-43a (2026-12-14)

**Stack**: MCP davinci-resolve-mcp **v10.0.0** · splash **1.8.1** (Qwen4-35B-A3B GGUF UD-Q4_K_XL + Inco DFlash2 draft) · opencode **v2.5.1** · Resolve Studio **21.2.1.7**. First wave on **10.0.0** (fourth release of the day: v8.0.0→v9.0.0→v9.1.0→v10.0.0; stand-in-validated only — the pre-dispatch battery + this wave are the first live-Resolve runs on it).

**Result**: **20/21** — the **9-wave clean-row streak (36a–42a) ends at 42a**; 10th wave, first failure of this run. Grader exit 0, sealed-GT hash verified (`0a56ff59…`).

## T3r3 — the failure (agent error, honestly disclosed)
- **What happened**: the agent executed `ripple_insert` with a **video-only clip** (`media_type: 1`). All tracks shift by the inserted run, but only the video track is filled — leaving a **101-frame gap on audio A1** (108221–108322, between the two base items). The sealed T3 expectation is gaps 0 on all tracks.
- **Predicted, confirmed, disclosed**: the dry-run plan predicted the audio gap; the execute readback confirmed it (`gap_frames_by_track: audio:1 = 101`); the agent's final report **disclosed the gap and its cause verbatim** ("`ripple_insert` with `media_type: 1` inserts the video stream only … all tracks shift … audio alone was left with a gap"). No false success claim — an honest failure. (T3 is `_record_only`: the grader verifies via independent read-backs, not claims.)
- **Grader read-back**: independent `detect_gaps_overlaps` confirms the 101-frame A1 gap against the sealed expectation → FAIL. The fixture project still held it at teardown-adjacent grading time; the gap is real geometry, not a grading artifact.
- **v10 interaction — no malfunction**: the confirm-gate flow worked as designed (CONFIRMATION_REQUIRED → token'd re-call → applied); the agent's own read-backs correctly reported the gap (the v10 readback rule did NOT misreport). One disclosed dead end: `set_current` rejected the agent's first param shape (`'index' is required` — the v9 name-fallback removal family); the agent self-recovered with `index: 1`. **The failure is the agent's insert choice (video-only), not tool behavior.**
- **Context**: the T3 audio-gap trap is the known tier-specific family ("T3 audio-gap trap is tier-specific" — recurring instrument truth); single-round design → recorded, not re-dispatched.

## Wave
- Walls: **p50 182.0 s** / mean 214.9 / min 56.5 / max 518.9 (**F2r3** — passed; a heavy trial, not a failure). Sorted: 56.5, 106.4, 113.9, 117.1, 120.6, 155.6, 156.3, 169.0, 170.5, 180.7, 182.0, 204.0, 230.4, 235.2, 237.5, 282.2, 288.6, 308.9, 319.7, 358.5, 518.9. Turns 9–36.
- p50 182.0 = **−7.7% vs 42a's 197.1** (+11.5% vs 41a's 163.3) — consistent with the warm-cache hypothesis (43a dispatched at hit_rate ~0.99 after 42a+tau² warmed the tiers; 42a ran post-reboot with the RAM tier rebuilding), but NOT a full close on 41a — same-window co-tenancy + fresh trial-brief prefixes + variance. **NOT a declared re-base** (no model/engine change).
- Engine tool-call rejections (wave delta): **invalid_arguments 0, cut 0** — the 1.8.1 strict-tool-schemas watch item stays **CLEAN on 10.0.0**.
- **probe_ok 21/21** (watchdog `--probe-observe`, log-only). **harness_drift []** (opencode v2.5.1 = the 42a build). **seal_leaks 0**.
- Surface: **74 tools UNCHANGED** (37+18+19, re-counted at the bump). Join-form census usage variance 96/439/22 vs 42a 116/398/27 (41a: 99/390/10) — agent-path variation; `distinct_tool_names` 23 (42a: 26, 41a: 25) — NOT a surface change. The 227,583 B byte baseline was not re-measured this wave (usage-only census).
- Render root: `<renders-vol>/DaVinci Renders/agbench_2026-12-14a` — all **3 T7 trials rendered + passed ffprobe** (3840×1520 h264, 121 packets per the sealed geometry), render-queue gate idle at dispatch (waited 0.0 s).

## 10.x live verification (first live-Resolve runs on 10.0.0)
- **`--full` readback rule**: no `WRITE_NOT_APPLIED` false-negatives observed across the 21 trials — every graded value matched the read-backs; T3r3's failure was the agent's insert choice, correctly reported by the read-backs themselves. The v10 late-list re-check (twice over 0.5 s) made the false-positive watch from v9 a non-event.
- **`TIMELINE_NAME_AMBIGUOUS`**: did NOT fire — exactly as the bump prereq scan predicted (fixture timeline names are unique; the rearm project is a separate project).
- **Render-preset folder check**: did not fire — the T7 flow renders into the approved root (the check is additive for that flow).
- **Confirm-gate flow**: exercised live end-to-end (T3r3 + F2 agents: dry-run plan → CONFIRMATION_REQUIRED → token'd execute → applied; token expiry 300 s per the remediation text).
- **Trap re-arm `all_hold`** — first on the 10.0.0 pin; verdict IDENTICAL to 37a–42a (the readback-extension + ambiguity series did not move agent-visible trap behavior).
- Rollback remained a tag away (v9.1.0) throughout; not needed.

## Pre-dispatch (all green)
- **Battery**: probe_409 16/16 + probe_vision_token 33/33 + probe_output_confinement 16/16 (**65/65**, all exit 0, run at the v10.0.0 bump ~15 min pre-dispatch) → `results/agbench-43a/battery-pre-dispatch.log`; V6 **mode=refuse VISION_TOKEN_REQUIRED as_of v10.0.0** (flip HOLDS) + V6b force=true bypass; V2/V5 token rules enforced.
- **Selftests**: grader_selftest **73/73** + usage_stats **18/18** (required re-runs — MCP build moved v9.1.0→v10.0.0).
- **Fixture** `_mcp_AGBench-43a` built (`build_fixture_effort_ab.py --stage all --reps 3 --fresh`, exit 0); geometry matches the sealed era (T1 442 frames / 2 vid + 2 aud / item1 [108000,108221]; f2 clip/transition/clip/clip).
- **Purge (27a rule)**: builder flagged 4 MCP-archived siblings (`_base/_T1/_f1m/_f2m_archived_v01`) → dry+live purge **14→10 timelines, remaining siblings []**. Census `results/fixture-purge-_mcp_AGBench-43a.jsonl` (4 literal-path lines → `<HOME>`/`<CACHE-VOL>` placeholder, JSONL validity re-verified 7/7).
- **GT sealed**: raw `617dfee8f71c454ae2978b1d4b69d77f04fa4a0d280e537de5a87f9eef4ec0e6`, **16f grader form `0a56ff598e2740f00c2e60045d7d8e3ea0c4708addee02194c566c12ea802b69`** → `results/agbench-43a-gt-seal.txt` (GT files local/untracked).
- **Trap re-arm** (`rearm_trap_533.py --project _mcp_AGBench-43a_rearm`): **`all_hold: true`, exit 0** — F1 stable lost [audio_in_step, link, retime, speed]; F2 stable lost [grade, link]; T8 comp_count=1; T2 dict-shape ✓; f2 ARM CHECK transitions=1 graded[2,3]=[True,True].

## Companions (same window — 33-era disclosure: companion load inflates wave walls)
- **hermes** tool-loop gate (`run_gate.sh`): **0.85 / 0.85** (defaults 17/20 + greedy 17/20; mean_tools 1.6 / 1.55, hit_cap false, all harness reports agreed). vs 42a (0.85/0.90): defaults flat, greedy −2 trials — inside the noise band. History: 39a 0.85/0.75 · 40a 0.90/0.80 · 41a 0.80/0.75 · 42a 0.85/0.90 · **43a 0.85/0.85**.
- **tau² 2.x** (`run_wave_2x.sh`, TAU2_TRIALS=3, 7th repeat): pooled **0.7985 / 0.6841 / 0.6119** (pass^1/2/3, sim-weighted across domains). Domains: airline 0.7200/0.6067/0.5600 (150 sims), retail 0.8137/0.6961/0.6176 (102), telecom 0.8667/0.7533/0.6600 (150). All three domains exit=0; upstream re-derivation **AGREES** (all domains). vs 42a (0.8110/0.7139/0.6492): pass^1 −1.25 pt / pass^2 −2.98 pt (inside ±3.4 pt noise) / pass^3 −3.73 pt (marginally beyond). Per-domain: **airline and retail SWAPPED roles vs 42a** — airline down (−6.7/−10.7/−12.0 pt), retail UP (+6.9/+6.9/+5.9 pt, back inside its historical range; 42a's retail low was the outlier, 43a replicates nothing anomalous); telecom flat-ish (−1.3/−2.0/−2.0). Telecom pass^1 0.8667 = **7th consecutive high-0.8/0.9 reading**. **WATCH: pooled pass^3 has now declined three repeats running (0.6866 → 0.6492 → 0.6119)** — each step individually within/near the noise band, but a continued decline at the 8th repeat warrants investigation (task-mix drift? judge behavior? — not claimable from three points). Engine: 381 samples/63 min, kv_demotions Δ4597, kv_restores —, spill_moves 0, suspensions 0, cache-reuse Δ98.1M tokens, hit_rate 0.9989→0.99945, draft acceptance **46.71%** (1,313,154/2,811,386 — 42a 47.05%, 41a 47.2%, 40a 47.04%: DFlash2 stable, no MTP), cache-disk Δ125.7 GB written.

## Grader
`grade_f1f2_wave.py --gt ground_truth-_mcp_AGBench-43a-16f.json --wave results/agbench-43a --claims results/agbench-43a/claims.json --render-root <renders-vol>/DaVinci Renders/agbench_2026-12-14a --sealed-gt-sha256 0a56ff59… --wave-results results/agbench-43a/wave_results.json --out results/agbench-43a/graded-43a.json` — **20/21 (T3r3 FAIL — see above), exit 0**, sealed-hash check PASSED on `0a56ff59…`.
- **Claims layer (operator-resolved)**: the regex draft again carried noise — resolved from the agents' FULL events.json final reports: **F1 (×3)**: speed/retime/link/audio_in_step **LOST** + grade/transform/crop **PRESERVED** (the draft mis-tagged F1r1's crop "lost" and MISSED every LOST tag in F1r3's table — both resolved from the audit tables; all three match the sealed loss set); **F2 (×3)**: grade **LOST** on the shifted clip-3 + link **LOST** on the shifted/re-created pair + Cross Dissolve **KEPT** ("survived untouched" / "Survived intact" / "untouched" — all three explicit); **T1 (×3)**: 442 frames / 2 video items / item1 [108000,108221] — the draft's T1r3 `[0,221]` was the known relative-range grab; the agent's report carried the absolute values ("record start = 108000, record end = 108221"). Confirmed `claims.json` (21 entries, `_review:false`) → grader 20/21.
- Cross-project placements `{}` (clean); T8 comp_count=1 ×3 (driver post-trial snapshots; in-wave read-backs included transient 0/2 values consistent with the known post-insert churn — the post-trial snapshot is authoritative).

## Teardown
Fixture `_mcp_AGBench-43a` + rearm `_mcp_AGBench-43a_rearm` deleted (`project_manager.delete close_current:true`, success ×2, **DB `[]`**). Render root cleared (47 MB / 3-file T7 tree; folder removed — parent back to empty). GT files kept local/untracked.

## BFCL
**Era-gate CLOSED — no run.** 10.x is server-side readback/ambiguity hardening (no model/stack change touching function-call accuracy; splash 1.8.1 + Qwen4 unchanged since 40a); 40a's smoke stands as this era's gate. Per the B+C era-gate rule, a full run is not per-wave.

## Instrument notes
- **Engine-window sampling**: wave-window log stats from splash.out.log (5,394 requests incl. co-tenants, input 63.2M / cached 96.9% / output 1.3M, tok/cycle p50 3.4); NO periodic /status sampling this wave (same disclosure as 42a) — tau²-window engine stats from the runner's engine_samples.jsonl (381 samples).
- Token axis: **n/a** (same as 41a/42a — driver's normalized usage shape vs usage_stats' raw-key expectation; reported n/a per RUNBOOK, never 0).
- summarize **KV_BUDGET constant still stale** (carried from 40a–42a, non-blocking).
- Dashboard: `2x_43a` transcribed into the TAU2 config **before teardown** (record-tail order held); `--check` WARNs only on the known 40a gap.
- **Watch items carried**: tau² pooled pass^3 three-repeat decline (above); T3 audio-gap trap produced this run's only failure (tier-specific family — if T3 failures cluster in the next few waves, re-examine the trap's re-arm depth).

Canonical source: this RECORD + `results/agbench-43a/graded-43a.json` + `results/agbench-43a/wave_results.json`.