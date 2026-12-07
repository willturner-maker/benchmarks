# Leaderboard results.json schema

Machine-readable source of truth for standings. Human view is
[`docs/leaderboard.md`](leaderboard.md). Schema version is the top-level `"schema"` integer.

## Top-level keys

| Key | Meaning |
|-----|---------|
| `schema` | Integer schema version (currently 1). |
| `updated` | ISO 8601 timestamp of the last change. |
| `read_this_first` | Array of short rules that must be understood before comparing rows. |
| `host_reference` | The fixed reference host used for all published class-A / Splash rows. |
| `suites` | Object containing the suite arrays (see below). |
| `withdrawn` | Optional array of rows that were published then removed (with reason). |

## Suite arrays

- `suites.resolve_mcp` — Resolve MCP rows (class A unless noted).
- `suites.splash_engine` — Splash engine rows (width-ladder + agentic summary).
- `suites.visual_venv` — OpenCV / visual venv rows.
- `suites.blender_benchmark` — Cycles render-throughput rows (samples/min on the custom scene;
  `fixture_class` — `generated` vs `procedural-standin` — is part of row identity, never compare
  across classes; numbers are NOT comparable to official Blender Benchmark scores). The bench itself
  is archived (`archive/bench/blender-benchmark/`, pre-2026-11-29 era); the rows stay as history.
- `suites.tool_loop_gate` — hermes tool-loop-gate rows (upstream `vcruz305/hermes-agentic-bench`'s
  `hermes_loop_gate.py`, pinned; per-wave pass band of 20, the stub-reply confound, determinism).
- `suites.tau2_bench` — τ²-bench rows (upstream `sierra-research/tau2-bench`). **Dual instrument**:
  `task_scope` / `pass_k_definition` / `scores` carry the instrument version — v1.0.1 (frozen; the
  series closed at 35b) and v2.0.0 (active). **1.x and 2.x scores are NEVER compared** (not
  comparable by upstream's own declaration).
- `suites.splash_depth_probe` — deep-context KV/spill depth-walk probes (per-turn prompt tokens vs
  the resident budget, spill onset, refusal modes).
- `suites.splash_tenancy_repro` — tenancy A/B reproduction probes (whether co-tenant load reproduces
  a KV-trip signature; `not_established` records what was NOT proven).
- `suites.community_runs` — accompanying rows that are not core reference-table entries; currently an
  engine-knob / methodology A/B (the 2026-11-17g per-request `reasoning_effort` xhigh-vs-medium
  study). Fields carry `question` / `design` / `outcome` / `cost` / `verdict` / `method_upgrades` /
  `evidence` / `deviations`.

Each row is an object. Common fields:

- `date` — ISO date or wave label.
- `media_class` — `"A"` or `"B"` (Resolve only).
- Timing and outcome fields specific to the suite (see existing rows for the exact keys used).

## Comparability rules (enforced by convention)

1. Only compare rows that share the same `media_class` and the same tenant conditions.
2. Render milliseconds are single-tenant unless explicitly footnoted.
3. Every numeric value must come from an independent read-back, never from an agent self-report.

When adding a community row, prefer the issue form; if you generate JSON directly, keep the same field names and include a clear note for any deviation.
