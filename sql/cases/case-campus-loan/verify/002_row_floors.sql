-- case-campus-loan · verify/002_row_floors.sql
-- Floor counts after seed (fail if empty via SELECT).

SELECT 'title' AS kind, COUNT(*) AS n FROM title
UNION ALL
SELECT 'copy', COUNT(*) FROM copy
UNION ALL
SELECT 'loan', COUNT(*) FROM loan;
