#!/usr/bin/env python3
"""
EcoTrade Test Setup - Creates test users for easy feature testing
"""

import subprocess
import sys

def create_test_users():
    """Create test users for demonstration"""
    
    print("="*60)
    print("🧪 EcoTrade Test Setup")
    print("="*60)
    print()
    
    users = [
        ("seller1", "seller1@test.com", "pass123", "Mumbai"),
        ("seller2", "seller2@test.com", "pass123", "Delhi"),
        ("buyer1", "buyer1@test.com", "pass123", "Bangalore"),
        ("buyer2", "buyer2@test.com", "pass123", "Chennai"),
    ]
    
    print("Creating test accounts...\n")
    
    for username, email, password, location in users:
        try:
            result = subprocess.run(
                ["python", "app.py", "create-admin", username, email, password, location],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                print(f"✅ {username:15} ({email:25}) - {location}")
            else:
                if "already exists" in result.stderr:
                    print(f"⚠️  {username:15} (already exists)")
                else:
                    print(f"❌ {username:15} - {result.stderr}")
        except Exception as e:
            print(f"❌ Error creating {username}: {str(e)}")
    
    print()
    print("="*60)
    print("✅ Test Setup Complete!")
    print("="*60)
    print()
    print("📝 TEST ACCOUNT CREDENTIALS:")
    print()
    print("SELLERS:")
    print("  1. Username: seller1  | Password: pass123 | Email: seller1@test.com")
    print("  2. Username: seller2  | Password: pass123 | Email: seller2@test.com")
    print()
    print("BUYERS:")
    print("  1. Username: buyer1   | Password: pass123 | Email: buyer1@test.com")
    print("  2. Username: buyer2   | Password: pass123 | Email: buyer2@test.com")
    print()
    print("="*60)
    print("🚀 NEXT STEPS:")
    print("="*60)
    print()
    print("1. Start the app:")
    print("   python app.py")
    print()
    print("2. Open browser:")
    print("   http://localhost:5000")
    print()
    print("3. Test the flow:")
    print("   A) Login as seller1 → Sell Item → List a product")
    print("   B) Logout → Login as buyer1 → Go to Buy Items")
    print("   C) You should see the product from seller1")
    print("   D) Click notification bell → See 'New Product Listed'")
    print("   E) Add to cart → See notification update")
    print()
    print("="*60)

if __name__ == "__main__":
    try:
        create_test_users()
    except KeyboardInterrupt:
        print("\n\n❌ Cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        sys.exit(1)
