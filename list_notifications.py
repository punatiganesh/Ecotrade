import sqlite3

def list_notifications():
    conn = sqlite3.connect('c:/Users/punat/OneDrive/Desktop/EcoTrade/database.db')
    cursor = conn.cursor()
    
    print("Listing last 10 notifications:")
    cursor.execute("SELECT id, message, created_at FROM notifications ORDER BY id DESC LIMIT 10")
    rows = cursor.fetchall()
    for row in rows:
        print(f"ID: {row[0]}, Msg: {row[1][:20]}, CreatedAt: {row[2]} (Type: {type(row[2])})")
            
    conn.close()

if __name__ == "__main__":
    list_notifications()
