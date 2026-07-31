-- case-roles-leastpriv · seeds/001_rows.sql

INSERT INTO account (account_id, login) VALUES
  (1, 'app.service'),
  (2, 'human.ops');

INSERT INTO account_note (note_id, account_id, body) VALUES
  (1, 1, 'bootstrap note'),
  (2, 2, 'ops note');
