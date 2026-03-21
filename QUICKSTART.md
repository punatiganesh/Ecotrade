# EcoTrade - Quick Start Guide

Get your sustainable marketplace up and running in minutes!

## 🚀 5-Minute Setup

### Step 1: Install Dependencies (1 min)

```bash
pip install -r requirements.txt
```

### Step 2: Setup Environment (1 min)

```bash
cp .env.example .env
# Edit .env and add your Razorpay keys from https://razorpay.com
```

### Step 3: Create Admin Account (2 min)

```bash
python setup.py
# Follow the prompts to create your admin account
```

### Step 4: Run Application (1 min)

```bash
python app.py
```

**Done!** Open http://127.0.0.1:5000

---

## 📱 Test the Application

### 1. Create Buyer Account

- Click "Sign Up"
- Enter credentials
- Click "Sign Up" button

### 2. Create Seller Account (New User)

- Repeat signup process with different username
- Subscribe to a plan at `/subscription`
- After payment, you can list products

### 3. Test Payment

Use Razorpay test card:

```
Card: 4111 1111 1111 1111
Expiry: Any future date
CVV: Any 3 digits
```

### 4. List Products

1. Login as seller
2. Click "Sell Item" in navbar
3. Upload product with up to 5 images
4. Click "List Product"

### 5. Buy Products (Buyer)

1. Login as buyer
2. Find a product
3. Click "Buy Now"
4. Complete payment at Razorpay
5. Order created!

### 6. Manage Orders (Seller)

1. Go to "Seller Orders"
2. View incoming orders
3. Click "Approve" after payment

### 7. Access Admin Panel

1. Login with admin account (from step 3)
2. Go to Account dropdown
3. Click "Admin Panel"
4. View dashboards

---

## 🎯 Key Features to Try

### Buyers

- ✅ Browse by category
- ✅ Search products
- ✅ View ratings/reviews
- ✅ Add to wishlist (❤️)
- ✅ Chat with seller
- ✅ Write review after purchase
- ✅ View notifications 🔔

### Sellers

- ✅ Upload multiple images
- ✅ Manage subscriptions
- ✅ View purchase requests
- ✅ Approve/reject orders
- ✅ Chat with buyers
- ✅ Monitor sales

### Admins

- ✅ View platform stats
- ✅ Manage users
- ✅ Moderate products
- ✅ Monitor orders
- ✅ Track subscriptions

---

## 🔑 Razorpay Setup

1. Go to https://razorpay.com
2. Sign up (free account)
3. Go to Dashboard → Settings → API Keys
4. Copy Key ID and Key Secret
5. Paste in `.env` file

**Test Mode Ready**: Use test card above (won't charge)

---

## 📂 Project Structure

```
app.py              - Main application (2000+ lines)
requirements.txt    - Python dependencies
database.db         - SQLite database (auto-created)
.env                - Your config (create from .env.example)
setup.py            - Admin account setup

templates/          - 20+ HTML pages
├── Buyer pages: wishlist, my_orders, chat, review
├── Seller pages: dashboard, add_product, seller_orders
├── Admin pages: admin_dashboard, admin_users, etc
└── Common: base, index, productdetails, payment

static/
├── css/style.css   - Styling (Bootstrap 5)
└── uploads/        - Product images
```

---

## 🛠️ Common Tasks

### Create Admin User

```bash
python setup.py
# Choose option 1: Create new admin account
```

### Make Existing User Admin

```bash
python setup.py
# Choose option 2: Make existing user admin
```

### Reset Database

```bash
rm database.db
python app.py  # Creates fresh database
```

### Change Port

Edit the last line in `app.py`:

```python
app.run(debug=True, port=5001)  # Use 5001 instead of 5000
```

---

## 📚 Documentation Files

- **README.md** - Main documentation
- **FEATURES.md** - All features explained
- **IMPLEMENTATION_SUMMARY.md** - What was built
- **INSTALLATION.md** - Detailed setup
- **ADMIN_SETUP.md** - Admin guide
- **PAYMENT_GUIDE.md** - Payment details

---

## ⚠️ Important Notes

1. **Never commit `.env`** to version control
2. **Use test Razorpay keys** for development
3. **Change SECRET_KEY** in `.env` for production
4. **Backup database.db** regularly
5. **Check file permissions** on uploads folder

---

## 🐛 Troubleshooting

### Port Already in Use

```bash
# Change port in app.py last line
app.run(debug=True, port=5001)
```

### Images Not Showing

- Check `/static/uploads/` folder exists
- Verify file extensions: .png, .jpg, .jpeg, .gif

### Payment Not Working

- Check `.env` has correct Razorpay keys
- Use test card: 4111 1111 1111 1111
- Check internet connection

### Admin Dropdown Missing

- Make sure you have admin account
- Verify is_admin=1 in database
- Logout and login again

---

## 📊 Test Data

After setup, you have:

- Empty user database
- Empty product database
- No orders

**Add test data by**:

1. Sign up as sellers and buyers
2. Create products
3. List products and purchase

---

## 🚨 Security Checklist

Before going live:

- [ ] Update SECRET_KEY in .env
- [ ] Use production Razorpay keys
- [ ] Enable HTTPS
- [ ] Set FLASK_ENV=production
- [ ] Use Gunicorn instead of Flask dev server
- [ ] Backup database regularly
- [ ] Hide .env file

---

## 📞 Quick Links

- **Razorpay**: https://razorpay.com
- **Flask Docs**: https://flask.palletsprojects.com
- **Bootstrap**: https://getbootstrap.com
- **SQLite**: https://www.sqlite.org

---

## ✅ Verification Checklist

After startup, verify:

- [ ] Homepage loads (http://127.0.0.1:5000)
- [ ] Can sign up at /signup
- [ ] Can log in
- [ ] Navbar shows logged-in user
- [ ] Can find products at /
- [ ] Can search products at /search
- [ ] Can view product details
- [ ] Can add to wishlist
- [ ] Can access subscription page (logged in)
- [ ] Admin page works (logged in as admin)
- [ ] Chat works (have 2 accounts)
- [ ] Payment page loads (click Buy Now)

All checks pass? **You're ready to go!** 🎉

---

## 🎯 Next Steps

1. **Customize**: Edit CSS in `static/css/style.css`
2. **Add features**: Extend `app.py` with new routes
3. **Deploy**: Follow INSTALLATION.md for production
4. **Scale**: Add caching, optimize database queries

---

**Happy selling! Your marketplace is live!** 🌿
