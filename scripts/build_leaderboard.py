#!/usr/bin/env python3
"""Build the AGENTS.md leaderboard: score the root AGENTS.md of the most-starred repos.

Usage:
    python3 scripts/build_leaderboard.py                # top 1000 repos by stars, keep up to 200 with AGENTS.md
    python3 scripts/build_leaderboard.py --scan 300 --keep 50

Writes:
    docs/leaderboard.json                 every scored repo, pinned to the commit that was scored
    docs/badge/<owner>/<repo>.json        a shields.io endpoint badge per scored repo

Standard library only. Set GITHUB_TOKEN for the 5,000 requests an hour limit.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import statistics
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import check_agents  # noqa: E402

API = "https://api.github.com"
RAW = "https://raw.githubusercontent.com"
SELF = "jains99/agents-md-pack"


def request(url: str, *, api: bool = True, tries: int = 4) -> tuple[int, bytes]:
    headers = {"User-Agent": "agents-md-pack-leaderboard"}
    token = os.environ.get("GITHUB_TOKEN")
    if api:
        headers["Accept"] = "application/vnd.github+json"
        if token:
            headers["Authorization"] = f"Bearer {token}"
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            rate_limited = e.code == 429 or (e.code == 403 and e.headers.get("X-RateLimit-Remaining") == "0")
            if (rate_limited or e.code in (502, 503)) and attempt < tries - 1:
                time.sleep(10 * (attempt + 1))
                continue
            return e.code, b""
        except (urllib.error.URLError, TimeoutError):
            if attempt < tries - 1:
                time.sleep(3 * (attempt + 1))
                continue
            return 0, b""
    return 0, b""


def top_repos(count: int) -> list[dict]:
    """Most-starred public, non-archived, non-fork repos, highest first."""
    repos: list[dict] = []
    q = urllib.parse.quote("stars:>1000 archived:false")
    for page in range(1, count // 100 + 2):
        if len(repos) >= count:
            break
        status, body = request(f"{API}/search/repositories?q={q}&sort=stars&order=desc&per_page=100&page={page}")
        if status != 200:
            print(f"search page {page} returned {status}, stopping", file=sys.stderr)
            break
        items = json.loads(body)["items"]
        if not items:
            break
        repos += [{"repo": i["full_name"], "stars": i["stargazers_count"], "branch": i["default_branch"],
                   "description": (i.get("description") or "")[:140]} for i in items]
        time.sleep(2.5)  # search API allows 30 requests a minute
    return repos[:count]


def fetch_agents(repo: dict) -> dict | None:
    """Return the repo with its pinned commit and AGENTS.md text, or None if it has no root AGENTS.md."""
    status, _ = request(f"{RAW}/{repo['repo']}/{repo['branch']}/AGENTS.md", api=False)
    if status != 200:
        return None
    # Pin to the commit so every score is reproducible. If the commit cannot be looked up,
    # score the branch head and record no commit; the page then links to the branch instead.
    status, body = request(f"{API}/repos/{repo['repo']}/git/ref/heads/{urllib.parse.quote(repo['branch'])}", tries=1)
    sha = json.loads(body)["object"]["sha"] if status == 200 else None
    ref = sha or repo["branch"]
    status, body = request(f"{RAW}/{repo['repo']}/{ref}/AGENTS.md", api=False)
    if status != 200:
        return None
    text = body.decode("utf-8", errors="replace")
    link = None
    # Git serves a symlink as its target path. Agents follow the link, so score the target.
    stripped = text.strip()
    if stripped and len(stripped) < 200 and not any(c.isspace() for c in stripped) and not stripped.startswith("#"):
        target = os.path.normpath(stripped).lstrip("/")
        if not target.startswith(".."):
            s2, b2 = request(f"{RAW}/{repo['repo']}/{ref}/{urllib.parse.quote(target)}", api=False)
            if s2 == 200:
                link, text = target, b2.decode("utf-8", errors="replace")
    return {**repo, "sha": sha, "text": text, "symlink_to": link, "stale": repo_match(repo["repo"], sha, text)}


def repo_match(name: str, sha: str | None, text: str) -> list[str] | None:
    """Stale commands and paths, or None when the file list cannot be fetched or is truncated."""
    if not sha:
        return None
    status, body = request(f"{API}/repos/{name}/git/trees/{sha}?recursive=1", tries=2)
    if status != 200:
        return None
    tree = json.loads(body)
    if tree.get("truncated"):
        return None
    paths = {t["path"] for t in tree["tree"]}
    contents = {}
    for f in ("package.json", "Makefile", "makefile", "GNUmakefile", "justfile", "Justfile", ".gitignore"):
        if f in paths:
            s2, b2 = request(f"{RAW}/{name}/{sha}/{f}", api=False)
            if s2 == 200:
                contents[f] = b2.decode("utf-8", errors="replace")
    return [msg for _, msg, _ in check_agents.check_repo(text, paths, contents)]


def score_text(text: str) -> tuple[int, list]:
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as f:
        f.write(text)
        path = Path(f.name)
    try:
        return check_agents.score_file(path)
    finally:
        path.unlink()


def badge(score: int) -> dict:
    color = "brightgreen" if score >= 90 else "green" if score >= 80 else "yellow" if score >= 70 else "orange" if score >= 50 else "red"
    return {"schemaVersion": 1, "label": "AGENTS.md", "message": f"{score}/100", "color": color}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--scan", type=int, default=1000, help="how many top-starred repos to check (max 1000)")
    ap.add_argument("--keep", type=int, default=200, help="most repos to list")
    ap.add_argument("--workers", type=int, default=8, help="parallel fetches")
    ap.add_argument("--out", default=str(ROOT / "docs"), help="output folder")
    args = ap.parse_args()

    repos = top_repos(min(args.scan, 1000))
    print(f"checking {len(repos)} repos for a root AGENTS.md", file=sys.stderr)
    if not repos:
        print("no repositories returned; leaving the previous leaderboard in place", file=sys.stderr)
        return 1
    found = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for i, r in enumerate(pool.map(fetch_agents, repos), 1):
            if r:
                found.append(r)
            if i % 100 == 0:
                print(f"  {i} checked, {len(found)} with AGENTS.md", file=sys.stderr, flush=True)
    total_found = len(found)
    found = found[: args.keep]
    own = fetch_agents({"repo": SELF, "stars": 0, "branch": "main", "description": ""})

    rows = []
    for r in found:
        score, notes = score_text(r["text"])
        rows.append({
            "repo": r["repo"], "stars": r["stars"], "description": r["description"], "sha": r["sha"],
            "branch": r["branch"], "score": score, "lines": len(r["text"].splitlines()), "symlink_to": r["symlink_to"],
            "missing": [msg for status, msg, _ in notes if status != "ok"],
            "stale": r["stale"],  # recorded for review; not shown on the page yet
        })
    rows.sort(key=lambda x: (-x["score"], -x["stars"]))

    out = Path(args.out)
    badges = out / "badge"
    shutil.rmtree(badges, ignore_errors=True)
    for r in rows + ([{"repo": SELF, "score": score_text(own["text"])[0]}] if own else []):
        p = badges / f"{r['repo']}.json"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(badge(r["score"])) + "\n", encoding="utf-8")

    scores = [r["score"] for r in rows]
    pinned = sum(1 for r in rows if r["sha"])
    data = {
        "pinned": pinned,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
        "scanned": len(repos),
        "found": total_found,
        "listed": len(rows),
        "median": statistics.median(scores) if scores else None,
        "passing": sum(1 for s in scores if s >= 70),
        "method": "Top public non-archived repositories by stars from the GitHub search API. "
                  "Root AGENTS.md on the default branch, fetched at the pinned commit. Symlinks are followed. "
                  "Scored with scripts/check_agents.py.",
        "repos": rows,
    }
    (out / "leaderboard.json").write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    print(f"listed {len(rows)} of {len(repos)} scanned; median {data['median']}; {data['passing']} pass 70", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
