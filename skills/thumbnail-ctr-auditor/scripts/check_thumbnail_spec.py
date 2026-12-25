#!/usr/bin/env python3
"""Deterministic thumbnail spec, file-size, text-budget, overlap, and WCAG contrast auditor."""

from __future__ import annotations

import argparse
import json
import os
import re
import struct
import sys
from typing import Any

WORD_RE = re.compile(r"[\w$€£%'-]+", re.UNICODE)


def parse_hex_color(value: str) -> tuple[int, int, int]:
    cleaned = value.strip().lstrip("#")
    if len(cleaned) == 3:
        cleaned = "".join(c * 2 for c in cleaned)
    if len(cleaned) != 6 or not re.fullmatch(r"[0-9a-fA-F]{6}", cleaned):
        raise ValueError(f"Invalid hex color: {value}")
    return int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16)


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    def channel(c: int) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = rgb
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast_ratio(fg_hex: str, bg_hex: str) -> float:
    l1 = relative_luminance(parse_hex_color(fg_hex))
    l2 = relative_luminance(parse_hex_color(bg_hex))
    hi, lo = max(l1, l2), min(l1, l2)
    return round((hi + 0.05) / (lo + 0.05), 2)


def read_image_dimensions(path: str) -> tuple[int, int, int]:
    resolved = os.path.abspath(path)
    if not os.path.isfile(resolved):
        raise FileNotFoundError(f"Image file not found: {path}")

    try:
        size_bytes = os.path.getsize(resolved)
        with open(resolved, "rb") as f:
            head = f.read(32)
            if head.startswith(b"\x89PNG\r\n\x1a\n") and len(head) >= 24:
                w, h = struct.unpack(">II", head[16:24])
                if w <= 0 or h <= 0:
                    raise ValueError(f"Invalid PNG dimensions in {path}")
                return w, h, size_bytes
            if head.startswith(b"\xff\xd8"):
                f.seek(2)
                while True:
                    marker_start = f.read(1)
                    if not marker_start:
                        break
                    if marker_start != b"\xff":
                        continue
                    marker = f.read(1)
                    while marker == b"\xff":
                        marker = f.read(1)
                    if not marker:
                        break
                    if marker in (b"\xc0", b"\xc1", b"\xc2", b"\xc3"):
                        skip = f.read(3)
                        dim_bytes = f.read(4)
                        if len(skip) < 3 or len(dim_bytes) < 4:
                            raise ValueError(f"Truncated or corrupted JPEG header: {path}")
                        h, w = struct.unpack(">HH", dim_bytes)
                        if w <= 0 or h <= 0:
                            raise ValueError(f"Invalid JPEG dimensions in {path}")
                        return w, h, size_bytes
                    length_bytes = f.read(2)
                    if len(length_bytes) < 2:
                        break
                    seg_len = struct.unpack(">H", length_bytes)[0]
                    if seg_len < 2:
                        raise ValueError(f"Corrupted JPEG segment length in {path}")
                    f.seek(seg_len - 2, os.SEEK_CUR)
    except (struct.error, OSError) as exc:
        raise ValueError(f"Corrupted or unreadable PNG/JPEG file ({path}): {exc}") from exc

    raise ValueError(f"Unsupported or unreadable PNG/JPEG file: {path}")


def audit_thumbnail(
    fmt: str,
    width: int,
    height: int,
    text: str = "",
    title: str = "",
    fg: str | None = None,
    bg: str | None = None,
    file_size_bytes: int | None = None,
) -> dict[str, Any]:
    if width <= 0 or height <= 0:
        raise ValueError("Thumbnail width and height must be positive integers.")

    checks: list[dict[str, Any]] = []

    def add(name: str, passed: bool, detail: str) -> None:
        checks.append({"check": name, "passed": passed, "detail": detail})

    if fmt == "longform":
        target_ratio = 16 / 9
        min_w, min_h = 1280, 720
    else:
        target_ratio = 9 / 16
        min_w, min_h = 1080, 1920

    ratio = width / height if height else 0.0
    ratio_ok = abs(ratio - target_ratio) <= 0.02
    add(
        "dimensions_and_aspect",
        width >= min_w and height >= min_h and ratio_ok,
        f"{width}x{height} (ratio {round(ratio, 3)}); minimum for {fmt} is {min_w}x{min_h} (ratio {round(target_ratio, 3)}).",
    )

    if file_size_bytes is not None:
        mb = round(file_size_bytes / (1024 * 1024), 3)
        add("youtube_file_size", file_size_bytes <= 2 * 1024 * 1024, f"{mb} MB; YouTube limit is 2.0 MB.")

    words = [w for w in WORD_RE.findall(text.strip()) if w]
    add(
        "text_word_budget",
        len(words) <= 3,
        f"{len(words)} words ('{text.strip()}'); keep thumbnail text to 0-3 punchy words.",
    )

    if words and title.strip():
        stop = {"the", "a", "an", "of", "to", "in", "on", "is", "it", "for", "and", "or", "this", "that"}
        t_words = {w.lower() for w in words if w.lower() not in stop}
        title_words = {w.lower() for w in WORD_RE.findall(title) if w.lower() not in stop}
        overlap = len(t_words & title_words) / len(t_words) if t_words else 0.0
        add(
            "title_non_redundancy",
            overlap <= 0.34,
            f"{round(overlap * 100)}% keyword overlap with title; keep <=33% so thumbnail adds new curiosity.",
        )

    if fg and bg:
        cr = contrast_ratio(fg, bg)
        add(
            "wcag_mobile_contrast",
            cr >= 7.0,
            f"Contrast ratio {cr}:1 ({fg} on {bg}); target >=7.0:1 (WCAG AAA) for mobile feed readability.",
        )

    score = round((sum(1 for c in checks if c["passed"]) / len(checks)) * 100) if checks else 0
    return {
        "format": fmt,
        "score": score,
        "passed": all(c["passed"] for c in checks),
        "checks": checks,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit YouTube thumbnail / Shorts cover specs and contrast.")
    parser.add_argument("--format", choices=["longform", "shorts_cover"], default="longform")
    parser.add_argument("--image", help="Optional local PNG/JPEG path to auto-read dimensions and file size.")
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--height", type=int, default=720)
    parser.add_argument("--text", default="", help="Overlay text placed on the thumbnail (0-3 words ideal).")
    parser.add_argument("--title", default="", help="Video title to check against redundancy.")
    parser.add_argument("--fg", help="Foreground text hex color (e.g. #FFFFFF).")
    parser.add_argument("--bg", help="Background hex color (e.g. #111111).")
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args()

    try:
        width, height, size_bytes = args.width, args.height, None
        if args.image:
            width, height, size_bytes = read_image_dimensions(args.image)

        result = audit_thumbnail(
            fmt=args.format,
            width=width,
            height=height,
            text=args.text,
            title=args.title,
            fg=args.fg,
            bg=args.bg,
            file_size_bytes=size_bytes,
        )
    except (FileNotFoundError, ValueError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.as_json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        status = "PASS" if result["passed"] else "NEEDS FIX"
        print(f"Thumbnail CTR Audit: {result['score']}/100 ({status})")
        for c in result["checks"]:
            mark = "[OK]" if c["passed"] else "[FAIL]"
            print(f"  {mark} {c['check']}: {c['detail']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
