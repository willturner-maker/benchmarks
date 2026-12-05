# Pin bump — 2026-12-05 (davinci-resolve-mcp 5.7.14 → 5.7.16, opencode 2.4.4 → 2.4.5)

Home paths scrubbed as `<HOME>`. Times UTC.

## What was bumped

| Instrument | From | To | Method |
|---|---|---|---|
| davinci-resolve-mcp | v5.7.14 (`00c08cc3`) | **v5.7.16** (`8e6428ea`) | `git fetch --tags` + `git checkout -f v5.7.16`; managed marker hand-bumped 5.7.14 → 5.7.16 (backup: `.davinci-resolve-mcp-managed.json.pre-5.7.16.bak`); stdio servers (pids 51811/51812) killed so OpenCode respawns the new tree; `pylauncher` (51810) left alone per rule; `venv/` untouched (69 M) |
| opencode | v2.4.4 | **v2.4.5** | `opencode upgrade v2.4.5` (method curl, `~/.opencode/bin/opencode`); **2.4.4 binary kept** at `~/.opencode/bin/opencode-2.4.4.bak` (221 M) for pin A/B and rollback |

## What was NOT bumped (verified current, 2026-12-05 01:40Z registry sweep)

- **splash 1.7.6** — newest release (1.7.6 published 12-04 05:54Z); **engine untouched** (deliberate: the engine serving this session must not be restarted mid-session).
- **prismor 1.82.1** (PyPI newest 1.82.1) — no `install-hooks` re-run needed.
- **mcp-for-blender 2.5.0** (PyPI newest 2.5.0; releases …2.4.0, 2.4.1, 2.5.0).
- **@brave/brave-search-mcp-server 2.2.0** (npm latest 2.2.0) — gateway pin unchanged.
- **shellcheck 0.12.0** (brew, newest).
- **Vision venv `~/resolve-vision-venv312`** — all current on PyPI: opencv-python + opencv-contrib-python **5.1.0.95**, mediapipe **1.3.0**, scenedetect 0.7.3, pedalboard 0.9.26, librosa 1.0.1, numpy 2.5.5, scipy 1.18.1, sounddevice 0.5.6. **No wheel-watch action.**
- **opencode-v2-lsp-support** plugin — clone at `~/opencode-v2-lsp-support` (remote `christensenjairus/opencode-v2-lsp-support`) is at upstream HEAD `e055c98`, drift 0.
- **Resolve Studio 21.2.1** — unchanged (app installs are operator-side).
- `brew outdated` lists only **ggml** and **libffi** (dependencies of the running splash engine). **Deliberately NOT upgraded**: swapping dylibs under a live engine risks the pinned model runtime for zero capability gain.

## No npm/pip step for the MCP bump (confirmed locally, not just from the GitHub compare)

`git diff --name-only v5.7.14 v5.7.16 -- resolve-advanced/package.json resolve-advanced/package.json` → **empty**. Delta is 14 files: `VERSION` one-liners (`src/server.py`, `src/granular/common.py`, `install.py`), `resolve-advanced/server/tools/drx.mjs`, `resolve-advanced/server/cdl-io.mjs`, two advanced test files, `docs/SKILL.md` (+2), READMEs, CHANGELOG.

## Bump-era verification

| Check | Result |
|---|---|
| `grader_selftest.py` | **73/73** grading cases behaved as required |
| `instrument_replay_test.py` | **ALL PASS** (incl. the 30a cross-timeline misbind replay + the dry-misbind/nameless/drift-ambiguous cases) |
| Upstream marker suite (`test_*marker*`) | **48 tests OK** |
| Upstream cdl/drx suite (`test_*cdl*`) | **55 tests OK** |
| Node advanced suite (`cdl-io.test.mjs`, `drx-value-fidelity.test.mjs`) | **11/11 pass**, incl. the new "parse output leaves out the `_raw` debug tree" (the 5.7.16 fix) |
| Delta present in the checked-out tree | `_raw: undefined` (drx.mjs:718), `used.has(id)` collision suffix (cdl-io.mjs:62), SKILL.md:1925 marker-collision note |
| Upstream full offline Python suite (4511 tests, both tags) | 5.7.16: `FAILED (failures=7, errors=43, skipped=77)` — **host-environment, not a code regression**: 24× `AttributeError: 'PosixPath' object has no attribute 'is_reserved'` (venv is **Python 3.15.2**, upstream CI targets 3.12), ~17 from **missing `numpy` / `requests` / `pytest` in the MCP venv** (verified MISSING by direct import), CLAP embedding-backend probes (no backend installed). **A/B proof (same interpreter, same host, throwaway worktree at v5.7.14, now removed):** both trees ran the identical **4511 tests**; distinct failing names **60 at 5.7.14 → 46 at 5.7.16**; `comm -13` shows **ZERO new failures on 5.7.16**, and the bump **fixed 14** on our host (shared-temp-guard/symlink cases, report-path-outside-temp refusals, the DRT suite, `test_author_offline_writes_without_a_connection`, the cd-then-delete guard). Net: **no regressions, 14 fewer failures.** |
| Measurement-surface impact | **None**: no F1/F2/T7/T8 surface in the delta; the failing groups are LUT arithmetic, embeddings, film preflight / stem return — not the sealed paths |

## opencode 2.4.5 — measured pin-era markers (pre-restart, from the on-disk binaries)

- **`mcp_resilience` string occurrences: 0** (was **3** in the 2.4.4 binary) → the flag and its off-path code are genuinely gone from the binary, matching PR #67926.
- Unknown-tool rejection strings are **unchanged in form** vs 2.4.4: `No tool named "${t}" is currently available. Please use a tool from the available tool list.` and `No tool named "${qe}" is available to this call.` → **confab-census surface continuity holds** (31a's "rejection string byte-identical" marker carries into 2.4.5).
- **No tool-name hint machinery**: all 55 case-insensitive `did you mean` hits in the binary are JS/TS parser and config messages (e.g. "Did you mean to use a ':'?"), **none** on the tool-name rejection path → **PR #66842 did NOT land**; #65822 (unknown-name replay) still live.
- Internal names (`McpResilience`, `savedKey`, `nextColdStartRetry`, `McpLifecycle`) return 0 string hits — the bundle is minified, so absence is **not** evidence of absence. The flag-removal is the usable marker.
- `opencode run --help` on 2.4.5: **`--standalone` present, `--pure` still absent** (unchanged from 2.4.4; driver's `--standalone --format json` shape stays canonical). `--auto` present.
- `rg` is **not on PATH in the pre-restart 2.4.4-era shell** (`command not found`) → post-restart, `rg --version` should report the **bundled ripgrep 16.0.0** (2.4.4 shipped 15.2.0). This is a clean before/after marker for the grep pin-era note.

## Upstream state at bump time (live-checked 2026-12-05 01:35Z)

- **#65932** (pool dropout) — **still OPEN**, 13 comments, our 12-03 01:41Z comment still newest; the 2.4.5 release body and the resilience PR bodies never reference it. Symptom targeted by construction, **unconfirmed by us**.
- **PR #66842** — open, unmerged, `updated_at` still 2026-11-27 (idle 8 days), 0 comments.
- **#65822** — open, 3 comments, last activity 12-02.
- **#52420** — open, watch-only.
- **davinci-resolve-mcp #415 — CLOSED 12-04 22:58Z**; 5.7.15 documented the finding in SKILL.md (+2 lines). 5.7.16 shipped a real stability fix (`drx parse` `_raw` reply bloat OOM'd the advanced server on large grades; 3 of 11 real grades crashed it before the fix).

## Open work after the operator restarts opencode

1. Confirm the three Resolve MCP servers respawn on the 5.7.16 tree (`37 + 18 + 19 = 74 tools`); if the interactive server carries `failed` entries, reconnect via the documented `/api/experimental/mcp/<server>/connect` path and re-verify the endpoint still exists on 2.4.5.
2. Re-run the tool-surface census (74 tools / ~198 KB joined) and the **echo battery** — #908 echo-death should stay dead.
3. **Re-point `probe_mcp_resilience.py`**: the ON arm's `experimental: {"mcp_resilience": true}` is an unknown key on 2.4.5 and the off-path code is deleted, so the in-run A/B collapses. Compare post-kill recovery against the sealed 2.4.4 numbers (**OFF 0/97 vs ON 106/106**). Add the **savedKey/cwd case**: the local saved-listing fingerprint is workspaceID + command + **cwd** + env (#67896), and wave lanes run in throwaway per-session cwds — a cwd-keyed miss is exactly the #65932 shape.
4. Live MCP battery on 5.7.16: `probe_409_binding.py` (expect 16/16), marker probe re-run against 5.7.16.
5. Prismor plugin health (`tools/plugin-health-probe.py`, expect 7/7) — prismor itself unchanged, but the opencode bump can move the plugin contract.
6. Decide the watchdog posture (`--probe-observe` already log-only since `f74ac95`; 30d + 31a both 0 deaths / 0 relaunches).

## Post-restart verification (executed 2026-12-05 01:52–02:13Z, opencode 2.4.5 restarted)

| Item | Result |
|---|---|
| 1. MCP pool on 5.7.16 | **Clean**: 37 + 18 + 19 = 74 tools + blender 12 + prismor-brave 9, zero failed entries (log run 59a50782). `/api/experimental/mcp/<server>/connect` endpoint **present on 2.4.5** (typed `McpServerNotFoundError` at a location without the server; success at the pool location). `rg --version` = **ripgrep 16.0.0** bundled — the pre-registered before/after marker landed. |
| 2. Tool-surface census + echo battery | Census: **74 tools / 198,407 schema bytes** (matches this doc's expectation). Warmup gate: 48,338-tok prefix, pass-1 cached=0 after the engine restart, passes 2–3 cached 48,320 (100%), GATE PASS. Echo battery: **0/24 echo, all six variants** incl. A (74 tools + history at full 198 KB mass) — #908 echo-death stays dead on 2.4.5 + 1.7.6. |
| 3. probe_mcp_resilience re-point | Re-pointed in-tree (`wd_pin_supports_resilience_flag` byte-scans the resolved binary; flag absent on 2.4.5 -> ON arm no longer config-armed, both arms = the unconditional 2.4.5 path). Smoke n=1/arm: **both RECOVERED, 39/39 post-kill calls ok** vs sealed 2.4.4 OFF 0/97 — the resilience path is now DEFAULT. Note in `mcp-resilience-2.4.5-smoke-2026-12-05/NOTE.txt`; full n=8 battery at next wave seal. |
| 4. Live MCP battery | `probe_409_binding.py` **16/16 green on 5.7.16** (race refusal TIMELINE_CHANGED, zero writes; move-back/control/pinned all single-write; teardown `close_current` worked, DB left empty, wall 18.7 s). Marker #415 probe re-run legs on 5.7.16: `markers.add` warnings (dry+live) fire; `get_all` payload keeps `frame_convention: relative_to_timeline_start` + `out_of_range`/`if_absolute_then_frame`; keys ['60','108060'] as sealed. Builtin AddMarker/screenshot legs skipped (Resolve 21.2.1 unchanged since the 12-03 validation; MCP-only delta). Teardown success attempts:1, `left=[]`. |
| 5. Prismor health | `tools/plugin-health-probe.py` **HEALTHY 7/7** (V2 contract, gateway registered, B2 hooks alive on a fresh session, policy observe + heuristic). |
| 6. Watchdog posture | **Open decision, evidence shifted**: post-kill pool recovery is unconditional on 2.4.5 (item 3), so the dropout class looks self-recovering — but the watchdog's spiral-kill role and #65822 replay class are untouched. Recommend: keep watchdog log-only (`--probe-observe`, since f74ac95) through the next wave, decide on wave evidence. |

Tenancy (this section): warmup gate + echo battery + resilience smoke + 409/marker probes hit
engine instance 4b70f2605f6c395322ab5585 in the 01:54–02:13Z window, engine idle before each;
probe windows recorded in the individual NOTEs.
