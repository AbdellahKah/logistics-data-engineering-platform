-- Optional: execute with psql as the owner in a NEW, isolated demo database.
-- psql prompts securely for the password; no password stored in source.
-- Fails safely if the role already exists; do not use against shared/production databases.
\set ON_ERROR_STOP on
BEGIN;
CREATE ROLE logistics_bi_reader LOGIN;
\password logistics_bi_reader
GRANT CONNECT ON DATABASE logistics_demo TO logistics_bi_reader;
GRANT USAGE ON SCHEMA bi TO logistics_bi_reader;
GRANT SELECT ON ALL TABLES IN SCHEMA bi TO logistics_bi_reader;
COMMIT;
