-- case-index-explain · migrations/001_lookup.sql
-- Synthetic lookup table: prove secondary index used in EXPLAIN.

CREATE TABLE lookup_item (
  item_id   INT PRIMARY KEY,
  code      VARCHAR(32) NOT NULL,
  payload   VARCHAR(128) NOT NULL,
  UNIQUE KEY uq_lookup_code (code),
  KEY ix_lookup_payload (payload)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
