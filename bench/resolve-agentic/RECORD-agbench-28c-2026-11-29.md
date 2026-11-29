# RECORD — agbench-28c (2026-11-29) — current-pins replay: daily Flash-Next engine on the 28-era stack

Series-5 wave — **purpose: put the daily engine's agbench row on the same plumbing the two
cross-model rows ran on**, and settle the series' open discriminator. The published Flash-Next
21/21 (agbench-26e) predates the current pins (Resolve MCP 5.6.0, pre-scheduler-fix, Splash
1.7.3 era); 28a (Qwen3.8-27B, 20/21) and 28b (Inkling-2-Mini, 20/21) both ran on 5.7.x + Splash
1.7.4. Cross-model claims ("Flash wins agbench", "T3 audio-gap is a mini/27B tax") currently
lean on rows measured on different pins. This wave removes that dependency.

**Questions this row answers:**
1. Is Flash-Next still 21/21 on the current stack, or was 26e pin-luck?
2. Does the T3 audio-gap trap (the *sole* fail in both 28a and 28b, identical 101-frame-audio-gap
   signature) touch the daily engine too — model-agnostic choke point, or tier-specific?
3. Confabulation census on the model that carried every prior confabulation (5–51/wave) —
   unchanged on opencode 2.4.2 + MCP 5.7.x?

## Stack (pinned, no model swap)
- opencode v2.4.2; Resolve MCP **5.7.3** (live install); Resolve 21.2.0; Splash **1.7.4**
  pinned argv (`--weights auto` epoch — this is the suite's first *measured* 1.7.4 agbench row).
- Engine verified pre-dispatch: `instance.model = ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF:IQ3_S`,
  `maximum_context_tokens = 262144` — driver run **plain** (no `AGBENCH_MODEL`/`AGBENCH_CONTEXT`
  overrides): mainline continuity with 26e–28a. (28b's 1M-context serving stays a disclosed
  cross-model deviation; this row is comparable to 28a's default-context arm.)
- No tool-loop gate re-run (1.7.4 transition probe measured quiet; gate rows stay at 11-27).

## Fixture & sealing (rebuild-era procedure, all in-repo)
- `_mcp_AGBench-28c` built fresh (`build_fixture_effort_ab.py --project _mcp_AGBench-28c --fresh`).
- **Purge dry+live immediately after build**: 4 build-era archive siblings purged
  (`_base/_T1/_f1m/_f2m _archived_v01`), census `fixture-purge-_mcp_AGBench-28c.jsonl`;
  10 timelines at dispatch, zero archive siblings (T1 grader check pre-cleared).
- Grader GT derived: `ground_truth-_mcp_AGBench-28c-16f.json` — expected values unchanged
  (T1 442f, 2 items / 1+1 tracks, item1 record 108000–108221; f2 pre-state 4 items as sealed).
- Trap re-arm `_mcp_28c_rearm`: **all_hold** — f1 lost set {audio_in_step, link, retime, speed}
  stable ×3, f2 lost set {grade, link} stable ×3, both match sealed; T8 comp-count=1 holds.
  Rearm project torn down after the verdict.
- probe_543 (#389 continuity) against the fresh fixture (28c project current; re-arm first,
  per the documented ordering gotcha): ambiguous-record-frame **refusal (AMBIGUOUS_RECORD_FRAME)
  confirmed**; absolute-mode dry-run plan clean.

## Sealed hashes (dispatch-time RECORD basis)
- `ground_truth-_mcp_AGBench-28c-16f.json` 012397a0555d89926be274c40fd415f66d0309e1a6007fe6ad32c25d7632c1c4
- `prestate-_mcp_AGBench-28c.json` adc62af5ab8f2e25092edfea345c2bb9aaa80371c366baaef5e08da42fec125d
- `rearm-traps-_mcp_28c_rearm.json` 752cf5d34564cb7950dfd1dcf69657259adfb8a2b90840d17b8955729359bb8a

## Pipeline
Mainline driver: `wave_driver_f1f2_opencode_v2.py --tl-base _mcp_AGBench-28c --out
results/agbench-28c --render-root <editing-volume RUNBOOK §3 path: agbench_2026-11-29c>`
(render root is measurement plumbing, not committed). Claims via `extract_claims_17h.py`
(post-fix events.json version); grading after operator claim review, live read-backs, sealed-GT
sha above. 21 trials, driver default schedule (series-5 rotation pinned in replay test).
Fixture retirement of `_mcp_AGBench-28b` + `_mcp_28b_rearm` (evidence distilled at 7f88fe4) was
done before this build; no same-prefix projects in the DB at dispatch.

Chain dispatch sealed by this commit. Results/grading land as a follow-up commit.
