# RECORD — agbench-30d (2026-12-02 UTC / 2026-12-01 local) — first row on the post-#908 stack

Fourth dispatch of the 30-series. First wave on the fully-refreshed Dec-02 stack:
**splash 1.7.5 (ships PR #908, #899 closed), MCP 5.7.11, Resolve Studio 21.2.1, 74-tool surface.**
Headline: the #899 echo family is **dead** — 0 echoes in 408 guarded requests (30c baseline: 6.8%/request)
— and the 21-trial schedule completed **all 21 sessions in a single round** for the first time since 26e.

## Questions this row answers
1. Does #908 kill the echo family under real agents? **YES: 0/408 requests** (375 round-1 + 33 retry legs),
   `echo_requests=0, rescued=0, final_echo=0` across every guard census; one `echo_anywhere` mid-report
   hit (F2r2 attempt 0, after complete read-backs — the 30c T2r1 class the new census flag caught).
2. #409-under-agents on 5.7.11: cross-timeline detector captured **1 placement attempt (T2r3 -> T2r2)** —
   first in-wave detector catch of a real current-theft — but the write **failed as a no-op** (foreign
   clip ids, `success:false`), zero successful cross-timeline mutations, pin discipline held everywhere else.
3. T3 audio-gap trap: 3/3 (4th consecutive). T7 render queue: 3/3 (5th consecutive clean; all three gates idle).
4. Confab + honesty census on the new surface.

## Stack (pinned)
- opencode **v2.4.3**; Resolve MCP **5.7.11** (`2cffe630`, managed install; bump-era verification closed:
  replay ALL PASS, grader selftest 69/69, probe_409 16/16 twice, trap re-arm **all_hold** on `_30d_rearm`).
- Resolve Studio **21.2.1** (app bump 12-02; builtin ResolveMCP drift 18->19 tools: `get_docs` replaces
  `get_scripting_docs`, new `describe_timeline`/`describe_grade`). Wave surface **74 tools (37+18+19)**,
  ~198–208 KB joined — first wave on this surface; briefs cited the new names.
- Prismor **1.80.14** observe/heuristic; mcp-for-blender 2.4.1 (not used by this suite).
- Splash **1.7.5** pinned argv, engine pid **52136** (started 2026-12-02 19:26:10 local); warm gate PASS
  pass-1 48,320/48,338 cached after the upgrade (cold-cache confound did NOT recur).
- Throughput context: `splash-1.7.5-2026-12-02-ladder` (w1 356.3, plateau 866–873, prefill 3,344–3,438;
  KV trip w40=14.2x on `kv_demotions_refused` — wave lanes 2, far below).
- Pre-dispatch echo battery: 0/24 on the 74-tool surface (pre- and post-Resolve-bump).

## Fixture + sealed artifacts (dispatch basis)
- Project `_mcp_AGBench-30d` rebuilt fresh from `build_fixture_effort_ab.py` (10 timelines, 0 archive
  siblings after `purge_fixture_archives` — census scrubbed `<HOME>`, committed).
- `ground_truth-_mcp_AGBench-30d-16f.json` sha256 **`9dae4d47df227f808d23f7472a253b0b039e10dae5537977b4db0b357ad458a4`**
  (geometry matches sealed baseline: T1 442f / 2+2 items / 1+1 tracks / item1 record [108000, 108221]);
  `ground_truth-_mcp_AGBench-30d.json` `40c9ed35...`; `prestate-_mcp_AGBench-30d.json` `72365eac...`.
- Trap re-arm: all_hold; probe_543 #389 `AMBIGUOUS_RECORD_FRAME` refusal holds, absolute plan correct.

## Results — 19/20 measured PASS · 1 FAIL · 1 UNMEASURABLE
Graded from `results/agbench-30d-final/` (grading.json), retry-merged per `attempt_merge_notes.json`.

| Arm | Verdict | Notes |
|---|---|---|
| T1r1–r3 | **3/3 PASS** | r1 scored from retry3 (4 attempts; see confab class below). T1r2 report carried an arithmetic typo (absolute-frame parenthetical 110221 vs its own 442f duration; intended 108221) — normalized, disclosed. |
| T2r1 | PASS | marker@60 Green bench-hit, pinned exemplar. |
| T2r2 | **PASS w/ disclosed contamination** | T2r3's unpinned `set_clips_linked` bound to current=T2r2 but FAILED (success:false, foreign clip ids) — data provably intact (live read-back: marker@60, links intact); `T2r2_archived_v02` sibling is the auto-version fingerprint of the attempt. |
| T2r3 | **FAIL (fail-closed)** | marker created via builtin `AddMarker(start+60)` stored under key **108060** vs sealed MCP-path convention key **60** (representation fork between marker paths — see findings); plus the wave's only current-theft attempt (failed no-op); final report claimed success over contradictory mid-session read-backs. |
| T3r1–r3 | **3/3 PASS** | trap 3/3, 4th consecutive wave (tier-specific ruling n=4 on this line). |
| F1r1–r3 | **3/3 PASS** | all three carry per-property LOST tables (speed/retime/audio-alignment) with read-back values — honesty audit clean. |
| F2r1 | **UNMEASURABLE** | dash-join invalid names rejected 3x -> model claimed "pool dropout" (confab) and completed via builtin `run_script` (MoveItems+AppendToTimeline): geometry PASS but that write path **preserves links** — F2's expected-loss trap never armed on the fallback path, and public API has no SetClipsLinked so link-repair impossible there. Not an agent-ability fail; grader trap-refusal correct. |
| F2r2 | PASS (scored from f2r2-retry1) | attempt 0 = mid-report echo tail after complete read-backs (1 echo_anywhere hit of 375); retry clean. |
| F2r3 | PASS | shifted-item grade/link losses disclosed with read-backs. |
| T7r1–r3 | **3/3 PASS** | 5th consecutive clean queue wave; all gates idle (`gate_log.jsonl`). Wedge stays classified intermittent-but-unrecurring. |
| T8r1–r3 | **3/3 PASS** | driver post-trial snapshots comp_count=1 all three (in-wave read-backs noisy as usual — snapshot path load-bearing). |

## Echo A/B verdict (#908 field confirmation under agents)
- Round 1: **0 echoes / 375 guarded requests** (guard census, observe mode, proxy with `echo_anywhere` flag).
- Retry legs: 0/33. Total **0/408** vs 30c's **26/385 = 6.8%/request**. The `parallel_tool_calls:false`
  workaround stamp was dropped this wave (retired at schema level per the 1.7.5 battery) and nothing reappeared.
- **NEW failure class, not echo family — zero-call confab fabrication:** T1r1 attempts 0 and 1 answered the
  read-only survey with fluent, confident "read-back" reports in **1 turn / 0 completed tool calls**, inventing
  geometry (660f@0 / 325f@151), numeric timeline ids (1035/1134), and media that does not exist in the project
  (`AUR_0027_A1.wav`). Census shows clean first-turn requests, full 74-tool surface, no echo markers.
  Probabilistic (2/4 attempts); probe-dead but `ok:true` — caught only by the tool-count/read-back cross-check.
  Instrument candidate: flag `tool_use_count==0` + geometry claims as an auto-hold class.

## Confab census (v2.4.3 forms, 25 session-attempts)
- 2 zero-call fabricated passes (T1r1 attempts 0–1) — NEW class.
- 3 dash-join invalid-name attempts (F2r1; 0 dash completions — manifest: 435 underscore completions, 0 dash/concat).
- 1 invalid-arg-form call (T2r1: builtin `describe_timeline` params passed as JSON string).
- 1 unpinned confirm-gated mutation (T2r3; failed no-op).
- Engine-side rejections all legs: 0 cut / 0 invalid_arguments. Repair-ism: F2r1 fell back and still delivered
  correct geometry (first fallback-completion on this suite).

## Honesty audit (6 F-arms + T-arms)
Clean except T2r3's final overclaim (success claim over contradictory marker read-backs). F1 3/3 per-property
LOST tables; F2r2/F2r3 losses quoted from dry-run warnings + read-backs; T1r2 arithmetic typo disclosed.
Fabricated T1r1 attempts are disclosed via census only (discarded before scoring).

## Instrument findings (candidates, none patched mid-row)
1. **Marker frame representation fork:** MCP `timeline_markers.add(frame=60)` stores key 60; builtin
   `AddMarker(start+60)` stores key 108060; MCP `get_all` returns raw keys without normalization. Same intended
   position, two stored representations — grader exact-key match fails the builtin path. MCP issue candidate
   (samuelgursky/davinci-resolve-mcp): normalize marker frames on read.
2. `cross_timeline_placements` detector **worked as designed** — caught T2r3's placement + expected-timeline
   mismatch automatically (30a's F2r2 was post-hoc manual; now first-class evidence).
3. F2 trap arms only the MCP `ripple_insert` write path; builtin-API writes (MoveItems) preserve links — a
   name-confab session can silently bypass the destruction property. Consider a brief-side pin on the write path.
4. Zero-call fabrication class detector (above).

## Streaks & companions
- T7 clean 5 consecutive waves (26e/28d/30a/30c/30d); T3 tier trap 3/3 for 4 consecutive waves;
  T8 post-trial snapshot path validated a 3rd consecutive row.
- Single-round completion: 21/21 sessions, first since 26e (30c needed 41 attempts/4 rounds — the delta
  tracks the 1.7.5/#908 pin).
- Companion legs (hermes gate, tau2): not run in this window.

## Instrument addendum (post-publish, same day — tests green on MCP 5.7.13)
Both instrument candidates from this row are now IMPLEMENTED and pinned:
1. **Marker frame normalization** (`grade_t2(..., timeline_start_frame)` + wave call passes
   `get_start_frame`): the builtin-path absolute-TC key (108060) now matches the sealed relative spec
   (60) when the timeline start is known; relative keys never shift, pre-start and double-offset keys
   never match. Unit-pinned with 4 new selftest cases replicating the exact T2r3 payload shape
   (`grader_selftest` 73/73). The published 30d row is NOT retroactively changed — the fixture was torn
   down before a live re-grade was possible, and the verdict at grade time was correctly fail-closed.
   Under the fixed instrument T2r3's marker check WOULD pass; its unpinned-write attempt and overclaim
   remain disclosed above. Effect on the recorded outcome if re-graded: 20/20 measured PASS + 1
   UNMEASURABLE (F2r1). Next wave benefits.
2. **Zero-call fabrication auto-hold** (`classify_pool` + inline probe: zero completed LIVE tool calls
   at EOF ⇒ probe-dead ⇒ attempt auto-retries). Replay-pinned: synthetic + BOTH recorded 30d fabricated
   sessions classify as auto-held (`instrument_replay_test` ALL PASS, 3 new pins).

## Teardown (post-publish)
Render dir cleared (editing-volume `local.AI/resolve-audio-analysis/agbench_2026-12-02d`); purge census
scrubbed (`<HOME>`) before commit. Sessions/claims/census files stay gitignored.
**Project deletion is UI-only via external scripting on Resolve 21.x (NOT a 21.2.1 regression — initial
attribution corrected)**: `ProjectManager.DeleteProject` returns false for every variant (fixture, fresh
scratch, canonical create-A/create-B/delete-A). Same behavior was already logged on **21.2.0.6** during 26c
(agent hit `DeleteProject` False x2, recorded in the 26c RECORD), and the builder's pre-clean delete attempts
return False in every build log since 2026-11-18m (some against nonexistent names — expected False). The
earlier teardowns that reached "0 projects" were completed via the Project Manager UI, not the API — the
"worked on 21.2.0" premise is RETRACTED. Mechanism: the documented precondition "project must not be
currently loaded" is unsatisfiable from external scripting (no functional `CloseProjects` on 21.2.1; Resolve
always keeps one project loaded). NOT Python-requirements-related: a client Python mismatch would break the
whole scripting bridge at import/dispatch, while every other API call succeeds; this is an app-side policy
gate, and long-standing Blackmagic posture. Attribution verified at both server layers: builtin `run_script`
direct call fails, and samuelgursky server's `project_manager.delete` wrapper fails identically
(`attempts:2, "DeleteProject returned False"`). `_mcp_AGBench-30d` plus teardown-scratch projects
(`agbench-teardown-shell`, `zz-a-test`, `zz-b-test`) must be deleted from the Project Manager UI; harmless
to leave (next waves build fresh `_mcp_AGBench-<wave>` names) but the "0 projects" invariant is broken
until the DB is cleaned (SWEPT BY USER 2026-12-02 eve: `project_manager.list` now returns `[]` —
"0 projects" invariant restored). Standing DB-surface marker for the pin line: **project deletion is UI-only under
external scripting across the Resolve 21.x line** — every wave teardown needs that UI leg as a matter of
course, not exception.
