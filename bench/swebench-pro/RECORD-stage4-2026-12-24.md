# SWE-bench Pro Stage 4 — scored comparison RECORD (2026-12-24/25)

**Verdict: Muse Glimmer wins this subset on both axes — 88/92 (95.7%) vs
Qwen4 86/92 (93.5%), and faster on every language (Python 99m vs 140m, JS
52m vs 84m, Go 7h29m vs 8h01m).** The only scored differences are Go
timeouts (3 vs 5, all at the 1800 s cap) — Python 42/43 and JS 22/22 are
exact ties. With `disable_web_search=true`, the Stage 3 websearch exit-1
noise is gone (no non-timeout exceptions in any leg). Caveat: each
language subset is a single repo (Python: Ansible + OpenLibrary, JS-TS:
NodeBB, Go: flipt-io) from the first-100/30 V2 ordering; k=1 only.

## Provenance

- Predeclared scope: `PREP-stage4-2026-12-24.md` (written before generation).
- Runner: `stage4-agents.sh` (Scratch, detached, background). Glimmer leg
  (Python → JS → Go) → `start.sh --Qwen4 --headless` swap → Qwen4 leg →
  trap swap-back to Muse default (verified serving Glimmer on finish).
- Datasets (bench volume, `datasets/swebenchpro-stage4-{python,js,go}`):
  generated with `uv run swebenchpro` from `harbor-src/adapters/swebenchpro`
  (V2 pinned), `write_test_patch_files.py` applied (160/160).
- Oracle gate first: Python 43/50 (86%), JS 22/30 (73.3%), Go 27/30 (90%)
  — 18 oracle failures excluded with recorded reasons (all mapped to task
  dirs via trial `config.json`); Python leg also excludes all 50 Stage 3
  IDs. Scored sets: Python 43, JS 22, Go 27 (92/leg).
- Agent: `opencode-v2` pinned `--ak version=2.6.6` + `opencode_config`
  package overlay + **`--ak disable_web_search=true`** (new this stage).
  `-k 1 -n 2`, `--agent-timeout-multiplier 0.6` (1800 s cap) — same as
  Stage 3. Runner: Harbor 0.30.0 + ported sticky-mount patch (unchanged).
- Raw results (local/untracked): `jobs/stage4-{muse,qwen4}-{python,js,go}-2026-12-24/`.

## Results (recomputed from per-trial `result.json` verifier rewards)

| leg | language | n | resolved | mean | agent median | agent mean | input tok | cached | output tok |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Muse Glimmer 1.5 30B INT4-Q4_K** | Python | 43 | **42 (97.7%)** | 0.9767 | 117 s | 145 s | 63.8M | 62.3M | 271,612 |
| | JS-TS | 22 | **22 (100%)** | 1.0000 | 162 s | 184 s | 47.2M | 46.3M | 152,175 |
| | Go | 27 | **24 (88.9%)** | 0.8889 | 1,348 s | 1,180 s | 51.2M | 50.0M | 170,001 |
| | **total** | **92** | **88 (95.7%)** | **0.9565** | — | — | **162.2M** | — | **593,788** |
| **Qwen4-35B-A3B UD-Q4_K_XL** | Python | 43 | **42 (97.7%)** | 0.9767 | 181 s | 260 s | 178.8M | 177.0M | 470,009 |
| | JS-TS | 22 | **22 (100%)** | 1.0000 | 295 s | 355 s | 106.4M | 105.4M | 269,955 |
| | Go | 27 | **22 (81.5%)** | 0.8148 | 1,782 s | 1,492 s | 60.1M | 59.1M | 230,333 |
| | **total** | **92** | **86 (93.5%)** | **0.9348** | — | — | **345.3M** | — | **970,297** |

## Reading

- **Python / JS-TS: exact ties on resolved rate, Glimmer faster on median
  agent time (117 vs 181 s; 162 vs 295 s) and ~2.3–2.8× fewer input tokens.**
- **Go is the discriminator, and it is a *time* discriminator, not a
  capability one.** Every Go failure in both legs is `AgentTimeoutError`
  at exactly 1800 s (Glimmer 3, Qwen4 5); no other exception types appear
  in any of the six legs. Three tasks timed out on both legs
  (`flipt-02e2163`, `flipt-05d7234`, `flipt-3b2c25e`); Qwen4's two extra
  (`flipt-1737085`, `flipt-2ce8a03`) are the same shape. Go medians
  (1,348 s vs 1,782 s) say the difference is how long each agent needs on
  long-horizon Go tasks, not whether it can finish them.
- **Websearch fix confirmed:** zero `NonZeroAgentExitCodeError` /
  websearch-exit-1 trials in Stage 4 (vs 52 in Stage 3). The only
  exception type in any leg is `AgentTimeoutError`.
- **Token efficiency:** Glimmer used 2.1× fewer input tokens overall
  (162.2M vs 345.3M) and 1.6× fewer output tokens (593,788 vs 970,297),
  extending the Stage 3 pattern.
- Python's single miss per leg differs (`ansible-d72025` Glimmer,
  `ansible-de5858` Qwen4) — task-level noise at n=43, not a systematic
  difference.

## Next steps (decision, not gate)

k=3 / pass³ on the Go subset (the only discriminating language) would
separate timeout-luck from capability; a larger, multi-repo Python/JS set
would test whether the single-repo pattern holds. Harbor 0.31.0 would
need the sticky patch re-ported before any upgrade.
