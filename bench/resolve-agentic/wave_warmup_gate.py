#!/usr/bin/env python3
"""Wave-representative warm-up gate (pre-dispatch).

Why: the 28d warm-up gate probed a tiny prose prefix and read cached_tokens=0 —
tiny prefixes never populate the prefix cache, so it certified nothing. The
warm state that matters for a wave is the SHARED PROMPT PREFIX: this model's
chat template renders the `# Tools` section FIRST (before merged system text),
so the tool surface (~48K tokens for the 73-tool wave surface) is the biggest
prefix every wave request shares, identical across trials and across waves
while the MCP pins hold.

What it does: sends one minimal request (max_tokens 16) against the recorded
wave tool surface, then repeats it. PASS requires pass >= 2 to report
prompt_tokens_details.cached_tokens >= --min-cached-fraction of prompt tokens,
proving the wave-prefix is resident in the prefix cache.

Usage: python3 wave_warmup_gate.py [--passes 3] [--min-cached-fraction 0.5]
Exit 0 = gate PASS, 2 = FAIL (not warm), 1 = transport/model error.
The tool-surface file is the scrubbed tools/list capture of the live MCP pins
(wave_tool_surface_2026-11-29.json); regenerate after any MCP pin bump.
"""
import argparse, json, pathlib, sys, time, urllib.request

HERE = pathlib.Path(__file__).parent
TOOLS_FILE = HERE / "wave_tool_surface_2026-11-29.json"
BASE = "http://127.0.0.1:8000"
MODEL = "ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF:IQ3_S"


def post(tools, max_tokens, model=MODEL):
    msgs = [
        {"role": "system", "content": "You are a research agent operating an editing "
         "toolchain through the provided tools. Always call tools to read state; "
         "never fabricate values."},
        {"role": "user", "content": "Warm-up probe: reply with the single word OK. Do not call tools."},
    ]
    payload = {"model": model, "messages": msgs, "tools": tools,
               "max_tokens": max_tokens, "temperature": 0}
    req = urllib.request.Request(f"{BASE}/v1/chat/completions",
                                 data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    t0 = time.monotonic()
    with urllib.request.urlopen(req, timeout=300) as r:
        d = json.load(r)
    wall = time.monotonic() - t0
    u = d.get("usage") or {}
    det = u.get("prompt_tokens_details") or {}
    completion = (d.get("choices") or [{}])[0].get("message", {}).get("content") or ""
    return {
        "prompt_tokens": u.get("prompt_tokens"),
        "completion_tokens": u.get("completion_tokens"),
        "cached_tokens": det.get("cached_tokens"),
        "wall_s": round(wall, 2),
        "completion_toks_per_s": round((u.get("completion_tokens") or 0) / wall, 1) if wall else None,
        "content_head": completion[:40],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--passes", type=int, default=3)
    ap.add_argument("--min-cached-fraction", type=float, default=0.5)
    ap.add_argument("--model", default=MODEL,
                    help="engine model id (default: the standing Flash-Next pin; "
                         "pass the served model on engine swaps, e.g. 34a Qwen4)")
    args = ap.parse_args()
    tools = json.load(open(TOOLS_FILE))
    rows = []
    for i in range(args.passes):
        try:
            row = post(tools, max_tokens=16, model=args.model)
        except Exception as e:  # refusals are data, but transport failure kills the gate
            print(f"pass {i+1}: ERROR {e}")
            return 1
        rows.append(row)
        print(f"pass {i+1}: prompt={row['prompt_tokens']:,} cached={row['cached_tokens']} "
              f"wall={row['wall_s']}s completion={row['completion_toks_per_s']} tok/s "
              f"content={row['content_head']!r}")
        time.sleep(1)
    warm = [r for r in rows[1:]
            if r["prompt_tokens"] and r["cached_tokens"] is not None
            and r["cached_tokens"] >= args.min_cached_fraction * r["prompt_tokens"]]
    need = max(1, len(rows) - 1)
    if len(warm) >= need:
        frac = warm[0]["cached_tokens"] / warm[0]["prompt_tokens"]
        print(f"GATE PASS: wave-prefix cached {frac:.0%} of prompt tokens on repeats "
              f"(~{warm[0]['cached_tokens']:,} tokens resident)")
        return 0
    print(f"GATE FAIL: fewer than {need} repeat passes reached "
          f"{args.min_cached_fraction:.0%} cached fraction — prefix cache not warm")
    return 2


if __name__ == "__main__":
    sys.exit(main())
