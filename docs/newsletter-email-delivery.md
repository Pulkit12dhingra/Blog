# BSBA owner-test email delivery

Install the dependencies with `python3 -m pip install -r requirements-newsletter.txt` in the approved sender environment. The daily newsletter remains self-test-only. The ChatGPT automation is the sole scheduler; the approved Mac runs the reviewed Python sender in `scripts/newsletter/send_owner_test.py`.

## Configuration and dependencies

- Use the existing local owner-test mail configuration file. It must contain `GMAIL_USER` and `GMAIL_APP_PASSWORD`; the configured sender is also the only allowed recipient. Never place this file in the Blog repository or print its values.
- Install `requirements-newsletter.txt` into the local Python environment used by the sender. `certifi` supplies the trusted CA bundle used for both Gmail SMTP and IMAP TLS. Do not disable certificate verification or use an unverified SSL context.
- The script accepts no recipient, CC or BCC override. It validates the canonical issue URL/date and exactly five summaries in canonical order.

## Safe execution

The default mode is a dry-run and never contacts Gmail:

```sh
python3 scripts/newsletter/send_owner_test.py \
  --issue-date YYYY-MM-DD \
  --issue-url https://pulkit12dhingra.github.io/Blog/newsletter/issues/YYYY-MM-DD.html \
  --summaries-json /path/to/private-runtime/issue-summaries.json \
  --env-file /path/to/existing/local-owner-mail.env
```

Only after publication and live-page verification, the Supabase delivery idempotency check, and a successful dry-run may the orchestrator add `--send`.

## Delivery guarantees

1. Deterministic Message-ID = issue date + SHA-256 recipient fingerprint; no raw recipient address is persisted in the ledger.
2. Before sending, connect to Gmail Sent over TLS and check both the exact Message-ID and the issue subject/date. Any match blocks a second send.
3. Send exactly one message to the configured owner identity; no subscriber lookup, CC or BCC.
4. After SMTP acceptance, retrieve the exact Message-ID from Sent and verify the To header and absence of CC/BCC.
5. If SMTP raises after DATA or the connection drops, inspect Sent before deciding. If found, count it as verified. If not found or Sent is unavailable, stop with an uncertain result; never blindly retry.
6. Do not disable TLS verification. Use certifi's CA bundle for SMTP and IMAP to avoid machine Python CA-store problems. Missing dependencies or certificate failures are blockers, not reasons to bypass verification.
7. No automatic retries. The orchestrator updates `email_deliveries` only after verified Sent read-back, using the SHA-256 recipient fingerprint and provider/message identifiers where available.

## Exit statuses

- `0`: dry-run validated, or live send verified in Gmail Sent.
- `2`: configuration, validation, dependency, or connectivity blocker.
- `3`: duplicate delivery blocked.
- `4`: uncertain delivery; manual Sent inspection required before any further attempt.

Tests are offline and use mocks; they never send email:

```sh
python3 -m unittest discover -s tests/newsletter -p 'test_*.py' -v
```
