from __future__ import annotations

import unittest

from scripts.blog_engine.security import (
    SensitiveContentError,
    public_blog_path_is_allowed,
    repository_is_eligible,
    require_public_text_is_safe,
    scan_public_text,
)


class RepositoryPolicyTests(unittest.TestCase):
    def test_missing_repository_is_denied(self):
        self.assertFalse(repository_is_eligible("someone/project", []))

    def test_pending_and_excluded_repositories_are_denied(self):
        rows = [
            {"repo_full_name": "someone/pending", "classification": "pending_review", "article_generation": False, "code_inspection": False, "approved_scopes": []},
            {"repo_full_name": "someone/excluded", "classification": "excluded", "article_generation": False, "code_inspection": False, "approved_scopes": []},
        ]
        self.assertFalse(repository_is_eligible("someone/pending", rows))
        self.assertFalse(repository_is_eligible("someone/excluded", rows))

    def test_approved_repository_requires_both_permissions_and_scope(self):
        rows = [{
            "repo_full_name": "someone/approved",
            "classification": "approved",
            "article_generation": True,
            "code_inspection": True,
            "approved_scopes": ["src/query"],
        }]
        self.assertTrue(repository_is_eligible("SOMEONE/APPROVED", rows, scope="src/query"))
        self.assertFalse(repository_is_eligible("someone/approved", rows, scope="tests"))


class PublicationPathTests(unittest.TestCase):
    def test_only_explicit_public_content_paths_are_allowed(self):
        self.assertTrue(public_blog_path_is_allowed("content/New_Article.html"))
        self.assertTrue(public_blog_path_is_allowed("data/blogData.json"))
        self.assertTrue(public_blog_path_is_allowed("series/agent-engineering/index.html"))
        self.assertTrue(public_blog_path_is_allowed("img/architecture.svg"))

    def test_private_or_unrelated_paths_are_denied(self):
        for path in (
            "../secrets.txt", "/etc/passwd", "content//nested.html", "content/./nested.html", "newsletter/issues/2026-12-01.html",
            ".github/workflows/deploy.yml", "supabase/migrations/private.sql",
            "scripts/generator.py", "data/style.css", "content/nested/post.html",
        ):
            with self.subTest(path=path):
                self.assertFalse(public_blog_path_is_allowed(path))


class SensitiveContentTests(unittest.TestCase):
    def test_placeholder_email_is_allowed(self):
        require_public_text_is_safe("Contact user@example.com for a demo.")

    def test_personal_email_is_detected_without_returning_value(self):
        findings = scan_public_text("Contact " + "private.person" + "@personal-domain.test for details.")
        self.assertEqual(findings, [{"code": "email_address", "line": 1}])

    def test_token_is_detected(self):
        findings = scan_public_text("token = " + "ghp_" + "ABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890")
        self.assertIn("github_token", {str(item["code"]) for item in findings})

    def test_labelled_financial_identifier_is_detected(self):
        findings = scan_public_text("Bank account number: " + "123456789012")
        self.assertIn("labelled_personal_or_financial_identifier", {str(item["code"]) for item in findings})

    def test_publication_fails_closed_and_does_not_echo_value(self):
        secret = "ghp_" + "ABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890"
        with self.assertRaises(SensitiveContentError) as caught:
            require_public_text_is_safe(f"Do not publish {secret}")
        self.assertNotIn(secret, str(caught.exception))


if __name__ == "__main__":
    unittest.main()
