import sqlite3

def verify_migration():
    conn = sqlite3.connect('c:/Users/punat/OneDrive/Desktop/EcoTrade/database.db')
    cursor = conn.cursor()
    
    for table_name in ['product_images', 'orders']:
        print(f"Checking {table_name} table...")
        cursor.execute(f"PRAGMA table_info({table_name})")
        cols = cursor.fetchall()
        columns = [col[1] for col in cols]
        if 'created_at' in columns:
            print(f"  SUCCESS: created_at column found in {table_name}.")
        else:
            print(f"  FAILURE: created_at column NOT found in {table_name}!")
            
    conn.close()

if __name__ == "__main__":
    verify_migration()
