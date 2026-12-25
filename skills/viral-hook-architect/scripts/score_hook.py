#!/usr/bin/env python3
"""Deterministic 0-100 scorer for short-form video hooks (0.0-2.5s), Unicode-aware."""

from __future__ import annotations

import argparse
import json
import re
import sys
from typing import Any

WORD_RE = re.compile(r"[\w'$€£%.-]+", re.UNICODE)

FILLER_PHRASES = [
    "hey guys",
    "what's up",
    "welcome back",
    "in today's video",
    "in this video",
    "today we're going to",
    "today we are going to",
    "have you ever wondered",
    "did you know that",
    "let's dive in",
    "let's talk about",
    "so basically",
    "before we start",
]

VAGUE_WORDS = {
    "crazy",
    "insane",
    "unbelievable",
    "amazing",
    "awesome",
    "interesting",
    "cool",
    "stuff",
    "things",
    "literally",
    "actually",
}

POWER_PATTERNS = [
    (r"\b\d+(?:[.,]\d+)?\s*(?:%|percent|million|billion|thousand|k|m|b|x|seconds?|minutes?|hours?|days?|years?)\b", "concrete_metric"),
    (r"[$€£]\s*\d+", "money_figure"),
    (r"\b(?:never|stop|don't|wrong|lie|secret|illegal|banned|hidden|died|lost|stole|collapsed|vanished|destroyed)\b", "tension_trigger"),
    (r"\b(?:look at|watch|this|here's why|nobody|everyone thinks|turns out|until)\b", "curiosity_frame"),
    (r"\b(?:19\d\d|20\d\d)\b", "specific_year"),
]


def score_hook(text: str, wpm: float = 160.0) -> dict[str, Any]:
    if wpm <= 0:
        raise ValueError("--wpm must be greater than 0.")

    cleaned = re.sub(r"\s+", " ", text.strip())
    if not cleaned:
        return {
            "hook": "",
            "score": 0,
            "grade": "F",
            "word_count": 0,
            "est_seconds": 0.0,
            "matched_patterns": [],
            "breakdown": {},
            "issues": ["Hook text is empty."],
            "passed": False,
        }

    words = WORD_RE.findall(cleaned)
    word_count = len(words)
    est_seconds = round((word_count / wpm) * 60.0, 2)
    lower = cleaned.lower()

    issues: list[str] = []

    # 1. Brevity & read-time score (30 pts)
    if 7 <= word_count <= 14 and est_seconds <= 5.5:
        brevity_pts = 30 if est_seconds <= 4.5 else 26
    elif 5 <= word_count <= 16:
        brevity_pts = 22
        issues.append(f"Word count ({word_count}) is slightly outside the 7-14 word sweet spot.")
    elif word_count < 5:
        brevity_pts = 14
        issues.append(f"Too short ({word_count} words); lacks enough context to plant a curiosity gap.")
    else:
        over = word_count - 14
        brevity_pts = max(4, 22 - over * 3)
        issues.append(f"Too long ({word_count} words, ~{est_seconds}s); trim to <=14 words so tension lands before 2.5s.")

    # 2. Specificity & power patterns (30 pts)
    matched_patterns: list[str] = []
    for pattern, label in POWER_PATTERNS:
        if re.search(pattern, cleaned, flags=re.IGNORECASE | re.UNICODE):
            matched_patterns.append(label)

    if len(matched_patterns) >= 3:
        power_pts = 30
    elif len(matched_patterns) == 2:
        power_pts = 25
    elif len(matched_patterns) == 1:
        power_pts = 16
        issues.append("Only 1 specificity/tension signal found; add a hard number, dollar figure, or contrarian verb.")
    else:
        power_pts = 5
        issues.append("No concrete number, money figure, year, or tension trigger detected.")

    # 3. Filler-free opening (20 pts)
    found_fillers = [p for p in FILLER_PHRASES if p in lower]
    if not found_fillers:
        filler_pts = 20
    else:
        filler_pts = max(0, 20 - len(found_fillers) * 12)
        issues.append(f"Contains dead-air filler phrase(s): {', '.join(found_fillers)}.")

    # 4. Crispness / anti-vague discipline (10 pts)
    found_vague = sorted({w.strip(".,!?؟") for w in lower.split() if w.strip(".,!?؟") in VAGUE_WORDS})
    if not found_vague:
        crisp_pts = 10
    else:
        crisp_pts = max(0, 10 - len(found_vague) * 5)
        issues.append(f"Uses vague filler adjective(s): {', '.join(found_vague)}. Replace with concrete proof.")

    # 5. Open-loop cadence (10 pts)
    has_open_loop = bool(re.search(r"[?؟—:]|\b(?:until|why|how|what|secret|hidden)\b", lower, flags=re.UNICODE))
    loop_pts = 10 if has_open_loop else 6
    if not has_open_loop:
        issues.append("Consider planting a sharper open loop (question, em-dash pivot, or 'until/why' turn).")

    total = brevity_pts + power_pts + filler_pts + crisp_pts + loop_pts
    grade = "A+" if total >= 92 else "A" if total >= 85 else "B" if total >= 75 else "C" if total >= 60 else "D"

    return {
        "hook": cleaned,
        "score": total,
        "grade": grade,
        "word_count": word_count,
        "est_seconds": est_seconds,
        "matched_patterns": matched_patterns,
        "breakdown": {
            "brevity_and_timing": f"{brevity_pts}/30",
            "specificity_and_tension": f"{power_pts}/30",
            "filler_free_open": f"{filler_pts}/20",
            "anti_vague_crispness": f"{crisp_pts}/10",
            "curiosity_loop": f"{loop_pts}/10",
        },
        "issues": issues,
        "passed": total >= 85,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Score a short-form video hook (0-100) for retention, brevity, and curiosity gap."
    )
    parser.add_argument("hooks", nargs="+", help="One or more hook strings to evaluate.")
    parser.add_argument("--wpm", type=float, default=160.0, help="Narrator speed in words per minute (default: 160).")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Output machine-readable JSON.")
    args = parser.parse_args()

    if args.wpm <= 0:
        parser.error("--wpm must be greater than 0.")

    try:
        results = [score_hook(h, wpm=args.wpm) for h in args.hooks]
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.as_json:
        print(json.dumps(results if len(results) > 1 else results[0], indent=2, ensure_ascii=False))
        return 0

    for idx, r in enumerate(results, 1):
        status = "PASS" if r["passed"] else "REWRITE"
        print(f"[{idx}] {r['score']}/100 ({r['grade']} - {status}) | {r['word_count']}w (~{r['est_seconds']}s)")
        print(f"    Hook: {r['hook']}")
        print(f"    Patterns: {', '.join(r['matched_patterns']) or 'none'}")
        if r["issues"]:
            for issue in r["issues"]:
                print(f"    - {issue}")
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
