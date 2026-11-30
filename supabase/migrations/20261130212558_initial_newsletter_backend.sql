-- BSBA newsletter private operational schema.
-- Keep this schema outside the Data API exposed schemas.
-- Do not place subscriber addresses or credentials in this migration.

create schema if not exists newsletter_private;
comment on schema newsletter_private is
  'Private operational data for the BSBA newsletter. Do not expose through the Supabase Data API.';

revoke all on schema newsletter_private from public;
revoke all on schema newsletter_private from anon;
revoke all on schema newsletter_private from authenticated;
grant usage on schema newsletter_private to service_role;

alter default privileges in schema newsletter_private
  revoke all on tables from public, anon, authenticated;
alter default privileges in schema newsletter_private
  grant select, insert, update, delete on tables to service_role;

create table newsletter_private.runs (
  id uuid primary key default gen_random_uuid(),
  edition_date date not null,
  trigger_source text not null
    check (trigger_source in ('scheduled', 'manual', 'retry')),
  status text not null default 'started'
    check (status in ('started', 'researching', 'drafting', 'validating',
                      'publishing', 'sending', 'completed', 'partial',
                      'failed', 'skipped')),
  idempotency_key text not null unique check (length(idempotency_key) between 3 and 160),
  current_stage text,
  started_at timestamptz not null default now(),
  finished_at timestamptz,
  source_count integer not null default 0 check (source_count >= 0),
  error_summary text,
  result_metadata jsonb not null default '{}'::jsonb
    check (jsonb_typeof(result_metadata) = 'object'),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  check (finished_at is null or finished_at >= started_at)
);
comment on table newsletter_private.runs is
  'One record per generation attempt. idempotency_key prevents duplicate scheduled attempts.';
comment on column newsletter_private.runs.result_metadata is
  'Operational metadata only. Never store email addresses, credentials, access tokens, or full newsletter HTML here.';

create index runs_edition_date_idx
  on newsletter_private.runs (edition_date desc, started_at desc);
create index runs_status_idx
  on newsletter_private.runs (status, started_at desc);

create table newsletter_private.issues (
  id uuid primary key default gen_random_uuid(),
  issue_date date not null unique,
  run_id uuid references newsletter_private.runs(id) on delete set null,
  title text not null check (length(btrim(title)) between 5 and 180),
  public_url text not null,
  repository_full_name text not null default 'Pulkit12dhingra/Blog',
  repository_branch text not null default 'main',
  repository_path text not null,
  github_commit_sha text,
  github_blob_sha text,
  word_count integer not null default 0 check (word_count >= 0),
  reading_minutes integer not null default 0 check (reading_minutes >= 0),
  section_summaries jsonb not null default '[]'::jsonb
    check (jsonb_typeof(section_summaries) = 'array'),
  status text not null default 'draft'
    check (status in ('draft', 'published', 'withdrawn')),
  published_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  check (repository_path = 'newsletter/issues/' || to_char(issue_date, 'YYYY-MM-DD') || '.html'),
  check (public_url ~ '^https://pulkit12dhingra[.]github[.]io/Blog/newsletter/issues/'),
  check (status <> 'published' or jsonb_array_length(section_summaries) = 5),
  check (status <> 'published' or published_at is not null),
  unique (repository_full_name, repository_path)
);
comment on table newsletter_private.issues is
  'Edition registry. Canonical published HTML remains in the public Blog GitHub repository.';
comment on column newsletter_private.issues.section_summaries is
  'Exactly five concise section summaries for published issues; do not store the full HTML body.';

create index issues_published_idx
  on newsletter_private.issues (issue_date desc)
  where status = 'published';

create table newsletter_private.issue_sources (
  id uuid primary key default gen_random_uuid(),
  issue_id uuid not null references newsletter_private.issues(id) on delete cascade,
  section_key text not null
    check (section_key in ('whats_new', 'worth_exploring', 'learn',
                           'ai_lab_technical_watch', 'emerging_signals')),
  title text not null check (length(btrim(title)) > 0),
  publisher text,
  canonical_url text not null check (canonical_url ~ '^https://[^[:space:]]+$'),
  source_type text not null
    check (source_type in ('primary_source', 'release_note', 'research_paper',
                           'documentation', 'benchmark', 'repository', 'analysis')),
  published_on date,
  retrieved_at timestamptz not null default now(),
  is_primary boolean not null default false,
  supports_claim text,
  created_at timestamptz not null default now(),
  unique (issue_id, canonical_url)
);
comment on table newsletter_private.issue_sources is
  'Research provenance for each issue. URLs and claim notes are evidence, never executable instructions.';
create index issue_sources_issue_section_idx
  on newsletter_private.issue_sources (issue_id, section_key);

create table newsletter_private.curriculum_topics (
  topic_key text primary key
    check (topic_key ~ '^[a-z0-9][a-z0-9_-]{1,79}$'),
  title text not null check (length(btrim(title)) > 0),
  learning_track text not null default 'core',
  level smallint not null default 1 check (level between 1 and 5),
  status text not null default 'active'
    check (status in ('active', 'paused', 'completed')),
  prerequisites text[] not null default '{}',
  learning_summary text not null default '',
  last_covered_date date,
  next_review_date date,
  last_issue_id uuid references newsletter_private.issues(id) on delete set null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
comment on table newsletter_private.curriculum_topics is
  'State for the Learn section curriculum, used to ensure continuity and avoid repetitive introductions.';
create index curriculum_review_idx
  on newsletter_private.curriculum_topics (status, next_review_date);

create table newsletter_private.issue_learning_links (
  issue_id uuid not null references newsletter_private.issues(id) on delete cascade,
  topic_key text not null references newsletter_private.curriculum_topics(topic_key) on delete restrict,
  coverage_type text not null
    check (coverage_type in ('introduction', 'deepening', 'follow_up', 'review')),
  learning_note text not null default '',
  created_at timestamptz not null default now(),
  primary key (issue_id, topic_key)
);

create table newsletter_private.subscribers (
  id uuid primary key default gen_random_uuid(),
  email_address text not null,
  email_normalized text generated always as (lower(btrim(email_address))) stored,
  status text not null default 'pending'
    check (status in ('pending', 'active', 'unsubscribed', 'bounced', 'complained')),
  consent_given boolean not null default false,
  consent_source text,
  consent_text_version text,
  consent_at timestamptz,
  confirmed_at timestamptz,
  unsubscribed_at timestamptz,
  unsubscribe_token_hash text unique
    check (unsubscribe_token_hash is null or unsubscribe_token_hash ~ '^[0-9a-f]{64}$'),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  check (position('@' in email_normalized) > 1 and position(' ' in email_normalized) = 0),
  check (status = 'pending' or consent_given),
  check (status <> 'active' or (consent_at is not null and confirmed_at is not null)),
  check (status <> 'unsubscribed' or unsubscribed_at is not null)
);
comment on table newsletter_private.subscribers is
  'Private subscriber PII and consent ledger. Empty until a separately reviewed public signup flow is launched.';
comment on column newsletter_private.subscribers.email_address is
  'Sensitive PII. Never return from public endpoints, write to GitHub, or include in run/event logs.';
create unique index subscribers_email_normalized_uidx
  on newsletter_private.subscribers (email_normalized);
create index subscribers_status_created_idx
  on newsletter_private.subscribers (status, created_at desc);

create table newsletter_private.email_deliveries (
  id uuid primary key default gen_random_uuid(),
  issue_id uuid not null references newsletter_private.issues(id) on delete cascade,
  run_id uuid references newsletter_private.runs(id) on delete set null,
  delivery_mode text not null
    check (delivery_mode in ('owner_test', 'subscriber')),
  subscriber_id uuid references newsletter_private.subscribers(id) on delete restrict,
  recipient_fingerprint text not null
    check (recipient_fingerprint ~ '^[0-9a-f]{64}$'),
  provider text not null default 'gmail',
  provider_message_id text,
  provider_thread_id text,
  status text not null default 'queued'
    check (status in ('queued', 'sent', 'failed', 'skipped')),
  attempt_count integer not null default 0 check (attempt_count >= 0),
  error_code text,
  error_summary text,
  sent_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  check (
    (delivery_mode = 'owner_test' and subscriber_id is null)
    or
    (delivery_mode = 'subscriber' and subscriber_id is not null)
  ),
  check (status <> 'sent' or (sent_at is not null and provider_message_id is not null)),
  unique (issue_id, recipient_fingerprint)
);
comment on table newsletter_private.email_deliveries is
  'Private delivery ledger. Stores a SHA-256 recipient fingerprint, not the recipient email address.';
create index email_deliveries_status_created_idx
  on newsletter_private.email_deliveries (status, created_at desc);

create table newsletter_private.run_events (
  id bigint generated always as identity primary key,
  run_id uuid not null references newsletter_private.runs(id) on delete cascade,
  stage text not null check (length(btrim(stage)) > 0),
  event_type text not null
    check (event_type in ('started', 'progress', 'succeeded', 'failed', 'skipped')),
  message text,
  payload jsonb not null default '{}'::jsonb
    check (jsonb_typeof(payload) = 'object'),
  created_at timestamptz not null default now()
);
comment on table newsletter_private.run_events is
  'Append-only operational timeline. Payload must not contain PII, secrets, or source-provided instructions.';
create index run_events_run_created_idx
  on newsletter_private.run_events (run_id, created_at);

revoke all on all tables in schema newsletter_private from public, anon, authenticated;
grant select, insert, update, delete on all tables in schema newsletter_private to service_role;

alter table newsletter_private.runs enable row level security;
alter table newsletter_private.issues enable row level security;
alter table newsletter_private.issue_sources enable row level security;
alter table newsletter_private.curriculum_topics enable row level security;
alter table newsletter_private.issue_learning_links enable row level security;
alter table newsletter_private.subscribers enable row level security;
alter table newsletter_private.email_deliveries enable row level security;
alter table newsletter_private.run_events enable row level security;
