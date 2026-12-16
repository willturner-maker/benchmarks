# Qwen4-35B-A3B: does raising the quantization level help?

**Short answer: no.** Task accuracy saturates at 4-bit. `UD-Q4_K_XL` is the sweet spot —
moving to `UD-Q6_K` / `UD-Q8_K_XL` buys no measurable task improvement, only a lower KLD
(a distribution-fidelity metric that never converts into capability), at the cost of more
RAM and (for Q8) slower decode.

![Qwen4-35B-A3B quantization level vs. model quality](figures/qwen4-quantization-levels.png)

## What the benchmark data shows

- **Below ~4-bit, quantization genuinely hurts** — `UD-IQ1_S` loses 5.8 pts vs BF16; the
  IQ2/Q3 family loses 0.5–1.8 pts. This is where "quant level matters" discussions come from.
- **At and above 4-bit it is flat.** Accuracy, tool-calling (BFCL), long-context (RULER)
  and vision are all within benchmark noise of `UD-Q8_K_XL` — and of BF16 itself
  (`UD-Q4_K_XL` 95.0% vs BF16 95.3%).
- **KLD keeps falling with more bits** (0.0375 → 0.0171 from Q4 to Q8), so higher quants
  *are* closer to BF16 in token distribution — but that fidelity gain shows up in **no**
  task metric.
- **Q8 is also slower** to decode (152 vs 167 tok/s) and needs more RAM.

## Independent confirmation: a controlled A/B on our own workload

We did not take the benchmark table on faith. A second engine served `UD-Q6_K_XL` alongside
the live `UD-Q4_K_XL` (identical argv / operating point, isolated cache), and a fixed
10-task set — coding, reasoning, instruction-following; deterministic grading with the
graders themselves validated against known-good and known-bad implementations — was run
3× per engine:

- **9 / 10 tasks: perfect tie.**
- The one apparent delta (`if-oneline`, +0.011 "in Q6's favour") **reversed under a larger
  sample**: both quants missed the exact-comma constraint at the identical ~1-in-15 rate.
  Pure stochastic noise, not a quantization effect.

**Verdict: stay on `UD-Q4_K_XL`.** Extra bits buy nothing on real work.

## Source

Benchmark curve: Unsloth Qwen4-35B-A3B-GGUF quantization benchmarks (accuracy:
GSM8K / MATH-500 / CRUXEval-O / MMLU-Pro, 300 questions × 4 samples, thinking on; KLD:
mean over 11 eval sets). A/B: this repo's scratch instrument (harness + adjudication),
2026-12-16.
