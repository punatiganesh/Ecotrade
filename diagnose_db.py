#!/usr/bin/env python3
"""
EcoTrade Database Diagnostic Tool
Checks database status and helps troubleshoot Buy Items display issues
"""

import sqlite3
import os

def check_database():
    """Check database status and display diagnostics"""
    
    db_path = 'database.db'
    
    # Check if database exists
    if not os.path.exists(db_path):
        print("❌ Database does not exist!")
        print("   → Run: python app.py (it will auto-create database)")
        return False
    
    print("✅ Database exists\n")
    
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Check tables exist
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        if not tables:
            print("❌ No tables found in database!")
            conn.close()
            return False
        
        print(f"✅ Database has {len(tables)} tables:")
        for table in tables:
            print(f"   - {table['name']}")
        
        # Check for products
        print("\n" + "="*50)
        print("PRODUCTS CHECK")
        print("="*50)
        
        cursor.execute("SELECT COUNT(*) as count FROM products")
        total_products = cursor.fetchone()['count']
        print(f"Total products: {total_products}")
        
        if total_products == 0:
            print("⚠️  No products in database!")
            print("   → Seller needs to list products via 'Sell Item' page")
        else:
            # Check available products
            cursor.execute("SELECT COUNT(*) as count FROM products WHERE status = 'available'")
            available = cursor.fetchone()['count']
            print(f"Available (status='available'): {available}")
            
            # Check sold products
            cursor.execute("SELECT COUNT(*) as count FROM products WHERE status = 'sold'")
            sold = cursor.fetchone()['count']
            print(f"Sold (status='sold'): {sold}")
            
            # List all products
            print("\nAll Products:")
            cursor.execute("SELECT id, name, price, status, user_id FROM products ORDER BY created_at DESC")
            products = cursor.fetchall()
            
            for p in products:
                print(f"  [{p['id']}] {p['name']} - ₹{p['price']} (status: {p['status']}, seller_id: {p['user_id']})")
            
            # Check users
            print("\n" + "="*50)
            print("USERS CHECK")
            print("="*50)
            cursor.execute("SELECT COUNT(*) as count FROM users")
            total_users = cursor.fetchone()['count']
            print(f"Total users: {total_users}")
            
            cursor.execute("SELECT id, username, email FROM users")
            users = cursor.fetchall()
            for u in users:
                print(f"  [{u['id']}] {u['username']} ({u['email']})")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Error reading database: {str(e)}")
        return False

if __name__ == '__main__':
    print("🔍 EcoTrade Database Diagnostic\n")
    check_database()
    print("\n" + "="*50)
    print("TROUBLESHOOTING GUIDE")
    print("="*50)
    print("""
If Buy Items page shows "No items available":

1. ✅ Ensure you're logged in
   → Products are filtered to exclude your own items

2. ✅ Check if products are listed
   → Login as a SELLER account
   → Go to "Sell Item"
   → Create a product
   → It will appear for OTHER users

3. ✅ Verify product status
   → Products must have status = 'available'
   → Run this diagnostic to check

4. ✅ Try different user accounts
   → Login as different user
   → Check if products from other sellers appear

5. ✅ Clear database and restart
   → Delete database.db
   → Run: python app.py
   → Creates fresh database
   → Re-login and list products
    """)
