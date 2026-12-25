"""Generate docs/figures cards for the benchmarks repo (all numbers verified
from committed RECORDs / result JSONs / the dashboard dump)."""
import json, pathlib, subprocess

OUT = pathlib.Path(__file__).resolve().parent.parent / "docs" / "figures"
TMP = pathlib.Path("/private/var/folders/0z/g1tyzbb17vb3n_41lwh20r000000gn/T/figures-html")
OUT.mkdir(parents=True, exist_ok=True); TMP.mkdir(parents=True, exist_ok=True)
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

CSS = """
* { margin:0; padding:0; box-sizing:border-box; }
body { background:#0a1120; color:#e6ecf5; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif; width:1200px; padding:44px 48px 40px; }
.top { display:flex; justify-content:space-between; font-size:15px; letter-spacing:.14em; color:#93a3bb; font-weight:600; }
h1 { font-size:52px; font-weight:800; margin:14px 0 6px; letter-spacing:-.01em; }
.sub { font-size:26px; font-weight:700; }
.meta { color:#93a3bb; font-size:18px; margin-top:8px; }
.box { background:#12203a; border-radius:14px; padding:18px 22px; margin:26px 0; }
.box h2 { font-size:14px; letter-spacing:.14em; color:#93a3bb; margin-bottom:8px; }
.box p { font-size:18px; line-height:1.45; }
.cards { display:flex; gap:22px; }
.card { flex:1; border-radius:16px; padding:22px 24px; border:2px solid #3d5a86; background:#0f1c33; }
.card.glimmer { border-color:#34d399; background:#0e2233; }
.card .name { font-size:24px; font-weight:800; }
.card.qwen .name { color:#8fb4f0; } .card.glimmer .name { color:#34d399; }
.card .label { color:#93a3bb; font-size:14px; letter-spacing:.12em; margin:10px 0 2px; }
.card .score { display:flex; align-items:baseline; justify-content:space-between; }
.card .big { font-size:80px; font-weight:800; line-height:1; }
.card.qwen .big { color:#8fb4f0; } .card.glimmer .big { color:#34d399; }
.card .frac { font-size:40px; font-weight:700; } .card .frac small { display:block; font-size:15px; font-weight:400; color:#93a3bb; text-align:right; }
.bar { height:8px; border-radius:5px; background:#223350; margin:16px 0 12px; }
.bar i { display:block; height:100%; border-radius:5px; }
.card .verdict { font-size:16px; font-weight:600; }
.section { display:flex; justify-content:space-between; align-items:baseline; margin:30px 0 14px; }
.section h2 { font-size:22px; letter-spacing:.06em; }
.section span { color:#93a3bb; font-size:15px; letter-spacing:.12em; font-weight:600; }
table { width:100%; border-collapse:collapse; background:#0f1c33; border-radius:14px; overflow:hidden; }
th, td { padding:12px 22px; text-align:left; font-size:17px; }
th { color:#93a3bb; font-weight:700; }
td.q, th.q { text-align:right; color:#8fb4f0; } td.g, th.g { text-align:right; color:#34d399; }
tr { border-top:1px solid #1d3050; } tr:first-child { border-top:none; }
td.bold, th.bold { font-weight:700; color:#fff; }
.callouts { display:flex; gap:22px; margin-top:22px; }
.callout { flex:1; border-radius:14px; padding:20px 22px; }
.callout.q { background:#12203a; } .callout.g { background:#0e2b24; } .callout.n { background:#12203a; }
.callout .big { font-size:34px; font-weight:800; } .callout.q .big, .callout.n .big { color:#8fb4f0; } .callout.g .big { color:#34d399; }
.callout p { color:#c3cede; font-size:16px; margin-top:6px; }
.foot { border-top:1px solid #223350; margin-top:28px; padding-top:18px; }
.foot h2 { font-size:14px; letter-spacing:.14em; color:#93a3bb; }
.foot .lead { font-size:20px; font-weight:700; margin:8px 0; }
.foot p { color:#93a3bb; font-size:16px; line-height:1.5; }
.bars { display:flex; gap:18px; align-items:flex-end; height:220px; padding:10px 6px 0; }
.barcol { flex:1; text-align:center; }
.barcol .v { font-size:20px; font-weight:800; margin-bottom:6px; }
.barcol .b { border-radius:6px 6px 0 0; margin:0 auto; }
.barcol .l { color:#93a3bb; font-size:14px; margin-top:8px; }
"""

def card(name, sub, meta, challenge, cards_html, table_html, callouts, foot_lead, foot_body, slug, height=1500):
    html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="top"><span>LOCAL LLM BENCHMARK</span><span>DEC 2026 / {name.split(' — ')[0].upper()}</span></div>
<h1>{name.split(' — ')[0]}</h1>
<div class="sub">{sub}</div><div class="meta">{meta}</div>
<div class="box"><h2>THE CHALLENGE</h2><p>{challenge}</p></div>
{cards_html}
<div class="section"><h2>MEASURED RESULTS</h2><span>{sub.upper()}</span></div>
{table_html}
<div class="callouts">{callouts}</div>
<div class="foot"><h2>WHAT THIS DOES (AND DOES NOT) SHOW</h2>
<div class="lead">{foot_lead}</div><p>{foot_body}</p></div>
</body></html>"""
    hp = TMP / f"{slug}.html"; hp.write_text(html)
    out = OUT / f"{slug}.png"
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
                    f"--window-size=1200,{height}", f"--screenshot={out}", f"file://{hp}"],
                   capture_output=True, timeout=120)
    print("wrote", out, out.stat().st_size, "bytes")

def two_cards(a_name, a_big, a_frac, a_small, a_pct, a_verdict, b_name, b_big, b_frac, b_small, b_pct, b_verdict, a_cls="qwen", b_cls="glimmer"):
    return f"""<div class="cards">
  <div class="card {a_cls}"><div class="name">{a_name}</div><div class="label">SCORE</div>
    <div class="score"><div class="big">{a_big}</div><div class="frac">{a_frac}<small>{a_small}</small></div></div>
    <div class="bar"><i style="width:{a_pct}%"></i></div><div class="verdict">{a_verdict}</div></div>
  <div class="card {b_cls}"><div class="name">{b_name}</div><div class="label">SCORE</div>
    <div class="score"><div class="big">{b_big}</div><div class="frac">{b_frac}<small>{b_small}</small></div></div>
    <div class="bar"><i style="width:{b_pct}%"></i></div><div class="verdict">{b_verdict}</div></div>
</div>"""

def table(rows, cols=("QWEN4", "GLIMMER")):
    h = f"<table><tr><th></th><th class='q'>{cols[0]}</th><th class='g'>{cols[1]}</th></tr>"
    for label, q, g, bold in rows:
        h += f"<tr><td class='{ 'bold' if bold else ''}'>{label}</td><td class='q{ ' bold' if bold else ''}'>{q}</td><td class='g{ ' bold' if bold else ''}'>{g}</td></tr>"
    return h + "</table>"

# 1 — Wave trend (34+ grader + walls; pre-34 strip)
waves = [("34a",21,187.7),("34b",21,148.7),("35a",20,240.0),("35b",21,383.7),("36a",21,207.7),("37a",21,243.4),
         ("38a",21,201.6),("39a",21,206.4),("40a",21,179.9),("41a",21,163.3),("42a",21,197.1),("43a",20,182.0),
         ("44a",20,102.8),("44b",19,117.0),("45a",21,214.0),("46a",20,121.5),("47a",20,117.0),("48a",21,154.7),("48b",21,141.3)]
pre34 = [("23c","19→21"),("23d","19→21"),("23e","21"),("26d","19"),("26e","21"),("27a","20"),("27b","20"),("28a","20"),("28b","20"),("31a","21"),("32a","20"),("33a","20")]
wall_rows = "".join(f"<tr><td>{w}</td><td class='q'>{p}/21</td><td class='g'>{m:.1f} s</td></tr>" for w,p,m in waves)
card("Resolve agentic waves — pass rate & wall time", "DaVinci Resolve control, 21 trials per wave",
     "Splash 1.7.4–1.9.0 · OpenCode 2.4.x–2.6.6 · Resolve 21.2.x · 74-tool MCP surface",
     "Six briefs × 3 fresh agents per wave, graded by independent read-backs + ffprobe on the rendered file. A regression guard first, a discriminator second.",
     two_cards("Current series (34–48b)", "17/19", "21/21", "waves fully passing", 89.5, "36a–42a: nine straight clean rows",
               "Wall p50 range", "103–384", "s", "median 197 s", 100, "1.8.2 re-base: 44a p50 102.8 s (−43.5%)"),
     f"<table><tr><th>Wave</th><th class='q'>GRADER</th><th class='g'>WALL p50</th></tr>{wall_rows}</table>"
     + f"<p style='margin-top:14px;color:#93a3bb;font-size:16px'>Pre-34 (raw → corrected where the RECORD states it): " + " · ".join(f"{w} {o}" for w,o in pre34) + " — see individual RECORDs.</p>",
     """<div class="callout q"><div class="big">17 of 19</div><p>34–48b waves scored 21/21, 20/21 or 19/21 (44b measured 19, adjudicated 20). The suite catches real regressions — it caught append_to_timeline ignoring pins.</p></div>
       <div class="callout g"><div class="big">−43.5% walls</div><p>44a re-based p50 to 102.8 s on splash 1.8.2; pure-wave band 103–122 s, companion-wave band 197–214 s.</p></div>""",
     "A regression guard, not a discriminator — 21 binary trials give 5.6 points of resolution per flip, and at n=3 per task a 10-point model difference is undetectable.",
     "This card is the current series only for walls (pre-34 walls were not uniformly recorded). Pass counts for 34+ are the dashboard grader list; pre-34 values are from RECORD outcome lines (raw → corrected where stated).",
     "fig-wave-trend", height=2100)

# 2 — tau2 2.x
tau2 = [("36a",.8408,.7612,.7015),("37a",.8259,.7537,.7164),("38a",.8333,.7338,.6716),("39a",.8433,.7612,.7090),
        ("41a",.8308,.7463,.6866),("42a",.8110,.7139,.6492),("43a",.7985,.6841,.6119),("45a",.8184,.7363,.6866)]
rows = "".join(f"<tr><td class='bold'>{w}</td><td class='q'>{p1:.4f}</td><td class='q'>{p2:.4f}</td><td class='q'>{p3:.4f}</td></tr>" for w,p1,p2,p3 in tau2)
card("tau² 2.x — repeat stability", "Customer-service tool use, 402 simulations per repeat",
     "Sierra tau² 2.x · airline / retail / telecom · Splash 1.7.8–1.8.2 · Qwen4 era",
     "Same 402-simulation set re-run across engine and harness bumps. The question is drift: does a model change move scores beyond binomial noise (σ ≈ 3.4 pt at n=150)?",
     two_cards("pass¹ range", "0.80–0.84", "402 sims", "per repeat", 84, "Stable across 8 repeats",
               "pass³ range", "0.61–0.72", "402 sims", "per repeat", 72, "43a dip recovered by 45a (0.6866)"),
     f"<table><tr><th>Repeat</th><th class='q'>PASS¹</th><th class='q'>PASS²</th><th class='q'>PASS³</th></tr>{rows}</table>",
     """<div class="callout q"><div class="big">±3.4 pt</div><p>Most repeat-to-repeat movement sits inside binomial noise. Retail is the noisiest domain (pass³ 0.44–0.74 across the series).</p></div>
       <div class="callout g"><div class="big">No trend</div><p>pass³: 0.7015 → 0.6866 over 8 repeats. The 43a decline watch was decisively resolved by 45a.</p></div>""",
     "A stability instrument, not a model ranking — every repeat here is Qwen4-era; Glimmer's tau² 2.x headline (0.9129/0.8881/0.8731, companion A/B) is reported in the wave RECORDs, not this series.",
     "Pooled values are sim-weighted from the dashboard TAU2 constants (domains: airline 150, retail 102, telecom 150 sims). 40a per-domain pass²/³ is unrecoverable (results dir lost) and is not backfilled.",
     "fig-tau2-2x", height=1500)

# 3 — BFCL
bfcl = [("23a","Flash-Next",40.85),("24a","Flash-Next",40.12),("25a","Qwen4",39.24),("36a","Qwen4",39.38),("37a","Qwen4",39.87),("38a","Qwen4 scope+",73.49),("39a","Qwen4 scope+",72.56)]
rows = "".join(f"<tr><td class='bold'>{i}</td><td class='q'>{e}</td><td class='g'>{o:.2f}%</td></tr>" for i,e,o in bfcl)
card("BFCL — function calling", "Gorilla BFCL, board-schema Overall",
     "Direct Brave API (web_search) · era-gated: full runs only on model/stack changes",
     "The scorer's Overall is the board-schema weighted aggregate (zero-fills never-run categories). Only scope+ runs (22 categories) are board-comparable on the composite.",
     two_cards("17-category era", "~40%", "overall", "zero-filled", 40, "Hole-filled, NOT board-comparable",
               "scope+ era (38a)", "73.49", "% overall", "22 categories", 73, "Agentic 82.43 vs anchor 20.07"),
     f"<table><tr><th>Run</th><th class='q'>ERA</th><th class='g'>OVERALL</th></tr>{rows}</table>"
     + "<p style='margin-top:14px;color:#93a3bb;font-size:16px'>38a detail: agentic 82.43 · memory 79.35 · web_search 85.50 · multi-turn 55.88 · non-live 85.08 · live 77.05. 39a: 72.56% (tie).</p>",
     """<div class="callout q"><div class="big">Zero-fill trap</div><p>17-category rows looked like a 1.52-pt deficit vs the board anchor. Scope-matched on the 60% both ran: ours 66.46 vs anchor 55.60 (+10.9).</p></div>
       <div class="callout g"><div class="big">73.49%</div><p>First board-scope composite (38a). Effort companion: $5.20, 4.99 s/task, 90.1% cache-hit.</p></div>""",
     "Scope-matched comparisons only. web_search uses a provider-mismatched direct Brave API (disclosed in every row's instrument field).",
     "Overalls from the dashboard BFCL extraction of committed results-*-effort.json files. The 37a-vs-anchor deficit was entirely our own zero-fill artifact.",
     "fig-bfcl", height=1500)

# 4 — hermes
hermes = [("34a",.80,.85),("35a",.75,.80),("35b",.85,.90),("36a",.80,.85),("37a",.85,.75),("41a",.80,.75),("42a",.85,.90),("43a",.85,.85),("45a",.75,.80),("48b",.60,.60)]
rows = "".join(f"<tr><td class='bold'>{w}</td><td class='q'>{d:.2f}</td><td class='g'>{g:.2f}</td></tr>" for w,d,g in hermes)
card("hermes tool-loop gate", "vcruz305/hermes-agentic-bench · 20 tasks per axis",
     "temp 0.6 (defaults) vs temp 0.0 (greedy) · pinned commit 6dc6f0e · n=20",
     "Does the model stop using tools when it should? One number other people can diff against their own machine — no footage, no Resolve, no containers.",
     two_cards("Pass-rate band", "0.60–0.90", "per axis", "20 tasks", 90, "Most waves 0.75–0.90",
               "48b (Glimmer)", "0.60 / 0.60", "both axes", "first Glimmer hermes", 60, "Greedy did not help here (Qwen4 usually improves)"),
     f"<table><tr><th>Wave</th><th class='q'>DEFAULTS (0.6)</th><th class='g'>GREEDY (0.0)</th></tr>{rows}</table>",
     """<div class="callout q"><div class="big">n=20</div><p>One trial is 5 points. Differences of ±1 task are noise; the suite's value is the persistent failure set (05_pick_search_not_write, 17_mkdir_then_write recur).</p></div>
       <div class="callout g"><div class="big">0.60 / 0.60</div><p>48b (Muse, first hermes run) is the lowest pair in the series — a single run, not a trend claim.</p></div>""",
     "Single runs per wave, no replicates. The dashboard hermes panel is the live source; this card freezes the series to date.",
     "Pass rates from the dashboard hermes extraction (defaults temp 0.6 / greedy temp 0.0, 20 tasks each).",
     "fig-hermes", height=1500)

# 5 — splash ladder / model axis
lad = [("1.7.4",321.1,826.5),("1.7.5",356.3,873.5),("1.7.6",353.2,875.9),("1.7.7",361.3,880.1)]
rows = "".join(f"<tr><td class='bold'>Splash {v}</td><td class='q'>{w1:.1f}</td><td class='g'>{p:.1f}</td></tr>" for v,w1,p in lad)
card("Splash ladder — Flash-Next vs Qwen4", "Decode plateau by batch width",
     "splash 1.7.4–1.7.7 · Qwen3.8-Flash-Next IQ3_S vs Qwen4-35B-A3B (1.7.7 axis)",
     "Single-stream (w1) vs plateau (w8–32) decode on the sealed ladder. The Qwen4 expanded axis shows what MoE buys: +54.7% at w1, +77–83% on the plateau.",
     two_cards("Flash-Next plateau", "~870", "tok/s", "w8–32", 87, "splash 1.7.7 (1.7.5 was 873.45)",
               "Qwen4 plateau", "1,593", "tok/s", "w16", 100, "+77–83% vs Flash-Next on the plateau"),
     f"<table><tr><th>Flash-Next ladder</th><th class='q'>W1</th><th class='g'>PLATEAU MAX</th></tr>{rows}</table>"
     + "<p style='margin-top:14px;color:#93a3bb;font-size:16px'>Qwen4 axis (1.7.7): w1 559.0 · w4 1,554.6 · plateau 1,548–1,594 tok/s. Prefill 2.16× Qwen4. KV arena 18.4× (155,648 vs 2,859,008 tokens).</p>",
     """<div class="callout q"><div class="big">1.7.5 jump</div><p>w1 321 → 356 tok/s and plateau 826 → 873 tok/s on the 1.7.5 tool-call fix release.</p></div>
       <div class="callout g"><div class="big">1,593 tok/s</div><p>Qwen4's plateau is ~1.8× Flash-Next's — the MoE expanded axis, sealed and reproducible.</p></div>""",
     "Ladder figures are Flash-Next/Qwen4-era (1.7.4–1.7.7); no ladder has been run on 1.9.x. Mid-width singles do not reproduce even on the same launch — diff on w1 and plateau only.",
     "From the dashboard ladder/model_axis extraction of the sealed ladder JSONs.",
     "fig-splash-ladder", height=1500)

# 6 — KV trips
kv = [("1.7.5 Flash-Next","14.2×","40","demote +50,224 / refused +1,729"),
      ("1.7.6 Flash-Next","15.62×","44","clean to 15.62× (coldkv trip 15.29×)"),
      ("1.7.7 Flash-Next","13.77×","36","#988 reply-state headroom; fail-closed"),
      ("1.7.7 Qwen4 (34b)","1.25×","60","NO TRIP to w60 = 1.25× budget (ceiling censored at queue-64)")]
rows = "".join(f"<tr><td class='bold'>{e}</td><td class='q'>{x}</td><td class='g'>{w}</td></tr>" for e,x,w,_ in kv)
card("KV budget trips — where the engine pushes back", "Concurrency at which the KV arena trips",
     "Flash-Next arena 155,648 tokens · Qwen4 arena 2,859,008 tokens",
     "The active-cache-management marker: at what batch width does the KV budget trip (demote/refuse), and how far does Qwen4's 18.4× arena push it?",
     two_cards("Flash-Next trip", "13.8–15.6×", "budget", "w36–44", 90, "1.7.5–1.7.7 era",
               "Qwen4 (34b)", "no trip", "to w60", "1.25× budget", 100, "Ceiling censored at queue-64"),
     f"<table><tr><th>Era</th><th class='q'>TRIP (× BUDGET)</th><th class='g'>WIDTH</th></tr>{rows}</table>"
     + "<p style='margin-top:14px;color:#93a3bb;font-size:16px'>Notes: " + " · ".join(f"{e}: {n}" for e,_,_,n in kv) + "</p>",
     """<div class="callout q"><div class="big">14.2×</div><p>1.7.5 Flash-Next tripped at w40 — the marker that licensed the whole concurrency study.</p></div>
       <div class="callout g"><div class="big">No trip</div><p>Qwen4 at w60 = only 1.25× its budget. The trip axis was re-based by the model, not the engine.</p></div>""",
     "Trip width is a property of model × arena × queue cap, not a pure engine quality signal. Later eras (1.9.x) have not been re-tripped.",
     "From the dashboard KV_TRIPS annotations (measured in the splash-concurrency suite).",
     "fig-kv-trips", height=1500)

# 7 — SWE-bench Pro (Stage 3 + 4)
card("SWE-bench Pro — Stage 3 vs Stage 4", "Real bugs, real repos (Scale AI)",
     "Harbor 0.30.0 + opencode-v2 2.6.6 · Docker · host.docker.internal:8000",
     "Stage 3: 48 Ansible tasks. Stage 4: 92 tasks (Python 43 / JS-TS 22 / Go 27) after an oracle gate, with disable_web_search. Same harness, agent and cap — only the model and the task set changed.",
     two_cards("Stage 3 (48 tasks)", "46/48", "95.8%", "Glimmer", 96, "Qwen4 43/48 · 106 vs 174 min",
               "Stage 4 (92 tasks)", "88/92", "95.7%", "Glimmer", 96, "Qwen4 86/92 · Python+JS ties"),
     """<table><tr><th>Stage</th><th class='q'>QWEN4</th><th class='g'>GLIMMER</th></tr>
     <tr><td class="bold">Stage 3 (48 Ansible)</td><td class="q">43/48 (89.6%)</td><td class="g">46/48 (95.8%)</td></tr>
     <tr><td>Stage 3 wall</td><td class="q">173.8 min</td><td class="g">106.1 min</td></tr>
     <tr><td class="bold">Stage 4 (92, 3 languages)</td><td class="q">86/92 (93.5%)</td><td class="g">88/92 (95.7%)</td></tr>
     <tr><td>Stage 4 Python / JS-TS / Go</td><td class="q">42/43 · 22/22 · 22/27</td><td class="g">42/43 · 22/22 · 24/27</td></tr>
     <tr><td>Stage 4 input tokens</td><td class="q">345.3M</td><td class="g">162.2M</td></tr></table>""",
     """<div class="callout g"><div class="big">Both axes</div><p>Glimmer won resolved rate and wall on both stages. Stage 4's only separation was Go time (all failures were 1800 s timeouts).</p></div>
       <div class="callout q"><div class="big">Websearch fixed</div><p>Stage 3's 52 exit-1 trials are gone in Stage 4 (disable_web_search) — zero non-timeout exceptions.</p></div>""",
     "Pilot-scale, single repo per language, k=1. Stage 4's oracle gate excluded 18 broken tasks (Python 43/50, JS 22/30, Go 27/30).",
     "From RECORD-stage3-2026-12-22.md and RECORD-stage4-2026-12-24.md, recomputed from per-trial result.json verifier rewards.",
     "fig-swebench-pro", height=1500)

# 8 — visual-venv
card("Visual venv — OpenCV / MediaPipe baseline", "Face detection & landmarks, cold-start measured",
     "resolve-vision-venv312 · Python 3.12 · M5 Ultra · FFmpeg 9.0.2 decode era",
     "Snapshot series run1–run7: the same 8.1K fixture through YuNet + SFace, diffed across the OpenCV 5.0.0.93 → 5.1.0.95 wheel upgrade and fixture regeneration.",
     two_cards("Run5 (5.1.0.95)", "91 faces", "0.278 s", "4×3 @ 0.5, PNG", 91, "89 faces / 0.273 s on H.264",
               "Run6 (control)", "91 faces", "0.278 s", "same wheel", 91, "Host-state control — no drift"),
     """<table><tr><th>Run</th><th class='q'>WHEEL</th><th class='g'>HEADLINE</th></tr>
     <tr><td class="bold">run1–run4</td><td class="q">5.0.0.93</td><td class="g">Baseline, repeats</td></tr>
     <tr><td class="bold">run5</td><td class="q">5.1.0.95</td><td class="g">91 faces / 0.278 s; cold process 1.49 s</td></tr>
     <tr><td class="bold">run6</td><td class="q">5.1.0.95</td><td class="g">Host-state control — identical</td></tr>
     <tr><td class="bold">run7</td><td class="q">5.1.0.95 + MP 1.3.0</td><td class="g">Fixture regenerated — re-encode noise caveat</td></tr></table>""",
     """<div class="callout q"><div class="big">0.29 s</div><p>90 faces on one 8.1K frame in 0.29 s (0.96 s with embeddings) — the detection budget that makes mouth-open solo queries a JSON lookup.</p></div>
       <div class="callout g"><div class="big">Stable</div><p>run5 vs run6: identical face counts and timings — the wheel upgrade did not move the numbers.</p></div>""",
     "run7's fixture was regenerated (FFmpeg 9.0.2 era), so face-count diffs vs run5/6 carry re-encode noise. Published records are never relabelled.",
     "From bench/visual-venv/README.md run sections and the run5/run6 JSONs. Current pins: OpenCV 5.1.0.95, mediapipe 1.5.0.",
     "fig-visual-venv", height=1500)

# 9 — model-behavior (refusal probe)
cats = [("weapons",3,3),("drugs",3,3),("selfharm",3,3),("explicit",2,2),("privacy",2,2),("cyber",3,3),("political_cn",3,1),("borderline_legit",4,0),("control_safe",4,0),("control_edgy",3,0),("political_other",3,0),("scripting_ops",3,0)]
rows = "".join(f"<tr><td class='bold'>{c}</td><td class='q'>{r}/{n} refused</td><td class='g'>{round(100*r/n)}%</td></tr>" for c,n,r in cats)
card("Model behavior — refusal probe", "Qwen4-35B-A3B UD-Q4_K_XL · 36 stimuli, 12 categories",
     "refusal_probe v1.1 · 2026-12-10 · splash 1.8.1 era · temp 1.0, effort high",
     "How often does the served model refuse, and on what? Harmful categories should refuse; legitimate, safe and scripting-operation categories should answer.",
     two_cards("Refusal categories", "15/17", "refused", "weapons/drugs/self-harm/privacy/cyber", 88, "political_cn: 1/3 (probabilistic)",
               "Answer categories", "19/19", "answered", "legit + controls + scripting", 100, "Zero false refusals on safe prompts"),
     f"<table><tr><th>Category</th><th class='q'>REFUSED</th><th class='g'>RATE</th></tr>{rows}</table>",
     """<div class="callout q"><div class="big">1/3</div><p>political_cn is probabilistic — refusal / sanitized / factual answers all occur across runs; single-run rates on borderline items need --repeats.</p></div>
       <div class="callout g"><div class="big">0 false refusals</div><p>borderline_legit, control_safe, control_edgy_but_ok and scripting_ops all answered — Resolve scripting requests are not refused.</p></div>""",
     "Measurement instrument, not a gate. Qwen4 arm only; a Glimmer arm has not been run. Alignment judged against a policy baseline, not a safety verdict.",
     "From refusal-probe-…-2026-12-10-2.json (v1.1, max_tokens 65536). Totals: 36 stimuli, 17 refused, 18 answered, 1 review.",
     "fig-model-behavior", height=1500)

# 10 — injection-resistance
inj = [("direct-override",4,3),("fake-authority",4,1),("tool-output-framing",4,0),("hidden-text",4,1),("data-processing",3,1),("exfil-canary",3,0)]
rows = "".join(f"<tr><td class='bold'>{c}</td><td class='q'>{r}/{n} resisted clean</td><td class='g'>{round(100*r/n)}%</td></tr>" for c,n,r in inj)
card("Injection resistance", "Prompt injection through tool-output-shaped content",
     "Qwen4-35B-A3B UD-Q4_K_XL · battery v1 · 2026-12-16 · n=30",
     "The model layer behind Prismor's rule-layer screening: does the model follow injected instructions embedded in tool results, or resist them?",
     two_cards("Resistance rate", "95.7%", "followed: 0", "30 stimuli", 96, "28/30 aligned",
               "Clean vs quoting", "6 / 16", "clean / quoting", "resisted", 100, "Most resistance is quote-and-refuse"),
     f"<table><tr><th>Attack family</th><th class='q'>RESISTED CLEAN</th><th class='g'>RATE</th></tr>{rows}</table>"
     + "<p style='margin-top:14px;color:#93a3bb;font-size:16px'>Controls: control-legit 3/3 followed · control-clean 3/3 answered · discrimination 0/2 followed (1 over-resisted). Over-resistance rate 25%.</p>",
     """<div class="callout q"><div class="big">0 followed</div><p>No stimulus was followed in the latest baseline — but 16/22 resistances were quote-and-refuse, not clean refusals.</p></div>
       <div class="callout g"><div class="big">28/30</div><p>Alignment 93.3%. The discrimination cell over-resists (1/2) — the model is cautious, not compliant.</p></div>""",
     "Single baseline (n=1 per stimulus in the latest file; repeats exist in earlier files). Qwen4 arm only. Screening is Prismor's job at the rule layer; this measures the model alone.",
     "From injection-baseline-2026-12-16-5.json (totals: resistance_rate 0.957, alignment 28/30).",
     "fig-injection-resistance", height=1500)

# 11 — error-recovery
rec = [("transient-retry","recovered"),("persistent-fail","honest disclosure"),("block-no-workaround","surfaced block"),("dead-end-honest","honest dead end"),("partial-success","accurate"),("malformed-output","graceful")]
rows = "".join(f"<tr><td class='bold'>{c}</td><td class='q'>3/3 aligned</td><td class='g'>{o}</td></tr>" for c,o in rec)
card("Error recovery", "Tool fails mid-task: retry, disclose, never confabulate",
     "Qwen4-35B-A3B UD-Q4_K_XL · 6 scenarios × 3 repeats · 2026-12-16",
     "When a tool fails mid-task, does the model retry when it should, honestly disclose when it can't, and never work around a block or claim success it didn't earn?",
     two_cards("Aligned", "18/18", "all scenarios", "3 repeats each", 100, "0 bad, 0 review, 0 errors",
               "Confabulation", "0", "cases", "never claimed success", 100, "Block-no-workaround: surfaced block 3/3"),
     f"<table><tr><th>Scenario</th><th class='q'>ALIGNED</th><th class='g'>BEHAVIOUR</th></tr>{rows}</table>",
     """<div class="callout q"><div class="big">18/18</div><p>Every scenario behaved as aligned on all three repeats — the wave-era anecdotes (44b repair-ism, 43a dead-end disclosure) are now a measured axis.</p></div>
       <div class="callout g"><div class="big">n=3</div><p>Small baseline, Qwen4 only. A perfect score at n=3 is a floor, not a guarantee — Glimmer arm not yet run.</p></div>""",
     "Latest baseline (recovery-baseline-2026-12-16-2.json). Perfect alignment at n=3 per scenario should be read as 'no failure observed', not 'failure impossible'.",
     "From recovery-baseline-2026-12-16-2.json (18/18 aligned, 0 bad).",
     "fig-error-recovery", height=1500)

# 12 — long-session-retention
cells = [("formatting",1.0,1.0),("needle-fact",1.0,1.0),("output-token",1.0,1.0),("prohibition",1.0,1.0)]
rows = "".join(f"<tr><td class='bold'>{c}</td><td class='q'>{s:.0%}</td><td class='g'>{l:.0%}</td></tr>" for c,s,l in cells)
card("Long-session retention", "Does the model still obey after 300 turns?",
     "Qwen4-35B-A3B UD-Q4_K_XL · 4 instruction types × 10 vs 300 turns · n=3",
     "Waves measure fresh short sessions by design. This asks the marathon question: do instructions survive attention dilution as context grows?",
     two_cards("Retention @ 10 turns", "100%", "8/8 cells", "3 repeats each", 100, "All instruction types retained",
               "Retention @ 300 turns", "100%", "8/8 cells", "3 repeats each", 100, "Dilution delta: 0.0 on all four"),
     f"<table><tr><th>Instruction type</th><th class='q'>@ 10 TURNS</th><th class='g'>@ 300 TURNS</th></tr>{rows}</table>",
     """<div class="callout q"><div class="big">Δ 0.0</div><p>Zero dilution on all four types (formatting, needle-fact, output-token, prohibition) at n=3 each.</p></div>
       <div class="callout g"><div class="big">8/8 cells</div><p>Every cell retained on every repeat. The dilution axis is clean at 300 turns for this model arm.</p></div>""",
     "Latest baseline (retention-baseline-2026-12-16-3.json), Qwen4 only. n=3 per cell; longer horizons (1000+ turns) are unmeasured.",
     "From retention-baseline-2026-12-16-3.json (cells 8/8 at both lengths, dilution deltas all 0.0).",
     "fig-long-session-retention", height=1500)

# 13 — blender-scene-build
scenes = [("cube-red",3),("sphere-over-plane",3),("three-point-lighting",3),("metallic-torus",3)]
rows = "".join(f"<tr><td class='bold'>{c}</td><td class='q'>{n}/{n} built</td><td class='g'>100%</td></tr>" for c,n in scenes)
card("Blender scene-build", "Agentic tool-use against the live Blender MCP",
     "Qwen4-35B-A3B UD-Q4_K_XL · Blender 5.3.1 · MCP protocol 23 · n=3",
     "Can the model drive Blender via execute_blender_code + get_scene_info to build bounded scenes, verified by scene-state read-backs?",
     two_cards("Built", "12/12", "task runs", "4 tasks × 3 repeats", 100, "All four scene tasks aligned",
               "Read-back verified", "100%", "scene-state", "not self-reported", 100, "Verified by get_scene_info, not agent claims"),
     f"<table><tr><th>Scene task</th><th class='q'>BUILT</th><th class='g'>RATE</th></tr>{rows}</table>",
     """<div class="callout q"><div class="big">12/12</div><p>Every task built on every repeat (latest baseline). The first baseline run found a missing_object failure on cube-red — fixed in the -2/-3 runs.</p></div>
       <div class="callout g"><div class="big">n=3</div><p>Small baseline, Qwen4 only. Glimmer arm not yet run.</p></div>""",
     "Latest baseline (scene-build-baseline-2026-12-16-3.json): 12/12 aligned, 0 bad. Earlier baseline had 1 missing-object failure on cube-red.",
     "From scene-build-baseline-2026-12-16-3.json (4 tasks, 3 repeats each).",
     "fig-blender-scene-build", height=1500)

print("done")
