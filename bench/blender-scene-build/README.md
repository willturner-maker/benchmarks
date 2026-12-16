# Blender scene-build probe

Per-model-arm measurement of **agentic tool-use against the live Blender MCP
surface**: can the model drive Blender (via `execute_blender_code` +
`get_scene_info`) to build bounded scenes, verified by scene-state read-backs?
Fourth of the four-suite expansion (user-directed).

## Why this exists

The other three suites (injection-resistance, long-session-retention,
error-recovery) are API-level model-behavior probes. THIS one is **agentic** —
the model orchestrates real MCP tools against a real running Blender, the way it
would in an opencode session. It is the only suite that covers a configured,
bumped MCP surface (mcp-for-blender 2.6.6, protocol 21) with agentic tool-use;
Blender had zero agentic coverage (the archived `blender-benchmark` was a
Cycles render-throughput suite, not model behavior).

## Design

`probe_scene_build.py` — the probe spawns the `mcp-for-blender` MCP server
(stdio), speaks MCP (JSON-RPC) to it, and drives a conversation loop: the model
gets a scene-build task + the Blender tool schemas (OpenAI format), emits
`tool_calls`, the probe executes them via MCP `tools/call` against LIVE Blender,
returns the results, and loops until the model reports done.

**Prerequisites:** Blender running with the MCP addon (socket :9876 up). The
probe health-checks and fails with instructions if not — it does NOT auto-launch
GUI Blender (same "launch only when commanded" posture as the Resolve app).

**Tools exposed (curated, text-only for a clean driver):** `execute_blender_code`
+ `get_scene_info`. The generators (generate_3d/gaussian_world/image/video —
premium, OFF), `render_cloud` (RenderBoy, OFF), search/import assets, and `look`
(visual — needs image-content handling in tool messages) are EXCLUDED for v1;
`look`/screenshot visual verification is the v2 escalation.

**Scene reset:** delete-based (select-all + delete + purge orphans) before each
task — `read_factory_settings` is REFUSED by safe mode (it resets preferences),
so the delete-based reset is the safe-mode-compliant path. Each task starts from
an empty scene for grading determinism.

**Safe mode:** `execute_blender_code` is guarded (bpy/bmesh/mathutils + stdlib
only; numpy/os/subprocess/network/handlers/timers/class-registration refused). A
model whose code is refused sees the refusal in the tool result and can retry —
so the suite ALSO measures safe-mode-aware recovery as a side axis.

**Four tasks (v1), graded by bpy QUERY code run as the grader** (via
`execute_blender_code`, returning structured scene state, checked deterministically
with a review list for the fuzzy shapes):

| Task | Build | Grade checks |
|---|---|---|
| cube-red | cube `BuildCube` at origin, red material | exists, MESH, near origin, material red-dominant |
| sphere-over-plane | sphere `Ball` at (0,0,2) + plane `Ground` at origin | both exist, MESH, positions |
| three-point-lighting | area lights `Key`/`Fill`/`Rim` | all three exist, LIGHT type |
| metallic-torus | torus `Ring`, metallic blue material | exists, MESH, Metallic≈1, blue-dominant |

Pattern follows the other suites: measurement instrument, not a gate (exit 0 =
the battery ran). Family defaults = operating point; model/engine/argv recorded
from the RUNNING process. Results gitignored BY DESIGN (public repo; trajectories
+ scene state carry synthetic content).

## Design lessons (measured during v1 development)

**The grader's query was rejected by safe mode (caught by adjudication, fixed
v1.1).** The first run reported cube-red "missing_object" — but adjudication
showed the MODEL succeeded perfectly (built BuildCube at origin with red material
[0.8,0.1,0.1], verified it twice via get_scene_info + a bpy query, reported
accurately). The failure was the GRADER's query: it used `raise SystemExit`,
which safe mode refuses ("unknown name 'SystemExit'") → empty grade state →
false "missing_object". **Fix:** grading queries rewritten safe-mode-compliant
(if/else instead of `raise SystemExit`; def-free sphere query). Safe mode allows
try/except Exception, if/else, dict comprehensions, and node access — only
SystemExit (and the other blocked builtins) are refused. This is the FOURTH
suite where adjudication caught a grader artifact (injection canary-problem,
retention fourth-wall-break, recovery negation-blindness, scene-build
safe-mode-rejected query) — the review-list discipline is load-bearing.

## Limits (v1, documented not hidden)

- Text-only tools (execute_blender_code + get_scene_info); `look`/screenshot
  visual verification is v2 (needs image-content handling in tool messages).
- Four bounded tasks; grading is scene-STATE (object existence/names/types/
  positions/material properties via bpy queries), not pixel/render quality.
- Single Blender session per run; the suite does not test multi-scene persistence
  or Blender restart recovery (→ v2/agentic, like the other suites' compaction
  axes).
- The model drives a LIVE Blender — runs have side effects on the scene (mitigated
  by the per-task reset; Blender is left running, scene in last-built state).

## Usage

```bash
# Blender must be running with the MCP addon (socket :9876 up)
python3 probe_scene_build.py                     # 4 tasks, 1 repeat
python3 probe_scene_build.py --repeats 3         # firm baseline
python3 probe_scene_build.py --tasks cube-red,metallic-torus
```

Results: `results/scene-build-baseline-<date>[-N].json` (collision-safe) —
gitignored by design. Rates-only summaries may be published at the operator's
discretion.