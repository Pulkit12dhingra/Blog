-- Cover every foreign key with an index so deletion checks and joins
-- remain efficient as issue and delivery history grows.
create index if not exists issues_run_id_idx
  on newsletter_private.issues (run_id);
create index if not exists curriculum_topics_last_issue_id_idx
  on newsletter_private.curriculum_topics (last_issue_id);
create index if not exists email_deliveries_run_id_idx
  on newsletter_private.email_deliveries (run_id);
create index if not exists email_deliveries_subscriber_id_idx
  on newsletter_private.email_deliveries (subscriber_id);
create index if not exists issue_learning_links_topic_key_idx
  on newsletter_private.issue_learning_links (topic_key);
