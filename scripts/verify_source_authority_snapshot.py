#!/usr/bin/env python3
"""Verify a three-repository source authority snapshot."""

import argparse
import json
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))

from create_source_authority_snapshot import build_snapshot, require_repo  # noqa: E402


def parse_args():
    parser = argparse.ArgumentParser(description="Verify the OSRacer source authority snapshot.")
    parser.add_argument("snapshot")
    parser.add_argument("--osrcore-root", required=True)
    parser.add_argument("--osracer-base-root", required=True)
    parser.add_argument("--osracer-root", required=True)
    return parser.parse_args()


def main():
    args = parse_args()
    snapshot = json.loads(Path(args.snapshot).read_text(encoding="utf-8"))
    current = build_snapshot(
        require_repo(args.osrcore_root, "osrcore-root"),
        require_repo(args.osracer_base_root, "osracer-base-root"),
        require_repo(args.osracer_root, "osracer-root"),
    )
    if snapshot != current:
        print("[FAIL] source authority snapshot differs from the selected worktrees")
        for section in sorted(set(snapshot) | set(current)):
            if snapshot.get(section) != current.get(section):
                print(f"  changed: {section}")
        return 1
    print("[OK] source authority snapshot matches osrcore/main, osracer_base/main, and osracer/main")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
