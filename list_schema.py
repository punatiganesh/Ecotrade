import sqlite3

def list_schema():
    conn = sqlite3.connect('c:/Users/punat/OneDrive/Desktop/EcoTrade/database.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    
    for table in sorted(tables):
        print(f"--- Table: {table} ---")
        cursor.execute(f"PRAGMA table_info({table})")
        for col in cursor.fetchall():
            print(f"  {col[1]} ({col[2]})")
            
    conn.close()

if __name__ == "__main__":
    list_schema()
