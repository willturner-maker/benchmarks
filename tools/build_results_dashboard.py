#!/usr/bin/env python3
"""build_results_dashboard.py — generate the self-contained interactive results dashboard.

Replicates the archived scorecards' chart style (inline SVG, mousemove tooltips, dropdown-driven
build(), CSS-variable theming, zero external assets) and visualizes every current results suite:
  1. Engine width ladder (tok/s vs concurrency width, era selector) — the flagship hover chart
  2. KV budget-multiplier trip view (documented trip widths annotated)
  3. Wave walls by task family across the Qwen4 waves (34a..36a)
  4. Wave grader pass history
  5. BFCL categories (Qwen4 era 25a vs 36a; Flash-Next era 23a/24a in a separate declared panel)
  6. tau2 2.x baseline by domain + the frozen 1.x pooled history (separate panels — never merged)
  7. hermes tool-loop-gate pass history + fail-task matrix

Data is read from the live (untracked) results trees and EMBEDDED inline, so the emitted HTML is
self-contained and committed like the old reports. Re-run after new waves land:
    python3 tools/build_results_dashboard.py            # writes dashboard.html
    python3 tools/build_results_dashboard.py --dump     # print the extracted data, no write

Ladder series are labeled from each run's pins.txt/NOTE.txt (Flash-Next IQ3_S vs Qwen4-35B-A3B);
tau2 scores are the published constants from the wave RECORDs (the 2.x summarize path needs the
v2 tree + sim dirs; the numbers are sealed in RECORD-agbench-36a and the suite doc).
"""
import argparse, json, os, pathlib, re, statistics, sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
RA = ROOT / "bench" / "resolve-agentic"
SC = ROOT / "bench" / "splash-concurrency" / "results"
BF = ROOT / "bench" / "bfcl"
TG = ROOT / "bench" / "tool-loop-gate" / "results"


def _median(xs):
    xs = [x for x in xs if isinstance(x, (int, float))]
    return round(statistics.median(xs), 2) if xs else None


def ladder_series():
    """Width-ladder aggregate tok/s medians per engine era, + model label from pins/NOTE.

    Curated to the PUBLISHED ladder runs (the ones the RECORDs/AGENTS.md cite); exploratory
    dirs (ladder-8lane, the superseded 1.7.6 base + rerun) are excluded."""
    published = [
        "splash-1.7.4-2026-11-29-ladder",
        "splash-1.7.5-2026-12-02-ladder",
        "splash-1.7.6-2026-12-04-ladder-coldkv",
        "splash-1.7.7-2026-12-06-ladder",
        "splash-1.7.7-2026-12-06-ladder-qwen4",
    ]
    out = []
    for name in published:
        d = SC / name
        f = d / "ladder_kv.jsonl"
        if not f.exists():
            continue
        rows = [json.loads(l) for l in f.read_text().splitlines() if l.strip()]
        blob = " ".join(p.read_text(errors="ignore") for p in d.glob("*.txt") if p.exists()).lower()
        model = "Qwen4-35B-A3B" if ("qwen4" in name or "35b-a3b" in blob or "ud-q4" in blob) else "Qwen3.8-Flash-Next IQ3_S"
        byw = {}
        for r in rows:
            if r.get("method") != "width_ladder" or "aggregate_tok_s" not in r:
                continue
            byw.setdefault(r["width"], []).append(r["aggregate_tok_s"])
        widths = sorted(byw)
        vals = [_median(byw[w]) for w in widths]
        ver = re.search(r"1\.7\.\d", name)
        ver = ver.group(0) if ver else name
        out.append({
            "id": name, "model": model,
            "label": f"splash {ver}" + (" · Qwen4 expanded" if "qwen4" in name else ""),
            "widths": widths, "tok_s": vals,
            "max_width": max(widths) if widths else 0,
        })
    return out


def kv_multiplier():
    """Documented KV-budget trip points (x resident budget) per era — annotated, not plotted raw."""
    return [
        {"era": "1.7.5 Flash-Next", "trip_x": 14.2, "trip_width": 40, "note": "demote+50,224 / refused+1,729"},
        {"era": "1.7.6 Flash-Next", "trip_x": 15.62, "trip_width": 44, "note": "clean to 15.62x (coldkv trip 15.29x)"},
        {"era": "1.7.7 Flash-Next", "trip_x": 13.77, "trip_width": 36, "note": "#988 reply-state headroom; fail-closed"},
        {"era": "1.7.7 Qwen4 (34b)", "trip_x": 1.25, "trip_width": 60, "note": "NO TRIP to w60 = 1.25x budget (ceiling censored at queue-64)"},
    ]


def wave_walls():
    """Per-trial wall_s / turns / tools by task family across the Qwen4 waves."""
    waves = ["34a", "34b", "35a", "35b", "36a"]
    out = {}
    for w in waves:
        f = RA / "results" / f"agbench-{w}" / "wave_results.json"
        if not f.exists():
            continue
        trials = json.load(open(f))["trials"]
        rows = trials if isinstance(trials, list) else list(trials.values())
        per = {}
        for t in rows:
            task = t.get("task", "?")
            fam = re.match(r"[A-Z]+\d", task).group(0) if re.match(r"[A-Z]+\d", task) else task
            per.setdefault(fam, []).append({"task": task, "wall_s": t.get("wall_s"),
                                             "turns": t.get("num_turns"), "tools": t.get("tool_use_count"),
                                             "ok": t.get("ok")})
        out[w] = per
    return out


def wave_grader():
    """Published grader pass counts per wave (from the RECORDs)."""
    return [
        {"wave": "34a", "pass": 21, "total": 21, "note": "first Qwen4 arm, fully clean"},
        {"wave": "34b", "pass": 21, "total": 21, "note": "confirmation row"},
        {"wave": "35a", "pass": 20, "total": 21, "note": "T3r2 genuine trap miss (honest)"},
        {"wave": "35b", "pass": 21, "total": 21, "note": "greedy Arm B, fully clean"},
        {"wave": "36a", "pass": 21, "total": 21, "note": "first 1.7.8 + external-tier wave"},
    ]


def bfcl():
    """BFCL category accuracy per published run."""
    runs = {"23a": "results-bfcl-23a-2026-11-23.json", "24a": "results-bfcl-24a-2026-11-23.json",
            "25a": "results-bfcl-25a-2026-12-07.json", "36a": "results-bfcl-36a-2026-12-07.json"}
    # 24a file name may differ; resolve defensively
    out = {}
    for k, fn in runs.items():
        f = BF / fn
        if not f.exists():
            cands = list(BF.glob(f"results-bfcl-{k}*.json"))
            f = cands[0] if cands else None
        if not f or not f.exists():
            continue
        d = json.load(open(f))
        cats = d.get("categories")
        if isinstance(cats, list):
            cats = dict(cats)
        out[k] = {"overall": (d.get("outcome_overall") or "").split("%")[0].strip() or None,
                  "categories": {kk: vv for kk, vv in (cats or {}).items()}}
    return out


def tau2():
    """Published tau2 scores: 2.x baseline (36a) + frozen 1.x pooled history. Constants from RECORDs."""
    return {
        "2x_baseline_36a": {
            "airline": {"pass1": 0.8133, "pass2": 0.7467, "pass3": 0.7000, "tasks": 50, "sims": 150},
            "retail": {"pass1": 0.7745, "pass2": 0.6471, "pass3": 0.5588, "tasks": 34, "sims": 102},
            "telecom": {"pass1": 0.9133, "pass2": 0.8533, "pass3": 0.8000, "tasks": 50, "sims": 150},
            "pooled": {"pass1": 0.8408, "pass2": 0.7612, "pass3": 0.7015},
        },
        "1x_frozen_pooled": [
            {"wave": "30c", "pass1": 0.8501}, {"wave": "33a", "pass1": 0.8516},
            {"wave": "34a", "pass1": 0.8571}, {"wave": "35a", "pass1": 0.8726}, {"wave": "35b", "pass1": 0.8670},
        ],
    }


def hermes():
    """hermes gate pass rates + fail-task sets per wave/pass (from the gate JSONs)."""
    out = []
    for d in sorted(TG.glob("2026-12-*")):
        wave = d.name.split("-")[-1]
        for f in sorted(d.glob("gate-*.json")):
            try:
                g = json.load(open(f))
            except Exception:
                continue
            s = g.get("summary", {})
            fails = sorted(k for k, v in (g.get("tests") or {}).items() if v.get("pass") is False)
            sampling = (g.get("sampling") or {}).get("temperature")
            out.append({"wave": wave, "pass_kind": "defaults" if "defaults" in f.name else "greedy",
                        "temp": sampling, "pass_rate": s.get("pass_rate"), "n_pass": s.get("n_pass"),
                        "n_tasks": s.get("n_tasks"), "fails": fails})
    return out


def extract_all():
    return {
        "ladder": ladder_series(),
        "kv": kv_multiplier(),
        "waves": wave_walls(),
        "grader": wave_grader(),
        "bfcl": bfcl(),
        "tau2": tau2(),
        "hermes": hermes(),
    }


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
  .controls{display:flex;gap:.6rem;align-items:center;flex-wrap:wrap;margin-bottom:.6rem}
  select,button{font:inherit;font-size:.82rem;color:var(--fg);background:var(--panel);border:1px solid var(--line);
       border-radius:8px;padding:.25rem .5rem;cursor:pointer}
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
       opacity:0;transition:opacity .08s;z-index:10;max-width:16rem}
  #tip b{color:var(--accent)}
  .note{color:var(--mut);font-size:.76rem;margin-top:.5rem}
  a{color:var(--accent)}
  code{font:.85em/1.4 ui-monospace,SFMono-Regular,Menlo,monospace}
</style>
<main>
  <h1>Benchmark results — interactive dashboard</h1>
  <p class="lede">Hover any chart for exact values. Generated __GEN__ from the live results trees by
    <code>tools/build_results_dashboard.py</code>; self-contained (no external assets). Front door:
    <a href="index.html">index.html</a> · standings: <a href="docs/leaderboard.md">leaderboard</a>.</p>

  <h2>1 · Engine width ladder — aggregate tok/s vs concurrency width</h2>
  <p class="desc">The flagship chart. Flash-Next IQ3_S across splash 1.7.4→1.7.7, and Qwen4-35B-A3B
    (34b expanded). Same harness, same widths (1–32); Qwen4 lifts w1 +55% and the plateau ~2×.</p>
  <div class="panel">
    <div class="controls" id="ladder-controls"></div>
    <svg id="ladder" viewBox="0 0 880 340" role="img" aria-label="Line chart of aggregate tokens per second versus concurrency width for five engine eras: Flash-Next IQ3_S on splash 1.7.4 through 1.7.7 and Qwen4-35B-A3B on 1.7.7. Flash-Next rises from about 320 at width 1 to plateaus near 700 to 880; Qwen4 rises from 559 at width 1 to a 1593 peak at width 12 and holds near 1550 to 32."></svg>
    <div class="legend" id="ladder-legend"></div>
    <div class="note">Medians across ladder rounds per width. Qwen4's documented no-trip extends past
      this chart to width 60 (1.25× the resident KV budget, ceiling censored at queue-64) — see §2.</div>
  </div>

  <h2>2 · KV budget multiplier — where each era tripped</h2>
  <p class="desc">Peak KV volume as a multiple of the resident budget at the trip point. Qwen4's
    18×-larger arena never tripped inside the queue-64 load; Flash-Next tripped at 13.8–15.6×.</p>
  <div class="panel">
    <svg id="kv" viewBox="0 0 880 260" role="img" aria-label="Bar chart of the KV budget multiplier at trip: Flash-Next 1.7.5 tripped at 14.2 times budget at width 40, 1.7.6 clean to 15.62 times, 1.7.7 tripped at 13.77 times width 36, and Qwen4 1.7.7 did not trip through width 60 at 1.25 times budget."></svg>
    <div class="note" id="kv-note"></div>
  </div>

  <h2>3 · Agentic wave walls — median seconds per task family</h2>
  <p class="desc">Five Qwen4 waves (34a discovery → 36a first 1.7.8 + external-tier). 35b (greedy
    Arm B) is the ~60%-slower outlier; 36a returns to band. Hover a bar for the wave/family median + trial count.</p>
  <div class="panel">
    <svg id="walls" viewBox="0 0 880 320" role="img" aria-label="Grouped bar chart of median wall seconds per task family across waves 34a, 34b, 35a, 35b and 36a. Most families sit between 90 and 400 seconds; the 35b greedy wave is consistently the tallest group."></svg>
    <div class="legend" id="walls-legend"></div>
  </div>

  <h2>4 · Wave grader pass history</h2>
  <p class="desc">Outcome-verified passes per wave (n=21). 35a's single miss (T3r2 genuine trap) is the only non-clean row in the Qwen4 series.</p>
  <div class="panel">
    <svg id="grader" viewBox="0 0 880 220" role="img" aria-label="Bar chart of grader passes out of 21 per wave: 34a 21, 34b 21, 35a 20, 35b 21, 36a 21."></svg>
  </div>

  <h2>5 · BFCL v4 — category accuracy</h2>
  <p class="desc">Top: the Qwen4 era (25a vs 36a), directly comparable — composite 39.24% → 39.38%
    (a tie inside the ±1 band). Bottom: the Flash-Next-era rows (23a/24a) are a
    <b>different-era reference, never compared against the Qwen4 runs</b> (standing rule).</p>
  <div class="panel">
    <div class="controls"><b style="font-size:.82rem">Qwen4 era</b></div>
    <svg id="bfcl-q4" viewBox="0 0 880 560" role="img" aria-label="Horizontal bar chart of BFCL category accuracy for 25a versus 36a across 21 categories; most categories land within a few points of each other."></svg>
    <div class="legend" id="bfcl-q4-legend"></div>
  </div>
  <div class="panel">
    <div class="controls"><b style="font-size:.82rem">Flash-Next era (reference only)</b></div>
    <svg id="bfcl-fn" viewBox="0 0 880 300" role="img" aria-label="Bar chart of overall BFCL accuracy for Flash-Next-era runs 23a at 40.85 percent and 24a at 40.12 percent."></svg>
  </div>

  <h2>6 · tau²-bench</h2>
  <p class="desc">Two declared instruments — <b>never merged</b>. Left: the 2.x baseline established at
    36a (v2.0.0, en, 3 trials, local self-judge). Right: the frozen 1.x pooled pass^1 history
    (series 30c→35b, closed). 2.x scores are NOT comparable to 1.x.</p>
  <div class="panel">
    <div class="controls"><b style="font-size:.82rem">2.x baseline (36a)</b> — pass^1 / pass^2 / pass^3 by domain</div>
    <svg id="tau2-2x" viewBox="0 0 880 280" role="img" aria-label="Grouped bar chart of tau2 2.x baseline pass rates by domain: airline pass^1 0.813, retail 0.775, telecom 0.913, each with lower pass^2 and pass^3."></svg>
    <div class="legend" id="tau2-2x-legend"></div>
  </div>
  <div class="panel">
    <div class="controls"><b style="font-size:.82rem">1.x frozen history</b> — pooled pass^1 (series closed at 35b)</div>
    <svg id="tau2-1x" viewBox="0 0 880 220" role="img" aria-label="Line chart of frozen 1.x pooled pass^1 across waves 30c 0.850, 33a 0.852, 34a 0.857, 35a 0.873, 35b 0.867."></svg>
  </div>

  <h2>7 · hermes tool-loop gate — pass rate history</h2>
  <p class="desc">Defaults (temp 0.6) and greedy (temp 0) passes per wave, harness-pinned. Hover for
    the fail-task set. Stable core {06_chain_search_read, 17_mkdir_then_write} fails across the Qwen4 series.</p>
  <div class="panel">
    <svg id="hermes" viewBox="0 0 880 260" role="img" aria-label="Grouped bar chart of hermes gate pass rate per wave for defaults and greedy passes across waves 33a to 36a, mostly between 0.75 and 0.90."></svg>
    <div class="legend" id="hermes-legend"></div>
  </div>

  <p class="note">Data sources: <code>bench/splash-concurrency/results/*-ladder*/ladder_kv.jsonl</code>,
    <code>bench/resolve-agentic/results/agbench-*/wave_results.json</code>,
    <code>bench/bfcl/results-bfcl-*.json</code>, <code>bench/tool-loop-gate/results/*/gate-*.json</code>;
    tau² scores are the published constants from RECORD-agbench-36a + the suite doc (the 2.x summarize
    path needs the v2 tree). Regenerate after new waves land.</p>
</main>
<div id="tip"></div>
<script>
const DATA = __DATA__;
const NS = "http://www.w3.org/2000/svg";
const tip = document.getElementById("tip");
function el(t, at){ const e = document.createElementNS(NS, t); for (const k in at) e.setAttribute(k, at[k]); return e; }
function cssv(n){ return getComputedStyle(document.documentElement).getPropertyValue(n).trim(); }
function showTip(html, x, y){ tip.innerHTML = html; tip.style.opacity = 1;
  const pad = 14; let tx = x + pad, ty = y + pad;
  const r = tip.getBoundingClientRect();
  if (tx + r.width > innerWidth) tx = x - r.width - pad;
  if (ty + r.height > innerHeight) ty = y - r.height - pad;
  tip.style.left = tx + "px"; tip.style.top = ty + "px"; }
function hideTip(){ tip.style.opacity = 0; }

// ---- generic line chart with hover (nearest x index) ----
function lineChart(id, cfg){
  const svg = document.getElementById(id); if (!svg) return;
  const W = +svg.getAttribute("viewBox").split(" ")[2], H = +svg.getAttribute("viewBox").split(" ")[3];
  const mL=52,mR=16,mT=16,mB=40, plotW=W-mL-mR, plotH=H-mT-mB;
  const xs = cfg.xs; // numeric x positions (shared)
  const yMax = cfg.yMax, xMin = Math.min(...xs), xMax = Math.max(...xs);
  const X = v => mL + ((v - xMin) / (xMax - xMin)) * plotW;
  const Y = v => mT + plotH - (v / yMax) * plotH;
  svg.innerHTML = "";
  for (let v = 0; v <= yMax; v += cfg.yStep){
    svg.appendChild(el("line",{x1:mL,x2:W-mR,y1:Y(v),y2:Y(v),class:"grid"}));
    const t = el("text",{x:mL-8,y:Y(v)+4,"text-anchor":"end",class:"tick"}); t.textContent = v; svg.appendChild(t);
  }
  svg.appendChild(el("line",{x1:mL,x2:W-mR,y1:Y(0),y2:Y(0),class:"axis"}));
  (cfg.xTicks||xs).forEach(v=>{ const t=el("text",{x:X(v),y:H-16,"text-anchor":"middle",class:"tick"}); t.textContent=cfg.xLabel?cfg.xLabel(v):v; svg.appendChild(t); });
  const ax = el("text",{x:(mL+W-mR)/2,y:H-2,"text-anchor":"middle",class:"axname"}); ax.textContent=cfg.xName||""; svg.appendChild(ax);
  const ay = el("text",{x:12,y:(mT+H-mB)/2,"text-anchor":"middle",class:"axname",transform:`rotate(-90 12 ${(mT+H-mB)/2})`}); ay.textContent=cfg.yName||""; svg.appendChild(ay);
  // series
  cfg.series.forEach(s=>{
    const pts = s.points.filter(p=>p[1]!=null);
    if (!pts.length) return;
    const at = {fill:"none",stroke:s.color,"stroke-width":s.width||2.2,"stroke-linejoin":"round","stroke-linecap":"round"};
    if (s.dash) at["stroke-dasharray"]=s.dash;
    svg.appendChild(el("polyline",Object.assign({points:pts.map(p=>X(p[0])+","+Y(p[1])).join(" ")},at)));
    pts.forEach(p=>svg.appendChild(el("circle",{cx:X(p[0]),cy:Y(p[1]),r:3,fill:s.color,stroke:"var(--panel)","stroke-width":1.6})));
  });
  // annotations
  (cfg.annotations||[]).forEach(a=>{ const t=el("text",{x:X(a.x)+6,y:Y(a.y)-8,"font-size":"11",fill:a.color||"var(--accent)"}); t.textContent=a.text; svg.appendChild(t); });
  // hover guide + tooltip
  const guide = el("line",{x1:0,x2:0,y1:mT,y2:mT+plotH,stroke:"var(--mut)","stroke-width":1,"stroke-dasharray":"3 3",opacity:0});
  svg.appendChild(guide);
  const overlay = el("rect",{x:mL,y:mT,width:plotW,height:plotH,fill:"transparent"});
  svg.appendChild(overlay);
  overlay.addEventListener("mousemove", ev=>{
    const rect = svg.getBoundingClientRect();
    const sx = (ev.clientX - rect.left) * (W / rect.width);
    // nearest x in xs
    let best = xs[0], bd = Infinity;
    xs.forEach(v=>{ const d=Math.abs(X(v)-sx); if(d<bd){bd=d;best=v;} });
    guide.setAttribute("x1",X(best)); guide.setAttribute("x2",X(best)); guide.setAttribute("opacity",0.6);
    let html = `<b>${cfg.xTip||"width"} ${cfg.xLabel?cfg.xLabel(best):best}</b>`;
    cfg.series.forEach(s=>{ const p=s.points.find(q=>q[0]===best); if(p&&p[1]!=null) html+=`<br>${s.label}: <b>${p[1]}</b>${cfg.unit||""}`; });
    showTip(html, ev.clientX, ev.clientY);
  });
  overlay.addEventListener("mouseleave", ()=>{ guide.setAttribute("opacity",0); hideTip(); });
}

// ---- generic grouped/vertical bar chart with hover ----
function barChart(id, cfg){
  const svg = document.getElementById(id); if (!svg) return;
  const W=+svg.getAttribute("viewBox").split(" ")[2], H=+svg.getAttribute("viewBox").split(" ")[3];
  const mL=52,mR=16,mT=16,mB=44, plotW=W-mL-mR, plotH=H-mT-mB;
  const groups = cfg.groups, nS = cfg.series.length;
  const yMax = cfg.yMax;
  const Y = v => mT + plotH - (v/yMax)*plotH;
  const gw = plotW / groups.length;
  const bw = Math.min(cfg.barWidth||26, (gw*0.7)/nS);
  svg.innerHTML="";
  for (let v=0; v<=yMax; v+=cfg.yStep){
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
      const r = el("rect",{x:x,y:Y(v),width:bw-2,height:Math.max(0,Y(0)-Y(v)),fill:cfg.series[si].color,rx:2});
      r.addEventListener("mousemove",ev=>showTip(cfg.tooltip?cfg.tooltip(gi,si,v):`<b>${g.label}</b> · ${cfg.series[si].label}: <b>${v}</b>${cfg.unit||""}`,ev.clientX,ev.clientY));
      r.addEventListener("mouseleave",hideTip);
      svg.appendChild(r);
    });
  });
  const ax=el("text",{x:(mL+W-mR)/2,y:H-2,"text-anchor":"middle",class:"axname"}); ax.textContent=cfg.xName||""; svg.appendChild(ax);
  const ay=el("text",{x:12,y:(mT+H-mB)/2,"text-anchor":"middle",class:"axname",transform:`rotate(-90 12 ${(mT+H-mB)/2})`}); ay.textContent=cfg.yName||""; svg.appendChild(ay);
}

// ---- horizontal bar chart (BFCL categories) with hover ----
function hBarChart(id, cfg){
  const svg=document.getElementById(id); if(!svg) return;
  const W=+svg.getAttribute("viewBox").split(" ")[2], H=+svg.getAttribute("viewBox").split(" ")[3];
  const mL=190,mR=40,mT=14,mB=30, plotW=W-mL-mR, plotH=H-mT-mB;
  const cats=cfg.cats, nS=cfg.series.length;
  const xMax=cfg.xMax||100;
  const X=v=>mL+(v/xMax)*plotW;
  const rh=plotH/cats.length, bh=Math.min(13,(rh*0.7)/nS);
  svg.innerHTML="";
  for(let v=0;v<=xMax;v+=20){ svg.appendChild(el("line",{x1:X(v),x2:X(v),y1:mT,y2:mT+plotH,class:"grid"}));
    const t=el("text",{x:X(v),y:H-12,"text-anchor":"middle",class:"tick"}); t.textContent=v; svg.appendChild(t); }
  cats.forEach((c,ci)=>{
    const cy=mT+ci*rh+rh/2;
    const t=el("text",{x:mL-8,y:cy+3,"text-anchor":"end",class:"tick","font-size":"10"}); t.textContent=c; svg.appendChild(t);
    cfg.values[ci].forEach((v,si)=>{
      if(v==null)return;
      const y=cy-(nS*bh)/2+si*bh;
      const r=el("rect",{x:mL,y:y,width:Math.max(0,X(v)-mL),height:bh-1.5,fill:cfg.series[si].color,rx:2});
      r.addEventListener("mousemove",ev=>showTip(`<b>${c}</b><br>${cfg.series[si].label}: <b>${v}%</b>`,ev.clientX,ev.clientY));
      r.addEventListener("mouseleave",hideTip);
      svg.appendChild(r);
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

// ================= build each chart =================
const A = cssv("--accent"), S2 = cssv("--s2"), S3 = cssv("--s3"), MUT = cssv("--mut");
const ladderColors = [MUT, S3, S2, "#4a7fb5", A]; // 1.7.4,1.7.5,1.7.6,1.7.7, Qwen4(accent)

// --- 1 ladder ---
(function(){
  const ser = DATA.ladder.map((s,i)=>({label:s.label, color:ladderColors[i%ladderColors.length],
    width:(i===DATA.ladder.length-1?3:1.8), dash:(i===DATA.ladder.length-1?null:""),
    points:s.widths.map((w,j)=>[w, s.tok_s[j]])}));
  const allW = [...new Set(DATA.ladder.flatMap(s=>s.widths))].sort((a,b)=>a-b);
  const yMax = Math.ceil(Math.max(...DATA.ladder.flatMap(s=>s.tok_s))/100)*100;
  function draw(visible){
    const s2 = ser.filter((_,i)=>visible.has(i));
    lineChart("ladder",{xs:allW,series:s2,yMax:yMax,yStep:200,xName:"concurrency width →",yName:"aggregate tok/s",unit:" tok/s",
      annotations:[{x:12,y:1593.6,text:"Qwen4 · 1593.6 peak",color:A}]});
    legend("ladder-legend", s2);
  }
  const ctr=document.getElementById("ladder-controls");
  const allBtn=document.createElement("button"); allBtn.textContent="all eras"; allBtn.className="on";
  ctr.appendChild(allBtn);
  const state=new Set(ser.map((_,i)=>i));
  ser.forEach((s,i)=>{ const b=document.createElement("button"); b.textContent=s.label; b.className="on";
    b.addEventListener("click",()=>{ if(state.has(i)){state.delete(i);b.className="";}else{state.add(i);b.className="on";} draw(state); });
    ctr.appendChild(b); });
  allBtn.addEventListener("click",()=>{ ser.forEach((_,i)=>state.add(i)); [...ctr.querySelectorAll("button")].forEach(b=>b.className="on"); draw(state); });
  draw(state);
})();

// --- 2 KV multiplier ---
(function(){
  const d=DATA.kv;
  barChart("kv",{groups:d.map(x=>({label:x.era,sub:"w"+x.trip_width,values:[x.trip_x]})),
    series:[{label:"× resident KV budget at trip",color:A}], yMax:16,yStep:2,xName:"",yName:"× KV budget",unit:"×",
    tooltip:(gi,si,v)=>`<b>${d[gi].era}</b><br>trip ${v}× budget @ width ${d[gi].trip_width}<br><span style="color:var(--mut)">${d[gi].note}</span>`});
  document.getElementById("kv-note").textContent =
    "Qwen4 never tripped inside the queue-64 load (1.25× at w60); the documented Flash-Next trips are 1.7.5 w40=14.2×, 1.7.6 clean to 15.62×, 1.7.7 w36=13.77×.";
})();

// --- 3 wave walls ---
(function(){
  const waves=Object.keys(DATA.waves).sort();
  const fams=["T1","T2","T3","T7","T8","F1","F2"];
  const med=(arr)=>{const v=arr.map(t=>t.wall_s).filter(x=>typeof x==="number").sort((a,b)=>a-b);return v.length?Math.round(v[Math.floor(v.length/2)]):null;};
  const cnt=(arr)=>arr.length;
  const waveColors=[MUT,"#4a7fb5",S3,S2,A];
  const groups=fams.map(f=>({label:f,values:waves.map(w=>{const a=(DATA.waves[w]||{})[f]||[];return med(a);})}));
  barChart("walls",{groups:groups,series:waves.map((w,i)=>({label:w,color:waveColors[i%waveColors.length]})),
    yMax:600,yStep:150,xName:"task family",yName:"median wall (s)",unit:" s",
    tooltip:(gi,si,v)=>`<b>${fams[gi]} · ${waves[si]}</b><br>median wall <b>${v} s</b><br><span style="color:var(--mut)">${cnt((DATA.waves[waves[si]]||{})[fams[gi]]||[])} trials</span>`});
  legend("walls-legend", waves.map((w,i)=>({label:w,color:waveColors[i%waveColors.length]})));
})();

// --- 4 grader ---
(function(){
  const d=DATA.grader;
  barChart("grader",{groups:d.map(g=>({label:g.wave,values:[g.pass]})),series:[{label:"passes / 21",color:A}],
    yMax:22,yStep:5,xName:"wave",yName:"passes",unit:" / 21",
    tooltip:(gi,si,v)=>`<b>${d[gi].wave}</b><br>${v}/21 passed<br><span style="color:var(--mut)">${d[gi].note}</span>`});
})();

// --- 5 BFCL ---
(function(){
  const q4=DATA.bfcl["25a"], q4b=DATA.bfcl["36a"];
  if(q4&&q4b){
    const cats=Object.keys(q4.categories);
    hBarChart("bfcl-q4",{cats:cats,series:[{label:"25a",color:S2},{label:"36a",color:A}],
      values:cats.map(c=>[q4.categories[c], q4b.categories[c]]), xMax:100, xName:"accuracy %"});
    legend("bfcl-q4-legend",[{label:"25a (1.7.7)",color:S2},{label:"36a (1.7.8)",color:A}]);
  }
  const fn=DATA.bfcl["23a"], fn2=DATA.bfcl["24a"];
  if(fn||fn2){
    const gs=[]; if(fn)gs.push({label:"23a",values:[parseFloat(fn.overall)]}); if(fn2)gs.push({label:"24a",values:[parseFloat(fn2.overall)]});
    // render as a simple two-bar overall chart
    barChart("bfcl-fn",{groups:[{label:"23a",values:[parseFloat(fn?fn.overall:0)]},{label:"24a",values:[parseFloat(fn2?fn2.overall:0)]}],
      series:[{label:"overall %",color:MUT}],yMax:50,yStep:10,xName:"Flash-Next-era run",yName:"overall %",unit:"%",
      tooltip:(gi,si,v)=>`<b>${gi===0?"23a":"24a"}</b><br>overall <b>${v}%</b><br><span style="color:var(--mut)">different era — reference only</span>`});
  }
})();

// --- 6 tau2 ---
(function(){
  const b=DATA.tau2["2x_baseline_36a"];
  const doms=["airline","retail","telecom"];
  barChart("tau2-2x",{groups:doms.map(dm=>({label:dm,sub:b[dm].tasks+"t/"+b[dm].sims+"s",values:[b[dm].pass1,b[dm].pass2,b[dm].pass3]})),
    series:[{label:"pass^1",color:A},{label:"pass^2",color:S2},{label:"pass^3",color:S3}],yMax:1,yStep:0.2,
    xName:"domain",yName:"pass rate",unit:"",yFmt:v=>v.toFixed(1),
    tooltip:(gi,si,v)=>`<b>${doms[gi]} · ${["pass^1","pass^2","pass^3"][si]}</b><br>${v.toFixed(4)}<br><span style="color:var(--mut)">${b[doms[gi]].tasks} tasks × 3 = ${b[doms[gi]].sims} sims</span>`});
  legend("tau2-2x-legend",[{label:"pass^1",color:A},{label:"pass^2",color:S2},{label:"pass^3",color:S3}]);
  const h=DATA.tau2["1x_frozen_pooled"];
  lineChart("tau2-1x",{xs:h.map((_,i)=>i),series:[{label:"pooled pass^1",color:MUT,width:2.4,points:h.map((x,i)=>[i,x.pass1])}],
    yMax:1,yStep:0.1,yName:"pass^1",xName:"wave (frozen 1.x series)",xLabel:i=>h[i]?h[i].wave:i,xTip:"wave",unit:"",
    annotations:[]});
  // re-label x ticks for tau2-1x (wave names)
})();

// --- 7 hermes ---
(function(){
  const hs=DATA.hermes;
  const waves=[...new Set(hs.map(h=>h.wave))];
  const kinds=["defaults","greedy"];
  const get=(w,k)=>{const e=hs.find(h=>h.wave===w&&h.pass_kind===k);return e?e.pass_rate:null;};
  const failsOf=(w,k)=>{const e=hs.find(h=>h.wave===w&&h.pass_kind===k);return e?e.fails:[];};
  barChart("hermes",{groups:waves.map(w=>({label:w,values:kinds.map(k=>get(w,k))})),
    series:[{label:"defaults (0.6)",color:S2},{label:"greedy (0)",color:A}],yMax:1,yStep:0.2,yName:"pass rate",
    yFmt:v=>v.toFixed(1),
    tooltip:(gi,si,v)=>`<b>${waves[gi]} · ${kinds[si]}</b><br>pass rate <b>${(v*100).toFixed(0)}%</b><br><span style="color:var(--mut)">fails: ${failsOf(waves[gi],kinds[si]).join(", ")||"none"}</span>`});
  legend("hermes-legend",[{label:"defaults (temp 0.6)",color:S2},{label:"greedy (temp 0)",color:A}]);
})();
</script>
"""


def write_dashboard(data, out_path):
    import datetime
    html = (TEMPLATE
            .replace("__DATA__", json.dumps(data, separators=(",", ":")))
            .replace("__GEN__", datetime.date.today().isoformat()))
    pathlib.Path(out_path).write_text(html)
    return len(html)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dump", action="store_true", help="print extracted data, do not write HTML")
    ap.add_argument("--out", default=str(ROOT / "dashboard.html"))
    a = ap.parse_args()
    data = extract_all()
    if a.dump:
        print(json.dumps(data, indent=1))
    else:
        n = write_dashboard(data, a.out)
        print(f"wrote {a.out} ({n} bytes)")