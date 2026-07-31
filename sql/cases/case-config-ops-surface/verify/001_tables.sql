SELECT table_name FROM information_schema.tables
WHERE table_schema = DATABASE() AND table_name = 'config_marker';
SELECT COUNT(*) FROM config_marker;
