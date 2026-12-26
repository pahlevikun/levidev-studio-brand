#!/usr/bin/env python3
"""Stage brand-only paths and commit on chore/brand-sync-2026-12-26 from origin/main."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

STUDIO = Path(__file__).resolve().parent.parent
BRANCH = "chore/brand-sync-2026-12-26"
MSG = "chore(brand): sync logos and readme banner from brand kit"

REPOS = [
    "levistack", "applydiff", "mdz", "sorot", "logo-kit-svg", "polyglot-copywriter",
    "seatpack-chrome-backup", "seatsweep-macos-cleanup", "evidence-first-app-builder",
    "tabshelf", "eave", "bookmark", "feel-close", "gym-super", "camscanner", "nemuri",
    "ramu", "rona", "shotframe", "wellness-log", "lekuk", "tumbuh", "asuh",
    "levidev-gbp", "levidevstudio", "chrome-plugin-backup", "macos-account-cleanup",
]

STAGE_GLOBS = [
    "assets",
    "design/brand/assets",
    "public/brand",
    "public/favicon.ico",
    "public/favicon.svg",
    "public/favicon-16x16.png",
    "public/favicon-32x32.png",
    "public/apple-touch-icon.png",
    "README.md",
]


def run(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        text=True,
        capture_output=True,
        check=check,
    )


def commit_repo(name: str, dry_run: bool) -> str:
    repo = STUDIO / name
    if not (repo / ".git").is_dir():
        return f"{name}: no git"
    run(repo, "fetch", "origin", check=False)
    main = "main"
    for cand in ("main", "master"):
        if run(repo, "rev-parse", "--verify", f"origin/{cand}", check=False).returncode == 0:
            main = cand
            break
    porcelain = run(repo, "status", "--porcelain", check=False).stdout
    staged_candidates = []
    for line in porcelain.splitlines():
        path = line[3:].strip()
        if any(path == g or path.startswith(g + "/") for g in STAGE_GLOBS):
            staged_candidates.append(path)
    if not staged_candidates:
        return f"{name}: no brand paths changed"

    if dry_run:
        return f"{name}: would commit {len(staged_candidates)} paths"

    cur = run(repo, "branch", "--show-current").stdout.strip()
    dirty_other = [
        line[3:]
        for line in porcelain.splitlines()
        if not any(line[3:].strip() == g or line[3:].strip().startswith(g + "/") for g in STAGE_GLOBS)
    ]
    if dirty_other:
        stash = run(repo, "stash", "push", "-u", "-m", "wip before brand sync", check=False)
        if stash.returncode != 0:
            return f"{name}: blocked — mixed dirty files and stash failed"

    run(repo, "checkout", "-B", BRANCH, f"origin/{main}")
    for g in STAGE_GLOBS:
        p = repo / g
        if p.exists():
            run(repo, "add", g, check=False)
    if run(repo, "diff", "--cached", "--quiet", check=False).returncode == 0:
        run(repo, "checkout", cur, check=False)
        run(repo, "stash", "pop", check=False)
        return f"{name}: nothing staged after checkout"

    run(repo, "commit", "-m", MSG)
    body = run(repo, "log", "-1", "--format=%B").stdout
    if any(x in body.lower() for x in ("co-authored", "signed-off-by", "cursor", "generated with")):
        return f"{name}: FAIL attribution in commit"
    run(repo, "push", "-u", "origin", BRANCH, check=False)
    run(repo, "checkout", cur, check=False)
    if stash.returncode == 0:
        run(repo, "stash", "pop", check=False)
    return f"{name}: pushed {BRANCH}"


def main() -> int:
    dry_run = "--dry-run" in sys.argv
    for name in REPOS:
        print(commit_repo(name, dry_run))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())