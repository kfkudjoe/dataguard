INSERT INTO dim_product (product_id, product_name) VALUES
  (1, 'widget'), (2, 'gadget');
INSERT INTO fact_order_line (order_id, product_id, qty) VALUES
  (100, 1, 2), (100, 2, 1), (101, 1, 5);
