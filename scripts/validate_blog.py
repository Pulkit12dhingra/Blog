#!/usr/bin/env python3
"""Validate the existing static-blog catalogue without network access."""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
FILENAME_RE = re.compile(r"^[A-Za-z0-9_.-]+\.html$")
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class ArticleMetadataParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.h2_count = 0
        self.canonical_urls: list[str] = []
        self.page_titles: list[str] = []
        self._in_title = False
        self._title_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        if tag.lower() == "h2":
            self.h2_count += 1
        if tag.lower() == "link" and "canonical" in (attributes.get("rel") or "").lower().split():
            href = attributes.get("href")
            if href:
                self.canonical_urls.append(href)
        if tag.lower() == "title":
            self._in_title = True
            self._title_parts = []

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "title" and self._in_title:
            self.page_titles.append("".join(self._title_parts).strip())
            self._in_title = False

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self._title_parts.append(data)


class ValidationError(ValueError):
    pass


def validate_catalogue(root: Path = ROOT) -> dict[str, int]:
    content_dir = root / "content"
    metadata_path = root / "data" / "blogData.json"
    try:
        catalogue = json.loads(metadata_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValidationError(f"Cannot read valid data/blogData.json: {exc}") from exc
    if not isinstance(catalogue, list):
        raise ValidationError("data/blogData.json must contain a JSON array")

    seen_files: set[str] = set()
    seen_canonicals: set[str] = set()
    missing_dates = 0
    for index, entry in enumerate(catalogue):
        if not isinstance(entry, dict):
            raise ValidationError(f"Catalogue entry {index} must be an object")
        filename = entry.get("file")
        title = entry.get("title")
        summary = entry.get("summary")
        if not isinstance(filename, str) or not FILENAME_RE.fullmatch(filename):
            raise ValidationError(f"Catalogue entry {index} has an unsafe or invalid article filename")
        if filename in seen_files:
            raise ValidationError(f"Duplicate article filename: {filename}")
        seen_files.add(filename)
        if not isinstance(title, str) or not title.strip():
            raise ValidationError(f"Catalogue entry {index} has no valid title")
        if not isinstance(summary, str) or not summary.strip():
            raise ValidationError(f"Catalogue entry {index} has no valid summary")
        tags = entry.get("tags", [])
        if not isinstance(tags, list) or any(not isinstance(tag, str) for tag in tags):
            raise ValidationError(f"Article {filename} has invalid tags")
        article_date = entry.get("date")
        if article_date is None or article_date == "":
            missing_dates += 1
        elif not isinstance(article_date, str):
            raise ValidationError(f"Article {filename} date must be a string when present")
        elif ISO_DATE_RE.fullmatch(article_date):
            try:
                date.fromisoformat(article_date)
            except ValueError as exc:
                raise ValidationError(f"Article {filename} has an impossible ISO date") from exc

        article_path = content_dir / filename
        if not article_path.is_file():
            raise ValidationError(f"Article file does not exist: content/{filename}")
        try:
            html = article_path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            raise ValidationError(f"Cannot read article content/{filename}: {exc}") from exc
        parser = ArticleMetadataParser()
        try:
            parser.feed(html)
            parser.close()
        except Exception as exc:
            raise ValidationError(f"Cannot parse article content/{filename}: {exc}") from exc
        if parser.h2_count == 0:
            raise ValidationError(f"Article content/{filename} is missing its visible h2 title")
        if len(parser.canonical_urls) > 1:
            raise ValidationError(f"Article content/{filename} has multiple canonical URLs")
        if parser.canonical_urls:
            canonical = urlparse(parser.canonical_urls[0])
            expected_suffix = f"/content/{filename}"
            if canonical.scheme != "https" or canonical.netloc != "pulkit12dhingra.github.io" or not canonical.path.endswith(expected_suffix):
                raise ValidationError(f"Article content/{filename} has a mismatched canonical URL")
            if parser.canonical_urls[0] in seen_canonicals:
                raise ValidationError(f"Duplicate canonical URL: {parser.canonical_urls[0]}")
            seen_canonicals.add(parser.canonical_urls[0])

    return {"articles": len(catalogue), "canonical_urls": len(seen_canonicals), "legacy_missing_dates": missing_dates}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="Blog repository root (defaults to this checkout)")
    args = parser.parse_args()
    try:
        result = validate_catalogue(args.root.resolve())
    except ValidationError as exc:
        print(f"Blog validation failed: {exc}", file=sys.stderr)
        return 1
    print(
        "Blog catalogue valid: "
        f"{result['articles']} article entries; {result['canonical_urls']} canonical URLs; "
        f"{result['legacy_missing_dates']} historical entries without dates retained."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
