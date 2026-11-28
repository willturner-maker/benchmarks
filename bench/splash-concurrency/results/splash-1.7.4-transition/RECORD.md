# Splash 1.7.3 -> 1.7.4 transition (2026-11-28) — Tier-1 quiet; flagged probe resolved toward the historical mode (8/8); both epoch-batch flags measured byte-neutral

Tier-1 transition wave per the 1.7.1-transition protocol (same method as
`../splash-1.7.3-transition/`): engine fingerprint diff + golden probes re-run against the daily
:8000 instance (pinned argv, now + `--shutdown-timeout 15s`; verified ready, model loaded from
cache, cold persistent cache as the release requires). **Bundled epoch decision (per plan):**
two experiment arms on separate ports measured the deferred 1.7.4 flags in the same window,
so the cache-namespace cold start happens once.

## Tier-0 — fingerprint diff (`fingerprint_diff_1.7.3-to-1.7.4.txt`)
- Moved as expected for a release: cellar path, engine binary sha, release.json, sbom, install
  receipt, server tree digest, cache build id.
- **Same anchors**: max context 262,144; batch width 4; `ane_ffn.state` off — the applicability
  surface unchanged (diff's anchor lines print `None -> None` for the three hash anchors — a
  key-name lookup quirk; the raw fields above show them MOVED, consistent with a release bump).
- **Model content proven unchanged** (same procedure as the 1.7.3 transition): resolved-store
  `model.json` blob digests include `4c1eb2ce…` and `316b46f3…` — the exact HF content-hash
  blobs cited in the 1.7.3 record (content-addressed cache, source links Oct 24). The
  `loaded_model_layout_sha256` / `kv.target_model_sha256` move is engine-side, and 1.7.4's own
  notes predict it: the cache namespace now names weight formats, and installation records are
  rewritten once. `memory_plan.budget.shared_prefill_bytes` moved -31.4 MiB alongside.
- New /status fields confirmed live: `identity.cache.activations=auto`,
  `identity.cache.cached_states=int8`, `memory_plan.budget.concurrent_requests=1` (cold-cache
  memory-plan view at capture time; not a capacity claim).

## Tier-1 — golden probes (`golden_compare_1.7.3-to-1.7.4.txt`, nonce t174-20261128)
- Within-build floor: 8/8 byte probes self-reproduce (the 1.7.3 capture's floor was 7/8 — the
  bimodal probe reproduced *within* the 1.7.4 build).
- Cross-epoch: **7/8 byte probes byte-identical to 1.7.3**; grammar payloads agree (only
  reasoning lengths move — the documented within-build floor); followup 63/72 calibration holds
  (63/63, 71/72); no capacity/grammar regressions.
- The 8th, `toolcall_nested_stream`, is the **documented bimodal probe** (1.7.3 record: 7:1 mode
  at the optional-`flags`-field boundary). 1.7.4's capture landed on the historical canonical
  args sha `e4d3945c…` — the 1.7.1-era mode. Re-quantified with the same disclosed procedure
  (captured body re-POSTed 8x, temp 0, stream off): **8/8 canonical on 1.7.4** vs 7:1 on 1.7.3.
  The epoch moved the probe *toward* the historical output, and its within-epoch reproducibility
  at that boundary improved. Not an epoch shift.
- Side observation (favorable, disclosed): `shared_head_session_a` cached 0 -> 320 tokens — 1.7.4's
  prompt-head state caching now serves the first session in a fresh capture; timing probes carry
  no byte claim.

## Epoch-batch flag arms (experiment engines, :8124/:8125, sequential, `--max-memory 22G` —
disclosed deviation: host couldn't seat 30G arms beside the running :8000 instance; probes fit
their KV fully inside either budget, and byte physics is memory-budget-independent at this size)
- **`--cached-states exact`** (`golden-probes-1.7.4-exactstates.json`, verified live via
  `/status identity.cache.cached_states=exact`): **all byte probes SAME vs the 1.7.4 default
  arm** (8/8 self-repro, and the bimodal probe holds the canonical args in both arms). Behaviorally
  neutral on the probe set; its advertised benefit (near-tie recalls in long cached conversations)
  is out of scope for 8 short probes and belongs to a tau2-style test.
- **`--weights auto`** (`golden-probes-1.7.4-weightsauto.json`; layout hash moves as the release
  notes predict for the weights namespace): **all byte probes SAME vs the 1.7.4 default arm** —
  consistent with the release's "decode bit-identical" claim on this model. Grammar payloads
  agree; reasoning-length moves match the floor.

## Verdict
**1.7.4 is behaviorally quiet for the pinned config** on the 1.7.3-epoch reference surface:
7/8 byte probes identical, the 8th a documented lottery that resolved fully toward the historical
mode (8/8), grammar/tool emission clean, and the fingerprint's identity moves fully attributed to
engine-side relabeling with model content proven unchanged. The epoch adds cache improvements
(head-state caching, crash-recovery persistence) that change *cache economics*, not outputs.

Flag decisions the evidence supports (operator's call for the daily pin):
- `--weights auto`: byte-neutral here, memory + decode wins upstream — **adopt candidate** for the
  pinned argv (one extra cache-namespace cold start, already sunk in this transition window).
- `--cached-states exact`: byte-neutral here but benefit unproven at probe scale — **bench-only
  candidate**, test with a tau2 replay before daily adoption.

## Files
- `fingerprint-1.7.4.json`, `fingerprint_diff_1.7.3-to-1.7.4.txt`
- `golden-probes-1.7.4.json` (+ exactstates, + weightsauto captures)
- `golden_compare_1.7.3-to-1.7.4.txt`, `golden_compare_1.7.4-int8-to-exactstates.txt`,
  `golden_compare_1.7.4-original-to-weightsauto.txt`
- The 8x bimodal repeat ran inline in this session (args sha tallies above).
