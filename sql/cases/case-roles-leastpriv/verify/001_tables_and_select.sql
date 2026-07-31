-- case-roles-leastpriv · verify/001_tables_and_select.sql

SELECT table_name
FROM information_schema.tables
WHERE table_schema = DATABASE()
  AND table_name IN ('account', 'account_note')
ORDER BY table_name;

SELECT COUNT(*) AS account_n FROM account;
