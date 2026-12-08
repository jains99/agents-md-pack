#!/usr/bin/env python3
"""Score an AGENTS.md file for coding agents.

Usage:
    python3 scripts/check_agents.py AGENTS.md
    python3 scripts/check_agents.py examples/*/AGENTS.md
    python3 scripts/check_agents.py --all --min 80
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")

SECTION_NAMES = {
    "project": ("project", "overview", "what this is", "about"),
    "commands": ("commands", "scripts", "common commands", "setup"),
    "testing": ("test", "testing"),
    "boundaries": ("never", "don't", "do not", "boundaries", "forbidden", "avoid"),
    "done": ("done", "definition of done", "done means", "success criteria", "acceptance"),
    "conventions": ("patterns", "architecture", "conventions", "layout", "structure"),
}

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


def section_content(lines: list[str], heads, key: str) -> tuple[str, list[str], int] | None:
    names = SECTION_NAMES[key]
    for pos, (idx, level, text) in enumerate(heads):
        if any(text.startswith(n) or n in text for n in names):
            end = len(lines)
            for idx2, level2, _ in heads[pos + 1:]:
                if level2 <= level:
                    end = idx2
                    break
            return text, lines[idx + 1:end], idx + 1
    return None


def count_commands(block: list[str]) -> int:
    fenced = False
    count = 0
    for line in block:
        s = line.strip()
        if s.startswith("```"):
            fenced = not fenced
            continue
        if fenced and s and not s.startswith("#"):
            count += 1
    return count


def count_bullets(block: list[str]) -> int:
    return sum(1 for line in block if line.strip().startswith(("- ", "* ", "1. ")))


def score_file(path: Path, threshold: int) -> tuple[int, list[tuple[str, str]]]:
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

    add(10, "project section", "missing project/overview section", section_content(lines, heads, "project") is not None)
    add(10, "setup or commands section", "missing setup/commands section", section_content(lines, heads, "commands") is not None)

    cmds = section_content(lines, heads, "commands")
    cmd_count = count_commands(cmds[1]) if cmds else 0
    add(15, "commands block with real command lines", "commands section has no fenced block with at least two command lines", cmd_count >= 2)
    add(5, "three or more commands listed", "commands block has fewer than three commands", cmd_count >= 3)

    add(10, "testing section", "missing testing section", section_content(lines, heads, "testing") is not None)
    add(10, "boundaries section", "missing never/don't/boundaries section", section_content(lines, heads, "boundaries") is not None)
    add(10, "definition of done", "missing definition of done section", section_content(lines, heads, "done") is not None)

    bound = section_content(lines, heads, "boundaries")
    bound_bullets = count_bullets(bound[1]) if bound else 0
    add(5, "explicit boundary rules", "boundaries section needs at least two bullet rules", bound_bullets >= 2)

    done = section_content(lines, heads, "done")
    done_bullets = count_bullets(done[1]) if done else 0
    add(5, "checkable done criteria", "definition of done needs at least two bullet criteria", done_bullets >= 2)

    conventions = section_content(lines, heads, "conventions")
    add(5, "patterns/layout conventions", "no patterns, architecture or layout section", conventions is not None)

    scope = any(re.match(r"(?i)^scope\s*:", line.strip()) for line in lines)
    add(5, "scope line", "no 'Scope:' line stating what the file covers", scope)

    # Vague phrases outside code fences.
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
        penalty = min(20, 5 * len(vague_hits))
        score -= penalty
        for line_no, phrase in vague_hits[:4]:
            notes.append(("warn", f'vague rule: "{phrase}" (line {line_no})'))
    else:
        notes.append(("ok", "no vague filler rules"))

    total = len(lines)
    if total > 220:
        score -= 15
        notes.append(("fail", f"too long: {total} lines (over 220), agents will skim it"))
    elif total > 140:
        score -= 5
        notes.append(("warn", f"longish: {total} lines (over 140)"))
    else:
        notes.append(("ok", f"length {total} lines"))

    score = max(0, min(100, score))
    return score, notes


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
        score, notes = score_file(path, args.min)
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
