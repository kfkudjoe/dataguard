-- case-verify-ri · migrations/001_parent_child.sql
-- Synthetic parent/child integrity desk (FK · orphan refuse).

CREATE TABLE parent_item (
  parent_id INT PRIMARY KEY,
  code      VARCHAR(32) NOT NULL,
  UNIQUE KEY uq_parent_code (code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE child_item (
  child_id  INT PRIMARY KEY,
  parent_id INT NOT NULL,
  label     VARCHAR(64) NOT NULL,
  CONSTRAINT fk_child_parent
    FOREIGN KEY (parent_id) REFERENCES parent_item (parent_id)
    ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
