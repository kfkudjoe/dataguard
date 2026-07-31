SELECT table_name FROM information_schema.tables
WHERE table_schema = DATABASE() AND table_name = 'sale_event';
SELECT COUNT(*) FROM sale_event;
