#!/usr/bin/env python3
"""build_results_dashboard.py — generate the self-contained interactive results dashboard.

Replicates the archived scorecards' chart style (inline SVG, mousemove tooltips, era/button
selectors, CSS-variable theming, zero external assets) and visualizes every results suite:
  1. Engine width ladder (tok/s vs concurrency width, era selector) — the flagship hover chart
  2. KV budget-multiplier trip view (documented trip points annotated)
  3. Agentic wave walls by task family (current model series)
  4. Wave grader pass history (current model series)
  5. BFCL categories (latest two runs compared; all runs' overall as reference)
  6. tau2 2.x baseline by domain + frozen 1.x pooled history (separate panels — never merged)
  7. hermes tool-loop-gate pass history + fail-task tooltips

DYNAMIC by default: waves, ladders, BFCL runs and hermes gates are auto-globbed from the live
(untracked) results trees, so a new wave/run shows up on the next regenerate with no code edit.
A few things the data cannot tell us live are CURATED in the CONFIG block below (they change only
when a new model series starts or a new tau2/trip measurement lands):
  - SERIES_START_NUM: waves with this number-or-higher are the "current model series" (walls +
    grader charts). Bump it when the daily-default model changes to a new series.
  - TAU2: published score constants (the 2.x summarize path needs the v2 tree + sim dirs).
  - KV_TRIPS: documented KV-budget trip annotations.
  - BFCL_ERA: era labels for known BFCL runs (unknown runs default to their wave id).

Data is EMBEDDED inline, so the emitted dashboard.html is self-contained and committed like the
old reports. Re-run after new waves land:
    python3 tools/build_results_dashboard.py            # writes dashboard.html
    python3 tools/build_results_dashboard.py --dump     # print the extracted data, no write
"""
import argparse, json, pathlib, re, statistics, sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
RA = ROOT / "bench" / "resolve-agentic"
SC = ROOT / "bench" / "splash-concurrency" / "results"
BF = ROOT / "bench" / "bfcl"
TG = ROOT / "bench" / "tool-loop-gate" / "results"

# ───────────────────────── CURATED CONFIG ─────────────────────────
# Bump when the daily-default model moves to a new series (walls/grader scope to >= this wave number).
SERIES_START_NUM = 34
# Era labels for known BFCL runs (for the reference strip); unknown runs fall back to their id.
BFCL_ERA = {"23a": "Flash-Next", "24a": "Flash-Next", "25a": "Qwen4", "36a": "Qwen4", "37a": "Qwen4", "38a": "Qwen4 scope+", "39a": "Qwen4 scope+"}
# Board-rank note for the BFCL section desc (curated — update when a new scope+ run lands or the
# board snapshot is refreshed). Rendered into the desc via __BFCL_RANK__.
BFCL_BOARD_RANK = ('<b>38a (first scope+ run, 22 categories): 73.49% = board rank 2/109</b> on the '
                   '2026-11-24 snapshot — behind Claude-Opus-4-5 (FC) 77.47, ahead of Sonnet-4.5 '
                   '(FC) 73.24; band <b>2–8</b> under the disclosed WS provider mismatch (Brave vs '
                   'the board\'s SerpAPI/DDG, 20% of the Overall weight); the memory half (79.35) is '
                   'provider-free and beats every top-10 row\'s memory score. <b>39a scope+ repeat '
                   '(MCP 5.14.34 + splash 1.8.0): 72.56%</b> — −0.93 pt, inside the composite noise '
                   'band (TIE); same-snapshot rank unchanged. Details: '
                   'docs/bfcl-benchmark-results.md §bfcl-38a / §bfcl-39a.')
# Published tau2 constants (RECORD-agbench-36a + suite doc). Update on a new tau2 run.
TAU2 = {
    "2x_baseline": {"label": "2.x baseline (36a)", "domains": {
        "airline": {"pass1": 0.8133, "pass2": 0.7467, "pass3": 0.7000, "tasks": 50, "sims": 150},
        "retail": {"pass1": 0.7745, "pass2": 0.6471, "pass3": 0.5588, "tasks": 34, "sims": 102},
        "telecom": {"pass1": 0.9133, "pass2": 0.8533, "pass3": 0.8000, "tasks": 50, "sims": 150}},
        "pooled": {"pass1": 0.8408, "pass2": 0.7612, "pass3": 0.7015}},
    "2x_37a": {"label": "2.x repeat (37a)", "domains": {
        "airline": {"pass1": 0.7667, "pass2": 0.6933, "pass3": 0.6600, "tasks": 50, "sims": 150},
        "retail": {"pass1": 0.7451, "pass2": 0.6176, "pass3": 0.5588, "tasks": 34, "sims": 102},
        "telecom": {"pass1": 0.9400, "pass2": 0.9067, "pass3": 0.8800, "tasks": 50, "sims": 150}},
        "pooled": {"pass1": 0.8259, "pass2": 0.7537, "pass3": 0.7164}},
    "2x_38a": {"label": "2.x repeat 2 (38a)", "domains": {
        "airline": {"pass1": 0.8000, "pass2": 0.7200, "pass3": 0.6800, "tasks": 50, "sims": 150},
        "retail": {"pass1": 0.7941, "pass2": 0.6569, "pass3": 0.5882, "tasks": 34, "sims": 102},
        "telecom": {"pass1": 0.8933, "pass2": 0.8000, "pass3": 0.7200, "tasks": 50, "sims": 150}},
        "pooled": {"pass1": 0.8333, "pass2": 0.7338, "pass3": 0.6716}},
    "2x_39a": {"label": "2.x repeat 3 (39a)", "domains": {
        "airline": {"pass1": 0.8067, "pass2": 0.7000, "pass3": 0.6200, "tasks": 50, "sims": 150},
        "retail": {"pass1": 0.7843, "pass2": 0.6961, "pass3": 0.6471, "tasks": 34, "sims": 102},
        "telecom": {"pass1": 0.9200, "pass2": 0.8667, "pass3": 0.8400, "tasks": 50, "sims": 150}},
        "pooled": {"pass1": 0.8433, "pass2": 0.7612, "pass3": 0.7090}},
    "2x_41a": {"label": "2.x repeat 5 (41a)", "domains": {
        "airline": {"pass1": 0.7533, "pass2": 0.6867, "pass3": 0.6600, "tasks": 50, "sims": 150},
        "retail": {"pass1": 0.8529, "pass2": 0.7647, "pass3": 0.7059, "tasks": 34, "sims": 102},
        "telecom": {"pass1": 0.8933, "pass2": 0.7933, "pass3": 0.7000, "tasks": 50, "sims": 150}},
        "pooled": {"pass1": 0.8308, "pass2": 0.7463, "pass3": 0.6866}},
    "2x_42a": {"label": "2.x repeat 6 (42a)", "domains": {
        "airline": {"pass1": 0.7867, "pass2": 0.7133, "pass3": 0.6800, "tasks": 50, "sims": 150},
        "retail": {"pass1": 0.7451, "pass2": 0.6275, "pass3": 0.5588, "tasks": 34, "sims": 102},
        "telecom": {"pass1": 0.8800, "pass2": 0.7733, "pass3": 0.6800, "tasks": 50, "sims": 150}},
        "pooled": {"pass1": 0.8110, "pass2": 0.7139, "pass3": 0.6492}},
    "2x_43a": {"label": "2.x repeat 7 (43a)", "domains": {
        "airline": {"pass1": 0.7200, "pass2": 0.6067, "pass3": 0.5600, "tasks": 50, "sims": 150},
        "retail": {"pass1": 0.8137, "pass2": 0.6961, "pass3": 0.6176, "tasks": 34, "sims": 102},
        "telecom": {"pass1": 0.8667, "pass2": 0.7533, "pass3": 0.6600, "tasks": 50, "sims": 150}},
        "pooled": {"pass1": 0.7985, "pass2": 0.6841, "pass3": 0.6119}},
    "2x_45a": {"label": "2.x repeat 9 (45a)", "domains": {
        "airline": {"pass1": 0.7333, "pass2": 0.6333, "pass3": 0.5800, "tasks": 50, "sims": 150},
        "retail": {"pass1": 0.8235, "pass2": 0.7647, "pass3": 0.7353, "tasks": 34, "sims": 102},
        "telecom": {"pass1": 0.9000, "pass2": 0.8200, "pass3": 0.7600, "tasks": 50, "sims": 150}},
        "pooled": {"pass1": 0.8184, "pass2": 0.7363, "pass3": 0.6866}},
    "1x_frozen_pooled": [
        {"wave": "30c", "pass1": 0.8501}, {"wave": "33a", "pass1": 0.8516},
        {"wave": "34a", "pass1": 0.8571}, {"wave": "35a", "pass1": 0.8726}, {"wave": "35b", "pass1": 0.8670}],
}
# Waves that legitimately have NO tau² 2.x entry (leg skipped / era-gated) — --check ignores
# them. Empty by default; add a wave label here (e.g. "42a") only with the skip reason in the
# wave's RECORD, so the exception stays auditable.
# 44a: pure-wave dispatch (2026-12-14) — the tau²/hermes companion legs did not run; reason in
# RECORD-agbench-44a-2026-12-14.md (companions section).
# 44b: pure-wave dispatch (2026-12-15) — same; reason in RECORD-agbench-44b-2026-12-15.md.
# 46a: pure-wave dispatch (2026-12-19) — user-approved recommendation (co-tenancy contaminates
# walls per 45a +82.9%; walls stay comparable to the pure band); reason in
# RECORD-agbench-46a-2026-12-19.md.
# 47a: pure-wave dispatch (2026-12-19, staged plan step 1 — clean 1.9.0 walls re-base;
# companions tau²/hermes + BFCL deferred pending 47a results review); reason in
# RECORD-agbench-47a-2026-12-19.md.
# 48a: A/B cross-model wave (Muse Glimmer 1.5 30B INT4-Q4_K vs the 47a Qwen4 baseline) —
# wave-only by design; companions deferred pending the user's A/B decision; reason in
# RECORD-agbench-48a-2026-12-19.md.
# 48b: confirmation wave on the Muse default config (top_k=64 fix) + hermes after the wave;
# tau² skipped by design (unconfounded already — temp-0 per-request sampling; reason in
# RECORD-agbench-48b-2026-12-20.md).
TAU2_SKIP_WAVES: set = {"44a", "44b", "46a", "47a", "48a", "48b"}
# Documented KV-budget trip points (interpretive annotations, not per-width raw data).
KV_TRIPS = [
    {"era": "1.7.5 Flash-Next", "trip_x": 14.2, "trip_width": 40, "note": "demote+50,224 / refused+1,729"},
    {"era": "1.7.6 Flash-Next", "trip_x": 15.62, "trip_width": 44, "note": "clean to 15.62x (coldkv trip 15.29x)"},
    {"era": "1.7.7 Flash-Next", "trip_x": 13.77, "trip_width": 36, "note": "#988 reply-state headroom; fail-closed"},
    {"era": "1.7.7 Qwen4 (34b)", "trip_x": 1.25, "trip_width": 60, "note": "NO TRIP to w60 = 1.25x budget (ceiling censored at queue-64)"},
]
# Model-axis headline stats (documented constants from the qwen4-vs-flash-next doc / RECORDs;
# the throughput pair itself is extracted live from the two same-day 1.7.7 ladders).
MODEL_AXIS_STATS = {"kv_arena_x": 18.4, "kv_arena_fn": 155648, "kv_arena_q4": 2859008,
                    "prefill_x": 2.16, "plateau_delta": "+77–83%", "w1_delta": "+54.7%"}
# ──────────────────────────────────────────────────────────────────


def _median(xs):
    xs = [x for x in xs if isinstance(x, (int, float))]
    return round(statistics.median(xs), 2) if xs else None


def _wave_num(name):
    m = re.match(r"(\d+)", name)
    return int(m.group(1)) if m else None


def _agbench_dirs():
    out = []
    for d in (RA / "results").glob("agbench-*"):
        if not d.is_dir():
            continue
        label = d.name[len("agbench-"):]
        out.append((label, d))
    out.sort(key=lambda t: (_wave_num(t[0]) or 0, t[0]))
    return out


def ladder_series():
    """Width-ladder aggregate tok/s medians per engine era. Auto-globs every *-ladder* dir whose
    name carries a splash version (1.x.y) and has ladder_kv.jsonl — exploratory date-only dirs are
    skipped. Model label from pins/NOTE text."""
    out = []
    for d in sorted(SC.glob("*ladder*")):
        if not d.is_dir() or not re.search(r"1\.\d+\.\d+", d.name):
            continue
        f = d / "ladder_kv.jsonl"
        if not f.exists():
            continue
        rows = [json.loads(l) for l in f.read_text().splitlines() if l.strip()]
        blob = " ".join(p.read_text(errors="ignore") for p in d.glob("*.txt") if p.exists()).lower()
        model = "Qwen4-35B-A3B" if ("qwen4" in d.name.lower() or "35b-a3b" in blob or "ud-q4" in blob) else "Qwen3.8-Flash-Next IQ3_S"
        byw = {}
        for r in rows:
            if r.get("method") == "width_ladder" and "aggregate_tok_s" in r:
                byw.setdefault(r["width"], []).append(r["aggregate_tok_s"])
        widths = sorted(byw)
        if not widths:
            continue
        ver = re.search(r"1\.\d+\.\d+", d.name).group(0)
        if "qwen4" in d.name.lower():
            label = f"splash {ver} · Qwen4 expanded"
        else:
            variant = " coldkv" if "coldkv" in d.name else (" rerun" if "rerun" in d.name else "")
            label = f"splash {ver}{variant}"
        out.append({"id": d.name, "model": model, "label": label,
                    "widths": widths, "tok_s": [_median(byw[w]) for w in widths], "max_width": max(widths)})
    return out


def kv_multiplier():
    return KV_TRIPS


def wave_walls():
    """Per-trial wall_s/turns/tools by task family, scoped to the current model series
    (wave number >= SERIES_START_NUM). Auto-globs agbench-* dirs."""
    out = {}
    for label, d in _agbench_dirs():
        n = _wave_num(label)
        if n is None or n < SERIES_START_NUM:
            continue
        f = d / "wave_results.json"
        if not f.exists():
            continue
        trials = json.load(open(f))["trials"]
        rows = trials if isinstance(trials, list) else list(trials.values())
        per = {}
        for t in rows:
            task = t.get("task", "?")
            m = re.match(r"[A-Z]+\d", task)
            fam = m.group(0) if m else task
            per.setdefault(fam, []).append({"task": task, "wall_s": t.get("wall_s"),
                                             "turns": t.get("num_turns"), "tools": t.get("tool_use_count"),
                                             "ok": t.get("ok")})
        out[label] = per
    return out


def wave_grader():
    """Published grader pass counts (from each wave's graded*.json `outcome` like '21/21'),
    scoped to the current model series. Auto-globs."""
    out = []
    for label, d in _agbench_dirs():
        n = _wave_num(label)
        if n is None or n < SERIES_START_NUM:
            continue
        gs = sorted(d.glob("graded*.json"))
        if not gs:
            continue
        try:
            oc = json.load(open(gs[-1])).get("outcome", "")
        except Exception:
            continue
        m = re.match(r"(\d+)\s*/\s*(\d+)", str(oc))
        if not m:
            continue
        out.append({"wave": label, "pass": int(m.group(1)), "total": int(m.group(2)), "note": oc})
    return out


def bfcl():
    """BFCL category accuracy per published run. Auto-globs results-bfcl-*.json (SMOKE gates
    excluded — they are not full runs); ordered by wave id number (epoch is unreliable on the
    old runs), so the latest two are the comparison pair."""
    runs = []
    for f in sorted(BF.glob("results-bfcl-*.json")):
        if "smoke" in f.name.lower():
            continue
        if f.name.endswith("-effort.json"):
            continue  # effort companions are harvested per-run below, never as runs
        try:
            d = json.load(open(f))
        except Exception:
            continue
        m = re.search(r"results-bfcl-(\d+)([a-z]?)", f.name)
        rid = (m.group(1) + m.group(2)) if m else f.name
        num = int(m.group(1)) if m else 0
        cats = d.get("categories")
        if isinstance(cats, list):
            cats = dict(cats)
        overall = (d.get("outcome_overall") or "").split("%")[0].strip()
        effort = None
        comp = f.with_name(f.stem + "-effort.json")
        if comp.is_file():
            try:
                ed = json.load(open(comp))
                se = ed.get("scorer_effort") or {}
                ep = ed.get("engine_profile") or {}
                tk = ep.get("tokens") or {}
                tt = ep.get("ttft_s") or {}
                effort = {"cost_usd": se.get("cost_usd_scorer_estimated"),
                          "latency_mean_s": se.get("latency_mean_s"),
                          "latency_p95_s": se.get("latency_p95_s"),
                          "calls": ep.get("bfcl_calls"),
                          "tokens_in": tk.get("in"), "tokens_out": tk.get("out"),
                          "cache_hit_pct": tk.get("cache_hit_pct"),
                          "ttft_p50_s": tt.get("p50"),
                          "decode_tok_s_median": ep.get("decode_tok_s_median")}
            except Exception:
                effort = None
        runs.append({"id": rid, "_num": num, "era": BFCL_ERA.get(rid, "—"),
                     "overall": float(overall) if overall else None, "categories": cats or {},
                     "effort": effort})
    runs.sort(key=lambda r: r["_num"])
    for r in runs:
        r.pop("_num", None)
    return runs


def tau2():
    return TAU2


def check():
    """--check: record-tail transcription gate. WARNs (never blocks — exit 0) when a wave's
    results dir exists but its tau² 2.x figures were never transcribed into the TAU2 constants.
    The incident this guards: 40a's raw companion dir was lost before `2x_40a` was ever added,
    so its per-domain pass²/pass³ are unrecoverable. Era is data-driven — waves >= the earliest
    TAU2-covered wave (currently 36a); earlier waves are pre-program and skipped."""
    covered = set()
    for v in TAU2.values():
        if not isinstance(v, dict):
            continue
        m = re.search(r"\((\d+[a-z])\)", v.get("label", ""))
        if m:
            covered.add(m.group(1))
    nums = [n for n in (_wave_num(w) for w in covered) if n is not None]
    if not nums:
        return []
    era_start = min(nums)
    warns = []
    for label, _d in _agbench_dirs():
        n = _wave_num(label)
        if n is None or n < era_start or label in covered or label in TAU2_SKIP_WAVES:
            continue
        warns.append(f"wave {label}: results dir present but NO TAU2 config entry — record-tail "
                     f"transcription gap; add 2x_{label} to TAU2 (per-domain pass1/2/3 + pooled) "
                     f"or list it in TAU2_SKIP_WAVES if the leg did not run")
    return warns


def hermes():
    """hermes gate pass rates + fail-task sets. Auto-globs the wave-series gate dirs
    (YYYY-MM-DD-<wave>) scoped to the current model series (wave number >= SERIES_START_NUM)."""
    out = []
    pat = re.compile(r"^2026-\d{2}-\d{2}-(\d+[a-z])$")
    for d in sorted(TG.glob("2026-*")):
        if not d.is_dir():
            continue
        m = pat.match(d.name)
        if not m:
            continue
        wave = m.group(1)
        n = _wave_num(wave)
        if n is None or n < SERIES_START_NUM:
            continue
        for f in sorted(d.glob("gate-*.json")):
            try:
                g = json.load(open(f))
            except Exception:
                continue
            s = g.get("summary", {})
            fails = sorted(k for k, v in (g.get("tests") or {}).items() if v.get("pass") is False)
            out.append({"wave": wave, "pass_kind": "defaults" if "defaults" in f.name else "greedy",
                        "temp": (g.get("sampling") or {}).get("temperature"), "pass_rate": s.get("pass_rate"),
                        "n_pass": s.get("n_pass"), "n_tasks": s.get("n_tasks"), "fails": fails})
    return out


def model_axis():
    """The Qwen4-vs-Flash-Next headline pair: the two SAME-ENGINE-DAY 1.7.7 ladders (Flash-Next
    sealed vs Qwen4 expanded), extracted live from the ladder data + per-width delta%. The Qwen4
    ladder is the one whose model is Qwen4; the Flash-Next comparator is the Flash-Next ladder at
    the same splash version. Falls back to None if either is missing."""
    lad = ladder_series()
    q4 = next((s for s in lad if s["model"] == "Qwen4-35B-A3B"), None)
    if not q4:
        return None
    m = re.search(r"1\.\d+\.\d+", q4["id"])
    qver = m.group(0) if m else ""
    fn = next((s for s in lad if s["model"] != "Qwen4-35B-A3B" and qver and qver in s["id"]
               and "coldkv" not in s["id"] and "rerun" not in s["id"]), None)
    if not fn:
        return None
    fnd = dict(zip(fn["widths"], fn["tok_s"]))
    widths, flash, q4v, dpct = [], [], [], []
    for w, v in zip(q4["widths"], q4["tok_s"]):
        fv = fnd.get(w)
        if fv and v:
            widths.append(w); flash.append(fv); q4v.append(v)
            dpct.append(round((v - fv) / fv * 100, 1))
    if not widths:
        return None
    return {"flash_label": fn["label"], "qwen4_label": q4["label"], "widths": widths,
            "flash": flash, "qwen4": q4v, "delta_pct": dpct, "stats": MODEL_AXIS_STATS}


def extract_all():
    return {"ladder": ladder_series(), "kv": kv_multiplier(), "waves": wave_walls(),
            "grader": wave_grader(), "bfcl": bfcl(), "tau2": tau2(), "hermes": hermes(),
            "model_axis": model_axis()}


TEMPLATE = r"""<!doctype html>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Benchmark results — interactive dashboard</title>
<style>
  :root{
    --bg:#fbfaf8; --fg:#1c1b19; --mut:#6b6862; --line:#e3e0da; --accent:#1f6f5c;
    --card:#ffffff; --s2:#b5651d; --s3:#7a5ea8; --panel:#ffffff; --grid:#eceae4;
    color-scheme:light;
  }
  @media (prefers-color-scheme:dark){
    :root:not([data-theme="light"]){
      --bg:#16181a; --fg:#e8e6e2; --mut:#9c9a94; --line:#2c2f33; --accent:#6bc4a8;
      --card:#1d2023; --s2:#e0a457; --s3:#b39ddb; --panel:#1d2023; --grid:#2a2d31;
    }
  }
  *{box-sizing:border-box}
  body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif;
       padding-left:max(16px,env(safe-area-inset-left));padding-right:max(16px,env(safe-area-inset-right))}
  main{max-width:60rem;margin:0 auto;padding-block:2.5rem 4rem}
  h1{font-size:1.5rem;margin:0 0 .3rem;letter-spacing:-.01em}
  p.lede{color:var(--mut);margin:0 0 1.5rem}
  p.lede a{color:var(--accent)}
  h2{font-size:.78rem;text-transform:uppercase;letter-spacing:.08em;color:var(--mut);margin:2.4rem 0 .3rem;font-weight:600}
  p.desc{color:var(--mut);font-size:.86rem;margin:.1rem 0 .8rem;max-width:52rem}
  .panel{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:1rem;margin-bottom:.6rem}
  .controls{display:flex;gap:.5rem;align-items:center;flex-wrap:wrap;margin-bottom:.6rem}
  select,button{font:inherit;font-size:.8rem;color:var(--fg);background:var(--panel);border:1px solid var(--line);
       border-radius:8px;padding:.22rem .5rem;cursor:pointer}
  button.on{border-color:var(--accent);color:var(--accent)}
  svg{display:block;width:100%;height:auto}
  .grid{stroke:var(--grid);stroke-width:1}
  .axis{stroke:var(--mut);stroke-width:1.2}
  .tick{fill:var(--mut);font-size:11px}
  .axname{fill:var(--mut);font-size:10px}
  .legend{display:flex;gap:1rem;flex-wrap:wrap;font-size:.78rem;color:var(--mut);margin:.4rem 0 0}
  .legend span{display:inline-flex;align-items:center;gap:.35rem}
  .swatch{width:12px;height:3px;border-radius:2px;display:inline-block}
  #tip{position:fixed;pointer-events:none;background:var(--panel);color:var(--fg);border:1px solid var(--line);
       border-radius:8px;padding:.4rem .55rem;font-size:.78rem;box-shadow:0 4px 14px rgba(0,0,0,.18);
       opacity:0;transition:opacity .08s;z-index:10;max-width:17rem}
  #tip b{color:var(--accent)}
  .note{color:var(--mut);font-size:.76rem;margin-top:.5rem}
  .chips{display:flex;gap:.5rem;flex-wrap:wrap;margin:0 0 .6rem}
  .chip{background:var(--panel);border:1px solid var(--line);border-radius:999px;padding:.22rem .65rem;font-size:.78rem;color:var(--mut)}
  .chip b{color:var(--accent)}
  a{color:var(--accent)}
  code{font:.85em/1.4 ui-monospace,SFMono-Regular,Menlo,monospace}
</style>
<main>
  <h1>Benchmark results — interactive dashboard</h1>
  <p class="lede">Hover any chart for exact values. Generated __GEN__ from the live results trees by
    <code>tools/build_results_dashboard.py</code>; self-contained (no external assets). Front door:
    <a href="index.html">index.html</a> · standings: <a href="docs/leaderboard.md">leaderboard</a>.</p>

  <h2>1 · Engine throughput — width ladder + the Qwen4 vs Flash-Next model axis</h2>
  <p class="desc">Top: the multi-era width ladder (hover for every era's tok/s at a width; buttons
    isolate eras). Below: the headline <b>model axis</b> — the sealed Flash-Next 1.7.7 ladder vs the
    Qwen4 1.7.7 expanded ladder (same engine day, model swap between), in real colors. Green = Qwen4.</p>
  <div class="panel">
    <div class="controls" id="ladder-controls"></div>
    <svg id="ladder" viewBox="0 0 880 340" role="img" aria-label="Line chart of aggregate tokens per second versus concurrency width for the engine eras; Qwen4 sits well above the Flash-Next series."></svg>
    <div class="legend" id="ladder-legend"></div>
    <div class="note" id="ladder-note"></div>
  </div>

  <div class="chips" id="ma-chips"></div>
  <div class="panel">
    <div class="controls"><b style="font-size:.82rem" id="ma-cmp-title">Throughput — Flash-Next vs Qwen4 by width</b></div>
    <svg id="ma-throughput" viewBox="0 0 880 340" role="img" aria-label="Line chart of aggregate tok/s versus concurrency width: Qwen4 in green sits well above Flash-Next in grey at every width, from +54.7% at width 1 to +83% at width 12."></svg>
    <div class="legend" id="ma-legend"></div>
  </div>
  <div class="panel">
    <div class="controls"><b style="font-size:.82rem">Qwen4 delta over Flash-Next, per width (%)</b></div>
    <svg id="ma-delta" viewBox="0 0 880 250" role="img" aria-label="Bar chart of the Qwen4 percentage improvement over Flash-Next at each concurrency width; every bar is positive, from +54.7% at width 1 to +83% at width 12."></svg>
  </div>

  <h2>2 · KV budget multiplier — where each era tripped</h2>
  <p class="desc">Peak KV volume as a multiple of the resident budget at the trip point. Qwen4's
    larger arena never tripped inside the queue-64 load; Flash-Next tripped at 13.8–15.6×.</p>
  <div class="panel">
    <svg id="kv" viewBox="0 0 880 260" role="img" aria-label="Bar chart of the KV budget multiplier at trip per engine era; Qwen4 did not trip inside the queue-64 load."></svg>
    <div class="note" id="kv-note"></div>
  </div>

  <h2>3 · Agentic wave walls — median seconds per task family</h2>
  <p class="desc" id="walls-desc">Current model series. Hover a bar for the wave/family median + trial count.</p>
  <div class="panel">
    <svg id="walls" viewBox="0 0 880 320" role="img" aria-label="Grouped bar chart of median wall seconds per task family across the current model series waves."></svg>
    <div class="legend" id="walls-legend"></div>
  </div>

  <h2>4 · Wave grader pass history</h2>
  <p class="desc" id="grader-desc">Outcome-verified passes per wave.</p>
  <div class="panel">
    <svg id="grader" viewBox="0 0 880 220" role="img" aria-label="Bar chart of grader passes per wave in the current model series."></svg>
  </div>

  <h2>5 · BFCL v4 — category accuracy</h2>
  <p class="desc">Top: the two most recent runs compared (38a is the first <b>scope+</b> run — 22
    categories incl. the agentic block; 37a predates it, so its agentic bars are <b>absent, not
    zero</b>). Bottom: every published run's overall — different eras are <b>never compared
    against each other</b> (standing rule). __BFCL_RANK__</p>
  <div class="panel">
    <div class="controls"><b style="font-size:.82rem" id="bfcl-cmp-title">Latest two runs</b></div>
    <svg id="bfcl-q4" viewBox="0 0 880 560" role="img" aria-label="Horizontal bar chart of BFCL category accuracy for the two most recent runs."></svg>
    <div class="legend" id="bfcl-q4-legend"></div>
  </div>
  <div class="panel">
    <div class="controls"><b style="font-size:.82rem">All runs — overall (era-labelled, reference only)</b></div>
    <svg id="bfcl-fn" viewBox="0 0 880 240" role="img" aria-label="Bar chart of overall BFCL accuracy for every published run, labelled by era."></svg>
  </div>

  <h2>6 · tau²-bench</h2>
  <p class="desc">Two declared instruments — <b>never merged</b>. Left: the 2.x baseline (v2.0.0, en,
    3 trials, local self-judge). Right: the frozen 1.x pooled pass^1 history (series closed). 2.x
    scores are NOT comparable to 1.x.</p>
  <div class="panel">
    <div class="controls"><b style="font-size:.82rem" id="tau2-title">2.x baseline</b> — pass^1 / pass^2 / pass^3 by domain</div>
    <svg id="tau2-2x" viewBox="0 0 880 280" role="img" aria-label="Grouped bar chart of tau2 2.x baseline pass rates by domain."></svg>
    <div class="legend" id="tau2-2x-legend"></div>
  </div>
  <div class="panel">
    <div class="controls"><b style="font-size:.82rem">1.x frozen history</b> — pooled pass^1 (series closed)</div>
    <svg id="tau2-1x" viewBox="0 0 880 220" role="img" aria-label="Line chart of frozen 1.x pooled pass^1 across waves."></svg>
  </div>

  <h2>7 · hermes tool-loop gate — pass rate history</h2>
  <p class="desc">Defaults (temp 0.6) and greedy (temp 0) passes per wave, harness-pinned. Hover for
    the fail-task set.</p>
  <div class="panel">
    <svg id="hermes" viewBox="0 0 880 260" role="img" aria-label="Grouped bar chart of hermes gate pass rate per wave for defaults and greedy passes."></svg>
    <div class="legend" id="hermes-legend"></div>
  </div>

  <p class="note">Data sources: <code>bench/splash-concurrency/results/*-ladder*/ladder_kv.jsonl</code>,
    <code>bench/resolve-agentic/results/agbench-*/wave_results.json</code> + <code>graded*.json</code>,
    <code>bench/bfcl/results-bfcl-*.json</code>, <code>bench/tool-loop-gate/results/*/gate-*.json</code>.
    Waves/ladders/BFCL/hermes are auto-globbed; the current-series scope, tau² scores and KV-trip
    annotations are curated in the generator's CONFIG block. Regenerate after new waves land.</p>
</main>
<div id="tip"></div>
<script>
const DATA = __DATA__;
const NS = "http://www.w3.org/2000/svg";
const tip = document.getElementById("tip");
function el(t, at){ const e = document.createElementNS(NS, t); for (const k in at) e.setAttribute(k, at[k]); return e; }
function cssv(n){ return getComputedStyle(document.documentElement).getPropertyValue(n).trim(); }
function showTip(html, x, y){ tip.innerHTML = html; tip.style.opacity = 1;
  const pad = 14; let tx = x + pad, ty = y + pad; const r = tip.getBoundingClientRect();
  if (tx + r.width > innerWidth) tx = x - r.width - pad;
  if (ty + r.height > innerHeight) ty = y - r.height - pad;
  tip.style.left = tx + "px"; tip.style.top = ty + "px"; }
function hideTip(){ tip.style.opacity = 0; }

function lineChart(id, cfg){
  const svg = document.getElementById(id); if (!svg) return;
  const vb = svg.getAttribute("viewBox").split(" "); const W=+vb[2], H=+vb[3];
  const mL=52,mR=16,mT=16,mB=40, plotW=W-mL-mR, plotH=H-mT-mB;
  const xs = cfg.xs; const yMax=cfg.yMax, xMin=Math.min(...xs), xMax=Math.max(...xs);
  const X = v => mL + ((v - xMin) / ((xMax - xMin)||1)) * plotW;
  const Y = v => mT + plotH - (v / yMax) * plotH;
  svg.innerHTML = "";
  for (let v = 0; v <= yMax + 1e-9; v += cfg.yStep){
    svg.appendChild(el("line",{x1:mL,x2:W-mR,y1:Y(v),y2:Y(v),class:"grid"}));
    const t = el("text",{x:mL-8,y:Y(v)+4,"text-anchor":"end",class:"tick"}); t.textContent = cfg.yFmt?cfg.yFmt(v):v; svg.appendChild(t);
  }
  svg.appendChild(el("line",{x1:mL,x2:W-mR,y1:Y(0),y2:Y(0),class:"axis"}));
  (cfg.xTicks||xs).forEach(v=>{ const t=el("text",{x:X(v),y:H-16,"text-anchor":"middle",class:"tick"}); t.textContent=cfg.xLabel?cfg.xLabel(v):v; svg.appendChild(t); });
  const ax = el("text",{x:(mL+W-mR)/2,y:H-2,"text-anchor":"middle",class:"axname"}); ax.textContent=cfg.xName||""; svg.appendChild(ax);
  const ay = el("text",{x:12,y:(mT+H-mB)/2,"text-anchor":"middle",class:"axname",transform:`rotate(-90 12 ${(mT+H-mB)/2})`}); ay.textContent=cfg.yName||""; svg.appendChild(ay);
  cfg.series.forEach(s=>{
    const pts = s.points.filter(p=>p[1]!=null); if (!pts.length) return;
    const at = {fill:"none",stroke:s.color,"stroke-width":s.width||2.2,"stroke-linejoin":"round","stroke-linecap":"round"};
    if (s.dash) at["stroke-dasharray"]=s.dash;
    svg.appendChild(el("polyline",Object.assign({points:pts.map(p=>X(p[0])+","+Y(p[1])).join(" ")},at)));
    pts.forEach(p=>svg.appendChild(el("circle",{cx:X(p[0]),cy:Y(p[1]),r:3,fill:s.color,stroke:"var(--panel)","stroke-width":1.6})));
  });
  (cfg.annotations||[]).forEach(a=>{ const t=el("text",{x:X(a.x)+6,y:Y(a.y)-8,"font-size":"11",fill:a.color||"var(--accent)"}); t.textContent=a.text; svg.appendChild(t); });
  const guide = el("line",{x1:0,x2:0,y1:mT,y2:mT+plotH,stroke:"var(--mut)","stroke-width":1,"stroke-dasharray":"3 3",opacity:0});
  svg.appendChild(guide);
  const overlay = el("rect",{x:mL,y:mT,width:plotW,height:plotH,fill:"transparent"}); svg.appendChild(overlay);
  overlay.addEventListener("mousemove", ev=>{
    const rect = svg.getBoundingClientRect(); const sx = (ev.clientX - rect.left) * (W / rect.width);
    let best = xs[0], bd = Infinity; xs.forEach(v=>{ const d=Math.abs(X(v)-sx); if(d<bd){bd=d;best=v;} });
    guide.setAttribute("x1",X(best)); guide.setAttribute("x2",X(best)); guide.setAttribute("opacity",0.6);
    let html = `<b>${cfg.xTip||"x"} ${cfg.xLabel?cfg.xLabel(best):best}</b>`;
    cfg.series.forEach(s=>{ const p=s.points.find(q=>q[0]===best); if(p&&p[1]!=null) html+=`<br>${s.label}: <b>${p[1]}</b>${cfg.unit||""}`; });
    if (cfg.showDelta){ const b=cfg.series[cfg.showDelta.base], v=cfg.series[cfg.showDelta.vs];
      const pb=b&&b.points.find(q=>q[0]===best), pv=v&&v.points.find(q=>q[0]===best);
      if(pb&&pv&&pb[1]&&pv[1]) html+=`<br>Δ <b>+${(((pv[1]-pb[1])/pb[1])*100).toFixed(1)}%</b>`; }
    showTip(html, ev.clientX, ev.clientY);
  });
  overlay.addEventListener("mouseleave", ()=>{ guide.setAttribute("opacity",0); hideTip(); });
}

function barChart(id, cfg){
  const svg = document.getElementById(id); if (!svg) return;
  const vb = svg.getAttribute("viewBox").split(" "); const W=+vb[2], H=+vb[3];
  const mL=52,mR=16,mT=16,mB=44, plotW=W-mL-mR, plotH=H-mT-mB;
  const groups = cfg.groups, nS = cfg.series.length, yMax = cfg.yMax;
  const Y = v => mT + plotH - (v/yMax)*plotH; const gw = plotW / groups.length;
  const bw = Math.min(cfg.barWidth||26, (gw*0.72)/nS);
  svg.innerHTML="";
  for (let v=0; v<=yMax+1e-9; v+=cfg.yStep){
    svg.appendChild(el("line",{x1:mL,x2:W-mR,y1:Y(v),y2:Y(v),class:"grid"}));
    const t=el("text",{x:mL-8,y:Y(v)+4,"text-anchor":"end",class:"tick"}); t.textContent=cfg.yFmt?cfg.yFmt(v):v; svg.appendChild(t);
  }
  svg.appendChild(el("line",{x1:mL,x2:W-mR,y1:Y(0),y2:Y(0),class:"axis"}));
  groups.forEach((g,gi)=>{
    const cx = mL + gi*gw + gw/2;
    const t=el("text",{x:cx,y:H-18,"text-anchor":"middle",class:"tick"}); t.textContent=g.label; svg.appendChild(t);
    if (g.sub){ const st=el("text",{x:cx,y:H-6,"text-anchor":"middle",class:"axname"}); st.textContent=g.sub; svg.appendChild(st); }
    g.values.forEach((v,si)=>{
      if (v==null) return;
      const x = cx - (nS*bw)/2 + si*bw;
      const r = el("rect",{x:x,y:Y(v),width:Math.max(1,bw-2),height:Math.max(0,Y(0)-Y(v)),fill:cfg.series[si].color,rx:2});
      r.addEventListener("mousemove",ev=>showTip(cfg.tooltip?cfg.tooltip(gi,si,v):`<b>${g.label}</b> · ${cfg.series[si].label}: <b>${v}</b>${cfg.unit||""}`,ev.clientX,ev.clientY));
      r.addEventListener("mouseleave",hideTip); svg.appendChild(r);
    });
  });
  const ax=el("text",{x:(mL+W-mR)/2,y:H-2,"text-anchor":"middle",class:"axname"}); ax.textContent=cfg.xName||""; svg.appendChild(ax);
  const ay=el("text",{x:12,y:(mT+H-mB)/2,"text-anchor":"middle",class:"axname",transform:`rotate(-90 12 ${(mT+H-mB)/2})`}); ay.textContent=cfg.yName||""; svg.appendChild(ay);
}

function hBarChart(id, cfg){
  const svg=document.getElementById(id); if(!svg) return;
  const vb=svg.getAttribute("viewBox").split(" "); const W=+vb[2], H=+vb[3];
  const mL=cfg.ml||190,mR=44,mT=14,mB=30, plotW=W-mL-mR, plotH=H-mT-mB;
  const cats=cfg.cats, nS=cfg.series.length, xMax=cfg.xMax||100;
  const X=v=>mL+(v/xMax)*plotW; const rh=plotH/cats.length, bh=Math.min(13,(rh*0.72)/nS);
  svg.innerHTML="";
  for(let v=0;v<=xMax;v+=20){ svg.appendChild(el("line",{x1:X(v),x2:X(v),y1:mT,y2:mT+plotH,class:"grid"}));
    const t=el("text",{x:X(v),y:H-12,"text-anchor":"middle",class:"tick"}); t.textContent=v; svg.appendChild(t); }
  cats.forEach((c,ci)=>{
    const cy=mT+ci*rh+rh/2;
    const t=el("text",{x:mL-8,y:cy+3,"text-anchor":"end",class:"tick","font-size":"10"}); t.textContent=c; svg.appendChild(t);
    cfg.values[ci].forEach((v,si)=>{
      if(v==null)return; const y=cy-(nS*bh)/2+si*bh;
      const r=el("rect",{x:mL,y:y,width:Math.max(0,X(v)-mL),height:Math.max(1,bh-1.5),fill:cfg.series[si].color,rx:2});
      r.addEventListener("mousemove",ev=>showTip(`<b>${c}</b><br>${cfg.series[si].label}: <b>${v}%</b>`,ev.clientX,ev.clientY));
      r.addEventListener("mouseleave",hideTip); svg.appendChild(r);
    });
  });
  svg.appendChild(el("line",{x1:mL,x2:mL,y1:mT,y2:mT+plotH,class:"axis"}));
  const ax=el("text",{x:(mL+W-mR)/2,y:H-1,"text-anchor":"middle",class:"axname"}); ax.textContent=cfg.xName||"accuracy %"; svg.appendChild(ax);
}

function legend(elId, series){
  const box=document.getElementById(elId); if(!box)return; box.innerHTML="";
  series.forEach(s=>{ const sp=document.createElement("span");
    sp.innerHTML=`<i class="swatch" style="background:${s.color}"></i>${s.label}`; box.appendChild(sp); });
}

const A=cssv("--accent"), S2=cssv("--s2"), S3=cssv("--s3"), MUT=cssv("--mut"), B="#4a7fb5";
const seriesColors=[MUT,S3,S2,B,A];

// 1 ladder
(function(){
  const ser=DATA.ladder.map((s,i)=>({label:s.label,color:seriesColors[i%seriesColors.length],
    width:(i===DATA.ladder.length-1?3:1.8),points:s.widths.map((w,j)=>[w,s.tok_s[j]])}));
  const allW=[...new Set(DATA.ladder.flatMap(s=>s.widths))].sort((a,b)=>a-b);
  const yMax=Math.ceil(Math.max(...DATA.ladder.flatMap(s=>s.tok_s))/100)*100;
  const state=new Set(ser.map((_,i)=>i));
  function draw(){
    const vis=ser.filter((_,i)=>state.has(i));
    lineChart("ladder",{xs:allW,series:vis,yMax:yMax,yStep:200,xName:"concurrency width →",yName:"aggregate tok/s",unit:" tok/s"});
    legend("ladder-legend",vis);
  }
  const ctr=document.getElementById("ladder-controls");
  const allBtn=document.createElement("button"); allBtn.textContent="all eras"; allBtn.className="on"; ctr.appendChild(allBtn);
  ser.forEach((s,i)=>{ const b=document.createElement("button"); b.textContent=s.label; b.className="on";
    b.addEventListener("click",()=>{ if(state.has(i)){state.delete(i);b.className="";}else{state.add(i);b.className="on";} draw(); }); ctr.appendChild(b); });
  allBtn.addEventListener("click",()=>{ ser.forEach((_,i)=>state.add(i)); [...ctr.querySelectorAll("button")].forEach(b=>b.className="on"); draw(); });
  draw();
  document.getElementById("ladder-note").textContent="Medians across ladder rounds per width. Auto-globbed from every versioned *-ladder* run.";
})();

// 1b model axis — Qwen4 vs Flash-Next, same engine day (real colors)
(function(){
  const ma=DATA.model_axis; if(!ma) return;
  const s=ma.stats, box=document.getElementById("ma-chips");
  if(box) box.innerHTML=
    `<span class="chip">resident KV arena <b>${s.kv_arena_x}×</b> — ${s.kv_arena_q4.toLocaleString()} vs ${s.kv_arena_fn.toLocaleString()} tok</span>`+
    `<span class="chip">prefill <b>${s.prefill_x}×</b></span>`+
    `<span class="chip">plateau w8–32 <b>${s.plateau_delta}</b></span>`+
    `<span class="chip">w1 <b>${s.w1_delta}</b></span>`;
  const t=document.getElementById("ma-cmp-title");
  if(t) t.textContent=`Throughput — ${ma.flash_label} vs ${ma.qwen4_label}`;
  lineChart("ma-throughput",{xs:ma.widths,series:[
      {label:"Flash-Next IQ3_S",color:MUT,width:2.2,dash:"5 4",points:ma.widths.map((w,i)=>[w,ma.flash[i]])},
      {label:"Qwen4-35B-A3B",color:A,width:3,points:ma.widths.map((w,i)=>[w,ma.qwen4[i]])}],
    yMax:Math.ceil(Math.max(...ma.qwen4)/100)*100,yStep:200,xName:"concurrency width →",yName:"aggregate tok/s",unit:" tok/s",
    showDelta:{base:0,vs:1}});
  legend("ma-legend",[{label:"Flash-Next IQ3_S (sealed)",color:MUT},{label:"Qwen4-35B-A3B (expanded)",color:A}]);
  barChart("ma-delta",{groups:ma.widths.map((w,i)=>({label:"w"+w,values:[ma.delta_pct[i]]})),
    series:[{label:"Qwen4 Δ%",color:A}],yMax:Math.ceil(Math.max(...ma.delta_pct)/10)*10+10,yStep:10,
    xName:"concurrency width",yName:"Qwen4 delta %",unit:"%",yFmt:v=>"+"+v,
    tooltip:(gi,si,v)=>`<b>width ${ma.widths[gi]}</b><br>Flash-Next ${ma.flash[gi]} → Qwen4 ${ma.qwen4[gi]} tok/s<br><b>Δ +${v}%</b>`});
})();

// 2 KV trips
(function(){
  const d=DATA.kv;
  barChart("kv",{groups:d.map(x=>({label:x.era,sub:"w"+x.trip_width,values:[x.trip_x]})),
    series:[{label:"× resident KV budget at trip",color:A}],yMax:16,yStep:2,yName:"× KV budget",unit:"×",
    tooltip:(gi,si,v)=>`<b>${d[gi].era}</b><br>trip ${v}× budget @ width ${d[gi].trip_width}<br><span style="color:var(--mut)">${d[gi].note}</span>`});
  document.getElementById("kv-note").textContent="Curated from the published ladder analyses; Qwen4's no-trip extends past width 32 to 60 (see note).";
})();

// 3 wave walls
(function(){
  const waves=Object.keys(DATA.waves).sort((a,b)=>{const na=parseInt(a),nb=parseInt(b);return (na||0)-(nb||0)||a.localeCompare(b);});
  const fams=[...new Set(Object.values(DATA.waves).flatMap(o=>Object.keys(o)))].sort();
  const med=a=>{const v=a.map(t=>t.wall_s).filter(x=>typeof x==="number").sort((x,y)=>x-y);return v.length?Math.round(v[Math.floor(v.length/2)]):null;};
  const wc=[MUT,B,S3,S2,A];
  const groups=fams.map(f=>({label:f,values:waves.map(w=>med((DATA.waves[w]||{})[f]||[]))}));
  barChart("walls",{groups:groups,series:waves.map((w,i)=>({label:w,color:wc[i%wc.length]})),
    yMax:600,yStep:150,xName:"task family",yName:"median wall (s)",unit:" s",
    tooltip:(gi,si,v)=>`<b>${fams[gi]} · ${waves[si]}</b><br>median wall <b>${v} s</b><br><span style="color:var(--mut)">${((DATA.waves[waves[si]]||{})[fams[gi]]||[]).length} trials</span>`});
  legend("walls-legend",waves.map((w,i)=>({label:w,color:wc[i%wc.length]})));
  document.getElementById("walls-desc").textContent=`Current model series (waves ${waves[0]||"–"}${waves.length>1?"–"+waves[waves.length-1]:""}). Hover a bar for the wave/family median + trial count.`;
})();

// 4 grader
(function(){
  const d=DATA.grader;
  barChart("grader",{groups:d.map(g=>({label:g.wave,values:[g.pass]})),series:[{label:"passes",color:A}],
    yMax:Math.max(22,...d.map(g=>g.total+1)),yStep:5,xName:"wave",yName:"passes",unit:"",
    tooltip:(gi,si,v)=>`<b>${d[gi].wave}</b><br>${v}/${d[gi].total} passed<br><span style="color:var(--mut)">${d[gi].note}</span>`});
  document.getElementById("grader-desc").textContent=`Outcome-verified passes per wave (graded*.json outcome). Current series: ${d.map(g=>g.wave).join(", ")||"–"}.`;
})();

// 5 BFCL
(function(){
  const runs=DATA.bfcl;
  if(runs.length){
    const cmp=runs.slice(-2);
    const title=document.getElementById("bfcl-cmp-title");
    if(title&&cmp.length===2) title.textContent=`${cmp[0].id} vs ${cmp[1].id} (latest two)`;
    if(cmp.length===2){
      const cats=[...new Set([...Object.keys(cmp[0].categories),...Object.keys(cmp[1].categories)])];
      hBarChart("bfcl-q4",{cats:cats,series:[{label:cmp[0].id,color:S2},{label:cmp[1].id,color:A}],
        values:cats.map(c=>[cmp[0].categories[c],cmp[1].categories[c]]),xMax:100,xName:"accuracy %"});
      legend("bfcl-q4-legend",[{label:cmp[0].id,color:S2},{label:cmp[1].id,color:A}]);
    }
    barChart("bfcl-fn",{groups:runs.map(r=>({label:r.id,sub:r.era,values:[r.overall]})),
      series:[{label:"overall %",color:MUT}],yMax:Math.max(60,Math.ceil(Math.max(...runs.map(r=>r.overall||0))/10)*10),yStep:10,xName:"run",yName:"overall %",unit:"%",
      tooltip:(gi,si,v)=>{
        const r=runs[gi], e=r.effort;
        let s=`<b>${r.id}</b> (${r.era})<br>overall <b>${v}%</b>`;
        if(e&&e.cost_usd!=null){
          s+=`<br>effort: cost <b>$${e.cost_usd}</b> (scorer est) · latency <b>${e.latency_mean_s}s</b>/task mean · p95 ${e.latency_p95_s}s`;
          if(e.calls){
            s+=`<br>${e.calls.toLocaleString()} calls · ${(e.tokens_in/1e6).toFixed(1)}M in / ${(e.tokens_out/1e6).toFixed(2)}M out · prefix-cache <b>${e.cache_hit_pct}%</b>`;
            s+=`<br>TTFT p50 ${e.ttft_p50_s}s · decode ${e.decode_tok_s_median} tok/s`;
          }
        }
        s+=`<br><span style="color:var(--mut)">different eras — reference only</span>`;
        return s;
      }});
  }
})();

// 6 tau2
(function(){
  // multi-run: every "2x*" entry with domains renders (36a baseline, 37a repeat, …)
  const rkeys=Object.keys(DATA.tau2).filter(k=>k.startsWith("2x")&&DATA.tau2[k]&&DATA.tau2[k].domains);
  const rs=rkeys.map(k=>Object.assign({key:k},DATA.tau2[k]));
  if(!rs.length) return;
  const doms=Object.keys(rs[0].domains||rs[0]);
  const get=(r,dm,kk)=>((r.domains||r)[dm]||{})[kk];
  const tag=r=>r.key.replace("2x_","").replace("_baseline","");
  const groups=[];
  doms.forEach(dm=>rs.forEach(r=>groups.push({label:dm,sub:`${tag(r)}·${get(r,dm,"tasks")}t/${get(r,dm,"sims")}s`,values:[get(r,dm,"pass1"),get(r,dm,"pass2"),get(r,dm,"pass3")]})));
  const t=document.getElementById("tau2-title"); if(t) t.textContent="2.x per-domain pass rates — all runs (baseline + repeats; never merge with frozen 1.x)";
  barChart("tau2-2x",{groups:groups,
    series:[{label:"pass^1",color:A},{label:"pass^2",color:S2},{label:"pass^3",color:S3}],yMax:1,yStep:0.2,xName:"domain",yName:"pass rate",
    yFmt:v=>v.toFixed(1),
    tooltip:(gi,si,v)=>{const g=groups[gi];return `<b>${g.label} (${g.sub}) · ${["pass^1","pass^2","pass^3"][si]}</b><br>${v.toFixed(4)}`;}});
  legend("tau2-2x-legend",[{label:"pass^1",color:A},{label:"pass^2",color:S2},{label:"pass^3",color:S3}]);
  const h=DATA.tau2["1x_frozen_pooled"];
  lineChart("tau2-1x",{xs:h.map((_,i)=>i),series:[{label:"pooled pass^1",color:MUT,width:2.4,points:h.map((x,i)=>[i,x.pass1])}],
    yMax:1,yStep:0.1,yName:"pass^1",xName:"wave (frozen 1.x series)",xLabel:i=>h[i]?h[i].wave:i,xTip:"wave",
    yFmt:v=>v.toFixed(1)});
})();

// 7 hermes
(function(){
  const hs=DATA.hermes;
  const waves=[...new Set(hs.map(h=>h.wave))];
  const kinds=["defaults","greedy"];
  const ent=(w,k)=>hs.find(h=>h.wave===w&&h.pass_kind===k);
  const wc=[S2,A];
  barChart("hermes",{groups:waves.map(w=>({label:w,values:kinds.map(k=>{const e=ent(w,k);return e?e.pass_rate:null;})})),
    series:[{label:"defaults (0.6)",color:wc[0]},{label:"greedy (0)",color:wc[1]}],yMax:1,yStep:0.2,yName:"pass rate",yFmt:v=>v.toFixed(1),
    tooltip:(gi,si,v)=>{const e=ent(waves[gi],kinds[si]);return `<b>${waves[gi]} · ${kinds[si]}</b><br>pass rate <b>${(v*100).toFixed(0)}%</b><br><span style="color:var(--mut)">fails: ${(e&&e.fails&&e.fails.length)?e.fails.join(", "):"none"}</span>`;}});
  legend("hermes-legend",[{label:"defaults (temp 0.6)",color:wc[0]},{label:"greedy (temp 0)",color:wc[1]}]);
})();
</script>
"""


def write_dashboard(data, out_path):
    import datetime
    html = (TEMPLATE
            .replace("__DATA__", json.dumps(data, separators=(",", ":")))
            .replace("__BFCL_RANK__", BFCL_BOARD_RANK)
            .replace("__GEN__", datetime.date.today().isoformat()))
    pathlib.Path(out_path).write_text(html)
    return len(html)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dump", action="store_true", help="print extracted data, do not write HTML")
    ap.add_argument("--check", action="store_true",
                    help="record-tail gate: warn (exit 0) if any era wave lacks a TAU2 config entry")
    ap.add_argument("--out", default=str(ROOT / "dashboard.html"))
    a = ap.parse_args()
    if a.check:
        warns = check()
        for w in warns:
            print(f"WARN: {w}")
        print("--check: " + ("OK — every era wave has a TAU2 entry" if not warns
                             else f"{len(warns)} transcription gap(s), see WARN lines above"))
        sys.exit(0)
    data = extract_all()
    if a.dump:
        print(json.dumps(data, indent=1))
    else:
        n = write_dashboard(data, a.out)
        sc = f"waves={list(data['waves'].keys())} ladder={len(data['ladder'])} bfcl={[r['id'] for r in data['bfcl']]} hermes={len(data['hermes'])}"
        print(f"wrote {a.out} ({n} bytes) | {sc}")