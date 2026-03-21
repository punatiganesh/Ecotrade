import sqlite3
import os

def migrate():
    db_path = 'database.db'
    if not os.path.exists(db_path):
        print(f"Database not found at {db_path}")
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    print("Running consolidated migration...")

    # 1. Product Images
    cursor.execute("PRAGMA table_info(product_images)")
    pi_columns = [row[1] for row in cursor.fetchall()]
    if 'created_at' not in pi_columns:
        print("Adding created_at to product_images...")
        cursor.execute('ALTER TABLE product_images ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP')

    # 2. Orders
    cursor.execute("PRAGMA table_info(orders)")
    order_columns = [row[1] for row in cursor.fetchall()]
    if 'created_at' not in order_columns:
        print("Adding created_at to orders...")
        cursor.execute('ALTER TABLE orders ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP')

    # 3. Reviews (Standardize to buyer_id)
    cursor.execute("PRAGMA table_info(reviews)")
    review_columns = [row[1] for row in cursor.fetchall()]
    if 'buyer_id' not in review_columns:
        if 'user_id' in review_columns:
            print("Renaming user_id to buyer_id in reviews...")
            try:
                cursor.execute('ALTER TABLE reviews RENAME COLUMN user_id TO buyer_id')
            except sqlite3.OperationalError:
                cursor.execute('ALTER TABLE reviews ADD COLUMN buyer_id INTEGER')
                cursor.execute('UPDATE reviews SET buyer_id = user_id')
        else:
            print("Adding buyer_id to reviews...")
            cursor.execute('ALTER TABLE reviews ADD COLUMN buyer_id INTEGER DEFAULT 0')

    # 4. Notifications
    cursor.execute("PRAGMA table_info(notifications)")
    notif_columns = [row[1] for row in cursor.fetchall()]
    if 'created_at' not in notif_columns:
        print("Adding created_at to notifications...")
        cursor.execute('ALTER TABLE notifications ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP')
    if 'title' not in notif_columns:
        print("Adding title to notifications...")
        cursor.execute('ALTER TABLE notifications ADD COLUMN title TEXT DEFAULT "Notification"')
    
    # Fill NULLs
    print("Filling missing timestamps in notifications...")
    cursor.execute("UPDATE notifications SET created_at = CURRENT_TIMESTAMP WHERE created_at IS NULL")

    conn.commit()
    conn.close()
    print("Consolidated migration complete!")

if __name__ == "__main__":
    migrate()
