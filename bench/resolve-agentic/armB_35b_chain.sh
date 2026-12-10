#!/bin/bash
# armB_35b_chain.sh — agbench-35b (Arm B, GREEDY sampling) — detached chain gated on 35a leg exit.
#
# Operator command 2026-12-06 ~18:45 PST: "yes, set Arm B (greedy, temperature=0.0) for
# comparison. At the completion, return to current settings."
#
# Design:
#  - Stage 1 waits for the three 35a legs (wave + hermes + tau2) to exit BEFORE touching the
#    engine (in-window restart would kill live trials; 1.7.6 in-window-automation lesson).
#  - Every stage is fail-closed; Arm B is dispatched only after the full battery is green.
#  - The EXIT trap restores the engine to the OFFICIAL settings (start.sh defaults) whenever the
#    greedy restart happened — a mid-chain failure can never leave the daily-default engine greedy.
#  - Greedy arm definition (start.sh): SAMPLING_DEFAULTS="temperature=0.0" — single variable vs
#    Arm A (effort stays high; top_p/top_k are moot under temp 0).
#
# Log: bench/resolve-agentic/results/armB-35b-chain.log
# LOCAL ONLY — contains the named volume. Scrub before committing.
set -uo pipefail

BENCH="$HOME/benchmarks/bench/resolve-agentic"
GATE_BENCH="$HOME/benchmarks/bench/tool-loop-gate"
TAU2_BENCH="$HOME/benchmarks/bench/tau2-bench"
CLI="$HOME/Library/Application Support/davinci-resolve-mcp/bin/davinci-resolve-cli.mjs"
START_SH="$HOME/resolve-ai-workflow/start.sh"
MODEL_SLUG="unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL"
LOG="$BENCH/results/armB-35b-chain.log"
GREEDY_ARMED=0
RESTORED=0

log()  { echo "[$(date '+%F %T %Z')] $*" >> "$LOG"; }
fail() { log "FAIL-CLOSED: $*"; exit 1; }

restore_official() {
  { [ "$GREEDY_ARMED" = "1" ] && [ "$RESTORED" = "0" ]; } || return 0
  RESTORED=1
  log "RESTORE: engine restart with OFFICIAL defaults (start.sh --headless, no overrides)"
  "$START_SH" --headless >> "$LOG" 2>&1 || log "RESTORE: start.sh returned nonzero — inspect engine manually"
  local i sup g
  for i in 1 2 3 4 5 6 7 8 9 10; do
    curl -sf --max-time 5 http://127.0.0.1:8000/status >/dev/null 2>&1 && break
    sleep 30
  done
  if curl -sf --max-time 5 http://127.0.0.1:8000/status >/dev/null 2>&1; then
    log "RESTORE: engine answering /status"
  else
    log "RESTORE: WARNING — engine not answering /status after 5 min"
  fi
  sup=$(pgrep -f -- "-m server[.]server" | head -1)
  if [ -n "$sup" ]; then
    if ps -o command= -p "$sup" | grep -q -- "--sampling-default=temperature=1.0" \
      && ps -o command= -p "$sup" | grep -q -- "--sampling-default=top_p=0.95" \
      && ps -o command= -p "$sup" | grep -q -- "--sampling-default=top_k=20" \
      && ps -o command= -p "$sup" | grep -q -- "--default-reasoning-effort=high"; then
      log "RESTORE: supervisor argv verified — official sampling trio + effort high"
    else
      log "RESTORE: WARNING — argv verification FAILED, inspect supervisor manually"
    fi
  fi
  g=$(cd "$BENCH" && python3 wave_warmup_gate.py --model "$MODEL_SLUG" 2>&1 | tail -1)
  log "RESTORE: post-restore gate: $g"
  log "RESTORE: complete"
}
trap restore_official EXIT

: > "$LOG"
log "=== armB-35b chain start (pid $$) ==="

# ── Stage 1: wait for the 35a legs ───────────────────────────────────────────
log "stage 1: waiting for 35a legs (wave + hermes + tau2) to exit"
MAX_WAIT=$((8*3600)); WAITED=0
while :; do
  P1=$(pgrep -f "wave_driver_f1f2_opencode_v2.py" | head -1)
  P2=$(pgrep -f "run_gate.sh" | head -1)
  P3=$(pgrep -f "run_wave.sh" | head -1)
  [ -z "$P1$P2$P3" ] && break
  sleep 60; WAITED=$((WAITED+60))
  if [ "$WAITED" -ge "$MAX_WAIT" ]; then
    fail "35a legs still running after ${WAITED}s (wave=$P1 hermes=$P2 tau2=$P3) — Arm B NOT started, engine untouched"
  fi
done
log "stage 1: all three 35a legs exited after ${WAITED}s; quiescing 120s"
sleep 120
if pgrep -f "sample_engine.py" >/dev/null; then
  fail "tau2 sampler still alive after legs exited — aborting"
fi
grep -q "WAVE DONE" "$BENCH/results/agbench-35a-driver.log" 2>/dev/null \
  || fail "35a driver log lacks 'WAVE DONE' — wave may have crashed; Arm B NOT started (operator review)"
log "stage 1: 35a completion verified (WAVE DONE, no stray sampler)"

# ── Stage 2: engine restart on greedy sampling ───────────────────────────────
log "stage 2: engine restart with SAMPLING_DEFAULTS=temperature=0.0"
GREEDY_ARMED=1   # set BEFORE the restart: a failed restart must still trigger the restore trap
SAMPLING_DEFAULTS="temperature=0.0" "$START_SH" --headless >> "$LOG" 2>&1 \
  || fail "greedy engine restart failed (start.sh nonzero)"
for i in $(seq 1 10); do
  curl -sf --max-time 5 http://127.0.0.1:8000/status >/dev/null 2>&1 && break
  sleep 30
done
curl -sf --max-time 5 http://127.0.0.1:8000/status >/dev/null 2>&1 || fail "engine not ready after greedy restart"
SUP=$(pgrep -f -- "-m server[.]server" | head -1)
[ -n "$SUP" ] || fail "no splash supervisor found after restart"
ps -o command= -p "$SUP" | grep -q -- "--sampling-default=temperature=0.0" || fail "greedy argv not in supervisor"
ps -o command= -p "$SUP" | grep -q -- "--default-reasoning-effort=high"   || fail "effort flag missing from supervisor"
log "stage 2: engine up on greedy sampling (supervisor pid $SUP, argv verified; effort high unchanged — single-variable arm)"

# ── Stage 3: fixture + purge + GT ────────────────────────────────────────────
cd "$BENCH" || fail "cannot cd $BENCH"
log "stage 3: fixture _mcp_AGBench-35b build + purge + GT"
python3 build_fixture_effort_ab.py --project _mcp_AGBench-35b --stage all --reps 3 --fresh >> "$LOG" 2>&1 \
  || fail "fixture build failed"
python3 purge_fixture_archives.py _mcp_AGBench-35b --dry >> "$LOG" 2>&1
python3 purge_fixture_archives.py _mcp_AGBench-35b >> "$LOG" 2>&1 || fail "archive purge failed"
python3 build_gt16f.py _mcp_AGBench-35b >> "$LOG" 2>&1 || fail "gt16f build failed"
python3 derive_grader_gt_16f.py _mcp_AGBench-35b --wave 35b >> "$LOG" 2>&1 || fail "16f derive failed"
SHA=$(shasum -a 256 "$BENCH/ground_truth-_mcp_AGBench-35b-16f.json" | cut -d' ' -f1)
echo "$SHA" > "$BENCH/results/agbench-35b-gt-seal.txt"
log "stage 3: GT sealed sha256 $SHA"

# ── Stage 4: trap re-arm ─────────────────────────────────────────────────────
log "stage 4: trap re-arm vs _mcp_AGBench-35b_rearm"
python3 rearm_trap_533.py --project _mcp_AGBench-35b_rearm >> "$LOG" 2>&1
REARM_RC=$?
grep -q '"all_hold": *true' "$BENCH/rearm-traps-_mcp_AGBench-35b_rearm.json" 2>/dev/null \
  || fail "re-arm not all_hold (rc=$REARM_RC) — Arm B NOT dispatched"
log "stage 4: all_hold true"
if node "$CLI" project_manager delete --params '{"name":"_mcp_AGBench-35b_rearm","close_current":true}' --yes >> "$LOG" 2>&1; then
  log "stage 4: rearm shell torn down via davinci-resolve-cli"
else
  log "stage 4: WARNING — CLI teardown failed; delete _mcp_AGBench-35b_rearm manually (wrapper close_current:true)"
fi

# ── Stage 5: pre-dispatch battery ────────────────────────────────────────────
log "stage 5: pre-dispatch battery (offline instruments + gate + echo, on the greedy engine)"
python3 grader_selftest.py >> "$LOG" 2>&1 || fail "grader_selftest failed"
python3 instrument_replay_test.py >> "$LOG" 2>&1 || fail "instrument_replay failed"
GATE_OUT=$(python3 wave_warmup_gate.py --model "$MODEL_SLUG" 2>&1); GATE_RC=$?
echo "$GATE_OUT" >> "$LOG"
if [ "$GATE_RC" != "0" ] || ! echo "$GATE_OUT" | grep -q "GATE PASS"; then
  fail "warmup gate failed — Arm B NOT dispatched"
fi
ECHO_OUT=$(python3 probe_echo_toolcall.py --n 4 --model "$MODEL_SLUG" 2>&1)
echo "$ECHO_OUT" >> "$LOG"
echo "$ECHO_OUT" | grep -q "TOTAL echo 0/24" || fail "echo battery nonzero — Arm B NOT dispatched (investigate)"
log "stage 5: battery green"

# ── Stage 6: dispatch Arm B legs (same window) ───────────────────────────────
log "stage 6: dispatching Arm B legs (same window, 34a precedent)"
RENDER_ROOT="/Volumes/YourVolume/local.AI/resolve-audio-analysis/agbench_$(date +%Y-%m-%d)e"
[ ! -e "$RENDER_ROOT" ] || fail "render root $RENDER_ROOT already exists"
BENCH_DATE_DIR="results/$(date +%Y-%m-%d)-35b"
( cd "$BENCH"
  AGBENCH_MODEL="splash/$MODEL_SLUG" nohup python3 wave_driver_f1f2_opencode_v2.py \
    --tl-base _mcp_AGBench-35b --out results/agbench-35b --render-root "$RENDER_ROOT" \
    --probe-observe > results/agbench-35b-driver.log 2>&1 &
  echo "stage 6: wave pid $! render-root $RENDER_ROOT" >> "$LOG" )
( cd "$GATE_BENCH"
  MODEL="$MODEL_SLUG" nohup ./run_gate.sh "$BENCH_DATE_DIR" > "results/gate-35b-dispatch.log" 2>&1 &
  echo "stage 6: hermes pid $! dir $BENCH_DATE_DIR" >> "$LOG" )
( cd "$TAU2_BENCH"
  TAU2_TRIALS=3 TAU2_MODEL="openai/$MODEL_SLUG" nohup ./run_wave.sh "$BENCH_DATE_DIR" \
    > "results/tau2-35b-dispatch.log" 2>&1 &
  echo "stage 6: tau2 pid $! dir $BENCH_DATE_DIR" >> "$LOG" )
log "stage 6: dispatch issued"

# ── Stage 7: wait for Arm B, then restore ────────────────────────────────────
log "stage 7: waiting for Arm B legs"
MAX_WAIT=$((12*3600)); WAITED=0
while :; do
  P1=$(pgrep -f "wave_driver_f1f2_opencode_v2.py" | head -1)
  P2=$(pgrep -f "run_gate.sh" | head -1)
  P3=$(pgrep -f "run_wave.sh" | head -1)
  [ -z "$P1$P2$P3" ] && break
  sleep 60; WAITED=$((WAITED+60))
  if [ "$WAITED" -ge "$MAX_WAIT" ]; then
    log "WARNING: Arm B legs still running after ${WAITED}s — terminating strays, restoring anyway"
    [ -n "$P1" ] && kill "$P1" 2>/dev/null
    [ -n "$P2" ] && kill "$P2" 2>/dev/null
    [ -n "$P3" ] && kill "$P3" 2>/dev/null
    sleep 60
    break
  fi
done
sleep 120
if grep -q "WAVE DONE" "$BENCH/results/agbench-35b-driver.log" 2>/dev/null; then
  log "stage 7: Arm B WAVE DONE verified"
else
  log "stage 7: WARNING — Arm B driver log lacks WAVE DONE (investigate)"
fi
log "=== armB-35b chain COMPLETE — engine restore runs via EXIT trap ==="
exit 0