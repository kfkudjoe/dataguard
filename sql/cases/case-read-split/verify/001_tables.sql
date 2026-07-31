SELECT table_name FROM information_schema.tables
WHERE table_schema = DATABASE() AND table_name = 'split_item';
SELECT COUNT(*) FROM split_item;
