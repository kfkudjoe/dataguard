-- case-isolation-rr · migrations/001_ledger.sql
-- Synthetic ledger for isolation literacy (REPEATABLE READ default on InnoDB).

CREATE TABLE ledger_entry (
  entry_id INT PRIMARY KEY,
  amount   DECIMAL(12, 2) NOT NULL,
  note     VARCHAR(64) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
