#!/usr/bin/env python3
"""Map a folder at depth 0..N: counts, loose files, junk names, similar folders."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

SKIP_ALWAYS = {".git", ".sync", ".cursor", "node_modules", ".venv", "__pycache__", "_duplicates", "_trash"}
JUNK_NAMES = {
    "новая папка",
    "new folder",
    "papka",
    "folder",
    "untitled",
    "безымянный",
    "безымянная",
    "copy",
    "копия",
}
LOOSE_SKIP = {
    "readme.md",
    "agents.md",
    "license",
    "license.md",
    ".gitignore",
    ".cursorignore",
    ".cursorindexingignore",
}


def norm_name(name: str) -> str:
    s = name.lower().strip()
    s = re.sub(r"[\s_\-]+", "", s)
    s = re.sub(r"\((\d+|копия|copy)\)", "", s, flags=re.I)
    s = re.sub(r"(copy|копия|final|new|\d+)$", "", s)
    return s


def is_junk(name: str) -> bool:
    n = name.lower().strip()
    if n in JUNK_NAMES:
        return True
    if re.fullmatch(r"новая папка( \(\d+\))?", n):
        return True
    if re.fullmatch(r"new folder( \(\d+\))?", n):
        return True
    return False


def should_skip_dir(name: str) -> bool:
    return name in SKIP_ALWAYS or name.startswith(".")


def walk_limited(root: Path, max_depth: int):
    for dirpath, dirnames, filenames in os.walk(root):
        rel = Path(dirpath).relative_to(root)
        depth = 0 if rel == Path(".") else len(rel.parts)
        dirnames[:] = [d for d in dirnames if not should_skip_dir(d)]
        if depth >= max_depth:
            dirnames[:] = []
        yield depth, Path(dirpath), dirnames, filenames


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("root")
    p.add_argument("--depth", type=int, default=2)
    p.add_argument("--json", action="store_true")
    args = p.parse_args()

    root = Path(args.root).expanduser().resolve()
    if not root.is_dir():
        print(f"Not a directory: {root}", file=sys.stderr)
        return 1

    levels: dict[int, list] = defaultdict(list)
    junk: list[str] = []
    folders_by_norm: dict[str, list[str]] = defaultdict(list)
    ext_counts: dict[str, int] = defaultdict(int)
    loose_at: dict[int, list[str]] = defaultdict(list)
    markers: list[str] = []

    for depth, path, dirnames, filenames in walk_limited(root, args.depth):
        rel = "." if path == root else str(path.relative_to(root)).replace("\\", "/")
        if path == root:
            for marker in (".git", "package.json", "pyproject.toml", "AUTOZA", "_AYI", "KMR"):
                if (path / marker).exists():
                    markers.append(marker)

        levels[depth].append(
            {
                "path": rel,
                "dirs": dirnames,
                "files": len(filenames),
            }
        )
        if is_junk(path.name) and path != root:
            junk.append(rel)
        if path != root:
            folders_by_norm[norm_name(path.name)].append(rel)

        for name in filenames:
            ext = Path(name).suffix.lower() or "(noext)"
            ext_counts[ext] += 1
            if name.lower() not in LOOSE_SKIP and not name.startswith("."):
                loose_at[depth].append(f"{rel}/{name}" if rel != "." else name)

    similar = [
        {"norm": k, "paths": v}
        for k, v in sorted(folders_by_norm.items())
        if k and len(v) > 1
    ]

    report = {
        "root": str(root),
        "depth": args.depth,
        "markers": markers,
        "junk_folders": junk,
        "similar_folders": similar,
        "extensions": dict(sorted(ext_counts.items(), key=lambda x: -x[1])),
        "loose_files_sample": {str(k): v[:40] for k, v in loose_at.items()},
        "loose_file_counts": {str(k): len(v) for k, v in loose_at.items()},
        "tree": {str(k): v for k, v in levels.items()},
    }

    if args.json:
        json.dump(report, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
        return 0

    print(f"root: {root}")
    print(f"markers: {markers}")
    print(f"junk folders: {len(junk)}")
    for j in junk:
        print(f"  {j}")
    print(f"similar folder groups: {len(similar)}")
    for g in similar:
        print(f"  {g['norm']}: {g['paths']}")
    print("loose files:", dict(report["loose_file_counts"]))
    print("top extensions:", list(report["extensions"].items())[:15])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
