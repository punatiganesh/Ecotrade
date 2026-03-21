#!/usr/bin/env python3
"""
EcoTrade Setup Script
Helps with initial configuration and admin account creation
"""

import sqlite3
import os
import sys
from werkzeug.security import generate_password_hash

def create_admin_account():
    """Create admin account interactively"""
    print("\n" + "="*50)
    print("EcoTrade Admin Account Setup")
    print("="*50 + "\n")
    
    # Check if database exists
    if not os.path.exists('database.db'):
        print("ERROR: database.db not found. Please run the application first.")
        sys.exit(1)
    
    username = input("Enter username for admin account: ").strip()
    email = input("Enter email for admin account: ").strip()
    password = input("Enter password (min 6 characters): ").strip()
    location = input("Enter location (optional, press Enter to skip): ").strip()
    
    # Validate input
    if not username or not email or not password:
        print("ERROR: Username, email, and password are required.")
        sys.exit(1)
    
    if len(password) < 6:
        print("ERROR: Password must be at least 6 characters.")
        sys.exit(1)
    
    if '@' not in email:
        print("ERROR: Invalid email address.")
        sys.exit(1)
    
    try:
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        
        # Check if user already exists
        cursor.execute('SELECT id FROM users WHERE username = ? OR email = ?', (username, email))
        if cursor.fetchone():
            print("ERROR: Username or email already exists.")
            conn.close()
            sys.exit(1)
        
        # Create admin user
        hashed_password = generate_password_hash(password)
        cursor.execute('''
            INSERT INTO users (username, email, password, location, is_admin)
            VALUES (?, ?, ?, ?, ?)
        ''', (username, email, hashed_password, location or None, 1))
        
        conn.commit()
        conn.close()
        
        print("\n" + "="*50)
        print("✓ Admin account created successfully!")
        print("="*50)
        print(f"\nAdmin Details:")
        print(f"  Username: {username}")
        print(f"  Email: {email}")
        print(f"  Location: {location or 'Not specified'}")
        print(f"\nYou can now login with these credentials.")
        print(f"Access admin panel after login from Account → Admin Panel")
        
    except Exception as e:
        print(f"ERROR: {str(e)}")
        sys.exit(1)

def make_existing_user_admin():
    """Convert existing user to admin"""
    print("\n" + "="*50)
    print("Make Existing User Admin")
    print("="*50 + "\n")
    
    if not os.path.exists('database.db'):
        print("ERROR: database.db not found.")
        sys.exit(1)
    
    # List all users
    try:
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        
        cursor.execute('SELECT id, username, email, is_admin FROM users ORDER BY created_at DESC')
        users = cursor.fetchall()
        
        if not users:
            print("No users found in database.")
            conn.close()
            sys.exit(1)
        
        print("Available users:\n")
        for user in users:
            is_admin = "✓ ADMIN" if user[3] else "User"
            print(f"  [{user[0]}] {user[1]} ({user[2]}) - {is_admin}")
        
        user_id = input("\nEnter user ID to make admin: ").strip()
        
        try:
            user_id = int(user_id)
        except ValueError:
            print("ERROR: Invalid user ID.")
            conn.close()
            sys.exit(1)
        
        cursor.execute('UPDATE users SET is_admin = 1 WHERE id = ?', (user_id,))
        conn.commit()
        
        # Get updated user info
        cursor.execute('SELECT username FROM users WHERE id = ?', (user_id,))
        result = cursor.fetchone()
        
        if result:
            print(f"\n✓ User '{result[0]}' is now an admin!")
        else:
            print("User not found.")
        
        conn.close()
        
    except Exception as e:
        print(f"ERROR: {str(e)}")
        sys.exit(1)

def remove_admin_privileges():
    """Remove admin privileges from a user"""
    print("\n" + "="*50)
    print("Remove Admin Privileges")
    print("="*50 + "\n")
    
    if not os.path.exists('database.db'):
        print("ERROR: database.db not found.")
        sys.exit(1)
    
    try:
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        
        cursor.execute('SELECT id, username, email FROM users WHERE is_admin = 1')
        admins = cursor.fetchall()
        
        if not admins:
            print("No admin users found.")
            conn.close()
            sys.exit(1)
        
        print("Current admins:\n")
        for admin in admins:
            print(f"  [{admin[0]}] {admin[1]} ({admin[2]})")
        
        user_id = input("\nEnter admin ID to revoke privileges: ").strip()
        
        try:
            user_id = int(user_id)
        except ValueError:
            print("ERROR: Invalid user ID.")
            conn.close()
            sys.exit(1)
        
        cursor.execute('UPDATE users SET is_admin = 0 WHERE id = ?', (user_id,))
        conn.commit()
        
        # Get updated user info
        cursor.execute('SELECT username FROM users WHERE id = ?', (user_id,))
        result = cursor.fetchone()
        
        if result:
            print(f"\n✓ Admin privileges removed from '{result[0]}'")
        else:
            print("User not found.")
        
        conn.close()
        
    except Exception as e:
        print(f"ERROR: {str(e)}")
        sys.exit(1)

def main():
    print("\n" + "="*50)
    print("EcoTrade Setup & Admin Management")
    print("="*50)
    print("\nOptions:")
    print("  1. Create new admin account")
    print("  2. Make existing user admin")
    print("  3. Remove admin privileges")
    print("  4. Exit")
    
    choice = input("\nSelect an option (1-4): ").strip()
    
    if choice == '1':
        create_admin_account()
    elif choice == '2':
        make_existing_user_admin()
    elif choice == '3':
        remove_admin_privileges()
    elif choice == '4':
        print("Goodbye!")
        sys.exit(0)
    else:
        print("Invalid option. Please try again.")

if __name__ == '__main__':
    main()
