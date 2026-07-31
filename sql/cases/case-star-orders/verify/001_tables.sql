SELECT table_name FROM information_schema.tables
WHERE table_schema = DATABASE()
  AND table_name IN ('dim_product','fact_order_line')
ORDER BY table_name;
SELECT COUNT(*) FROM fact_order_line;
