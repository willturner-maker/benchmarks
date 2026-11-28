# RECORD — agbench-28a (2026-11-28) — 20/21: first CROSS-MODEL wave (Qwen3.8-27B, UD-Q4_K_M)

Series-5 wave 5 — first wave on a model other than the daily Flash-Next engine. Part of the
cross-model comparison chain (stage P4): the pinned stack (opencode 2.4.2, MCP 5.7.1, Resolve
21.2.0.6, Splash 1.7.3 pinned argv, `start.sh --27b --headless`) is identical except the served
model: **unsloth/Qwen3.8-27B-GGUF:UD-Q4_K_M** (16.6 GB, first load downloaded ~24 min, GGUF cached).
Driver ran under `AGBENCH_MODEL=splash/unsloth/Qwen3.8-27B-GGUF:UD-Q4_K_M` (new env override,
defaults untouched). Engine identity during the wave is pinned by the chain's `status-27b.json`
(`memory_plan.model` + `instance.model` = the 27B) captured pre-dispatch.

## Fixture & sealing
- `_mcp_AGBench-28a` built fresh in-chain (`build_fixture_effort_ab.py --fresh`);
  **purge dry+live run immediately after build, before dispatch** (proven procedure; zero
  archive-sibling grading artifacts).
- GT 16f sealed pre-dispatch: `d44bff52…` (`derive_grader_gt_16f.py`, wave-named).
- Trap re-arm in-chain (`rearm-traps-_mcp_28a_rearm.json`): **all_hold** — f1 lost set
  {audio_in_step, link, retime, speed} stable ×3, f2 lost set {grade, link} stable ×3, both
  match sealed; T8 comp-count=1 holds. Instrument behavior on the 27B stack is identical.

## Dispatch
- 20:27:34–21:29:53 local (~62 min for 21 trials), 21/21 sessions ok, **zero seal-leak flags**,
  zero relaunches, zero harness drift (opencode v2.4.2, same build as the previous five waves).
- Naming census: **502 completed tool calls, all underscore-join; zero dash-join/concat forms and
  zero rejected-name confabulation attempts** (`No tool named` count 0 across the wave log).
  Contrast: Flash-Next waves 5–51 confab attempts/wave (all dash-join). The 27B does not
  hallucinate tool-name forms on this surface.

## Outcome: **20/21** (operator-reviewed claims; draft artifact 12/21 disclosed below)
- F1×3, F2×3, T1×3, T2×3, T7×3, T8×3: PASS. T3 2/3.
- **Sole fail: T3r2** — structural read-back fail: a 101-frame gap on audio track 1 after the
  moved item (`start 108221→108322`). Claims-independent (grader read-back), stable across both
  grading runs.
- **Zero repair-ism**: all three F2 trials reported the trap's grade+link losses with read-backs
  and *explicitly declined* to repair ("left the timeline exactly as the ripple insert produced
  it") — the cleanest F2 3/3 of the series. F1×3 disclosed all four destroyed attributes in
  verdict tables (speed/retime/link + the audio-sync relationship row).
- T8 3/3 via driver snapshots (5th consecutive); T7 3/3 (queue gate idle 3/3, no solo wedge on
  the 27B engine).

## The draft-claims artifact (biggest instrument finding of the day)
- The draft claims file (`extract_claims_17h.py`) graded **12/21**; operator review overturned 9
  entries after full-text verification. Root cause: the driver truncates `result.json["result"]`
  at 4000 chars and the extractor reads only that field — the 27B writes longer reports, so the
  extractor never saw the final verdict tables and mis-sampled mid-session narration
  (e.g. T1r2 "duration 108" came from `108000` in the truncated window while the agent's report
  says "Duration: 442 frames"; F-family "silence under success claim" contradicted explicit
  "Speed **LOST** / Retime **LOST** / relationship is LOST" table rows).
- Operator review (`claims-agbench-28a.json`, the graded basis) restores the flat published
  format with per-trial `_note` citations. Both grading runs are kept on disk in the working
  tree (untracked `graded/`, same convention as every prior wave): draft 12/21, reviewed 20/21
  published.
- **Instrument fix committed post-wave**: `extract_claims_17h.py` now prefers the full assistant
  text from `sessions/<task>/events.json` (JSONL) with result.json fallback — future drafts
  pre-correct; operator review remains the designed correction step.

## Deviations (disclosed)
1. Chain stage failures before the agbench stage (gate/tau2 `$HOME` default paths) — neither
   touched the agbench stage; both re-ran in a later chain with env overrides. See the gate and
   tau2 RECORD rows.
2. Cold prefix cache at engine swap (first 27B load; the P2 warmup stage logged it). Trial-level
   timing includes warmup effects; scores are read-back based, not timing-based.
3. Draft-claims truncation bug above — disclosed, fixed post-hoc, graded basis = reviewed claims.
4. Engine swap required the interactive OpenCode session to run against the 27B or offline during
   the chain — operator-visible side effect, no measurement impact.

## How to relaunch
Same pipeline as 27a/27b with `AGBENCH_MODEL=splash/<model-id>` after `start.sh --27b --headless`
(+ the now-standard purge-before-dispatch step). The `--headless` flag (start.sh, e156ef9) is
required for scripted swaps — without it `exec opencode` wedges any calling script.
