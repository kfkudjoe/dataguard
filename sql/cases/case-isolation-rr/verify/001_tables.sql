-- case-isolation-rr · verify/001_tables.sql

SELECT table_name
FROM information_schema.tables
WHERE table_schema = DATABASE()
  AND table_name = 'ledger_entry';

SELECT COUNT(*) AS n FROM ledger_entry;
