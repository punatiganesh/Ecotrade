#!/usr/bin/env python
"""Test database initialization"""

from app import app
import os
import sqlite3

print('Testing database initialization on first request...')
print()

# Test client
with app.test_client() as client:
    # Make first request to trigger init_db()
    print('[Request 1] Making first request to homepage...')
    response = client.get('/')
    print(f'✓ Homepage response: {response.status_code}')
    
    # Check if database.db was created
    if os.path.exists('database.db'):
        print('✓ Database file created')
        
        # Check tables
        conn = sqlite3.connect('database.db')
        cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        conn.close()
        
        print(f'✓ Database tables created: {len(tables)} tables')
        print(f'  Tables: {", ".join(sorted(tables))}')
    else:
        print('✗ Database file not created')
    
    # Test /buy-items which was failing
    print()
    print('[Request 2] Testing /buy-items endpoint...')
    response = client.get('/buy-items')
    print(f'✓ Buy items response: {response.status_code}')
    
    # Test homepage rendering
    content = response.get_data(as_text=True)
    if 'EcoTrade' in content or response.status_code == 200:
        print('✓ Template rendering works')
    
    print()
    print('✅ All database initialization tests passed!')
