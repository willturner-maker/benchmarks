# davinci-resolve-mcp #415 — marker placement validation on Resolve Studio 21.2.1

Run 2026-12-03 with MCP v5.7.14 (the release carrying Samuel's #415 fix) via
`probe_marker415_5_7_14.py` + the built-in Resolve MCP scripting leg.
Scratch project `_mcp_Marker415-2026-12-03` (deleted after the run — wrapper
`project_manager.delete {close_current: true}`, attempts:1).

## Setup

Two timelines, both start TC `01:00:00:00` (29.97 DF):

- `_short` — 442 frames (two 221-f clips; clips cover frame 60)
- `_long` — 490 appended clips, end frame 216290 (start 108000 + 108290), so
  BOTH candidate positions for key `108060` are inside the timeline

Markers: blue key `60`, green key `108060` on both timelines (scripting
`AddMarker`, plus MCP `timeline_markers.add` on `_short`).

## Verdict — Samuel's reading confirmed

- **`_long`, key 108060 (green) sits at ruler `02:00:02:00` = exactly 108,060
  frames past the timeline START** (`pos2_green_at_108060.png`).
- At the start+60 position (`pos1_blue_at_frame60.png`) the blue marker sits at
  the playhead and a pixel scan of the full marker band (x 3420–6660,
  y 1250–1700, full-frame 7680x2400) finds **zero green pixels** — no absolute
  re-interpretation.
- => Marker keys count from the timeline start on 21.2.1; ONE convention;
  Resolve has NOT changed since #66's check on 21.0.0.48.

## 5.7.14 payload fields, live-verified on 21.2.1

- `timeline_markers.add frame=108060` on the 442-f timeline returns
  `warnings[0].code = MARKER_FRAME_OUT_OF_RANGE` with
  `timeline_length_frames: 442, timeline_start_frame: 108000,
  if_absolute_then_frame: 60` — **in dry run AND live**.
- `timeline_markers.get_all` on `_short` adds `frame_convention:
  "relative_to_timeline_start"` + `out_of_range` listing key 108060; on `_long`
  the payload is just `frame_convention` (108060 is in range by length) —
  exactly the length-based behavior described in the release notes.
- `AddMarker` on an occupied key returns `False` (collision), not an error —
  the `False` results on `_short` were collisions with the earlier MCP-added
  `60`/`108060` markers.

## UI quirk noted (Resolve, not the MCP server)

Viewer TC readout vs timeline-ruler labels disagree hours-in on this DF
timeline: `SetCurrentTimecode("02:00:05:20")` parked the playhead under ruler
`~02:00:0x`. Ruler ticks are the ground truth for placement screenshots.
Also: built-in `mcp_tool("describe_timeline", ...)` shim throws
`name 'tracing' is not defined` on 21.2.1 — call `describe_timeline` as a
direct tool instead.
