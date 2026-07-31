-- case-verify-ri · seeds/001_rows.sql

INSERT INTO parent_item (parent_id, code) VALUES
  (1, 'P-ALPHA'),
  (2, 'P-BETA');

INSERT INTO child_item (child_id, parent_id, label) VALUES
  (1, 1, 'child-of-alpha'),
  (2, 1, 'child-of-alpha-2'),
  (3, 2, 'child-of-beta');
