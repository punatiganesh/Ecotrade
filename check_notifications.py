import sqlite3

def check_notifications():
    conn = sqlite3.connect('c:/Users/punat/OneDrive/Desktop/EcoTrade/database.db')
    cursor = conn.cursor()
    
    print("Checking notifications table schema...")
    cursor.execute("PRAGMA table_info(notifications)")
    cols = cursor.fetchall()
    for col in cols:
        print(f"Column: {col[1]} ({col[2]})")
        
    print("\nChecking for NULL created_at values...")
    cursor.execute("SELECT COUNT(*) FROM notifications WHERE created_at IS NULL")
    count = cursor.fetchone()[0]
    print(f"Found {count} rows with NULL created_at.")
            
    conn.close()

if __name__ == "__main__":
    check_notifications()
