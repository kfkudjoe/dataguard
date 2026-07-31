-- case-campus-loan · migrations/001_title_copy_loan.sql
-- Synthetic campus library loan desk (Title / Copy / Loan).
-- SQL-as-source: this file is schema SoT for the case.

CREATE TABLE title (
  title_id   INT PRIMARY KEY,
  title_code VARCHAR(32)  NOT NULL,
  name       VARCHAR(128) NOT NULL,
  UNIQUE KEY uq_title_code (title_code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE copy (
  copy_id  INT PRIMARY KEY,
  title_id INT NOT NULL,
  barcode  VARCHAR(32) NOT NULL,
  status   VARCHAR(16) NOT NULL,
  UNIQUE KEY uq_copy_barcode (barcode),
  CONSTRAINT fk_copy_title
    FOREIGN KEY (title_id) REFERENCES title (title_id)
    ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE loan (
  loan_id   INT PRIMARY KEY,
  copy_id   INT NOT NULL,
  borrower  VARCHAR(64) NOT NULL,
  loaned_on DATE NOT NULL,
  due_on    DATE NOT NULL,
  CONSTRAINT fk_loan_copy
    FOREIGN KEY (copy_id) REFERENCES copy (copy_id)
    ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT chk_loan_dates CHECK (due_on >= loaned_on)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
