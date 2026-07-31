CREATE TABLE asset_item (
  asset_id INT PRIMARY KEY,
  code     VARCHAR(32) NOT NULL,
  label    VARCHAR(64) NOT NULL,
  UNIQUE KEY uq_asset_code (code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
