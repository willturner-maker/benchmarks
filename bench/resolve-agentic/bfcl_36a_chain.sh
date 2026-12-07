#!/bin/bash
# bfcl_36a_chain.sh — agbench-36a BFCL companion chain (RUNBOOK default timing: launch AFTER the
# wave driver exits; the 34b-ladder pattern). Operator-commanded 2026-12-07 as part of the 36a wave.
#
# Stages (fail-closed):
#  1. wait for the wave driver to exit (max 12 h); record whether hermes/tau2 legs are still
#     running at BFCL start (tenancy disclosure for the RECORD — BFCL overlaps their tail if so)
#  2. engine /status health gate
#  3. BFCL smoke (engine era moved 1.7.7 -> 1.7.8; the Qwen4-era smoke gate re-runs on the exact build)
#  4. BFCL full (17 categories / 4,441 task-runs) — results JSON lands in bench/bfcl/
#
# Log: bench/resolve-agentic/results/bfcl-36a-chain.log
set -uo pipefail

BENCH="$HOME/benchmarks/bench/resolve-agentic"
BFCL_BENCH="$HOME/benchmarks/bench/bfcl"
MODEL_SLUG="unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL"
LOG="$BENCH/results/bfcl-36a-chain.log"

log()  { echo "[$(date '+%F %T %Z')] $*" >> "$LOG"; }
fail() { log "FAIL-CLOSED: $*"; exit 1; }

: > "$LOG"
log "=== bfcl-36a chain start (pid $$) ==="

# ── Stage 1: wave driver exit ─────────────────────────────────────────────────
MAX_WAIT=$((12*3600)); WAITED=0
while pgrep -f "wave_driver_f1f2_opencode_v2.py" >/dev/null; do
  sleep 60; WAITED=$((WAITED+60))
  if [ "$WAITED" -ge "$MAX_WAIT" ]; then
    fail "wave driver still running after ${WAITED}s — BFCL NOT started (operator review)"
  fi
done
log "stage 1: wave driver exited after ${WAITED}s; quiescing 120s"
sleep 120
if grep -q "WAVE DONE" "$BENCH/results/agbench-36a-driver.log" 2>/dev/null; then
  log "stage 1: WAVE DONE verified"
else
  log "stage 1: WARNING — driver log lacks 'WAVE DONE' (wave may have crashed; BFCL is an independent instrument — proceeding, disclose in RECORD)"
fi
# tenancy disclosure: are the companion legs still running?
HERMES_ALIVE=$(pgrep -f "run_gate.sh" | head -1)
TAU2_ALIVE=$(pgrep -f "run_wave_2x.sh" | head -1)
[ -n "$HERMES_ALIVE" ] && log "stage 1: NOTE — hermes gate still running at BFCL start (pid $HERMES_ALIVE) — BFCL overlaps its tail"
[ -n "$TAU2_ALIVE" ]   && log "stage 1: NOTE — tau2 2.x still running at BFCL start (pid $TAU2_ALIVE) — BFCL overlaps its tail"
[ -z "$HERMES_ALIVE$TAU2_ALIVE" ] && log "stage 1: all legs quiescent — clean BFCL window"

# ── Stage 2: engine health gate ───────────────────────────────────────────────
curl -sf --max-time 5 http://127.0.0.1:8000/status >/dev/null || fail "engine not answering /status — BFCL NOT started"
log "stage 2: engine healthy"

# ── Stage 3: smoke gate (1.7.8 engine era) ────────────────────────────────────
cd "$BFCL_BENCH" || fail "cannot cd $BFCL_BENCH"
log "stage 3: BFCL smoke (bfcl-36a-smoke)"
BFCL_SERVED_MODEL="$MODEL_SLUG" BFCL_URL="local: Splash 1.7.8 (GGUF UD-Q4_K_XL)" \
  ./run_bfcl.sh bfcl-36a-smoke --smoke >> "$LOG" 2>&1 || fail "BFCL smoke failed — full NOT started"
log "stage 3: smoke passed"

# ── Stage 4: full run ─────────────────────────────────────────────────────────
log "stage 4: BFCL full (bfcl-36a-2026-12-07; ~2-3.5 h)"
BFCL_SERVED_MODEL="$MODEL_SLUG" BFCL_URL="local: Splash 1.7.8 (GGUF UD-Q4_K_XL)" \
  ./run_bfcl.sh bfcl-36a-2026-12-07 >> "$LOG" 2>&1 || fail "BFCL full run failed (see driver.out in the wave scratch)"
log "=== bfcl-36a chain COMPLETE ==="
exit 0