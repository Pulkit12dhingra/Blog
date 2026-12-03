"""Offline tests for the BSBA local Gmail delivery safeguards."""
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "newsletter"))
import send_daily_newsletter as sender

DATE = "2026-12-02"
URL = sender.BASE_URL + DATE + ".html"
SUMMARIES = {heading: f"Summary for {heading}." for heading in sender.SECTIONS}


class SenderTests(unittest.TestCase):
    def test_canonical_issue_and_exact_five_sections_validate(self):
        sender.validate_issue(DATE, URL, SUMMARIES)

    def test_rejects_noncanonical_host_and_issue_date_mismatch(self):
        with self.assertRaises(sender.DeliveryError):
            sender.validate_issue(DATE, URL.replace("pulkit12dhingra", "attacker"), SUMMARIES)
        with self.assertRaises(sender.DeliveryError):
            sender.validate_issue(DATE, sender.BASE_URL + "2026-12-01.html", SUMMARIES)

    def test_rejects_missing_or_reordered_sections(self):
        with self.assertRaises(sender.DeliveryError):
            sender.validate_issue(DATE, URL, dict(list(SUMMARIES.items())[:-1]))
        with self.assertRaises(sender.DeliveryError):
            sender.validate_issue(DATE, URL, dict(reversed(list(SUMMARIES.items()))))

    def test_deterministic_message_id_is_stable_and_recipient_specific(self):
        first = sender.deterministic_message_id(DATE, "Owner@Example.com")
        self.assertEqual(first, sender.deterministic_message_id(DATE, "owner@example.com"))
        self.assertNotEqual(first, sender.deterministic_message_id(DATE, "other@example.com"))

    def test_message_is_single_recipient_and_has_plain_and_html_parts(self):
        message = sender.build_message("owner@example.com", DATE, URL, SUMMARIES)
        self.assertEqual(message["To"], "owner@example.com")
        self.assertEqual(message["Subject"], "AI/ML Daily Technical Intelligence — " + DATE)
        self.assertNotIn("[BSBA TEST]", message["Subject"])
        self.assertIsNone(message.get("Cc"))
        self.assertIsNone(message.get("Bcc"))
        self.assertEqual(message.get_content_type(), "multipart/alternative")
        self.assertIn("Read the full edition", message.get_body(preferencelist=("plain",)).get_content())
        self.assertIn(URL, message.get_body(preferencelist=("html",)).get_content())

    def test_html_escapes_untrusted_summary_markup(self):
        summaries = dict(SUMMARIES)
        summaries["Learn"] = '<script>alert("x")</script>'
        message = sender.build_message("owner@example.com", DATE, URL, summaries)
        html_body = message.get_body(preferencelist=("html",)).get_content()
        self.assertNotIn("<script>", html_body)
        self.assertIn("&lt;script&gt;", html_body)

    def test_preexisting_sent_message_blocks_send(self):
        mailbox = Mock()
        mailbox.sent_contains.return_value = True
        transport = Mock()
        message = sender.build_message("owner@example.com", DATE, URL, SUMMARIES)
        with self.assertRaises(sender.DuplicateDelivery):
            sender.deliver(message, DATE, "owner@example.com", mailbox, transport)
        transport.send.assert_not_called()

    def test_uncertain_send_checks_sent_before_returning_error(self):
        mailbox = Mock()
        mailbox.sent_contains.side_effect = [False, True]
        transport = Mock()
        transport.send.side_effect = sender.UncertainDelivery("socket closed")
        message = sender.build_message("owner@example.com", DATE, URL, SUMMARIES)
        result = sender.deliver(message, DATE, "owner@example.com", mailbox, transport)
        self.assertEqual(result, message["Message-ID"])
        self.assertEqual(mailbox.sent_contains.call_count, 2)

    def test_uncertain_send_not_found_in_sent_is_not_retried(self):
        mailbox = Mock()
        mailbox.sent_contains.side_effect = [False, False]
        transport = Mock()
        transport.send.side_effect = sender.UncertainDelivery("socket closed")
        message = sender.build_message("owner@example.com", DATE, URL, SUMMARIES)
        with self.assertRaises(sender.UncertainDelivery):
            sender.deliver(message, DATE, "owner@example.com", mailbox, transport)
        transport.send.assert_called_once()

    def test_accepted_send_requires_sent_verification(self):
        mailbox = Mock()
        mailbox.sent_contains.side_effect = [False, False]
        transport = Mock()
        message = sender.build_message("owner@example.com", DATE, URL, SUMMARIES)
        with self.assertRaises(sender.UncertainDelivery):
            sender.deliver(message, DATE, "owner@example.com", mailbox, transport)
        transport.send.assert_called_once()

    def test_accepted_send_with_sent_lookup_error_is_uncertain(self):
        mailbox = Mock()
        mailbox.sent_contains.side_effect = [False, sender.DeliveryError("IMAP unavailable")]
        transport = Mock()
        message = sender.build_message("owner@example.com", DATE, URL, SUMMARIES)
        with self.assertRaises(sender.UncertainDelivery):
            sender.deliver(message, DATE, "owner@example.com", mailbox, transport)
        transport.send.assert_called_once()

    def test_uncertain_send_with_sent_lookup_error_is_not_retried(self):
        mailbox = Mock()
        mailbox.sent_contains.side_effect = [False, sender.DeliveryError("IMAP unavailable")]
        transport = Mock()
        transport.send.side_effect = sender.UncertainDelivery("SMTP socket closed")
        message = sender.build_message("owner@example.com", DATE, URL, SUMMARIES)
        with self.assertRaises(sender.UncertainDelivery):
            sender.deliver(message, DATE, "owner@example.com", mailbox, transport)
        transport.send.assert_called_once()


if __name__ == "__main__":
    unittest.main()
