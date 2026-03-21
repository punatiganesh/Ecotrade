import sqlite3

conn = sqlite3.connect('database.db')
cursor = conn.cursor()

# Check if messages table exists
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='messages'")
result = cursor.fetchone()

if result:
    # Get table schema
    cursor.execute("PRAGMA table_info(messages)")
    columns = cursor.fetchall()
    print("✓ Messages table exists with columns:")
    for col in columns:
        print(f"  - {col[1]} ({col[2]})")
    print("\n✓ Database is properly initialized for chat feature!")
else:
    print("✗ Messages table NOT found")

conn.close()
