# EcoTrade v2.1 - QUICK START TESTING GUIDE

## Automatic Product Notifications & Smart Notification Bell

---

## 🚀 Get Started (5 Minutes)

### Step 1: Start the Application

```bash
cd c:\Users\punat\OneDrive\Desktop\EcoTrade
python app.py
```

Visit: **http://localhost:5000**

---

## 👥 Test User Accounts

Create two accounts to test the full flow:

### Account 1: SELLER

```
Username: seller_john
Email: seller@test.com
Password: test123
Location: Mumbai
```

### Account 2: BUYER

```
Username: buyer_sarah
Email: buyer@test.com
Password: test123
Location: Delhi
```

---

## 🧪 Feature Testing Scenarios

### Scenario 1: Product Listing & Automatic Notifications

**📝 Steps:**

1. **Login as SELLER (seller_john)**
   - Click "Sell Item" in navbar
   - Fill the form:
     - Product Name: "Used Math Book"
     - Description: "Excellent condition, NCERT Class 12"
     - Price: ₹150
     - Category: Books
     - Location: Mumbai
     - Upload image
   - Click "List Product"
   - ✅ Should see: "Product added successfully!"

2. **Switch to BUYER (buyer_sarah)**
   - Logout from seller account
   - Login as buyer_sarah
   - ✅ Check notification bell - should show "1" (red badge)
   - Click notification bell
   - ✅ Should see dropdown with:
     - Title: "New Product Listed"
     - Message: "A new item has been added to the marketplace: Used Math Book"
     - Product image thumbnail (if uploaded)

---

### Scenario 2: Buy Items Page & Product Discovery

**📝 Steps:**

1. **Still logged in as BUYER**
   - Click "Buy Items" in navbar
   - ✅ Should see the "Used Math Book" product in the grid
   - ✅ Seller's own products (if logged as seller) should NOT appear

2. **Test Filtering**
   - Filter by Category: "Books"
   - ✅ Should show the book
   - Filter by Location: "Mumbai"
   - ✅ Should show the book
   - Set Price range: ₹100-₹200
   - ✅ Should show the book

3. **Test Sorting**
   - Sort by "Price: Low to High"
   - ✅ Should show book at bottom (lowest price items first)

---

### Scenario 3: Add to Cart

**📝 Steps:**

1. **On Buy Items page**
   - Find the "Used Math Book"
   - Click "Cart" button (green button on card)
   - ✅ Should see: "Product added to cart!"
   - ✅ Notification bell should update

2. **View Cart**
   - Click "Cart" in navbar
   - ✅ Should see "Used Math Book" with:
     - Quantity: 1
     - Price: ₹150
     - Total: ₹150
   - Try adding quantity
   - ✅ Total should update

---

### Scenario 4: Wishlist

**📝 Steps:**

1. **On Buy Items page**
   - Click "Wishlist" button (heart) on product card
   - ✅ Should see: "Added to wishlist!"
   - Click heart again
   - ✅ Should see: "Removed from wishlist!"

2. **View Wishlist**
   - Click "Wishlist" in navbar
   - ✅ Should see wishlist items

---

### Scenario 5: Security - Prevent Self-Adding

**📝 Steps:**

1. **Login as SELLER**
   - Go to "Buy Items"
   - ✅ Should NOT see your own "Used Math Book" product
   - (If you see it, there's a bug)

2. **If you somehow access the URL directly**
   - Try: `POST /add-to-cart/{seller's_product_id}`
   - ✅ Should get error: "You cannot add your own products to cart"

---

### Scenario 6: Notification Bell Features

**📝 Steps:**

1. **Bell Icon Overview**
   - Logged-in state shows: 🔔 with numeric badge
   - Unread notifications have red badge showing count
   - Click to see dropdown

2. **Dropdown Features**
   - Shows up to 8 most recent notifications
   - Each notification shows:
     - Title (e.g., "New Product Listed")
     - Message
     - Product image thumbnail
     - Timestamp
   - Unread notifications have light background
   - "View All Notifications" link at bottom

3. **Auto-Refresh**
   - Notifications update every 30 seconds
   - Click dropdown again → fetches fresh notifications

---

### Scenario 7: Multiple Sellers & Notifications

**📝 Steps:**

1. **Create Third Account: SELLER 2**
   - Username: seller_raj
   - Email: seller2@test.com
   - Password: test123

2. **Switch between accounts**
   - Login as seller_john → List product "Old Novel"
   - Switch to seller_raj → Verify notification for "Old Novel" appears
   - Switch to buyer_sarah → Verify BOTH products in notifications

3. **Check Buy Items**
   - As buyer_sarah: Should see BOTH products
   - As seller_john: Should NOT see your products, but CAN see seller_raj's products

---

## 🔐 Security Verification

### Test 1: SQL Injection Prevention

- Try entering: `" OR "1"="1"` in search box
- ✅ Should treat as literal text, not execute SQL

### Test 2: Login Requirements

- Logout
- Try to access: `/add-to-cart/1`
- ✅ Should redirect to login

### Test 3: User Ownership

- Add product as seller
- Try to edit/delete as buyer
- ✅ Should get "Unauthorized" error

---

## 📊 Expected Behavior Summary

| Action                        | Expected Result              | Status |
| ----------------------------- | ---------------------------- | ------ |
| Seller lists product          | Appears in Buy Items         | ✅     |
| Product listed                | All buyers notified          | ✅     |
| Notification bell shows count | Shows unread count           | ✅     |
| Click bell                    | Dropdown shows notifications | ✅     |
| Buyer searches                | Seller's products hidden     | ✅     |
| Add own product to cart       | Error message                | ✅     |
| Not logged in → cart          | Redirects to login           | ✅     |
| Add to cart                   | Creates order                | ✅     |
| Add to wishlist               | Saves item                   | ✅     |

---

## 🐛 Troubleshooting

### Problem: Notification bell not showing count

- **Fix:** Refresh browser (F5)
- **Check:** Are you logged in?
- **Verify:** Database has notifications for your user

### Problem: Products showing when shouldn't

- **Fix:** You might be looking at data from cache
- **Check:** Logout completely, clear cookies, login again

### Problem: Can add own product to cart

- **Fix:** This shouldn't happen - report the bug!
- **Check:** Make sure you're testing with different accounts

### Problem: Notification dropdown empty

- **Cause:** No new products listed yet
- **Fix:** Have a seller list a product
- **Verify:** Refresh page after listing

### Problem: Database errors

- **Fix:** Delete `database.db` file and restart app
- **Result:** App will auto-create fresh database

---

## 📈 Performance Testing

### Monitor Notification Load

- Open browser DevTools (F12)
- Go to Network tab
- Click notification bell
- ✅ `/api/notifications` should respond in <500ms

### Check Database

- Notifications table should grow as products are listed
- Run: `SELECT COUNT(*) FROM notifications;` (if using SQLite CLI)

---

## ✅ Final Checklist

Before declaring the upgrade complete, verify:

- [ ] Product listing creates notifications
- [ ] Notification bell shows in navbar
- [ ] Dropdown displays notifications
- [ ] Buy Items excludes seller's products
- [ ] Can add to cart
- [ ] Cannot add own products
- [ ] Wishlist works
- [ ] Security checks prevent self-purchase
- [ ] All routes accessible (HTTP 200/302)
- [ ] No JavaScript errors in console

---

## 📱 Mobile Testing

The interface is fully responsive:

- [ ] Notification bell responsive on mobile
- [ ] Buy Items grid adapts to screen size
- [ ] Dropdowns work on mobile
- [ ] Forms fill properly on mobile

---

## 🚀 Deployment Ready?

When all tests pass:

1. ✅ All features working
2. ✅ No console errors
3. ✅ Database stable
4. ✅ Security verified
5. → **READY FOR PRODUCTION**

**Command to run:**

```bash
python app.py
```

---

## 📞 Common Commands

```bash
# Start application
python app.py

# Check Python syntax
python -m py_compile app.py

# Create admin user
python app.py create-admin admin admin@test.com password123

# Clear database (WARNING: deletes all data)
rm database.db
python app.py  # Restarts with fresh DB

# Install dependencies
pip install -r requirements.txt
```

---

## 📚 Documentation

- **Main Features:** `ECOTRADE_UPGRADE_MARCH_2026_FEATURES.md`
- **Existing Docs:** `README.md`, `QUICK_START.md`
- **API Routes:** See `app.py` route definitions
- **Database Schema:** See `app.py` init_db() function

---

**Happy Testing! 🎉**

Last Updated: March 10, 2026
