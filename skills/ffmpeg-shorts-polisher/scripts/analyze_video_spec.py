#!/usr/bin/env python3
"""Validate 9:16 vertical video specs and platform UI safe zones (with optional ffprobe)."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from typing import Any

SAFE_BOX_1080X1920 = {
    "x_min": 60,
    "x_max": 890,
    "y_min": 260,
    "y_max": 1460,
}


def probe_video(path: str) -> dict[str, Any]:
    if not path or "://" in path:
        raise ValueError(f"Only local video files are permitted (network URLs rejected): {path}")
    resolved = os.path.abspath(path)
    if not os.path.isfile(resolved):
        raise FileNotFoundError(f"Local video file not found: {path}")

    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        raise RuntimeError("ffprobe not found on PATH. Install ffmpeg or pass --width/--height/--fps flags.")

    # Use explicit -i with file: protocol to prevent CLI flag injection and network SSRF.
    cmd = [
        ffprobe,
        "-v", "error",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        "-i", f"file:{resolved}",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"ffprobe failed: {proc.stderr.strip() or 'unreadable media file'}")

    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"ffprobe returned invalid JSON: {exc}") from exc

    v_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), None)
    if not v_stream:
        raise RuntimeError("No video stream found in file.")

    fps_str = v_stream.get("avg_frame_rate", "0/1")
    num, _, den = fps_str.partition("/")
    fps = round(float(num) / float(den), 2) if den and float(den) != 0 else 0.0
    duration = float(data.get("format", {}).get("duration", v_stream.get("duration", 0.0)) or 0.0)

    return {
        "width": int(v_stream.get("width", 0)),
        "height": int(v_stream.get("height", 0)),
        "fps": fps,
        "duration": round(duration, 2),
        "pix_fmt": v_stream.get("pix_fmt", "unknown"),
        "v_codec": v_stream.get("codec_name", "unknown"),
        "has_audio": a_stream is not None,
        "a_sample_rate": int(a_stream.get("sample_rate", 0)) if a_stream else 0,
    }


def evaluate_spec(
    width: int,
    height: int,
    fps: float,
    duration: float,
    pix_fmt: str = "yuv420p",
    caption_y: int | None = None,
    caption_x: int | None = None,
    has_audio: bool = True,
) -> dict[str, Any]:
    if width <= 0 or height <= 0:
        raise ValueError("Video width and height must be positive integers.")
    if fps <= 0:
        raise ValueError("Frame rate (--fps) must be greater than 0.")
    if duration <= 0:
        raise ValueError("Duration (--duration) must be greater than 0.")

    checks: list[dict[str, Any]] = []

    def add(name: str, passed: bool, detail: str) -> None:
        checks.append({"check": name, "passed": passed, "detail": detail})

    aspect = round(width / height, 4) if height else 0.0
    add(
        "resolution_9_16",
        width == 1080 and height == 1920,
        f"{width}x{height} (aspect {aspect}); target is 1080x1920 (0.5625).",
    )
    add(
        "framerate",
        fps in (24.0, 25.0, 30.0, 60.0) or (29.9 <= fps <= 30.1) or (59.9 <= fps <= 60.1),
        f"{fps} fps; target is constant 30 or 60 fps.",
    )
    add(
        "duration_shorts_window",
        5.0 <= duration <= 59.5,
        f"{duration}s; optimal cross-platform Shorts/Reels/TikTok window is 15-59.5s.",
    )
    add(
        "pixel_format",
        pix_fmt == "yuv420p",
        f"{pix_fmt}; target is yuv420p for iOS/Android/browser compatibility.",
    )
    add(
        "audio_stream",
        has_audio,
        "Audio stream present." if has_audio else "Missing audio stream.",
    )

    if caption_y is not None:
        scaled_y = round((caption_y / height) * 1920) if height else caption_y
        in_y = SAFE_BOX_1080X1920["y_min"] <= scaled_y <= SAFE_BOX_1080X1920["y_max"]
        add(
            "caption_y_safe_zone",
            in_y,
            f"Caption Y={caption_y}px (1920-ref: {scaled_y}px); universal safe Y is {SAFE_BOX_1080X1920['y_min']}-{SAFE_BOX_1080X1920['y_max']}px.",
        )

    if caption_x is not None:
        scaled_x = round((caption_x / width) * 1080) if width else caption_x
        in_x = SAFE_BOX_1080X1920["x_min"] <= scaled_x <= SAFE_BOX_1080X1920["x_max"]
        add(
            "caption_x_safe_zone",
            in_x,
            f"Caption X={caption_x}px (1080-ref: {scaled_x}px); universal safe X is {SAFE_BOX_1080X1920['x_min']}-{SAFE_BOX_1080X1920['x_max']}px.",
        )

    passed_count = sum(1 for c in checks if c["passed"])
    score = round((passed_count / len(checks)) * 100) if checks else 0

    return {
        "score": score,
        "passed": all(c["passed"] for c in checks),
        "safe_box_1080x1920": SAFE_BOX_1080X1920,
        "checks": checks,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate 9:16 vertical video technical specs and UI safe zones."
    )
    parser.add_argument("--video", help="Optional local video file path to inspect via ffprobe.")
    parser.add_argument("--width", type=int, default=1080, help="Video width in pixels (default: 1080).")
    parser.add_argument("--height", type=int, default=1920, help="Video height in pixels (default: 1920).")
    parser.add_argument("--fps", type=float, default=60.0, help="Frame rate (default: 60).")
    parser.add_argument("--duration", type=float, default=45.0, help="Duration in seconds (default: 45).")
    parser.add_argument("--pix-fmt", default="yuv420p", help="Pixel format (default: yuv420p).")
    parser.add_argument("--caption-y", type=int, help="Caption vertical Y position in px to check safe zone.")
    parser.add_argument("--caption-x", type=int, help="Caption horizontal X position in px to check safe zone.")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Output JSON.")
    args = parser.parse_args()

    try:
        if args.video is not None:
            meta = probe_video(args.video)
            result = evaluate_spec(
                width=meta["width"],
                height=meta["height"],
                fps=meta["fps"],
                duration=meta["duration"],
                pix_fmt=meta["pix_fmt"],
                caption_y=args.caption_y,
                caption_x=args.caption_x,
                has_audio=meta["has_audio"],
            )
            result["probed_meta"] = meta
        else:
            result = evaluate_spec(
                width=args.width,
                height=args.height,
                fps=args.fps,
                duration=args.duration,
                pix_fmt=args.pix_fmt,
                caption_y=args.caption_y,
                caption_x=args.caption_x,
            )
    except (FileNotFoundError, RuntimeError, ValueError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.as_json:
        print(json.dumps(result, indent=2))
    else:
        status = "PASS" if result["passed"] else "NEEDS FIX"
        print(f"Video Spec Audit: {result['score']}/100 ({status})")
        for c in result["checks"]:
            mark = "[OK]" if c["passed"] else "[FAIL]"
            print(f"  {mark} {c['check']}: {c['detail']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
