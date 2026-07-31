-- case-verify-ri · verify/001_tables_join.sql

SELECT table_name
FROM information_schema.tables
WHERE table_schema = DATABASE()
  AND table_name IN ('parent_item', 'child_item')
ORDER BY table_name;

SELECT c.child_id, c.label, p.code AS parent_code
FROM child_item c
JOIN parent_item p ON p.parent_id = c.parent_id
ORDER BY c.child_id;
