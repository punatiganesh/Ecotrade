# EcoTrade - Complete Features Guide

Welcome to EcoTrade, a sustainable marketplace for buying and selling used products. This document outlines all available features.

## Core Features

### 1. User Authentication

- **Sign Up**: Create new account with username, email, password, and location
- **Login**: Secure authentication using hashed passwords
- **Logout**: End your session safely
- **Account Dashboard**: Manage your profile and preferences

### 2. Product Listing Management

#### Add Products

- Upload products with detailed information
- Support for up to 5 product images
- Product images should be PNG, JPG, JPEG, or GIF
- Maximum 16MB file size per upload
- Categories: Books, Clothes, Electronics, Household Items, Sports, Furniture
- Location-based listing

#### Edit & Delete Products

- Modify product details anytime
- Update images before photos
- Delete products when needed
- Only accessible to product owner

#### Product Details Page

- Title, description, price
- Rating and review count
- Seller information
- Contact/chat option
- Image gallery with thumbnails
- Wishlist option

### 3. Shopping Features

#### Browse Products

- **Homepage**: See latest products
- **Category Pages**: Filter by product type
- **Search**: Find products by name or description
- **Advanced Search**: Filter by category and sort by price/date

#### Product Ratings & Reviews

- **Star Rating System**: 1-5 stars
- **Write Reviews**: Leave reviews after purchase
- **View Reviews**: See all reviews on product page
- **Average Rating**: See overall product rating
- **Review Count**: See how many reviews exist

#### Wishlist/Favorites

- Heart icon on product cards
- Save products for later
- Dedicated "My Wishlist" page
- Remove items from wishlist

### 4. Payment System

#### Razorpay Integration

- Secure payment gateway
- Real-time payment status
- Payment verification and validation
- Support for INR currency
- Payment ID tracking

#### Payment Flow

1. Click "Buy Now" on product page
2. Redirected to Razorpay payment page
3. Complete payment
4. Automatic order creation
5. Seller receives notification

#### Payment Status Tracking

- Pending: Awaiting payment
- Completed: Payment successful
- Failed: Payment declined

### 5. Order Management

#### Buyer Orders

- View all purchases in "My Orders"
- See order date and status
- Track payment status
- Contact seller if needed

#### Seller Orders

- View all incoming orders in "Seller Orders"
- Approve orders after payment
- Reject orders if necessary
- Manage order status

#### Order Status

- Pending: Awaiting seller approval
- Approved: Order accepted by seller
- Rejected: Order declined

### 6. Communication System

#### Buyer-Seller Chat

- Chat button on product pages
- Real-time messaging
- View chat history
- Message timestamps
- Notifications for new messages

### 7. Subscription Plans (For Sellers)

#### Available Plans

**Basic Plan**

- Price: ₹99/month
- 5 product listings
- Basic customer support

**Premium Plan**

- Price: ₹299/month
- Unlimited product listings
- Priority visibility
- Highlighted listings
- Premium customer support

#### Subscription Benefits

- Access to list products
- Automatic renewal at expiry
- Payment history tracking

### 8. Notifications System

#### Notification Types

- New purchase requests
- Order approved/rejected
- New messages from buyers/sellers
- Payment received

#### Features

- Notification bell icon in navbar
- Unread notification count
- Mark notifications as read
- View all notifications

### 9. Admin Panel

#### Admin Dashboard

- Total users count
- Total products count
- Total orders count
- Total revenue from completed orders
- Recent orders overview

#### User Management

- View all users
- User details (email, location, join date)
- Product count per user
- Admin status indicator

#### Product Management

- View all products across marketplace
- Seller information
- Product ratings and review counts
- Remove inappropriate listings

#### Order Management

- View all orders
- Payment and order status
- Buyer and seller information
- Order timestamps

#### Subscription Management

- Active subscription count
- Subscription revenue
- Breakdown by subscription plan
- Recent subscription list

### 10. Product Images

#### Image Upload

- Upload up to 5 images per product
- Support for PNG, JPG, JPEG, GIF
- Maximum file size: 16MB total

#### Image Gallery

- Primary image display
- Thumbnail gallery
- Click thumbnails to view full image
- Mobile responsive

## How to Use EcoTrade

### Getting Started

1. **Sign Up**: Create your account at `/signup`
2. **Complete Profile**: Add location and preferences
3. **Browse**: Explore products on homepage or by category

### Selling Products

1. Subscribe to a plan at `/subscription`
2. Go to "Sell Item" in navbar
3. Upload product details and images
4. Submit listing
5. Wait for buyers

### Buying Products

1. Find product on homepage or search
2. View details including images, ratings, reviews
3. Click "Buy Now" or "Chat with Seller"
4. Complete Razorpay payment
5. Seller will approve/reject order
6. Leave review after purchase

### Managing Your Account

- **Dashboard** (`/dashboard`): View your products
- **My Orders** (`/my-orders`): Track purchases
- **Seller Orders** (`/seller-orders`): Manage incoming orders
- **My Subscription** (`/my-subscription`): Check plan status
- **Wishlist** (`/wishlist`): View saved items
- **Notifications** (`/notifications`): View alerts

### Admin Functions

1. Access admin panel from Account dropdown (admin only)
2. View dashboards and statistics
3. Manage users and products
4. Monitor orders and subscriptions
5. Remove inappropriate listings

## Database Tables

### users

```
- id: User ID
- username: Unique username
- email: Unique email
- password: Hashed password
- location: User location
- is_admin: Admin flag
- created_at: Registration date
```

### products

```
- id: Product ID
- user_id: Seller ID
- name: Product name
- description: Product description
- price: Product price
- category: Category
- location: Location
- image: Primary image
- created_at: Listing date
```

### product_images

```
- id: Image ID
- product_id: Product reference
- image_url: Image file path
- created_at: Upload date
```

### orders

```
- id: Order ID
- buyer_id: Buyer reference
- product_id: Product reference
- order_date: Order date
- status: Order status
- payment_status: Payment status
- payment_id: Razorpay payment ID
- razorpay_order_id: Razorpay order ID
- razorpay_payment_id: Razorpay payment ID
- razorpay_signature: Payment signature
```

### subscriptions

```
- id: Subscription ID
- user_id: User reference
- plan_name: Plan name
- price: Plan price
- start_date: Start date
- expiry_date: Expiry date
- status: Active/Inactive
- razorpay_payment_id: Payment reference
```

### messages

```
- id: Message ID
- sender_id: Sender reference
- receiver_id: Receiver reference
- product_id: Product reference
- message_text: Message content
- timestamp: Send time
```

### reviews

```
- id: Review ID
- product_id: Product reference
- buyer_id: Buyer reference
- rating: 1-5 star rating
- review_text: Review content
- created_at: Review date
```

### favorites

```
- id: Favorite ID
- user_id: User reference
- product_id: Product reference
- created_at: Added date
```

### notifications

```
- id: Notification ID
- user_id: User reference
- message: Notification message
- created_at: Creation date
- is_read: Read status
```

## Available Routes

### Public Routes

- `/` - Homepage
- `/signup` - User registration
- `/login` - User login
- `/search` - Product search
- `/category/<name>` - Category listing

### Authenticated Routes

- `/dashboard` - User dashboard
- `/add-product` - Create listing
- `/edit-product/<id>` - Modify listing
- `/product/<id>` - Product details
- `/my-orders` - Buyer orders
- `/seller-orders` - Seller orders
- `/approve-order/<id>` - Approve order
- `/reject-order/<id>` - Reject order
- `/buy/<id>` - Initiate purchase
- `/payment/<id>` - Payment page
- `/chat/<id>` - Start chat
- `/send-message` - Send message
- `/review/<id>` - Write review
- `/wishlist` - My wishlist
- `/add-to-wishlist/<id>` - Add to wishlist
- `/notifications` - View notifications
- `/subscription` - View plans
- `/subscribe/<plan>` - Subscribe
- `/my-subscription` - Check subscription

### Admin Routes

- `/admin` - Admin dashboard
- `/admin/users` - User management
- `/admin/products` - Product management
- `/admin/remove-product/<id>` - Delete product
- `/admin/orders` - Order management
- `/admin/subscriptions` - Subscription stats

### Payment Routes

- `/initiate-payment/<id>` - Start payment
- `/verify-payment` - Verify payment
- `/verify-subscription-payment` - Verify subscription payment
- `/payment-success/<id>` - Success page
- `/payment-failure/<id>` - Failure page

## Environment Variables

```env
SECRET_KEY=your_secret_key_here
RAZORPAY_KEY_ID=your_razorpay_key
RAZORPAY_KEY_SECRET=your_razorpay_secret
FLASK_ENV=development
FLASK_DEBUG=True
```

## Security Features

- Password hashing with Werkzeug
- CSRF protection with Flask sessions
- Razorpay signature verification
- User authentication decorators
- Admin authorization checks
- SQL injection prevention

## Troubleshooting

### Images Not Showing

- Check file is in `/static/uploads/`
- Verify file permissions
- Ensure correct file format (PNG, JPG, JPEG, GIF)

### Payment Issues

- Verify Razorpay keys in `.env`
- Check internet connection
- Review payment history

### Notification Problems

- Clear browser cache
- Check notification is marked as read
- Verify user ID in database

## Performance Tips

1. Compress product images before upload
2. Use descriptive product titles for search
3. Keep product descriptions concise
4. Update subscription before expiry
5. Regular database backups

## Support & Contribution

For issues, suggestions, or contributions:

1. Check existing documentation
2. Review INSTALLATION.md for setup help
3. Check ADMIN_SETUP.md for admin features
4. Review UPGRADE_GUIDE.md for updates
