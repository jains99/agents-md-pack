#!/usr/bin/env python3
"""Score an AGENTS.md file on the things an agent can actually act on.

Usage:
    python3 scripts/check_agents.py AGENTS.md
    python3 scripts/check_agents.py examples/*/AGENTS.md
    python3 scripts/check_agents.py --all --min 80

The rubric rewards essentials, not one template: context, real commands,
test instructions, boundaries and a way to verify done. Structure checks are
deliberately loose because good files are written in many shapes.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
NEVER_RE = re.compile(r"(?i)\b(never|do not|don't|must not|must never)\b")

IDENTITY = ("project", "overview", "about", "repo guidance", "repository guidance",
            "instructions", "introduction", "what this is", "context")
TESTING = ("test", "testing")
VERIFY = ("done", "definition of done", "done means", "success criteria", "acceptance",
          "verify", "verification", "validation", "checks", "checklist")

# Rules an agent cannot act on. Matched case-insensitively outside code fences.
VAGUE = (
    "best practices",
    "clean code",
    "follow standards",
    "be careful",
    "common sense",
    "high quality",
    "good quality",
    "write good",
)


def normalize(text: str) -> str:
    return re.sub(r"[`*_]", "", text).strip().lower()


def headings(lines: list[str]) -> list[tuple[int, int, str]]:
    out = []
    for i, line in enumerate(lines):
        m = HEADING_RE.match(line)
        if m:
            out.append((i, len(m.group(1)), normalize(m.group(2))))
    return out


def fenced_command_lines(lines: list[str]) -> int:
    fenced = False
    count = 0
    for line in lines:
        s = line.strip()
        if s.startswith("```"):
            fenced = not fenced
            continue
        if fenced and s and not s.startswith("#"):
            count += 1
    return count


def score_file(path: Path) -> tuple[int, list[tuple[str, str]]]:
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        return 0, [("fail", f"cannot read file: {exc}")]

    heads = headings(lines)
    notes: list[tuple[str, str]] = []
    score = 0

    def add(points: int, ok_msg: str, fail_msg: str, ok: bool) -> None:
        nonlocal score
        if ok:
            score += points
            notes.append(("ok", ok_msg))
        else:
            notes.append(("fail", fail_msg))

    head_text = " | ".join(h for _, _, h in heads)

    has_identity = any(n in head_text for n in IDENTITY)
    add(15, "states what the project is", "no heading saying what this repo is", has_identity)

    cmd_count = fenced_command_lines(lines)
    add(15, "fenced block with real commands", "no fenced block with commands", cmd_count >= 2)
    add(5, f"{cmd_count} command lines listed", "fewer than four commands listed", cmd_count >= 4)

    has_testing = any(n in head_text for n in TESTING) or sum(1 for l in lines if "test" in l.lower()) >= 3
    add(15, "mentions how to test", "no testing instructions", has_testing)

    boundary_lines = sum(1 for l in lines if NEVER_RE.search(l))
    add(15, f"{boundary_lines} explicit boundary rules", "fewer than two explicit never/do-not rules", boundary_lines >= 2)

    has_verify = any(any(v in n for v in VERIFY) for _, _, n in heads)
    add(15, "has a verification or done check", "no done/verify/validation section", has_verify)

    h2 = sum(1 for _, level, _ in heads if level == 2)
    add(10, "structured with headings", "fewer than three level-2 headings", h2 >= 3)

    scope = any(re.match(r"(?i)^scope\s*:", l.strip()) for l in lines) or "scope" in head_text
    add(5, "states its scope", "no scope line or scope heading", scope)

    total = len(lines)
    if 20 <= total <= 180:
        score += 5
        notes.append(("ok", f"length {total} lines"))
    elif total > 220:
        score -= 10
        notes.append(("fail", f"too long: {total} lines (agents will skim or truncate it)"))
    elif total < 20:
        score -= 10
        notes.append(("fail", f"very thin: {total} lines, too little for an agent to act on"))
    else:
        notes.append(("warn", f"length {total} lines"))

    in_fence = False
    vague_hits: list[tuple[int, str]] = []
    for i, line in enumerate(lines, start=1):
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        low = line.lower()
        for phrase in VAGUE:
            if phrase in low:
                vague_hits.append((i, phrase))
                break

    if vague_hits:
        score -= min(20, 5 * len(vague_hits))
        for line_no, phrase in vague_hits[:4]:
            notes.append(("warn", f'vague rule: "{phrase}" (line {line_no})'))
    else:
        notes.append(("ok", "no vague filler rules"))

    return max(0, min(100, score)), notes


def main() -> int:
    parser = argparse.ArgumentParser(description="Score AGENTS.md files.")
    parser.add_argument("paths", nargs="*", help="AGENTS.md files to check")
    parser.add_argument("--all", action="store_true", help="check every examples/*/AGENTS.md")
    parser.add_argument("--min", type=int, default=70, help="minimum passing score (default 70)")
    args = parser.parse_args()

    paths = [Path(p) for p in args.paths]
    if args.all:
        root = Path(__file__).resolve().parent.parent
        paths.extend(sorted(root.glob("examples/*/AGENTS.md")))
    if not paths:
        parser.error("give at least one path, or use --all")

    failed = False
    results = []
    for path in paths:
        score, notes = score_file(path)
        results.append((path, score, notes))
        if score < args.min:
            failed = True

    for path, score, notes in results:
        print(f"score {score:3d}/100  {path}")
        for status, msg in notes:
            print(f"  {status:<5} {msg}")
        print()

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
