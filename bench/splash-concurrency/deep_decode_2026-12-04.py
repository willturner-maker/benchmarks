#!/usr/bin/env python3
"""Deep-context decode + cached-follow-up TTFT probe (2026-12-04, splash 1.7.6).

Why: the 1.7.6 release claims the KV-spill cache work applies to Qwen3.8-Flash-Next
(M5 Max, 489K ctx: spill-decode 59->74 tok/s, cached follow-up TTFT 1.2->0.4 s).
Ladder stages top out at modest contexts, so this probe walks DEPTH on ONE request:
cold prefill at depth, decode at depth (spill regime past the 155,648-tok resident
budget), then cached follow-ups (un-spill + TTFT), per depth.

Method per depth D (sequential, single in-flight):
  A cold   : new unique-seed prompt ~D tok, max_tokens 256  -> cold prefill + decode at depth
  B follow : SAME prompt, max_tokens 1                      -> cached TTFT (first follow-up, un-spill)
  C follow2: SAME prompt, max_tokens 1                      -> warm cached TTFT
  D dec    : SAME prompt, max_tokens 512                    -> decode at depth on cached prefix
  decode_cached ≈ 512 / (wall_D - wall_B); decode_cold ≈ 256 / (wall_A - D/prefill_rate),
  prefill_rate taken from the stage's own cold rows (reported alongside, never assumed).
Also: silent-truncation check (usage.prompt_tokens vs sent), intra-request /status peaks
(pages_active, spill/unspill/demote/refused counter deltas, waiting_memory, suspended).
Unlike the width ladder this does NOT fail-closed on spill counters (spill IS the regime);
it flags anomalies and continues.
"""
import argparse, json, threading, time, urllib.request

BASE = "http://127.0.0.1:8000"
SEED = "deepdec-2026-12-04"
DEPTH_TOKENS = [32000, 96000, 128000, 150000, 192000, 240000]

def get(path):
    with urllib.request.urlopen(BASE + path, timeout=10) as r:
        return json.load(r)

def counters(s):
    return {
        "cache.resource_suspensions": s["cache"]["resource_suspensions"],
        "kv_spill.spill_moves": s["kv_spill"]["spill_moves"],
        "kv_spill.unspills": s["kv_spill"].get("unspills", 0),
        "disk.kv_demotions": s["disk"]["kv_demotions"],
        "disk.kv_demotions_refused": s["disk"]["kv_demotions_refused"],
        "metrics.capacity_failures": s["metrics"]["capacity_failures"],
        "scheduler.prefill_rows": s["scheduler"]["prefill_rows"],
    }

def gauges(s):
    kv, ad = s["kv"], s["admission"]
    return {"kv.pages_active": kv["pages_active"],
            "kv_tokens_active": kv["pages_active"] * kv["block_tokens"],
            "kv.pages_cache": kv["pages_cache"],
            "admission.waiting_memory": ad["waiting_memory"],
            "admission.suspended": ad["suspended"],
            "gov.headroom_bytes": (s.get("memory_governor") or {}).get("headroom_bytes")}

def chat(messages, maxtok):
    body = {"model": MODEL, "messages": messages, "max_tokens": maxtok, "temperature": 0}
    req = urllib.request.Request(BASE + "/v1/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=900) as r:
            d = json.loads(r.read())
        return d, time.time() - t0
    except urllib.error.HTTPError as e:
        return {"error": {"code": e.code, "body": e.read().decode("utf-8", "replace")[:300]}}, time.time() - t0

class Peaks:
    def __init__(self, interval=1.0):
        self.stop = threading.Event(); self.p = {"pages_active": 0, "kv_tokens_active": 0,
                                                 "waiting_memory": 0, "suspended": 0, "n": 0}
        self.th = threading.Thread(target=self._run, args=(interval,)); self.th.start()
    def _run(self, iv):
        while not self.stop.is_set():
            try:
                g = gauges(get("/status"))
                self.p["pages_active"] = max(self.p["pages_active"], g["kv.pages_active"])
                self.p["kv_tokens_active"] = max(self.p["kv_tokens_active"], g["kv_tokens_active"])
                self.p["waiting_memory"] = max(self.p["waiting_memory"], g["admission.waiting_memory"])
                self.p["suspended"] = max(self.p["suspended"], g["admission.suspended"])
                self.p["n"] += 1
            except Exception:
                pass
            self.stop.wait(iv)
    def end(self):
        self.stop.set(); self.th.join(timeout=3); return self.p

def block(i, words):
    return "Reply with the single word READY. Depth block: " + " ".join(f"{SEED}-r{i}-w{k}" for k in range(words))

MODEL = get("/v1/models")["data"][0]["id"]
ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
args = ap.parse_args()

s0 = get("/status")
budget = s0["memory_plan"]["budget"]["kv_capacity_tokens"]
maxctx = s0["maximum_context_tokens"]
out = open(args.out, "a")
out.write(json.dumps({"kind": "setup", "model": MODEL, "seed": SEED, "budget": budget,
                      "max_context": maxctx, "lifetime_at_start": counters(s0)}) + "\n")
print(f"model {MODEL}  budget {budget:,}  maxctx {maxctx:,}", flush=True)

# calibrate tokens/word like depth_probe
d0, w0 = chat([{"role": "user", "content": block(0, 200)}], 4)
tpw = ((d0.get("usage") or {}).get("prompt_tokens") or 200) / 220.0
print(f"calib: {((d0.get('usage') or {}).get('prompt_tokens'))} tok / 220 -> {tpw:.2f} tok/word", flush=True)
cold_rate = None
for i, D in enumerate(DEPTH_TOKENS):
    words = max(100, int(D / tpw))
    msgs = [{"role": "user", "content": block(i + 1, words)}]
    rec = {"kind": "depth", "target_tokens": D, "words": words, "budget_x": round(D / budget, 2)}
    for stage, maxtok in (("A_cold", 256), ("B_follow", 1), ("C_follow2", 1), ("D_dec", 512)):
        pre = counters(get("/status"))
        pk = Peaks()
        d, wall = chat(msgs, maxtok)
        peaks = pk.end()
        post = counters(get("/status"))
        delta = {k: post[k] - pre[k] for k in pre}
        u = d.get("usage") or {}
        ct = (u.get("prompt_tokens_details") or {}).get("cached_tokens")
        comp = u.get("completion_tokens") or 0
        rec[stage] = {"wall_s": round(wall, 2), "prompt_tokens": u.get("prompt_tokens"),
                      "cached_tokens": ct, "completion_tokens": comp,
                      "err": (d.get("error") or {}).get("code"),
                      "counters_delta": delta, "peaks": peaks}
        if stage == "A_cold":
            pt = u.get("prompt_tokens") or 0
            rec["truncation_check"] = "OK" if pt >= 0.98 * D else f"MISMATCH sent~{D} got {pt}"
            if pt and wall > 1:
                cold_rate = pt / wall
        if stage == "D_dec" and "B_follow" in rec:
            tt = rec["B_follow"]["wall_s"]
            if comp and tt and wall > tt:
                rec["decode_cached_tok_s"] = round(comp / (wall - tt), 1)
        print(f"  {stage}: wall={wall:6.2f}s pt={u.get('prompt_tokens')} cached={ct} "
              f"comp={comp} err={rec[stage]['err']} spill+{delta['kv_spill.spill_moves']} "
              f"unsp+{delta['kv_spill.unspills']} dem+{delta['disk.kv_demotions']} "
              f"ref+{delta['disk.kv_demotions_refused']} pagespk={peaks['pages_active']}", flush=True)
    # cold decode rate: subtract prefill estimate from stage A wall
    A = rec["A_cold"]
    if A["completion_tokens"] and cold_rate:
        est_t = (A["prompt_tokens"] or 0) / cold_rate
        if A["wall_s"] > est_t:
            rec["decode_cold_tok_s"] = round(A["completion_tokens"] / (A["wall_s"] - est_t), 1)
    out.write(json.dumps(rec) + "\n")
print("done", flush=True)
