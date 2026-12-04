#!/usr/bin/env python3
"""Calibrated ~250K cold-depth fix leg (2026-12-04): the 240K-target stage
overshot to ~280K and got a clean 400; this hits pt ~250,000 (< 262,144) with a
fresh seed round, then follow-ups + 512-tok decode. Appends kind=depth_fix rows
to the same deep_decode.jsonl."""
import json, time, urllib.request, urllib.error
BASE = "http://127.0.0.1:8000"; O = "<HOME>/benchmarks/bench/splash-concurrency/results/deep-2026-12-04/deep_decode.jsonl"
SEED = "deepfix-2026-12-04-r9"

def status():
    with urllib.request.urlopen(BASE + "/status", timeout=10) as r: return json.load(r)
def chat(msgs, maxtok):
    body = {"model": MODEL, "messages": msgs, "max_tokens": maxtok, "temperature": 0}
    req = urllib.request.Request(BASE + "/v1/chat/completions", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=900) as r: return json.loads(r.read()), time.time() - t0
    except urllib.error.HTTPError as e:
        return {"error": {"code": e.code, "body": e.read().decode("utf-8", "replace")[:200]}}, time.time() - t0

MODEL = json.load(urllib.request.urlopen(BASE + "/v1/models", timeout=10))["data"][0]["id"]
# calibrate from the recorded 192K-target stage: its words yielded 227,995 pt
rec_words, rec_pt = None, None
for l in open(O):
    r = json.loads(l)
    if r.get("kind") == "depth" and r.get("A_cold", {}).get("prompt_tokens"):
        if abs(r["target_tokens"] - 192000) < 1000: rec_words, rec_pt = r["words"], r["A_cold"]["prompt_tokens"]
words = int(rec_words * 250000.0 / rec_pt)
blk = "Reply with the single word READY. Depth block: " + " ".join(f"{SEED}-w{k}" for k in range(words))
print(f"calibrated words={words} (from {rec_words}->{rec_pt})", flush=True)
msgs = [{"role": "user", "content": blk}]
s0 = status()
out = {"kind": "depth_fix", "words": words}
for stage, maxtok in (("A_cold", 256), ("B_follow", 1), ("C_follow2", 1), ("D_dec", 512)):
    pk = 0
    d, wall = chat(msgs, maxtok)
    try: pk = status()["kv"]["pages_active"]
    except Exception: pass
    u = d.get("usage") or {}
    out[stage] = {"wall_s": round(wall, 2), "prompt_tokens": u.get("prompt_tokens"),
                  "cached_tokens": (u.get("prompt_tokens_details") or {}).get("cached_tokens"),
                  "completion_tokens": u.get("completion_tokens"), "err": (d.get("error") or {}).get("code")}
    print(f"  {stage}: wall={wall:6.2f}s pt={u.get('prompt_tokens')} cached={(u.get('prompt_tokens_details') or {}).get('cached_tokens')} comp={u.get('completion_tokens')} err={out[stage]['err']}", flush=True)
s1 = status()
out["spill_delta_total_run"] = s1["kv_spill"]["spill_moves"] - s0["kv_spill"]["spill_moves"]
out["demote_delta_total_run"] = s1["disk"]["kv_demotions"] - s0["disk"]["kv_demotions"]
out["refused_delta_total_run"] = s1["disk"]["kv_demotions_refused"] - s0["disk"]["kv_demotions_refused"]
if out["B_follow"]["wall_s"] and out["D_dec"]["wall_s"] > out["B_follow"]["wall_s"] and out["D_dec"]["completion_tokens"]:
    out["decode_cached_tok_s"] = round(out["D_dec"]["completion_tokens"] / (out["D_dec"]["wall_s"] - out["B_follow"]["wall_s"]), 1)
out["budget_x"] = round((out["A_cold"]["prompt_tokens"] or 0) / s0["memory_plan"]["budget"]["kv_capacity_tokens"], 2)
with open(O, "a") as f: f.write(json.dumps(out) + "\n")
print("done", out.get("budget_x"), flush=True)
