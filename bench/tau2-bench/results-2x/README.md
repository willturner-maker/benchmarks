# tau2 2.x series (ACTIVE) — second declared instrument

Runs under **tau2 v2.0.0** (~/tau2-bench-v2, tag v2.0.0 = 989d328, uv venv python 3.12.16) via
`run_wave_2x.sh`. Separation from the ARCHIVED 1.x series (../results/) is intentional and
permanent: scores across the two series are never comparable (upstream declaration).

Regime facts (full detail in AGENTS.md): `--benchmark text --language en` (the six-language
default is NOT what we run); communicate judge redirected to the local engine via
`--communicate-judge` (declared self-judge confound); NL-assertion judge is cloud-hardcoded →
tasks with real nl_assertions excluded dynamically (retail EN 34/50 free, telecom 50/50,
airline no NL criteria); TRIALS defaults to 3; results here per wave dir
(`results-2x/<date>-<wave>/`). The FIRST full run validates the summarize --sim-subdir glue
end-to-end (smoke-proven 2026-12-07: airline en 1 task, 100% complete, fully local).