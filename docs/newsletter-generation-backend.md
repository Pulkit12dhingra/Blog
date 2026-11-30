# BSBA newsletter generation backend

This document describes the backend supporting the daily BSBA AI/ML newsletter. It covers operational state and generation only. It does not change the public blog navigation, layout, or subscription UI.

## Architecture

The ChatGPT scheduled automation is the sole daily trigger (06:30 Asia/Kolkata). The Mac LaunchAgent remains disabled. No local scheduler, local SMTP service, VM, paid API, paid hosting, Supabase branch, or database cron job is part of the workflow.

The generation lifecycle is:

1. Resolve the editorial date in Asia/Kolkata and check the run and issue registries before research.
2. Create or resume an idempotent run and record its stage transitions.
3. Read prior editions, source provenance, and Learn curriculum state.
4. Research primary sources and verify dates, release status, claims, and links.
5. Draft and validate one complete five-section HTML edition and its five-paragraph email summary.
6. Publish the edition to the existing public path in the Blog repository.
7. Fetch the committed file back from GitHub and verify the canonical GitHub Pages URL before delivery.
8. Record issue metadata, sources, Learn coverage, and delivery status in Supabase.
9. Send the one-recipient owner test email and verify the resulting Gmail message before marking delivery sent.
10. Mark the run complete only when the required publication and delivery states are verified.

The full edition is stored in GitHub, not duplicated in the database. The canonical issue path is newsletter/issues/YYYY-MM-DD.html. It is deliberately not a daily article under content/ and is not added to data/blogData.json.

## Editorial contract

Every edition has exactly five sections, in this order:

1. What's New & Breakthroughs
2. Worth Exploring (Open Source & Tools)
3. Learn
4. AI Lab Technical Watch
5. Emerging Signals & Radar

The full issue targets an 8–12 minute technical read. The email has one concise paragraph per section and one link to the published edition. The Learn section uses saved curriculum state to continue or deepen concepts instead of repeating introductory material without a reason.

## Supabase data model

All operational tables live under the non-exposed newsletter_private schema.

- runs: one record per generation attempt, with an Asia/Kolkata edition date, trigger source, status, idempotency key, current stage, timestamps, source count, and non-sensitive result metadata.
- issues: one record per issue date, with title, canonical public URL, GitHub path and commit/blob references, reading metrics, five section summaries, and publication state.
- issue_sources: verified source URLs and claim-level provenance tied to an issue and section.
- curriculum_topics: the Learn-section topic catalogue, prerequisite links, current understanding, progression level, and review date.
- issue_learning_links: the topic coverage type and continuity note for each issue.
- subscribers: a private consent ledger for the future opt-in flow. It stores the address only in this private table, requires consent state, supports double opt-in, and stores only a hash of the unsubscribe token. It is intentionally empty until the website signup flow is separately reviewed and launched.
- email_deliveries: one idempotent delivery row per issue and recipient fingerprint. It records Gmail message/thread IDs and delivery status, but never stores a raw recipient address.
- run_events: an operational timeline for run-stage progress and failures. It is append-only for the runtime role (read/insert only). Do not put PII, tokens, credentials, full HTML, or untrusted source instructions in event payloads.

### Security model

The custom schema is not granted to anon or authenticated, and it is not intended to be added to the Supabase Data API exposed schemas. RLS is enabled on every table. There are deliberately no browser-role policies: access is denied at the schema and table grant layers. The ChatGPT automation uses the connected Supabase database SQL tool through its authorized control-plane context; it does not call the browser Data API and does not need a service-role key. The explicit service_role grants are retained for a future server-side runtime, but a service-role key must never be placed in a browser, public file, email, prompt, or GitHub Actions log.

The Supabase security lint may report informational “RLS enabled, no policy” entries for these tables. That is expected for this non-exposed schema and is safer than granting policies to browser roles.

### Idempotency and failure handling

- The daily run key is daily:YYYY-MM-DD. A completed run for the same editorial date is not re-executed.
- The issue date is unique. A published issue is reused; it is not overwritten or committed twice.
- A recipient fingerprint is a lowercase SHA-256 digest of the normalized owner-test address. It is a pseudonymous, potentially guessable identifier, not anonymization. Reuse the existing fingerprint rather than putting the raw address into SQL text or database logs. A unique constraint on issue and fingerprint prevents duplicate delivery attempts.
- A run is not marked completed based on an attempted publish or send. GitHub content must be fetched and Gmail must return a message ID whose Sent state and single intended recipient are verified.
- If Supabase tracking is unavailable, stop before publishing or sending; do not create an untracked issue or claim completion.
- If the issue is published but email fails, retain the issue and record the failed delivery; a later controlled retry must inspect Gmail Sent first.

### Subscriber safety boundary

The subscriber table is only a future database foundation. The current email automation is permanently in owner-test mode until the owner explicitly changes that instruction. It must not query subscriber rows, send to website registrants, or send to any address other than the single owner test destination.

A public signup endpoint, consent copy, rate limiting, double opt-in confirmation, unsubscribe handling, bounce/complaint processing, privacy notice, and subscriber-delivery activation are deferred to the separate blog website phase.

## Deployment and operations

The two migration files in supabase/migrations match the applied Supabase migration history:

- 20261130212558_initial_newsletter_backend.sql
- 20261130212637_index_newsletter_foreign_keys.sql
- 20261130213238_add_operational_timestamp_and_append_only_guards.sql

Run supabase/tests/newsletter_backend_integrity.sql against the target Supabase project after applying migrations. The smoke test checks that all eight tables exist, RLS is enabled, browser roles have no schema/table access, the service role has the required access, the delivery ledger has no raw recipient-address field, the subscriber table remains empty, all mutable tables have updated_at triggers, and run_events is append-only for the runtime role.

The 1 December 2026 issue has been backfilled as the initial historical edition, along with its eight source links, its first Learn curriculum topic, and the verified owner-only Gmail test delivery. Its backfill run is marked as a historical import rather than being represented as an original scheduled execution.

Keep migrations, operational documentation, and public issue HTML separate from private runtime data. Never commit subscriber information, recipient addresses, confirmation tokens, unsubscribe tokens, access keys, service-role secrets, or credentials.
