#!/usr/bin/env python3
"""Find duplicate files by basename within a depth limit."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

SKIP_ALWAYS = {
    ".git",
    ".sync",
    ".cursor",
    "node_modules",
    ".venv",
    "__pycache__",
    "_duplicates",
    "_trash",
}
COPY_SUFFIX = re.compile(
    r"(\s*\(\d+\)|\s*-\s*копия|\s*-\s*copy|\s*copy|\s*копия)$",
    re.I,
)


def stem_key(name: str) -> str:
    p = Path(name)
    stem = COPY_SUFFIX.sub("", p.stem).strip().lower()
    return f"{stem}{p.suffix.lower()}"


def file_md5(path: Path, limit: int = 2_000_000) -> str:
    h = hashlib.md5()
    size = path.stat().st_size
    with path.open("rb") as f:
        h.update(f.read(limit))
        if size > limit:
            f.seek(-min(65536, size), os.SEEK_END)
            h.update(f.read())
            h.update(str(size).encode())
    return h.hexdigest()


def walk_files(root: Path, max_depth: int):
    for dirpath, dirnames, filenames in os.walk(root):
        rel = Path(dirpath).relative_to(root)
        depth = 0 if rel == Path(".") else len(rel.parts)
        dirnames[:] = [d for d in dirnames if d not in SKIP_ALWAYS and not d.startswith(".")]
        if depth > max_depth:
            dirnames[:] = []
            continue
        for name in filenames:
            if name.startswith("."):
                continue
            yield Path(dirpath) / name


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("root")
    p.add_argument("--depth", type=int, default=2)
    p.add_argument("--hash", action="store_true")
    p.add_argument("--json", action="store_true")
    args = p.parse_args()

    root = Path(args.root).expanduser().resolve()
    if not root.is_dir():
        print(f"Not a directory: {root}", file=sys.stderr)
        return 1

    groups: dict[str, list[dict]] = defaultdict(list)
    for path in walk_files(root, args.depth):
        try:
            size = path.stat().st_size
        except OSError:
            continue
        rel = str(path.relative_to(root)).replace("\\", "/")
        groups[stem_key(path.name)].append(
            {"path": rel, "name": path.name, "size": size}
        )

    dupes = []
    for key, items in sorted(groups.items()):
        if len(items) < 2:
            continue
        if args.hash:
            by_size: dict[int, list] = defaultdict(list)
            for item in items:
                by_size[item["size"]].append(item)
            for item in items:
                if len(by_size[item["size"]]) < 2:
                    item["md5"] = None
                    continue
                try:
                    item["md5"] = file_md5(root / item["path"])
                except OSError:
                    item["md5"] = None
        sizes = {i["size"] for i in items}
        hashes = {i.get("md5") for i in items if i.get("md5")}
        dupes.append(
            {
                "key": key,
                "count": len(items),
                "same_size": len(sizes) == 1,
                "same_hash": bool(hashes) and len(hashes) == 1 and all(i.get("md5") for i in items),
                "files": items,
            }
        )

    if args.json:
        json.dump({"root": str(root), "duplicate_names": dupes}, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
        return 0

    print(f"root: {root}")
    print(f"duplicate keys: {len(dupes)}")
    for d in dupes:
        flag = "IDENTICAL" if d["same_hash"] else ("COPY" if d["same_size"] else "NAME-ONLY")
        print(f"\n[{flag}] {d['key']} x{d['count']}")
        for item in d["files"]:
            print(f"  {item['size']:>12}  {item['path']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
