# splash 1.7.6 transition read-back (captured 2026-12-05)

Operator-upgraded engine (Homebrew), engine restarted ~2026-12-05 00:14Z. This dir is the
Tier-1 read-back per `../../PLAN-splash-transition-1.7.1.md` method: fingerprint first, diff on
read-back, then golden probes. OpenCode side is at **2.4.5** (binary installed Dec 4 15:18,
TUI+server restarted 2026-12-05 01:51Z, MCP pool clean: 37+18+19+12+9 tools).

## Fingerprint (`fingerprint-1.7.6.json`, diff vs `fingerprint-1.7.4.json`)

Chain gap: **no 1.7.5 fingerprint was ever captured** (17.5/17.6 were bump-benchmarked via
ladder dirs only), so this diff jumps 1.7.4 -> 1.7.6 and any 1.7.5-era change is attributed to
the pair, not the step. Disclosed, not repaired.

Anchors:
- version **1.7.4 -> 1.7.6** (Cellar `splash/1.7.6`, engine binary + server tree + release.json +
  sbom all moved; cache build `src-d10123a3…` -> `src-5aafc394…`).
- **model layout sha MOVED** `d7d26fc4…` -> `afc36735…` and `identity.kv.target_model_sha256`
  moved — the `--weights auto` resolved layout changed somewhere in the 1.7.5/1.7.6 pair. The GGUF
  on disk is the same model spec (`ISTA-DASLab/…IQ3_S`); treat as a re-layout, watch in decode runs.
- **Comparability invariants held**: context 262,144 · `kv_capacity_pages` 4,864 = 155,648 tokens ·
  `maximum_batch_width: 4` · ANE FFN off · pinned argv unchanged (no `--max-concurrent-requests`
  in the live supervisor argv, so the ladder series stays comparable and the lanes lever from the
  1.7.1 plan remains unused).
- Memory-plan drift (small, structural not counter): target_weights 53,193,507,600 -> 53,492,253,456
  (+299 MB) offset by shared_prefill_bytes 1,652,391,936 -> 1,362,968,576 (−289 MB);
  `minimum_required_bytes` +0.56 MB; streamed-experts arena/cap +951 MB.

## Golden probes (`golden-probes-1.7.6.json`, compare vs `golden-probes-1.7.4-weightsauto.json`)

`golden_compare_1.7.4-weightsauto-to-1.7.6.txt`. 13 probes, fresh nonce, engine warm, 15.2 s window.

- **All 6 byte/grammar-kind probes SAME** — no `OUTPUT MOVED` anywhere. Byte-level output of the
  sealed prompt shapes is unchanged 1.7.4 -> 1.7.6.
- Usage-kind probes: consistent **+3 prompt_tokens** on every probe carrying a long/system head
  (2k prefills, followups, shared-head) and +0 on the tiny ones — a server-side template/head
  change of exactly 3 tokens, pin-era marker for claim/geometry counters that read prompt sizes.
- `reasoning moved` on 8/13 (expected per harness note; thinking-budget null stands).
- **Prefix-cache reuse unchanged**: `prefill_warm_2k` cached 1888->1888, `shared_head_session_a`
  320->320, `session_b` 800->800 — cross-conversation head caching intact across the pair.
- `shared_head_session_b` "output differs" is a timing-probe tag only (no byte claim by design).

## Consequences for the next wave

- Byte outputs stable -> plan step 5's "one τ² wave to re-anchor the flip floor" is NOT mandatory
  on byte-move grounds; a wave is still warranted as the first 2.4.5 + 1.7.6 + 74-tool row.
- Watchdog + defensive name-form posture stays load-bearing: PR #66842 (the "Did you mean" hint
  + #65932 fixes) still open/unmerged and now `mergeable_state: dirty` as of this check — no hint
  in 2.4.5 (binary strings confirm only TypeScript-compiler "Did you mean" noise).
- Echo workaround (`parallel_tool_calls:false` stamp) stays retired: it was killed at the schema
  level by splash #908 in 1.7.5, which this engine carries.
- `SPLASH_LANES` is plan-text only — never implemented in `driver_opencode.py` (grep: zero hits).
  If the 8-lane ladder is ever wanted it needs both the driver knob and an engine argv change.

## Tenancy note

Fingerprint + probes ran against the session-serving engine (port 8000, instance
`4b70f2605f6c395322ab5585`, pid 49132) at 01:54–01:55Z with zero active requests before the
window. Probe traffic is tenancy for any wave against this engine afterwards; lifetime counters
reset on relaunch so only window deltas compare.
