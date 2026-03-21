# Admin Panel Setup Guide

EcoTrade now includes a comprehensive Admin Panel for managing the marketplace. This guide will help you set up and use admin features.

## Setting Up Admin Account

### Method 1: Command Line (NEW - Recommended)

The easiest way to create an admin user **directly from the command line**:

```bash
python app.py create-admin <username> <email> <password> [location]
```

**Example:**

```bash
python app.py create-admin ecoadmin admin@ecotrade.com SecurePassword123 "New Delhi"
```

Output:

```
Admin user "ecoadmin" created successfully!
```

**Then log in at**: http://127.0.0.1:5000/login

### Method 2: SQL Database

1. First, create a regular user account via signup
2. Then update that user in the database:

   ```bash
   sqlite3 database.db
   ```

3. Update the user to be an admin:

   ```sql
   UPDATE users SET is_admin = 1 WHERE username = 'your_username_here';
   ```

4. Verify the change:
   ```sql
   SELECT username, is_admin FROM users WHERE username = 'your_username_here';
   ```

### Method 3: Through Admin Panel (Once You Have Admin Access)

1. Promote other users to admin from the admin panel
2. Go to: http://127.0.0.1:5000/admin/users
3. Click "Make Admin" next to any user
4. That user will become an admin

---

## Accessing Admin Panel

Once you have an admin account:

1. **Log in** with your admin credentials
2. Look for **"Admin Panel"** link in the navbar
3. Click it to access: http://127.0.0.1:5000/admin

## Admin Features

### 1. Dashboard

- View total users, products, and orders
- See total revenue from completed orders
- Quick overview of recent orders

**Access:** Click the admin shield icon in the Account dropdown menu.

### 2. User Management

- View all registered users
- See user location and product count
- Check join dates and admin status

**Access:** Dashboard → Manage Users

### 3. Product Management

- View all products on the platform
- See seller information and ratings
- Remove inappropriate listings
- View product category and price

**Access:** Dashboard → Manage Products

### 4. Order Management

- View all orders on the platform
- Check payment status
- Monitor order status (pending, approved, rejected)
- See buyer and seller information

**Access:** Dashboard → View Orders

### 5. Subscription Management

- View active subscription statistics
- Track revenue by subscription plan
- Monitor seller subscription details
- See subscription expiry dates

**Access:** Dashboard → Subscriptions

## Admin Routes

All admin routes require admin authentication. If a non-admin user tries to access, they'll see:

```
"You do not have permission to access this page."
```

### Available Routes:

- `/admin` - Main admin dashboard
- `/admin/users` - Manage users
- `/admin/products` - Manage products
- `/admin/remove-product/<product_id>` - Remove specific product
- `/admin/orders` - View all orders
- `/admin/subscriptions` - View subscription statistics

## Moderation Tasks

### Removing Inappropriate Listings

1. Go to `/admin/products` (Dashboard → Manage Products)
2. Find the product you want to remove
3. Click the "Remove" button
4. Confirm the action

The product will be immediately removed from the marketplace.

### Monitoring Orders

1. Go to `/admin/orders` (Dashboard → View Orders)
2. Check payment statuses and order statuses
3. Monitor for any suspicious activity

## Security Notes

1. **Change Default Secret Key:** Update `SECRET_KEY` in `.env` file
2. **Admin Password:** Use a strong password for your admin account
3. **Razorpay Keys:** Never commit `.env` file with real keys to version control
4. **Database Backup:** Regularly backup `database.db`

## Reverting Admin Status

To remove admin privileges from a user:

```bash
sqlite3 database.db
UPDATE users SET is_admin = 0 WHERE username = 'username_here';
```

## Troubleshooting

### Admin dropdown doesn't appear

- Ensure you're logged in
- Check that your user account has `is_admin = 1` in the database
- Try logging out and logging back in

### Can't access admin routes

- Verify your admin status: `SELECT is_admin FROM users WHERE id = YOUR_USER_ID;`
- Check that Razorpay keys are properly configured
- Review Flask logs for error messages

### Dashboard shows no data

- Ensure database has users, products, and orders
- Check database file exists at `database.db`
- Verify file permissions allow read access

## Support

For technical issues:

1. Check Flask application logs
2. Verify database integrity
3. Ensure all dependencies are installed: `pip install -r requirements.txt`
