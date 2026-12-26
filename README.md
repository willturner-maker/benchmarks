# Benchmarks

Version-to-version and model-to-model benchmark baselines for a fully local DaVinci Resolve
Studio + AI workstation (Splash inference engine + Resolve MCP server + supporting tools), kept
separate from the dashboards they instrument. Each suite is a fixed-condition measurement meant to
be re-run and diffed after an upgrade or a model swap. Grading is always from independent
read-backs (ffprobe, timeline geometry, engine status, operation logs), never from a model's own
claims.

**Reference host for all published baselines:** Apple M5 Ultra, 64-core GPU, 96 GiB unified
memory, macOS 27.2.0.

The current model axis is **Qwen4-35B-A3B** (daily default) against **Qwen3.8-Flash-Next**; the
model-comparison series (agentic waves, the engine ladder, tau², hermes, BFCL) starts at wave
`28a` (2026-11-29). Everything before that era is archived — see [`archive/`](archive/).

## Start here

| What you want | Go to |
|---|---|
| The rendered front door (scorecards + docs, on Pages) | [index.html](https://willturner-maker.github.io/benchmarks/) |
| High-level explanation of the stack and why these suites exist | [`docs/OVERVIEW.md`](docs/OVERVIEW.md) |
| Current standings, comparability rules, and score tables | [`docs/leaderboard.md`](docs/leaderboard.md) |
| The model axis side by side — Qwen4 vs Flash-Next | [`docs/qwen4-vs-flash-next.md`](docs/qwen4-vs-flash-next.md) |
| How to run a suite on your own machine / submit a row | [`CONTRIBUTING.md`](CONTRIBUTING.md) |
| Machine-readable results schema | [`docs/schema.md`](docs/schema.md) |
| Pre-2026-11-29 material (old scorecards, retired tracks) | [`archive/`](archive/) |

## Suites

Active suites live under [`bench/`](bench/). Each row links the results doc (full detail,
re-run recipes) and the latest standing.

| Suite | Results doc | Scripts / raw data | Latest |
|---|---|---|---|
| DaVinci Resolve MCP — agentic waves | [`docs/resolve-agentic-benchmark-results.md`](docs/resolve-agentic-benchmark-results.md) | [`bench/resolve-agentic/`](bench/resolve-agentic/) — briefs, `RUNBOOK.md`, `wave_driver_f1f2_opencode_v2.py`, grader + `grader_selftest.py`, `check_media.py` (run it on your own footage) | [wave 48b — 21/21](bench/resolve-agentic/RECORD-agbench-48b-2026-12-20.md), first wave on the Muse Glimmer daily default (top_k=64 fix); 34–48b series: 17/19 fully clean; hermes 0.60/0.60 (Glimmer first run, single run); see [`docs/figures/fig-wave-trend.png`](docs/figures/fig-wave-trend.png) |
| Splash engine — concurrency / KV | [`docs/splash-engine-benchmark-results.md`](docs/splash-engine-benchmark-results.md) | [`bench/splash-concurrency/`](bench/splash-concurrency/) — `ladder_kv.py`, `kv_bracket_2026-11-19b.py`, `run_clean_detached.sh`, `deep_decode_2026-12-04.py` | [1.7.7 ladder + 36a external-cache check](docs/splash-engine-benchmark-results.md) — external SSD tier: no measurable degradation |
| Splash engine — model behavior (refusal probe) | [`bench/model-behavior/README.md`](bench/model-behavior/README.md) | [`bench/model-behavior/`](bench/model-behavior/) — `refusal_probe.py` (36 test stimuli, 12 categories, per-arm rates; results local by design — public repo) | created 2026-12-10 (user censorship test); v1 baseline on Qwen4-35B-A3B |
| Tool-loop gate — tool hygiene | [`docs/tool-loop-gate-benchmark-results.md`](docs/tool-loop-gate-benchmark-results.md) | [`bench/tool-loop-gate/`](bench/tool-loop-gate/) — `run_gate.sh`, `summarize.py`; upstream `hermes_loop_gate.py` @ `6dc6f0e` (unmodified) | [wave 48b — 0.60 / 0.60](docs/tool-loop-gate-benchmark-results.md) (Glimmer first hermes run, single run); Qwen4-era band 0.75–0.90 — see [`docs/figures/fig-hermes.png`](docs/figures/fig-hermes.png) |
| τ²-bench — environment-graded agent tasks | [`docs/tau2-bench-benchmark-results.md`](docs/tau2-bench-benchmark-results.md) | [`bench/tau2-bench/`](bench/tau2-bench/) — `run_wave.sh` (1.x, frozen) + `run_wave_2x.sh` (2.x, active), `summarize.py`; upstream `sierra-research/tau2-bench` | [2.x repeat 9 (45a)](docs/tau2-bench-benchmark-results.md) — pooled **0.8184/0.7363/0.6866** (402 sims); 48a companion (Glimmer) pooled **0.9129/0.8881/0.8731** — see [`docs/figures/fig-tau2-2x.png`](docs/figures/fig-tau2-2x.png) |
| BFCL v4 — public-board tool calling | [`docs/bfcl-benchmark-results.md`](docs/bfcl-benchmark-results.md) | [`bench/bfcl/`](bench/bfcl/) — `run_bfcl.sh`, `bfcl_splash.py`, `bfcl_brave_search.py`; upstream `gorilla` @ `6ea5797` (unmodified on disk) | [39a — 72.56%](bench/bfcl/results-bfcl-39a-2026-12-09.json), scope+ TIE vs the 38a anchor (73.49 = rank 2/109, band 2–8; WS-provider caveat) |
| Visual venv — OpenCV | [`bench/visual-venv/README.md`](bench/visual-venv/README.md) | [`bench/visual-venv/`](bench/visual-venv/) — bench script, cold-run probe, run JSONs (fixtures withheld; hashes in the JSONs) | opencv-python 5.1.0.95 current (run6) |
| SWE-bench Pro — containerised repo bugs | [`docs/swebench-pro-benchmark-results.md`](docs/swebench-pro-benchmark-results.md) | [`bench/swebench-pro/`](bench/swebench-pro/) — `PILOT-SCOPE-2026-12-21.md`, `PREP-stage4-2026-12-24.md`, `RECORD-stage{2,3,4}-*.md`, `write_test_patch_files.py`, `harbor-0.30.0-sticky.patch` | [Stage 4 — Glimmer 88/92 (95.7%) vs Qwen4 86/92 (93.5%)](bench/swebench-pro/RECORD-stage4-2026-12-24.md), Python/JS-TS exact ties, Go separates on 1800 s timeouts only; oracle gate excluded 18 broken tasks; `disable_web_search` fix confirmed |

Retired / one-off suites from earlier eras (terminal-bench track, Blender benchmark, dated
clean-run / effort-A/B / RAM-coexistence / quant-memory experiments) are in
[`archive/bench/`](archive/bench/) — see [`archive/README.md`](archive/README.md).

## Figures

One-glance cards for every active suite, generated 2026-12-25 from committed
RECORDs / result JSONs (sources cited on each card). The dashboard
([`dashboard.html`](dashboard.html)) is the live auto-generated view; these
cards are the shareable snapshots.

| Suite | Figure |
|---|---|
| Resolve agentic waves (34–48b + pre-34 strip) | ![Wave trend](docs/figures/fig-wave-trend.png) |
| tau² 2.x repeats | ![tau² 2.x](docs/figures/fig-tau2-2x.png) |
| BFCL v4 | ![BFCL](docs/figures/fig-bfcl.png) |
| hermes tool-loop gate | ![hermes](docs/figures/fig-hermes.png) |
| Splash decode ladder | ![Splash ladder](docs/figures/fig-splash-ladder.png) |
| KV budget trips | ![KV trips](docs/figures/fig-kv-trips.png) |
| SWE-bench Pro (Stages 3 + 4) | ![SWE-bench Pro](docs/figures/fig-swebench-pro.png) |
| Visual venv (OpenCV) | ![Visual venv](docs/figures/fig-visual-venv.png) |
| Model behavior — refusal probe | ![Model behavior](docs/figures/fig-model-behavior.png) |
| Injection resistance | ![Injection resistance](docs/figures/fig-injection-resistance.png) |
| Error recovery | ![Error recovery](docs/figures/fig-error-recovery.png) |
| Long-session retention | ![Long-session retention](docs/figures/fig-long-session-retention.png) |
| Blender scene-build | ![Blender scene-build](docs/figures/fig-blender-scene-build.png) |

## Leaderboard & reports

Standings across versions, comparability rules, withdrawn-row history, and the score tables live
in [`docs/leaderboard.md`](docs/leaderboard.md) (machine-readable:
[`leaderboard/results.json`](leaderboard/results.json)). Your own run comes in through the
[**Leaderboard row issue form**](https://github.com/willturner-maker/benchmarks/issues/new?labels=leaderboard&template=leaderboard-row.yml),
which asks for media class, tenant conditions, exact builds and a read-back attestation before a
row can be ranked.

The rendered scorecards and the current-era write-ups are front-doored by
[index.html](https://willturner-maker.github.io/benchmarks/) (GitHub Pages). Current-era agentic
results are published as `RECORD-*.md` inside each suite (e.g.
[`bench/resolve-agentic/`](bench/resolve-agentic/), [`bench/bfcl/`](bench/bfcl/)). The 25
self-contained HTML scorecards from the pre-2026-11-29 era are archived under
[`archive/reports/`](archive/reports/) (still served on Pages at the new path; listed in
[`archive/README.md`](archive/README.md)).

## Layout convention

- `docs/` — the results write-ups; each carries its own re-run recipe. Start with
  [`docs/OVERVIEW.md`](docs/OVERVIEW.md) if you are new.
- `bench/<suite>/` — runnable scripts + raw JSONL for that suite, named **by what the suite
  measures**, not by its first run date. Individual waves get dated labels inside
  (`results/<wave>/`), so future reruns compare against committed raw data, not summaries.
- `bench/resolve-agentic/` — the Resolve suite is **not** tied to my media: `MEDIA.md` is the
  media contract, `check_media.py` validates a candidate clip, `tasks.md` + `RUNBOOK.md` are the
  briefs and the procedure.
- `archive/` — pre-2026-11-29 material (old scorecards, retired tracks, dated one-off
  experiments), git-tracked with history preserved, banner-marked; not suites, not runnable. See
  [`archive/README.md`](archive/README.md) for the old → new path map.
- `tools/precommit-scan.sh` — pre-commit guard: refuses staged content containing local paths,
  camera/reel filenames, credential shapes, emails, or repo-local **deny terms** (kept in
  `.git/info/precommit-terms`, never committed). `bash tools/precommit-scan.sh --install` to wire
  it up, `--all` to audit the whole tree.

Media-bearing assets (bench fixtures with identifiable faces, concert frames) are never committed
in this repo, anywhere — only their SHA-256s and regeneration recipes.

Moved out of `willturner-maker/splash-dashboard` on 2026-11-06 (the dashboard repo's git history
still holds the pre-move commits).

See also [`CONTRIBUTING.md`](CONTRIBUTING.md).