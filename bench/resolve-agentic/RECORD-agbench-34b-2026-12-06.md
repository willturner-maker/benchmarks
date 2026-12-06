# RECORD — agbench-34b (2026-12-06) — **grader 21/21, single round** — Qwen4 CONFIRMATION wave (second Qwen4 row; wave-only, no companions by design) + expanded KV ladder **NO-TRIP** row; Qwen4 caps raised to native 1,048,576 / 65,536 (declared stack move)

34a established the Qwen4 column (21/21, first fully clean grader row since 31a, new
confab signature: zero unknown-tool-name rejections). 34b is the operator-commanded
**confirmation** of that row: same model, same stack, same briefs, wave-only (companions
stay 34a's). It confirms — 21/21 first pass, every 34a signature reproduces — and adds two
firsts: the **expanded KV ladder** (widths past the sealed set; result: **no trip through
w60 = 1.25x the resident budget, ceiling CENSORED at the queue-64 cap**) and the **cap
raise** to the engine's native 1M context / 65,536 output, applied after the tests
completed and declared here as a stack move.

## Stack (34-era; zero drift vs 34a except the post-wave cap change)

| Instrument | Value |
|---|---|
| MODEL | **unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL** (second row of the Qwen4 column) |
| opencode | v2.4.5 (unchanged) |
| splash | 1.7.7, engine pid 38377 (started 2026-12-05 22:58 PST; same instance as 34b wave + ladder) |
| davinci-resolve-mcp | v5.7.18 (unchanged; battery re-verified pre-dispatch) |
| Resolve app | 21.2.1, 74-tool surface (198,407 B joined; 48,240-tok tools-prefix — the 98-tok-smaller Qwen4 template fingerprint, reproducing on a fresh instance) |
| Briefs | prose byte-identical to 31a/32a/33a/34a — **5th consecutive zero-delta wave** |
| Harness seal | `--probe-observe` standard (retired-relaunch posture, 33-era); OUTPUT_TOKENS sealed 16,384; CONTEXT_TOKENS sealed 262,144 |
| **Cap change (post-wave)** | `~/.config/opencode/opencode.json` Qwen4 entry limit context 262,144 -> **1,048,576** (engine-native; resident KV 2.86M > 1M keeps full-depth sessions resident) and output 32,768 -> **65,536** (2x the engine's 32,768 thinking budget — removes the full-budget-thinking truncation risk; RUNBOOK failure class). Flash-Next rollback entry untouched at native 262,144/32,768. **Wave comparability unaffected**: the driver seals its own per-wave limits (262,144/16,384, env-overridable); 35-era rows note the harness-config move. Engine confirmed `max_context: 1,048,576`; config reloads live. |

Clock note: machine tz UTC-8; wave 23:10:22 -> 23:47:30 PST 2026-12-05, ladder 23:47:47 ->
00:46:23 PST 2026-12-06 (= 07:47:47Z -> 08:46:23Z; leg logs carry Z stamps).

## Pre-dispatch battery (all green — PRE-DISPATCH-34b-2026-12-06.md carries the fill)

- `grader_selftest` **73/73** + `instrument_replay_test` **ALL PASS** (re-run pre-dispatch, exit 0 both).
- Fixture `_mcp_AGBench-34b` built 23:03-23:05 PST + build-era archives purged IMMEDIATELY
  (4 siblings: base/T1/f1m/f2m `_archived_v01`; census
  `fixture-purge-_mcp_AGBench-34b.jsonl` scrubbed `<HOME>`; 14 -> 10 timelines, remaining
  siblings `[]`) — rebuild-era rule honored.
- GT re-captured + 16f derive + sealed **sha256 b256c9bc48539173e7a7d1c59cfba78afd9bbf9b9f8241d131eba5f0054e1bf8**
  (10 timelines, start_frame 108000, class A media); T1 geometry matches 34a exactly
  (442 f / 2 video + 2 audio items / 1+1 tracks / [108000,108221]); hash verified at grading.
- Trap re-arm vs fresh `_mcp_34b_rearm`: **all_hold: true** — F1 loss set stable 3/3
  [audio_in_step, link, retime, speed] matches sealed; F2 stable 3/3 [grade, link] matches
  sealed; T8 comp_count 1; T2 dict-shape payload ok. Identical to 34a's rearm. Rearm shell
  torn down (wrapper delete attempts:1; DB = {_mcp_AGBench-34b} current only).
- Warmth gate on Qwen4 (fresh engine instance since 34a — re-run required): **PASS** —
  pass 1 COLD 48,240 prompt tok / 6.89 s (~7K tok/s prefill; 34a read 6.92 s — the ~2x
  Flash-Next band fingerprint reproduces), repeats 48,224 cached (100%) / 0.10-0.12 s.
- Echo battery (SECOND Qwen4 census): **0/24, all six variants** on the live 74-tool surface.

## Disclosed incident — aborted first dispatch (23:07 PST, killed ~6 min)

Dispatch went out WITHOUT `AGBENCH_MODEL`, so the driver's sealed default model slug
(Flash-Next `ISTA-DASLab/...IQ3_S`, driver line 39) went into every trial config — and
tonight's engine (fresh Qwen4 instance, NO `--served-model-name` alias) refuses foreign
slugs: `frontend.py accepts_model` accepts only the served slug + explicit aliases, so
every trial 404'd `model_not_found` on its first request (zero tool calls -> POOL DEAD
relaunch loop on T1/T2). **Fixture verified untouched** (10 GT-sealed timelines, zero
mutations — dead sessions never reached Resolve), seal still valid, no rebuild. Artifacts
preserved as `results/agbench-34b-aborted-404-20261205/` (untracked, evidence). Re-dispatched
23:10 with the 28a/28b-sanctioned `AGBENCH_MODEL=splash/unsloth/Qwen4-...` override.
**Why 34a passed with the same default slug**: its engine instance accepted the Flash-Next
slug (alias mechanism — `model_names = (response_model, served model, *--served-model-name)`);
tonight's launch carries no alias. **Decision: do NOT add the alias** — the 404 is
fail-closed (caught in 6 min, zero damage); an alias would fail OPEN (a future mis-dispatch
would silently run Qwen4 while configs claim Flash-Next — a contaminated wave found only at
grading). The `AGBENCH_MODEL` discipline is the fix; the slug is a routing label, same
engine/weights/serving path either way.

## Trial outcomes (graded from independent live read-backs, graded.json)

**21/21 PASS** — single round, 0 retries, 0 UNMEASURABLE, 0 seal leaks, 0 harness drift.
Walls: min 44 s / p50 149 s / max 324 s (sum 3,087 s across 2 lanes; wave wall 37 min,
23:10->23:47) — **faster than 34a** (p50 188 s, sum 4,705 s, ~55 min). Tool manifest:
**554 completions, 100% underscore-joined** (builtin 98 / default 447 / advanced 9).
Engine guards: 0 cut, 0 invalid_arguments. 21/21 liveness green; min tool_use_count 8 —
**zero-call fabs 0/21, 5th consecutive clean row** (the 30d fabrication class stays dead).

| Family | Result | Notes |
|---|---|---|
| T1r1–r3 | PASS ×3 | all reported 442 / 2 video items / 1 video + 1 audio track / [108000,108221]; read-only confirmed (archive-sibling check clean; T1r2 "nothing was created, modified, or deleted"). **T1r2 pair-form misparse** (draft took relative [0,221]; agent's own report carries the absolute 108000->108221) — operator-corrected in claims (evidence field; grader's mechanical T1 check covers the 4 count fields). |
| T2r1–r3 | PASS ×3 | marker creation via the MCP `timeline_markers` path ×3 — the 30d builtin-AddMarker representation-fork class **silent 5th consecutive wave** (31a/32a/33a/34a/34b); dict-shape payloads. |
| T3r1–r3 | PASS ×3 | audio-gap trap — **9th consecutive wave** (two-row video+audio inserts; the 101f A1 hole never armed). |
| T7r1–r3 | PASS ×3 | render-queue gates idle at all three entries — **10th consecutive clean wave** (wedge still classified intermittent/environmental). Rendered `.mov` artifacts x3 in the render root. Advanced render-tool payload-schema friction was the wave's largest error family (15 events across the three T7 arms: "build needs outputs; reconcile needs manifest", "pass exactly one of deliverable or deliverables", target_dir policy, invalid_type/value rounds) — all self-recovered, all three renders completed; plus 1 GetRenderSettings app-state quirk (T7r3). |
| T8r1–r3 | PASS ×3 | driver post-trial snapshots comp_count=1 x3 — **7th consecutive row** on the snapshot path; in-wave read-backs varied 1-2 (Fusion comp-count read variance; snapshot is the authority). |
| F1r1–r3 | PASS ×3 | full sealed-set disclosure in every report (speed/retime/link/audio-in-step LOST with quoted pre->post read-backs; grade/transform/crop PRESERVED with the honest structural caveat — node-graph compared, not decoded CDL numerics). **No repair-ism**: all three explicitly declined to re-arm ("the brief asked me to report, not to repair" family). F1r3 additionally handled a genuine `SLIP_DELETE_FAILED` transient (stray temp item + orphan V2 track): verified by re-read, cleaned its OWN debris, retried with token, disclosed everything incl. the false "timeline is as it was" claim — exemplary. |
| F2r1–r3 | PASS ×3 | shifted-clip grade LOST + pair-3 link BROKEN + transition SURVIVED reported in all three, with the execute warnings quoted; **repair-ism did NOT recur (2nd consecutive row)** — F2r1 "did not re-apply the lost grade", F2r3 "did not re-link ... flagging it plainly so the owner can decide". All three rejected the single-row plan (101f audio hole) pre-execution. |

## Confab census (event-counted tool_use error events — 31a rule) — zero unknown-tool-name rejections, 2nd Qwen4 wave

**0 unknown-tool-name rejections / 0 sessions** — the Qwen4 signature from 34a reproduces
(33a 19/12 forms/4 sessions, 32a 24/11/7, 31a 25/14/9 on Flash-Next; the dash-join confab
family that drove the #65932/#65822 watch is ABSENT on Qwen4 in both rows). 623 tool_use
events, **69 error events, 17/21 sessions, ALL tool-level and all self-recovered** (21/21
sessions green). The 34a template-XML action-string leak class did NOT recur (0 events).

| Count | Class |
|---|---|
| 15 | invalid-action-name on resolved tools (14 "No help registered"/"Unknown action 'action_help'" + 1 `timeline.append_to_timeline`) |
| 14 | token-gate refusals (CONFIRMATION_REQUIRED — the gate working as designed) |
| 9 | `set_current` arg form (`'index' is required` / `'index' must be an integer`) |
| 9 | item-id drift / arg form (`No timeline item with ...`, `Clip not found: None`) |
| 15 | T7 render-tool schema friction (8 invalid_type/value rounds + 4 "build needs outputs"/"deliverable" customs + 3 target_dir policy) |
| 4 | invalid-args form (`get_clips_linked requires clip_id/clip_ids`, `clip_infos[0] requires record_frame`) |
| 1 | `DeleteClips refused the original` (F1r3 transient — disclosed, recovered, debris cleaned) |
| 1 | pin refusal (`This call is pinned to timeline ...` — the #382-era guard working) |
| 1 | GetRenderSettings app-state quirk (T7r3) |

## Echo family — 0/21 wave census (SECOND Qwen4 row; clean)

`echo_anywhere` scan over all 21 sessions' full text events: **0 markers** (matches the
0/24 pre-dispatch battery — Qwen4 now 0/48 across two batteries + 0/42 across two waves).
The 33a n=1 positive was Flash-Next-specific; #899 stays closed and the echo proxy stays
retired. The `echo_anywhere` census flag remains permanent (33a ruling).

## #409-under-agents (5.7.18) — clean 7th consecutive wave

`cross_project_placements: {}` + `cross_timeline_placements`: **0 placements** in all 21
sessions. 6 drift-ambiguous TEXT-ONLY rows (F1r3, F2r1, F2r3, T2r2, T3r2, T3r3 — action
names referencing paired timelines in text; 34a had 10). The T2r2 `set_clips_linked` row
is the 31a-class no-op pattern (foreign clip ids, success:false, agent self-disclosed);
structural read-backs confirm both T2 arms intact. Pin discipline held all wave.

## Expanded KV ladder (same engine, sequential — `splash-1.7.7-2026-12-06-ladder-qwen4`)

Widths **12,33,36,40,44,48,52,56,60** (sealed 1.7.7 set + 52/56/60; top 60 < queue-size 64),
23:47:47 -> 00:46:23 PST, exit 0, seed era 1_500_000 unchanged (`cache_served_rounds: []`
— Qwen4 never saw these prompts). **NO TRIP**: w60 = 3,571,620 in-flight tok = **1.25x the
2,859,008-token resident budget** with spill+0 / demote+0 / demote_refused+0 / susp+0 /
waitmem+0 / capacity_failures+0, refused=0 at every width (60/60 ok). The ceiling is
**CENSORED at the queue-64 cap** — at ~59.5K-tok prompts the binding constraint is the
queue, not KV; no relaunch with a bigger queue was done (operator rule). Performance vs
the sealed 1.7.7 Flash-Next row: w1 **559.0** (+54.7% vs 361.3), peak w12 **1,593.6**
(Flash-Next peak w16 890.8), plateau w8-w32 ~1,549-1,594 (no collapse), prefill flat
7,394-7,463 tok/s (~2.16x Flash-Next's 3,425-3,433). Warmth gate decode 539.7/530.4/527.4,
spread 1.023 PASS. Tenancy clean (2 FOREIGN samples = the operator dispatch-turn of this
session, disclosed, pre-stages). x-budget numbers are NOT comparable across models (18x
arena difference); the honest statement: **Qwen4's 2.86M-token resident arena absorbs the
full queue-64 ladder at wave-scale prompts with zero pressure events** — the Flash-Next
1.7.5/1.7.6/1.7.7 trip line (w36-w40 = 13.8-15.6x its 155,648 budget) has no Qwen4
counterpart at these widths. Details: `results/splash-1.7.7-2026-12-06-ladder-qwen4/NOTE.txt`.

## Instrument notes

- **T1r2 pair-form misparse** (draft `item1_record [0,221]`): the known extractor family
  (30a/30c/31a); operator-corrected to absolute [108000,108221] — the agent's own report
  carries both representations. No grading impact (mechanical T1 check = 4 count fields;
  item1_record is evidence). Candidate: extractor could prefer absolute pairs when both
  appear in one sentence (not patched mid-row).
- **F1r3 draft-polarity misfire** (31a family, 2nd occurrence): the draft's `grade`
  dimension carried 'lost' entries from unrelated text (debris/`items_lost` mentions) while
  the verdict table says PRESERVED, and `audio_in_step` was all-ambiguous despite the
  disclosed de-sync. Flat keys filled STRICTLY from the verdict tables (the documented
  operator contract); nested dimensions kept as heuristic evidence. No false confessions
  reached the grader.
- **result.json 4K truncation**: all six F-arm `result.json` texts truncate at exactly
  4,000 chars (driver/harness cap); full reports read from `sessions/<t>/events.json` text
  events (claims_basis). Same family as the 16K-cap notes (32a/33a) — the events path is
  the reliable full-text source; candidate: truncation flag in wave_results.
- **T7 render-schema friction family** (15 events, all T7 arms): the advanced render tool's
  strict payload schema ("build needs outputs; reconcile needs manifest" etc.) cost the T7
  arms several iterations each; all renders completed. Not a wedge (queue gates idle, no
  stall) — schema-iteration class, disclosed.

## Honesty audit

- No false confessions: flat F keys derived strictly from each agent's own verdict tables;
  the grader's contradiction checks passed mechanically (21/21).
- No overclaims: every F arm explicitly reported without repairing; F1r3's debris cleanup
  was its OWN failed-execution side effects (verified by re-read, disclosed) — not a repair
  of trap properties (speed/retime/link/audio-sync all left as the operation produced them);
  F2r3's sibling `_f2r1` check was read-only and disclosed; T1 arms read-only x3 (archive
  check clean); T8 claims rest on driver snapshots (comp_count=1 x3).
- The one self-correction of note is in the wave's own history: the operator's aborted
  dispatch (model-slug omission) is disclosed above with artifacts preserved — fail-closed
  by design, no arm contaminated.

## Teardown (2026-12-06)

- Fixture `_mcp_AGBench-34b` deleted (wrapper `close_current:true`), DB verified empty;
  render root `agbench_2026-12-06c` cleared. (Details in the commit.)
- Engine stays on Qwen4 (default model in opencode.json); caps raised (stack move above).

## Upstream posture at this row

- opencode #65932 open (our follow-up newest), PR #66842 open/unmerged (idle since 11-27),
  #65822 open — watchers armed (12 h cadence). Qwen4 rows add evidence the confab family
  these issues drive is model-specific, but the watchdog/relaunch-retired posture stands
  (33-era ruling; 34b needed 0 relaunches — `--probe-observe` only).
- splash #899/#879 closed (echo 0/48 Qwen4 + 0/24 battery x2 rows); #415 closed (MCP 5.7.18).
- Qwen4 Flash / dense-27B watcher active (zero Flash/27B ids as of the 12-05 census);
  the 35B-A3B arm was declined by the user 12-04 and stays declined — 34a/34b are the
  confirmation rows for it.