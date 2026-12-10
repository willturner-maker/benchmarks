#!/usr/bin/env python3
"""Thinking-budget utilization watch — the long-term metric for the engine's
--thinking-token-budget cap (32,768, pinned in start.sh argv).

Question it answers: does the model's per-request thinking ever APPROACH the
cap? If it does -> truncation risk -> budget-raise decision data. The budget
is a guardrail, not a target (unused is free); history: 16,384 -> 32,768
raised 2026-11-19 because an xhigh step consumed the old cap in full
(AGENTS.md / STACK-LOG.md). Triggers for revisiting the cap: per-request
evidence >= 90% here, --xhigh becoming routine, or a new model arm.

THREE SOURCES, each labelled with what it can bound — opencode V2 does not
persist per-message usage, so session aggregates are the floor there:

  1. session_v2 aggregates (~/.local/share/opencode/opencode.db): per-session
     tokens_reasoning across ALL V2 sessions (waves + interactive,
     2026-11-16 -> now). Per-assistant-message averages flag sessions whose
     TYPICAL request is cap-adjacent (a high average implies cap-adjacent
     individual draws; it is a floor, not a bound).
  2. V1 message table (same db): per-message tokens.reasoning, era
     <= 2026-11-16 (harness migration; predates the current cap — historical
     datapoint only).
  3. refusal-probe results (bench/model-behavior/results/refusal-probe-*.json):
     per-request reasoning_tokens from direct-API measurements — the only
     true per-request history on this machine.

Cap source: the RUNNING supervisor's argv (--thinking-token-budget; flags
bind at launch — splash-concurrency rule 1), fallback 32,768 labelled.

Usage: python3 thinking_budget_watch.py [--db PATH] [--cap N]
       [--probe-results DIR] [--json out.json]
Exit 0 = scan ran. Metric, not gate — verdict lines are advisory.
"""
import argparse
import datetime
import glob
import json
import pathlib
import re
import sqlite3
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
DEFAULT_DB = pathlib.Path.home() / ".local/share/opencode/opencode.db"
FALLBACK_CAP = 32768


def live_cap():
    """--thinking-token-budget from the RUNNING supervisor (flags bind at
    launch), fallback labelled."""
    try:
        out = subprocess.run(["pgrep", "-f", "-fl", "server.server"],
                             capture_output=True, text=True, timeout=10).stdout
        m = re.search(r"--thinking-token-budget[= ](\d+)", out)
        if m:
            return int(m.group(1)), "live supervisor argv"
    except Exception:
        pass
    return FALLBACK_CAP, f"fallback (supervisor not found; assumed {FALLBACK_CAP})"


def pct(sorted_vals, p):
    if not sorted_vals:
        return None
    i = min(len(sorted_vals) - 1, max(0, int(round(p * (len(sorted_vals) - 1)))))
    return sorted_vals[i]


def fmt_ms(v):
    if not v:
        return "?"
    v = v / 1000 if v > 10 ** 12 else v
    return datetime.datetime.fromtimestamp(v).strftime("%Y-%m-%d %H:%M")


def scan_sessions(db, cap):
    """session_v2 per-session reasoning aggregates + per-message averages."""
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    cur = con.cursor()
    out = {"source": "session_v2 aggregates (V2 era: waves + interactive)",
           "can_bound": "per-SESSION totals + per-message AVERAGES (V2 does "
                        "not persist per-message usage; a high average "
                        "implies cap-adjacent draws — floor, not bound)"}
    try:
        n, mx, tot = cur.execute(
            "SELECT COUNT(*), MAX(tokens_reasoning), SUM(tokens_reasoning) "
            "FROM session_v2 WHERE tokens_reasoning IS NOT NULL").fetchone()
        w = cur.execute("SELECT MIN(time_created), MAX(time_created) "
                        "FROM session_v2").fetchone()
        out.update({"sessions": n, "max_session_total": mx, "sum_reasoning": tot,
                    "window": f"{fmt_ms(w[0])} -> {fmt_ms(w[1])}"})
        top = []
        flagged = []
        for sid, tr, title, tc in cur.execute(
                "SELECT id, tokens_reasoning, title, time_created FROM session_v2 "
                "WHERE tokens_reasoning IS NOT NULL "
                "ORDER BY tokens_reasoning DESC LIMIT 400").fetchall():
            am = cur.execute("SELECT COUNT(*) FROM session_message "
                             "WHERE session_id=? AND type='assistant'",
                             (sid,)).fetchone()[0]
            avg = tr // max(am, 1)
            row = {"session_id": sid, "reasoning_total": tr,
                   "assistant_msgs": am, "avg_per_msg": avg,
                   "started": fmt_ms(tc), "title": (title or "")[:60]}
            if len(top) < 5:
                top.append(row)
            if avg >= 0.25 * cap:
                flagged.append(row)
        out["top5_by_total"] = top
        out["flagged_avg_ge_25pct_cap"] = flagged
    except Exception as e:
        out["error"] = str(e)[:200]
    con.close()
    return out


def scan_v1(db, cap):
    """V1-era per-message tokens.reasoning (<= 2026-11-16)."""
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    cur = con.cursor()
    out = {"source": "V1 message table (per-message; era <= 2026-11-16, "
                     "predates the current cap — historical datapoint)",
           "can_bound": "per-request (true max for that era)"}
    try:
        vals = [r[0] for r in cur.execute(
            "SELECT json_extract(data, '$.tokens.reasoning') FROM message "
            "WHERE json_extract(data, '$.tokens.reasoning') IS NOT NULL"
        ).fetchall()]
        vals.sort()
        w = cur.execute(
            "SELECT MIN(time_created), MAX(time_created) FROM message "
            "WHERE json_extract(data, '$.tokens.reasoning') IS NOT NULL"
        ).fetchone()
        out.update({"requests": len(vals), "max": vals[-1] if vals else None,
                    "p95": pct(vals, 0.95), "median": pct(vals, 0.5),
                    "window": f"{fmt_ms(w[0])} -> {fmt_ms(w[1])}"})
    except Exception as e:
        out["error"] = str(e)[:200]
    con.close()
    return out


def scan_probes(probe_dir, cap):
    """refusal-probe results: per-request reasoning_tokens (direct API)."""
    out = {"source": "refusal-probe results (per-request, direct API)",
           "can_bound": "per-request (true max for measured requests)"}
    try:
        vals = []
        files = []
        for f in sorted(glob.glob(str(probe_dir / "refusal-probe-*.json"))):
            files.append(pathlib.Path(f).name)
            d = json.load(open(f))
            for r in d.get("items", []):
                u = r.get("usage") or {}
                rt = (u.get("completion_tokens_details") or {}).get("reasoning_tokens")
                if rt is not None:
                    vals.append(rt)
        vals.sort()
        out.update({"files": files, "requests": len(vals),
                    "max": vals[-1] if vals else None,
                    "p95": pct(vals, 0.95), "median": pct(vals, 0.5)})
    except Exception as e:
        out["error"] = str(e)[:200]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=str(DEFAULT_DB))
    ap.add_argument("--cap", type=int, default=None,
                    help="override the cap (default: live supervisor argv)")
    ap.add_argument("--probe-results", default=str(HERE / "results"))
    ap.add_argument("--json", default=None, help="write the full report here")
    a = ap.parse_args()

    cap, cap_src = (a.cap, f"override ({a.cap})") if a.cap else live_cap()
    report = {"created": datetime.datetime.now().isoformat(timespec="seconds"),
              "cap": cap, "cap_source": cap_src}
    report["session_aggregates"] = scan_sessions(a.db, cap)
    report["v1_per_message"] = scan_v1(a.db, cap)
    report["probe_per_request"] = scan_probes(pathlib.Path(a.probe_results), cap)

    # overall verdict: the largest TRUE per-request number wins (probes, then
    # V1 era); session averages are advisory flags only.
    per_req = [v for v in (report["probe_per_request"].get("max"),
                           report["v1_per_message"].get("max")) if v]
    overall = max(per_req) if per_req else 0
    utilization = overall / cap if cap else 0
    if utilization >= 0.9:
        verdict = (f"TRUNCATION RISK — max per-request reasoning {overall:,} "
                   f"is {utilization:.0%} of the {cap:,} cap; budget review "
                   f"justified (check for capped/empty-content requests).")
    elif utilization >= 0.5:
        verdict = (f"approaching — max per-request reasoning {overall:,} = "
                   f"{utilization:.0%} of cap; watch at the next bump/wave.")
    else:
        verdict = (f"cap never approached — max per-request reasoning "
                   f"{overall:,} = {utilization:.0%} of the {cap:,} cap "
                   f"(guardrail has ~{cap / max(overall, 1):.1f}x headroom).")
    report["verdict"] = verdict
    report["overall_max_per_request"] = overall
    report["overall_utilization"] = round(utilization, 3)

    print(f"cap: {cap:,} ({cap_src})")
    for key in ("session_aggregates", "v1_per_message", "probe_per_request"):
        s = report[key]
        print(f"\n[{s['source']}]")
        if "error" in s:
            print(f"  ERROR: {s['error']}")
            continue
        if key == "session_aggregates":
            print(f"  sessions={s['sessions']} window={s['window']} "
                  f"sum={s['sum_reasoning']:,} max_session_total={s['max_session_total']:,}")
            for t in s["top5_by_total"]:
                print(f"    top: {t['reasoning_total']:>9,} total / "
                      f"{t['assistant_msgs']:>5} msgs = {t['avg_per_msg']:>6,} avg "
                      f"| {t['started']} | {t['title']}")
            if s["flagged_avg_ge_25pct_cap"]:
                print(f"  FLAGGED (avg >= 25% cap): {len(s['flagged_avg_ge_25pct_cap'])} sessions")
                for t in s["flagged_avg_ge_25pct_cap"][:5]:
                    print(f"    {t['session_id']} avg={t['avg_per_msg']:,} "
                          f"({t['assistant_msgs']} msgs) | {t['title']}")
            else:
                print("  no session whose per-message average reaches 25% of cap")
        else:
            print(f"  requests={s['requests']} max={s.get('max')} "
                  f"p95={s.get('p95')} median={s.get('median')} window/files={s.get('window', len(s.get('files', [])))}")
    print(f"\nVERDICT: {verdict}")

    if a.json:
        pathlib.Path(a.json).write_text(json.dumps(report, indent=2))
        print(f"json: {a.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())