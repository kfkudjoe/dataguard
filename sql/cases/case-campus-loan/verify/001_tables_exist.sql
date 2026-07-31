-- case-campus-loan · verify/001_tables_exist.sql
-- Probe documentation for later verify CLI. Not applied by migrate MVP0.

SELECT table_name
FROM information_schema.tables
WHERE table_schema = DATABASE()
  AND table_name IN ('title', 'copy', 'loan')
ORDER BY table_name;
