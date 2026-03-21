#!/usr/bin/env python3
"""Check messages in database"""
import sqlite3

conn = sqlite3.connect('database.db')
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

# Check messages table
print("=== MESSAGES TABLE ===")
cursor.execute("SELECT * FROM messages")
messages = cursor.fetchall()

if messages:
    print(f"Total messages: {len(messages)}")
    for m in messages:
        print(f"  ID:{m['id']} sender_id:{m['sender_id']} receiver_id:{m['receiver_id']} product_id:{m['product_id']} msg:{m['message_text'][:30]}")
else:
    print("No messages in database")

# Check notifications table
print("\n=== NOTIFICATIONS TABLE ===")
cursor.execute("SELECT * FROM notifications")
notifs = cursor.fetchall()

if notifs:
    print(f"Total notifications: {len(notifs)}")
    for n in notifs:
        print(f"  ID:{n['id']} user_id:{n['user_id']} title:{n['title']} msg:{n['message'][:40]} is_read:{n['is_read']}")
else:
    print("No notifications in database")

conn.close()

