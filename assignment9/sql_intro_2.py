import sqlite3
import pandas as pd

# Task 5: how many times each product was ordered, and the total paid per product.
# Uses ../db/lesson.db (run load_db.py from python_homework first).

sql = """
    SELECT line_items.line_item_id, line_items.quantity, line_items.product_id,
           products.product_name, products.price
    FROM line_items
    JOIN products ON line_items.product_id = products.product_id
"""

conn = None
try:
    with sqlite3.connect("../db/lesson.db") as conn:
        df = pd.read_sql_query(sql, conn)
except sqlite3.Error as e:
    print(f"Database error: {e}")
    raise SystemExit(1)
finally:
    if conn:
        conn.close()

print(df.head())

df["total"] = df["quantity"] * df["price"]
print(df.head())

summary = df.groupby("product_id").agg({
    "line_item_id": "count",
    "total": "sum",
    "product_name": "first",
})
print(summary.head())

summary = summary.sort_values("product_name")
summary["total"] = summary["total"].round(2)  # money - get rid of the 3263.7000000000003 float noise

summary.to_csv("order_summary.csv")
print("Wrote order_summary.csv")
