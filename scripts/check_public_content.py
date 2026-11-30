#!/usr/bin/env python3
"""Scan every changed repository text file for high-confidence sensitive data.

Intended for GitHub Actions pull_request validation. It reports finding
categories and line numbers only; matched values are never printed.
Raster illustrations under img/ are not OCR'd; screenshots, photographs, scans,
or personal documents must never be added as article assets.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.blog_engine.security import SensitiveContentError, require_public_text_is_safe, scan_public_text  # noqa: E402

MAX_TEXT_BYTES = 2 * 1024 * 1024
MAX_IMAGE_BYTES = 12 * 1024 * 1024
RASTER_IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".avif"}
FONT_SUFFIXES = {".woff", ".woff2", ".ttf", ".otf", ".eot"}


def _safe_relative_path(relative: str) -> bool:
    if not isinstance(relative, str) or not relative or "\\" in relative:
        return False
    parts = relative.split("/")
    if any(part in {"", ".", ".."} for part in parts):
        return False
    candidate = PurePosixPath(relative)
    return not candidate.is_absolute() and candidate.as_posix() == relative


def changed_paths(base: str, head: str) -> list[str]:
    if not base or not head or any(ch.isspace() for ch in (base, head)):
        raise ValueError("Base and head must be non-empty Git commit identifiers")
    result = subprocess.run(
        [
            "git", "diff", "--name-only", "-z", "--diff-filter=ACMR",
            f"{base}...{head}",
        ],
        cwd=ROOT,
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    return [part.decode("utf-8", errors="strict") for part in result.stdout.split(b"\\0") if part]


def scan_paths(paths: list[str]) -> int:
    failures = 0
    scanned = 0
    images_skipped = 0
    root = ROOT.resolve()

    for relative in paths:
        if not _safe_relative_path(relative):
            print("Blocked an unsafe or malformed changed-file path.", file=sys.stderr)
            failures += 1
            continue

        # Check the path itself: filenames can also contain private identifiers.
        if scan_public_text(relative):
            print("Blocked a changed-file path containing a sensitive-data pattern; path omitted.", file=sys.stderr)
            failures += 1
            continue

        candidate = root.joinpath(*PurePosixPath(relative).parts)
        if candidate.is_symlink():
            print("Blocked a changed-file symlink.", file=sys.stderr)
            failures += 1
            continue
        try:
            resolved = candidate.resolve(strict=True)
            resolved.relative_to(root)
        except (OSError, ValueError):
            print("Blocked a missing or out-of-repository changed file.", file=sys.stderr)
            failures += 1
            continue
        if not resolved.is_file():
            print("Blocked a changed path that is not a regular file.", file=sys.stderr)
            failures += 1
            continue

        suffix = resolved.suffix.lower()
        if suffix in RASTER_IMAGE_SUFFIXES:
            if not relative.startswith("img/"):
                print("Blocked a raster image outside the approved illustration directory.", file=sys.stderr)
                failures += 1
                continue
            if resolved.stat().st_size > MAX_IMAGE_BYTES:
                print("Blocked an oversized raster illustration.", file=sys.stderr)
                failures += 1
                continue
            # Static code cannot reliably inspect image pixels without OCR.
            # Policy forbids screenshots, scans, photos, or any personal documents.
            images_skipped += 1
            continue

        if suffix in FONT_SUFFIXES:
            # Fonts are binary; no personal text is expected. New font additions
            # still require separate supply-chain and licensing review.
            print("Blocked an unreviewed binary font asset.", file=sys.stderr)
            failures += 1
            continue

        size = resolved.stat().st_size
        if size > MAX_TEXT_BYTES:
            print("Blocked an oversized changed file that cannot be safely scanned.", file=sys.stderr)
            failures += 1
            continue

        try:
            raw = resolved.read_bytes()
            if b"\\x00" in raw:
                print("Blocked an unrecognised binary or non-text changed file.", file=sys.stderr)
                failures += 1
                continue
            text = raw.decode("utf-8")
            require_public_text_is_safe(text, source_label=relative)
            scanned += 1
        except UnicodeDecodeError:
            print("Blocked a changed file that is not valid UTF-8 text.", file=sys.stderr)
            failures += 1
        except SensitiveContentError as exc:
            print(f"{relative}: {exc}", file=sys.stderr)
            failures += 1

    if failures:
        print(f"Sensitive-content scan blocked publication: {failures} finding(s)/path violation(s).", file=sys.stderr)
        return 1
    print(
        f"Sensitive-content scan passed: {scanned} changed text file(s) scanned; "
        f"{images_skipped} raster illustration(s) skipped under the no-screenshot/no-personal-image policy."
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", help="Base commit SHA (pull request base)")
    parser.add_argument("--head", help="Head commit SHA (pull request head)")
    parser.add_argument("--files-from", type=Path, help="Newline-separated changed paths")
    args = parser.parse_args()
    try:
        if args.files_from:
            paths = args.files_from.read_text(encoding="utf-8").splitlines()
        elif args.base and args.head:
            paths = changed_paths(args.base, args.head)
        else:
            parser.error("provide --base and --head, or --files-from")
        return scan_paths(paths)
    except (OSError, subprocess.CalledProcessError, UnicodeDecodeError, ValueError) as exc:
        print(f"Sensitive-content scan could not complete safely: {type(exc).__name__}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
