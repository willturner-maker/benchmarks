# ARCHIVED — tau2 1.x series (frozen 2026-12-07)

This directory holds the results of the **tau2 v1.0.1 instrument series** (the determinism/
width-control probes before 30c, through 35a/35b). The series is CLOSED as of 2026-12-07 by
operator decision: newer models run under **tau2 v2.0.0 as a second declared instrument**.

- These results are frozen history: do not append, do not re-run into these dirs.
- Do NOT compare these scores to 2.x scores — upstream v2.0.0 declares: "Scores are not
  comparable with 1.x" (semantic communicate judging, NL-assertion judge change, task
  replacements, folded lookups; "No flag combination reproduces 1.0.1 inputs exactly").
- The 1.x instrument (~/tau2-bench @ v1.0.1 = fc0055dc + run_wave.sh + summarize.py default
  path) stays byte-stable for reproduction.
- Nothing was moved: path citations in RECORDs resolve here as-is.
- NEW 2.x runs live in ../results-2x/ (run_wave_2x.sh against ~/tau2-bench-v2 @ v2.0.0).