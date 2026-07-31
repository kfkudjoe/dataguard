-- case-campus-loan · verify/001_tables_exist.sql
-- Applied by: dataguard verify --case case-campus-loan

SELECT table_name
FROM information_schema.tables
WHERE table_schema = DATABASE()
  AND table_name IN ('title', 'copy', 'loan')
ORDER BY table_name;
