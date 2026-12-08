#!/usr/bin/env python3
"""BFCL effort companion — the scorer's board-schema effort columns + an engine-log token profile.

WHY (2026-12-07 portfolio decision B+C): BFCL rows were accuracy-only locally while the
official board carries effort columns (Total Cost $, Latency Mean/StdDev/95th). The BFCL
scorer ALREADY produces those columns in its board-schema output (score/data_overall.csv,
copied to the wave scratch by run_bfcl.sh step 6) — this script harvests them, plus a
token-level profile reconstructed from the splash engine log for the run's window.

Inputs (env):
  WAVE        run label (e.g. bfcl-37a-2026-12-07)
  WAVE_DIR    wave scratch dir (must contain data_overall.csv — copied per run)
  RESULTS     published results JSON (for window_utc + overall echo)
  ENGINE_LOG  splash engine log (default ~/Library/Logs/splash/splash.out.log)
  OUT         output path (default: alongside RESULTS, results-$WAVE-effort.json)

Output: results-$WAVE-effort.json (COMPANION file — the published results JSON stays
schema-stable for the dashboard generator).

Engine-profile method (and its audit trail):
  Done lines in the log carry `input/cached/output/TTFT/tok-s` per request. BFCL calls are
  classified as input < 80,000 tokens — co-tenant separation: operator-session and tau2-
  class requests run >=100K (observed co-tenant max 671,759), while BFCL's largest
  categories cap below 80K. The separation is auditable via the reported size histogram.
  Log lines carry NO date, so the window filter assumes a single engine start within the
  day — verified via the restart count (`Started · request 1 ·` occurrences); >1 start
  marks the profile unverified rather than guessing.

Board-method note (verified 2026-12-07 against the 109-row board snapshot):
  The scorer's "Overall Acc" column IS the board-schema aggregate — our published
  composite equals it by construction (same pipeline, same eval commit f7cf735), so
  local rows compare DIRECTLY against board rows (e.g. Qwen3-30B-A3B-Instruct-2507 (FC):
  41.39% / $5.62 / 5.95 s mean — board snapshot 2026-11-24). The board page's "unweighted
  average of sub-categories" wording does NOT describe the scorer's actual weighting
  (neither group columns nor leaf columns average to the published Overall on anchor
  rows — it is task-weighted by the scorer). Compare composites like-for-like; never
  re-derive by hand from the displayed columns.

Cost caveat: the wrapper registers input_price=output_price=None, so the scorer's
Total Cost is its own estimate for local serving — report it as "scorer-estimated",
never as API-equivalent pricing. Latency columns are per-TASK wall (mean × official-set
size ≈ run wall — verified: 1.63 s × 4,441 ≈ the 2 h window); they are infrastructure-
bound, so never compare them across local vs board-run infrastructure without that note.

Usage: WAVE=... WAVE_DIR=... RESULTS=... python3 bfcl_effort.py
       (run_bfcl.sh step 6b calls it automatically; non-fatal)
"""
import csv, json, math, os, pathlib, re, sys
from datetime import datetime
from zoneinfo import ZoneInfo

HERE = pathlib.Path(__file__).resolve().parent
WAVE = os.environ.get("WAVE", "?")
WAVE_DIR = pathlib.Path(os.environ.get("WAVE_DIR", "."))
_res_env = os.environ.get("RESULTS", "").strip()
RESULTS = pathlib.Path(_res_env) if _res_env else None
ENGINE_LOG = pathlib.Path(os.environ.get(
    "ENGINE_LOG", str(pathlib.Path.home() / "Library/Logs/splash/splash.out.log")))
_out_env = os.environ.get("OUT", "").strip()
if _out_env:
    OUT = pathlib.Path(_out_env)
elif RESULTS:
    OUT = RESULTS.parent / f"results-{WAVE}-effort.json"
else:
    OUT = HERE / f"results-{WAVE}-effort.json"
BFCL_INPUT_MAX = int(os.environ.get("BFCL_INPUT_MAX", "80000"))
LOCAL_TZ = ZoneInfo(os.environ.get("LOCAL_TZ", "America/Los_Angeles"))
UTC = ZoneInfo("UTC")

DONE_RE = re.compile(
    r"^(\d{2}:\d{2}:\d{2}) Done · request (\d+) · input ([\d,]+) · cached ([\d,]+)"
    r"(?: · deduplicated ([\d,]+))? · output ([\d,]+) · tools (\S+) · TTFT ([\d.]+)s · ([\d.]+) tok/s")


def num(s):
    try:
        return float(str(s).replace("%", "").replace(",", "").replace("$", ""))
    except Exception:
        return None


def pct(sorted_vals, p):
    if not sorted_vals:
        return None
    i = min(len(sorted_vals) - 1, max(0, math.ceil(p / 100 * len(sorted_vals)) - 1))
    return sorted_vals[i]


def main():
    out = {"wave": WAVE, "generated": datetime.now(UTC).isoformat(timespec="seconds"),
           "method": {"bfcl_input_max": BFCL_INPUT_MAX,
                      "note": "BFCL calls = engine-log Done lines in the run window with input < threshold; co-tenant separation auditable via the size histogram"}}

    # ── 1. scorer effort columns (board schema, per-task basis) ──────────────
    csv_path = WAVE_DIR / "data_overall.csv"
    if csv_path.is_file():
        rows = list(csv.DictReader(open(csv_path)))
        if rows:
            r = rows[0]
            out["scorer_effort"] = {
                "model_row": r.get("Model"),
                "overall_acc": r.get("Overall Acc"),
                "cost_usd_scorer_estimated": num(r.get("Total Cost ($)")),
                "latency_mean_s": num(r.get("Latency Mean (s)")),
                "latency_stddev_s": num(r.get("Latency Standard Deviation (s)")),
                "latency_p95_s": num(r.get("Latency 95th Percentile (s)")),
                "basis": "scorer data_overall.csv (board schema); latency is per-TASK wall; cost is the scorer's own estimate (wrapper registers prices None)",
            }
    else:
        out["scorer_effort"] = None
        out["scorer_effort_note"] = f"missing {csv_path} — was the run's step-6 CSV copy skipped?"

    # ── 2. run window from the published JSON ─────────────────────────────────
    win_local = None
    window_s = None
    if RESULTS and RESULTS.is_file():
        res = json.load(open(RESULTS))
        w = res.get("window_utc") or ""
        m = re.match(r"^(\S+) -> (\S+)$", w.strip())
        if m:
            t0 = datetime.fromisoformat(m.group(1).replace("Z", "+00:00")).astimezone(LOCAL_TZ)
            t1 = datetime.fromisoformat(m.group(2).replace("Z", "+00:00")).astimezone(LOCAL_TZ)
            win_local = (t0, t1)
            window_s = (t1 - t0).total_seconds()
        out["overall_echo"] = res.get("outcome_overall")
    if win_local is None:
        out["engine_profile"] = None
        out["engine_profile_note"] = "no parseable window_utc in the published results JSON"
        OUT.write_text(json.dumps(out, indent=1) + "\n")
        print("wrote", OUT, "| scorer_effort:", "ok" if out.get("scorer_effort") else "MISSING",
              "| engine_profile: no window")
        return

    # ── 3. engine-log token profile ───────────────────────────────────────────
    if not ENGINE_LOG.is_file():
        out["engine_profile"] = None
        out["engine_profile_note"] = f"engine log absent: {ENGINE_LOG} (rotated?)"
        OUT.write_text(json.dumps(out, indent=1) + "\n")
        print("wrote", OUT, "| engine_profile: log absent")
        return

    restarts = 0
    calls, cotenant = [], []
    t0h, t1h = win_local[0].strftime("%H:%M:%S"), win_local[1].strftime("%H:%M:%S")
    d0, d1 = win_local[0].date(), win_local[1].date()
    # clock-only log format: a window crossing local midnight needs the OR filter
    # (t0h <= X <= t1h is unsatisfiable when t1h < t0h). Sound while the log spans a
    # single continuous engine session (restart-count guard below).
    crosses_midnight = t1h < t0h
    with open(ENGINE_LOG, errors="replace") as f:
        for line in f:
            if "Started · request 1 ·" in line:
                restarts += 1
            if " Done · request " not in line:
                continue
            m = DONE_RE.match(line)
            if not m:
                continue
            hhmmss = m.group(1)
            # single-start assumption: match on clock window; date-ambiguous logs flagged below
            if crosses_midnight:
                in_win = hhmmss >= t0h or hhmmss <= t1h
            else:
                in_win = t0h <= hhmmss <= t1h
            if not in_win:
                continue
            rec = {"req": int(m.group(2)), "input": int(m.group(3).replace(",", "")),
                   "cached": int(m.group(4).replace(",", "")),
                   "output": int(m.group(6).replace(",", "")),
                   "ttft": float(m.group(8)), "tok_s": float(m.group(9))}
            (calls if rec["input"] < BFCL_INPUT_MAX else cotenant).append(rec)

    prof = {"window_local": f"{d0} {t0h} -> {t1h} (America/Los_Angeles)", "window_s": round(window_s or 0),
            "log_restart_count": restarts,
            "profile_unverified_multi_start": restarts > 1,
            "window_crosses_midnight": crosses_midnight,
            "filter": f"input < {BFCL_INPUT_MAX} (co-tenant separation)"
                      + ("; midnight-crossing OR-filter on clock window" if crosses_midnight else ""),
            "bfcl_calls": len(calls), "cotenant_calls_excluded": len(cotenant)}
    if cotenant:
        sizes = sorted(c["input"] for c in cotenant)
        prof["cotenant_input_sizes"] = {"min": sizes[0], "median": pct(sizes, 50), "max": sizes[-1]}
    if calls:
        ti = sum(c["input"] for c in calls); tc = sum(c["cached"] for c in calls)
        to = sum(c["output"] for c in calls)
        ttfts = sorted(c["ttft"] for c in calls)
        toks = sorted(c["tok_s"] for c in calls)
        prof["tokens"] = {"in": ti, "out": to, "cached": tc,
                          "cache_hit_pct": round(100 * tc / ti, 1) if ti else None}
        prof["per_call_mean"] = {"in": round(ti / len(calls)), "out": round(to / len(calls)),
                                 "cached": round(tc / len(calls))}
        prof["ttft_s"] = {"mean": round(sum(ttfts) / len(ttfts), 2), "p50": pct(ttfts, 50), "p95": pct(ttfts, 95)}
        prof["decode_tok_s_median"] = pct(toks, 50)
        prof["in_per_second"] = round(len(calls) / (window_s or 1), 2)
    else:
        prof["note"] = "no BFCL-classified calls in the window — log rotated, window mismatch, or filter mis-set (see cotenant sizes)"
    out["engine_profile"] = prof
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    se = out.get("scorer_effort") or {}
    print(f"wrote {OUT} | scorer: ${se.get('cost_usd_scorer_estimated')} lat_mean={se.get('latency_mean_s')}s "
          f"| engine: {prof.get('bfcl_calls')} calls, in={prof.get('tokens', {}).get('in')}, "
          f"out={prof.get('tokens', {}).get('out')}, cache={prof.get('tokens', {}).get('cache_hit_pct')}%")


if __name__ == "__main__":
    main()