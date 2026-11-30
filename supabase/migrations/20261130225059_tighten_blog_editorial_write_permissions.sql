-- Retain editorial records and make operational events append-only.
ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA blog_private
  REVOKE DELETE ON TABLES FROM service_role;
REVOKE DELETE ON ALL TABLES IN SCHEMA blog_private FROM service_role;
REVOKE UPDATE, DELETE ON blog_private.content_run_events FROM service_role;
