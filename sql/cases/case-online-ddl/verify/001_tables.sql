SELECT table_name FROM information_schema.tables
WHERE table_schema = DATABASE() AND table_name = 'live_widget';
SELECT COUNT(*) FROM live_widget;
