SELECT table_name FROM information_schema.tables
WHERE table_schema = DATABASE() AND table_name = 'event_log';
SELECT COUNT(*) FROM event_log;
