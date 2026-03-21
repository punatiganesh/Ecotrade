import sqlite3
import os

def migrate():
    db_path = 'database.db'
    if not os.path.exists(db_path):
        print(f"Database not found at {db_path}")
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    print("Checking reviews table...")
    cursor.execute("PRAGMA table_info(reviews)")
    cols = [row[1] for row in cursor.fetchall()]
    
    if 'buyer_id' not in cols:
        if 'user_id' in cols:
            print("Renaming user_id to buyer_id in reviews table...")
            # SQLite 3.25.0+ supports RENAME COLUMN
            try:
                cursor.execute('ALTER TABLE reviews RENAME COLUMN user_id TO buyer_id')
                print("Rename successful.")
            except sqlite3.OperationalError:
                print("Rename failed (likely old SQLite). Fallback to manual migration...")
                # Manual migration for very old SQLite versions if needed
                cursor.execute('ALTER TABLE reviews ADD COLUMN buyer_id INTEGER')
                cursor.execute('UPDATE reviews SET buyer_id = user_id')
                print("Manual copy successful.")
        else:
            print("Adding buyer_id to reviews table...")
            cursor.execute('ALTER TABLE reviews ADD COLUMN buyer_id INTEGER DEFAULT 0')
    else:
        print("buyer_id already exists in reviews.")

    conn.commit()
    conn.close()
    print("Migration complete!")

if __name__ == "__main__":
    migrate()
