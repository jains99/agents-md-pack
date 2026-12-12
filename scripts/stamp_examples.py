#!/usr/bin/env python3
"""Write the version stamp into the first line of every examples/*/AGENTS.md.

Usage:
    python3 scripts/stamp_examples.py           # rewrite the stamps
    python3 scripts/stamp_examples.py --check   # exit 1 if any stamp is missing or out of date

The stamp is one HTML comment: the template version, the scorer link and a note that it
contains no tracking. scripts/check_agents.py reads it and tells people with an older copy
that a newer version exists. Bump PACK_VERSION in check_agents.py, then run this script.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from check_agents import STAMP, STAMP_RE  # noqa: E402


def main() -> int:
    check = "--check" in sys.argv[1:]
    stale = []
    for path in sorted(ROOT.glob("examples/*/AGENTS.md")):
        lines = path.read_text(encoding="utf-8").splitlines()
        if lines and STAMP_RE.match(lines[0]):
            lines = lines[1:]
        new = "\n".join([STAMP, *lines]) + "\n"
        if new != path.read_text(encoding="utf-8"):
            stale.append(path.relative_to(ROOT))
            if not check:
                path.write_text(new, encoding="utf-8")
    for p in stale:
        print(f"{'out of date' if check else 'stamped'}: {p}")
    return 1 if check and stale else 0


if __name__ == "__main__":
    sys.exit(main())
