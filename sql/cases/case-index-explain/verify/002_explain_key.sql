-- case-index-explain · verify/002_explain_key.sql
-- EXPLAIN must show key uq_lookup_code (or ix) for equality on code.

EXPLAIN SELECT item_id, payload FROM lookup_item WHERE code = 'IDX-C03';
