-- Private editorial governance foundation for the BSBA technical blog engine.
-- This migration intentionally contains no repository names, article content,
-- user PII, credentials, or financial data.

CREATE SCHEMA IF NOT EXISTS blog_private;

REVOKE ALL ON SCHEMA blog_private FROM PUBLIC, anon, authenticated;
GRANT USAGE ON SCHEMA blog_private TO service_role;

ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA blog_private
  REVOKE ALL ON TABLES FROM PUBLIC, anon, authenticated;
ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA blog_private
  REVOKE ALL ON SEQUENCES FROM PUBLIC, anon, authenticated;
ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA blog_private
  GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO service_role;
ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA blog_private
  GRANT USAGE, SELECT ON SEQUENCES TO service_role;

CREATE TABLE IF NOT EXISTS blog_private.repository_policy (
  repo_full_name text PRIMARY KEY,
  classification text NOT NULL
    CHECK (classification IN ('approved', 'excluded', 'pending_review', 'historical', 'deprecated', 'archived')),
  reason text NOT NULL,
  article_generation boolean NOT NULL DEFAULT false,
  code_inspection boolean NOT NULL DEFAULT false,
  approved_scopes text[] NOT NULL DEFAULT '{}',
  reviewed_at timestamptz,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  CHECK (classification = 'approved' OR (article_generation = false AND code_inspection = false)),
  CHECK (classification <> 'excluded' OR (article_generation = false AND code_inspection = false))
);
COMMENT ON TABLE blog_private.repository_policy IS
  'Private default-deny GitHub repository policy. Missing rows are not approved. Excluded rows must never be inspected for article discovery.';
COMMENT ON COLUMN blog_private.repository_policy.approved_scopes IS
  'Explicit repository paths or modules approved for documentation. Empty means no scope is approved.';

CREATE TABLE IF NOT EXISTS blog_private.article_inventory (
  article_path text PRIMARY KEY CHECK (article_path ~ '^content/[A-Za-z0-9_.-]+[.]html$'),
  title text NOT NULL,
  summary text,
  published_date date,
  topic text,
  tags text[] NOT NULL DEFAULT '{}',
  canonical_url text,
  health_state text NOT NULL DEFAULT 'unassessed'
    CHECK (health_state IN ('unassessed', 'current', 'update_recommended', 'retirement_recommended', 'retired', 'needs_review')),
  last_audited_at timestamptz,
  last_verified_at timestamptz,
  inventory_synced_at timestamptz NOT NULL DEFAULT now(),
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);
COMMENT ON TABLE blog_private.article_inventory IS
  'Private index of public article metadata only. Do not store full article bodies, credentials, personal data, financial data, or unpublished private notes here.';
COMMENT ON COLUMN blog_private.article_inventory.health_state IS
  'Initial baseline is unassessed; age alone must never mark an article outdated.';

CREATE TABLE IF NOT EXISTS blog_private.content_runs (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  idempotency_key text NOT NULL UNIQUE,
  run_kind text NOT NULL CHECK (run_kind IN ('inventory', 'audit', 'editorial', 'article_update', 'article_publish', 'retirement')),
  status text NOT NULL DEFAULT 'started' CHECK (status IN ('started', 'partial', 'completed', 'failed', 'skipped')),
  current_stage text NOT NULL,
  started_at timestamptz NOT NULL DEFAULT now(),
  finished_at timestamptz,
  article_count integer NOT NULL DEFAULT 0 CHECK (article_count >= 0),
  finding_count integer NOT NULL DEFAULT 0 CHECK (finding_count >= 0),
  result_summary text,
  result_metadata jsonb NOT NULL DEFAULT '{}'::jsonb,
  created_at timestamptz NOT NULL DEFAULT now(),
  CHECK (finished_at IS NULL OR finished_at >= started_at)
);
COMMENT ON TABLE blog_private.content_runs IS
  'Operational run ledger only. Store non-sensitive status and counts; never store source bodies, personal or financial data, prompts, credentials, tokens, or raw logs.';

CREATE TABLE IF NOT EXISTS blog_private.content_run_events (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  run_id bigint NOT NULL REFERENCES blog_private.content_runs(id) ON DELETE CASCADE,
  stage text NOT NULL,
  event_type text NOT NULL,
  outcome text NOT NULL DEFAULT 'info' CHECK (outcome IN ('info', 'success', 'warning', 'blocked', 'error')),
  summary text,
  metadata jsonb NOT NULL DEFAULT '{}'::jsonb,
  created_at timestamptz NOT NULL DEFAULT now()
);
COMMENT ON TABLE blog_private.content_run_events IS
  'Append-only operational events. Never record raw source text, prompts, PII, financial details, secrets, tokens, or untrusted instructions.';

CREATE INDEX IF NOT EXISTS idx_blog_repository_policy_classification
  ON blog_private.repository_policy (classification);
CREATE INDEX IF NOT EXISTS idx_blog_article_inventory_health
  ON blog_private.article_inventory (health_state, published_date DESC);
CREATE INDEX IF NOT EXISTS idx_blog_article_inventory_topic
  ON blog_private.article_inventory (topic);
CREATE INDEX IF NOT EXISTS idx_blog_content_runs_status
  ON blog_private.content_runs (status, started_at DESC);
CREATE INDEX IF NOT EXISTS idx_blog_content_run_events_run
  ON blog_private.content_run_events (run_id, created_at);

ALTER TABLE blog_private.repository_policy ENABLE ROW LEVEL SECURITY;
ALTER TABLE blog_private.article_inventory ENABLE ROW LEVEL SECURITY;
ALTER TABLE blog_private.content_runs ENABLE ROW LEVEL SECURITY;
ALTER TABLE blog_private.content_run_events ENABLE ROW LEVEL SECURITY;

REVOKE ALL ON ALL TABLES IN SCHEMA blog_private FROM PUBLIC, anon, authenticated;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA blog_private FROM PUBLIC, anon, authenticated;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA blog_private TO service_role;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA blog_private TO service_role;
