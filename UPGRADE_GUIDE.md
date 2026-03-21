# EcoTrade Application - Upgrade Guide

## Overview

This document describes the new features added to the EcoTrade Flask application. The application has been upgraded with buyer/seller order management, subscription plans, and integrated payment processing.

## New Features

### 1. Subscription System

Users can now choose between two subscription plans to list products:

#### **Basic Plan - ₹99/month**

- 5 product listings
- Basic customer support
- 30-day subscription

#### **Premium Plan - ₹299/month**

- Unlimited product listings
- Priority product visibility
- Highlighted listings
- Premium customer support
- 30-day subscription

**Routes:**

- `/subscription` or `/subscription-plans` - View and manage subscription plans
- `/subscribe/<plan_id>` - Subscribe to a plan
- `/verify-subscription-payment` - Handle subscription payment verification
- `/my-subscription` - View current subscription

### 2. Buyer Order Management

Buyers can now purchase products with full order tracking:

**Features:**

- "Buy Now" button on product listings (index, category, search pages)
- Purchase request creation when "Buy Now" is clicked
- Order status tracking (pending, approved, rejected, completed)
- Payment status tracking (pending, completed, failed)
- Payment verification with Razorpay signature

**Routes:**

- `/buy/<product_id>` - Create a purchase request
- `/my-orders` - View buyer's orders

### 3. Seller Order Management

Sellers can now manage incoming purchase requests:

**Features:**

- View all purchase requests for their products
- See buyer information and contact details
- Approve or reject orders
- Only approve orders that have completed payments
- Track order and payment status

**Routes:**

- `/seller-orders` - View incoming purchase requests
- `/approve-order/<order_id>` - Approve a purchase request
- `/reject-order/<order_id>` - Reject a purchase request

### 4. Payment Integration

Complete payment flow using Razorpay:

**For Product Purchases:**

- Create Razorpay order when buyer initiates payment
- Secure payment gateway integration
- Payment verification with HMAC-SHA256 signatures
- Order status updates upon successful payment
- Payment success and failure pages

**For Subscriptions:**

- Subscription-based payment flow
- Automatic subscription creation after successful payment
- Subscription expiry tracking

**Routes:**

- `/initiate-payment/<product_id>` - Initiate product payment
- `/verify-payment` - Verify payment from Razorpay webhook
- `/payment-success/<order_id>` - Show payment success page
- `/payment-failure/<order_id>` - Show payment failure page
- `/verify-subscription-payment` - Verify subscription payment

### 5. Database Schema Updates

#### Orders Table

```sql
CREATE TABLE orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    buyer_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status TEXT DEFAULT 'pending',      -- pending, approved, rejected, completed
    payment_id TEXT,
    payment_status TEXT DEFAULT 'pending',  -- pending, completed, failed
    razorpay_order_id TEXT,
    razorpay_payment_id TEXT,
    razorpay_signature TEXT,
    FOREIGN KEY (buyer_id) REFERENCES users (id),
    FOREIGN KEY (product_id) REFERENCES products (id)
);
```

#### Subscriptions Table

```sql
CREATE TABLE subscriptions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    plan_name TEXT NOT NULL,
    price REAL NOT NULL,
    start_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expiry_date TIMESTAMP NOT NULL,
    status TEXT DEFAULT 'active',       -- active, expired, cancelled
    razorpay_payment_id TEXT,
    FOREIGN KEY (user_id) REFERENCES users (id)
);
```

### 6. UI Improvements

#### Navigation Updates

- Added "Subscription" link in Account dropdown menu
- Quick access to subscription management

#### Product Cards

- "Buy Now" button added to all product listings
- Conditional buttons based on user login status and product ownership
- "Login to Buy" prompts for non-authenticated users

#### New Templates

- `subscription.html` - Subscription plans page with feature comparison
- `subscription_payment.html` - Secure payment page for subscriptions
- `my_subscription.html` - User's current subscription status and management

#### Updated Templates

- `base.html` - Added subscription link to navbar
- `dashboard.html` - Added subscription management button
- `index.html` - Added "Buy Now" buttons
- `category.html` - Added "Buy Now" buttons
- `search.html` - Added "Buy Now" buttons

## Configuration

### Environment Variables (.env)

```
# Razorpay API Keys
RAZORPAY_KEY_ID=your_razorpay_key_id_here
RAZORPAY_KEY_SECRET=your_razorpay_key_secret_here

# Flask Configuration
FLASK_ENV=development
SECRET_KEY=your_flask_secret_key_here
```

### Getting Razorpay Keys

1. Go to [Razorpay Dashboard](https://dashboard.razorpay.com/)
2. Log in or create an account
3. Navigate to Settings → API Keys
4. Copy the Key ID and Key Secret
5. Add them to your `.env` file

## Workflow Examples

### Buyer Workflow

1. User signs up and logs in
2. Views products and clicks "Buy Now"
3. Redirected to payment page
4. Completes payment via Razorpay
5. Order is created with "approved" and payment status "completed"
6. Can view order in "My Orders"
7. Seller receives order notification

### Seller Workflow

1. User signs up and logs in
2. Goes to Subscription page
3. Selects a plan (Basic or Premium)
4. Completes payment
5. Subscription is created and stored in database
6. Can now list products
7. Receives live purchase requests in "Seller Orders"
8. Can approve or reject orders based on payment status
9. Contact information visible for coordinating delivery

## Installation & Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

- Copy `.env.example` to `.env` if it exists, or create `.env`
- Add your Razorpay API keys
- Add a secure SECRET_KEY for Flask

### 3. Run Application

```bash
python app.py
```

The application will:

- Initialize the database (if not exists)
- Create all required tables
- Start the Flask development server on `http://127.0.0.1:5000`

### 4. Test Payment (with Razorpay Sandbox)

- Use test card: `4111 1111 1111 1111`
- Any future expiry date
- Any CVV

## Database Schema

The application uses SQLite with the following tables:

- `users` - User accounts
- `products` - Listed products
- `orders` - Purchase requests and orders
- `subscriptions` - Seller subscription plans

## Key Functions

### check_user_subscription(user_id)

Checks if a user has an active, non-expired subscription.
Returns subscription object or None.

### Subscription Check on Product Listing

The `/add-product` route now requires an active subscription.
Non-subscribed users are redirected to the subscription plans page.

## Error Handling

### Payment Failures

- Users can retry payment from failure page
- Orders are marked with `payment_status = 'failed'`
- Seller orders show which payments are pending

### Subscription Expiry

- Subscriptions expire automatically based on `expiry_date`
- Users must renew subscription to continue listing products
- Notification shown when subscription is near expiry

## Testing Checklist

- [ ] User can sign up and log in
- [ ] Logged-in user is redirected to subscription page when clicking "Add Product"
- [ ] User can view subscription plans
- [ ] User can subscribe to a plan (test payment in sandbox)
- [ ] After subscription, user can list products
- [ ] "Buy Now" button appears on product cards
- [ ] Buyer can purchase a product and complete payment
- [ ] Order appears in buyer's "My Orders"
- [ ] Seller receives order in "Seller Orders"
- [ ] Seller can approve/reject orders with payment completed status
- [ ] Payment success/failure pages work correctly
- [ ] Navigation dropdown shows new "Subscription" option

## Support URLs

- Razorpay Documentation: https://razorpay.com/docs/
- Flask Documentation: https://flask.palletsprojects.com/
- SQLite Documentation: https://www.sqlite.org/docs.html

## Notes

1. The application uses SQLite for simplicity. For production, consider PostgreSQL.
2. Payment verification uses HMAC-SHA256 signatures as per Razorpay standards.
3. All timestamps are in UTC timezone.
4. Subscription durations are fixed at 30 days per plan.
5. Flash messages provide real-time feedback to users.

## Future Enhancements

- Email notifications for orders
- Admin dashboard
- Subscription auto-renewal
- Advanced order filters and search
- User reviews and ratings
- Wishlist functionality
- Messages between buyer and seller
- Multiple payment gateway support
- SMS notifications
