# BUMP-PREP — splash 1.7.7 (+ davinci-resolve-mcp 5.7.18) — 2026-12-06

## Splash 1.7.7 (released 12-05 18:28Z, commit `26e237f`; brew formula stable = 1.7.7, installed 1.7.6)

Release-notes read (GitHub releases). Contents relevant to our pin line:

1. **#988 reply-state cache for follow-up turns — Qwen4 AND Flash-Next** (headline for us):
   end-of-reply state is cached so the next tool turn reuses the reply. Qwen4 UD-Q4_K_M on 48GB
   M5 Pro: full prefix reused 24/24 follow-ups, median follow-up TTFT 129->54 ms, total prefill
   5,306->1,015 tok. Directly targets our multi-turn agent workload — expect warm-gate repeat
   TTFT + wave-wall gains. Verify on the warm gate (passes 2+) and ladder, do not assume.
2. **#962 decode dispatch reduction** — up to 2.8% less GPU time per 16-row decode step (Qwen4
   measured; Flash-Next in scope). Assume small-to-nil on our IQ3_S decode plateau; measure.
3. Qwen4 ecosystem: community GGUFs (mradermacher/DevQuasar, dot-named quants), Looped Qwen4
   24MB loop adapter (`--loop-adapter`), RadixArk NVFP4 layout checks. No watcher-target change
   (watch target stays Qwen4 Flash/27B OPEN weights — still zero).
4. Reliability/serving: failed HF Xet downloads retry over HTTPS; **bundled Python runtime
   installs atomically, isolated from user Python packages**; **model snapshots stay pinned while
   a server uses them** (bump-safety: the "brew deletes Cellar under the live engine" class is
   addressed at packaging level — still kill wrapper+child after upgrade per 1.7.5 lesson);
   retried requests handle cancellation + context limits; **engine recovers from SSD cache read
   failures**; vision Metal-pipeline warmup; cached prompts respect `cache_salt`; image budget
   released at finish; Qwen4 per-request reasoning-effort override; structured-output validation
   bounded + decimal-constraint fix.

**Pinned argv: unchanged** (no flag removals/renames anywhere in the notes; current argv
verified live: `--max-memory=60129542144 --weights=auto --max-cache-disk=274877906944
--persistent-cache --default-reasoning-effort=medium --thinking-token-budget=32768
--shutdown-timeout=15.0 --queue-size=64`). No cask installed (CLI formula only).

Bump procedure (1.7.6-era recipe, unchanged):
`brew upgrade splash` -> kill `-m server[.]server` wrapper (PID 49132) + `serve-native` (49137)
-> `start.sh --headless` (SERVE_ARGS pick up the new binary; conversation survives a clean-turn-
boundary switch per 1.7.6) -> /status checks (262,144 context, memory_plan valid, argv intact).

Post-bump battery (same window, no report timers):
- warmup gate — MEASURE cached_tokens per pass (1.7.6 refilled the namespace once; 1.7.7 notes
  mention no refill — do not assume either way; #988 should show as better pass-2+ TTFT).
- echo battery `probe_echo_toolcall.py --n 4` on the live 74-tool surface — expect 0/24 (#908
  stays dead; echo census era continues).
- fingerprint + golden probes transition check (1.7.6 -> 1.7.7 diff artifacts in
  bench/splash-concurrency/results/splash-1.7.7-transition/).
- ladder re-baseline via run_clean_detached.sh — **bump SEED_NAMESPACE to a new KV era**
  (1_200_000 -> 1_500_000) per the same-day cache_served rule; watch KV trip point (1.7.6 profile:
  zero-refused to 15.62x, mild trip 15.29x) — #988 changes cache bookkeeping, re-derive profile.
- post-bump /status JSON + bump log committed (scrubbed of home paths).
- Wave-posture note: 1.7.7 mid-era bump = stack move to declare in the next RECORD (34-era);
  33a row stays sealed on 1.7.6.

## davinci-resolve-mcp 5.7.16 -> 5.7.17/5.7.18 (tags fetched, NOT checked out)

- 5.7.17: plugin icon + listing contact (marketplace only).
- 5.7.18: npx plugin servers pinned to their release (#412) — `src/` delta is **VERSION-string
  lines only** (server.py + granular/common.py); upstream: "No Resolve behavior changed (plugin
  packaging only); live test not required". New test `test_release_surface_drift`.
- Root package.json delta = version-only; resolve-advanced UNCHANGED -> no npm step.
- Bump is safe + keeps pin current. Procedure: `git checkout -f v5.7.18` in the managed clone
  (managed-install marker `.davinci-resolve-mcp-managed.json` hand-bump 5.7.16 -> 5.7.18 to
  keep the auto-updater from re-clobbering), kill stdio MCP servers so OpenCode respawns, then
  bump-era verification: grader_selftest 73/73 + instrument_replay ALL PASS +
  probe_409_binding 16/16 live + pool census 37+18+19=74 tools.

## Freshness sweep (all other instruments CURRENT — no action)

| Instrument | Installed | Newest |
|---|---|---|
| opencode | v2.4.5 (~/.opencode/bin) | 2.4.5 (brew formula stable agrees) |
| prismor | 1.82.1 | 1.82.1 (PyPI) |
| mcp-for-blender | 2.5.0 | 2.5.0 (PyPI) |
| opencv(+contrib) | 5.1.0.95 | 5.1.0.95 (PyPI — no new tag/wheel since 11-17) |
| mediapipe | 1.3.0 | 1.3.0 (PyPI) |
| shellcheck | 0.12.0 | 0.12.0 (brew) |
| opencode-v2-lsp-support | e055c985 | e055c985 (remote HEAD identical) |
| Resolve app | 21.2.1 | 21.2.1 (installed 12-02; no newer noted) |

## Window status at prep time

No bench legs running; Resolve DB empty; engine idle-serving this session. Safe bump window.
