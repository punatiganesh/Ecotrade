import sqlite3
import os

def migrate():
    db_path = 'database.db'
    if not os.path.exists(db_path):
        print(f"Database not found at {db_path}")
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    print("Checking for missing columns...")

    # Product Images
    cursor.execute("PRAGMA table_info(product_images)")
    pi_columns = [row[1] for row in cursor.fetchall()]
    if 'created_at' not in pi_columns:
        print("Adding created_at to product_images...")
        cursor.execute('ALTER TABLE product_images ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP')
    else:
        print("created_at already exists in product_images.")

    # Orders
    cursor.execute("PRAGMA table_info(orders)")
    order_columns = [row[1] for row in cursor.fetchall()]
    if 'created_at' not in order_columns:
        print("Adding created_at to orders...")
        cursor.execute('ALTER TABLE orders ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP')
    else:
        print("created_at already exists in orders.")

    conn.commit()
    conn.close()
    print("Migration complete!")

if __name__ == "__main__":
    migrate()
