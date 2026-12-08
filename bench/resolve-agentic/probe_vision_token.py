#!/usr/bin/env python3
"""Vision token-protocol probe — run after ANY davinci-resolve-mcp bump (5.14.18+ contract).

Live-stack validation of the 5.14.17/5.14.18 vision-area behaviour that upstream unit tests
cover only offline. The probe plays the host vision model: it never reads frames — the token
protocol cares about token/visual identity, not semantic content.

COST DESIGN (v2 — learned the hard way): analyze_clip's source pass runs a FULL-FILE scan
(scene-cut select, blackdetect, ebur128, silencedetect — no -ss/-t bounding, by design: the
shot table wants the whole source's boundaries). The 110 GB / 56 min fixture source made v1
a 30-60 min operation (it hung two runs). So the probe GENERATES its own media: 10 s of
640x360@30 testsrc2+testsrc (a real scene cut at 5 s for the shot table) + 440 Hz sine
audio, via ffmpeg lavfi into the probe scratch — every check stays intact at ~1% of the
cost, and the probe is fully self-contained (no big-volume dependency).

Checks (all must pass; fail-closed on unknown versions or shapes):

  V0  version guard: installed tag >= v5.14.18, tokenless branch determined from it
  V1  analyze_clip(vision host_chat_paths) returns a deferred payload:
      vision_token (non-empty), frame_paths (absolute, files exist), frame_count matches,
      status pending_host_analysis, params_template.action == commit_vision.
      The analyzable-target resolution is a CANDIDATE CHAIN (pool clip id -> timeline item
      id -> selected=true); the working candidate is reported for hardening.
  V1b isolation: every frame_path is under the probe-owned scratch analysis_root
  V2  commit with a STALE token        -> code VISION_TOKEN_MISMATCH (clip stays pending)
  V3  commit with the VALID token      -> success + vision_receipt, not a replay
  V4  replay (same token, same visual) -> replayed:true, nothing re-published
  V5  same token, DIFFERENT visual     -> code VISION_TOKEN_CONSUMED
  V6  tokenless commit while pending   -> MODE-DETECTED, consistency-asserted:
        warn-mode  (deprecation window): succeeds + deprecation warning + tokenless:true receipt
        refuse-mode (post-flip, whenever it lands): code VISION_TOKEN_REQUIRED
        SILENT acceptance (neither) = regression = FAIL. The observed mode is printed,
        so the flip transition shows up in battery logs. (Version-branching was the v1
        design — it broke live on 5.14.23 because the "next release" flip slipped.)
      V6b force=true is NEVER refused in either mode (the documented escape hatch)
  V7  coverage_report responds with structure
  V8  5.14.17 reader contract: bump the sidecar timestamps past the DB row ->
      coverage_report flags store_divergence
  T   teardown: throwaway project deleted, scratch roots (incl. generated media) removed

Isolation: analysis runs with analysis_root = probe-owned scratch dirs under system temp;
V1b proves the param was honoured (frames land in the scratch, not ~/Documents). The project
is a throwaway (probe_409 lifecycle: safe_project_delete + close_current, list-verified).
media_analysis is an EXTERNAL_WRITE_TOOL — every call goes through Client.confirm() so the
gate round-trip is handled; analyze passes sampling_mode="fixed" per-call (the first-run
sampling-mode preference prompt is answered one-off; the probe never writes the global
default).

Session logs echo media paths -> gitignored probe-sessions/ dir, never committed.
Usage: python3 probe_vision_token.py [--project NAME] [--keep]
"""
import argparse, datetime, json, os, pathlib, shutil, subprocess, sys, tempfile

BENCH = pathlib.Path.home() / "benchmarks/bench/resolve-agentic"
sys.path.insert(0, str(BENCH))
from build_fixture_effort_ab import Client, LIVE  # stdio MCP client + install dir

TODAY = datetime.date.today().strftime("%Y-%m-%d")
PROBE_FPS, PROBE_W, PROBE_H, PROBE_SECONDS = 30, 640, 360, 10
PROBE_FRAMES = PROBE_FPS * PROBE_SECONDS
RESULTS = []
TIMESTAMP_FIELDS = ("analyzed_at", "vision_committed_at", "deep_shots_committed_at", "vision_expired_at")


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


def find_payload(obj):
    """Recursively locate the deferred-vision payload (dict with vision_token+frame_paths)."""
    if isinstance(obj, dict):
        if obj.get("vision_token") and isinstance(obj.get("frame_paths"), list):
            return payload_ok(obj) and obj or None
        for v in obj.values():
            hit = find_payload(v)
            if hit:
                return hit
    elif isinstance(obj, list):
        for v in obj:
            hit = find_payload(v)
            if hit:
                return hit
    return None


def payload_ok(p):
    return bool(p.get("vision_token")) and isinstance(p.get("frame_paths"), list)


def walk_codes(obj, out):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("code", "error_code") and isinstance(v, str):
                out.append(v)
            walk_codes(v, out)
    elif isinstance(obj, list):
        for v in obj:
            walk_codes(v, out)


class Probe:
    def __init__(self, project, logdir):
        self.project = project
        self.c = Client(str(pathlib.Path(logdir) / f"visionprobe-{project}.jsonl"))
        self.tag, self.ver = installed_version()
        self.scratch1 = tempfile.mkdtemp(prefix="mcp-visionprobe-root1-")
        # scratch2 under its OWN parent: the reuse path scans SIBLING analysis roots
        # (related_analysis_project_roots) — two roots sharing the temp parent reuse
        # each other's reports (verified live: vision_pending=False via cross-root
        # reuse), so the second root must not be a sibling of the first
        self.scratch2_parent = tempfile.mkdtemp(prefix="mcp-visionprobe-fresh-")
        self.scratch2 = os.path.join(self.scratch2_parent, "root")
        os.makedirs(self.scratch2)
        # generated media lives in its OWN dir: validate_output_root refuses an analysis
        # root inside a source media's directory (source separation), so media and the
        # analysis roots must be siblings, never nested
        self.media_root = tempfile.mkdtemp(prefix="mcp-visionprobe-media-")
        self.proj_roots = {}   # scratch -> project_root (commit/coverage target dir)
        self.pool_id = None
        self.pool_id2 = None
        self.tl_item_id = None
        self.win_target = None       # the analyze target param dict that produced a payload
        self.media = None
        self.media2 = None

    # ---- generated media ------------------------------------------------------
    def make_media(self):
        """Two distinct 10 s 640x360@30 clips via lavfi.

        file 1: testsrc2(5s)+testsrc(5s) concat (a real scene cut at 5 s for the shot
        table) + 440 Hz sine. file 2: testsrc(10 s) hue-shifted + 880 Hz sine — a
        DIFFERENT fingerprint, because analysis reuse is keyed on the media signature
        (record_analysis_report_path) and crosses analysis roots: a byte-identical
        second file would reuse the first root's committed report (verified live —
        reused_from pointed at scratch1) and never go pending again.
        """
        if not shutil.which("ffmpeg"):
            check("fixture", "ffmpeg available for generated media", False, "not on PATH")
            return None
        self.media = str(pathlib.Path(self.media_root) / "probe_media.mp4")
        self.media2 = str(pathlib.Path(self.media_root) / "probe_media2.mp4")
        half = PROBE_SECONDS // 2
        cmd1 = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                "-f", "lavfi", "-i", f"testsrc2=duration={half}:size={PROBE_W}x{PROBE_H}:rate={PROBE_FPS}",
                "-f", "lavfi", "-i", f"testsrc=duration={half}:size={PROBE_W}x{PROBE_H}:rate={PROBE_FPS}",
                "-f", "lavfi", "-i", f"sine=frequency=440:duration={PROBE_SECONDS}",
                "-filter_complex", "[0:v][1:v]concat=n=2:v=1:a=0[v]",
                "-map", "[v]", "-map", "2:a",
                "-c:v", "libx264", "-preset", "ultrafast", "-crf", "30",
                "-c:a", "aac", "-shortest", self.media]
        cmd2 = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                "-f", "lavfi", "-i", f"testsrc=duration={PROBE_SECONDS}:size={PROBE_W}x{PROBE_H}:rate={PROBE_FPS}",
                "-f", "lavfi", "-i", f"sine=frequency=880:duration={PROBE_SECONDS}",
                "-vf", "hue=h=90",
                "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-preset", "ultrafast", "-crf", "30",
                "-c:a", "aac", "-shortest", self.media2]
        ok = True
        for cmd, dest in ((cmd1, self.media), (cmd2, self.media2)):
            try:
                r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            except subprocess.TimeoutExpired:
                r = None
            good = r is not None and r.returncode == 0 and os.path.isfile(dest) and os.path.getsize(dest) > 0
            check("fixture", f"generated media renders: {os.path.basename(dest)}", good,
                  ("" if good else (r.stderr[:120] if r else "ffmpeg timed out")))
            ok = ok and good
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
        # resolution/rate BEFORE any timeline exists (Resolve freezes geometry at creation)
        for k, v in (("timelineResolutionWidth", str(PROBE_W)),
                     ("timelineResolutionHeight", str(PROBE_H)),
                     ("timelineFrameRate", str(PROBE_FPS))):
            c.tool("project_settings", "set_setting", {"name": k, "value": v})
        if not self.make_media():
            return False
        imp = c.tool("media_pool", "safe_import_media",
                     {"paths": [self.media, self.media2], "dry_run": False}) or {}
        clips = imp.get("clips") or []
        by_name = {x.get("name"): x for x in clips}
        pool = by_name.get("probe_media.mp4")
        pool2 = by_name.get("probe_media2.mp4")
        check("fixture", "media imported (both)", pool is not None and pool2 is not None,
              f"{len(clips)} clip(s)")
        self.pool_id = (pool or {}).get("id")
        self.pool_id2 = (pool2 or {}).get("id")
        tl = self.project + "_tl"
        c.tool("media_pool", "create_timeline", {"name": tl, "if_exists": "fail"})
        c.tool("timeline", "set_current", {"name": tl})
        rows = [
            {"clip_id": self.pool_id, "start_frame": 0, "end_frame": PROBE_FRAMES,
             "record_frame": 108000, "record_frame_mode": "absolute",   # fresh timelines start at 108000 (01:00:00:00)
             "track_index": 1, "media_type": 1},
            {"clip_id": self.pool_id2, "start_frame": 0, "end_frame": PROBE_FRAMES,
             "record_frame": 108000 + PROBE_FRAMES, "record_frame_mode": "absolute",
             "track_index": 1, "media_type": 1},
        ]
        app = c.tool("media_pool", "append_to_timeline", {"clip_infos": rows}) or {}
        check("fixture", "append accepted", not app.get("error"),
              str((app.get("error") or {}).get("message", ""))[:140])
        app_items = app.get("items") or []
        self.tl_item_id = str(app_items[0].get("timeline_item_id") or "") if app_items else None
        p = c.tool("timeline", "probe_timeline_structure", {"track_types": ["video"]}) or {}
        items = (p.get("tracks", {}).get("video", {}).get("tracks", [{}])[0] or {}).get("items", [])
        check("fixture", "timeline has exactly 2 clips", len(items) == 2, f"count={len(items)}")
        if items and not self.tl_item_id:
            self.tl_item_id = str(items[0].get("timeline_item_id") or items[0].get("id") or "")
        check("fixture", "ids resolved (pool x2 + timeline item)",
              bool(self.pool_id) and bool(self.pool_id2) and bool(self.tl_item_id),
              f"p1={str(self.pool_id)[:8]} p2={str(self.pool_id2)[:8]} tl={str(self.tl_item_id)[:8]}")
        return bool(self.pool_id) and bool(self.pool_id2) and bool(self.tl_item_id)

    # ---- vision flow -----------------------------------------------------------
    def analyze(self, scratch, extra=None, target=None):
        base = {
            "include_visuals": True,
            "vision": {"enabled": True, "provider": "host_chat_paths"},
            "transcription": {"enabled": False},
            "analysis_root": scratch,
            # one-off per-call sampling mode (probe never writes the global default);
            # "fixed" = ~8 frames/clip, cheapest + bounded
            "sampling_mode": "fixed",
            **(extra or {}),
        }
        candidates = []
        if target:
            candidates.append(("clip_id(target)", dict(target)))
        candidates += [
            ("clip_id(pool)", {"clip_id": self.pool_id}),
            ("selected", {"selected": True}),
        ]
        last = {}
        for label, tgt in candidates:
            params = {**base, **tgt}
            # media_analysis is an EXTERNAL_WRITE_TOOL: confirm()-wrapped for the gate
            resp = self.c.confirm("media_analysis", "analyze_clip", params) or {}
            pending = (resp.get("status") == "pending_host_vision_analysis"
                       or (resp.get("manifest") or {}).get("vision_pending"))
            if pending:
                self.win_target = dict(tgt)
                check("V1", f"analyze target resolution: {label}", True)
                # commit_vision/coverage_report want the PROJECT root (base/<slug>),
                # which analyze's plan exposes as output_root.project_root
                pr = (((resp.get("plan") or {}).get("output_root") or {}).get("project_root"))
                if pr:
                    self.proj_roots[scratch] = pr
                    check("V1", "plan exposes project_root (commit/coverage target)", True, str(pr)[-44:])
                else:
                    check("V1", "plan exposes project_root (commit/coverage target)", False,
                          f"plan keys={sorted((resp.get('plan') or {}).keys())[:8]}")
                # response_format "compact": the deferred payload (vision_token,
                # frame_paths, schema) lives in the on-disk analysis.json sidecar —
                # the documented host flow ("open analysis_json on disk")
                payload = None
                for sc in sorted(pathlib.Path(scratch).rglob("analysis.json")):
                    try:
                        hit = find_payload(json.loads(sc.read_text()))
                    except Exception:
                        continue
                    if hit:
                        payload = hit
                        break
                return payload, resp
            last = {"label": label, "keys": sorted(resp.keys())[:8],
                    "err": str(resp.get("error") or resp.get("message") or "")[:120]}
        check("V1", "analyze target resolution (all candidates)", False, f"last={last}")
        return None, last

    def commit(self, token=None, visual=None, scratch=None, force=None):
        scratch = scratch or self.scratch1
        root = self.proj_roots.get(scratch, scratch)   # PROJECT root, not the base
        target = dict(self.win_target) if self.win_target else {"clip_id": self.pool_id}
        params = {"analysis_root": root,
                  "visual": visual if visual is not None else {"probe": "v"}, **target}
        if token is not None:
            params["vision_token"] = token
        if force is not None:
            params["force"] = force
        return self.c.confirm("media_analysis", "commit_vision", params) or {}

    def cases(self, payload, resp=None):
        c = self.c
        resp = resp or {}
        # V0 version guard ------------------------------------------------------
        check("V0", "installed version carries the 5.14.18 token contract",
              self.ver is not None and self.ver >= (5, 14, 18), f"tag={self.tag}")

        # prefer the payload's own clip id for commits (documented per-clip flow)
        pay_clip = ((payload.get("clip") or {}).get("clip_id"))
        if pay_clip:
            self.win_target = {"clip_id": str(pay_clip)}
        # freeze the MAIN clip id now — V6's analyze re-points win_target at clip 2,
        # but coverage_report below must still target clip 1 (its sidecar is bumped)
        self.main_clip_id = (self.win_target or {}).get("clip_id") or self.pool_id

        token = payload.get("vision_token") or ""
        frames = payload.get("frame_paths") or []
        check("V1", "vision_token non-empty", bool(token) and isinstance(token, str), f"len={len(token)}")
        check("V1", "status pending_host_analysis",
              payload.get("status") == "pending_host_analysis", str(payload.get("status")))
        check("V1", "frame_count matches frame_paths",
              payload.get("frame_count") == len(frames), f"{payload.get('frame_count')} vs {len(frames)}")
        check("V1", "frame files exist", bool(frames) and all(os.path.isfile(f) for f in frames[:6]),
              f"{len(frames)} frame(s)")
        check("V1", "response pending_action is commit_vision",
              (resp.get("pending_action") or {}).get("action") == "commit_vision",
              str(resp.get("status")))
        # V1b isolation ----------------------------------------------------------
        s1 = os.path.realpath(self.scratch1)   # /var vs /private/var symlink parity
        under_scratch = bool(frames) and all(
            os.path.realpath(str(f)).startswith(s1 + os.sep) for f in frames)
        check("V1b", "frames land under the probe scratch analysis_root (isolation)",
              under_scratch, f"first={str(frames[0])[:60] if frames else None}")

        # V2 stale token ----------------------------------------------------------
        r = self.commit(token="stale-token-000000", visual={"probe": "stale"})
        codes = []
        walk_codes(r, codes)
        check("V2", "stale token refused VISION_TOKEN_MISMATCH",
              "VISION_TOKEN_MISMATCH" in codes, f"codes={codes[:4]} keys={sorted(r.keys())[:6]}")

        # V3 valid commit ------------------------------------------------------------
        v1_visual = {"probe": "vision-token-probe", "run": 1, "shots": []}
        r3 = self.commit(token=token, visual=v1_visual)
        codes3 = []
        walk_codes(r3, codes3)
        receipt3 = self._find_receipt(r3)
        check("V3", "valid token commits with a vision_receipt",
              receipt3 is not None and not any(x.startswith("VISION_TOKEN") for x in codes3),
              f"codes={codes3[:4]}")
        check("V3", "first commit is not a replay",
              receipt3 is not None and not receipt3.get("replayed"),
              str(receipt3)[:100] if receipt3 else json.dumps(r3)[:100])

        # V4 replay -------------------------------------------------------------------
        r4 = self.commit(token=token, visual=v1_visual)
        codes4 = []
        walk_codes(r4, codes4)
        blob4 = json.dumps(r4)
        replayed = '"replayed": true' in blob4.replace(": ", ": ") or '"replayed":true' in blob4
        check("V4", "replay of accepted token+visual returns replayed:true",
              replayed and not any(x.startswith("VISION_TOKEN") for x in codes4),
              f"codes={codes4[:4]}")

        # V5 consumed --------------------------------------------------------------------
        v2_visual = {"probe": "vision-token-probe", "run": 2, "shots": []}
        r5 = self.commit(token=token, visual=v2_visual)
        codes5 = []
        walk_codes(r5, codes5)
        check("V5", "same token + different visual refused VISION_TOKEN_CONSUMED",
              "VISION_TOKEN_CONSUMED" in codes5, f"codes={codes5[:4]}")

        # V6 tokenless while pending — analyzed against the SECOND media file: analysis
        # reuse is fingerprint-keyed and crosses roots (record_analysis_report_path),
        # so re-analyzing file 1 would reuse scratch1's committed report and never go
        # pending; file 2 has a distinct fingerprint -> guaranteed fresh pending run.
        payload6, _ = self.analyze(self.scratch2, target={"clip_id": self.pool_id2})
        check("V6", "second analyze mints a fresh pending payload", payload6 is not None)
        if payload6:
            # Mode-detected, NOT version-branched: 5.14.18 promised the refusal flip
            # "from the next release" — it slipped (5.14.19..23 shipped without it,
            # caught live by this probe). The contract is that a tokenless commit is
            # GOVERNED: warn-mode (deprecation window) or refuse-mode (post-flip);
            # SILENT acceptance = regression = FAIL. The observed mode is printed so
            # the flip transition is visible in battery logs when it lands.
            r6 = self.commit(visual={"probe": "tokenless"}, scratch=self.scratch2)
            codes6 = []
            walk_codes(r6, codes6)
            blob6 = json.dumps(r6)
            warned = "deprecat" in blob6.lower()
            tokless_receipt = '"tokenless": true' in blob6.replace(": ", ": ") or '"tokenless":true' in blob6
            if "VISION_TOKEN_REQUIRED" in codes6:
                mode, governed = "refuse", True
            elif warned and tokless_receipt and r6.get("success") is not False:
                mode, governed = "warn", True
            else:
                mode, governed = "SILENT-or-inconsistent", False
            check("V6", f"tokenless commit is governed (mode={mode})", governed,
                  f"codes={codes6[:3]} warned={warned} receipt={tokless_receipt} as_of={self.tag}")
            if mode == "warn" and self.ver > (5, 14, 18):
                print(f"  (info: deprecation flip still deferred as of {self.tag} — "
                      f"5.14.18 said 'next release'; watch future notes for VISION_TOKEN_REQUIRED)")
            # V6b force=true escape hatch — never refused, either mode
            r6b = self.commit(visual={"probe": "tokenless-force"}, scratch=self.scratch2, force=True)
            codes6b = []
            walk_codes(r6b, codes6b)
            check("V6b", "force=true tokenless commit is never VISION_TOKEN_REQUIRED",
                  "VISION_TOKEN_REQUIRED" not in codes6b, f"codes={codes6b[:4]}")

        # V7/V8 coverage_report + sidecar divergence ---------------------------------------
        # coverage_report is per-CLIP ("clip target requires clip_id or selected=true")
        cov = {"analysis_root": self.proj_roots.get(self.scratch1, self.scratch1),
               "clip_id": self.main_clip_id}
        r7 = self.c.confirm("media_analysis", "coverage_report", cov) or {}
        check("V7", "coverage_report responds with structure",
              isinstance(r7, dict) and ("summary" in r7 or "clips" in json.dumps(r7)[:2000]),
              f"keys={sorted(r7.keys())[:8]}")
        sidecars = sorted(pathlib.Path(self.scratch1).rglob("analysis.json"))
        bumped = 0
        future = "2027-01-01T00:00:00+00:00"

        def bump(o):
            n = 0
            if isinstance(o, dict):
                for k in TIMESTAMP_FIELDS:
                    if k in o and isinstance(o[k], (str, int, float)):
                        o[k] = future
                        n += 1
                for v in o.values():
                    n += bump(v)
            elif isinstance(o, list):
                for v in o:
                    n += bump(v)
            return n

        for sc in sidecars:
            try:
                doc = json.loads(sc.read_text())
            except Exception:
                continue
            if bump(doc):
                sc.write_text(json.dumps(doc))
                bumped += 1
        check("V8", "sidecar(s) found and timestamps bumped", bumped >= 1,
              f"{bumped} sidecar(s) under scratch1")
        r8 = self.c.confirm("media_analysis", "coverage_report", cov) or {}
        blob8 = json.dumps(r8)
        divergent = ("store_divergence" in blob8) or ("clips_store_divergent" in blob8 and '"clips_store_divergent": 0' not in blob8)
        check("V8", "coverage_report flags store_divergence for the newer sidecar",
              divergent, f"has_key={'store_divergence' in blob8}")

    def _find_receipt(self, o):
        if isinstance(o, dict):
            if isinstance(o.get("vision_receipt"), dict):
                return o["vision_receipt"]
            for v in o.values():
                hit = self._find_receipt(v)
                if hit:
                    return hit
        elif isinstance(o, list):
            for v in o:
                hit = self._find_receipt(v)
                if hit:
                    return hit
        return None

    def teardown(self, keep):
        if keep:
            print("  (--keep: leaving the throwaway project + scratch roots in place)")
        else:
            r = self.c.tool("project_manager", "safe_project_delete",
                            {"name": self.project, "close_current": True}) or {}
            if r.get("confirm_token"):
                self.c.tool("project_manager", "safe_project_delete",
                            {"name": self.project, "close_current": True,
                             "confirm_token": r["confirm_token"]})
            left = [(p.get("name") if isinstance(p, dict) else p) for p in
                    (self.c.tool("project_manager", "list", {}) or {}).get("projects", [])]
            check("T", "throwaway project deleted", self.project not in left, f"left={left}")
        if not keep:
            for s in (self.media_root, self.scratch1, self.scratch2_parent):
                shutil.rmtree(s, ignore_errors=True)
                check("T", f"scratch root removed: {pathlib.Path(s).name}", not os.path.exists(s))

    def run(self, keep):
        print(f"vision token-protocol probe — pin {self.tag}, project {self.project!r}")
        print(f"  generated media + analysis scratch under: {self.scratch1}")
        built = self.build()
        payload = None
        resp = {}
        if built:
            payload, resp = self.analyze(self.scratch1)
            if payload:
                self.cases(payload, resp)
            else:
                check("V1", "deferred vision payload obtained (pre-cases)", False, "no payload")
        self.teardown(keep)
        bad = [r for r in RESULTS if not r["ok"]]
        print(f"\nRESULT: {len(RESULTS) - len(bad)}/{len(RESULTS)} checks passed"
              + ("" if not bad else " — FAILING: "
                 + "; ".join(f"{r['case']}/{r['check']}" for r in bad)))
        self.c.close()
        return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=f"_mcp_visionprobe-{TODAY}")
    ap.add_argument("--keep", action="store_true", help="leave the throwaway project in Resolve")
    ap.add_argument("--logdir", default=str(BENCH / f"probe-sessions/vision-{TODAY}"),
                    help="where the session log goes (gitignored: it echoes media paths)")
    a = ap.parse_args()
    pathlib.Path(a.logdir).mkdir(parents=True, exist_ok=True)
    return Probe(a.project, a.logdir).run(a.keep)


if __name__ == "__main__":
    sys.exit(main())