# EcoTrade - Quick Start Guide

## What's New?

Your EcoTrade application now includes:
✅ **Subscription Plans** - Users must subscribe to list products  
✅ **Buyer Order System** - "Buy Now" buttons on all product listings  
✅ **Seller Dashboard** - Manage incoming purchase requests  
✅ **Payment Integration** - Razorpay for secure payments  
✅ **Order Tracking** - Complete order lifecycle management

## Getting Started (5 minutes)

### Step 1: Install Dependencies

```bash
cd "c:\Users\punat\OneDrive\Desktop\EcoTrade"
pip install -r requirements.txt
```

### Step 2: Set Up Razorpay Keys

1. Open `.env` file
2. Get your keys from https://dashboard.razorpay.com/
3. Update:
   ```
   RAZORPAY_KEY_ID=your_key_here
   RAZORPAY_KEY_SECRET=your_secret_here
   ```

### Step 3: Run the Application

```bash
python app.py
```

App will start at: **http://127.0.0.1:5000**

## Using the New Features

### As a Seller

1. **Sign Up** → Create account
2. **Subscribe** → Go to Account → Subscription → Choose plan (₹99 or ₹299)
3. **Pay** → Complete payment with test card (4111 1111 1111 1111)
4. **List Products** → Dashboard → List New Product
5. **Manage Orders** → Account → Seller Orders
6. **Approve Requests** → Click "Approve" button (only for paid orders)

### As a Buyer

1. **Sign Up** → Create account (NO subscription needed!)
2. **Browse** → Home page or search products
3. **Buy** → Click "Buy Now" button
4. **Pay** → Complete payment
5. **Track** → Account → My Orders

## Test Credentials

**Razorpay Sandbox (for testing):**

- Card: 4111 1111 1111 1111
- Expiry: Any future date (e.g., 12/25)
- CVV: Any 3 digits (e.g., 123)

## Page Locations

| Feature            | URL                      | Who Accesses                 |
| ------------------ | ------------------------ | ---------------------------- |
| Subscription Plans | `/subscription`          | Sellers                      |
| My Orders          | `/my-orders`             | Buyers                       |
| Seller Orders      | `/seller-orders`         | Sellers                      |
| Dashboard          | `/dashboard`             | Sellers                      |
| Add Product        | `/add-product`           | Sellers (needs subscription) |
| Payment            | `/initiate-payment/<id>` | Buyers                       |

## Important Notes

⚠️ **Subscription Required** - Sellers MUST subscribe before listing products  
⚠️ **Payment on Purchase** - Buyers must complete payment immediately  
⚠️ **Approval After Payment** - Sellers can only approve paid orders

## Troubleshooting

**"Need subscription to list products?"**
→ Go to Account → Subscription → Choose a plan

**"Payment failed?"**
→ Try the "Try Again" button, use correct test card

**"Can't see My Orders?"**
→ Log in first, then go to Account dropdown

**App won't start?**
→ Check `.env` file exists and Python 3.7+ is installed

## File Structure

```
EcoTrade/
├── app.py                    # Main Flask application
├── database.db              # SQLite database (auto-created)
├── requirements.txt         # Python dependencies
├── .env                     # Configuration (API keys)
├── static/
│   ├── css/style.css       # Styling
│   └── uploads/            # Product images
└── templates/
    ├── base.html           # Base template
    ├── subscription.html   # NEW: Plans page
    ├── payment.html        # Payment processing
    ├── my_orders.html      # NEW: Buyer orders
    ├── seller_orders.html  # NEW: Seller orders
    └── ... (other templates)
```

## Database Tables

Four main tables are used:

1. **users** - User accounts
2. **products** - Listed products
3. **orders** - Purchase requests
4. **subscriptions** - Seller plans

(Auto-created on first run)

## Features Summary

### Subscriptions

- Basic: ₹99/month, 5 listings
- Premium: ₹299/month, unlimited listings
- 30-day expiry + renewal reminder

### Orders

- Status tracking: pending → approved → completed
- Payment tracking: pending → completed/failed
- Seller approval system
- Buyer notification system

### Payments

- Razorpay integration
- Signature verification
- Success/failure pages
- Retry mechanism

## Next Steps

1. ✅ Start the app
2. ✅ Create a seller account
3. ✅ Subscribe to a plan
4. ✅ List a test product
5. ✅ Create buyer account
6. ✅ Purchase the product
7. ✅ Test seller approval

## Support

Need help?

- Check UPGRADE_GUIDE.md for detailed documentation
- Visit Razorpay docs: https://razorpay.com/docs/
- Check Flask docs: https://flask.palletsprojects.com/

---

**Ready to go!** The app is fully functional with all new features. Happy selling! 🌱
