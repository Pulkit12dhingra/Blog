-- Private audit, exploration, editorial queue, and series planning state.
-- Only public-source URLs and concise non-sensitive technical summaries belong here.

CREATE TABLE IF NOT EXISTS blog_private.article_audit_findings (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  article_path text NOT NULL REFERENCES blog_private.article_inventory(article_path) ON DELETE CASCADE,
  category text NOT NULL
    CHECK (category IN ('technical_accuracy', 'api_freshness', 'code_validity', 'dependency_compatibility', 'broken_reference', 'duplication', 'completeness', 'reader_value', 'security')),
  severity text NOT NULL CHECK (severity IN ('critical', 'high', 'medium', 'low')),
  recommendation text NOT NULL CHECK (recommendation IN ('keep', 'update', 'retire', 'investigate')),
  finding_code text NOT NULL,
  summary text NOT NULL CHECK (length(summary) <= 2000),
  evidence_url text CHECK (evidence_url IS NULL OR evidence_url ~ '^https://'),
  evidence_date date,
  status text NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'queued', 'resolved', 'dismissed')),
  created_at timestamptz NOT NULL DEFAULT now(),
  resolved_at timestamptz
);
COMMENT ON TABLE blog_private.article_audit_findings IS
  'Structured audit findings with concise evidence summaries and public source URLs only. Never store raw source text or sensitive/private values.';

CREATE TABLE IF NOT EXISTS blog_private.explorations (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  topic_key text NOT NULL UNIQUE,
  title text NOT NULL,
  topic_type text NOT NULL CHECK (topic_type IN ('technology', 'approach', 'module', 'framework', 'methodology', 'experiment', 'other')),
  stage text NOT NULL DEFAULT 'interested'
    CHECK (stage IN ('interested', 'studying', 'understood', 'implemented', 'experimentally_validated', 'documented', 'rejected')),
  technical_summary text,
  evidence_urls text[] NOT NULL DEFAULT '{}',
  evidence_summary text,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);
COMMENT ON TABLE blog_private.explorations IS
  'Private technical-learning tracker. Store only technical exploration summaries and source URLs; no personal identifiers, financial data, credentials, or private conversation history.';

CREATE TABLE IF NOT EXISTS blog_private.editorial_queue (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  candidate_key text NOT NULL UNIQUE,
  candidate_type text NOT NULL
    CHECK (candidate_type IN ('article_audit_update', 'article_retirement', 'project_documentation', 'technical_exploration', 'experiment_writeup', 'series_installment')),
  title text NOT NULL,
  rationale text NOT NULL CHECK (length(rationale) <= 2000),
  target_article_path text REFERENCES blog_private.article_inventory(article_path) ON DELETE SET NULL,
  repo_full_name text REFERENCES blog_private.repository_policy(repo_full_name) ON DELETE RESTRICT,
  exploration_id bigint REFERENCES blog_private.explorations(id) ON DELETE SET NULL,
  evidence_urls text[] NOT NULL DEFAULT '{}',
  status text NOT NULL DEFAULT 'discovered'
    CHECK (status IN ('discovered', 'prioritised', 'exploring', 'ready', 'drafted', 'reviewed', 'published', 'deferred', 'rejected')),
  priority_score numeric(5,2) NOT NULL DEFAULT 0 CHECK (priority_score BETWEEN 0 AND 100),
  skip_reason text,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);
COMMENT ON TABLE blog_private.editorial_queue IS
  'Private editorial backlog. Store topic-level summaries and public evidence references, never raw source dumps or personal/financial data.';

CREATE TABLE IF NOT EXISTS blog_private.series_registry (
  series_id text PRIMARY KEY CHECK (series_id ~ '^[a-z0-9]+(?:-[a-z0-9]+)*$'),
  title text NOT NULL,
  description text NOT NULL,
  audience text,
  prerequisites text[] NOT NULL DEFAULT '{}',
  learning_objectives text[] NOT NULL DEFAULT '{}',
  status text NOT NULL DEFAULT 'planned' CHECK (status IN ('planned', 'active', 'paused', 'completed', 'retired')),
  release_strategy text NOT NULL DEFAULT 'flexible' CHECK (release_strategy IN ('weekly', 'batch', 'flexible')),
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);
COMMENT ON TABLE blog_private.series_registry IS
  'Private series planning state. Public series pages and metadata are maintained in the Blog repository.';

CREATE TABLE IF NOT EXISTS blog_private.series_articles (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  series_id text NOT NULL REFERENCES blog_private.series_registry(series_id) ON DELETE CASCADE,
  part_number integer NOT NULL CHECK (part_number > 0),
  title text NOT NULL,
  planned_scope text,
  article_path text REFERENCES blog_private.article_inventory(article_path) ON DELETE SET NULL,
  status text NOT NULL DEFAULT 'planned'
    CHECK (status IN ('planned', 'exploring', 'ready', 'drafted', 'reviewed', 'published', 'deferred')),
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (series_id, part_number),
  UNIQUE (series_id, article_path)
);
COMMENT ON TABLE blog_private.series_articles IS
  'Ordered series roadmap. A planned installment may have no article_path until its article is published.';

CREATE INDEX IF NOT EXISTS idx_blog_audit_findings_open
  ON blog_private.article_audit_findings (status, severity, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_blog_explorations_stage
  ON blog_private.explorations (stage, updated_at DESC);
CREATE INDEX IF NOT EXISTS idx_blog_editorial_queue_status
  ON blog_private.editorial_queue (status, priority_score DESC, created_at);
CREATE INDEX IF NOT EXISTS idx_blog_series_articles_series
  ON blog_private.series_articles (series_id, part_number);

ALTER TABLE blog_private.article_audit_findings ENABLE ROW LEVEL SECURITY;
ALTER TABLE blog_private.explorations ENABLE ROW LEVEL SECURITY;
ALTER TABLE blog_private.editorial_queue ENABLE ROW LEVEL SECURITY;
ALTER TABLE blog_private.series_registry ENABLE ROW LEVEL SECURITY;
ALTER TABLE blog_private.series_articles ENABLE ROW LEVEL SECURITY;

REVOKE ALL ON ALL TABLES IN SCHEMA blog_private FROM PUBLIC, anon, authenticated;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA blog_private FROM PUBLIC, anon, authenticated;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA blog_private TO service_role;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA blog_private TO service_role;
