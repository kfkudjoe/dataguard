-- case-slowlog-diag · synthetic event table for slow-log literacy
CREATE TABLE event_log (
  event_id INT PRIMARY KEY,
  payload  VARCHAR(128) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
