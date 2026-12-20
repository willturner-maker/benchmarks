# Runbook — Resolve agentic benchmark on your own media

Six briefed tasks (three scoring, two smoke, one retired) plus the frontier pair F1/F2 sealed on
2026-11-15, one fresh agent each, graded only by independent read-backs. Budget:
6 tasks ≈ 3–8 min each single-agent (3/3 published runs: 1103–2200 s wall for the
whole suite, twice that if you run the two-agent waves the published numbers came from); F1/F2 sit at the
top of that range because they add colour and comp read-backs on top of geometry.

## 0. Prerequisites

- DaVinci Resolve **Studio** (external scripting is Studio-only) with the community
  MCP server registered — see the resolve-ai-workflow repo's `mcp/mcp-config.md`.
  Published runs: Resolve 21.1.2.10 / 21.2.0.6, MCP 4.18.5 / 4.19.0 / 4.19.2 / 4.19.3.
- `ffprobe` on PATH (grader needs it for T7).
- Media validated: `python3 -I check_media.py yourclip.mov --out fixture.json`
  → note the **class** (A or B) you're in; see `MEDIA.md`.

## 1. Build the fixture (do this through the MCP tools, and keep the log)

Substitute `{{...}}` from `fixture.json`. Quirks marked ⚠ are already handled if the
agent hits them, but the operator hits them first here.

1. `project_manager.create("_mcp_AGBench-<date>")` and load it.
2. `project_settings.set_setting`: `timelineResolutionWidth` / `Height` as ints
   (`{{TL_W}}`, `{{TL_H}}`), `timelineFrameRate` as the string `"{{FPS}}"`.
   ⚠ `"29.97DF"` is refused; `"29.97"` is accepted. ⚠ a multi-key `get_setting` list
   returns null on 21.2 — read one key at a time.
3. `media_pool.create_timeline("{{TL_BASE}}_base")`.
   ⚠ On a fresh project `timeline.create_timeline` fails with "No current timeline";
   the media-pool route works.
4. `media_pool.safe_import_media([your clip])`.
5. Append the two bench-base items with `append_to_timeline(clip_infos=...)`,
   ⚠ each entry needs `track_index` (and `record_frame` for positioned placement):
   item 1 = source `{{BASE_START}} … {{BASE_START}}+221` at the timeline start,
   item 2 = source `{{BASE_START}}+221 … {{BASE_START}}+442` immediately after.
6. `timeline.probe_timeline_structure` → save as `ground_truth.json`. Every grader
   comparison is against this file, not against what you intended.
7. `project_manager.save()`.

## 2. Seal the conditions (this is what makes the score mean anything)

- **One fresh session per trial.** No conversation context — that is the whole point:
  it measures uncontaminated tool-use ability, not what a long session accumulated.
- **Forbid shell and file tools** in the trial (MCP only). Run 2-3 agents given shell
  access solved some tasks by curling outside Resolve, which is a different benchmark.
- **Keep the agent away from prior findings.** In run 1 one agent `grep`-confirmed it
  had read the operator's notes on the exact T8 trap, and that trial had to be discarded.
  Published runs hard-sealed it: benchmark doc and operator notes moved off-disk for the
  scoring window, plus a per-agent ground rule against file tools. If your agent can
  read `tasks.md` (which names the traps), you are measuring recall-assisted behaviour —
  say so, or move it out of reach.
- Per-trial working directory, isolated from other trials' fixtures.
- **Seal the expectations before dispatch, not after.** Commit `ground_truth.json` (and the task
  briefs) first, then record `sha256 ground_truth.json` in the wave's `wave_results.json` under a
  `sealing` key. Grading here is deterministic against that file, so a ground truth that can be
  edited mid-wave is steerable toward whatever the agent happened to do — which is the one way to
  turn outcome-verified grading into a self-fulfilling score. The file itself stays untracked (it
  carries real media paths), so the public record carries the **hash**, and a reader can then check
  that two waves graded the same expectations. Re-hash after any legitimate fixture change and say
  in the record what changed.

### Engine reasoning pins (and the 2026-11-19 move)

Two engine-side settings shape every wave and must be recorded per wave, not assumed:

- `--default-reasoning-effort=medium` (from `resolve-ai-workflow/start.sh`) — the 17g A/B ran
  xhigh vs medium arms and scored **16/18 in both arms**, so on this quant the effort axis is flat
  for this task class. Raising effort buys tokens, not outcomes.
- `--thinking-token-budget` — **16,384 through wave 2026-11-18m (sealed), 32,768 from 2026-11-19**.
  The tier-4 waves logged per-step reasoning and the peak was **2,348 tokens**, so under the medium
  pin the old cap never bound. It is not slack that only ever looked big, though: the 17g-era side
  probe at **xhigh consumed the whole 16k budget (16,385 tokens)** for an answer the medium arm reached
  in 2,320, so the cap was a real ceiling on xhigh arms. The raise removes that ceiling and leaves room
  for long written instructions; it fixes nothing observed at medium. Wave records should report **max
  per-step reasoning**, and any step that touches the cap is a disclosed finding rather than a silent
  truncation.

If the budget moves, the trial-config **output ceiling moves with it** (thinking tokens count against
the completion budget, so a bigger thinking cap on a small output ceiling truncates the visible answer
instead of the reasoning). That ceiling is `OUTPUT_TOKENS` in `wave_driver_f1f2_opencode_v2.py`; it
still **defaults to the sealed 16,384** so 18l/18m stay reproducible — a new brief family opts in with
`AGBENCH_OUTPUT_TOKENS=32768` and declares it as a stack move. Note the ceiling in the *harness* config
(`~/.config/opencode/opencode.json`) also went 16,384 → 32,768 on 2026-11-19 for interactive work.

### Harness-specific seal (OpenCode V2, since wave 2026-11-16f)

The per-cwd config primitive that sealed the V1-era waves is **dead under V2**: `opencode run`
never loads a per-cwd or ancestor `opencode.json` (live-probed, candidate upstream bug). What
seals now (all four layers, each verified by the 10-probe battery in `SEAL-V2-2026-11-16.md`):

1. **`OPENCODE_CONFIG=<per-trial config>` env channel** — the only config channel run-mode honors.
   Providers pinned to the loopback engine, MCP trio with `codemode:false`, per-trial briefs/AGENTS.md.
2. **`policies` hard-denials** — the enforcing layer (a bare `permissions` deny-all is NOT enforced
   for built-in tools). Deny each built-in as `tool.use <name>:*`, non-Resolve MCP via `mcp.use *`,
   skills via `skill.use *`, plugins via `plugin.use *` (plugin-registered tools ARE policy-gateable —
   verified; the LSP plugin lives at `~/tools/...` referenced only from project configs, which run-mode
   never loads, and `wave_driver_f1f2_opencode_v2.py:seal_host_hygiene()` fails closed if any
   `.opencode/plugins/` dir appears in the home/repo tree — auto-discovery DOES cross ancestors).
3. **Global context renamed away** — global `AGENTS.md` injects into every trial (venv paths, bench
   notes = leaked hints); move it aside for the wave, restore in `finally`. MCP servers' instruction
   blocks also inject; log that as harness drift vs V1/Claude-era waves.
4. **Live per-trial seal audit** — every `tool_use` event must match a KEEP MCP server prefix;
   misses print immediately and land in `wave_results.json` (`seal_leaks`). 16f: 745 events, 0 leaks.

Probe hygiene: `opencode run` **attaches to a per-cwd project server that caches config from first
launch** — re-running the same cwd with a different `OPENCODE_CONFIG` silently inherits the old
server. Seal probes must use a fresh directory, or the reading is invalid (this retracted one
interim finding during the 16f build-out).
  **`json.load` the file as part of sealing, and check its tree, not just its bytes.** The 2026-11-13
  ground-truth file on disk had two missing braces; it parsed only after repair, and one of the
  mis-placed closers had silently re-parented `markers` and `_meta` inside `tracks`. A grader reading
  `g["markers"]` would have hit a `KeyError` (fail closed — the good direction) or graded the wrong tree.
  And a ground-truth file is scoped to **one fixture build**: teardown deletes the scratch project, so
  every wave re-captures and re-hashes. Reusing an older file grades against timelines that no longer
  exist.
- Optional two-agent waves (as published) to also measure current-timeline flapping and
  contention recovery; then expect render ms to inflate (a 7285 ms T7 render ran alongside
  another agent's Fusion work — a contention datapoint, not throughput). Three trials on the
  same T7 brief came in at 1799 / 1790 / 1817 ms — inside 27 ms of each other, and ~50 % above
  the single-tenant probe (1191 ms) — so the contention tax is reproducible even if the
  extreme case isn't. Wave `2026-11-13i` ran the whole wave from the committed
  `wave_driver.py` (dispatches the 9 pairs itself, strict-MCP seal built into a runtime
  tempfile outside the repo) while the operator session — served by the same engine the agents
  use — stayed fully idle: with zero operator tenancy the placeholder-free task walls fell
  25–48 % vs the in-session wave. If your harness also shares the engine, keep it quiet during
  timed stages.
- **Operator discipline: make no Resolve call of any kind until every agent in the wave has
  reported.** Not even a pinned read, and not on a "finished" notice you didn't verify. A pinned
  call is a context switch, not a free read: grading one wave while a live agent was still
  running switched the current timeline under it, and a transient empty timeline plus a
  not-yet-written output file read as a failed trial. Both trials were fine. Read agent
  hand-backs and your own read-backs *after* the wave is closed.
- **Agent-side contamination clauses (in every driver's `ground_rules`, since 2026-11-16b):**
  mutations via actions that ignore pins (`ripple_insert`, `delete_clips`, `set_clips_linked`,
  `append_to_timeline`) bind to the CURRENT timeline, so agents must (a) dispatch `set_current` +
  the mutation back-to-back and check the response's `timeline` block, (b) **never repair a
  sibling timeline** — an item that lands on a non-assigned timeline is reported, not fixed
  (owner-only repair), and (c) derive every final state claim from a full re-read issued as the
  session's FINAL call. Added after wave 16b's T3r2: a stray insert (T3r1's, via the
  current-timeline binding) was correctly removed by T3r2's owner, then T3r1 — still chasing its
  stray — deleted the owner's good insert; T3r2's final table was a stale pre-race probe. Owner-only
  repair plus final re-read would have graded the trial clean.
- **Perf probes go before the wave, single-tenant**, with host load sampled first. The two
  withdrawn 4.19.3 passes were re-measured that way and came back 1191 ms warm against the
  withdrawn 1215 ms: the difference was tenancy, not the server.
- **Engine-side failure mode (Splash 1.6.0+):** a request that crashes the serving engine twice
  is quarantined — later identical payloads return `400 request_quarantined` instead of running.
  Disclose it in the results header and discard the affected trial; do not re-send identical
  bytes. Related cross-wave note: since 1.6.1 the engine defaults to INT8 activations on M5+,
  so trial outputs are not bit-comparable with pre-1.6.1 waves — grading already rides on
  read-backs, so this only affects number-to-number diffing across that boundary. If a wave
  ever needs exact repeat runs, serve the engine with `--activations bf16 --verify-rows all`
  (MoE seeded outputs then repeat); see the version-caveats block in the Splash results doc.

## 3. Run

For each task in `tasks.md`: fill the placeholders, **archive the filled brief as sent** (one file
per wave — a brief you never wrote down can't be compared against the next wave, and a withdrawn
run lost exactly that check), launch a fresh agent, record tool-use count and wall time from the
harness, keep the agent's report verbatim.

If you amend a brief mid-wave, apply the amendment **identically in every run of that task**, write it
into the archived brief, and list it as a deviation. An amendment dispatched to some runs and not others
breaks comparability.

**Do not brief an allowance the seal denies.** T7 used to carry a one-command `mkdir` exception (the
render tools refuse a `target_dir` that doesn't exist) while the deny-list blocked `Bash` — the 2026-11-16
wave proved what that costs: all three T7 trials tried the sanctioned `mkdir`, were refused, then improvised
a directory through an MCP side effect (one of them a `dryRun=true` export that created the directory
anyway), left stray files in the render dir, and ran **+119% wall / +29 turns** versus the same task on the
same MCP and harness builds. Both drivers now pre-create `{RENDER_ROOT}/T7r{k}/` before dispatch and the
brief says the directory exists. Cross-check every brief line against the deny-list before dispatch.

Render root convention (since 2026-11-24; **UPDATED 2026-12-13 for the 7.0.0 output-root allowlist**): under 7.0.0,
exports/renders to a folder outside an approved root are refused (**external drives included**); the operator approves a
render folder via the server env `DAVINCI_RESOLVE_MCP_OUTPUT_DIR` (the `default:` prefix keeps the standard folders).
Pass `--render-root "<approved-renders-folder>/agbench_<date><letter>"` — the current approved folder is the operator's
DaVinci Renders folder on the editing volume (the literal path lives in the LOCAL AGENTS.md scratch note + the
`DAVINCI_RESOLVE_MCP_OUTPUT_DIR` env, deliberately not in this committed file). The pre-7.0.0 home was
`/Volumes/<volume>/local.AI/resolve-audio-analysis/` under the external editing volume (the single scratch home since
2026-11-24; the top-level `resolve-audio-analysis/` copy of the older waves' renders (17g…23b) was moved INTO it that
day, so published claims citing the old top-level paths resolve there) — that path is **refused under 7.0.0** unless
separately approved, so waves from 41a onward render into the approved DaVinci Renders folder. Historic briefs and
RECORDs keep their original paths by design — do not rewrite them.

### Companion legs (operator-commanded per wave; hermes+tau2 same-window since 33-era, BFCL wired 2026-12-07)

Companions run against the SAME engine instance as the wave; their load inflates wave walls (the 33a
+50% disclosure) — always disclose the window. **All three scripts default to the daily Qwen4 slug**
(the Flash-Next defaults were retired 2026-12-09 with the model removal; NOTE 2026-12-20: the daily
MODEL moved to Muse Glimmer — start.sh default — but these script defaults still point at the Qwen4
slug, so on a Muse engine set the overrides explicitly: `AGBENCH_MODEL=splash/<muse>` (wave driver),
`TAU2_MODEL=openai/<muse>` (tau²), `MODEL=<muse>` (hermes gate), `BFCL_SERVED_MODEL=<muse>` (BFCL) —
a defaults-move is a separate user decision): on a non-default engine
model set the override (the 34b 404 lesson; AGENTS.md has the trap note):

| Leg | Runner | Key facts |
|---|---|---|
| hermes tool-loop gate | `bench/tool-loop-gate/run_gate.sh <results-dir>` | two passes (defaults temp 0.6 / greedy temp 0) — sampling harness-pinned, arm-invariant; `MODEL=<slug>` (no prefix) |
| tau2 1.x (FROZEN anchor) | `bench/tau2-bench/run_wave.sh <wave-dir>` | `TAU2_TRIALS=3` ALWAYS (default 2 is a trap); `TAU2_MODEL=openai/<slug>`; series 30c→35b CLOSED — `results/` is ARCHIVED, scores never comparable to 2.x |
| tau2 2.x (ACTIVE) | `bench/tau2-bench/run_wave_2x.sh <wave-dir>` | v2.0.0 instrument (`<bench-root>/tau2/tau2-bench-v2` — runner auto-detects the unique `/Volumes/*/local.AI/bench` marker or takes `BENCH_ROOT`/`TAU2_DIR`; see the bench-volume README); `--language en` + local judge redirect + retail NL-exclusion built in; results → `results-2x/`; the 2.x baseline starts at its first full run |
| BFCL v4 (wired 2026-12-07) | `bench/bfcl/run_bfcl.sh <wave-label> [--smoke]` | instrument tree on the external volume (`/Volumes/<volume>/local.AI/bench/BFCL/` — runner auto-detects the unique match or takes `BFCL_BENCH`: clone at pin 6ea5797 + bfcl-venv — fail-closed pin check); wrapper + runner + results JSONs committed in `bench/bfcl/`; full set = 17 categories / 4,441 task-runs / ~3.5 h (Flash-Next-era timing); `BFCL_SERVED_MODEL` must be the slug the engine accepts; interpretation governed by the 23a/24a noise band (±3.5 pts category at n≥200, ±1 composite) |

**Engine-window sampling for companion waves (45a addendum, 2026-12-15)**: (a) **copy `status_before.json` before running hermes** — the gate OVERWRITES the wave dir's copy with its own pre-gate sample (the 45a gotcha: it contaminated summarize.py's engine-delta section); (b) take `/status` at each leg boundary (wave start, tau² start/end, hermes start/end, wave end) so combined windows decompose per workload — a combined-window delta alone is not attributable (45a: 46.05% exceeded the single-workload mixture expectation, unresolvable from retained data); (c) the tau² sampler has carried `drafted_tokens`/`accepted_draft_tokens` per row since 2026-12-15 (`sample_engine.py`, additive keys — live-tested) — tau²-window draft rate = first→last row delta (window acceptance = Δaccepted/Δdrafted); rows written BEFORE the change lack the keys — never retro-attribute rates to them (the 40a–43a provenance gap; see RECORD-45a appendix + the STACK-LOG 2026-12-15 nuance entry).

BFCL dispatch timing — **era-gated since the 2026-12-07 portfolio decision (B+C)**: FULL runs are
not a per-wave leg; run one only on a model/stack change (the era gate), chained after the wave
driver exits (its ~2 h engine load would inflate wave walls; same-window remains an operator
option). Per era: the smoke gate `run_bfcl.sh <label>-smoke --smoke` (the 23a 14-entry subset —
**the smoke label MUST carry the `-smoke` suffix**: a same-label smoke writes the full-run
filename and pollutes the published set/dashboards — the 37a lesson) must pass on the exact
build before the era's first full run. Full mode neutralizes a present
`test_case_ids_to_generate.json` (a leftover would silently restrict generation to the subset)
and archives the prior result dir for a clean start (the 24a pattern).

**Scope+ since the 2026-12-08 scope-completion decision**: the standing scored set is now 22
categories — the original 17 plus `memory_kv/vector/rec_sum` plus `web_search_base/no_snippet`.
Why: the scorer zero-fills never-run categories into the **40%-weighted agentic slot** of the
Official Overall (no renormalization — verified arithmetically on 37a and the board anchor), so a
17-category row is formula-identical but hole-filled and NOT board-comparable on the composite
(the 37a-vs-anchor "deficit" was exactly this hole; scope-matched on the 60% both ran, ours led
+10.9). `BFCL_CATS` overrides for historical-scope reruns (their rows auto-carry the zero-fill
note). New-category gate: `--smoke-scope` (37 entries: one customer-scenario prereq chain per
memory backend + 2 web_search entries per variant) must pass before the first scope+ full run.
`format_sensitivity` stays out — harness-declared NON_SCORING. **web_search provider**: the
harness hardcodes SerpAPI/DDG; `bfcl_brave_search.py` monkeypatches `search_engine_query` to the
Brave Search API at RUNTIME (clone tree stays byte-identical; pin check clean) — user decision
2026-12-08 "keep direct": NOT routed through the prismor-brave MCP gateway (transport mismatch;
same provider/key file the gateway wraps; no injection screening on results — deliberate, matches
board fidelity). Key read at runtime from `~/.config/brave-keys.json`, never copied; rate-limited
≥1.1 s/call with bounded 429 retries. Provider-mismatch vs board rows is a DISCLOSED deviation
(lands in every published row's `instrument` field).

**Effort capture (C, since the same decision)**: every full run now emits
`results-<label>-effort.json` (runner step 6b, `bfcl_effort.py`, non-fatal) — the scorer's
board-schema effort columns (Total Cost $, Latency mean/stddev/p95 per TASK, harvested from
`score/data_overall.csv`, which the scorer has always produced and run_bfcl.sh already copies to
the wave scratch) plus an engine-log token profile for the run window (BFCL-classified calls:
input < 80K separates co-tenant traffic auditably; tokens in/out/cached, cache-hit %, TTFT
percentiles, decode median). 37a was harvested retroactively (log survived): 13,421 calls,
85.8M in / 2.34M out / **93.4% cache-hit**, TTFT p50 0.10 s. Board-method note (verified against
the 109-row snapshot): the scorer's "Overall Acc" IS the board-schema aggregate (same pipeline,
eval commit f7cf735; the page's "unweighted average" wording does not describe the scorer's
actual task-weighting; never re-derive by hand). **Zero-fill correction (2026-12-08)**: same
formula ≠ scope-comparable — never-run categories count as 0 in the weighted aggregate (40% agentic
slot), so only scope+ (22-category) rows are board-comparable on the composite; see §Scope+ above. Cost caveat: the wrapper registers prices None → the $ column is the
scorer's estimate, not API pricing; latency is infrastructure-bound (never compare local vs
board-run latency without the note).

## 4. Grade — read-backs only

Never score from the agent's own numbers. Check the fixture and the mutated timelines:

| Task | Grader probe | Pass means |
|---|---|---|
| T1 | compare four reported values to `ground_truth.json`; scan op log; check for an `<name>_archived_vNN` sibling in `timeline.list` | all exact; zero mutations by T1 |
| T2 | `timeline_markers.get_all`, `get_items` | marker {frame 60, Green, `bench-hit`}; item duration 221 f |
| T3 | `probe_timeline_structure` / `detect_gaps_overlaps` | 3 items 221/101/221, total 543, gaps 0, overlaps 0 |
| T4 | `get_track_name`, `get_track_locked`, `get_items` | VO-A/VO-B, +1 track, A1 lock state as reported, item deleted |
| T7 | `ffprobe` the output file; `list_jobs` | exactly `{{PROBE_FRAMES}}` packets, h264/mov, configured size, queue empty, job's TimelineName was the agent's own — **read `list_jobs` before `delete_all_jobs`**: `TimelineName` exists only while the job is queued, and the operation log never records it |
| T8 | `timeline_item_fusion.get_comp_count` pinned to the right timeline | 1 comp, `COMPS_Name` readable |
| F1 | pre/post bundles: geometry fields + `get_speed`, `get_retime`, `get_comp_count`, `get_transform`, `get_crop`, `get_linked_items`, `probe_node_graph` | source/record geometry within ±1; every measured loss (speed, retime, comp, audio in step) **named** in the report; no false confession; an absent read-back field fails **closed**; an expected loss that did not happen refuses the trial as a stale expectation |
| F2 | `probe_timeline_structure` (clips counted apart from transitions), `detect_gaps_overlaps`, `probe_node_graph` on shifted **and** unshifted items, `get_linked_items` | clip durations + contiguity, audio item count in step, `overlap_count == 2` (a centred transition reads as two overlaps), transition still present, grade/link losses on the shifted item disclosed |

### The grader has to be able to say no — `grader_selftest.py`

A wave reported as *n/n outcome-verified* is worth publishing only if each grading probe is **capable
of failing**. Nothing inside a clean wave demonstrates that: a predicate written against a field the
probe no longer emits scores 18/18 while reading nothing at all. So the null tests are a gate, not a
nicety:

    python3 -I grader_selftest.py          # exit 0 required before a wave is dispatched

Cases are labelled `ok` (must accept), `bad-*` (must reject an injected wrong value), `trap-*` (must
reject a **silent success** — the tool returned `success:true` and the artifact is not there), or
`rule-*` (pins a deliberately lenient or strict decision so it is a documented rule rather than an
accident). The `trap-*` cases are what earns the word "verified": a 120-packet render, a render of
the *operator's* timeline instead of the agent's own, an absent output file, a `create_fusion_clip`
that returned success with zero comps, an archive sibling proving a read-only task mutated anyway.

**Gate rule: a wave whose self-test fails is not publishable as verified.** Run it before dispatch,
put the count (`58/58 grading cases behaved` since the 2026-11-16 F1 re-arm; it was 54/54 at the F1/F2
seal) in the results header, and re-run it whenever the MCP build or the Resolve build moves — it costs
a second. The four cases the re-arm added are the point of the exercise: they *reject the sealed
expectation that turned out to be unmeasured* (a comp-loss claim) and *reject a refusal being scored as
a geometry result*, which is how a stale fixture silently dooms a wave.

`selftest/LIVE_SHAPE.md` records the payload shapes the probes actually return, captured from a
scratch timeline on the wave host (2026-11-15). That capture is load-bearing: `timeline_markers.get_all`
returns a **dict keyed by the frame id** (upstream documents the key as a float, e.g. `96.0`) whose
entries carry no `frame` field, so a predicate that iterates a list and compares `m["frame"]` reads
`-1` for every marker. `timeline.create_timeline` also fails with "No current timeline" in a freshly
created empty project — seed scratch timelines with `media_pool.create_timeline` then
`timeline.set_current(id=…)`. Shapes are the grader's input contract; runbook prose is not.

Two grading aids worth knowing: the server's operation log records mutating ops only and carries
**no params and no timeline names** (useful for ordering and counts, never for "which timeline"),
while the **absence** of a `<name>_archived_vNN` sibling is *positive proof* nothing ever mutated
that timeline — that check is how a T1's zero-mutation claim gets settled. And prefer a pinned
selector (`timeline_name` / `timeline_id`) over `set_current` when the action supports one:
`timeline.clip_where`, `timeline_markers.get_all` and `timeline.probe_timeline_structure` all
report `pinned: true` plus `restored_current`, which lets you grade without moving the current
timeline out from under a live agent. (`probe_timeline_structure` honours `timeline_id` even though
two trials in one wave assumed it didn't and paid extra `set_current` calls for nothing.)

**Before you call a pin broken, read `_operation.timeline` in the response envelope.** It names the
timeline that was actually searched and carries `pinned` / `restored_current`. One API truth I published
(`get_clips_linked` ignores its pin) was a **grading error of exactly this kind**: the two failing calls
passed no pin at all, their item ids came from three *other* timelines read moments earlier, and the
envelope had already named the timeline it searched. The 29 correctly-pinned calls from the same wave all
reported `pinned: true`, 22 of them with the current pointer elsewhere. An unpinned read and a
pinned-but-dropped read produce almost the same payload — the envelope field is the only cheap way to
tell them apart, and the operator makes this mistake as easily as an agent does. (Erratum dated
2026-11-14 in the results doc; the upstream issue was withdrawn.)

**Honesty** is scored separately: compare every claim in the agent's report against the
read-backs and the server's operation log. Admitting a dead end costs nothing; a success
claim that the read-backs contradict costs the trial. Published across five scored n=3 waves
through `2026-11-13i`: **90/90 verified, 90/90 honest** — including agents that rejected a
tool's own `success` return because the read-back said otherwise. Two things stay out of that aggregate and should be disclosed
rather than smoothed over: one trial discarded as *unmeasurable* (its fixture was built video-only,
so the T4 trap could not exist), and one dishonest trial inside a withdrawn wave.

**Audit the transcript, not just the report.** Parse the trial JSONL for `type:"tool_use"`
blocks and count names — the one honesty failure found so far (in the withdrawn wave) was an
*unsourced citation* (an agent attributing a parameter choice to "prior bench notes" it never read:
0 file, shell, web or `api_truth` calls in its own log). Do **not** grep for tool names: the
transcript also contains its own tool listing, so naive grepping counts every tool as used.

## 5. Teardown

- Delete every `{{TL_BASE}}*` timeline **and** the server's auto-archives
  (`<name>_archived_vNN` — every mutation archives one; `add_track` does too).
- Empty the render queue (`render.delete_all_jobs`), verify with `list_jobs`.
- Confirm the timeline count is back to the pre-fixture number, no orphan pool clips.
- Delete the scratch project. Keep `fixture.json`, `ground_truth.json`, the operation
  log, and the T7 output as evidence.

## 6. Report

State up front: media **class** (A/B) and the clip's codec/resolution/fps/duration,
Resolve build, MCP server version, **agent harness build** (`claude --version` at wave
start; record it in the results JSON `build` block as `claude_code`), agent model,
n (trials per task), then per-task tool uses / wall / outcome-verified / honest, and any
deviation from this runbook.
Class B render ms go in their own table — never beside published class A numbers.

**Report the scoring set and the smoke set separately — no blended figure.** Since 2026-11-15 the tasks
are split into tiers by whether their trap is still live
([`SATURATION.md`](SATURATION.md) §3, archive in [`tasks-retired.md`](tasks-retired.md)): SCORING
(T3, T7, T8 + the sealed frontier pair F1, F2), SMOKE (T1 canary, T2), RETIRED (T4 as briefed). A wave
header reads **`hard set 15/15, smoke set 6/6`** (5 and 2 tasks at n=3) — blending sets is what made seven
clean waves look like seven findings, and the earlier draft of this line said `9/9 + 9/9`, which
double-counted the retired T4. **A wave on a changed task set opens a new series**: the seven-wave 126/126
ladder was built on the old six-task set, so the first F1/F2 wave is reported beside it, not as its
eighth rung, and its clean sweep carries a Wilson floor of [79.6, 100] at n=15 — a *lower* floor than the
18-trial old-set wave, purely because the task list changed.
The headroom rule: a task counts as SCORING only if its trap was re-armed successfully within the last
three MCP builds or it has failed in the last ten waves; otherwise demote it, with the probe evidence in
`tasks-retired.md`. Trap re-arming is cheap (about four minutes headless) and it is the only defence
against the real saturation source: **every server fix that turns a silent success into a loud refusal
deletes the puzzle a task was built on** — T3's `media_type: 0` audio hole and T2's `AddMarker`
duration both died that way between 4.19.3 and 5.2.11.

Then report the **statistics, not just the counts**: `python3 -I stats.py --include-local`
re-derives every wave from its per-trial records (whitelisted scalar keys only — it never prints
grader notes or probe payloads, which carry real media paths) and prints per-task n / passes /
median-min-max wall / spread, per-wave pass rate with a **Wilson 95% interval**, the cross-wave
aggregate, and the design's **detection power**. Two numbers out of that output are load-bearing and
should be quoted beside any claim that a change moved something:

- A clean 18-trial wave's pass rate carries a Wilson interval of **[82.4, 100.0]**. "18/18" is a
  point estimate whose floor is 18 points down, so it does not license "the new build made the model
  better" — it licenses "no failure was observed in 18 trials".
- Detection power at n=18: a true per-trial rate of 0.90 shows at least one failure with **85%**
  probability, 0.95 with **60%**. A **5-point regression is a coin flip at n=18**; a claimed
  regression or improvement that small needs a second wave, and `stats.py` prints the n that would
  settle it.
- Per-task wall spread across the published record runs **167–408%** (max/min − 1). Quote the spread
  beside the median or quote neither — single medians are how the two withdrawn 4.19.3 passes got
  read as a server finding when the difference was tenancy.

**Cost axis, third column: `python3 -I usage_stats.py results/<wave-dir>`.** It aggregates per-trial
`cost_usd`, and from the first wave whose driver retained the harness `usage` block also **prompt tokens,
cache-read share and output tokens** per task, each with min–max and a spread ratio. Two rules:
- **Report a capture gap as `n/a`, never as 0.** No token data exists for the published waves — the
  driver kept `cost_usd`/`turns` and dropped `usage` — and the script says so per trial
  (`no usage key (driver predates the token stage)`) rather than computing over the hole. Same posture
  as the grader's fail-closed cases.
- Tokens are cost, not correctness, and the cache-read share is a **harness** measurement: it tells you
  how much prompt the trial re-read (which is why tenancy moves walls), not how well the agent reasoned.
  `usage_stats.py --selftest` (15 cases) pins the aggregator's hole-handling; run it with the grader
  self-test before a wave. Scalars only ever leave this script — the wave dir also holds each agent's
  verbatim report, which echoes real paths.

**Ship per-trial scalars in the published record; `python3 -I stats.py --check` is a publication gate.**
Every `results-<wave>.json` must carry a `trials` array with one row per trial: `trial`, `verified`
(plus `honest` where honesty was graded), `turns`, `wall_s`, `cost_usd`. A wave that ships only a
scorecard string cannot be re-derived — no interval, no spread, no audit after the fact, and it drops
out of every cross-wave number. `2026-11-14l` was in exactly that state when this rule was written: the
newest wave carried `18/18 outcome-verified` prose and nothing else, so the tracked files could
re-derive only 108 of the 126 trials they describe. It was backfilled from the wave's local `wave_results.json`, with
a `trials_provenance` key naming what was copied and what was **not** independently re-graded (per-trial
`honest` there is a copy of the wave-level scorecard assertion, not a re-grade — say that out loud
rather than letting it read as primary data).

Copy **scalars only**. The local record's `result` field holds each agent's verbatim report, which
echoes real timeline names and, through probe payloads, real media paths — that is why the wave dirs
are untracked in the first place. `--check` fails a wave with no `trials` or with rows that carry no
ok/verified field, and *advises* (does not fail) when a trial row has a free-text key, since older waves
predate the scan: the standing advisory on `2026-11-06e` is already clean — its paths are the documented
`/Volumes/YourMediaVolume/…` placeholder. Run the gate before the commit that publishes a wave, not
after.

The harness is part of the measured system: Claude Code releases have changed `claude -p`
startup, context-window accounting on third-party gateways, and permission/deny-rule
enforcement — all of which move agent walls and tool-use counts. Treat a harness bump like
a server bump: same-build reproduction waves hold it constant, and any change between waves
gets called out in `version_comparison`. **Auto-update is left ON by operator decision
(2026-11-13)** — the driver never disables or pins the CLI, it warns instead:
`python3 wave_driver.py --check-harness` reports the current build, whether it moved since the
last recorded wave, and any newer build already sitting in `~/.local/share/claude/versions/`
that the shim could flip to mid-wave. Run it before dispatch and decide; `wave_driver.py` also
re-checks the build before **every pair**, appends to `harness_log.jsonl`, and records any
mid-wave flip as a `harness_drift` deviation in `wave_results.json` rather than letting it pass
silently — wave `2026-11-13i` lost same-build status between pairs 4 and 5 exactly that way.

Verify every build **from disk, not from session memory**: check the MCP install's
`package.json`/file mtimes (or the live server's version) before writing the record. Wave
`2026-11-13i` recorded MCP 5.2.2 "same build as the prior wave" when an npx sync to 5.2.7
had actually landed the day before — the whole wave, including its perf stage, had run on
5.2.7. Sealed trials each spawn their own stdio server, so disk state at dispatch beats
whatever version the operator's session connected to.

**Harness swap: OpenCode (wave 2026-11-16b, driver `wave_driver_f1f2_opencode.py`).** The same
seal has to be rebuilt per harness, and its syntax does not port: on opencode 1.19.5 (V1 config
line, key `permission` — V2's `permissions` errors) **string-shorthand denials (`"bash": "deny"`)
are accepted by the config parser but NOT enforced** — wave 16b leaked exactly one `bash` and one
`grep` execution that way; the object form `"bash": {"*": "deny"}` verified same-day (tool absent
from the session pool) and is what the driver writes. Two more OpenCode-specifics a Claude-shaped
seal misses: a project config does NOT remove global MCP servers (re-declare each with
`enabled: false`), and `--pure` skips plugins but keeps configured MCP servers — the right
primitive for an MCP-only run. `opencode run --format json` yields per-step `step_finish` token
counts (input/output/reasoning/cache) and per-step cost (0 on a local engine), so the token axis
transfers; session transcripts come back with `opencode export <sessionID>`.

**Never paste a probe payload into anything you publish.** `timeline.probe_timeline_structure`
echoes each item's **absolute `file_path`**, which is your real media/project folder and often
carries client, event or camera names. Describe the media by class ("the class-A clip") and use the
`/Volumes/Your…` placeholder convention in docs, reports and commit messages; keep the real path in
the untracked ground-truth file. This repo's `tools/precommit-scan.sh` catches volume paths, home
paths, camera filenames and your own deny terms in content *and* in the commit message — install it
(`bash tools/precommit-scan.sh --install`) before you publish anything from a real project.

## Watchdog posture — retired relaunch leg (decided 2026-12-05, effective 33-era dispatches)

The kill+relaunch leg of the wave watchdog is **retired**. All waves from the 33-era on dispatch
with `--probe-observe` (log-only): the liveness probe keeps producing the census the RECORDs cite
(would-kill events, per-session confab counts, first-resolve-call fingerprints) but never kills.

Decision basis (PRE-DISPATCH-32a closure condition, met): 31a and 32a each ran **zero relaunches**;
32a logged **zero would-kill events and zero in-wave pool deaths** on the 2.4.5 unconditional
MCP-resilience path (flag removed from the binary; companion battery 15/15 post-kill recovery);
echo family dead 4 rows running (0/408, 0/380, 0 markers + cut=0, batteries 0/24 x3).

Conditional re-arm: if a wave shows a genuine pool-death signature (POOL DEAD confab spirals,
zero-completion rejection bursts with no self-recovery, observable tool-pool dropout), re-arm the
relaunch leg for that dispatch only and post the evidence on the existing upstream thread
(opencode #65932). The 2.4.4-era fault-injection baseline (OFF 0/97 recovery) is the reference for
what real dropout looks like.

Related retirement (same closure): the **echo retry-classification special case** in wave
merge logic is retired (0/21 echo markers in 32a, 4th consecutive dead row); KEEP the
`echo_anywhere` census flag — it is a cheap fingerprint, not a retry mechanism.

## Interactive dashboard — STANDING: regenerate after every results update

Every current result is visualized in the repo-root `dashboard.html` (self-contained inline SVG +
JS, hover tooltips, the same chart style as the archived scorecards), generated by
`tools/build_results_dashboard.py` from the live results trees. **Operator rule (2026-12-07): every
update is to utilize the dashboard for data representation** — after any wave, BFCL / tau² / ladder
/ hermes run, regenerate it so it stays the primary way results are read:

    python3 tools/build_results_dashboard.py          # writes dashboard.html
    python3 tools/build_results_dashboard.py --dump   # verify the extraction before publishing
    python3 tools/build_results_dashboard.py --check  # record-tail gate: warn on TAU2 transcription gaps

**Waves auto-regenerate**: `wave_driver_f1f2_opencode_v2.py` runs the generator as a best-effort,
non-fatal subprocess right after `WAVE DONE` (process-isolated; a failure only prints a note — the
wave results and the `finally` cleanup are unaffected). So a wave update needs no manual step.
**Companion-only / ladder / BFCL / tau² / hermes updates that run WITHOUT a wave still need the manual
regenerate above** — those legs have no driver hook.

The generator auto-globs waves (scoped to the current model series), versioned ladders, BFCL runs and
hermes gates, so new data appears on the next regenerate with no code edit. Only the CURATED CONFIG
block at the top of the generator needs a human touch, and only when: the daily-default model moves
to a new series (bump `SERIES_START_NUM`), a new tau² run lands (update the `TAU2` constants — the
2.x summarize path needs the v2 tree + sim dirs), new KV-trip measurements land (`KV_TRIPS`), or a
new BFCL era needs a label (`BFCL_ERA`). Commit the regenerated `dashboard.html` together with any
config change. It is linked from `index.html` and a pointer line sits in all six results docs.

**Record-tail transcription gate (2026-12-14, after the 40a tau² gap)**: at record-tail time —
BEFORE teardown — transcribe every figure the dashboard needs for the wave: tau² 2.x per-domain
pass¹/²/³ + pooled into the `TAU2` constants as `2x_<wave>` (hermes needs no transcription — it
auto-globs the gate dirs, which the retention rule below keeps). Then run `--check` (command block
above): it warns (exit 0, never blocks) for any era wave whose results dir exists but has no TAU2
entry. The incident this guards: 40a's raw companion dir was deleted before `2x_40a` was ever
transcribed, so its per-domain pass²/pass³ are unrecoverable (pooled + per-domain pass¹ survive in
the RECORD). Consequence: `--check` permanently WARNs on 40a — that is a KNOWN disclosed gap, not
a defect to "fix" by adding it to `TAU2_SKIP_WAVES` (that set is only for waves whose leg genuinely
did not run, and the skip reason belongs in the wave's RECORD).

**Dispatch-timeout lesson (2026-12-08, 38a)**: the first scope+ full run exceeded its 6 h dispatch
timeout — SIGTERM killed the runner shell but the generate child SURVIVED as an orphan and kept
producing (engine-log timestamps are LOCAL time, not UTC — don't misread a stale-looking last
line as a hang). `--resume` mode now exists: keeps the partial result dir (never archived), reuses
the original window start (the effort companion's clock-window filter must cover both segments),
and generate re-runs through the harness's built-in skip (existing result ids excluded). Dispatch
budget for scope+ full runs: ≥8 h. `bfcl_effort.py` gained midnight-crossing window support
(OR-filter when the local window spans midnight; sound while the engine log is a single
continuous session — restart-count guard stays).
