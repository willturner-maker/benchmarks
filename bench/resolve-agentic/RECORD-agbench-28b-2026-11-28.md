# RECORD — agbench-28b (2026-11-28) — CROSS-MODEL wave 2: Inkling-2-Mini (UD-Q4_K_M) — DISPATCH SEALED, results pending

Series-5 cross-model wave 2: the multimodal looped-MoE **unsloth/Inkling-2-Mini-GGUF:UD-Q4_K_M**
(26.4B total / 5.4B effective active, Thinking Machines, Apache-2.0) on the pinned harness —
opencode 2.4.2, davinci-resolve MCP **5.7.3**, Resolve 21.2.0.6, **Splash 1.7.4** pinned argv now
including `--weights auto` + `--shutdown-timeout 15s` (adopted 2026-11-28 post-epoch). This is the
**first scored row on the 1.7.4 + weights-auto engine epoch**; comparability with the 1.7.3-era
Flash-Next and 28a (27B) rows rests on the published Tier-1 transition verdict
(`bench/splash-concurrency/results/splash-1.7.4-transition/`: 7/8 golden byte probes identical,
both flag arms byte-neutral). No timing claims across the epoch boundary.

## Engine identity (pinned pre-dispatch by the chain's `status-inkling.json`)
- `memory_plan.model` + `instance.model` = `unsloth/Inkling-2-Mini-GGUF:UD-Q4_K_M`
- `loaded_model_layout_sha256` 9162350eaf8b59c3…, `identity.kv.target_model_sha256` 0b6e1277bace39c5…
- `maximum_context_tokens` **1,010,000** (Inkling native 1M) — driver ran with
  `AGBENCH_CONTEXT=1010000` (chain-read from /status; the 262,144 default would have been the
  binding constraint). Disclosed stack difference vs every prior row: agbench trials never hit a
  context ceiling for this model.
- Device M5 Ultra; model 16.6 GB, GGUF cached.

## Download/deviation disclosure
The in-chain first-time download (~16.6 GB) did not complete inside the readiness window on the
first attempt; the operator pulled a **UD-Q4_K_XL** (17.6 GB) manually into the Splash cache while
splash's own **UD-Q4_K_M** fetch was still running. The variant actually served and identity-proven
for this wave is **UD-Q4_K_M** (per the status snapshot above) — the same quant class as the 28a
27B row (16.6 GB UD-Q4_K_M). The XL copy sits in cache unused. Engine swap + first load also imply
the cold-persistent-cache confound (1.7.4 refills once under the weights-auto namespace) — disclosed,
same treatment as 26b/28a.

## Multimodal caveat (the question this wave answers)
Inkling-2-Mini is natively image+text; this serving carries **no mmproj projector** (text-only
serving) and all four tracks are text+tool — the wave measures the agentic TEXT stack only; vision
capability is NOT exercised and no vision claim is supported by these rows.

## Pre-dispatch verification (in-chain, 13:38–13:52 + operator re-run)
- Tool-loop gate ran first on the same engine (`results/2026-11-28-inkling`): defaults **13/20**,
  greedy **12/20**, 0 caps, 0 parse-fails, 1 dup task (greedy). Engine identity confirmed
  Inkling-2-Mini UD-Q4_K_M in both `status_before/after.json`.
- `_mcp_AGBench-28b` built fresh (`build_fixture_effort_ab.py --fresh`); **purge dry+live run
  immediately after build, before dispatch** (standing rule; zero in-wave archive siblings expected).
- Grader GT derived (`derive_grader_gt_16f.py --wave agbench-28b`).
- Trap re-arm `_mcp_28b_rearm`: **all_hold**.
- probe_543 (#389 continuity): in-chain run hit the documented current-project gotcha
  (`TIMELINE_NOT_FOUND`, rearm project had been left current); operator re-run after loading
  `_mcp_AGBench-28b` current: ambiguous-record-frame **refusal (AMBIGUOUS_RECORD_FRAME) confirmed**
  and absolute-mode step completed clean. A drift notice about the current timeline flipping to
  `_mcp_28b_rearm_f2m` mid-probe was observed (surface project-flip, not an operation fault).
- Builder noise (recorded, non-fatal): `timelineResolution{Width,Height}` set_setting returned
  failed but read-backs confirmed 3840×1520 (already correct); shell-delete call issued with empty
  id list (no shells to delete).

## Sealed hashes (dispatch-time RECORD basis)
- `ground_truth-_mcp_AGBench-28b-16f.json` 9fb1e9957eefc5ba192680bb2dc00cfd93a86059440d379df3eb0a3191b7e09c
- `prestate-_mcp_AGBench-28b.json` 1b7b990e302aaa625372051dbb76bbebdece06f20a564bc5e63680fadea77221
- `rearm-traps-_mcp_28b_rearm.json` bdfbd266c1321a519d06302b544a09a279b61645681b806f1aac9f97ae076a63

## Pipeline
Same as 28a: `SERVE_MODEL=<gguf-id> start.sh --headless` swap, driver
`AGBENCH_MODEL=splash/<gguf-id>`, 21 trials, claims via `extract_claims_17h.py` (post-fix version,
c8dcd99), grading after operator claim review. Render root under the editing-volume agbench_2026-11-28b
scratch namespace (not committed). Chain dispatch sealed by this commit; engine restored to
Flash-Next at chain end.

Results/grading land as a follow-up commit after the wave completes.
