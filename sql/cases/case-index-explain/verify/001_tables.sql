-- case-index-explain · verify/001_tables.sql

SELECT table_name
FROM information_schema.tables
WHERE table_schema = DATABASE()
  AND table_name = 'lookup_item';

SELECT COUNT(*) AS n FROM lookup_item;
