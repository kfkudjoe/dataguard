-- case-roles-leastpriv · migrations/001_account.sql
-- Synthetic account surface for least-privilege learning (not textbook domains).

CREATE TABLE account (
  account_id INT PRIMARY KEY,
  login      VARCHAR(64) NOT NULL,
  UNIQUE KEY uq_account_login (login)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE account_note (
  note_id    INT PRIMARY KEY,
  account_id INT NOT NULL,
  body       VARCHAR(255) NOT NULL,
  CONSTRAINT fk_note_account
    FOREIGN KEY (account_id) REFERENCES account (account_id)
    ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
