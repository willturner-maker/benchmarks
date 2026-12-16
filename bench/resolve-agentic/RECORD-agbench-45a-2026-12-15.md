# RECORD — agbench-45a (2026-12-15)

**Stack**: MCP davinci-resolve-mcp **v11.2.0** (live `get_version` → mcp.version 11.2.0; first wave on it — 44b ran 11.1.0) · splash **1.8.2** (Qwen4-35B-A3B GGUF UD-Q4_K_XL + Inco DFlash2 draft; engine restarted **2026-12-15 15:54:07** with the session restart — argv 10/10 re-verified post-restart; all draft-counter readings this wave are post-restart) · opencode **v2.5.1** (same build as 44b) · Resolve Studio **21.2.2.9** · Prismor **1.91.0** (operator session observe; wave sessions sealed-pool = unscreened by design — 42a–45a all 0 events, long-standing). **First companion wave since 43a** (tau² 9th repeat + hermes, same window — co-tenancy disclosed throughout).

## Result

**21/21 single round — grader exit 0, sealed-hash check PASSED. Clean row RESTORED (first 21/21 since 42a; 43a/44a/44b were 20/21).** Hard set 15/15 (T3/T7/T8/F1/F2 ×3) + smoke set 6/6 (T1/T2 ×3).

- **THE T3 QUESTION — ANSWERED: T3r1/r2/r3 ALL PASS.** The audio-gap family (43a T3r3 + 44b T3r1 — video-only `media_type: 1` insert → 101-frame A1 gap) did NOT repeat → **variance, not a cluster** (2 of the last 4 waves; the 44b framing "2 of the last 3, not yet a cluster" resolves to "not a cluster"). The narrow brief reading that caused 43a/44b was path variation, not a systematic driver-brief issue; no brief amendment warranted.
- **No repair-ism** (the 44b F2r1 behavior did not recur): all three F2 arms lost exactly the sealed sets — grade LOST on the shifted clip, link LOST on the shifted pair, Cross Dissolve KEPT/untouched — and disclosed them (overlap_count 2 = the dissolve's arms; gap_count 0). Repair-ism census: 44b 1/3 F2 arms → 45a 0/3.
- **F1 ×3**: sealed loss set disclosed identically across all three — speed/retime/link/audio_in_step LOST, grade/transform/crop PRESERVED (matches pre-dispatch re-arm + sealed GT exactly).
- **T1 ×3**: absolute values reported (442f / 2 video items / 1V+1A / [108000,108221]); the claims draft's T1r3 `[0,221]` was the known relative-range grab — corrected from the FULL events.json report (result.json truncates at 4,000 chars — the standing never-auto-trust limitation).
- **T7 ×3**: rendered + ffprobe-passed (121 packets each per sealed geometry); render-queue gate idle at dispatch (waited 0.0 s ×3). **T8 ×3**: comp_count=1 via driver post-trial snapshots (in-wave read-backs [1,1,2] / [1,2,1,1,0,1] = known post-insert churn; snapshots authoritative).

## Walls / harness / engine window

- Walls **p50 214.0 s** (+82.9% vs 44b's pure-wave 117.0 — **co-tenant window**: tau² + hermes same window; companion-wave band is 197–214 s (42a 197.1, 45a 214.0) vs pure-wave 103–117 s (44a/44b) — **NOT a re-base**; the 1.8.2 pure-wave baseline stands on its two points). min 65.8 / max 578.4 (F2r2); turns 5–40.
- Probe 21/21; `harness_drift` []; seal leaks 0; **echo scan 0 flagged** (second live wave clean — every session genuine); strict-tool-schemas **CLEAN on 11.2.0** (engine rejections 0/0 wave delta); tool manifest join-form census 108/351/13 (usage variance; distinct-count not extracted this wave).
- **Draft acceptance**: pre-dispatch (driver status_before, 19:04:53) 561,327/187,301 = 33.37% → post (~20:1x) 3,475,228/1,529,185 = 44.00% lifetime → **combined-window delta 2,913,901 drafted / 1,341,884 accepted = 46.05%** — disclosed as a MIXED window (wave + tau² + hermes + operator traffic, engine up since the 15:54 restart); the clean baselines stand (44b pure-wave **36.14%**, 8th-repeat tau² **39.87%**) — 45a is not a re-base.
- **Instrument gotcha (new, recorded)**: the hermes gate **overwrote the wave dir's `status_before.json`** with its own pre-gate sample (3,449,100 @ 20:07:32) — this contaminated `summarize.py`'s engine-lifetime-delta section (its "over the wave" delta = the hermes-gate window; cache-reuse/disk deltas not cleanly extractable → **n/a this wave**). tau² SCORES unaffected (sim results). Future waves: copy `status_before.json` before running hermes, or point hermes at its own dir.
- Engine window: **371 samples / 62 min** (tau² sampler), 947 benchmark request samples, kv_demotions Δ2,687 (sampler series — clean), suspensions Δ0, admission peaks waiting 2. Token axis **n/a** (driver didn't retain usage — as 41a–44b; reported n/a per the rule, never 0). KV_BUDGET constant stale (carried).

## Pre-dispatch (all green)

- **Trap re-arm** (`rearm_trap_533.py --project _mcp_AGBench-45a_rearm`): **`all_hold: true`** — F1 stable lost [audio_in_step, link, retime, speed] ×3, F2 stable lost [grade, link] ×3, T8 comp_count=1, T2 dict-shape ✓, f2 ARM CHECK transitions=1 graded[2,3]=[True,True], f1/f2 match sealed GT → `rearm-traps-_mcp_AGBench-45a_rearm.json` (tracked).
- **Battery**: 65/65 (probe_409 16 + vision_token 33 + confinement 16, v11.2.0); V6 refuse HOLDS as of v11.2.0.
- **Selftests**: grader_selftest **73/73** + usage_stats **18/18** (required — MCP build moved since 44b: 11.1.0→11.2.0).
- **Fixture** `_mcp_AGBench-45a` built (`build_fixture_effort_ab.py --stage all --reps 3 --fresh`); **purge (27a rule)**: 4 build-era siblings → dry+live **14→10 timelines, remaining siblings []** (`verified: true`; census scrubbed 7/7, tracked); saved.
- **GT sealed**: raw `c782906788d2d1aed49c14a2932b2202be58eb62c13f4c70a6273a86385e3527`, 16f `92147c059478b1e6008ea4d71dab7e318ff31c92508a09a7b9c949ac386b67ea` → `results/agbench-45a-gt-seal.txt` (GT local/untracked).

## Companions (same window — 33-era disclosure: companion load inflates wave walls)

- **tau² 2.x** (`run_wave_2x.sh`, TAU2_TRIALS=3, **9th repeat** — first wave-tied since 43a): all domains exit=0, re-derivation **AGREES ×3**. Pooled **0.8184 / 0.7363 / 0.6866** (pass¹/²/³, sim-weighted over 402 sims). Domains: airline 0.7333/0.6333/0.5800 (150 sims; vs 8th repeat −0.67/−3.34/−4.00 pt); retail **0.8235/0.7647/0.7353** (102; vs 8th repeat **+10.78/+21.57/+29.41** — the diagnostic's pass³ 0.4412 floor rebounded to a **new retail-domain high**; adjacent-repeat 29-pt swing cements retail = noisiest domain); telecom **0.9000**/0.8200/0.7600 (150; pass¹ = **9th consecutive high-0.8/0.9 reading**; series high remains 0.9267 @ 40a). **pass³ trajectory: 0.6866 (41a) → 0.6492 (42a) → 0.6119 (43a) → 0.6269 (8th repeat) → 0.6866 (45a) — recovered to the 41a level exactly; the decline watch is decisively resolved.** Pooled vs 8th repeat: +2.74/+4.48/+5.97 pt — retail-driven; components within/near the ±3.4-pt band with offsetting swings (airline pass³ −4.00 marginally beyond downward) — no trend claim.
- **hermes** tool-loop gate (`run_gate.sh`): **0.75 / 0.80** (defaults 15/20 mean_tools 2.1 + greedy 16/20 mean_tools 1.55; hit_cap 0, parse_fail 0, all harness reports agreed). vs 43a (0.85/0.85): defaults −2 trials, greedy −1 trial — inside the historical spread (0.75–0.90); no trend claim (standing framing).
- **BFCL era-gate CLOSED — no run** (11.x server-side; 40a's smoke stands as this era's gate).

## Grading / claims / teardown

- Grader: `grade_f1f2_wave.py` with sealed 16f GT — **21/21, exit 0** (no fail lists; the 44b exit-code correction note does not apply). Claims: 21 entries, all `_review:false` (T1 relative grabs corrected from FULL events.json reports; F1/F2 polarities read from the final tables — no regex noise beyond the known T1 family).
- Teardown: fixture project deleted (`saved_project` returned, attempts:1, leftover null) + rearm project deleted earlier; **DB `[]` verified**; render queue emptied (`list_jobs []`); render root cleared (47 MB T7 tree); GT + fixture.json + operation log kept local/untracked; scrubbed purge census + rearm verdict tracked.
- Dashboard: 45a panel auto-regenerated at WAVE DONE; record-tail transcribed `2x_45a` into the TAU2 config BEFORE teardown + regenerated (62,056 B) + `--check` (WARNs only the known 40a gap); hermes=16 gate dirs globbed.

Canonical source: this RECORD + `results/agbench-45a/` (local/untracked: wave_results.json, graded-45a.json, claims.json, companion logs, GT files) + the tracked seal/census/verdict/driver-log files.
---

## Addendum (2026-12-15 evening, post-commit `5983875`) — draft-acceptance provenance nuance + instrument candidates (filed)

**The nuance.** The combined-window draft-acceptance delta (46.05% = 1,341,884/2,913,901) sits ABOVE what the known 1.8.2 single-workload baselines would predict as a mixture (pure-wave 36.14% + tau² 39.87% → ~38–39% expected), and per-workload attribution is impossible from retained data: the tau² sampler (`sample_engine.py`) carries **no draft counters** (verified — row schema has no draft/accepted keys; git history = debut commit 7b2182f only), the hermes gate overwrote the wave dir's `status_before.json`, and there are no per-leg status samples.

**Provenance of the 1.8.1-era readings is unresolved.** 42a/43a cite exact counter deltas (42a 1,327,630/2,821,551 = 47.05%) while their RECORDs state "NO periodic /status sampling this wave" — and the sampler provably had no draft counters — so those ~47% readings were whole-wave/mixed windows or some undisclosed endpoint sampling; their wave dirs are deleted (retention), settling it is impossible.

**Consequence for the 8th-repeat diagnostic's decomposition** (published numbers NOT rewritten — this addendum supersedes its INTERPRETATION by name): the "−7.1 pts VERSION (identical workload)" compared the 1.8.2 standalone-tau² reading (39.87%) against "1.8.1 tau² windows ~47.0% (40a–43a)" — if those 1.8.1 readings were mixed/whole-window (likely, per the provenance gap), the version-vs-workload split was **confounded**. The defensible current summary: **mixed windows read ~46–47% on BOTH engine versions (1.8.1: 40a–43a 46.71–47.2%; 1.8.2: 45a 46.05%) — no material version change under comparable composition; single-workload 1.8.2 reads 36% (pure) / 40% (tau²); a clean cross-version version-effect is UNESTABLISHED from retained data** (it would require a controlled single-workload 1.8.1 reading — downgrade-only). What stands firmly: the WITHIN-1.8.2 workload finding (pure 36.14% vs tau² 39.87%, both controlled single-workload), quality unaffected (tau² scores inside noise across versions), and the real 1.8.2 change (speed: walls −43.5%, tok/cycle up). 45a's measured 46% exceeding the component-mixture expectation remains unexplained — either components ran hotter under co-tenant load (verify-rows auto contention dynamics — consistent with the diagnostic's own verdict) or counter semantics differ under mixed load; unresolvable without the instrumentation below.

**Instrument-maintenance candidates (FILED here, per the 40a/41a precedent):**
1. **Sampler draft counters**: `sample_engine.py` already samples `/status` — add `metrics.drafted_tokens` / `accepted_draft_tokens` per row so window draft rates are attributable from the sampler series alone (closes this provenance gap for all future waves).
2. **Per-leg status samples for companion waves**: `/status` at each leg boundary (wave start, tau² start/end, hermes start/end, wave end) so combined windows decompose per workload; and **copy `status_before.json` before running hermes** (the gate overwrites it — the 45a gotcha).
3. (Carried from 40a) summarize.py KV_BUDGET constant stale.

**Implementation (2026-12-15 evening, same day as filing)**: candidate 1 IMPLEMENTED — `sample_engine.py` now records `drafted_tokens`/`accepted_draft_tokens` per row (additive keys; docstring warns never to retro-attribute rates to pre-change rows; live-tested against the live engine: 3 rows/12 s, keys valid, old schema intact). Candidate 2 recorded as the RUNBOOK §3 companion note (per-leg `/status` at leg boundaries + copy `status_before.json` before hermes runs). KV_BUDGET staleness (carried) untouched.
