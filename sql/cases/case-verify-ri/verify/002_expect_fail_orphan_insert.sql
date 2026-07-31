-- case-verify-ri · verify/002_expect_fail_orphan_insert.sql
-- Filename contains _expect_fail_ → must fail (orphan FK refuse).

INSERT INTO child_item (child_id, parent_id, label)
VALUES (99, 9999, 'orphan-should-fail');
