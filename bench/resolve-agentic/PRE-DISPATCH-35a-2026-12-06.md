# PRE-DISPATCH — agbench-35a (2026-12-06) — SETTINGS A/B ARM A (official point), first 5.14.1 wave

Operator-commanded 2026-12-06 evening PST ("begin the new A/B wave … full analysis at the end …
compare if the settings have improved agentic reasoning and increased any of the agentic, hermes
or tau2 grades"). Arm A of the settings A/B program: the current engine config
(`--sampling-default temperature=1.0/top_p=0.95/top_k=20` + `--default-reasoning-effort=high`,
argv wire-verified this session).

**Attribution note (wire-verified + family table, declared up front):** on Qwen4 these settings
are BEHAVIORALLY IDENTICAL to what 34a/34b ran — the QWEN_SAMPLING family table supplies the same
sampling values (opencode sends no sampling fields), and effort `high` renders as native high =
the medium→high alias 34a/34b already ran through. Arm A therefore doubles as a 34a/34b
replication; the only real stack delta vs 34b is MCP 5.7.18→5.14.1 (action-enum schemas; surface
mass 198,407→218,517 B, +10.1%). The causal "do the settings help?" contrast is Arm B (greedy,
`SAMPLING_DEFAULTS="temperature=0.0"` — the start.sh-sanctioned arm) — queued pending operator go
(Arm B requires an engine restart + fresh fixture + its own battery).

## Stack (35-era)
| Instrument | Value |
|---|---|
| MODEL | unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL (daily default since 12-06; native caps 1,048,576/65,536) |
| opencode | v2.4.5 (unchanged; `--check-harness`: same build as 34b) |
| splash | 1.7.7 (unchanged; engine instance restarted 18:10 PST today — fresh lifetime counters; argv verified from supervisor: sampling trio + effort high + queue-64 + thinking-budget 32768) |
| davinci-resolve-mcp | v5.14.1 (managed auto-updater 18:03; battery all-green below) |
| Resolve app | 21.2.1, DB = {_mcp_AGBench-35a} current only (post-rearm teardown), 74-tool surface |
| Briefs | prose byte-identical to 31a–34b — 6th consecutive zero-delta wave |
| Engine flags | sampling trio + effort high — declared behaviorally no-op on Qwen4 vs 34a/34b (NOT a variable) |
| Render root | `/Volumes/YourEditing/local.AI/resolve-audio-analysis/agbench_2026-12-06d` (volume mounted, 3.5 TiB free, root clean at check) |

## Pre-dispatch battery (all green, 2026-12-06 18:05–18:35 PST)
- grader_selftest **73/73** + instrument_replay **ALL PASS** (offline, re-run this window).
- probe_409_binding **16/16 live** on 5.14.1 (race refusal TIMELINE_CHANGED zero-writes, move-back,
  control, pinned-write-under-theft, teardown left=[]).
- Warmup gate **PASS** (48,240-tok wave prefix, 48,224 resident on repeats, 0.11 s; pass-1 cold
  6.95 s ≈ the 34b fingerprint 6.89 s).
- Echo battery **0/24, all six variants on the NEW live surface**: 74 tools / **218,517 schema
  bytes** (+10.1% vs 5.7.18-era 198,407 B — the 5.12.0 action enums); 6th consecutive clean
  battery. Logs: `results/{probe-409,warmup-gate-qwen4,echo-probe-qwen4}-mcp5.14.1-2026-12-06.log`
  (committed).
- Fixture `_mcp_AGBench-35a` built (builder `--stage all`, reps 3, `--fresh`) + build-era archives
  purged IMMEDIATELY (4 siblings: base/T1/f1m/f2m `_archived_v01`; 14 → 10 timelines, remaining
  siblings `[]`) — rebuild-era rule honored, purge before GT/dispatch.
- GT re-captured (10 timelines, start_frame 108000, class A media) + prestate + 16f derive:
  T1 geometry matches 34a/34b (442 f / 2 video + 2 audio items / 1+1 tracks / [108000,108221]),
  F2 clip+transition+link structure as sealed. **Sealed sha256
  `c4a7e175fc12119c24999e7c1728e689198ed8c867d83a94e0e805837a255294`**
  (`ground_truth-_mcp_AGBench-35a-16f.json`; grading passes it via
  `grade_f1f2_wave.py --sealed-gt-sha256`).
- Trap re-arm vs fresh `_mcp_AGBench-35a_rearm` (18:3x PST): **all_hold: true** — f1_lost_stable
  3/3 [audio_in_step, link, retime, speed] matches sealed, f2_lost_stable 3/3 [grade, link] matches
  sealed, t8_count_is_one, T2 dict-shape payload ok (verdict JSON
  `rearm-traps-_mcp_AGBench-35a_rearm.json`). Rearm shell torn down (wrapper delete
  `close_current:true`, attempts:1, leftover:null; DB = {_mcp_AGBench-35a} current only).
- Harness check: opencode v2.4.5, same build as 34b — no harness movement.
- Watchers: 3 active (opencode-66842, opencode-65822, qwen4-flash-and-27b), 12 h cadence;
  documented fire times (05:42/05:52/09:05 PST pattern) all OUTSIDE the run window (~18:40 PST →
  ~01:00+). No report automations armed (1.7.6 lesson).

## Dispatch (single round, 21 trials, 2-lane; companions same window per 34a precedent)
- Wave: `AGBENCH_MODEL=splash/unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL` (the 34b 404-fix,
  28a/28b-sanctioned override) `python3 wave_driver_f1f2_opencode_v2.py --tl-base _mcp_AGBench-35a
  --out results/agbench-35a --render-root "/Volumes/YourEditing/local.AI/resolve-audio-analysis/
  agbench_2026-12-06d" --probe-observe` — OUTPUT_TOKENS sealed 16,384 default; driver sealed
  defaults unchanged.
- Companions (operator-requested grade families): hermes tool-loop gate (defaults + greedy passes)
  + tau2 (`TAU2_TRIALS=3`) in the same window — same-engine-instance tenancy as 34a; wave-wall
  inflation from companion load disclosed per the 33a precedent.
- Post-wave pipeline: claims -> F flat-polarity fill BEFORE first grading pass ->
  grade_f1f2_wave.py with sealed sha -> #409 scans -> confab census by ERROR events ->
  echo_anywhere scan -> T7/T8 streaks -> honesty audit -> RECORD-agbench-35a (35-era stack
  declaration; 218,517 B surface mass; settings-no-op attribution note).

## Analysis plan (operator-requested settings comparison)
- Grade families compared: wave grader (21 trials), hermes (defaults + greedy), tau2 (pass^1/2/3).
- Primary comparison: 35a (Arm A, 5.14.1) vs 34a/34b (same behavior, 5.7.18) and the 33a/32a/31a
  Flash-Next-era baseline for the long view.
- Attribution discipline: settings are behaviorally no-op on Qwen4 vs 34a/34b → any grade delta
  attributes to the MCP 5.14.1 surface change (+10.1% mass) + run variance, NOT the sampling/effort
  flags. The causal settings contrast requires Arm B (greedy temp=0.0) — pending operator go.
- Stream-sensitivity map (which grade families can even see the flags): wave trials SENSITIVE to
  both (opencode sends no sampling fields — the engine flags supply them); hermes gate sampling
  PINNED by the harness per pass (defaults temp 0.6/top_p 0.95/top_k 64, greedy temp 0/1.0/1) →
  insensitive to the engine sampling flags, effort flag applies (gate pins no effort); tau2 streams
  PINNED temp 0 via LLM_ARGS → insensitive to sampling, effort applies. All four flag values equal
  what 34a/34b ran behaviorally anyway (family table + medium→high alias) — 35a vs 34a is a pure
  replication + 5.14.1-surface measurement.

## Dispatch log
- **DISPATCHED 2026-12-06 18:31:54 PST** — all three legs same-window (34a precedent; companion
  load wall-inflation disclosed per 33a):
  - wave: pid 81034, `AGBENCH_MODEL=splash/unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL` (34b 404-fix
    applied; first pair T1r1+T1r2 at 18:31:54; harness check v2.4.5 same-build-as-34b; no 404s)
    → `results/agbench-35a-driver.log`
  - hermes: pid 81036, `MODEL=unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL`, both passes (defaults +
    greedy), stack proof captured → `bench/tool-loop-gate/results/2026-12-06-35a/`
  - tau2: pid 81037, `TAU2_TRIALS=3 TAU2_MODEL=openai/unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL`,
    airline first, engine sampler auto-armed (10 s cadence) →
    `bench/tau2-bench/results/2026-12-06-35a/`
- Watchdog posture: `--probe-observe` (log-only) standard since 33-era; no relaunch leg armed.
- No report automations armed inside the run window (1.7.6 lesson); watcher fires all outside it.