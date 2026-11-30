# RECORD — agbench-28d (2026-11-29) — Flash-Next IQ3_S replay, re-sealed on post-freeze pins

Series-5 wave — **successor to the discarded 28c** (see `RECORD-agbench-28c-2026-11-29.md`
VERDICT): same purpose, re-sealed on the stack that exists after the 28c freeze. The daily
Flash-Next 21/21 (agbench-26e) predates the current pins; 28a (Qwen3.8-27B, 20/21) and 28b
(Inkling-2-Mini, 20/21) ran on 5.7.x + Splash 1.7.4. This row puts the daily engine on the
same plumbing.

**Questions this row answers:**
1. Is Flash-Next still 21/21 on the current stack, or was 26e pin-luck?
2. Does the T3 audio-gap trap (sole fail in both 28a and 28b, identical 101-frame signature)
   touch the daily engine too — model-agnostic choke point, or tier-specific?
3. Confabulation census on the model that carried every prior confabulation — unchanged on
   opencode 2.4.3 + MCP 5.7.5? (New signal to watch: 28c's T8 trio emitted raw `<tool_call>`
   XML as text; splash 1.7.4 moved tool-call validation server-side — census keeps counting
   undeclared/invalid-argument rejections.)

## Stack (pinned, no model swap)
- opencode **v2.4.3** (first 2.4.3-era wave); Resolve MCP **5.7.5** (live managed install,
  `git describe` v5.7.5 verified post free-checkout); Resolve 21.2.0; Splash **1.7.4** pinned
  argv (`--weights auto` epoch; verified live process: no `--kv-window-trim`, all carried flags
  intact).
- **Disclosed patch-bump 2.4.2→2.4.3 vs the 28a/28b rows:** built-in `read`/`grep`/`edit`
  behavior changed, but wave sessions run sealed configs that deny all built-in tools — the
  change never reaches the agents. MCP tool naming unchanged. Comparable.
- **Disclosed cold-cache confound:** 1.7.4's upgrade refilled persistent SSD caches; 28c ran
  cold. 28d runs after a measured warm-up gate (below).
- Engine verified pre-dispatch: served model `ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF:IQ3_S`
  via `/v1/models`; health `ok`; serve record phase `ready`. Driver run **plain** (no
  `AGBENCH_MODEL`/`AGBENCH_CONTEXT` overrides): mainline continuity with 26e–28a.
- **Warm-up gate (new, motivated by 28c):** two representative chat-completions pre-wave;
  first attempt returned an empty-choices transient (post-upgrade flake, retried), second and
  third returned correctly (`WARMUP OK`). `cached_tokens=0` on the repeat — tiny prefixes do
  not populate the prefix cache; treat warm state as weight/page-cache warm, not prompt-cache.

## Instrument delta landed for this wave (committed with this seal)
- `build_fixture_effort_ab.py` rebuild-stage guard: during 28d prep, `--stage all --fresh` on a
  **brand-new** project hit the rebuild stage (runs before the project stage) whose
  `project_manager.load` fails silently, leaving MCP's current project unchanged — every shell
  `create_timeline` then landed in the **previous** project (fixture contamination observed
  live: rearm shells inside `_mcp_AGBench-28d`). Stage now skips the rebuild when the project
  is not loadable. Two contaminated intermediate builds were destroyed and rebuilt clean; the
  sealed fixture below is from the fixed builder.
- `probe_543_ripple_insert.py` prints STEP2 head **and** tail (previously tail-only; the plan
  body sits at the head and was invisible for one verification pass).
- `wave_driver_f1f2_opencode_v2.py --subset` flag (committed with the 28c verdict).

## Fixture & sealing (rebuild-era procedure, all in-repo)
- `_mcp_AGBench-28d` built fresh with the guarded builder; MCP list shows exactly 10 timelines.
- **Purge dry+live immediately after build**: 4 build-era archive siblings
  (`_base/_T1/_f1m/_f2m _archived_v01`) purged, census `fixture-purge-_mcp_AGBench-28d.jsonl`;
  zero archive siblings at dispatch (T1 grader check pre-cleared).
- Grader GT derived: `ground_truth-_mcp_AGBench-28d-16f.json` — expected values unchanged
  (T1 442f, 2 items / 1+1 tracks, item1 record 108000–108221; f2 pre-state 4 items as sealed).
- Trap re-arm `_mcp_28d_rearm`: **all_hold** — f1 lost set {audio_in_step, link, retime, speed}
  stable ×3, f2 lost set {grade, link} stable ×3, both match sealed; T8 comp-count=1 holds;
  T2 marker dict-shape green. Rearm project torn down after the verdict (DB holds only the
  fixture at dispatch).
- probe_543 (#389 continuity) against the fresh fixture (fixture project current; MCP 5.7.5):
  ambiguous-record-frame **refusal (AMBIGUOUS_RECORD_FRAME) confirmed**; absolute-mode dry-run
  plan clean (insert 108100 absolute, shift 100, tail 2 items).
- Resolve MCP 5.7.5 bump verification (earlier today): instrument_replay_test ALL PASS +
  grader_selftest 69/69.

## Sealed hashes (dispatch-time RECORD basis)
- `ground_truth-_mcp_AGBench-28d-16f.json` 1ae8a2cc15e5b0f3c3038d8fd43ef59288c89995691dbbd2c02ffe90f134b1d2
- `prestate-_mcp_AGBench-28d.json` 5b7c954cce8d5b521c65cba3a759473ba926340511159ccaa8d8e933d4a0bcd2
- `rearm-traps-_mcp_28d_rearm.json` cc519df96ee5a1236d3c7435b30ef364e569d1c8a6bed4dcfbab4339de7077ad

## Pipeline
Mainline driver: `wave_driver_f1f2_opencode_v2.py --tl-base _mcp_AGBench-28d --out
results/agbench-28d --render-root <editing-volume RUNBOOK §3 path: agbench_2026-11-29d>`
(render root is measurement plumbing, not committed). Claims via `extract_claims_17h.py`
(post-fix events.json version); grading after operator claim review, live read-backs, sealed-GT
sha above. 21 trials, driver default schedule (series-5 rotation pinned in replay test).
**T7 expectation set from 28c:** render-queue wedge is unrepaired (third wave family seeing
it); solo+gate does not fix it — budget the retry loop and capture queue state on wedge.

Chain dispatch sealed by this commit. Results/grading land as a follow-up commit.
