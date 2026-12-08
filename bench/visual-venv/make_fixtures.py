#!/usr/bin/env python3
"""Regenerate the visual-venv bench fixtures (fixture_f240.png + fixture_f240_h264.mp4).

WHY THIS SCRIPT EXISTS (2026-12-07): the original fixtures were on-disk-only (never
committed — too large for the repo pattern) and went MISSING before run7. The README's
sha256s (png 12662c771c1a…, mp4 1ec7a3a6677d…) describe the ORIGINAL bytes and are
NOT reproducible: encoder-version drift (OpenCV 5.0.0.93→5.1.0.95 PNG encoder; the
FFmpeg 9.0.2 bump in opencv-contrib) changes the encoded output even from the same
source frame. Regeneration therefore restores FUNCTIONAL equivalence (same source
frame, same dimensions, same CRF) — byte/sha continuity across the run series is
broken at 2026-12-07 and any face-count or timing diff vs run5/run6 carries a
re-encode-noise caveat. Disclose in the run's record.

SOURCE: the 8128×4288 anamorphic HEVC Main 10 choral-recording camera file (~46 min),
resolved from the UNTRACKED `fixture-source.json` beside this script ({"src": "<absolute
path>"}) — the repo's media-identity conventions keep camera filenames, event dates and
volume names out of committed content (precommit deny terms). Frame: t=240 s — the
README's chosen extract (the f5200 extract was too sparse: 0 faces at 0.5). Baseline
face count on the ORIGINAL fixture: 91 @ 0.5 (tiled 4x3 route); the regenerated frame
should land within re-encode noise of that.

USAGE:  python3 make_fixtures.py [--src "/path/to/source.MOV"] [--t 240]
(without --src it reads fixture-source.json). Writes fixture_f240.png +
fixture_f240_h264.mp4 beside this script and prints sha256 + dimensions + the new
shas for the record.
"""
import argparse, hashlib, json, pathlib, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
SRC_CONFIG = HERE / "fixture-source.json"


def resolve_src(cli_val):
    if cli_val:
        return cli_val
    if SRC_CONFIG.is_file():
        s = (json.loads(SRC_CONFIG.read_text()) or {}).get("src")
        if s:
            return s
    sys.exit("no source configured: pass --src, or create the untracked fixture-source.json "
             '({"src": "<absolute path to the source camera file>"}) — per the repo\'s '
             "media-identity conventions the path is never committed")


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=None)
    ap.add_argument("--t", type=float, default=240.0, help="source time in seconds")
    a = ap.parse_args()
    src = pathlib.Path(resolve_src(a.src))
    if not src.is_file():
        sys.exit(f"source not found: {src}")
    png, mp4 = HERE / "fixture_f240.png", HERE / "fixture_f240_h264.mp4"

    # 1) frame at t -> PNG (ffmpeg decodes HEVC Main10 to 8-bit rgb24 PNG;
    #    cv2.imread then reads it as 8-bit BGR, matching the original fixture's shape)
    r = subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                        "-ss", str(a.t), "-i", str(src), "-frames:v", "1", str(png)],
                       capture_output=True, text=True)
    if r.returncode != 0 or not png.is_file():
        sys.exit(f"PNG extraction failed: {r.stderr[:300]}")

    # 2) same frame -> single-frame H.264 CRF18 (the README's encode; yuv420p for
    #    VideoCapture compatibility)
    r = subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                        "-i", str(png), "-c:v", "libx264", "-crf", "18",
                        "-pix_fmt", "yuv420p", "-frames:v", "1", str(mp4)],
                       capture_output=True, text=True)
    if r.returncode != 0 or not mp4.is_file():
        sys.exit(f"MP4 encode failed: {r.stderr[:300]}")

    # 3) verify + report
    try:
        import cv2
        img = cv2.imread(str(png))
        cap = cv2.VideoCapture(str(mp4))
        ok, frame = cap.read()
        cap.release()
        print(f"png:  {png.name}  {img.shape[1]}x{img.shape[0]}  {img.shape[2]}ch  sha256={sha256(png)[:16]}…")
        print(f"mp4:  {mp4.name}  read={ok}  frame={frame.shape[1] if ok else '-'}x{frame.shape[0] if ok else '-'}  sha256={sha256(mp4)[:16]}…")
        if img.shape[1] != 8128 or img.shape[0] != 4288:
            print(f"WARNING: dimensions {img.shape[1]}x{img.shape[0]} != expected 8128x4288", file=sys.stderr)
    except ImportError:
        print("png/mp4 written (cv2 unavailable in this python — dimension check skipped)")
    print("NOTE: shas differ from the original fixture by design (encoder drift) — "
          "record the provenance in the run's README section.")


if __name__ == "__main__":
    main()