#!/usr/bin/env python3
"""Output-path confinement probe — run after ANY davinci-resolve-mcp bump (5.14.14+ contract).

Live-stack validation of the 5.14.13/5.14.14 caller-named-output confinement (the
GHSA-8vh3-54gx-85jp class on the Python server — a prompt-injected agent naming an output
path could replace any file the user can write). Upstream ships 22+ unit tests; this probe
validates the same rules through the LIVE stack (real server, real Resolve, real writes).

The contract (from the release notes):
  - a caller-named output path must be absolute and resolve (realpath) inside an output
    root; default roots = system temp dir, /tmp, and an `outputs` folder in the analysis
    root (DAVINCI_RESOLVE_MCP_OUTPUT_DIR overrides)
  - symlinks at the destination, symlinked parents leaving a root, and other-user-owned
    dirs are refused
  - an existing file is replaced only with overwrite=true (never if it has a second
    hard link)
  - refusal returns OUTPUT_PATH_REFUSED and writes nothing

Checks (fail-closed on unknown versions or shapes):
  C0  version guard: installed tag >= v5.14.14
  C1  extract_frames   output_dir OUTSIDE root  -> refused, nothing created
  C2  extract_frames   output_dir INSIDE root   -> success, fresh subfolder, frames on disk
  C3  export_execution_report path OUTSIDE      -> refused / INSIDE -> success + file exists
  C6  author_offline   output_path  OUTSIDE     -> refused
  C7  overwrite gating: sentinel file inside root; export without overwrite must NOT
      replace it; with overwrite=true it must

COVERAGE GAPS (documented, not silently skipped — see the notes in cases()):
  mix_plan + grade_loop need numpy IN THE SERVER VENV (installing there is forbidden by
  standing rule) — their output-path wiring is untestable on this host. list_corrections'
  clip_dir confinement is preempted by a "No clips directory." early return without
  analysis state. fusion_comp splice dest_path: heavy prerequisites, marginal value.
  All share confine_output_path — the module IS proven live by C1/C3/C6/C7 (the GHSA
  write-side class); per-action wiring rides on upstream's unit tests.

Cost design (lesson from probe_vision_token): media is GENERATED (10 s 640x360 lavfi),
never the 110 GB fixture — every action here touches the file only lightly.

Negative root: a mkdtemp under the HOME folder (~) — outside every approved root under BOTH
the 5.14.x contract (default roots: system temp, /tmp, analysis `outputs`) and the 7.0.0
output-root allowlist (standard folders = ~/Documents/Movies/Videos/Desktop/Downloads + temp +
/tmp + analysis outputs; the home folder itself is explicitly NEVER a root). Under 5.14.x
~/Documents was unapproved and served here; 7.0.0 approved it, so the negative root moved to
~ (unapproved under both contracts — version-agnostic). Positive root: the system temp dir
(approved under both).

Session logs echo media paths -> gitignored probe-sessions/ dir, never committed.
Usage: python3 probe_output_confinement.py [--project NAME] [--keep]
"""
import argparse, datetime, json, os, pathlib, shutil, subprocess, sys, tempfile

BENCH = pathlib.Path.home() / "benchmarks/bench/resolve-agentic"
sys.path.insert(0, str(BENCH))
from build_fixture_effort_ab import Client, LIVE  # stdio MCP client + install dir

TODAY = datetime.date.today().strftime("%Y-%m-%d")
PROBE_FPS, PROBE_W, PROBE_H, PROBE_SECONDS = 30, 640, 360, 10
RESULTS = []


def check(case, what, ok, detail=""):
    RESULTS.append({"case": case, "check": what, "ok": bool(ok)})
    print(f"  {'PASS' if ok else 'FAIL'}  {case}: {what}" + (f" — {detail}" if detail else ""))


def installed_version():
    try:
        tag = subprocess.run(["git", "describe", "--tags"], cwd=str(LIVE),
                             capture_output=True, text=True, timeout=10).stdout.strip()
        return tag, tuple(int(p) for p in tag.lstrip("v").split(".")[:3])
    except Exception as e:
        return f"unknown ({e})", None


def refused(resp):
    """True when the response is an OUTPUT_PATH_REFUSED (top-level or nested code)."""
    blob = json.dumps(resp)
    return "OUTPUT_PATH_REFUSED" in blob


def codes_of(resp):
    out = []

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ("code", "error_code") and isinstance(v, str):
                    out.append(v)
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(resp)
    return out


class Probe:
    def __init__(self, project, logdir):
        self.project = project
        self.c = Client(str(pathlib.Path(logdir) / f"confinementprobe-{project}.jsonl"))
        self.tag, self.ver = installed_version()
        self.media_root = tempfile.mkdtemp(prefix="mcp-confinement-media-")
        self.pos_root = tempfile.mkdtemp(prefix="mcp-confinement-pos-")   # system temp = a root
        self.neg_root = tempfile.mkdtemp(prefix="mcp-confinement-neg-",
                                         dir=str(pathlib.Path.home()))
        self.pool_id = None
        self.media = None

    # ---- generated media ------------------------------------------------------
    def make_media(self):
        if not shutil.which("ffmpeg"):
            check("fixture", "ffmpeg available", False, "not on PATH")
            return False
        self.media = str(pathlib.Path(self.media_root) / "probe_media.mp4")
        cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
               "-f", "lavfi", "-i", f"testsrc2=duration={PROBE_SECONDS}:size={PROBE_W}x{PROBE_H}:rate={PROBE_FPS}",
               "-f", "lavfi", "-i", f"sine=frequency=440:duration={PROBE_SECONDS}",
               "-map", "0:v", "-map", "1:a",
               "-c:v", "libx264", "-preset", "ultrafast", "-crf", "30",
               "-c:a", "aac", "-shortest", self.media]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        except subprocess.TimeoutExpired:
            r = None
        ok = r is not None and r.returncode == 0 and os.path.isfile(self.media) and os.path.getsize(self.media) > 0
        check("fixture", "generated media renders", ok,
              "" if ok else (r.stderr[:120] if r else "ffmpeg timed out"))
        return ok

    # ---- fixture -------------------------------------------------------------
    def build(self):
        c = self.c
        c.tool("project_manager", "close")
        r = c.tool("project_manager", "safe_project_delete",
                   {"name": self.project, "close_current": True}) or {}
        if r.get("confirm_token"):
            c.tool("project_manager", "safe_project_delete",
                   {"name": self.project, "close_current": True,
                    "confirm_token": r["confirm_token"]})
        c.tool("project_manager", "create", {"name": self.project})
        c.tool("project_manager", "load", {"name": self.project})
        check("fixture", "project loaded",
              (c.tool("project_manager", "get_current", {}) or {}).get("name") == self.project)
        for k, v in (("timelineResolutionWidth", str(PROBE_W)),
                     ("timelineResolutionHeight", str(PROBE_H)),
                     ("timelineFrameRate", str(PROBE_FPS))):
            c.tool("project_settings", "set_setting", {"name": k, "value": v})
        if not self.make_media():
            return False
        imp = c.tool("media_pool", "safe_import_media", {"paths": [self.media], "dry_run": False}) or {}
        clips = imp.get("clips") or []
        self.pool_id = (clips[0] if clips else {}).get("id")
        check("fixture", "media imported", bool(self.pool_id), f"{len(clips)} clip(s)")
        tl = self.project + "_tl"
        c.tool("media_pool", "create_timeline", {"name": tl, "if_exists": "fail"})
        c.tool("timeline", "set_current", {"name": tl})
        rows = [{"clip_id": self.pool_id, "start_frame": 0, "end_frame": PROBE_FPS * PROBE_SECONDS,
                 "record_frame": 108000, "record_frame_mode": "absolute",
                 "track_index": 1, "media_type": 1}]
        app = c.tool("media_pool", "append_to_timeline", {"clip_infos": rows}) or {}
        check("fixture", "append accepted", not app.get("error"),
              str((app.get("error") or {}).get("message", ""))[:140])
        return bool(self.pool_id)

    # ---- the confinement matrix -----------------------------------------------
    def cases(self):
        c = self.c
        neg_file = os.path.join(self.neg_root, "refused_target.json")
        neg_dir = os.path.join(self.neg_root, "refused_dir")

        # C1/C2 extract_frames (media_pool_item action) ---------------------------
        r1 = c.tool("media_pool_item", "extract_frames",
                    {"clip_id": self.pool_id, "timestamps": [1.0, 2.0], "output_dir": neg_dir}) or {}
        check("C1", "extract_frames output_dir outside root refused",
              refused(r1) and not os.path.exists(neg_dir),
              f"codes={codes_of(r1)[:3]} neg_dir_created={os.path.exists(neg_dir)}")
        r2 = c.tool("media_pool_item", "extract_frames",
                    {"clip_id": self.pool_id, "timestamps": [1.0, 2.0], "output_dir": self.pos_root}) or {}
        out2 = r2.get("output_dir") or ""
        frames = r2.get("frame_paths") or []
        check("C2", "extract_frames inside root succeeds into a fresh subfolder",
              r2.get("success") is not False and bool(out2) and out2 != self.pos_root
              and os.path.isdir(out2) and bool(frames) and all(os.path.isfile(f) for f in frames),
              f"output_dir={str(out2)[-50:]} frames={len(frames)}")

        # C3 export_execution_report (+ C7 overwrite gating) -----------------------
        c.tool("resolve_control", "begin_execution", {"operation": "confinement-probe"})
        c.tool("resolve_control", "end_execution", {})
        neg_report = os.path.join(self.neg_root, "report_refused.json")
        r3 = c.tool("resolve_control", "export_execution_report", {"path": neg_report}) or {}
        check("C3a", "export_execution_report path outside root refused",
              refused(r3) and not os.path.exists(neg_report),
              f"codes={codes_of(r3)[:3]} file_created={os.path.exists(neg_report)}")
        pos_report = os.path.join(self.pos_root, "report.json")
        r3b = c.tool("resolve_control", "export_execution_report", {"path": pos_report}) or {}
        check("C3b", "export_execution_report inside root succeeds",
              r3b.get("success") is not False and os.path.isfile(pos_report),
              f"file={os.path.isfile(pos_report)} keys={sorted(r3b.keys())[:6]}")
        # C7: sentinel + overwrite gating
        if os.path.isfile(pos_report):
            with open(pos_report, "w") as f:
                f.write("SENTINEL")
            r7a = c.tool("resolve_control", "export_execution_report", {"path": pos_report}) or {}
            content = pathlib.Path(pos_report).read_text()
            check("C7a", "existing file NOT replaced without overwrite=true",
                  content == "SENTINEL" or refused(r7a),
                  f"replaced={content != 'SENTINEL'} codes={codes_of(r7a)[:3]}")
            r7b = c.tool("resolve_control", "export_execution_report",
                         {"path": pos_report, "overwrite": True}) or {}
            content2 = pathlib.Path(pos_report).read_text()
            check("C7b", "existing file replaced WITH overwrite=true",
                  content2 != "SENTINEL" and len(content2) > 0,
                  f"codes={codes_of(r7b)[:3]}")

        # C6 author_offline ----------------------------------------------------------------
        r6 = c.tool("timeline", "author_offline", {"output_path": neg_file + "_ao"}) or {}
        check("C6", "author_offline output_path outside root refused",
              refused(r6) and not os.path.exists(neg_file + "_ao"),
              f"codes={codes_of(r6)[:3]} msg={str((r6.get('error') or {}).get('message') if isinstance(r6.get('error'), dict) else r6.get('error') or '')[:100]}")

        # Coverage notes (NOT hard checks — documented gaps, see module docstring):
        #   mix_plan / grade_loop: both require numpy IN THE SERVER VENV (MIX_PLAN_REFUSED
        #     "numpy is required"; grade_loop dies on "No module named 'numpy'") — installing
        #     into the MCP venv is forbidden by standing rule, so their output-path wiring is
        #     untestable here. The confine_output_path module they share IS proven live by
        #     C1/C3/C6/C7; per-action wiring rides on upstream's unit tests.
        #   list_corrections clip_dir: the "No clips directory." early return (server.py)
        #     fires before clip_dir confinement when the project has no analysis state —
        #     a meaningful C8 needs an analyzed project (analysis run first) + the
        #     clip_dir-under-clips-root parameter archaeology; deferred (read-side only,
        #     lower severity than the write-side class C1/C3/C6/C7 prove).
        #   fusion_comp group_settings_splice_inputs dest_path: same shared-module argument;
        #     fusion prerequisites make it heavy for marginal added coverage.

    def teardown(self, keep):
        if keep:
            print("  (--keep: leaving the throwaway project + scratch dirs in place)")
            return
        r = self.c.tool("project_manager", "safe_project_delete",
                        {"name": self.project, "close_current": True}) or {}
        if r.get("confirm_token"):
            self.c.tool("project_manager", "safe_project_delete",
                        {"name": self.project, "close_current": True,
                         "confirm_token": r["confirm_token"]})
        left = [(p.get("name") if isinstance(p, dict) else p) for p in
                (self.c.tool("project_manager", "list", {}) or {}).get("projects", [])]
        check("T", "throwaway project deleted", self.project not in left, f"left={left}")
        for s in (self.media_root, self.pos_root, self.neg_root):
            shutil.rmtree(s, ignore_errors=True)
            check("T", f"scratch removed: {pathlib.Path(s).name}", not os.path.exists(s))

    def run(self, keep):
        print(f"output-confinement probe — pin {self.tag}, project {self.project!r}")
        print(f"  positive root (system temp): {self.pos_root}")
        print(f"  negative root (~ home — outside all roots): {self.neg_root}")
        built = self.build()
        if built:
            self.cases()
        else:
            check("C*", "fixture built (prerequisite for all confinement checks)", False, "build failed")
        self.teardown(keep)
        bad = [r for r in RESULTS if not r["ok"]]
        print(f"\nRESULT: {len(RESULTS) - len(bad)}/{len(RESULTS)} checks passed"
              + ("" if not bad else " — FAILING: "
                 + "; ".join(f"{r['case']}/{r['check']}" for r in bad)))
        self.c.close()
        return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=f"_mcp_confinementprobe-{TODAY}")
    ap.add_argument("--keep", action="store_true", help="leave the throwaway project in Resolve")
    ap.add_argument("--logdir", default=str(BENCH / f"probe-sessions/confinement-{TODAY}"),
                    help="where the session log goes (gitignored: it echoes media paths)")
    a = ap.parse_args()
    pathlib.Path(a.logdir).mkdir(parents=True, exist_ok=True)
    p = Probe(a.project, a.logdir)
    # C0 version guard — fail-closed on pins without the full confinement contract
    if p.ver is None or p.ver < (5, 14, 14):
        check("C0", "installed version carries the full 5.14.14 confinement contract",
              False, f"tag={p.tag}")
        return 1
    check("C0", "installed version carries the full 5.14.14 confinement contract", True, f"tag={p.tag}")
    return p.run(a.keep)


if __name__ == "__main__":
    sys.exit(main())