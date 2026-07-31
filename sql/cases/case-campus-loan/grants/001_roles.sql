-- case-campus-loan · grants/001_roles.sql
-- Present for layout; CLI grants/roles case lands later MVP. Not applied by migrate.

-- Learning-only local user (password not for production).
CREATE USER IF NOT EXISTS 'dg_reader'@'%' IDENTIFIED BY 'dg_reader_local';
GRANT SELECT ON dg_campus_loan.* TO 'dg_reader'@'%';
FLUSH PRIVILEGES;
