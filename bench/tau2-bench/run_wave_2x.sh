#!/bin/bash
# shellcheck shell=bash
# tau2-bench v2.x runner — the SECOND declared instrument (tau2 v2.0.0), alongside the FROZEN
# 1.x pair (run_wave.sh + summarize.py default path = tau2 v1.0.1 series anchor).
#
# WHY A SEPARATE SCRIPT: the 1.x wrapper + summarize defaults are part of the frozen measurement
# instrument (series 30c->35b comparability). This script owns the 2.x invocation surface only;
# the 1.x files stay byte-stable. summarize.py gained an ADDITIVE --sim-subdir flag for the 2.0
# language-domain nesting (en-<domain>/ under the save dir) — default behavior unchanged.
#
# Instrument: <bench-root>/tau2/tau2-bench-v2 = sierra-research/tau2-bench @ tag v2.0.0 (989d328),
# uv-managed (moved off ~ onto the bench volume 2026-12-07; auto-detected below)
# venv (python 3.12.16). Upstream's v2.0.0 notes: 2.0 English runs are NOT input-identical to
# 1.0.1 (50 reviewed retail/telecom task replacements, semantic LLM-judged communicate checks,
# NL-assertion judge gpt-5.4-mini, folded lookups) — NEVER compare 1.x scores to 2.x scores.
#
# Local-only design (no cloud keys, proven by smoke 2026-12-07: airline en 1 task 100% complete):
#   - agent + user-simulator: the local Splash engine (openai/<slug> + api_base args)
#   - communicate judge: 2.0's pinned semantic judge is gpt-5.5 (cloud) BUT --communicate-judge
#     overrides it -> redirected to the SAME local engine. DECLARED CONFOUND: the agent model
#     judges its own runs' communicate_info (self-judge). Cloud-judge option (user consent +
#     OPENAI_API_KEY) noted but not the default.
#   - NL-assertion judge: gpt-5.4-mini HARDCODED (no override in 2.0) -> tasks with REAL
#     nl_assertions criteria are EXCLUDED (the 1.x RETAIL_FREE pattern, computed dynamically:
#     retail EN 34/50 free, telecom EN 50/50, airline EN no NL criteria). --benchmark text
#     REQUIRES the semantic scorer (substring is custom-run/--benchmark-none only).
#   - --language en is EXPLICIT: 2.0's text-v1 default spans all six languages (en/es/pt/hi/zh/ko).
#
# Usage:  ./run_wave_2x.sh <wave-dir> [domain ...]        (default: airline retail telecom)
set -uo pipefail

HERE=$(cd "$(dirname "$0")" && pwd)
# bench root: auto-detected (unique /Volumes/*/local.AI/bench match) or BENCH_ROOT explicit;
# fail-closed on ambiguity. 2026-12-07: instrument trees moved off ~ onto the bench volume.
if [ -z "${BENCH_ROOT:-}" ]; then
  _m=$(ls -d /Volumes/*/local.AI/bench 2>/dev/null)
  _n=$(printf '%s\n' "$_m" | grep -c . || true)
  if [ "$_n" = "1" ]; then BENCH_ROOT=$_m
  else echo "FATAL: BENCH_ROOT unset; auto-detect found $_n candidates under /Volumes/*/local.AI/bench" >&2; exit 1; fi
fi
TAU2=${TAU2_DIR:-$BENCH_ROOT/tau2/tau2-bench-v2}
# 2.x series starts on Qwen4 (daily default); override per model arm. NOTE the openai/ prefix.
MODEL=${TAU2_MODEL:-openai/unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL}
LLM_ARGS=${TAU2_LLM_ARGS:-'{"temperature":0,"api_base":"http://127.0.0.1:8000/v1","api_key":"local","max_tokens":4096}'}
# agent-only override so an effort A/B keeps the USER-SIMULATOR stream reproducible (1.x pattern)
AGENT_ARGS=${TAU2_AGENT_LLM_ARGS:-$LLM_ARGS}
# 2.x protocol: companion legs ALWAYS 3 trials (the 1.x TRIALS=2 default trap is baked out)
TRIALS=${TAU2_TRIALS:-3}
CONC=${TAU2_CONCURRENCY:-3}
SEED=${TAU2_SEED:-300}

WAVE=${1:?wave dir required}
shift
DOMS=("$@")
if [ "${#DOMS[@]}" -eq 0 ]; then DOMS=(airline retail telecom); fi

mkdir -p "$WAVE"
WAVE=$(cd "$WAVE" && pwd)   # absolute: the script cd's into $TAU2 below
cd "$TAU2" || exit 1

# Communicate-judge redirect: same engine, same args (declared self-judge confound)
COMM_JUDGE=$(MODEL="$MODEL" LLM_ARGS="$LLM_ARGS" python3 -c '
import json, os
print(json.dumps({"model": os.environ["MODEL"], "model_args": json.loads(os.environ["LLM_ARGS"])}))')

# Retail free-task ids: exclude tasks with REAL nl_assertions criteria (cloud judge unredirectable)
retail_free_ids() {
  python3 -c "
import json
d = json.load(open('$TAU2/data/tau2/multilingual/en/retail_tasks_en.json'))
tasks = d if isinstance(d, list) else (d.get('tasks') or [])
free = [str(t['id']) for t in tasks if not (t.get('evaluation_criteria') or {}).get('nl_assertions')]
print(' '.join(free))"
}

# pin + stack proof: the tag is verified from the clone, the flags from the RUNNING supervisor
{
  echo "pin $(git rev-parse HEAD) $(git log -1 --format=%ci) $(git log -1 --format=%s)"
  git status --porcelain
  pgrep -f -fl 'server.server' | sed "s|$HOME|~|g"
} > "$WAVE/supervisor_pins.txt"
curl -s --max-time 10 http://127.0.0.1:8000/status > "$WAVE/status_before.json"
printf 'wave started %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" | tee "$WAVE/wave.log"

# engine sampler: KV residency depth, scheduler queue, admission counters, spill/demote.
python3 "$HERE/sample_engine.py" "$WAVE/engine_samples.jsonl" "${TAU2_SAMPLE_SECONDS:-21600}" 10 > "$WAVE/sampler.log" 2>&1 &
SAMPLER=$!
sleep 3

# Engine progress signal for the stall watchdog: lifetime scheduler batch counters (1.x pattern —
# tau2's own CPU idles legitimately while the engine generates; flat CPU says nothing).
engine_prog(){
  curl -s --max-time 5 "http://127.0.0.1:${TAU2_ENGINE_PORT:-8000}/status" \
    | python3 -c 'import json,sys
s=json.load(sys.stdin)["scheduler"]
print(s.get("prefill_batches",0)+s.get("decode_batches",0))' 2>/dev/null || echo -1
}

run_domain() {
  local dom=$1; shift
  local save; save="wave-$(basename "$WAVE")-$dom"
  local simdir="$TAU2/data/simulations/$save"
  local resume=()
  # Pre-flight on --save-to (the 2026-11-22 lesson: an unattended chain parked 84 min on tau2's
  # resume prompt with the engine idle — a dead wave looked alive). Clean-start by default.
  if [ -e "$simdir/results.json" ]; then
    if [ "${TAU2_RESUME:-0}" = "1" ]; then
      resume=(--auto-resume)
      echo "  pre-flight: $save exists -> --auto-resume (TAU2_RESUME=1)" | tee -a "$WAVE/wave.log"
    else
      local moved; moved="$simdir.pre-$(date -u +%Y%m%dT%H%M%SZ)"
      mv "$simdir" "$moved"
      echo "  pre-flight: existing $save moved to $(basename "$moved"); clean start (TAU2_RESUME=1 to resume)" | tee -a "$WAVE/wave.log"
    fi
  fi
  echo "===== $dom $(date -u +%H:%M:%SZ) =====" | tee -a "$WAVE/wave.log"
  uv run tau2 run --benchmark text --language en --domain "$dom" \
    --agent-llm "$MODEL" --user-llm "$MODEL" \
    --agent-llm-args "$AGENT_ARGS" --user-llm-args "$LLM_ARGS" \
    --communicate-judge "$COMM_JUDGE" \
    --num-trials "$TRIALS" --max-concurrency "$CONC" --seed "$SEED" \
    --save-to "$save" ${resume[@]+"${resume[@]}"} "$@" \
    < /dev/null > "$WAVE/$dom.log" 2>&1 &
  local pid=$! stall=0 prev prog rc=0 stall_note=""
  prev=$(engine_prog)
  while kill -0 "$pid" 2>/dev/null; do
    sleep 20
    prog=$(engine_prog)
    [ "$prog" = "-1" ] && continue     # /status unreachable: unknown, not a stall - never kill on it
    if [ "$prog" = "$prev" ]; then
      stall=$((stall + 20))
      if [ "$stall" -ge "${TAU2_STALL_SECONDS:-420}" ]; then
        echo "  STALL: zero engine-batch progress for ${stall}s during $dom - killing pid $pid" | tee -a "$WAVE/wave.log"
        pkill -P "$pid" 2>/dev/null; kill "$pid" 2>/dev/null
        stall_note=" (STALL KILL after ${stall}s idle)"
        break
      fi
    else
      stall=0; prev=$prog
    fi
  done
  wait "$pid"; rc=$?
  echo "  exit=$rc $(date -u +%H:%M:%SZ)$stall_note" | tee -a "$WAVE/wave.log"
}

for dom in "${DOMS[@]}"; do
  case "$dom" in
    retail) run_domain retail --task-ids $(retail_free_ids) ;;
    *) run_domain "$dom" ;;
  esac
done

curl -s --max-time 10 http://127.0.0.1:8000/status > "$WAVE/status_after.json"
kill "$SAMPLER" 2>/dev/null
printf 'wave finished %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" | tee -a "$WAVE/wave.log"
echo "next: python3 $HERE/summarize.py --tau2-dir $TAU2 --wave-dir $WAVE --domains '${DOMS[*]}' --sim-subdir en"