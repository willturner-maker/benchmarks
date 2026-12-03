#!/usr/bin/env python3
"""#382-residual probe (5.7.13): does set_clips_linked respect a timeline pin under
current-timeline hijack? And the marker frame-key fork (MCP path) re-measured.

Why: agbench-31a T3r1's TWO set_clips_linked calls were UNPINNED (our brief still teaches
"IGNORE pins" for this action — brief text predates the #382 fix in 5.3.0 and its 5.7.7
confirm_token-binding follow-up). Upstream tests harden ripple_insert/append/set_name but
say nothing about set_clips_linked. This probe decides whether the brief is stale (pin works)
or the action is a real gap (pin ignored / no guard) on the current pin 5.7.13.

Method (scratch project, single server, deterministic hijack = explicit set_current):
  P0 build _probebase (two linked 221-f pairs, start TC 01:00:00:00) + _probeother (empty).
  P1 control, unpinned under hijack: current=_probeother, set_clips_linked(base clip ids,
     no pin)  -> expect failed/foreign-ids naming _probeother (reproduces the wave capture).
  P2 pinned under hijack: current=_probeother, set_clips_linked(..., timeline_id=<base id>)
     -> classify: PIN-HONORED (success, response names base) / GUARD-REFUSAL (TIMELINE_PIN_LOST
     or TIMELINE_CHANGED) / SILENT-MISBIND (success, response names other) / other.
  P3 structural truth: re-read base links; nothing on other.
  M1 marker MCP path: timeline_markers.add frame=60 pinned to base; get_all -> show raw keys.
     (Builtin AddMarker leg is taken from the interactive session on the same loaded project.)

Scratch project _mcp_PinProbe-2026-12-03; teardown at end (project_manager.delete; note the
21.x UI-gating marker - if delete returns False, deletion is a UI leg).
Log stays LOCAL (media-path scrubbed by Client._scrub anyway); console verdict is committable.
"""
import json, sys, time
from build_fixture_effort_ab import Client, FIX, D, START

PROJ = "_mcp_PinProbe-2026-12-03"
SEG = 221
BASE_SRC = D["base_source_start"]

def tl_ids(c):
    return {t["name"]: t["id"] for t in c.tool("timeline", "list").get("timelines", [])}

def main():
    c = Client("/tmp/pinprobe.log")
    print("create:", str(c.tool("project_manager", "create", {"name": PROJ}))[:120])
    c.tool("project_manager", "load", {"name": PROJ})
    from build_fixture_effort_ab import TL_W, TL_H, FPS
    for k, v in (("timelineResolutionWidth", str(TL_W)), ("timelineResolutionHeight", str(TL_H)),
                 ("timelineFrameRate", str(FPS))):
        c.tool("project_settings", "set_setting", {"name": k, "value": v})
    imp = c.tool("media_pool", "safe_import_media", {"paths": [FIX["media_path"]]})
    clips = c.tool("folder", "get_clips").get("clips", [])
    clip_id = next(x.get("id") or x.get("media_pool_item_id") for x in clips
                   if FIX["clip_name"] in (x.get("name") or ""))
    c.tool("media_pool", "create_timeline", {"name": PROJ + "_probebase"})
    c.tool("media_pool", "create_timeline", {"name": PROJ + "_probeother"})
    ids = tl_ids(c)
    base, other = ids[PROJ + "_probebase"], ids[PROJ + "_probeother"]
    c.tool("timeline", "set_current", {"name": PROJ + "_probebase"})
    c.tool("timeline", "set_start_timecode", {"timecode": "01:00:00:00"})

    def rows(clip_id, src, frames, rec):
        one = {"media_pool_item_id": clip_id, "start_frame": src, "end_frame": src + frames,
               "record_frame": rec, "record_frame_mode": "absolute", "track_index": 1}
        return [dict(one, media_type=1), dict(one, media_type=2)]
    c.tool("media_pool", "append_to_timeline",
           {"timeline_name": PROJ + "_probebase",
            "clip_infos": rows(clip_id, BASE_SRC, SEG, START) + rows(clip_id, BASE_SRC + SEG, SEG, START + SEG)})
    vi = c.tool("timeline", "get_items", {"track_type": "video", "track_index": 1, "timeline_name": PROJ + "_probebase"}).get("items", [])
    ai = c.tool("timeline", "get_items", {"track_type": "audio", "track_index": 1, "timeline_name": PROJ + "_probebase"}).get("items", [])
    pair = [vi[0].get("id") or vi[0].get("item_id"), ai[0].get("id") or ai[0].get("item_id")]
    c.tool("timeline", "set_clips_linked", {"clip_ids": pair, "linked": True, "timeline_name": PROJ + "_probebase"})
    lk0 = c.tool("timeline_item", "get_linked_items", {"track_type": "video", "track_index": 1,
                                                       "item_index": 1, "timeline_id": base})
    print("P0 pre: base pair1 linked items:", len(lk0.get("items", [])))

    # P1 control: unpinned under hijack
    c.tool("timeline", "set_current", {"name": PROJ + "_probeother"})
    r1 = c.tool("timeline", "set_clips_linked", {"clip_ids": pair, "linked": True})
    op1 = json.dumps(r1)
    named = [n for n in (PROJ + "_probebase", PROJ + "_probeother") if n in op1]
    print("P1 unpinned+hijacked: success=", r1.get("success"), "named:", named)

    # P2 pinned under hijack
    r2 = c.tool("timeline", "set_clips_linked", {"clip_ids": pair, "linked": True, "timeline_id": base})
    code = ((r2.get("error") or {}).get("code") if isinstance(r2.get("error"), dict) else r2.get("error"))
    named2 = [n for n in (PROJ + "_probebase", PROJ + "_probeother") if n in json.dumps(r2)]
    verdict = ("PIN-HONORED" if r2.get("success") and PROJ + "_probebase" in named2 else
               "GUARD-REFUSAL" if code in ("TIMELINE_PIN_LOST", "TIMELINE_CHANGED") else
               "SILENT-MISBIND" if r2.get("success") else f"OTHER:{code}")
    print("P2 pinned+hijacked: success=", r2.get("success"), "code=", code, "named:", named2, "=>", verdict)

    # P3 structural truth
    lk3 = c.tool("timeline_item", "get_linked_items", {"track_type": "video", "track_index": 1,
                                                       "item_index": 1, "timeline_id": base})
    oth = c.tool("timeline", "probe_timeline_structure", {"timeline_id": other})
    print("P3 base pair1 links:", len(lk3.get("items", [])), "| other video items:",
          len((oth.get("video") or oth.get("video_items") or [])))

    # M1 marker MCP path
    m = c.tool("timeline_markers", "add", {"name": "forkprobe_mcp", "color": "Blue", "note": "",
                                            "custom_data": "", "duration": 1, "frame": 60, "timeline_id": base})
    print("M1 markers.add(frame=60):", str(m)[:160])
    ms = c.tool("timeline_markers", "get_all", {"timeline_id": base}).get("markers")
    keys = sorted(int(k) for k in (ms or {}).keys()) if isinstance(ms, dict) else \
           sorted(x.get("start", x.get("frame")) for x in (ms or []))
    print("M1 marker keys after MCP add:", keys)
    print("project left loaded, current =", PROJ + "_probebase (for the builtin AddMarker leg)")
    c.p.stdin.close(); c.p.terminate()
    return verdict

if __name__ == "__main__":
    main()
