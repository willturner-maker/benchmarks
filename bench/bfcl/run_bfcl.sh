#!/bin/bash
# shellcheck shell=bash
# BFCL v4 companion-leg runner — committed reconstruction of the 23a/24a volume runner
# (blueprint: RECORD-bfcl-23a-2026-11-23.md "How to relaunch / reproduce" + its gotchas list).
#
# The instrument tree lives on the external volume (clone + venv; gitignored scratch by design):
#   /Volumes/<volume>/local.AI/bench/BFCL/{gorilla,bfcl-venv}
# (named-volume rule: the repo never names the volume — the runner auto-detects the unique
# match under /Volumes/*/local.AI/bench, or set BFCL_BENCH explicitly)
# This repo owns the reproducible side: the wrapper (bfcl_splash.py, same directory),
# this runner, and the published results JSONs (results-<wave>.json next to them).
#
# Usage: ./run_bfcl.sh <wave-label> [--smoke | --smoke-scope | --resume]
#   <wave-label>    scratch dir + results file name, e.g. bfcl-36a-2026-12-08
#   --smoke         the 23a 14-entry gate subset + --partial-eval; NOT published as a wave
#   --smoke-scope   the scope+ gate subset (5 new categories, customer scenario) + --partial-eval
#   --resume        continue an interrupted run: keeps the partial result dir (never archived),
#                   reuses the original window start, generate skips completed entries (harness
#                   built-in), then evaluate + publish as normal. The 2026-12-08 38a lesson: a
#                   dispatch timeout SIGTERMed the runner but its generate child survived as an
#                   orphan and kept producing — --resume is the clean continuation path.
#
# Scope+ (2026-12-08 scope-completion decision): memory (kv/vector/rec_sum) and
# web_search (base/no_snippet) JOIN the scored set. The scorer zero-fills never-run
# categories into the 40%-weighted agentic slot of the Official Overall (its own
# comment: "still considered 0 in the overall score calculation") — the old 17-category
# scope carried that hole (37a: agentic 0.00%). Override the category set with BFCL_CATS
# (e.g. for historical-scope reruns). web_search runs against the Brave shim
# (bfcl_brave_search.py, runtime monkeypatch — clone stays byte-identical); the board's
# web_search rows use SerpAPI/DuckDuckGo, so that leaf is provider-mismatched (disclosed).
#
# Fail-closed gates:
#   - clone must be exactly at the pin with a clean tree (score/result/test_case scratch
#     are gitignored and don't count as dirty)
#   - FULL mode neutralizes a present test_case_ids_to_generate.json (the 23a-era smoke
#     leftover WOULD silently restrict generation to 14 entries)
#   - EVERY non-resume mode archives any prior result/<registry-key> dir for a clean
#     start (the 24a pattern; extended to the smoke modes 2026-12-18 — a stale same-arm
#     dir made generate skip the whole smoke subset and evaluate re-score it: 40a's
#     false-green)
#   - GENERATE_EXIT / EVALUATE_EXIT are recorded in driver.out; nonzero aborts
#
# Model identity is env-driven (Qwen4-era defaults below; override per arm):
#   BFCL_REGISTRY_KEY / BFCL_SERVED_MODEL / BFCL_DISPLAY / BFCL_URL / BFCL_ORG
set -uo pipefail

# Bench tree: auto-detected (unique /Volumes/*/local.AI/bench match) or BFCL_BENCH explicit;
# fail-closed on ambiguity — the named-volume rule keeps the real volume out of the repo.
if [ -z "${BFCL_BENCH:-}" ]; then
  _m=$(ls -d /Volumes/*/local.AI/bench 2>/dev/null)
  _n=$(printf '%s\n' "$_m" | grep -c . || true)
  if [ "$_n" = "1" ]; then
    BFCL_BENCH=$_m
  else
    echo "FATAL: BFCL_BENCH unset; auto-detect found $_n candidates under /Volumes/*/local.AI/bench" >&2
    exit 1
  fi
fi
BENCH=$BFCL_BENCH
CLONE_ROOT=$BENCH/BFCL/gorilla
CLONE=$CLONE_ROOT/berkeley-function-call-leaderboard
VENV_PY=$BENCH/BFCL/bfcl-venv/bin/python
HERE=$(cd "$(dirname "$0")" && pwd)
WRAPPER=$HERE/bfcl_splash.py
PIN=6ea57973c7a6097fd7c5915698c54c17c5b1b6c8
# Scope+ default (2026-12-08): the 17 original categories + memory (3 backends) +
# web_search (2 variants). BFCL_CATS overrides for historical-scope reruns.
CATS=${BFCL_CATS:-simple_python,simple_java,simple_javascript,parallel,multiple,parallel_multiple,irrelevance,live_simple,live_multiple,live_parallel,live_parallel_multiple,live_irrelevance,live_relevance,multi_turn_base,multi_turn_miss_func,multi_turn_miss_param,multi_turn_long_context,memory_kv,memory_vector,memory_rec_sum,web_search_base,web_search_no_snippet}
SMOKE_FILE=$CLONE/test_case_ids_to_generate.json

# web_search in scope -> Brave shim (fail-closed on the key file; see bfcl_brave_search.py)
case ",$CATS," in
  *,web_search_base,*|*,web_search_no_snippet,*)
    if [ "${BFCL_BRAVE_SEARCH:-0}" != "1" ]; then
      export BFCL_BRAVE_SEARCH=1
      echo "web_search in scope: BFCL_BRAVE_SEARCH=1 (Brave shim; board rows use SerpAPI/DDG — disclosed)"
    fi
    ;;
esac
# scope smoke drives categories from the ID file (not CATS) — force the shim on for it
case "${2:-}" in
  --smoke-scope) [ "${BFCL_BRAVE_SEARCH:-0}" != "1" ] && export BFCL_BRAVE_SEARCH=1 ;;
esac
if [ "${BFCL_BRAVE_SEARCH:-0}" = "1" ]; then
  _KEYS=${BFCL_BRAVE_KEYS_FILE:-$HOME/.config/brave-keys.json}
  [ -s "$_KEYS" ] || { echo "FATAL: BFCL_BRAVE_SEARCH=1 but key file missing/empty: $_KEYS" >&2; exit 1; }
fi

export BFCL_REGISTRY_KEY=${BFCL_REGISTRY_KEY:-splash-qwen4-35b-a3b-FC}
export BFCL_SERVED_MODEL=${BFCL_SERVED_MODEL:-unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL}
export BFCL_DISPLAY=${BFCL_DISPLAY:-"Qwen4-35B-A3B UD-Q4_K_XL via Splash (FC)"}
_SPLASH_VER=$(splash --version 2>/dev/null | tail -1 | awk '{print $NF}')
export BFCL_URL=${BFCL_URL:-"local: Splash ${_SPLASH_VER:-unknown} (GGUF ${BFCL_SERVED_MODEL##*:})"}
export BFCL_ORG=${BFCL_ORG:-"unsloth (local serving)"}
export OPENAI_BASE_URL=${OPENAI_BASE_URL:-http://127.0.0.1:8000/v1}
export OPENAI_API_KEY=${OPENAI_API_KEY:-local}

WAVE=${1:?wave label required (e.g. bfcl-36a-2026-12-08)}
SMOKE=0
SMOKE_MODE=""
RESUME=0
case "${2:-}" in
  --smoke)       SMOKE=1; SMOKE_MODE=gate ;;
  --smoke-scope) SMOKE=1; SMOKE_MODE=scope ;;
  --resume)      RESUME=1 ;;
  "") ;;
  *) echo "FATAL: unknown mode '${2}' (use --smoke, --smoke-scope, or --resume)" >&2; exit 1 ;;
esac
[ "$RESUME" = "1" ] && [ "$SMOKE" = "1" ] && { echo "FATAL: --resume cannot combine with smoke modes" >&2; exit 1; }
WAVE_DIR=$BENCH/waves/$WAVE
mkdir -p "$WAVE_DIR"
START_TS=$(date -u +%Y-%m-%dT%H:%M:%SZ)
# resume: keep the ORIGINAL window start (the effort companion's engine-log window
# filter must cover both segments) and append to driver.out instead of clobbering it
if [ "$RESUME" = "1" ] && [ -f "$WAVE_DIR/driver.out" ]; then
  _orig=$(grep -m1 "^wave started" "$WAVE_DIR/driver.out" | awk '{print $3}')
  [ -n "$_orig" ] && START_TS="$_orig"
fi

# ── 1. pin verification (fail-closed) ─────────────────────────────────────────
cd "$CLONE_ROOT" 2>/dev/null || { echo "FATAL: clone missing at $CLONE_ROOT" >&2; exit 1; }
HEAD_SHA=$(git rev-parse HEAD)
if [ "$HEAD_SHA" != "$PIN" ]; then
  echo "FATAL: clone at $HEAD_SHA, pin is $PIN — refusing to run" >&2; exit 1
fi
# test_case_ids_to_generate.json (+ its neutralized backup) is a RUNTIME ARTIFACT by
# design (the smoke subset file lives in the clone) — excluded from the dirt check so a
# previous run's artifact never blocks the next one. Everything else must be clean.
DIRTY=$(git status --porcelain | grep -v "test_case_ids_to_generate.json")
if [ -n "$DIRTY" ]; then
  echo "FATAL: clone tree dirty (beyond the smoke-file artifact):" >&2; echo "$DIRTY" | head -5 >&2; exit 1
fi
echo "pin OK: $HEAD_SHA"

# ── 1b. quarantine foreign result dirs ────────────────────────────────────────
# evaluate builds the leaderboard CSV from EVERY dir under result/ and KeyErrors on
# registry keys missing from MODEL_CONFIG_MAPPING (our wrapper registers only the
# current arm) — measured 2026-12-07: the Nov 27-28 27B/inkling experiment dirs and
# 23a's own dir all crash it. Quarantine (keep, don't delete) anything that isn't
# this run's registry key; idempotent across runs.
QUAR=$BENCH/BFCL/result-quarantine
mkdir -p "$QUAR"
for d in "$CLONE"/result/*/ "$CLONE"/score/*/; do
  [ -d "$d" ] || continue
  name=$(basename "$d")
  if [ "$name" != "$BFCL_REGISTRY_KEY" ]; then
    mv "$d" "$QUAR/$name.$(date -u +%Y%m%dT%H%M%SZ)"
    echo "quarantined foreign dir: $name"
  fi
done

# ── 2. clean start + smoke-file handling ──────────────────────────────────────
if [ "$RESUME" = "1" ]; then
  # resume: the partial result dir IS the work — never archive it, never re-neutralize
  # the smoke file (already moved by the first leg). Generate below re-runs through
  # the harness's built-in skip (existing result ids are loaded and excluded).
  echo "resume mode: keeping partial results; generate will skip completed entries"
else
  # Clean start for EVERY non-resume mode (the 24a pattern): archive any prior
  # same-arm result dir before generate runs. The smoke modes are included as of
  # 2026-12-18 — hoisted out of the full-mode branch: a stale same-arm dir (e.g.
  # from a full run) contains the smoke subset's ids, generate's built-in skip
  # loads them and skips every entry (0 engine calls), and evaluate re-scores the
  # stale dir — the 40a false-green. Reversible: timestamped mv, and the next
  # run's foreign-dir quarantine (§1b) sweeps the .pre- dir to result-quarantine.
  PREV_RESULT=$CLONE/result/$BFCL_REGISTRY_KEY
  if [ -e "$PREV_RESULT" ]; then
    mv "$PREV_RESULT" "$PREV_RESULT.pre-$(date -u +%Y%m%dT%H%M%SZ)"
    echo "prior result dir archived (clean start, the 24a pattern)"
  fi
  if [ "$SMOKE" = "1" ] && [ "$SMOKE_MODE" = "scope" ]; then
    # scope+ gate: one customer-scenario chain per memory backend (all 10 prereqs — the
    # test entry's depends_on covers them — plus the first test entry) + 2 web_search
    # entries per variant. Verifies MiniLM/faiss/rank_bm25/rec_sum backends, the Brave
    # shim, and agentic scoring end-to-end before a full scope run.
    python3 - > "$SMOKE_FILE" <<'PYEOF'
import json
out = {}
for b in ("kv", "vector", "rec_sum"):
    ids = [f"memory_{b}_prereq_{i}-customer-{i}" for i in range(10)]
    ids.append(f"memory_{b}_0-customer-0")
    out[f"memory_{b}"] = ids
for v in ("base", "no_snippet"):
    out[f"web_search_{v}"] = [f"web_search_{v}_{i}" for i in range(2)]
print(json.dumps(out, indent=4))
PYEOF
    echo "scope smoke: $(python3 -c "import json;d=json.load(open('$SMOKE_FILE'));print(sum(len(v) for v in d.values()))") entries across 5 categories written into the clone"
  elif [ "$SMOKE" = "1" ]; then
    cat > "$SMOKE_FILE" <<'EOF'
{
    "simple_python": ["simple_python_0", "simple_python_1", "simple_python_2", "simple_python_3"],
    "irrelevance": ["irrelevance_0", "irrelevance_1"],
    "multi_turn_base": ["multi_turn_base_0", "multi_turn_base_1", "multi_turn_base_2", "multi_turn_base_3"],
    "multi_turn_miss_func": ["multi_turn_miss_func_0", "multi_turn_miss_func_1", "multi_turn_miss_func_2", "multi_turn_miss_func_3"]
}
EOF
    echo "smoke mode: 14-entry gate subset written into the clone"
  else
    if [ -e "$SMOKE_FILE" ]; then
      # move the backup OUT of the clone (an in-place rename leaves an untracked artifact
      # that trips the next run's pin check — the 2026-12-07 lesson); the wave scratch keeps it
      mv "$SMOKE_FILE" "$WAVE_DIR/test_case_ids_to_generate.json.pre-wave-$(date -u +%Y%m%dT%H%M%SZ)"
      echo "full mode: pre-existing smoke file moved to wave scratch (it would restrict generation)"
    fi
  fi
fi

# ── 3. stack proof + engine sampler (23a pattern: 30 s full-status dumps) ─────
{
  echo "pin $HEAD_SHA"
  pgrep -f -fl 'server.server' | sed "s|$HOME|~|g"
} > "$WAVE_DIR/supervisor_pins.txt"
curl -s --max-time 10 http://127.0.0.1:8000/status > "$WAVE_DIR/status_before.json"
if [ "$RESUME" = "1" ]; then
  printf 'wave resumed %s (original start %s)\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$START_TS" >> "$WAVE_DIR/driver.out"
else
  printf 'wave started %s\n' "$START_TS" | tee "$WAVE_DIR/driver.out"
fi

( while true; do
    s=$(curl -s --max-time 10 http://127.0.0.1:8000/status)
    printf '%s %s\n' "$(date -u +%FT%TZ)" "$s" >> "$WAVE_DIR/engine_samples.jsonl"
    sleep 30
  done ) &
SAMPLER=$!
trap 'kill $SAMPLER 2>/dev/null' EXIT

# ── 4. generate ───────────────────────────────────────────────────────────────
cd "$CLONE" || exit 1
# --run-ids makes BFCL load test_case_ids_to_generate.json (the 14-entry gate subset);
# WITHOUT it the --test-category list wins and the "smoke" generates the FULL set
# (measured 2026-12-07: the first smoke attempt ran the full set for an hour before
# the shell timeout — the file alone is inert).
RUN_IDS_FLAG=()
[ "$SMOKE" = "1" ] && RUN_IDS_FLAG=(--run-ids)
"$VENV_PY" "$WRAPPER" generate \
  --model "$BFCL_REGISTRY_KEY" \
  --test-category "$CATS" ${RUN_IDS_FLAG[@]+"${RUN_IDS_FLAG[@]}"} \
  --temperature 0 --num-threads 3 >> "$WAVE_DIR/generate.log" 2>&1
GEN_RC=$?
printf 'GENERATE_EXIT=%s at %s\n' "$GEN_RC" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" >> "$WAVE_DIR/driver.out"
if [ "$GEN_RC" != "0" ]; then
  echo "FATAL: generate failed (rc=$GEN_RC) — see $WAVE_DIR/generate.log" >&2; exit "$GEN_RC"
fi

# ── 5. evaluate ───────────────────────────────────────────────────────────────
EVAL_FLAGS=()
[ "$SMOKE" = "1" ] && EVAL_FLAGS=(--partial-eval)
"$VENV_PY" "$WRAPPER" evaluate \
  --model "$BFCL_REGISTRY_KEY" \
  --test-category "$CATS" ${EVAL_FLAGS[@]+"${EVAL_FLAGS[@]}"} >> "$WAVE_DIR/evaluate.log" 2>&1
EVAL_RC=$?
END_TS=$(date -u +%Y-%m-%dT%H:%M:%SZ)
printf 'EVALUATE_EXIT=%s at %s\nwave finished %s\n' "$EVAL_RC" "$END_TS" "$END_TS" >> "$WAVE_DIR/driver.out"
if [ "$EVAL_RC" != "0" ]; then
  echo "FATAL: evaluate failed (rc=$EVAL_RC) — see $WAVE_DIR/evaluate.log" >&2; exit "$EVAL_RC"
fi

# ── 6. score CSVs -> wave scratch + published-schema results JSON ─────────────
for c in overall non_live live multi_turn agentic; do
  [ -f "$CLONE/score/data_$c.csv" ] && cp "$CLONE/score/data_$c.csv" "$WAVE_DIR/"
done

RESULTS=$HERE/results-$WAVE.json
WAVE="$WAVE" START_TS="$START_TS" END_TS="$END_TS" SMOKE="$SMOKE" PIN="$PIN" \
WAVE_DIR="$WAVE_DIR" RESULTS="$RESULTS" DISPLAY="$BFCL_DISPLAY" SMOKE_MODE="$SMOKE_MODE" \
CATS="$CATS" BFCL_BRAVE_SEARCH="${BFCL_BRAVE_SEARCH:-0}" \
python3 <<'PYEOF'
import csv, json, os

wave_dir = os.environ["WAVE_DIR"]
display = os.environ["DISPLAY"]

def rows(name):
    try:
        with open(f"{wave_dir}/data_{name}.csv") as f:
            return list(csv.DictReader(f))
    except FileNotFoundError:
        return []

def pick(rs):
    """Row for THIS model (the score CSVs can hold other models' rows — result/
    has foreign dirs from past experiments on this host); fall back to row 0."""
    for r in rs:
        if r.get("Model") == display:
            return r
    return rs[0] if rs else None

def pct(s):
    try:
        return round(float(str(s).rstrip("%")), 2)
    except (TypeError, ValueError):
        return None

nl, lv, mt, ov = rows("non_live"), rows("live"), rows("multi_turn"), rows("overall")
ag = rows("agentic")
cats = []
r = pick(nl)
if r:
    cats += [("non_live_ast_overall", pct(r["Non-Live Overall Acc"])),
             ("simple_python", pct(r["Python Simple AST"])),
             ("simple_java", pct(r["Java Simple AST"])),
             ("simple_javascript", pct(r["JavaScript Simple AST"])),
             ("multiple", pct(r["Multiple AST"])),
             ("parallel", pct(r["Parallel AST"])),
             ("parallel_multiple", pct(r["Parallel Multiple AST"])),
             ("irrelevance_nonlive", pct(r["Irrelevance Detection"]))]
r = pick(lv)
if r:
    cats += [("live_overall", pct(r["Live Overall Acc"])),
             ("live_simple", pct(r["Python Simple AST"])),
             ("live_multiple", pct(r["Python Multiple AST"])),
             ("live_parallel", pct(r["Python Parallel AST"])),
             ("live_parallel_multiple", pct(r["Python Parallel Multiple AST"])),
             ("live_irrelevance", pct(r["Irrelevance Detection"])),
             ("live_relevance", pct(r["Relevance Detection"]))]
r = pick(mt)
if r:
    cats += [("multi_turn_overall", pct(r["Multi Turn Overall Acc"])),
             ("multi_turn_base", pct(r["Base"])),
             ("multi_turn_miss_func", pct(r["Miss Func"])),
             ("multi_turn_miss_param", pct(r["Miss Param"])),
             ("multi_turn_long_context", pct(r["Long Context"]))]
r = pick(ag)
if r:
    cats += [("agentic_overall", pct(r["Agentic Overall Acc"])),
             ("web_search_summary", pct(r["Web Search Summary"])),
             ("web_search_base", pct(r["Web Search Base"])),
             ("web_search_no_snippet", pct(r["Web Search No Snippet"])),
             ("memory_summary", pct(r["Memory Summary"])),
             ("memory_kv", pct(r["Memory KV"])),
             ("memory_vector", pct(r["Memory Vector"])),
             ("memory_rec_sum", pct(r["Memory Recursive Summarization"]))]
overall, combined = None, None
r = pick(ov)
if r:
    overall = r.get("Overall Acc")
    combined = pct(r.get("Irrelevance Detection"))
if combined is not None:
    cats.append(("irrelevance_detection_combined", combined))

smoke = os.environ["SMOKE"] == "1"
cats_env = [c for c in os.environ.get("CATS", "").split(",") if c]
brave = os.environ.get("BFCL_BRAVE_SEARCH") == "1"
scope_desc = (f"SMOKE {os.environ.get('SMOKE_MODE', 'gate')} subset (--partial-eval)" if smoke
              else f"full official BFCL v4 scoring set, {len(cats_env)} categories: {','.join(cats_env)}")
if not any(c.startswith(("web_search", "memory")) for c in cats_env) and not smoke:
    scope_desc += ("; NOTE: pre-scope+ 17-category set — the scorer zero-fills the never-run "
                   "agentic group (40% of Official Overall weight; 37a-era deviation)")
out = {
    "wave": os.environ["WAVE"],
    "suite": "BFCL v4 (Berkeley Function Calling Leaderboard)",
    "instrument": (f"ShishirPatil/gorilla @ {os.environ['PIN']} (2026-03-23; commit is the "
                   "pin), unmodified on disk" +
                   ("; web_search provider swapped at RUNTIME by bench/bfcl/bfcl_brave_search.py "
                    "(Brave Search API; board rows use SerpAPI/DuckDuckGo — disclosed provider-mismatch "
                    "deviation; key read at runtime, never stored)" if brave else "") +
                   ". Model registered at RUNTIME by bench/bfcl/bfcl_splash.py "
                   "(MODEL_CONFIG_MAPPING injection -> OpenAICompletionsHandler, is_fc_model=True, "
                   "underscore_to_dot=True); leg driven by bench/bfcl/run_bfcl.sh"),
    "epoch": os.environ["END_TS"],
    "window_utc": f"{os.environ['START_TS']} -> {os.environ['END_TS']}",
    "scope": scope_desc,
    "outcome_overall": (f"{overall} overall (their weighted composite)" if overall else None),
    "categories": cats,
}
with open(os.environ["RESULTS"], "w") as f:
    json.dump(out, f, indent=1)
print("wrote", os.environ["RESULTS"], "| overall:", overall, "| categories:", len(cats))
PYEOF

# ── 6b. Effort companion (scorer cost/latency + engine-log token profile) — non-fatal ──
WAVE="$WAVE" WAVE_DIR="$WAVE_DIR" RESULTS="$RESULTS" \
  python3 "$HERE/bfcl_effort.py" >> "$WAVE_DIR/effort.log" 2>&1 \
  || echo "WARNING: effort companion failed (non-fatal)" >> "$WAVE_DIR/driver.out"

printf 'RESULTS_PUBLISHED=%s\n' "$RESULTS" >> "$WAVE_DIR/driver.out"
echo "done: $RESULTS"