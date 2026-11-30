-- Run with a privileged SQL connection after applying both blog editorial migrations.
DO $$
DECLARE
  table_total integer;
  rls_total integer;
  policy_total integer;
  excluded_total integer;
  inventory_total integer;
BEGIN
  IF has_schema_privilege('anon', 'blog_private', 'USAGE')
     OR has_schema_privilege('authenticated', 'blog_private', 'USAGE') THEN
    RAISE EXCEPTION 'Browser roles unexpectedly have blog_private schema usage';
  END IF;
  IF NOT has_schema_privilege('service_role', 'blog_private', 'USAGE') THEN
    RAISE EXCEPTION 'service_role is missing blog_private schema usage';
  END IF;

  SELECT count(*) INTO table_total FROM pg_tables WHERE schemaname = 'blog_private';
  SELECT count(*) INTO rls_total FROM pg_tables WHERE schemaname = 'blog_private' AND rowsecurity;
  SELECT count(*) INTO policy_total FROM pg_policies WHERE schemaname = 'blog_private';
  SELECT count(*) INTO excluded_total
    FROM blog_private.repository_policy
    WHERE classification = 'excluded'
      AND article_generation = false
      AND code_inspection = false;
  SELECT count(*) INTO inventory_total FROM blog_private.article_inventory;

  IF table_total <> 9 OR rls_total <> 9 THEN
    RAISE EXCEPTION 'expected nine RLS-enabled blog_private tables; found tables %, RLS %', table_total, rls_total;
  END IF;
  IF policy_total <> 0 THEN
    RAISE EXCEPTION 'blog_private must not have browser-facing RLS policies';
  END IF;
  IF excluded_total <> 5 THEN
    RAISE EXCEPTION 'expected five explicit excluded repositories; found %', excluded_total;
  END IF;
  IF inventory_total <> 72 THEN
    RAISE EXCEPTION 'expected 72 indexed article metadata entries; found %', inventory_total;
  END IF;
  IF has_table_privilege('anon', 'blog_private.article_inventory', 'SELECT')
     OR has_table_privilege('authenticated', 'blog_private.article_inventory', 'SELECT') THEN
    RAISE EXCEPTION 'browser roles unexpectedly have article inventory SELECT privileges';
  END IF;
  IF NOT has_table_privilege('service_role', 'blog_private.editorial_queue', 'INSERT') THEN
    RAISE EXCEPTION 'service_role cannot create editorial queue items';
  END IF;
  IF has_table_privilege('service_role', 'blog_private.content_run_events', 'UPDATE')
     OR has_table_privilege('service_role', 'blog_private.content_run_events', 'DELETE') THEN
    RAISE EXCEPTION 'content_run_events must be append-only for service_role';
  END IF;
  IF has_table_privilege('service_role', 'blog_private.article_inventory', 'DELETE') THEN
    RAISE EXCEPTION 'article inventory must not be deletable by service_role';
  END IF;
END $$;
