-- case-roles-leastpriv · verify/002_reader_select_ok.sql
-- Run as root: prove reader privilege exists (SELECT grant recorded).

SELECT grantee, privilege_type
FROM information_schema.schema_privileges
WHERE table_schema = 'dg_roles_leastpriv'
  AND grantee LIKE "%dg_reader%"
  AND privilege_type = 'SELECT';
