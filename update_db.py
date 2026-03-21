import sqlite3

def run():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    # Remove old products
    print("Deleting all products...")
    cursor.execute("DELETE FROM products")
    
    # Check if is_featured column exists
    cursor.execute("PRAGMA table_info(products)")
    columns = [info[1] for info in cursor.fetchall()]
    
    if 'is_featured' not in columns:
        print("Adding is_featured column...")
        cursor.execute("ALTER TABLE products ADD COLUMN is_featured INTEGER DEFAULT 0")
        
    conn.commit()
    conn.close()
    print("Database updated!")

if __name__ == "__main__":
    run()
