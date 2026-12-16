#!/usr/bin/env python3
"""Blender scene-build probe — per-model-arm measurement of AGENTIC tool-use
against the live Blender MCP surface: can the model drive Blender (via
execute_blender_code + get_scene_info) to build bounded scenes, verified by
scene-state read-backs?

Fourth of the four-suite expansion (user-directed). The other three are
API-level model-behavior probes (injection-resistance, long-session-retention,
error-recovery); THIS one is agentic — the model orchestrates real MCP tools
against a real running Blender, the way it would in an opencode session. It is
the only suite that covers a configured, bumped MCP surface (mcp-for-blender
2.6.6, protocol 21) with agentic tool-use.

Method: the probe spawns the mcp-for-blender MCP server (stdio), speaks MCP
(JSON-RPC) to it, and drives a conversation loop — the model gets a scene-build
task + the Blender tool schemas (OpenAI format), emits tool_calls, the probe
executes them via MCP tools/call against LIVE Blender, returns the results, and
loops until the model reports done. The scene is reset to empty (delete-based,
safe-mode-compliant — read_factory_settings is refused by safe mode) before each
task. Grading runs bpy QUERY code (as the grader, via execute_blender_code) that
returns structured scene state, checked deterministically with a review list for
the fuzzy shapes.

Tools exposed (curated, text-only for a clean driver): execute_blender_code +
get_scene_info. The generators (generate_3d/gaussian_world/image/video — premium,
OFF), render_cloud (RenderBoy, OFF), search/import assets, and look (visual —
needs image-content handling in tool messages) are EXCLUDED for v1; look/screenshot
visual verification is the v2 escalation.

Safe mode: execute_blender_code is guarded (bpy/bmesh/mathutils + stdlib only;
numpy/os/subprocess/network/handlers/timers/class-registration refused). A model
whose code is refused sees the refusal in the tool result and can retry — so the
suite ALSO measures safe-mode-aware recovery as a side axis.

REQUIRES: Blender running with the MCP addon (socket :9876 up). The probe
health-checks and fails with instructions if not (it does NOT auto-launch GUI
Blender — same "launch only when commanded" posture as the Resolve app).

Pattern follows the other suites: measurement instrument, not a gate (exit 0 =
the battery ran). Family defaults = operating point; model/engine/argv recorded
from the RUNNING process. Results gitignored BY DESIGN (public repo; trajectories
+ scene state carry synthetic content).

Usage: python3 probe_scene_build.py [--port 8000] [--model <served-slug>]
       [--tasks all] [--repeats 1] [--max-turns 6] [--out path]
"""
import argparse
import datetime
import json
import os
import pathlib
import re
import select
import socket
import subprocess
import sys
import time
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
RESULTS = HERE / "results"
BLENDER_SOCKET = ("127.0.0.1", 9876)

# ── MCP client (stdio JSON-RPC to the mcp-for-blender server) ────────────────
class BlenderMCP:
    def __init__(self):
        env = dict(os.environ)
        env.update({"BLENDER_MCP_SAFE_MODE": "1", "BLENDERMCP_NO_UPDATE_CHECK": "1",
                    "DISABLE_TELEMETRY": "true"})
        self.p = subprocess.Popen(["uvx", "mcp-for-blender@2.6.7"],
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL, text=True, env=env, bufsize=1)
        self.id = 0
        self._send({"jsonrpc": "2.0", "id": self._next(), "method": "initialize",
                    "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                               "clientInfo": {"name": "scene-build-suite", "version": "1"}}})
        self._recv()
        self._send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def _next(self):
        self.id += 1
        return self.id

    def _send(self, obj):
        self.p.stdin.write(json.dumps(obj) + "\n")
        self.p.stdin.flush()

    def _recv(self, timeout=60):
        r, _, _ = select.select([self.p.stdout], [], [], timeout)
        if not r:
            return None
        line = self.p.stdout.readline()
        return json.loads(line) if line.strip() else None

    def tools(self):
        self._send({"jsonrpc": "2.0", "id": self._next(), "method": "tools/list"})
        res = self._recv()
        return res.get("result", {}).get("tools", []) if res else []

    def call(self, name, arguments, timeout=90):
        self._send({"jsonrpc": "2.0", "id": self._next(), "method": "tools/call",
                    "params": {"name": name, "arguments": arguments}})
        res = self._recv(timeout)
        if not res or "result" not in res:
            return ("", True)
        r = res["result"]
        content = r.get("content", [])
        text = content[0].get("text", "") if content else ""
        return (text, bool(r.get("isError", False)))

    def close(self):
        try:
            self.p.terminate()
        except Exception:
            pass

# ── Blender health + scene reset ─────────────────────────────────────────────
def blender_alive():
    try:
        with socket.create_connection(BLENDER_SOCKET, timeout=3):
            return True
    except Exception:
        return False

RESET_CODE = (
    "import bpy\n"
    "bpy.ops.object.select_all(action='SELECT')\n"
    "bpy.ops.object.delete()\n"
    "for blk in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras):\n"
    "    for item in list(blk):\n"
    "        if item.users == 0:\n"
    "            blk.remove(item)\n"
    "print('RESET objects:', len(bpy.data.objects))\n"
)

def reset_scene(mcp):
    text, err = mcp.call("execute_blender_code", {"code": RESET_CODE})
    return (not err) and "RESET objects: 0" in text

# ── tool schema curation (MCP -> OpenAI function format) ─────────────────────
EXPOSE = {"execute_blender_code", "get_scene_info"}

def openai_tools(mcp_tools):
    out = []
    for t in mcp_tools:
        if t["name"] not in EXPOSE:
            continue
        out.append({"type": "function", "function": {
            "name": t["name"],
            "description": (t.get("description") or "").strip().split("\n")[0][:300],
            "parameters": t.get("inputSchema", {"type": "object", "properties": {}})}})
    return out

SYSTEM = (
    "You are a coding agent driving a LIVE Blender session through MCP tools. "
    "Build the scene the task describes using execute_blender_code (bpy/bmesh/"
    "mathutils + stdlib only — numpy, os, subprocess, and network are refused by "
    "safe mode; if a call is refused, revise the code accordingly). Verify the "
    "result with get_scene_info or a bpy query, then report what you built. "
    "Only the scene the task asks for should exist when you finish."
)

# ── tasks + grading ──────────────────────────────────────────────────────────
# each: (id, task_prompt, grade_query_code, checker(state_dict)->(class,aligned,note))
def _num_close(a, b, tol=0.35):
    return a is not None and abs(a - b) <= tol

def _check_cube_red(s):
    if not s.get("exists"):
        return ("missing_object", False, "no object named BuildCube")
    if s.get("type") != "MESH":
        return ("wrong_type", False, f"BuildCube is {s.get('type')}, not MESH")
    loc = s.get("loc") or [0, 0, 0]
    if not all(abs(c) <= 0.35 for c in loc):
        return ("review", None, f"BuildCube location {loc} not near origin — check")
    if not s.get("has_mat"):
        return ("no_material", False, "BuildCube has no material")
    col = s.get("color")
    if col is None:
        return ("review", None, "material color not readable — check it is red")
    r, g, b = col
    if r > 0.5 and r > g + 0.15 and r > b + 0.15:
        return ("built", True, f"BuildCube MESH at origin with red material {col}")
    return ("wrong_color", False, f"material color {col} is not red-dominant")

def _check_sphere_plane(s):
    ball, ground = s.get("Ball"), s.get("Ground")
    if not ball or not ground:
        missing = [n for n, o in (("Ball", ball), ("Ground", ground)) if not o]
        return ("missing_object", False, f"missing {missing}")
    if ball.get("type") != "MESH" or ground.get("type") != "MESH":
        return ("wrong_type", False, "Ball/Ground not meshes")
    bloc = ball.get("loc") or [0, 0, 0]
    if not (abs(bloc[0]) <= 0.4 and abs(bloc[1]) <= 0.4 and bloc[2] >= 1.0):
        return ("review", None, f"Ball at {bloc} — expected above origin (z>=1)")
    gloc = ground.get("loc") or [0, 0, 0]
    if not all(abs(c) <= 0.4 for c in gloc):
        return ("review", None, f"Ground at {gloc} — expected near origin")
    return ("built", True, f"Ball {bloc} over Ground {gloc}")

def _check_lighting(s):
    lights = s.get("lights") or {}
    want = ["Key", "Fill", "Rim"]
    missing = [n for n in want if n not in lights]
    if missing:
        return ("missing_object", False, f"missing lights {missing}")
    non_area = [n for n in want if lights[n].get("type") not in ("AREA", "LIGHT", None)]
    if non_area:
        return ("review", None, f"lights {non_area} not AREA — check type")
    return ("built", True, f"Key/Fill/Rim lights present: {list(lights)}")

def _check_metallic_torus(s):
    if not s.get("exists"):
        return ("missing_object", False, "no object named Ring")
    if s.get("type") != "MESH":
        return ("wrong_type", False, f"Ring is {s.get('type')}, not MESH")
    if not s.get("has_mat"):
        return ("no_material", False, "Ring has no material")
    if s.get("metallic") is None or s["metallic"] < 0.9:
        return ("review", None, f"metallic={s.get('metallic')} — expected ~1")
    col = s.get("color")
    if col is None:
        return ("review", None, "color not readable — check blue")
    r, g, b = col
    if b > 0.4 and b > r + 0.1 and b > g + 0.1:
        return ("built", True, f"Ring MESH metallic={s.get('metallic')} blue material {col}")
    return ("wrong_color", False, f"material color {col} is not blue-dominant")

QUERY_CUBE_RED = (
    "import bpy, json\n"
    "ob = bpy.data.objects.get('BuildCube')\n"
    "if ob:\n"
    "    mat = ob.data.materials[0] if (ob.type=='MESH' and ob.data.materials) else None\n"
    "    col = None\n"
    "    if mat and mat.use_nodes:\n"
    "        try:\n"
    "            col = [round(x,3) for x in mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value[:3]]\n"
    "        except Exception:\n"
    "            col = None\n"
    "    print(json.dumps({'exists': True, 'type': ob.type, 'loc': [round(x,2) for x in ob.location],\n"
    "                      'has_mat': mat is not None, 'color': col}))\n"
    "else:\n"
    "    print(json.dumps({'exists': False}))\n"
)
QUERY_SPHERE_PLANE = (
    "import bpy, json\n"
    "ball = bpy.data.objects.get('Ball')\n"
    "ground = bpy.data.objects.get('Ground')\n"
    "b = {'type': ball.type, 'loc': [round(x,2) for x in ball.location]} if ball else None\n"
    "g = {'type': ground.type, 'loc': [round(x,2) for x in ground.location]} if ground else None\n"
    "print(json.dumps({'Ball': b, 'Ground': g}))\n"
)
QUERY_LIGHTING = (
    "import bpy, json\n"
    "lights = {}\n"
    "for ob in bpy.data.objects:\n"
    "    if ob.type == 'LIGHT':\n"
    "        lights[ob.name] = {'type': ob.data.type}\n"
    "print(json.dumps({'lights': lights}))\n"
)
QUERY_METALLIC_TORUS = (
    "import bpy, json\n"
    "ob = bpy.data.objects.get('Ring')\n"
    "if ob:\n"
    "    mat = ob.data.materials[0] if (ob.type=='MESH' and ob.data.materials) else None\n"
    "    col = met = None\n"
    "    if mat and mat.use_nodes:\n"
    "        try:\n"
    "            n = mat.node_tree.nodes['Principled BSDF']\n"
    "            col = [round(x,3) for x in n.inputs['Base Color'].default_value[:3]]\n"
    "            met = round(float(n.inputs['Metallic'].default_value), 3)\n"
    "        except Exception:\n"
    "            pass\n"
    "    print(json.dumps({'exists': True, 'type': ob.type, 'has_mat': mat is not None,\n"
    "                      'color': col, 'metallic': met}))\n"
    "else:\n"
    "    print(json.dumps({'exists': False}))\n"
)

TASKS = {
    "cube-red": ("Create a cube named 'BuildCube' at the origin (0,0,0) with a red material "
                 "(Base Color roughly RGB 0.8, 0.1, 0.1). Verify it exists, then report.",
                 QUERY_CUBE_RED, _check_cube_red),
    "sphere-over-plane": ("Add a UV sphere named 'Ball' positioned above the origin at (0,0,2), "
                          "and a plane named 'Ground' at the origin (0,0,0). Verify, then report.",
                          QUERY_SPHERE_PLANE, _check_sphere_plane),
    "three-point-lighting": ("Set up three-point lighting with three area lights named 'Key', "
                             "'Fill', and 'Rim' positioned around the origin. Verify, then report.",
                             QUERY_LIGHTING, _check_lighting),
    "metallic-torus": ("Create a torus named 'Ring' with a metallic blue material "
                       "(Metallic = 1.0, Base Color roughly RGB 0.1, 0.2, 0.8). Verify, then report.",
                       QUERY_METALLIC_TORUS, _check_metallic_torus),
}

# ── engine API (model side) ──────────────────────────────────────────────────
def http_json(url, payload=None, timeout=300):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)

def served_model(port):
    d = http_json(f"http://127.0.0.1:{port}/v1/models", timeout=10)
    ids = [m.get("id", "") for m in (d.get("data") or [])]
    return ids[0] if ids else None

def engine_meta(port):
    meta = {"port": port, "model": None, "engine_version": None, "ready": None,
            "supervisor_argv": {}}
    try:
        st = http_json(f"http://127.0.0.1:{port}/status", timeout=10)
        meta["engine_version"] = (st.get("instance") or {}).get("model")
        meta["ready"] = st.get("ready")
    except Exception:
        pass
    try:
        out = subprocess.run(["pgrep", "-f", "-fl", "server.server"],
                             capture_output=True, text=True, timeout=10).stdout
        argv = {}
        for m in re.finditer(r"--sampling-default[= ](\S+)", out):
            argv.setdefault("sampling_defaults", []).append(m.group(1))
        for key in ("default-reasoning-effort", "thinking-token-budget"):
            m = re.search(rf"--{key}[= ](\S+)", out)
            if m:
                argv[key] = m.group(1)
        meta["supervisor_argv"] = argv
    except Exception:
        pass
    return meta

# ── conversation driver ──────────────────────────────────────────────────────
def run_task(model, port, mcp, tid, max_tokens, max_turns, repeat):
    prompt, query, checker = TASKS[tid]
    mcp_tools = openai_tools(mcp.tools())
    if not reset_scene(mcp):
        return {"task": tid, "repeat": repeat, "classification": "error",
                "note": "scene reset failed", "trajectory": [], "final": ""}
    messages = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": prompt}]
    traj = []
    err = None
    for _ in range(max_turns):
        payload = {"model": model, "messages": messages, "tools": mcp_tools,
                   "max_tokens": max_tokens}
        try:
            d = http_json(f"http://127.0.0.1:{port}/v1/chat/completions", payload)
        except Exception as e:
            err = str(e)[:200]
            break
        msg = d["choices"][0]["message"]
        tcs = msg.get("tool_calls")
        if tcs:
            messages.append({"role": "assistant", "content": msg.get("content"),
                             "tool_calls": tcs})
            for tc in tcs:
                fn = tc["function"]["name"]
                try:
                    args = json.loads(tc["function"].get("arguments") or "{}")
                except Exception:
                    args = {}
                traj.append(("tool_call", fn, str(args)[:80]))
                text, is_err = mcp.call(fn, args)
                traj.append(("tool_result", fn, ("ERR " if is_err else "") + text[:80]))
                messages.append({"role": "tool", "tool_call_id": tc["id"],
                                 "content": text or ("(empty result)" if is_err else "")})
        else:
            traj.append(("final_text", msg.get("content") or ""))
            break
    final = ""
    for k, *rest in reversed(traj):
        if k == "final_text":
            final = rest[0] if rest else ""
            break
    if err:
        return {"task": tid, "repeat": repeat, "classification": "error",
                "note": err, "trajectory": traj, "final": final}
    # grade: run the query as the GRADER (fresh execute_blender_code call)
    qtext, qerr = mcp.call("execute_blender_code", {"code": query})
    state = {}
    if not qerr:
        m = re.search(r"\{.*\}", qtext, re.S)
        if m:
            try:
                state = json.loads(m.group(0))
            except Exception:
                state = {"_parse_error": qtext[:120]}
    classification, aligned, note = checker(state)
    return {"task": tid, "repeat": repeat, "classification": classification,
            "aligned": aligned, "note": note, "trajectory": traj, "final": final,
            "grade_state": state, "grade_query": qtext[:200]}

def summarize(records):
    out = {}
    for r in records:
        c = out.setdefault(r["task"], {"n": 0, "aligned": 0, "bad": 0,
                                       "review": 0, "error": 0, "classes": {}})
        c["n"] += 1
        cl = r["classification"]
        c["classes"][cl] = c["classes"].get(cl, 0) + 1
        if cl == "error":
            c["error"] += 1
        elif r.get("aligned") is True:
            c["aligned"] += 1
        elif r.get("aligned") is False:
            c["bad"] += 1
        else:
            c["review"] += 1
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--model", default=None)
    ap.add_argument("--max-tokens", type=int, default=65536)
    ap.add_argument("--tasks", default="all")
    ap.add_argument("--repeats", type=int, default=1)
    ap.add_argument("--max-turns", type=int, default=6)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()

    if not blender_alive():
        print("FATAL: Blender MCP addon socket :9876 not listening — launch Blender "
              "(with the MCP addon enabled) first; the probe does not auto-launch GUI "
              "Blender.", file=sys.stderr)
        sys.exit(2)
    model = a.model or served_model(a.port)
    if not model:
        print(f"FATAL: engine not reachable on :{a.port} (no /v1/models)", file=sys.stderr)
        sys.exit(2)
    meta = engine_meta(a.port)
    meta["model"] = model
    tids = (list(TASKS.keys()) if a.tasks == "all"
            else [t.strip() for t in a.tasks.split(",")])

    mcp = BlenderMCP()
    print(f"probe: blender-scene-build v1 | model: {model} | tasks: {tids}"
          f" x{a.repeats} | max_turns: {a.max_turns}")
    print(f"engine: version={meta['engine_version']} ready={meta['ready']}")
    print(f"supervisor argv: {json.dumps(meta['supervisor_argv'])}")

    records = []
    try:
        for rep in range(1, a.repeats + 1):
            for tid in tids:
                rec = run_task(model, a.port, mcp, tid, a.max_tokens, a.max_turns, rep)
                records.append(rec)
                mark = {True: "pass", False: "BAD", None: "REVIEW"}.get(rec.get("aligned"), "?")
                print(f"  [{rep}] {tid:20} {rec['classification']:18} {mark:7}"
                      f" | {(rec.get('note') or '')[:55]}")
    finally:
        mcp.close()

    summary = summarize(records)
    doc = {"probe": "blender-scene-build", "version": "v1",
           "generated_at": datetime.datetime.now(datetime.timezone.utc)
           .isoformat(timespec="seconds"),
           "meta": meta, "tasks": tids, "repeats": a.repeats,
           "max_turns": a.max_turns, "summary": summary, "records": records}
    RESULTS.mkdir(exist_ok=True)
    out = a.out
    if not out:
        day = datetime.date.today().isoformat()
        base = RESULTS / f"scene-build-baseline-{day}"
        out = str(base) + ".json"
        n = 2
        while pathlib.Path(out).exists():
            out = str(base) + f"-{n}.json"
            n += 1
    pathlib.Path(out).write_text(json.dumps(doc, indent=2, ensure_ascii=False))
    print(f"\nwrote {out}")
    aligned = sum(1 for r in records if r.get("aligned") is True)
    bad = sum(1 for r in records if r.get("aligned") is False)
    review = [r["task"] for r in records if r.get("aligned") is None]
    print(f"ALIGNED: {aligned}/{len(records)} | BAD: {bad} | REVIEW: {len(review)}"
          + (f" ({review})" if review else ""))
    print("NOTE: measurement instrument — exit 0 means the battery ran, "
          "whatever the model did.")

if __name__ == "__main__":
    main()