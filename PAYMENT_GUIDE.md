# EcoTrade - Complete Payment Integration Guide

## 🎉 What's New

Your EcoTrade marketplace now has **secure online payments** powered by **Razorpay**!

Buyers can now purchase items securely, and sellers get instant payment confirmation before they approve orders.

## 🚀 Quick Start

### 1. Get Razorpay API Keys

- Go to https://dashboard.razorpay.com/
- Sign up for a free account (test mode available)
- Navigate to Settings → API Keys
- Copy your **Key ID** and **Key Secret**

### 2. Configure Environment

Edit `.env` file with your keys:

```
RAZORPAY_KEY_ID=rzp_test_xxxxxxxxxx
RAZORPAY_KEY_SECRET=your_secret_key_here
FLASK_ENV=development
SECRET_KEY=your_flask_secret_key_here
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run Application

```bash
python app.py
```

Open http://127.0.0.1:5000 in your browser.

## 💳 Payment Flow

### For Buyers

1. **Browse Products** → Click "Buy Now" on any product
2. **Review Order** → Confirm product & price
3. **Pay Securely** → Enter payment details on Razorpay gateway
4. **View Confirmation** → See payment success page with order details
5. **Track Order** → Monitor status in "My Orders" dashboard

### For Sellers

1. **View Orders** → Check "Seller Orders" for incoming requests
2. **Check Payment** → Verify buyer has paid (Payment Status = "Paid")
3. **Approve/Reject** → Only approve if payment received
4. **Contact Buyer** → Email address available for delivery coordination

## 📊 Status Badges

### Payment Status

- 🟡 **Pending Payment** - Buyer hasn't completed payment
- 🟢 **Paid** - Payment successfully received and verified
- 🔴 **Payment Failed** - Payment couldn't be processed

### Order Status

- 🔵 **Waiting for Approval** - Seller reviewing the order
- 🟢 **Approved** - Seller approved, ready for transfer
- 🔴 **Rejected** - Seller declined the order

## 🔐 Security Features

✅ **HMAC-SHA256 Signature Verification** - Every payment verified against Razorpay
✅ **API Keys Secured** - Stored in .env, never exposed
✅ **Authorization Checks** - Only authorized users can view/modify orders
✅ **PCI Compliance** - Razorpay handles card data securely
✅ **No Card Details Stored** - Cards never touch your server

## 📱 API Routes Reference

### User Routes

- `GET /` - Homepage with product listings
- `POST /signup` - Register new account
- `POST /login` - Login to account
- `GET /logout` - Logout

### Product Routes

- `GET /product/<id>` - View product details
- `GET /category/<name>` - Browse by category
- `GET /search` - Search products
- `POST /add-product` - Create new listing
- `GET/POST /edit-product/<id>` - Edit listing
- `POST /delete-product/<id>` - Remove listing

### Payment Routes

- `GET/POST /initiate-payment/<product_id>` - Start checkout
- `POST /verify-payment` - Process payment verification
- `GET /payment-success/<order_id>` - Success confirmation
- `GET /payment-failure/<order_id>` - Failure handling

### Order Routes

- `GET /my-orders` - Buyer's purchase history
- `GET /seller-orders` - Incoming purchase requests
- `POST /approve-order/<id>` - Approve order (Seller)
- `POST /reject-order/<id>` - Reject order (Seller)

## 💾 Database Schema

### Orders Table

```
id                 INTEGER PRIMARY KEY
buyer_id           INTEGER (FK to users)
product_id         INTEGER (FK to products)
order_date         TIMESTAMP (auto)
status             TEXT (pending/approved/rejected)
payment_id         TEXT
payment_status     TEXT (pending/completed/failed)
razorpay_order_id  TEXT
razorpay_payment_id TEXT
razorpay_signature TEXT
```

## 🧪 Testing Payments

### Test Card Numbers (Razorpay Sandbox)

- **Success**: 4111 1111 1111 1111
- **Failed**: 4444 3333 2222 1111
- **Expiry**: Any future date (MM/YY)
- **CVV**: Any 3 digits

## 📝 File Structure

```
EcoTrade/
├── app.py                  # Flask application with payment routes
├── database.db             # SQLite database (auto-created)
├── .env                    # API keys (not in git)
├── requirements.txt        # Python dependencies
├── INSTALLATION.md         # Setup guide
├── PAYMENT_GUIDE.md        # This file
├── static/
│   ├── css/style.css       # Styling
│   └── uploads/            # Product images
└── templates/
    ├── base.html           # Base template
    ├── payment.html        # Razorpay form
    ├── payment_success.html # Success page
    ├── payment_failure.html # Failure page
    ├── my_orders.html      # Buyer orders
    ├── seller_orders.html  # Seller orders
    └── ... (other templates)
```

## 🐛 Troubleshooting

### Payment Gateway Error

**Problem**: "Payment system not configured"
**Solution**:

- Check .env file has RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET
- Restart Flask server
- Verify keys from Razorpay dashboard

### Payment Not Processing

**Problem**: Button clicks but nothing happens
**Solution**:

- Check browser console for JavaScript errors
- Verify Razorpay script loads from CDN
- Test in different browser (check ad-blockers)

### Order Not Appearing

**Problem**: Payment success but order missing
**Solution**:

- Check database.db exists
- Verify buyer is logged in
- Clear browser cache and refresh

### Database Issues

**Problem**: Orders table missing payment columns
**Solution**:

```bash
# Delete database and reinitialize
rm database.db
python app.py
```

## 📞 Support

### For Razorpay Issues

- Documentation: https://razorpay.com/docs/
- Support: https://razorpay.com/support/
- Test Credentials: Use sandbox mode

### For Flask Issues

- Documentation: https://flask.palletsprojects.com/
- Debug: Run with `FLASK_ENV=development`

## 🎯 Next Steps

1. **Go Live**: Get production API keys from Razorpay
2. **Add Email Notifications**: Send order confirmations to buyers/sellers
3. **Shipping Integration**: Add tracking numbers and shipping details
4. **Reviews System**: Let buyers rate purchases
5. **Dispute Resolution**: Handle payment disputes

## ✨ Key Features

✅ Secure payment processing with Razorpay
✅ Real-time payment status updates
✅ Buyer order history and tracking
✅ Seller order management and approval system
✅ Payment verification before order fulfillment
✅ Failed payment retry option
✅ Detailed order confirmation pages
✅ Email contact info for seller-buyer coordination
✅ Test mode for development
✅ Production mode for live transactions

---

**Version**: 2.0 (Payment Integration)
**Last Updated**: March 2026
**Editor**: Visual Studio Code
