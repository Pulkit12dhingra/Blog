-- BSBA newsletter backend smoke tests.
-- Run this file with the Supabase SQL editor or the project SQL execution tool.
-- It is intentionally dependency-free and does not install extensions.

do $$
declare
  v_table_count integer;
  v_rls_count integer;
  v_policy_count integer;
begin
  select count(*) into v_table_count
  from pg_class c
  join pg_namespace n on n.oid = c.relnamespace
  where n.nspname = 'newsletter_private' and c.relkind = 'r';

  if v_table_count <> 8 then
    raise exception 'Expected 8 newsletter tables, found %', v_table_count;
  end if;

  select count(*) into v_rls_count
  from pg_class c
  join pg_namespace n on n.oid = c.relnamespace
  where n.nspname = 'newsletter_private' and c.relkind = 'r' and c.relrowsecurity;

  if v_rls_count <> 8 then
    raise exception 'Expected RLS on all 8 tables, found %', v_rls_count;
  end if;

  select count(*) into v_policy_count
  from pg_policies
  where schemaname = 'newsletter_private';

  if v_policy_count <> 0 then
    raise exception 'Expected no browser-role policies on the private schema, found %', v_policy_count;
  end if;

  if has_schema_privilege('anon', 'newsletter_private', 'USAGE')
     or has_schema_privilege('authenticated', 'newsletter_private', 'USAGE') then
    raise exception 'Browser-facing roles must not have schema usage';
  end if;

  if has_table_privilege('anon', 'newsletter_private.issues', 'SELECT')
     or has_table_privilege('authenticated', 'newsletter_private.subscribers', 'SELECT') then
    raise exception 'Browser-facing roles must not have table access';
  end if;

  if not has_schema_privilege('service_role', 'newsletter_private', 'USAGE')
     or not has_table_privilege('service_role', 'newsletter_private.issues', 'INSERT')
     or not has_table_privilege('service_role', 'newsletter_private.email_deliveries', 'UPDATE') then
    raise exception 'service_role is missing required operational access';
  end if;

  if exists (
    select 1
    from information_schema.columns
    where table_schema = 'newsletter_private'
      and table_name = 'email_deliveries'
      and column_name in ('recipient_email', 'email_address', 'to_address')
  ) then
    raise exception 'Delivery ledger must not store raw recipient email addresses';
  end if;

  if exists (select 1 from newsletter_private.subscribers) then
    raise exception 'Subscriber table must remain empty until the signup flow is launched';
  end if;

  if (
    select count(*)
    from pg_trigger t
    join pg_class c on c.oid = t.tgrelid
    join pg_namespace n on n.oid = c.relnamespace
    where n.nspname = 'newsletter_private'
      and t.tgname in (
        'runs_touch_updated_at',
        'issues_touch_updated_at',
        'curriculum_topics_touch_updated_at',
        'subscribers_touch_updated_at',
        'email_deliveries_touch_updated_at'
      )
      and not t.tgisinternal
  ) <> 5 then
    raise exception 'Expected updated_at triggers on all five mutable tables';
  end if;

  if not has_table_privilege('service_role', 'newsletter_private.run_events', 'INSERT')
     or not has_table_privilege('service_role', 'newsletter_private.run_events', 'SELECT')
     or has_table_privilege('service_role', 'newsletter_private.run_events', 'UPDATE')
     or has_table_privilege('service_role', 'newsletter_private.run_events', 'DELETE') then
    raise exception 'run_events must be readable/insertable but append-only for service_role';
  end if;
end $$;
