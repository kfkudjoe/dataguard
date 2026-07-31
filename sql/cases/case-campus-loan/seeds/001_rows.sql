-- case-campus-loan · seeds/001_rows.sql
-- Present for SQL-as-source layout; CLI seed lands MVP1 (not applied by migrate).

INSERT INTO title (title_id, title_code, name) VALUES
  (1, 'CAMPUS-ORIENT', 'Campus orientation binder'),
  (2, 'LAB-SAFETY-01', 'Lab safety desk guide');

INSERT INTO copy (copy_id, title_id, barcode, status) VALUES
  (1, 1, 'BC-10001', 'available'),
  (2, 1, 'BC-10002', 'on_loan'),
  (3, 2, 'BC-20001', 'available');

INSERT INTO loan (loan_id, copy_id, borrower, loaned_on, due_on) VALUES
  (1, 2, 'student.a', '2026-07-01', '2026-07-15'),
  (2, 2, 'student.b', '2026-07-16', '2026-07-30');
