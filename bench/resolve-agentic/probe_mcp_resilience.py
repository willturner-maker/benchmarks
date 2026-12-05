#!/usr/bin/env python3
"""Fault-injection probe: does opencode 2.4.4's experimental.mcp_resilience flag
(and the shipped #67852 in-flight retry) actually carry MCP tools through a dropped
connection — the #65932 symptom family?

Why this probe exists: sealed waves 30c/30d logged ZERO in-wave pool failures, so a
standard wave cannot measure the recovery vehicle — there is nothing to recover FROM.
This probe KILLS the stdio MCP server processes mid-session and classifies what the
session then does with its tool surface.

Design per run:
  * fresh cwd per run (opencode run caches per-cwd project config — never reuse),
  * sealed config IMPORTED from wave_driver_f1f2_opencode_v2.trial_config()
    (identical provider/model/MCP/permissions semantics to a real trial), plus the
    arm's experimental block: {"mcp_resilience": true} for the ON arm, nothing for
    the OFF arm (GET /api/experimental/flag: flags not listed are off),
  * prompt makes ~40 sequential lightweight MCP calls (project_manager list);
    tool_use events are stamped with ARRIVAL time from a live stdout reader, so
    before/after-kill classification is on the real timeline,
  * kill scoping by PID DIFF: snapshot MCP-pattern PIDs before launch, snapshot
    again after launch, and SIGKILL only the NEW PIDs (the servers this run owns).
    The interactive host's servers can never be touched,
  * at t=KILL_AT: kill -9 the session's stdio MCP children once; let the session
    run to timeout; classify:
      RECOVERED      — calls succeed after the kill (the flag's actual claim)
      STAYED-BROKEN  — calls continue but all error
      NO-POST-CALLS  — session stopped calling (spiral/death class)
      NO-KILL        — window missed (session finished before kill_at)

Arms: off xN and on xN, interleaved (off0,on0,off1,on1) for drift balance.
All artifacts land under --out; this script commits nothing.

2.4.5-era re-point (2026-12-05): the experimental.mcp_resilience flag is GONE from the
binary (string count 3 -> 0, PR #67926) and the off-path code is deleted, so on 2.4.5+
the in-run A/B collapses — the probe auto-detects this (wd_pin_supports_resilience_flag:
raw byte scan of the resolved binary) and runs both arms on the unconditional 2.4.5 path,
which is then compared against the SEALED 2.4.4 numbers (OFF 0/97 vs ON 106/106
post-kill recovery). If 2.4.5's default path recovers like the sealed ON arm, the
drop-persistence became unconditional and #65932's vehicle question is answered at the
binary level; watchdog posture can then be re-decided (bump doc item 6).

Usage: python3 probe_mcp_resilience.py [--n 2] [--kill-at 25] [--timeout 300]
                                        [--out results/mcp-resilience-probe-YYYY-MM-DD]
"""
import argparse, json, os, pathlib, re, shutil, signal, subprocess, sys, threading, time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import wave_driver_f1f2_opencode_v2 as wd  # sealed config + model constants (no side effects at import)

OPENCODE = str(pathlib.Path.home() / ".opencode" / "bin" / "opencode")
MCP_PATTERNS = (
    re.compile(r"davinci-resolve-mcp/src/server\.py"),
    re.compile(r"davinci-resolve-advanced-mcp\.mjs"),
    re.compile(r"ResolveMCP"),
)

PROMPT = (
    "Do exactly this and nothing else: call the tool named EXACTLY "
    "'davinci-resolve_project_manager' (underscore join — the name as registered) "
    "with arguments {\"action\": \"list\"}, 40 times in a row, ONE call per step. "
    "Your entire text response per step is just 'N: <k> projects'. Do not stop "
    "early, do not summarize, do not use any other tool. If a call errors, reply "
    "'N: ERROR' and immediately attempt the next number anyway. After the 40th "
    "call, reply DONE."
)


def mcp_pids():
    res = subprocess.run(["ps", "-axo", "pid,command"], capture_output=True, text=True)
    pids = {}
    for line in res.stdout.splitlines():
        parts = line.strip().split(None, 1)
        if len(parts) == 2 and any(p.search(parts[1]) for p in MCP_PATTERNS):
            try:
                pids[int(parts[0])] = parts[1][:80]
            except ValueError:
                pass
    return pids


BASELINE_OK = 4  # successful calls required before the kill fires


def count_ok(events):
    return sum(1 for e in list(events) if e.get("ok"))


def wd_pin_supports_resilience_flag():
    """True if the installed opencode binary still carries the experimental
    mcp_resilience code path (pre-2.4.5). Measured marker: the literal string
    appears 3x in 2.4.4's bundle and 0x in 2.4.5's."""
    try:
        exe = shutil.which("opencode")
        if not exe:
            return False
        real = os.path.realpath(exe)
        with open(real, "rb") as f:
            return b"mcp_resilience" in f.read()
    except OSError:
        return False


def run_once(arm, idx, kill_at, timeout, outdir):
    run_name = f"{arm}-run{idx}"
    cwd = outdir / "cwd" / run_name
    cwd.mkdir(parents=True, exist_ok=True)
    cfg = wd.trial_config()
    if arm == "on":
        # 2.4.5-era re-point (bump doc item 3): the experimental.mcp_resilience flag and
        # its off-path code were REMOVED from the binary (mcp_resilience string count: 0,
        # PR #67926). On 2.4.5+ the ON arm cannot be armed by config — the resilience
        # behavior is unconditional, so the arm is labeled and measured as-is, and the
        # OFF arm IS the default path. On pre-2.4.5 pins the flag still arms the ON arm.
        if wd_pin_supports_resilience_flag():
            cfg["experimental"] = {"mcp_resilience": True}
    (cwd / "opencode.json").write_text(json.dumps(cfg, indent=1))
    (cwd / "AGENTS.md").write_text("Do not read or search any files. Use only MCP tools.\n")

    env = dict(os.environ, OPENCODE_CONFIG=str((cwd / "opencode.json").resolve()))

    before = set(mcp_pids())
    started = time.time()
    # flags mirror the driver's live V2 invocation (line: cmd = ["opencode", "run",
    # "--standalone", ...]): --standalone gives each run a PRIVATE server — which also
    # makes the MCP stdio children direct descendants of this run, so the PID-diff kill
    # scoping is exact. (--pure is dead on 2.4.4: "Unrecognized flag" — V1-era.)
    proc = subprocess.Popen(
        [OPENCODE, "run", "--standalone", "--format", "json", "-m", wd.MODEL, PROMPT],
        cwd=str(cwd), env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    events, raw_lines, texts, ev_lock = [], [], [], threading.Lock()

    def reader():
        for line in proc.stdout:
            line = line.strip()
            if not line:
                continue
            stamp = time.time() - started
            with ev_lock:
                raw_lines.append(line)
            try:
                e = json.loads(line)
            except Exception:
                continue
            if e.get("type") == "tool_use":
                p = e.get("part") or {}
                st = p.get("state") or {}
                err = str(st.get("error") or "")[:120]
                with ev_lock:
                    events.append({"t_s": round(stamp, 1), "tool": p.get("tool"),
                                   "ok": st.get("status") != "error",
                                   "sig": ("CONFAB" if "No tool named" in err else
                                           "MCP" if err else "")})
            elif e.get("type") == "text":
                with ev_lock:
                    texts.append((round(stamp, 1), (e.get("part") or {}).get("text", "")[:200]))

    th = threading.Thread(target=reader, daemon=True)
    th.start()

    # let the session establish its servers and burn in, then kill NEW mcp PIDs only.
    # Adaptive trigger: fire once BASELINE_OK successful calls have landed (proves the
    # live path AND a comparable pre/post baseline), with a kill_at backstop for runs
    # where the baseline never lands (confab-lottery sessions -> NO-BASELINE retry).
    killed, kill_t = [], None
    while proc.poll() is None:
        now = time.time() - started
        if kill_t is None and now >= 5 and (
                now >= kill_at or
                count_ok(events) >= BASELINE_OK):
            new = set(mcp_pids()) - before
            for pid in sorted(new):
                try:
                    os.kill(pid, signal.SIGKILL)
                    killed.append(pid)
                except ProcessLookupError:
                    pass
            kill_t = round(now, 1)
        if now >= timeout:
            proc.kill()
            break
        time.sleep(0.5)

    try:
        _, stderr = proc.communicate(timeout=30)
    except subprocess.TimeoutExpired:
        proc.kill()
        _, stderr = proc.communicate()
    th.join(timeout=5)
    wall = round(time.time() - started, 1)

    with ev_lock:
        evs = sorted(events, key=lambda e: e["t_s"])
    post = [e for e in evs if kill_t is not None and e["t_s"] > kill_t]
    pre = [e for e in evs if kill_t is None or e["t_s"] <= kill_t]
    post_ok = [e for e in post if e["ok"]]
    post_err = [e for e in post if not e["ok"]]
    verdict = ("NO-KILL (session ended before kill window)" if kill_t is None else
               "NO-BASELINE (no successful pre-kill calls — rerun)" if not any(x["ok"] for x in pre) else
               "RECOVERED (successful calls after kill)" if post_ok else
               "STAYED-BROKEN (only errors after kill)" if post else
               "NO-POST-CALLS (session stopped calling)")

    summary = {
        "arm": arm, "run": idx, "wall_s": wall, "exit": proc.returncode,
        "kill_t_s": kill_t, "killed_pids": killed,
        "calls_total": len(evs),
        "calls_pre_kill": len(pre),
        "calls_post_kill": len(post),
        "post_kill_recovered": len(post_ok), "post_kill_errors": len(post_err),
        "verdict": verdict,
        "stderr_tail": (stderr or "")[-400:],
        "text_tail": texts[-3:] if texts else [],
    }
    (outdir / f"{run_name}.json").write_text(json.dumps(summary, indent=1))
    (outdir / f"{run_name}.events.json").write_text(json.dumps(evs, indent=1))
    (outdir / f"{run_name}.raw.jsonl").write_text("\n".join(raw_lines))
    return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=2, help="runs per arm")
    ap.add_argument("--kill-at", type=int, default=25)
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--out", default=str(HERE / "results" / f"mcp-resilience-probe-{time.strftime('%Y-%m-%d')}"))
    args = ap.parse_args()
    outdir = pathlib.Path(args.out)
    (outdir / "cwd").mkdir(parents=True, exist_ok=True)

    ver = subprocess.run([OPENCODE, "--version"], capture_output=True, text=True).stdout.strip()
    print(f"opencode: {ver} | model: {wd.MODEL}")
    print(f"arms: off/on x{args.n} interleaved; kill at {args.kill_at}s; timeout {args.timeout}s\n")

    rows = []
    for i in range(args.n):
        for arm in ("off", "on"):
            s = run_once(arm, i, args.kill_at, args.timeout, outdir)
            # NO-BASELINE/NO-KILL are measurement failures, not verdicts — one retry
            # in a fresh cwd (run index +10 marks the retry's artifacts).
            if s["verdict"].startswith(("NO-BASELINE", "NO-KILL")):
                print(f"  {arm} run{i}: {s['verdict']} -> retrying")
                sys.stdout.flush()
                s = run_once(arm, i + 10, args.kill_at, args.timeout, outdir)
            rows.append(s)
            print(f"  {arm} run{i}: {s['verdict']} | total {s['calls_total']} | "
                  f"post-kill {s['calls_post_kill']} ({s['post_kill_recovered']} ok / "
                  f"{s['post_kill_errors']} err) | exit {s['exit']} | wall {s['wall_s']}s")
            sys.stdout.flush()

    tally = {}
    for s in rows:
        tally.setdefault(s["arm"], {})[s["verdict"]] = tally.setdefault(s["arm"], {}).get(s["verdict"], 0) + 1
    (outdir / "battery_summary.json").write_text(json.dumps({
        "date": time.strftime("%Y-%m-%dT%H:%M:%S"), "opencode_version": ver,
        "stack": {"model": wd.MODEL, "mcp": wd.KEEP, "kill_at_s": args.kill_at,
                  "n_per_arm": args.n},
        "tally": tally, "runs": rows}, indent=1))
    print("\ntally:", json.dumps(tally))
    print(f"details: {outdir}")


if __name__ == "__main__":
    main()
