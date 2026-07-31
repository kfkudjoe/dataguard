-- case-isolation-rr · seeds/001_rows.sql

INSERT INTO ledger_entry (entry_id, amount, note) VALUES
  (1, 10.00, 'open'),
  (2, 25.50, 'posted'),
  (3, 5.00, 'adjust');
