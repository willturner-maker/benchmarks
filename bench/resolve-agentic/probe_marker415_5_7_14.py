#!/usr/bin/env python3
"""#415 follow-up test on v5.7.14 / Resolve Studio 21.2.1 (Samuel's requested validation).

Samuel (2026-12-03): fix shipped in 5.7.14 but "not validated live"; open question = where do
the 60 and 108060 marker keys actually PLACEMENT-SIT on 21.2.1. His prediction: markers count
from the timeline start (one convention), so 108060 sits ~1 h into a long timeline; if instead
the 108060 marker appears at 01:00:02:00, Resolve changed semantics since 21.0.0.48.

VERDICT (2026-12-03, see results/marker415-2026-12-03/README.md): Samuel's reading confirmed —
green key 108060 sits at ruler 02:00:02:00 = exactly 108,060 frames past the timeline start;
zero green pixels at start+60. One convention; Resolve 21.2.1 unchanged. 5.7.14 warnings /
frame_convention / out_of_range / if_absolute_then_frame all verified live.

Flow (run default first, then the built-in scripting leg, then --getall, then --teardown):

  1. default: build scratch project _mcp_Marker415-2026-12-03 with two timelines, both
     start TC 01:00:00:00 (29.97 DF):
       _short  442 f (two 221-f clips; clips cover frame 60)
       _long   ~490 clips appended, absolute end frame 216290 = start 108000 + 108290,
               so BOTH candidate positions for key 108060 are inside the timeline
     Then on _short: MCP timeline_markers.add frame=60 (live), frame=108060 (DRY then
     LIVE) — warnings captured both ways.
  2. built-in Resolve MCP leg (run_script; prints the exact snippet): on BOTH timelines
     scripting AddMarker(60, "Blue", ...) and AddMarker(108060, "Green", ...).
     NOTE AddMarker returns False on an already-occupied key (collision) — on _short the
     60/108060 keys were taken by the MCP adds in step 1; that is expected.
  3. UI placement check (screenshots): playhead via SetCurrentTimecode; ruler ticks are the
     ground truth (Viewer TC label disagrees hours-in on DF — bench quirk, noted on-thread):
       pos1 TC "01:00:02:00" = start+60 f   -> "Resolve changed" condition = green here
       pos2 ruler 02:00:02:00 = start+108060 f -> convention prediction = green here
  4. --getall: timeline_markers.get_all payloads -> frame_convention / out_of_range /
     if_absolute_then_frame (NEW in 5.7.14).
  5. --teardown: project_manager.delete {close_current: true}.

Console output is the committable evidence (Client._scrub masks media paths).
"""
import json, sys
from build_fixture_effort_ab import Client, FIX, D, TL_W, TL_H, FPS

PROJ = "_mcp_Marker415-2026-12-03"
SEG = 221
BASE_SRC = D["base_source_start"]
START_TC = 108000            # 01:00:00:00 @ 29.97DF in absolute frames
LONG_TARGET = START_TC + 108290   # cover absolute frame start+108060 inside the timeline


def build(c):
    print("create:", str(c.tool("project_manager", "create", {"name": PROJ}))[:100])
    c.tool("project_manager", "load", {"name": PROJ})
    for k, v in (("timelineResolutionWidth", str(TL_W)), ("timelineResolutionHeight", str(TL_H)),
                 ("timelineFrameRate", str(FPS))):
        c.tool("project_settings", "set_setting", {"name": k, "value": v})
    c.tool("media_pool", "safe_import_media", {"paths": [FIX["media_path"]]})
    clips = c.tool("folder", "get_clips").get("clips", [])
    clip_id = next(x.get("id") or x.get("media_pool_item_id") for x in clips
                   if FIX["clip_name"] in (x.get("name") or ""))
    c.tool("media_pool", "create_timeline", {"name": PROJ + "_short"})
    c.tool("media_pool", "create_timeline", {"name": PROJ + "_long"})
    ids = {t["name"]: t["id"] for t in c.tool("timeline", "list").get("timelines", [])}
    short, long_ = ids[PROJ + "_short"], ids[PROJ + "_long"]

    def rows(src, rec):
        return {"media_pool_item_id": clip_id, "start_frame": src, "end_frame": src + SEG,
                "record_frame": rec, "record_frame_mode": "absolute", "track_index": 1,
                "media_type": 1}

    # ---- short timeline: 442 f, clips cover frame 60 ----
    c.tool("timeline", "set_current", {"name": PROJ + "_short"})
    c.tool("timeline", "set_start_timecode", {"timecode": "01:00:00:00"})
    c.tool("media_pool", "append_to_timeline",
           {"timeline_name": PROJ + "_short",
            "clip_infos": [rows(BASE_SRC, START_TC), rows(BASE_SRC + SEG, START_TC + SEG)]})

    r3 = c.tool("timeline_markers", "add", {"name": "C_mcp60", "color": "Blue", "note": "",
                                           "custom_data": "", "duration": 1, "frame": 60,
                                           "timeline_id": short})
    print("MCP add frame=60:", json.dumps({k: r3.get(k) for k in ("success", "frame", "warnings")}))
    for mode in (True, False):
        r4 = c.tool("timeline_markers", "add", {"name": "D_mcp108060", "color": "Purple",
                                                "note": "", "custom_data": "", "duration": 1,
                                                "frame": START_TC + 60, "timeline_id": short,
                                                "dry_run": mode})
        print("MCP add frame=108060 %s:" % ("DRY" if mode else "LIVE"),
              json.dumps({k: r4.get(k) for k in ("success", "frame", "warnings")}))

    # ---- long timeline: video-only appends through absolute LONG_TARGET ----
    c.tool("timeline", "set_current", {"name": PROJ + "_long"})
    c.tool("timeline", "set_start_timecode", {"timecode": "01:00:00:00"})
    rec, added = START_TC, 0
    while rec < LONG_TARGET:
        batch = []
        while len(batch) < 50 and rec < LONG_TARGET:
            batch.append(rows(BASE_SRC, rec)); rec += SEG
        c.tool("media_pool", "append_to_timeline",
               {"timeline_name": PROJ + "_long", "clip_infos": batch})
        added += len(batch)
    items = c.tool("timeline", "get_items", {"track_type": "video", "track_index": 1,
                                             "timeline_id": long_}).get("items", [])
    print("long timeline: rows added =", added, "| video items =", len(items),
          "| last end =", max((int(i.get("end") or 0) for i in items), default=None))

    print("\n== built-in scripting leg (run_script) ==")
    print("  for tl in (_short, _long): tl.SetCurrentTimeline first, then")
    print("    AddMarker(60, 'Blue', 'E_60'/'A_script60', '', 1)")
    print("    AddMarker(108060, 'Green', 'F_108060'/'B_script108060', '', 1)")
    print("  (False on _short keys 60/108060 = collision with the MCP adds above)")
    print("== screenshot targets ==")
    print("  pos1 SetCurrentTimecode('01:00:02:00')  -> green here would mean 'Resolve changed'")
    print("  pos2 ruler 02:00:02:00 (= start+108060 f) -> green here = count-from-start confirmed")


def getall(c):
    c.tool("project_manager", "load", {"name": PROJ})
    ids = {t["name"]: t["id"] for t in c.tool("timeline", "list").get("timelines", [])}
    for suf in ("_short", "_long"):
        p = c.tool("timeline_markers", "get_all", {"timeline_id": ids[PROJ + suf]})
        top = {k: v for k, v in p.items() if k not in ("markers", "_operation", "_versioning",
                                                       "_analysis")}
        print(suf, "payload fields:", json.dumps(top)[:600])
        print(suf, "marker keys:", sorted(p.get("markers", {}).keys(), key=int))


def teardown(c):
    r = c.tool("project_manager", "delete", {"name": PROJ, "close_current": True})
    if isinstance(r, dict) and r.get("confirm_token"):
        r = c.tool("project_manager", "delete", {"name": PROJ, "close_current": True,
                                                 "confirm_token": r["confirm_token"]})
    print("delete:", str(r)[:160])
    left = [p if isinstance(p, str) else p.get("name")
            for p in (c.tool("project_manager", "list", {}).get("projects") or [])]
    print("left:", left)


def main():
    c = Client("/tmp/marker415.log")
    if "--getall" in sys.argv:
        getall(c)
    elif "--teardown" in sys.argv:
        teardown(c)
    else:
        build(c)
    c.p.stdin.close(); c.p.terminate()


if __name__ == "__main__":
    main()
