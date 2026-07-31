-- case-roles-leastpriv · grants/001_roles.sql
-- Learning-only local users (not production credentials).

CREATE USER IF NOT EXISTS 'dg_reader'@'%' IDENTIFIED BY 'dg_reader_local';
CREATE USER IF NOT EXISTS 'dg_app'@'%' IDENTIFIED BY 'dg_app_local';

GRANT SELECT ON dg_roles_leastpriv.* TO 'dg_reader'@'%';
GRANT SELECT, INSERT, UPDATE ON dg_roles_leastpriv.* TO 'dg_app'@'%';

FLUSH PRIVILEGES;
