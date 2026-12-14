import sqlite3

# Assignment 10 - Advanced SQL
# Run this from the assignment10 folder, so the database is at ../db/lesson.db
# (run load_db.py from python_homework first if lesson.db doesn't exist)

conn = None
try:
    conn = sqlite3.connect("../db/lesson.db")
    conn.execute("PRAGMA foreign_keys = 1")
    cursor = conn.cursor()

    # Task 1: Complex JOINs with Aggregation
    # total price of each of the first 5 orders
    cursor.execute("""
        SELECT o.order_id, SUM(p.price * li.quantity) AS total_price
        FROM orders o
        JOIN line_items li ON o.order_id = li.order_id
        JOIN products p ON li.product_id = p.product_id
        GROUP BY o.order_id
        ORDER BY o.order_id
        LIMIT 5
    """)
    print("Task 1 - total price of the first 5 orders:")
    for order_id, total_price in cursor.fetchall():
        print(f"  order {order_id}: {total_price:.2f}")

    # Task 2: Understanding Subqueries
    # average order total for each customer.
    # The subquery works out each order's total; customer_id is aliased to
    # customer_id_b so it doesn't clash with customers.customer_id
    cursor.execute("""
        SELECT c.customer_name, AVG(t.total_price) AS average_total_price
        FROM customers c
        LEFT JOIN (
            SELECT o.customer_id AS customer_id_b,
                   SUM(p.price * li.quantity) AS total_price
            FROM orders o
            JOIN line_items li ON o.order_id = li.order_id
            JOIN products p ON li.product_id = p.product_id
            GROUP BY o.order_id
        ) AS t ON c.customer_id = t.customer_id_b
        GROUP BY c.customer_id
    """)
    print("\nTask 2 - average order total per customer:")
    for name, avg_total in cursor.fetchall():
        # LEFT JOIN means a customer with no orders gets None
        avg_text = f"{avg_total:.2f}" if avg_total is not None else "no orders"
        print(f"  {name}: {avg_text}")

    # Task 3: An Insert Transaction Based on Data
    # new order for Perez and Sons, taken by Miranda Harris,
    # 10 of each of the 5 cheapest products
    cursor.execute("SELECT customer_id FROM customers WHERE customer_name = ?", ("Perez and Sons",))
    customer_id = cursor.fetchone()[0]

    cursor.execute("SELECT employee_id FROM employees WHERE first_name = ? AND last_name = ?",
                   ("Miranda", "Harris"))
    employee_id = cursor.fetchone()[0]

    cursor.execute("SELECT product_id FROM products ORDER BY price LIMIT 5")
    product_ids = [row[0] for row in cursor.fetchall()]

    try:
        # both inserts happen in one transaction - commit only if everything worked
        cursor.execute("""
            INSERT INTO orders (customer_id, employee_id, date)
            VALUES (?, ?, date('now'))
            RETURNING order_id
        """, (customer_id, employee_id))
        order_id = cursor.fetchone()[0]

        cursor.executemany(
            "INSERT INTO line_items (order_id, product_id, quantity) VALUES (?, ?, ?)",
            [(order_id, product_id, 10) for product_id in product_ids])

        conn.commit()
    except sqlite3.Error as e:
        conn.rollback()  # undo the order AND any line items, so nothing half-done is left
        print(f"Order not created, rolled back: {e}")
        raise

    cursor.execute("""
        SELECT li.line_item_id, li.quantity, p.product_name
        FROM line_items li
        JOIN products p ON li.product_id = p.product_id
        WHERE li.order_id = ?
    """, (order_id,))
    print(f"\nTask 3 - new order {order_id} for Perez and Sons:")
    for line_item_id, quantity, product_name in cursor.fetchall():
        print(f"  line item {line_item_id}: {quantity} x {product_name}")

    # Task 4: Aggregation with HAVING
    # employees with more than 5 orders
    cursor.execute("""
        SELECT e.employee_id, e.first_name, e.last_name, COUNT(o.order_id) AS order_count
        FROM employees e
        JOIN orders o ON e.employee_id = o.employee_id
        GROUP BY e.employee_id
        HAVING COUNT(o.order_id) > 5
    """)
    print("\nTask 4 - employees with more than 5 orders:")
    for employee_id, first_name, last_name, order_count in cursor.fetchall():
        print(f"  {employee_id} {first_name} {last_name}: {order_count} orders")

except sqlite3.Error as e:
    print(f"Database error: {e}")
finally:
    if conn:
        conn.close()
