CREATE TABLE dim_product (
  product_id   INT PRIMARY KEY,
  product_name VARCHAR(64) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE fact_order_line (
  order_id   INT NOT NULL,
  product_id INT NOT NULL,
  qty        INT NOT NULL,
  PRIMARY KEY (order_id, product_id),
  CONSTRAINT fk_fol_product
    FOREIGN KEY (product_id) REFERENCES dim_product (product_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
