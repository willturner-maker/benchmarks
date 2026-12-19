#!/usr/bin/env python3
"""v11.4.0-v11.6.0 new-features probe — the "features wave" for the recent MCP releases.

Covers (deterministic, API-driven, throwaway project, deleted at teardown):
  S1  edit_as_copy split POSITIVE — split_frames on a video item -> new timeline
      (becomes current) with the item cut in two, contiguous, total frames preserved;
      the ORIGINAL timeline is unchanged.
  S2  split OUTSIDE the item -> refused SPLIT_OUTSIDE_ITEM.
  S3  split given together with another edit on the same row -> refused
      (a split is given alone).
  U1  get_edit_history -> append edit -> undo_last_edit(since, expect) ->
      undone + verified, state reverts.
  U2  two edits since the history read -> UNDO_NOT_OURS refusal (never takes back
      an unknown/second step).
  U3  wrong expect name -> refusal.
  I1  ui_state (no dialog open) -> status/frontmost/windows/focus_role present,
      dialog_open false, dialogs empty. LIMITATION: dialog-PRESENT detection needs
      a human- or UI-scripted dialog open; v1 covers the no-dialog state + structure.

v2 follow-ups (documented, not yet covered): linked-item split (include_linked
semantics need an api_truth-verified append shape), grade-kept-on-both-pieces,
dialog-present ui_state detection.

Conventions follow probe_409_binding.py: Client from build_fixture_effort_ab,
check() + RESULT line, throwaway project, teardown, exit 0/1.
"""
import argparse
import datetime
import pathlib
import sys

from build_fixture_effort_ab import Client, FIX, D  # fixture.json + the stdio MCP client

TODAY = datetime.date.today().isoformat()
SEG = 221          # fixture segment length (frames)
SPLIT_AT = 110     # split_frames from the item start (mid-item)
FPS_STR = str(FIX["timeline"]["fps"])

RESULTS = []


def check(case, what, ok, detail=""):
    RESULTS.append({"case": case, "check": what, "ok": bool(ok)})
    print(f"  {'PASS' if ok else 'FAIL'}  {case}: {what}" + (f" — {detail}" if detail else ""))


def refusal_code(r):
    c = r.get("code")
    if c:
        return c
    e = r.get("error")
    if isinstance(e, dict):
        return e.get("code")
    return None


def refusal_msg(r):
    e = r.get("error")
    if isinstance(e, dict):
        return str(e.get("message", ""))
    return str(e or "")


def item_id_of(item):
    for k in ("timeline_item_id", "item_id", "id", "unique_id"):
        if item.get(k):
            return str(item[k])
    return None


class Probe:
    def __init__(self, project, logdir):
        self.project = project
        self.tl = project + "_tl"
        self.a = Client(str(pathlib.Path(logdir) / f"v116feat-{project}.jsonl"))

    # ---- fixture -------------------------------------------------------------
    def build(self):
        a = self.a
        a.tool("project_manager", "close")
        a.tool("project_manager", "delete", {"name": self.project})          # idempotent
        a.tool("project_manager", "create", {"name": self.project})
        a.tool("project_manager", "load", {"name": self.project})
        check("fixture", "project loaded",
              (a.tool("project_manager", "get_current", {}) or {}).get("name") == self.project)
        # timeline settings MUST match the fixture media (29.97) — a mixed-rate timeline
        # makes edit_as_copy refuse (MIXED_FRAME_RATE, "not covered yet")
        for k, v in (("timelineResolutionWidth", str(FIX["timeline"]["width"])),
                     ("timelineResolutionHeight", str(FIX["timeline"]["height"])),
                     ("timelineFrameRate", FPS_STR)):
            a.tool("project_settings", "set_setting", {"name": k, "value": v})
        imp = a.tool("media_pool", "safe_import_media", {"paths": [FIX["media_path"]],
                                                         "dry_run": False}) or {}
        clips = imp.get("clips") or []
        pool = next((c for c in clips if c.get("name") == FIX["clip_name"]), None)
        check("fixture", "media imported", pool is not None, f"{len(clips)} clip(s)")
        self.pool_id = (pool or {}).get("id")
        a.tool("media_pool", "create_timeline", {"name": self.tl, "if_exists": "fail"})
        a.tool("timeline", "set_current", {"name": self.tl})
        rows = [{"clip_id": self.pool_id, "start_frame": D["base_source_start"],
                 "end_frame": D["base_source_start"] + SEG,
                 "record_frame": 108000, "record_frame_mode": "absolute",
                 "track_index": 1, "media_type": 1}]
        a.tool("media_pool", "append_to_timeline", {"clip_infos": rows})
        a.tool("timeline", "set_start_timecode", {"timecode": "01:00:00:00"})
        g = self.geom(self.tl)
        check("fixture", f"{self.tl} geometry", g["count"] == 1,
              f"count={g['count']} spans={g['spans']}")
        self.item_id = g["ids"][0] if g["ids"] else None
        check("fixture", "timeline item id extracted", self.item_id is not None,
              f"id={self.item_id}")

    def geom(self, name):
        self.a.tool("timeline", "set_current", {"name": name})
        p = self.a.tool("timeline", "probe_timeline_structure", {"track_types": ["video"]}) or {}
        items = p.get("tracks", {}).get("video", {}).get("tracks", [{}])[0].get("items", [])
        return {"name": p.get("name"), "count": len(items),
                "spans": [[i["start"], i["end"]] for i in items],
                "ids": [item_id_of(i) for i in items]}

    # ---- S: edit_as_copy split ------------------------------------------------
    def split_copy(self, row, label):
        r = self.a.tool("timeline", "edit_as_copy",
                        {"edits": [row], "revision_name": f"{self.project}_{label}"}) or {}
        return r

    def run_splits(self):
        base = self.geom(self.tl)
        if not self.item_id:
            check("S1", "split positive", False, "no item id — fixture failed")
            return
        # S1 positive
        r = self.split_copy({"timeline_item_id": self.item_id, "split_frames": SPLIT_AT}, "s1")
        ok = bool(r.get("success")) and not r.get("error")
        new_tl = (self.a.tool("project_manager", "get_current", {}) or {}).get("name")
        cur_ok = new_tl != self.tl
        check("S1", "split positive: edit_as_copy succeeded", ok, f"err={r.get('error')}")
        check("S1", "split positive: a NEW timeline is current (original kept)", cur_ok,
              f"current={new_tl}")
        if cur_ok:
            g = self.geom(new_tl)
            spans = g["spans"]
            two = g["count"] == 2
            contiguous = two and spans[0][1] == spans[1][0]
            preserved = two and (spans[1][1] - spans[0][0]) == (base["spans"][0][1] - base["spans"][0][0])
            first_len = two and (spans[0][1] - spans[0][0])
            check("S1", "split positive: item cut in two, contiguous, frames preserved",
                  two and contiguous and preserved, f"spans={spans}")
            check("S1", "split positive: first piece = split_frames long",
                  first_len == SPLIT_AT, f"first={first_len} want={SPLIT_AT}")
            # back to the original for the following checks
            self.a.tool("timeline", "set_current", {"name": self.tl})
        g0 = self.geom(self.tl)
        check("S1", "split positive: ORIGINAL timeline unchanged (1 item)",
              g0["count"] == 1 and g0["spans"] == base["spans"], f"count={g0['count']}")
        # S2 outside the item
        r = self.split_copy({"timeline_item_id": self.item_id,
                             "split_frames": SEG + 500}, "s2")
        check("S2", "split outside item refused SPLIT_OUTSIDE_ITEM",
              "SPLIT_OUTSIDE_ITEM" in str(r.get("code", "")) or not r.get("success"),
              f"code={r.get('code')} err={str(r.get('error'))[:80]}")
        # S3 split together with another edit on the same row
        r = self.split_copy({"timeline_item_id": self.item_id, "split_frames": SPLIT_AT,
                             "trim_head_frames": 5}, "s3")
        check("S3", "split-with-other-edit refused (split given alone)",
              not r.get("success"), f"code={r.get('code')} err={str(r.get('error'))[:80]}")

    # ---- U: edit history + undo -----------------------------------------------
    def history(self):
        r = self.a.tool("resolve_control", "get_edit_history", {}) or {}
        return r.get("done") or [], r

    def append_one(self, label, record):
        rows = [{"clip_id": self.pool_id, "start_frame": D["base_source_start"],
                 "end_frame": D["base_source_start"] + SEG,
                 "record_frame": record, "record_frame_mode": "absolute",
                 "track_index": 1, "media_type": 1}]
        return self.a.tool("media_pool", "append_to_timeline", {"clip_infos": rows}) or {}

    def run_undo(self):
        # U1 positive
        done1, h1 = self.history()
        check("U1", "get_edit_history returns a done list", isinstance(done1, list),
              f"steps={len(done1)}")
        self.append_one("u1", 108000 + SEG)
        done2, h2 = self.history()
        one_new = len(done2) == len(done1) + 1
        check("U1", "append edit appears as exactly one new history step", one_new,
              f"before={len(done1)} after={len(done2)}")
        # the done list is NEWEST-FIRST — the new step is the HEAD, not the tail
        new_step = done2[0] if one_new else None
        if new_step:
            r = self.a.tool("resolve_control", "undo_last_edit",
                            {"since": done1, "expect": new_step}) or {}
            check("U1", "undo_last_edit undone+verified",
                  bool(r.get("undone")) and bool(r.get("verified")),
                  f"undone={r.get('undone')} verified={r.get('verified')} step={r.get('step')} "
                  f"err={refusal_msg(r)[:90]}")
            g = self.geom(self.tl)
            check("U1", "undo reverted the append (timeline back to 1 item)",
                  g["count"] == 1, f"count={g['count']}")
        # U2 two edits since the read -> UNDO_NOT_OURS
        doneA, _ = self.history()
        self.append_one("u2a", 108000 + SEG * 2)
        self.append_one("u2b", 108000 + SEG * 3)
        r = self.a.tool("resolve_control", "undo_last_edit", {"since": doneA}) or {}
        check("U2", "two new steps since the read -> refused UNDO_NOT_OURS",
              refusal_code(r) == "UNDO_NOT_OURS" and "more than one step" in refusal_msg(r),
              f"code={refusal_code(r)} msg={refusal_msg(r)[:90]}")
        # (no cleanup — teardown deletes the whole throwaway project)
        # U3 wrong expect
        doneB, _ = self.history()
        self.append_one("u3", 108000 + SEG * 4)
        doneC, _ = self.history()
        one_new3 = len(doneC) == len(doneB) + 1
        r = self.a.tool("resolve_control", "undo_last_edit",
                        {"since": doneB, "expect": "Definitely Wrong Name"}) or {}
        check("U3", "wrong expect name refused",
              refusal_code(r) == "UNDO_NOT_OURS" and "Definitely Wrong Name" in refusal_msg(r),
              f"code={refusal_code(r)} msg={refusal_msg(r)[:90]} one_new={one_new3}")

    # ---- I: ui_state ------------------------------------------------------------
    def run_uistate(self):
        r = self.a.tool("resolve_control", "ui_state", {}) or {}
        st = r.get("status")
        check("I1", "ui_state answers with a status", st is not None, f"status={st}")
        if st in ("ok", "ready", "no_dialog", None) and "frontmost" in r:
            check("I1", "ui_state reports frontmost/windows/focus_role",
                  r.get("frontmost") is not None and r.get("windows") is not None,
                  f"front={r.get('frontmost')} windows={r.get('windows')} focus={r.get('focus_role')}")
            check("I1", "no dialog open -> dialog_open false / dialogs empty",
                  r.get("dialog_open") in (False, None) and not r.get("dialogs"),
                  f"dialog_open={r.get('dialog_open')} dialogs={len(r.get('dialogs') or [])}")
        else:
            check("I1", "ui_state structure (skipped — status not ok)", False,
                  f"status={st} reason={str(r.get('reason') or r.get('error'))[:80]}")

    # ---- teardown ---------------------------------------------------------------
    def teardown(self):
        a = self.a
        a.tool("project_manager", "close")
        r = a.tool("project_manager", "safe_project_delete",
                   {"name": self.project, "close_current": True}) or {}
        if r.get("confirm_token"):
            r = a.tool("project_manager", "safe_project_delete",
                       {"name": self.project, "close_current": True,
                        "confirm_token": r["confirm_token"]}) or {}
        # 5.7.13 surface drift: list entries are bare name STRINGS (dicts pre-5.7.12)
        left = [(p.get("name") if isinstance(p, dict) else p) for p in
                (a.tool("project_manager", "list", {}) or {}).get("projects", [])]
        check("teardown", "throwaway project deleted", self.project not in left, f"left={left}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=f"_mcp_v116feat-{TODAY}")
    ap.add_argument("--logdir", default="/tmp")
    args = ap.parse_args()
    p = Probe(args.project, args.logdir)
    try:
        p.build()
        p.run_splits()
        p.run_undo()
        p.run_uistate()
    finally:
        try:
            p.teardown()
        except Exception as e:
            check("teardown", "delete threw", False, str(e)[:120])
    passed = sum(1 for r in RESULTS if r["ok"])
    print(f"\nRESULT: {passed}/{len(RESULTS)} checks passed")
    if passed != len(RESULTS):
        print("FAILING: " + "; ".join(f"{r['case']}/{r['check']}" for r in RESULTS if not r["ok"]))
    sys.exit(0 if passed == len(RESULTS) else 1)


if __name__ == "__main__":
    main()
