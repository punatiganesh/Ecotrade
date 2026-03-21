# EcoTrade - Flask Marketplace with Razorpay Payments

## Installation & Setup

### 1. Install Required Packages

```bash
pip install -r requirements.txt
```

The following packages will be installed:

- Flask (web framework)
- Werkzeug (utilities)
- razorpay (Razorpay SDK)
- python-dotenv (environment variables)

### 2. Configure Razorpay API Keys

Get your Razorpay API credentials from: https://dashboard.razorpay.com/

1. Go to Dashboard → Settings → API Keys
2. Copy your Key ID and Key Secret
3. Update the `.env` file:

```
RAZORPAY_KEY_ID=your_key_id_here
RAZORPAY_KEY_SECRET=your_key_secret_here
```

### 3. Run the Application

```bash
python app.py
```

The application will be available at `http://127.0.0.1:5000`

## Features

### Buyer Features

- **Browse Products**: View all available products with images and prices
- **Secure Payment**: Pay securely using Razorpay
- **Order Tracking**: Monitor order status and payment status
- **Order History**: View all past purchases and transactions

### Seller Features

- **List Products**: Create and manage product listings
- **Order Management**: View incoming purchase requests
- **Payment Confirmation**: See payment status before approving orders
- **Buyer Information**: Access buyer contact details

## Payment Flow

### For Buyers

1. Click "Buy Now" on a product
2. Review order details
3. Click "Proceed to Payment"
4. Complete payment using Razorpay gateway
5. Receive confirmation with order details

### For Sellers

1. View "Seller Orders" in dashboard
2. Check payment status (Paid/Pending)
3. Approve orders (only if payment received)
4. Contact buyer to arrange delivery

## Database Schema

### Orders Table

- `id`: Order ID (Primary Key)
- `buyer_id`: Buyer's user ID
- `product_id`: Product ID
- `order_date`: Order creation timestamp
- `status`: Order status (pending, approved, rejected)
- `payment_id`: Internal payment reference
- `payment_status`: Payment status (pending, completed, failed)
- `razorpay_order_id`: Razorpay Order ID
- `razorpay_payment_id`: Razorpay Payment ID
- `razorpay_signature`: Payment verification signature

## API Routes

### Payment Routes

- `POST /buy/<product_id>` - Initiate purchase request
- `GET /initiate-payment/<product_id>` - Show payment form
- `POST /verify-payment` - Verify Razorpay payment
- `GET /payment-success/<order_id>` - Success page
- `GET /payment-failure/<order_id>` - Failure page

### Order Routes

- `GET /my-orders` - Buyer's order list
- `GET /seller-orders` - Seller's incoming orders
- `POST /approve-order/<id>` - Approve order (Seller)
- `POST /reject-order/<id>` - Reject order (Seller)

## Security

✅ **API Keys**: Stored securely in environment variables (.env)
✅ **Payment Verification**: HMAC-SHA256 signature verification
✅ **Secure Payment Gateway**: Razorpay PCI-DSS compliant
✅ **Authorization**: All purchase routes require login
✅ **Seller Verification**: Only product seller can approve orders
✅ **Buyer Verification**: Only buyer can view their orders

## Testing

### Test Credentials (Razorpay)

For testing in sandbox mode, use:

- **Card**: 4111 1111 1111 1111
- **Expiry**: Any future date (MM/YY)
- **CVV**: Any 3 digits

## Troubleshooting

### Payment Gateway Not Working

- Verify `.env` file has correct API keys
- Check internet connection
- Ensure Razorpay account is active

### Database Issues

- Delete `database.db` to reset (loses all data)
- App will recreate it on next run

### Environment Variables Not Loading

- Ensure `.env` file is in the project root
- Restart Flask server after updating `.env`

## Support

For Razorpay API documentation: https://razorpay.com/docs/

For Flask documentation: https://flask.palletsprojects.com/
