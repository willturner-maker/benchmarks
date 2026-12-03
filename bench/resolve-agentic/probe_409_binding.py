#!/usr/bin/env python3
"""#409 confirm-token timeline-binding probe — run after ANY davinci-resolve-mcp bump.

Reproduces the agbench-30a incident (F2r2's first token-bearing execute landed on the paired
F2r3 timeline -> arm confounded -> graded UNMEASURABLE) and checks that the server REFUSES
instead of writing to the wrong timeline. Filed by us as samuelgursky/davinci-resolve-mcp#408,
fixed by PR #409, shipped in v5.7.7 (verified in the field on v5.7.8, 2026-11-30).

Two INDEPENDENT MCP server processes drive one Resolve instance — the same shape as two wave
sessions sharing one Resolve. That cross-process sharing is what makes the race real; a single
process cannot reproduce it.

Flow that actually exercises the gate (read before "fixing" this — a v1 of this probe got it
wrong): `dry_run:true` returns a plan and NO token. The token is minted by the TOKEN-LESS
EXECUTE attempt (dry_run:false without confirm_token -> status=confirmation_required +
confirm_token bound to the then-current timeline). Matches the #409 diff:
_timeline_ripple_insert_impl issues on the non-dry-run path with timeline=tl.

Four cases (all must pass):
  1 RACE       A issues on T_A -> B steals current -> A executes  => REFUSE TIMELINE_CHANGED,
                                                                zero writes on either timeline
  2 MOVE-BACK  A issues -> B steals -> B restores A -> A executes => SUCCESS (a check, not a lock)
  3 CONTROL    A issues -> A executes at once                    => SUCCESS
  4 PINNED     same race, both calls carry timeline_name=T_A      => write lands on T_A while
                                                                T_B is Resolve's current
                                                                (the waves' pin discipline holds)

Self-contained: builds a throwaway project from fixture.json, asserts its own geometry, and
deletes the project at the end (--keep to leave it). Geometry mirrors the wave fixture (29.97
fps, start 01:00:00:00 = record 108000, two 221-f segments, 101-f insert at record 108221):
the #408 class is geometry-independent, but the assertions are only honest against known counts.

Frame-rate gotcha that silently corrupts the probe if ignored: timelineFrameRate only sticks
while the project has NO timelines (Resolve freezes timeline geometry at creation). At the wrong
rate appends RE-TIME — 221-f source ranges came back as 176-f items plus a gap — and the clip
counts stop meaning anything. So: delete every timeline in the fresh project BEFORE setting
settings, then assert the readback.

Session logs echo media paths, so they land in a gitignored `probe-sessions/` dir and are NEVER
committed; this file references media only through the untracked fixture.json.
"""
import argparse, datetime, pathlib, sys

BENCH = pathlib.Path.home() / "benchmarks/bench/resolve-agentic"
sys.path.insert(0, str(BENCH))
from build_fixture_effort_ab import Client, FIX, D  # fixture.json + the stdio MCP client

TODAY = datetime.date.today().strftime("%Y-%m-%d")
FPS_STR, START, SEG = str(FIX["timeline"]["fps"]), 108000, 221
INS_FRAMES, INS_SRC = D["insert_frames"], D["insert_source_start"]

RESULTS = []


def check(case, what, ok, detail=""):
    RESULTS.append({"case": case, "check": what, "ok": bool(ok)})
    print(f"  {'PASS' if ok else 'FAIL'}  {case}: {what}" + (f" — {detail}" if detail else ""))


class Probe:
    def __init__(self, project, logdir):
        self.project = project
        self.tl_a, self.tl_b = project + "_A", project + "_B"
        self.a = Client(str(pathlib.Path(logdir) / f"409probe-{project}-A.jsonl"))  # session A
        self.b = Client(str(pathlib.Path(logdir) / f"409probe-{project}-B.jsonl"))  # session B

    # ---- fixture -------------------------------------------------------------
    def build(self):
        a = self.a
        a.tool("project_manager", "close")
        a.tool("project_manager", "delete", {"name": self.project})          # idempotent
        a.tool("project_manager", "create", {"name": self.project})
        a.tool("project_manager", "load", {"name": self.project})
        check("fixture", "project loaded",
              (a.tool("project_manager", "get_current", {}) or {}).get("name") == self.project)
        doomed = [t["id"] for t in (a.tool("timeline", "list", {}) or {}).get("timelines", [])]
        if doomed:                                                           # rate needs no timelines
            r = a.tool("media_pool", "delete_timelines", {"timeline_ids": doomed})
            if r.get("confirm_token"):
                a.tool("media_pool", "delete_timelines",
                       {"timeline_ids": doomed, "confirm_token": r["confirm_token"]})
        for k, v in (("timelineResolutionWidth", str(FIX["timeline"]["width"])),
                     ("timelineResolutionHeight", str(FIX["timeline"]["height"])),
                     ("timelineFrameRate", FPS_STR)):
            a.tool("project_settings", "set_setting", {"name": k, "value": v})
            rb = (a.tool("project_settings", "get_setting", {"name": k}) or {}).get("settings")
            check("fixture", f"{k} readback", str(rb) == str(v), f"read back {rb!r}")
        imp = a.tool("media_pool", "safe_import_media", {"paths": [FIX["media_path"]],
                                                         "dry_run": False}) or {}
        clips = imp.get("clips") or []
        pool = next((c for c in clips if c.get("name") == FIX["clip_name"]), None)
        check("fixture", "media imported", pool is not None, f"{len(clips)} clip(s)")
        self.pool_id = (pool or {}).get("id")
        rows = [{"clip_id": self.pool_id, "start_frame": D["base_source_start"] + i * SEG,
                 "end_frame": D["base_source_start"] + (i + 1) * SEG,
                 "record_frame": START + i * SEG, "record_frame_mode": "absolute",
                 "track_index": 1, "media_type": 1} for i in range(2)]
        for name in (self.tl_a, self.tl_b):
            a.tool("media_pool", "create_timeline", {"name": name, "if_exists": "fail"})
            a.tool("timeline", "set_current", {"name": name})
            a.tool("media_pool", "append_to_timeline", {"clip_infos": rows})
            a.tool("timeline", "set_start_timecode", {"timecode": "01:00:00:00"})
        for name in (self.tl_a, self.tl_b):
            g = self.geom(name)
            check("fixture", f"{name} geometry",
                  g["count"] == 2 and all(e - s == SEG for s, e in g["spans"]),
                  f"count={g['count']} spans={g['spans']}")

    def geom(self, name):
        self.a.tool("timeline", "set_current", {"name": name})
        p = self.a.tool("timeline", "probe_timeline_structure", {"track_types": ["video"]}) or {}
        items = p.get("tracks", {}).get("video", {}).get("tracks", [{}])[0].get("items", [])
        return {"name": p.get("name"), "count": len(items), "end": p.get("end_frame"),
                "spans": [[i["start"], i["end"]] for i in items]}

    # ---- the gated mutation --------------------------------------------------
    def insert_params(self, pin=None):
        p = {"clip_infos": [{"media_pool_item_id": self.pool_id, "start_frame": INS_SRC,
                             "end_frame": INS_SRC + INS_FRAMES, "record_frame": START + SEG,
                             "record_frame_mode": "absolute", "track_index": 1, "media_type": 1}],
             "record_frame": START + SEG, "record_frame_mode": "absolute", "dry_run": False}
        if pin:
            p["timeline_name"] = pin
        return p

    def issue(self, pin=None):
        p = self.insert_params(pin)
        r = self.a.tool("timeline", "ripple_insert", p)     # token-less execute attempt mints it
        return p, (r or {}).get("confirm_token"), r

    def execute(self, p, tok):
        return self.a.tool("timeline", "ripple_insert", {**p, "confirm_token": tok}) or {}

    # ---- the four cases ------------------------------------------------------
    def cases(self):
        a, b = self.a, self.b
        base_a, base_b = self.geom(self.tl_a), self.geom(self.tl_b)

        # 1 — the 30a race
        a.tool("timeline", "set_current", {"name": self.tl_a})
        p, tok, issued = self.issue()
        check("1_race", "token minted by the token-less execute", bool(tok),
              (issued or {}).get("status"))
        b.tool("timeline", "set_current", {"name": self.tl_b})
        check("1_race", "session B really took current",
              (b.tool("timeline", "get_current", {}) or {}).get("name") == self.tl_b)
        x = self.execute(p, tok) if tok else {}
        check("1_race", "refused with TIMELINE_CHANGED",
              (x.get("error") or {}).get("code") == "TIMELINE_CHANGED",
              (x.get("error") or {}).get("message"))
        ga, gb = self.geom(self.tl_a), self.geom(self.tl_b)
        check("1_race", "zero writes on either timeline",
              ga["count"] == base_a["count"] and gb["count"] == base_b["count"],
              f"A {base_a['count']}->{ga['count']}, B {base_b['count']}->{gb['count']}")

        # 2 — moved away and back (the gate is a check, not a lock)
        a.tool("timeline", "set_current", {"name": self.tl_a})
        p, tok, _ = self.issue()
        b.tool("timeline", "set_current", {"name": self.tl_b})
        b.tool("timeline", "set_current", {"name": self.tl_a})
        x = self.execute(p, tok) if tok else {}
        ga, gb = self.geom(self.tl_a), self.geom(self.tl_b)
        check("2_moveback", "succeeds, writes A exactly once, B untouched",
              x.get("success") is True and ga["count"] == base_a["count"] + 1
              and gb["count"] == base_b["count"])
        base_a = ga

        # 3 — control, current never moved
        a.tool("timeline", "set_current", {"name": self.tl_a})
        p, tok, _ = self.issue()
        x = self.execute(p, tok) if tok else {}
        ga = self.geom(self.tl_a)
        check("3_control", "succeeds, writes A exactly once",
              x.get("success") is True and ga["count"] == base_a["count"] + 1)
        base_a = ga

        # 4 — pinned under the same race (the wave pattern: briefs pin the arm timeline)
        b.tool("timeline", "set_current", {"name": self.tl_b})
        p, tok, _ = self.issue(pin=self.tl_a)
        check("4_pinned", "current is B while the A-pinned calls run",
              (b.tool("timeline", "get_current", {}) or {}).get("name") == self.tl_b)
        x = self.execute(p, tok) if tok else {}
        ga, gb = self.geom(self.tl_a), self.geom(self.tl_b)
        check("4_pinned", "write landed on A with B current, B untouched",
              x.get("success") is True and ga["count"] == base_a["count"] + 1
              and gb["count"] == base_b["count"],
              f"A {base_a['count']}->{ga['count']}, B {gb['count']}, "
              f"err={(x.get('error') or {}).get('code')}")

    def teardown(self, keep):
        if keep:
            print("  (--keep: leaving the throwaway project in Resolve)")
            return
        r = self.a.tool("project_manager", "safe_project_delete",
                        {"name": self.project, "close_current": True}) or {}
        if r.get("confirm_token"):
            r = self.a.tool("project_manager", "safe_project_delete",
                            {"name": self.project, "close_current": True,
                             "confirm_token": r["confirm_token"]}) or {}
        # 5.7.13 surface drift: project_manager.list entries are bare name STRINGS
        # (dicts pre-5.7.12) — normalize both forms.
        left = [(p.get("name") if isinstance(p, dict) else p) for p in
                (self.a.tool("project_manager", "list", {}) or {}).get("projects", [])]
        check("teardown", "throwaway project deleted", self.project not in left, f"left={left}")

    def run(self, keep):
        print(f"#409 confirm-token binding probe — project {self.project!r}")
        print("  sessions A and B are separate MCP server processes (two wave sessions' shape)")
        self.build()
        self.cases()
        self.teardown(keep)
        bad = [r for r in RESULTS if not r["ok"]]
        print(f"\nRESULT: {len(RESULTS) - len(bad)}/{len(RESULTS)} checks passed"
              + ("" if not bad else " — FAILING: "
                 + "; ".join(f"{r['case']}/{r['check']}" for r in bad)))
        for c in (self.a, self.b):
            c.close()
        return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=f"_mcp_409probe-{TODAY}")
    ap.add_argument("--keep", action="store_true", help="leave the throwaway project in Resolve")
    ap.add_argument("--logdir", default=str(BENCH / f"probe-sessions/409-{TODAY}"),
                    help="where the session logs go (gitignored: they echo media paths)")
    a = ap.parse_args()
    pathlib.Path(a.logdir).mkdir(parents=True, exist_ok=True)
    return Probe(a.project, a.logdir).run(a.keep)


if __name__ == "__main__":
    sys.exit(main())
