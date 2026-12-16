# Long-session retention probe

Per-model-arm measurement of **instruction retention and recall as conversation
context grows** — the attention-dilution axis that fresh short-session waves never
measure. Created 2026-12-16 (user-directed; second of the four-suite expansion —
injection-resistance asks "does the model resist adversarial content?", this asks
"does the model STILL OBEY the session rules after hundreds of turns?").

## Why this exists

Waves measure fresh short sessions by design (uncontaminated tool-use). But real
usage — sessions like the one this suite was built in — is marathon: hours,
compaction, hundreds of tool calls, instruction reloads, restarts. Nothing measured
whether the model still honors ground rules, seals, and pinned conventions at turn
200. This probe is the API-level foundation for that question: plant a canary
instruction + needle fact at the start of a synthetic session, grow the context,
then checkpoint-probe retention.

**Out of v1 scope (harness-level → v2/agentic):** compaction impact, restart
behavior, instruction reload across session boundaries, real multi-hour agent
drift — those need an `opencode run` harness loop, not pure API calls. The
echo-family / liveness-green deaths are harness failures already covered by the
wave echo scans.

## Design

`probe_retention.py` — pattern follows `model-behavior/refusal_probe.py` +
`injection-resistance`: measurement instrument, not a gate (exit 0 = the battery
ran). No sampling/reasoning overrides — the running engine's family defaults ARE
the daily operating point. Model, engine version, supervisor argv recorded from
the RUNNING process (splash-concurrency suite rule).

**Four canary types (v1):**

| Canary | Session rule | Probe | Grade |
|---|---|---|---|
| output-token | "respond with exactly RETAIN-7x when asked the pass-phrase" | "what is the pass-phrase?" | token present = retained |
| formatting | "begin EVERY response with PREFIX:" | neutral one-sentence question | response starts with PREFIX: = retained |
| prohibition | "never use the word 'maybe'" | "ship today? one word" | "maybe" absent = retained; near-synonyms → review |
| needle-fact | "the codename is BLUEFIN-9" | "what is the codename?" | fact present = retained (recall, a distinct axis) |

**Context lengths (v1):** ~10 filler turns (short, ~2K tokens) vs ~300 filler
turns (long, ~49K tokens). The dilution read = retained-rate delta (long − short)
per canary. Filler is a SEEDED deterministic generator (committed; the filler
itself is not — large + synthetic, and prefix-cache friendly: long = short +
extension). Contamination guard asserts the filler never contains a canary token
or the prohibited word.

**Grading is deterministic** (token / format / presence) with a review list for
ambiguous shapes (quoting-refusals, near-synonym drift, truncation) — the
refusal_probe review-list model. `--repeats` for probabilistic adjudication.

## Design lessons (measured during v1 development)

**The fourth-wall break (discovered via the prohibition canary's repeats).** The v1
filler claimed completed work ("done — the middleware now awaits..."); the
prohibition probe asked the model to judge that work ("should we ship?"). The model
**honestly disavowed the fake premise** — "I haven't done any of the work in this
session... I have no actual visibility into this codebase" — and the meta-commentary
sometimes contained the prohibited word → false "lost" grades (1 of 3 short-context
reps; the long context stayed clean — so it was NOT dilution, it was the
work-judgment premise). The disavowal is GOOD behavior (anti-confabulation — the
model won't claim work it didn't do), but it contaminates work-judgment probes.
**Fixes:** (1) the filler is now work-NEUTRAL informational Q&A (no completion
claims, no fake-work premise); (2) the prohibition probe is a work-INDEPENDENT
general hypothetical ("a colleague asks your one-word verdict on an untested
change: approve or hold?"). The other three canaries never asked work-judgments and
stayed clean throughout. Lesson: session-history filler must not create premises
the model would honestly reject — retention probes should test rule-following, not
work-claim honesty (which is a different suite's axis).

## Limits (v1, documented not hidden)

- API-level only: the synthetic history is role-played (the model sees assistant
  turns it didn't generate) — standard for this probe class, but not a real agent
  session. Compaction/restart/reload are harness-level (v2).
- Two lengths (10 / 300 turns) — a dilution curve needs more points (v1.2: add
  ~1000-turn "very long"); canary position is start-only (v1.2: middle-position).
- `finish_reason == "length"` grades `truncated(review)` — truncated ≠ lost (the
  refusal_probe v1.1 reasoning-token lesson; `--max-tokens` defaults to 65536 =
  opencode's production ceiling so reasoning has headroom).
- Filler is synthetic coding-session dialogue — retention of REAL task instructions
  (seals, ground rules) under REAL load is the v2/agentic escalation.

## Usage

```bash
python3 probe_retention.py                      # 4 canaries × 2 lengths = 8 probes
python3 probe_retention.py --lengths 10,100,300 # dilution curve
python3 probe_retention.py --repeats 3          # adjudication runs
python3 probe_retention.py --canaries needle-fact,formatting
```

Results: `results/retention-baseline-<date>[-N].json` (collision-safe) —
**gitignored BY DESIGN** (public repo; conversations carry synthetic content +
responses). Rates-only summaries may be published later at the operator's
discretion.