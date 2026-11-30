-- Keep mutable records' updated_at values reliable and make the run event
-- history append-only for the runtime role.
create or replace function newsletter_private.touch_updated_at()
returns trigger
language plpgsql
set search_path = ''
as $$
begin
  new.updated_at = pg_catalog.now();
  return new;
end;
$$;

revoke all on function newsletter_private.touch_updated_at() from public, anon, authenticated;
grant execute on function newsletter_private.touch_updated_at() to service_role;

create trigger runs_touch_updated_at
before update on newsletter_private.runs
for each row execute function newsletter_private.touch_updated_at();

create trigger issues_touch_updated_at
before update on newsletter_private.issues
for each row execute function newsletter_private.touch_updated_at();

create trigger curriculum_topics_touch_updated_at
before update on newsletter_private.curriculum_topics
for each row execute function newsletter_private.touch_updated_at();

create trigger subscribers_touch_updated_at
before update on newsletter_private.subscribers
for each row execute function newsletter_private.touch_updated_at();

create trigger email_deliveries_touch_updated_at
before update on newsletter_private.email_deliveries
for each row execute function newsletter_private.touch_updated_at();

revoke update, delete on newsletter_private.run_events from service_role;
grant select, insert on newsletter_private.run_events to service_role;
