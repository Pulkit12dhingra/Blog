from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.validate_blog import ValidationError, validate_catalogue


class BlogCatalogueValidationTests(unittest.TestCase):
    def make_repo(self, entries, filename="Example.html"):
        temp = tempfile.TemporaryDirectory()
        root = Path(temp.name)
        (root / "content").mkdir()
        (root / "data").mkdir()
        html = f'''<!doctype html><html lang="en"><head><link rel="canonical" href="https://pulkit12dhingra.github.io/Blog/content/{filename}"><title>Example</title></head><body><h2>Example article</h2></body></html>'''
        (root / "content" / filename).write_text(html, encoding="utf-8")
        (root / "data" / "blogData.json").write_text(json.dumps(entries), encoding="utf-8")
        return temp, root

    def test_valid_article_catalogue_passes(self):
        temp, root = self.make_repo([{"file": "Example.html", "title": "Example", "summary": "A test article", "date": "2026-12-01", "tags": []}])
        with temp:
            result = validate_catalogue(root)
        self.assertEqual(result["articles"], 1)
        self.assertEqual(result["canonical_urls"], 1)

    def test_missing_historical_date_is_warning_not_failure(self):
        temp, root = self.make_repo([{"file": "Example.html", "title": "Example", "summary": "A test article"}])
        with temp:
            result = validate_catalogue(root)
        self.assertEqual(result["legacy_missing_dates"], 1)

    def test_path_traversal_is_rejected(self):
        temp, root = self.make_repo([{"file": "../secret.html", "title": "Example", "summary": "Bad path"}])
        with temp:
            with self.assertRaises(ValidationError):
                validate_catalogue(root)

    def test_duplicate_entries_are_rejected(self):
        entry = {"file": "Example.html", "title": "Example", "summary": "A test article"}
        temp, root = self.make_repo([entry, entry])
        with temp:
            with self.assertRaises(ValidationError):
                validate_catalogue(root)

    def test_missing_file_is_rejected(self):
        temp, root = self.make_repo([{"file": "Missing.html", "title": "Missing", "summary": "No file"}])
        with temp:
            with self.assertRaises(ValidationError):
                validate_catalogue(root)


if __name__ == "__main__":
    unittest.main()
