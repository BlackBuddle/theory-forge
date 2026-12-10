#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (c) 2026 BlackBuddle
"""Generate or verify the SHA-256 code-fingerprint manifest (MANIFEST.sha256) for BlackBuddle/theory-forge."""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

REPO_NAME = "BlackBuddle/theory-forge"
REPO_ROOT = Path(__file__).resolve().parent
MANIFEST_PATH = REPO_ROOT / "MANIFEST.sha256"
SKIP_PARTS = {".git", ".tmp", "__pycache__", "experiments"}
SKIP_FILES = {"harness-profile.md"}


def iter_repo_files() -> list[Path]:
    files: list[Path] = []
    for p in REPO_ROOT.rglob("*"):
        if not p.is_file():
            continue
        rel_parts = p.relative_to(REPO_ROOT).parts
        if any(part in SKIP_PARTS for part in rel_parts):
            continue
        if p == MANIFEST_PATH or p.name in SKIP_FILES:
            continue
        files.append(p)
    files.sort(key=lambda item: item.relative_to(REPO_ROOT).as_posix())
    return files


def sha256_hex(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_manifest() -> int:
    files = iter_repo_files()
    lines = [
        f"# {REPO_NAME} SHA-256 integrity manifest",
        "# SPDX-License-Identifier: AGPL-3.0-or-later",
        "# Copyright (c) 2026 BlackBuddle",
    ]
    for p in files:
        rel = p.relative_to(REPO_ROOT).as_posix()
        lines.append(f"{sha256_hex(p)}  {rel}")
    MANIFEST_PATH.write_bytes(("\n".join(lines) + "\n").encode("utf-8"))
    print(f"MANIFEST_WRITTEN repo={REPO_NAME} files={len(files)} path={MANIFEST_PATH}")
    return 0


def verify_manifest() -> int:
    if not MANIFEST_PATH.is_file():
        print(f"MANIFEST_FAIL missing {MANIFEST_PATH}")
        return 1

    expected: dict[str, str] = {}
    for lineno, raw in enumerate(MANIFEST_PATH.read_text(encoding="utf-8").splitlines(), start=1):
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        parts = s.split("  ", 1)
        if len(parts) != 2 or len(parts[0]) != 64:
            print(f"MANIFEST_FAIL malformed line {lineno}: {raw}")
            return 1
        digest, rel = parts[0].lower(), parts[1]
        expected[rel] = digest

    actual = {p.relative_to(REPO_ROOT).as_posix(): sha256_hex(p) for p in iter_repo_files()}

    mismatches: list[str] = []
    for rel, exp_hash in expected.items():
        act_hash = actual.get(rel)
        if act_hash is None:
            mismatches.append(f"MISSING: {rel}")
        elif act_hash != exp_hash:
            mismatches.append(f"CHANGED: {rel}")
    for rel in actual:
        if rel not in expected:
            mismatches.append(f"UNTRACKED_BY_MANIFEST: {rel}")

    if mismatches:
        print(f"MANIFEST_FAIL repo={REPO_NAME} issues={len(mismatches)}")
        for m in mismatches[:30]:
            print(" -", m)
        return 1

    print(f"MANIFEST_OK repo={REPO_NAME} files={len(actual)}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Generate or verify MANIFEST.sha256 for {REPO_NAME}.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--write", action="store_true", help="Write MANIFEST.sha256 for all repo files.")
    group.add_argument("--verify", action="store_true", help="Verify MANIFEST.sha256 against disk (default).")
    args = parser.parse_args()
    if args.write:
        return write_manifest()
    return verify_manifest()


if __name__ == "__main__":
    raise SystemExit(main())
