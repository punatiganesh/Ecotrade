import sqlite3
import os

def check_messages():
    db_path = 'c:/Users/punat/OneDrive/Desktop/EcoTrade/database.db'
    if not os.path.exists(db_path):
        print(f"Database not found at {db_path}")
        return
        
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    print("--- Messages Table Info ---")
    cursor.execute("PRAGMA table_info(messages)")
    for col in cursor.fetchall():
        print(f"{col['name']} ({col['type']}) - NotNull: {col['notnull']}, Default: {col['dflt_value']}")
        
    print("\n--- Last 5 Messages ---")
    cursor.execute("SELECT * FROM messages ORDER BY id DESC LIMIT 5")
    for row in cursor.fetchall():
        print(dict(row))
            
    conn.close()

if __name__ == "__main__":
    check_messages()
