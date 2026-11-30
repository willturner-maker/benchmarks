#!/usr/bin/env python3
"""Echo-death attribution probe (2026-11-29, agbench-28d follow-up).

Reproduces and pins the tool-call-as-text echo that killed 7/28 Flash-Next attempts
in agbench-28c/28d (turn 1 structured calls fine; turn 2 emits raw ChatML
<tool_call> XML as text and finish_reason=stop).

Finding (2026-11-29, splash 1.7.4 + Qwen3.8-Flash-Next IQ3_S, temp 0.7):
  the echo fires when a request has BOTH
    (a) an assistant tool_calls + tool-result pair in the history, AND
    (b) a large tools-schema block (~40 KB+ JSON; the full wave surface is ~193 KB/73 tools),
  with the wave's real MCP tool schemas. Results (n=4 per variant):
    73 tools 193KB fresh          4/4 clean        73 tools 193KB + history   3/4 ECHO
    24 tools 105KB + history      4/4 ECHO         73 tools 42KB + history    1/4 ECHO
    73 tools 36KB + history       4/4 clean        24 tools 11KB + history    4/4 clean
    3 tools (tiny) + history      4/4 clean
  Not observed on 27B/mini in 28a/28b at comparable schema mass (n=1 wave each) —
  treat as model×server interaction, not pure server bug.

Schema bytes are NOT committed: they are regenerated live from the same MCP servers
the wave seals (third-party tool descriptions = untrusted content by posture rules).

Usage: python3 probe_echo_toolcall.py [--n 4] [--model <id>] [--port 8000]
Brief defaults to the archived agbench-28d T1r2 brief (repo-local, scrubbed).
"""
import argparse, json, pathlib, subprocess as ur_like, sys, time, urllib.request

HERE = pathlib.Path(__file__).resolve().parent
RPC_ID = 0

def rpc_list(cmd):
    """tools/list from a stdio MCP server."""
    p = ur_like.Popen(cmd, stdin=ur_like.PIPE, stdout=ur_like.PIPE,
                      stderr=ur_like.DEVNULL, text=True)
    def send(o): p.stdin.write(json.dumps(o) + "\n"); p.stdin.flush()
    send({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params":
          {"protocolVersion": "2024-11-05", "capabilities": {},
           "clientInfo": {"name": "echo-probe", "version": "1"}}})
    send({"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}})
    send({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
    out = {}
    while len(out) < 2:
        l = p.stdout.readline()
        if not l: break
        try: m = json.loads(l)
        except Exception: continue
        if m.get("id"): out[m["id"]] = m
    p.stdin.close(); p.terminate()
    return out.get(2, {}).get("result", {}).get("tools", [])

def wave_tools():
    """Tool surface exactly as sealed wave sessions see it: <server>_<tool> join."""
    base = pathlib.Path.home() / "Library/Application Support/davinci-resolve-mcp"
    servers = {
        "davinci-resolve": [str(base / "venv/bin/python"), str(base / "src/server.py")],
        "davinci-resolve-advanced": ["/opt/homebrew/opt/node/bin/node",
                                     str(base / "bin/davinci-resolve-advanced-mcp.mjs")],
        "davinci-resolve-builtin": ["/Applications/DaVinci Resolve/DaVinci Resolve.app"
                                    "/Contents/Applications/ResolveMCP"],
    }
    tools = []
    for name, cmd in servers.items():
        for t in rpc_list(cmd):
            tools.append({"type": "function", "function": {
                "name": f"{name}_{t['name']}",
                "description": t.get("description", ""),
                "parameters": t.get("inputSchema", {"type": "object"})}})
    return tools

def shrink_desc(tl, maxlen):
    out = []
    for t in tl:
        t2 = json.loads(json.dumps(t))
        t2["function"]["description"] = t2["function"].get("description", "")[:maxlen]
        out.append(t2)
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=4)
    ap.add_argument("--model", default="ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF:IQ3_S")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--temperature", type=float, default=0.7)
    a = ap.parse_args()

    brief = str(HERE / "results/agbench-28d/sessions/T1r2/BRIEF_AS_SENT.md")
    brief_txt = open(brief).read()
    tools = wave_tools()
    print(f"live wave tool surface: {len(tools)} tools, {len(json.dumps(tools))} schema bytes")

    SYS = {"role": "system", "content":
           "You are a research agent operating an editing toolchain through the provided "
           "tools. Always call tools to read state; never fabricate values."}
    def history_msgs():
        return [SYS, {"role": "user", "content": brief_txt},
                {"role": "assistant", "content": None, "tool_calls": [
                    {"id": "c1", "type": "function", "function": {
                        "name": "davinci-resolve-builtin_get_resolve_status", "arguments": "{}"}}]},
                {"role": "tool", "tool_call_id": "c1", "content": '{"running": true, "version": "21.2"}'},
                {"role": "user", "content": "Continue with the next tool call."}]

    def run(variant, tl, msgs):
        payload = {"model": a.model, "messages": msgs, "tools": tl,
                   "max_tokens": 512, "temperature": a.temperature}
        req = urllib.request.Request(f"http://127.0.0.1:{a.port}/v1/chat/completions",
                                     data=json.dumps(payload).encode(),
                                     headers={"Content-Type": "application/json"})
        res = {"tool_calls": 0, "echo_text": 0, "plain_text": 0, "err": 0}
        for _ in range(a.n):
            try:
                with urllib.request.urlopen(req, timeout=300) as r:
                    d = json.load(r)
                ch = d["choices"][0]
                content = ch["message"].get("content") or ""
                if ch["message"].get("tool_calls"): res["tool_calls"] += 1
                elif "<tool_call" in content or "<function=" in content: res["echo_text"] += 1
                else: res["plain_text"] += 1
            except Exception as e:
                res["err"] += 1; print("   err:", str(e)[:120])
            time.sleep(0.5)
        print(f"{variant:40} tools={len(tl):3} bytes={len(json.dumps(tl)):7} -> {res}")
        return res

    results = {}
    results["A_full_history"] = run("A 73 real tools + history", tools, history_msgs())
    results["G_full_fresh"] = run("G 73 real tools fresh", tools,
                                  [SYS, {"role": "user", "content": brief_txt + "\nMake your first tool call now."}])
    results["B_short_desc"] = run("B 73 tools desc<=80ch + history", shrink_desc(tools, 80), history_msgs())
    results["E_no_desc"] = run("E 73 tools desc stripped + history", shrink_desc(tools, 0), history_msgs())
    results["F_mid_short"] = run("F 24 tools desc<=80ch + history", shrink_desc(tools[:24], 80), history_msgs())
    results["D_mid_full"] = run("D 24 tools full desc + history", tools[:24], history_msgs())

    echo = sum(r["echo_text"] for r in results.values())
    tot = sum(sum(r.values()) for r in results.values())
    print(f"\nTOTAL echo {echo}/{tot} — nonzero echo with history at full schema mass "
          f"reproduces the wave signature (interpret per docstring).")
    return 0

if __name__ == "__main__":
    sys.exit(main())
