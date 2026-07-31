SELECT table_name FROM information_schema.tables
WHERE table_schema = DATABASE() AND table_name = 'asset_item';
SELECT COUNT(*) FROM asset_item;
