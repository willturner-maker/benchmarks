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

## VERDICT — FAILED / DISCARDED (2026-11-29, same day) — no published row

The wave executed its full 21-trial schedule (15:07–15:32 local) but **6 trials were garbage
before the host died**, and the host then died mid-retry:

- **T7r2/T7r3**: empty results after ~5.5 min solo slots each — the known **T7 render-queue
  wedge recurrence** (third wave family running into it; 5.7.4/5.7.5 touch nothing in that
  path). T7r1 itself got a verified render but its transcript terminates mid-stream in a raw
  `<tool_call>` echo.
- **T8r1/T8r2/T8r3**: all three arms emitted raw `<tool_call>` XML as **text** (structured
  calls never dispatched). Engine census timestamps the anomaly precisely: undeclared-rejections
  rose 3→6→8 across exactly the T7r2/T7r3 and T8 rows. Model-side serving anomaly, watchdog
  liveness passed (task-dead but alive — the 26d lesson).
- Retry loops (`agbench-28c-t1retry` 2 trials, `agbench-28c-retry2` 5 trials, driver
  `--subset` flag added for this) were running when the **Splash engine died**
  (`Failed to drain Session … ECONNREFUSED`, 15:47–15:49 local) and the machine froze.
  Post-restart the host was found updated: **opencode 2.4.2→2.4.3** and Resolve MCP
  **5.7.3→5.7.5** (managed auto-updater had applied 5.7.5 content at 15:51) — the sealed
  stack no longer exists, so patch-forward resume is contamination.

Grading never ran; claims stayed draft (`claims-agbench-28c-draft.json`, NOT published).
Fixture/GT/trap artifacts retired post-distill per procedure; purge census committed
(`fixture-purge-_mcp_AGBench-28c.jsonl`, 4 build-era siblings purged, zero at dispatch).

**Comparability note for the successor wave (28d):** the 2.4.2→2.4.3 delta does NOT touch the
wave measurement surface — wave sessions run sealed configs that deny all built-in tools, so
the changed built-in `read`/`grep`/`edit` never reach the agents, and MCP tool naming is
unchanged. The harness patch-bump is a disclosure, not a break, against the 28a/28b rows.

**Live faults carried into 28d expectations:** T7 wedge unrepaired (budget the retry loop;
capture the queue state on next wedge for upstream); tool-call-as-text echo is a new
unattributed signature to census (keep watchdog + rejection census); pre-dispatch must now
include a Splash liveness/warm-up gate (engine died mid-day; 1.7.4 caches refilled).
