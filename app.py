from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime, timedelta
import sqlite3
import os
from functools import wraps
from dotenv import load_dotenv
import hmac
import hashlib
import sys

# Load environment variables
load_dotenv()

# Optional Razorpay SDK
razorpay = None
razorpay_client = None
try:
    import razorpay as razorpay_sdk
    razorpay = razorpay_sdk
except Exception as e:
    print(f"Warning: Razorpay SDK is unavailable: {e}", file=sys.stderr)

RAZORPAY_KEY_ID = os.getenv('RAZORPAY_KEY_ID', '')
RAZORPAY_KEY_SECRET = os.getenv('RAZORPAY_KEY_SECRET', '')
if razorpay and RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET and 'your_razorpay_key' not in RAZORPAY_KEY_ID.lower():
    try:
        razorpay_client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))
    except Exception as e:
        print(f"Warning: Could not initialize Razorpay client: {e}", file=sys.stderr)

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'your_secret_key_here')
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    location = db.Column(db.String(200))
    phone = db.Column(db.String(20))
    is_admin = db.Column(db.Boolean, default=False)
    green_points = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    products = db.relationship('Product', backref='seller', lazy=True)
    orders = db.relationship('Order', backref='buyer', lazy=True)
    reviews = db.relationship('Review', backref='user', lazy=True)
    notifications = db.relationship('Notification', backref='user', lazy=True)

class Product(db.Model):
    __tablename__ = 'products'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    location = db.Column(db.String(200))
    image = db.Column(db.String(200)) # Main image
    eco_score = db.Column(db.Integer, default=0)
    condition = db.Column(db.String(50), default='used')
    status = db.Column(db.String(20), default='available')
    is_featured = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    images = db.relationship('ProductImage', backref='product', lazy=True)
    reviews = db.relationship('Review', backref='product', lazy=True)

class ProductImage(db.Model):
    __tablename__ = 'product_images'
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    image_url = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Order(db.Model):
    __tablename__ = 'orders'
    id = db.Column(db.Integer, primary_key=True)
    buyer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=True)
    total_price = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='Pending')
    payment_status = db.Column(db.String(20), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    items = db.relationship('OrderItem', backref='order', lazy=True)
    
    # Relationships for easier access
    product = db.relationship('Product', foreign_keys=[product_id], backref='sales_orders')

class OrderItem(db.Model):
    __tablename__ = 'order_items'
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    price = db.Column(db.Float, nullable=False)

class Review(db.Model):
    __tablename__ = 'reviews'
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    buyer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    review_text = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Notification(db.Model):
    __tablename__ = 'notifications'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(100), default='Notification')
    message = db.Column(db.String(500), nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Conversation(db.Model):
    __tablename__ = 'conversations'
    id = db.Column(db.Integer, primary_key=True)
    buyer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    seller_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    messages = db.relationship('Message', backref='conversation', lazy=True)

class Message(db.Model):
    __tablename__ = 'messages'
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    conversation_id = db.Column(db.Integer, db.ForeignKey('conversations.id'), nullable=True)
    message_text = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
CATEGORIES = ['Books', 'Clothes', 'Electronics', 'Household Items', 'Sports', 'Furniture']

# Subscription Plans
SUBSCRIPTION_PLANS = {
    'free': {'name': 'Free Plan', 'price': 0, 'duration_days': 365, 'product_limit': 2, 'features': ['2 product listings', 'Basic visibility', 'No priority listing']},
    'basic': {'name': 'Basic Plan', 'price': 99, 'duration_days': 30, 'product_limit': 5, 'features': ['5 product listings', 'Basic support']},
    'premium': {'name': 'Premium Plan', 'price': 299, 'duration_days': 30, 'product_limit': 50, 'features': ['Unlimited listings', 'Priority visibility', 'Highlighted listings', 'Premium support']}
}

# Create uploads folder if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def init_db():
    with app.app_context():
        db.create_all()
        # Trigger legacy migrations
        get_db().close()
        print("Database initialized with SQLAlchemy models and legacy migrations.")

# Initialize database on app startup
_db_initialized = False

@app.before_request
def initialize_db():
    global _db_initialized
    if not _db_initialized:
        init_db()
        _db_initialized = True

def get_db():
    # Legacy support for existing sqlite3 code
    db_path = 'instance/database.db' if os.path.exists('instance/database.db') else 'database.db'
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    
    # Run initialization script once to ensure tables exist
    conn.executescript('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            location TEXT,
            phone TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL,
            category TEXT NOT NULL,
            location TEXT,
            image TEXT,
            status TEXT DEFAULT 'available',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        );
        
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            buyer_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'pending',
            payment_id TEXT,
            payment_status TEXT DEFAULT 'pending',
            razorpay_order_id TEXT,
            razorpay_payment_id TEXT,
            razorpay_signature TEXT,
            FOREIGN KEY (buyer_id) REFERENCES users (id),
            FOREIGN KEY (product_id) REFERENCES products (id)
        );
        
        CREATE TABLE IF NOT EXISTS subscriptions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            plan_name TEXT NOT NULL,
            price REAL NOT NULL,
            start_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            expiry_date TIMESTAMP NOT NULL,
            status TEXT DEFAULT 'active',
            razorpay_payment_id TEXT,
            FOREIGN KEY (user_id) REFERENCES users (id)
        );
        
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender_id INTEGER NOT NULL,
            receiver_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            message_text TEXT NOT NULL,
            is_read INTEGER DEFAULT 0,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (sender_id) REFERENCES users (id),
            FOREIGN KEY (receiver_id) REFERENCES users (id),
            FOREIGN KEY (product_id) REFERENCES products (id)
        );
        
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            buyer_id INTEGER NOT NULL,
            rating INTEGER NOT NULL,
            review_text TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products (id),
            FOREIGN KEY (buyer_id) REFERENCES users (id)
        );
        
        CREATE TABLE IF NOT EXISTS favorites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, product_id),
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (product_id) REFERENCES products (id)
        );
        
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            buyer_id INTEGER NOT NULL,
            seller_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (buyer_id) REFERENCES users (id),
            FOREIGN KEY (seller_id) REFERENCES users (id),
            FOREIGN KEY (product_id) REFERENCES products (id)
        );
        
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            message TEXT NOT NULL,
            product_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_read INTEGER DEFAULT 0,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (product_id) REFERENCES products (id)
        );
        
        CREATE TABLE IF NOT EXISTS product_images (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            image_url TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products (id)
        );

        CREATE TABLE IF NOT EXISTS chatbot_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            role TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            metadata TEXT,
            FOREIGN KEY (user_id) REFERENCES users (id)
        );

        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            payment_method TEXT NOT NULL,
            transaction_id TEXT,
            status TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        );
        
        CREATE TABLE IF NOT EXISTS cart (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, product_id),
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (product_id) REFERENCES products (id)
        );
        
        CREATE TABLE IF NOT EXISTS user_badges (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            badge_name TEXT NOT NULL,
            badge_icon TEXT,
            earned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        );
        
        CREATE TABLE IF NOT EXISTS browsing_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            viewed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (product_id) REFERENCES products (id)
        );
    ''')
    
    # Add missing columns if they don't exist
    cursor = conn.execute("PRAGMA table_info(products)")
    product_columns = [row[1] for row in cursor.fetchall()]
    
    if 'status' not in product_columns:
        conn.execute('ALTER TABLE products ADD COLUMN status TEXT DEFAULT "available"')
    if 'is_featured' not in product_columns:
        conn.execute('ALTER TABLE products ADD COLUMN is_featured INTEGER DEFAULT 0')
    if 'eco_score' not in product_columns:
        conn.execute('ALTER TABLE products ADD COLUMN eco_score INTEGER DEFAULT 0')
    if 'condition' not in product_columns:
        conn.execute('ALTER TABLE products ADD COLUMN condition TEXT DEFAULT "used"')
    
    cursor = conn.execute("PRAGMA table_info(orders)")
    existing_columns = [row[1] for row in cursor.fetchall()]
    
    columns_to_add = {
        'buyer_id': 'INTEGER',
        'product_id': 'INTEGER',
        'payment_id': 'TEXT',
        'payment_status': "TEXT DEFAULT 'pending'",
        'razorpay_order_id': 'TEXT',
        'razorpay_payment_id': 'TEXT',
        'razorpay_signature': 'TEXT'
    }
    
    for col_name, col_type in columns_to_add.items():
        if col_name not in existing_columns:
            conn.execute(f'ALTER TABLE orders ADD COLUMN {col_name} {col_type}')
    
    # Add missing columns to subscriptions table if needed
    cursor = conn.execute("PRAGMA table_info(subscriptions)")
    sub_existing_columns = [row[1] for row in cursor.fetchall()]
    
    sub_columns_to_add = {
        'status': "TEXT DEFAULT 'active'",
        'razorpay_payment_id': 'TEXT',
        'payment_status': "TEXT DEFAULT 'pending'"
    }
    
    for col_name, col_type in sub_columns_to_add.items():
        if col_name not in sub_existing_columns:
            conn.execute(f'ALTER TABLE subscriptions ADD COLUMN {col_name} {col_type}')
    
    # Add missing columns to notifications table if needed
    cursor = conn.execute("PRAGMA table_info(notifications)")
    notif_existing_columns = [row[1] for row in cursor.fetchall()]
    
    notif_columns_to_add = {
        'title': 'TEXT',
        'product_id': 'INTEGER'
    }
    
    for col_name, col_type in notif_columns_to_add.items():
        if col_name not in notif_existing_columns:
            conn.execute(f'ALTER TABLE notifications ADD COLUMN {col_name} {col_type}')
    
    # Add is_admin column to users table if it doesn't exist
    cursor = conn.execute("PRAGMA table_info(users)")
    user_columns = [row[1] for row in cursor.fetchall()]
    
    if 'is_admin' not in user_columns:
        conn.execute('ALTER TABLE users ADD COLUMN is_admin INTEGER DEFAULT 0')
        
    if 'phone' not in user_columns:
        conn.execute('ALTER TABLE users ADD COLUMN phone TEXT')
    
    if 'green_points' not in user_columns:
        conn.execute('ALTER TABLE users ADD COLUMN green_points INTEGER DEFAULT 0')
    
    # Add conversation_id and is_read to messages
    cursor = conn.execute("PRAGMA table_info(messages)")
    msg_columns = [row[1] for row in cursor.fetchall()]
    
    if 'conversation_id' not in msg_columns:
        conn.execute('ALTER TABLE messages ADD COLUMN conversation_id INTEGER')
        
    if 'is_read' not in msg_columns:
        conn.execute('ALTER TABLE messages ADD COLUMN is_read INTEGER DEFAULT 0')

    # Add created_at to product_images if missing
    cursor = conn.execute("PRAGMA table_info(product_images)")
    pi_columns = [row[1] for row in cursor.fetchall()]
    if 'created_at' not in pi_columns:
        conn.execute('ALTER TABLE product_images ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP')

    # Reconcile Order table created_at/order_date
    cursor = conn.execute("PRAGMA table_info(orders)")
    order_columns = [row[1] for row in cursor.fetchall()]
    if 'created_at' not in order_columns:
        conn.execute('ALTER TABLE orders ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP')


    # Reconcile Notification table
    cursor = conn.execute("PRAGMA table_info(notifications)")
    notif_columns = [row[1] for row in cursor.fetchall()]
    if 'created_at' not in notif_columns:
        conn.execute('ALTER TABLE notifications ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP')
    if 'title' not in notif_columns:
        conn.execute('ALTER TABLE notifications ADD COLUMN title TEXT DEFAULT "Notification"')
    if 'product_id' not in notif_columns:
        conn.execute('ALTER TABLE notifications ADD COLUMN product_id INTEGER')
    
    # Ensure no NULL created_at in notifications
    conn.execute("UPDATE notifications SET created_at = CURRENT_TIMESTAMP WHERE created_at IS NULL")

    conn.commit()
    return conn



def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Context Processor for Notifications consolidated below.

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in first.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in first.', 'warning')
            return redirect(url_for('login'))
        
        db = get_db()
        user = db.execute('SELECT is_admin FROM users WHERE id = ?', (session['user_id'],)).fetchone()
        db.close()
        
        if not user or not user['is_admin']:
            flash('You do not have permission to access this page.', 'danger')
            return redirect(url_for('index'))
        
        return f(*args, **kwargs)
    return decorated_function

def check_user_subscription(user_id):
    """Check if user has an active subscription"""
    db = get_db()
    subscription = db.execute(
        'SELECT * FROM subscriptions WHERE user_id = ? AND status = ? AND expiry_date > datetime("now")',
        (user_id, 'active')
    ).fetchone()
    db.close()
    return subscription

def create_notification(user_id, title, message, product_id=None):
    """Create a notification for a user"""
    db = get_db()
    db.execute(
        'INSERT INTO notifications (user_id, title, message, product_id) VALUES (?, ?, ?, ?)',
        (user_id, title, message, product_id)
    )
    db.commit()
    db.close()


def save_chatbot_message(user_id, role, message, metadata=None):
    db = get_db()
    db.execute(
        'INSERT INTO chatbot_messages (user_id, role, message, metadata) VALUES (?, ?, ?, ?)',
        (user_id, role, message, metadata)
    )
    db.commit()
    db.close()


def get_chatbot_history(user_id, limit=50):
    db = get_db()
    rows = db.execute(
        'SELECT * FROM chatbot_messages WHERE user_id = ? ORDER BY created_at DESC LIMIT ?',
        (user_id, limit)
    ).fetchall()
    db.close()
    return [dict(r) for r in rows][::-1]


def notify_all_buyers_of_new_product(product_id, product_name, seller_id):
    """Create notifications for all users about a new product listing"""
    db = get_db()
    try:
        # Get all users except the seller
        all_users = db.execute(
            'SELECT id FROM users WHERE id != ?',
            (seller_id,)
        ).fetchall()
        
        # Create notification for each user
        for user in all_users:
            db.execute(
                'INSERT INTO notifications (user_id, title, message, product_id) VALUES (?, ?, ?, ?)',
                (user['id'], 'New Product Listed', f'A new item has been added to the marketplace: {product_name}', product_id)
            )
        
        db.commit()
    except Exception as e:
        print(f'Error creating buyer notifications: {str(e)}')
    finally:
        db.close()

def get_notifications(user_id):
    """Get notifications for a user"""
    db = get_db()
    notifications = db.execute(
        'SELECT * FROM notifications WHERE user_id = ? ORDER BY created_at DESC LIMIT 10',
        (user_id,)
    ).fetchall()
    db.close()
    return notifications

def get_unread_notification_count(user_id):
    """Get count of unread notifications"""
    db = get_db()
    count = db.execute(
        'SELECT COUNT(*) as count FROM notifications WHERE user_id = ? AND is_read = 0',
        (user_id,)
    ).fetchone()['count']
    db.close()
    return count

# Mark notifications as read when clicking bell
@app.route('/api/mark-notifications-read', methods=['POST'])
@login_required
def mark_notifications_read():
    db = get_db()
    db.execute('UPDATE notifications SET is_read = 1 WHERE user_id = ? AND is_read = 0', (session['user_id'],))
    db.commit()
    db.close()
    return jsonify({'success': True})

def get_product_rating(product_id):
    """Get average rating and review count for a product"""
    db = get_db()
    result = db.execute('''
        SELECT AVG(rating) as avg_rating, COUNT(*) as review_count
        FROM reviews WHERE product_id = ?
    ''', (product_id,)).fetchone()
    db.close()
    
    avg_rating = result['avg_rating'] if result['avg_rating'] else 0
    review_count = result['review_count'] if result['review_count'] else 0
    
    return {'avg_rating': round(avg_rating, 1), 'review_count': review_count}

def get_product_reviews(product_id):
    """Get all reviews for a product"""
    db = get_db()
    reviews = db.execute('''
        SELECT r.*, u.username FROM reviews r
        JOIN users u ON r.buyer_id = u.id
        WHERE r.product_id = ?
        ORDER BY r.created_at DESC
    ''', (product_id,)).fetchall()
    db.close()
    return reviews

def get_sustainability_stats():
    """Get eco-impact statistics from the platform"""
    db = get_db()
    
    try:
        # Count completed orders (products reused instead of thrown away)
        products_reused = db.execute(
            'SELECT COUNT(*) as count FROM orders WHERE payment_status = ? AND status = ?',
            ('completed', 'approved')
        ).fetchone()['count'] or 0
        
        # Estimate waste reduced and carbon saved
        # Assumptions: Average product weight 2kg, waste reduction 70%, carbon 5kg per item
        waste_reduced_kg = products_reused * 2 * 0.7
        carbon_saved_kg = products_reused * 5
        
        stats = {
            'products_reused': products_reused,
            'waste_reduced_kg': round(waste_reduced_kg, 1),
            'carbon_saved_kg': round(carbon_saved_kg, 1),
            'active_users': db.execute('SELECT COUNT(*) as count FROM users').fetchone()['count'] or 0,
            'total_products': db.execute('SELECT COUNT(*) as count FROM products').fetchone()['count'] or 0,
            'total_transactions': products_reused
        }
        
        db.close()
        return stats
    except Exception as e:
        db.close()
        return {
            'products_reused': 0,
            'waste_reduced_kg': 0,
            'carbon_saved_kg': 0,
            'active_users': 0,
            'total_products': 0,
            'total_transactions': 0
        }

def get_buyer_recommendations(user_id):
    """Get recommended products based on user's browsing and purchase history"""
    db = get_db()
    
    # Get user's purchased product categories
    purchased_categories = db.execute('''
        SELECT DISTINCT p.category FROM products p
        JOIN orders o ON p.id = o.product_id
        WHERE o.buyer_id = ? AND o.payment_status = 'completed'
    ''', (user_id,)).fetchall()
    
    # If no purchases, recommend from most popular categories
    if not purchased_categories:
        recommendations = db.execute('''
            SELECT DISTINCT p.*, COUNT(o.id) as order_count
            FROM products p
            LEFT JOIN orders o ON p.id = o.product_id
            WHERE p.user_id != ?
            GROUP BY p.id
            ORDER BY order_count DESC, p.created_at DESC
            LIMIT 6
        ''', (user_id,)).fetchall()
    else:
        # Recommend products from similar categories
        categories = [row['category'] for row in purchased_categories]
        placeholders = ','.join('?' * len(categories))
        
        recommendations = db.execute(f'''
            SELECT DISTINCT p.* FROM products p
            WHERE p.category IN ({placeholders})
            AND p.user_id != ?
            AND p.id NOT IN (
                SELECT product_id FROM orders WHERE buyer_id = ?
            )
            ORDER BY p.created_at DESC
            LIMIT 6
        ''', categories + [user_id, user_id]).fetchall()
    
    # If less than 6 recommendations, fill with latest products
    current_count = len(recommendations) if recommendations else 0
    if current_count < 6:
        more_products = db.execute('''
            SELECT * FROM products
            WHERE user_id != ?
            AND id NOT IN (
                SELECT product_id FROM orders WHERE buyer_id = ?
            )
            ORDER BY created_at DESC
            LIMIT ?
        ''', (user_id, user_id, 6 - current_count)).fetchall()
        
        if recommendations:
            existing_ids = {row['id'] for row in recommendations}
            recommendations = list(recommendations) + [p for p in more_products if p['id'] not in existing_ids]
        else:
            recommendations = more_products
    
    db.close()
    return recommendations

def get_user_browsing_history(user_id):
    """Get products user has viewed (simulated by checking product details views)"""
    db = get_db()
    # For now, we'll recommend based on purchased categories
    # In a production app, you'd track page views
    recommendations = get_buyer_recommendations(user_id)
    db.close()
    return recommendations

# Context Processors
@app.context_processor
def inject_user_data():
    """Inject user-specific data into all templates"""
    context = {
        'categories': CATEGORIES,
        'unread_count': 0,
        'user_is_admin': False
    }
    
    if 'user_id' in session:
        context['unread_count'] = get_unread_notification_count(session['user_id'])
        db = get_db()
        user = db.execute('SELECT is_admin FROM users WHERE id = ?', (session['user_id'],)).fetchone()
        db.close()
        context['user_is_admin'] = user and user['is_admin']
    
    return context

# Routes
@app.route('/api/products/search')
def api_search():
    query = request.args.get('q', '')
    category = request.args.get('category', '')
    min_price = request.args.get('min_price', 0, type=float)
    max_price = request.args.get('max_price', 10000, type=float)
    min_eco = request.args.get('min_eco', 0, type=int)
    
    db = get_db()
    sql = '''
        SELECT p.*, u.username as seller_name 
        FROM products p 
        JOIN users u ON p.user_id = u.id 
        WHERE (p.name LIKE ? OR p.description LIKE ?)
        AND p.price >= ? AND p.price <= ?
        AND p.eco_score >= ?
    '''
    params = [f'%{query}%', f'%{query}%', min_price, max_price, min_eco]
    
    if category and category != 'All':
        sql += ' AND p.category = ?'
        params.append(category)
        
    products = db.execute(sql, params).fetchall()
    db.close()
    
    return jsonify([dict(row) for row in products])

@app.route('/api/products/recommendations')
@login_required
def api_recommendations():
    recommendations = get_buyer_recommendations(session['user_id'])
    return jsonify([dict(row) for row in recommendations])

@app.route('/api/seller/stats')
@login_required
def api_seller_stats():
    db = get_db()
    user_id = session['user_id']
    
    # Total sales
    total_sales = db.execute('''
        SELECT SUM(p.price) as total
        FROM orders o
        JOIN products p ON o.product_id = p.id
        WHERE p.user_id = ? AND o.payment_status = 'completed'
    ''', (user_id,)).fetchone()['total'] or 0
    
    # Items sold
    items_sold = db.execute('''
        SELECT COUNT(*) as count FROM orders o
        JOIN products p ON o.product_id = p.id
        WHERE p.user_id = ? AND o.payment_status = 'completed'
    ''', (user_id,)).fetchone()['count']
    
    # Eco points
    user = db.execute('SELECT green_points FROM users WHERE id = ?', (user_id,)).fetchone()
    
    # Simulated sales data for chart
    sales_chart = [40, 70, 45, 90, 65, 80, 50] # Last 7 days
    
    db.close()
    return jsonify({
        'total_sales': total_sales,
        'items_sold': items_sold,
        'eco_points': user['green_points'] if user else 0,
        'sales_chart': sales_chart
    })

@app.route('/api/user/impact')
@login_required
def api_user_impact():
    db = get_db()
    user_id = session['user_id']
    
    # Calculate carbon saved: 5kg per reused item
    items_bought = db.execute('SELECT COUNT(*) as count FROM orders WHERE buyer_id = ? AND payment_status = "completed"', (user_id,)).fetchone()['count']
    items_sold = db.execute('''
        SELECT COUNT(*) as count FROM orders o
        JOIN products p ON o.product_id = p.id
        WHERE p.user_id = ? AND o.payment_status = 'completed'
    ''', (user_id,)).fetchone()['count']
    
    carbon_saved = (items_bought + items_sold) * 5
    
    badges = db.execute('SELECT * FROM user_badges WHERE user_id = ?', (user_id,)).fetchall()
    
    db.close()
    return jsonify({
        'carbon_saved_kg': carbon_saved,
        'trees_equivalent': round(carbon_saved / 20, 1), # 20kg per tree/year
        'badges': [dict(b) for b in badges],
        'green_points': items_bought * 10 # 10 points per purchase
    })

@app.route('/api/chatbot/ask', methods=['POST'])
def api_chatbot_ask():
    data = request.get_json() or {}
    question = data.get('question', '')
    product_id = data.get('product_id')
    return ai_chatbot()

import random
import difflib

def parse_intent_and_entities(question):
    q = question.lower()
    data = {
        'intent': 'unknown',
        'category': None,
        'max_price': None,
        'keywords': None,
    }

    # greetings
    if any(w in q for w in ['hello', 'hi', 'hey', 'good morning', 'good evening', 'greetings']):
        data['intent'] = 'greetings'
        return data

    # order tracking
    if any(w in q for w in ['where is my order', 'track order', 'order status', 'order tracking', 'where is my order']):
        data['intent'] = 'order_tracking'
        return data

    # selling help
    if any(w in q for w in ['sell item', 'sell', 'list item', 'how to sell', 'put up for sale', 'sell product']):
        data['intent'] = 'selling_help'
        return data

    # parse price
    import re
    price = None
    match = re.search(r'under\s*[₹rs]*\s*(\d+)', q)
    if not match:
        match = re.search(r'below\s*[₹rs]*\s*(\d+)', q)
    if match:
        price = float(match.group(1))
        data['max_price'] = price

    # detect category names in question (support singular forms)
    for cat in CATEGORIES:
        cat_low = cat.lower()
        cat_singular = cat_low.rstrip('s')
        if cat_low in q or cat_singular in q:
            data['category'] = cat
            break

    # if explicit query contains product-related words
    if any(w in q for w in ['show me', 'find', 'search', 'under', 'electronics', 'books', 'price', 'filter']):
        data['intent'] = 'product_search'

    # search-guidance phrases
    if any(w in q for w in ['how to find', 'how do i find', 'where can i find', 'find book']):
        data['intent'] = 'search_help'

    # category search if category present
    if data['category'] and data['intent'] == 'unknown':
        data['intent'] = 'category_search'

    # price filter override
    if data['max_price'] is not None and data['intent'] == 'unknown':
        data['intent'] = 'price_filter'

    # user query keywords
    data['keywords'] = question
    return data


def search_products(category=None, max_price=None, keywords=None, limit=6):
    db = get_db()
    query = "SELECT id, name, price, image FROM products WHERE status='available'"
    params = []
    if category:
        query += " AND lower(category)=?"
        params.append(category.lower())
    if max_price is not None:
        query += " AND price <= ?"
        params.append(max_price)
    if keywords and 'under' not in keywords.lower() and 'category' not in keywords.lower():
        query += " AND lower(name) LIKE ?"
        params.append(f"%{keywords.lower()}%")
    query += " ORDER BY created_at DESC LIMIT ?"
    params.append(limit)
    rows = db.execute(query, params).fetchall()
    db.close()
    return rows

@app.route('/chatbot')
def chatbot_page():
    return render_template('chatbot.html')

@app.route('/ai-chatbot', methods=['POST'])
def ai_chatbot():
    data = request.get_json() or {}
    question = data.get('question', '').strip()
    product_id = data.get('product_id')
    user_id = session.get('user_id')

    if user_id and question:
        save_chatbot_message(user_id, 'user', question)

    if not question:
        answer = "Hello! I'm EcoBot. I can help you find products, track orders, and sell items quickly. Try: 'show me electronics under 500'"
        quick_buttons = [
            {'label': 'Browse Products', 'action': 'browse_products'},
            {'label': 'Sell Item', 'action': 'sell_item'},
            {'label': 'My Orders', 'action': 'my_orders'}
        ]
        if user_id:
            save_chatbot_message(user_id, 'bot', answer)
        return jsonify({'answer': answer, 'quick_buttons': quick_buttons})

    parsed = parse_intent_and_entities(question)
    intent = parsed['intent']
    category = parsed.get('category')
    max_price = parsed.get('max_price')
    keywords = parsed.get('keywords')

    answer = None
    cards = []
    quick_buttons = [
        {'label': 'Browse Products', 'action': 'browse_products'},
        {'label': 'Sell Item', 'action': 'sell_item'},
        {'label': 'My Orders', 'action': 'my_orders'}
    ]

    if intent == 'greetings':
        answer = "Hi there! I'm EcoBot. You can ask me for product search, order status, or selling help."

    elif intent == 'order_tracking':
        if not user_id:
            answer = "Please log in to track your orders."
        else:
            db = get_db()
            latest = db.execute('''
                SELECT o.id, o.status, o.order_date, p.name
                FROM orders o
                JOIN products p ON o.product_id = p.id
                WHERE o.buyer_id = ?
                ORDER BY o.order_date DESC LIMIT 1
            ''', (user_id,)).fetchone()
            db.close()
            if latest:
                answer = f"Your latest order #{latest['id']} for {latest['name']} is currently '{latest['status']}'."
            else:
                answer = "I couldn't find any orders for your account yet. Try placing an order first."

    elif intent == 'selling_help':
        answer = "To sell, click 'Sell Item' in the navbar. Add a title, description, price, and category, then publish. I can show you the Sell page."

    elif intent == 'search_help':
        if category:
            answer = f"You can find {category} by searching in the category page, or I can list matching products here. Try 'show me {category.lower()} under 500'."
        else:
            answer = "You can find products by typing queries like 'show me books under 500' or browse categories from the homepage."

    elif intent in ['product_search', 'category_search', 'price_filter']:
        if not category and any(c.lower() in question.lower() for c in CATEGORIES):
            for c in CATEGORIES:
                if c.lower() in question.lower():
                    category = c
                    break
        search_keyword = None
        if question and 'under' not in question.lower() and 'show me' in question.lower():
            # attempt free text matching
            search_keyword = question
        products = search_products(category=category, max_price=max_price, keywords=search_keyword)

        if products:
            if intent == 'price_filter':
                answer = f"Here are products{(' in ' + category) if category else ''} under ₹{int(max_price)} 👍"
            elif intent == 'category_search':
                answer = f"Here are some {category} products you can buy now 👇"
            else:
                answer = "I found these products for you. Check them out:"

            cards = [
                {
                    'title': p['name'],
                    'price': p['price'],
                    'image': p['image'] or '/static/default.png',
                    'url': url_for('product_detail', product_id=p['id'])
                }
                for p in products
            ]
        else:
            if max_price and category:
                answer = f"I couldn't find {category} under ₹{int(max_price)}. Try increasing your budget or broadening the category."
            elif category:
                answer = f"No active listings found for {category} right now. Try another category or keyword."
            else:
                answer = "I couldn't find matching products. Try: 'show me books under 500' or 'find electronics'."

    else:
        # fallback in improved style
        if any(w in question.lower() for w in ['how to find', 'how do i find', 'find book', 'find electronics']):
            answer = "You can use search terms in chat like 'show me books under 500' or browse by category from the home page."
        else:
            answer = "I didn't quite get that. Try: 'show me electronics under 100', 'where is my order', or 'sell item'."

    if user_id and answer:
        save_chatbot_message(user_id, 'bot', answer)

    return jsonify({'answer': answer, 'cards': cards, 'quick_buttons': quick_buttons})

# Create chatbot uploads folder if it doesn't exist
CHATBOT_UPLOAD_FOLDER = os.path.join(app.config['UPLOAD_FOLDER'], 'chatbot')
os.makedirs(CHATBOT_UPLOAD_FOLDER, exist_ok=True)

@app.route('/ai-chatbot/upload', methods=['POST'])
def ai_chatbot_upload():
    if 'image' not in request.files:
        return jsonify({'error': 'No image provided'}), 400
    
    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'No image selected'}), 400
    
    if file and '.' in file.filename and file.filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS:
        try:
            filename = secure_filename(f"chat_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}")
            filepath = os.path.join(CHATBOT_UPLOAD_FOLDER, filename)
            file.save(filepath)

            responses = [
                "Nice photo! I couldn't identify the exact item, but it looks reusable. You can describe it for better results.",
                "Thanks for sharing the image. I couldn't extract a product type from this photo. Try typing your product details instead.",
                "I see an item in your image. If you describe what it is, I can help find matching product listings."
            ]

            return jsonify({
                'answer': random.choice(responses),
                'image_url': f"/static/uploads/chatbot/{filename}"
            })
        except Exception:
            return jsonify({'error': "I couldn't process the image. You can try describing the product."}), 500
    return jsonify({'error': "I couldn't process the image. You can try describing the product."}), 400

@app.route('/')
def index():
    db = get_db()
    products = db.execute(
        'SELECT p.*, u.username as seller_name FROM products p JOIN users u ON p.user_id = u.id ORDER BY p.created_at DESC LIMIT 12'
    ).fetchall()
    db.close()
    sustainability_stats = get_sustainability_stats()
    return render_template('index.html', 
                         products=products, 
                         categories=CATEGORIES,
                         sustainability_stats=sustainability_stats)

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        location = request.form.get('location', '')
        phone = request.form.get('phone', '')
        
        db = get_db()
        error = None
        
        if not username or not email or not password:
            error = 'All fields are required.'
        
        if error is None:
            try:
                db.execute(
                    'INSERT INTO users (username, email, password, location, phone) VALUES (?, ?, ?, ?, ?)',
                    (username, email, generate_password_hash(password), location, phone)
                )
                db.commit()
                flash('Registration successful! Please log in.', 'success')
                return redirect(url_for('login'))
            except sqlite3.IntegrityError:
                error = 'Username or email already exists.'
        
        db.close()
        flash(error, 'danger')
    
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        db = get_db()
        user = db.execute(
            'SELECT * FROM users WHERE username = ?', (username,)
        ).fetchone()
        db.close()
        
        if user and check_password_hash(user['password'], password):
            session.clear()
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash('Login successful!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid username or password.', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/add-product', methods=['GET', 'POST'])
@login_required
def add_product():
    # Check subscription status
    subscription = check_user_subscription(session['user_id'])
    if not subscription:
        flash('You need an active subscription to list products.', 'warning')
        return redirect(url_for('subscription_plans'))
    
    if request.method == 'POST':
        # Enforce listing limit from subscription
        subscription = check_user_subscription(session['user_id'])
        if subscription:
            plan_name = subscription['plan_name']
            plan_limit = next((p['product_limit'] for p in SUBSCRIPTION_PLANS.values() if p['name'] == plan_name), None)
            db_check = get_db()
            current_count = db_check.execute('SELECT COUNT(*) as count FROM products WHERE user_id = ?', (session['user_id'],)).fetchone()['count']
            db_check.close()
            if plan_limit is not None and current_count >= plan_limit:
                flash(f'You have reached your listing limit for {plan_name} ({plan_limit} products). Upgrade your plan to list more.', 'warning')
                return redirect(url_for('subscription_plans'))

        name = request.form['name']
        description = request.form['description']
        price = float(request.form['price'])
        category = request.form['category']
        location = request.form['location']
        condition = request.form.get('condition', 'used')
        images = request.files.getlist('images')
        
        if not name or not price or not category or not location:
            flash('All required fields must be filled.', 'danger')
            return redirect(request.url)
        
        # Calculate a random eco-score for now
        import random
        eco_score = random.randint(60, 95)
        
        # Save primary image
        primary_image = None
        if images and images[0].filename != '':
            primary_image = secure_filename(f"{datetime.now().timestamp()}_{images[0].filename}")
            images[0].save(os.path.join(app.config['UPLOAD_FOLDER'], primary_image))
        
        new_product = Product(
            user_id=session['user_id'],
            name=name,
            description=description,
            price=price,
            category=category,
            location=location,
            image=primary_image,
            eco_score=eco_score,
            condition=condition
        )
        db.session.add(new_product)
        db.session.flush() # Get product ID
        
        # Save additional images
        for i, img in enumerate(images):
            if i > 0 and img.filename != '':
                img_filename = secure_filename(f"{datetime.now().timestamp()}_{i}_{img.filename}")
                img.save(os.path.join(app.config['UPLOAD_FOLDER'], img_filename))
                product_img = ProductImage(product_id=new_product.id, image_url=img_filename)
                db.session.add(product_img)
        
        db.session.commit()
        
        # Internal notification to all users (simulated)
        # notify_all_buyers_of_new_product(new_product.id, name, session['user_id'])
        
        flash('Product listed successfully!', 'success')
        return redirect(url_for('dashboard'))
        
    return render_template('add_product.html', categories=CATEGORIES)

@app.route('/dashboard')
@login_required
def dashboard():
    user_id = session['user_id']
    products = Product.query.filter_by(user_id=user_id).order_by(Product.created_at.desc()).all()
    
    # Format for template (expects strings for created_at traditionally in this app)
    formatted_products = []
    for p in products:
        formatted_products.append({
            'id': p.id,
            'name': p.name,
            'description': p.description,
            'price': p.price,
            'category': p.category,
            'location': p.location,
            'image': p.image,
            'status': p.status,
            'created_at': p.created_at.strftime('%Y-%m-%d') if p.created_at else 'N/A'
        })
    
    # Get user's sales/orders info
    # Sales where user is seller (using products listed by user)
    sales_count = Order.query.join(Product).filter(Product.user_id == user_id, Order.payment_status == 'completed').count()
    
    # Get sustainability stats for context
    sustainability_stats = get_sustainability_stats()
    
    # Get product count limit
    subscription = check_user_subscription(user_id)
    product_limit = 0
    if subscription:
        # handle list-like subscription if it came from get_db
        plan_name = subscription['plan_name'] if isinstance(subscription, sqlite3.Row) else subscription.plan_name
        for plan_key, plan in SUBSCRIPTION_PLANS.items():
            if plan['name'] == plan_name:
                product_limit = plan['product_limit']
                break
    
    return render_template('dashboard.html', 
                         products=formatted_products,
                         sales_count=sales_count,
                         sustainability_stats=sustainability_stats,
                         product_limit=product_limit)

@app.route('/product/<int:product_id>')
def product_detail(product_id):
    db = get_db()
    product = db.execute(
        'SELECT p.*, u.username, u.location, u.email, u.phone FROM products p JOIN users u ON p.user_id = u.id WHERE p.id = ?',
        (product_id,)
    ).fetchone()
    
    # Get all product images
    product_images = db.execute(
        'SELECT image_url FROM product_images WHERE product_id = ? ORDER BY created_at ASC',
        (product_id,)
    ).fetchall()
    
    db.close()
    
    if product is None:
        flash('Product not found.', 'danger')
        return redirect(url_for('index'))
    
    # Get product rating
    rating_info = get_product_rating(product_id)
    
    # Get all reviews
    reviews = get_product_reviews(product_id)
    
    # Check if user has wishlisted this product
    is_wishlisted = False
    if 'user_id' in session:
        db = get_db()
        wishlist_item = db.execute(
            'SELECT * FROM favorites WHERE user_id = ? AND product_id = ?',
            (session['user_id'], product_id)
        ).fetchone()
        db.close()
        is_wishlisted = wishlist_item is not None
    
    # Combine primary image with additional images
    all_images = []
    if product['image']:
        all_images.append(product['image'])
    for img in product_images:
        if img['image_url'] not in all_images:
            all_images.append(img['image_url'])
    
    return render_template('productdetails.html', 
                         product=product, 
                         product_images=all_images,
                         rating_info=rating_info,
                         reviews=reviews,
                         is_wishlisted=is_wishlisted)

@app.route('/edit-product/<int:product_id>', methods=['GET', 'POST'])
@login_required
def edit_product(product_id):
    product = Product.query.get_or_404(product_id)
    
    # Security check: User must be the seller
    if product.user_id != session['user_id']:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        product.name = request.form['name']
        product.description = request.form['description']
        product.price = request.form['price']
        product.category = request.form['category']
        product.location = request.form['location']
        images = request.files.getlist('images')
        
        # Handle primary image
        if images and images[0].filename and allowed_file(images[0].filename):
            filename = secure_filename(images[0].filename)
            filename = f"{datetime.now().timestamp()}_{filename}"
            images[0].save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            product.image = filename
        
        # Handle additional images (skip first one as it's primary)
        for idx, image in enumerate(images[1:]):
            if image and image.filename and allowed_file(image.filename):
                filename = secure_filename(image.filename)
                filename = f"{datetime.now().timestamp()}_{idx+1}_{filename}"
                image.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                new_img = ProductImage(product_id=product.id, image_url=filename)
                db.session.add(new_img)
        
        db.session.commit()
        flash('Product updated successfully!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('edit_product.html', product=product, categories=CATEGORIES, product_images=product.additional_images)

@app.route('/delete-product/<int:product_id>', methods=['POST'])
@login_required
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    
    if product.user_id != session['user_id']:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('dashboard'))
    
    # Delete associated images from filesystem? (optional, skipping for now to be safe)
    # Delete from DB
    db.session.delete(product)
    db.session.commit()
    
    flash('Product deleted successfully!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/mark-sold/<int:product_id>', methods=['POST'])
@login_required
def mark_sold(product_id):
    """Mark a product as sold"""
    product = Product.query.get_or_404(product_id)
    
    if product.user_id != session['user_id']:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('dashboard'))
    
    product.status = 'sold'
    db.session.commit()
    
    flash('Product marked as sold!', 'success')
    return redirect(url_for('dashboard'))

def create_admin_user(username, email, password, location=''):
    """Create an admin user from command line using SQLAlchemy"""
    with app.app_context():
        try:
            # Check if user already exists
            existing_user = User.query.filter((User.username == username) | (User.email == email)).first()
            if existing_user:
                print(f'Error: User with username "{username}" or email "{email}" already exists.')
                return False
            
            # Create the user
            hashed_password = generate_password_hash(password)
            new_user = User(
                username=username,
                email=email,
                password=hashed_password,
                location=location,
                is_admin=True
            )
            db.session.add(new_user)
            db.session.commit()
            print(f'Admin user "{username}" created successfully!')
            return True
        except Exception as e:
            print(f'Error creating admin user: {str(e)}')
            db.session.rollback()
            return False

# Cart & Review Routes (Consolidated below)

@app.route('/search')
def search():
    query = request.args.get('q', '')
    category = request.args.get('category', '')
    location = request.args.get('location', '')
    min_price = request.args.get('min_price', type=float)
    max_price = request.args.get('max_price', type=float)
    sort = request.args.get('sort', 'newest')
    
    db = get_db()
    sql = 'SELECT p.*, u.username FROM products p JOIN users u ON p.user_id = u.id WHERE p.status = ?'
    params = ['available']
    
    if query:
        sql += ' AND (p.name LIKE ? OR p.description LIKE ?)'
        params.extend([f'%{query}%', f'%{query}%'])
    
    if category:
        sql += ' AND p.category = ?'
        params.append(category)
    
    if location:
        sql += ' AND p.location LIKE ?'
        params.append(f'%{location}%')
    
    if min_price is not None:
        sql += ' AND p.price >= ?'
        params.append(min_price)
    
    if max_price is not None:
        sql += ' AND p.price <= ?'
        params.append(max_price)
    
    if sort == 'price_low':
        sql += ' ORDER BY p.price ASC'
    elif sort == 'price_high':
        sql += ' ORDER BY p.price DESC'
    else:
        sql += ' ORDER BY p.created_at DESC'
    
    products = db.execute(sql, params).fetchall()
    db.close()
    
    return render_template('search.html', 
                         products=products, 
                         query=query, 
                         category=category,
                         location=location,
                         min_price=min_price or '',
                         max_price=max_price or '',
                         sort=sort,
                         categories=CATEGORIES)

@app.route('/category/<category_name>')
def category(category_name):
    if category_name not in CATEGORIES:
        flash('Category not found.', 'danger')
        return redirect(url_for('index'))
    
    db = get_db()
    products = db.execute(
        'SELECT * FROM products WHERE category = ? ORDER BY created_at DESC',
        (category_name,)
    ).fetchall()
    db.close()
    
    return render_template('category.html', products=products, category=category_name, categories=CATEGORIES)

@app.route('/buy-items')
def buy_items():
    """Display all available products with filtering options (excluding seller's own products)"""
    category = request.args.get('category', '')
    location = request.args.get('location', '')
    min_price = request.args.get('min_price', type=float)
    max_price = request.args.get('max_price', type=float)
    sort = request.args.get('sort', 'newest')
    
    db = get_db()
    
    # Add featured filter
    is_featured = request.args.get('featured')
    
    # Exclude seller's own products
    if 'user_id' in session:
        sql = 'SELECT p.*, u.username FROM products p JOIN users u ON p.user_id = u.id WHERE p.status = ? AND p.user_id != ?'
        params = ['available', session['user_id']]
    else:
        sql = 'SELECT p.*, u.username FROM products p JOIN users u ON p.user_id = u.id WHERE p.status = ?'
        params = ['available']
        
    if is_featured == '1':
        sql += ' AND p.is_featured = 1'
    
    if category:
        sql += ' AND p.category = ?'
        params.append(category)
    
    if location:
        sql += ' AND p.location LIKE ?'
        params.append(f'%{location}%')
    
    if min_price is not None:
        sql += ' AND p.price >= ?'
        params.append(min_price)
    
    if max_price is not None:
        sql += ' AND p.price <= ?'
        params.append(max_price)
    
    if sort == 'price_low':
        sql += ' ORDER BY p.price ASC'
    elif sort == 'price_high':
        sql += ' ORDER BY p.price DESC'
    else:
        sql += ' ORDER BY p.created_at DESC'
    
    products = db.execute(sql, params).fetchall()
    
    # Get unique locations for filter dropdown
    all_products = db.execute('SELECT DISTINCT location FROM products WHERE status = ? ORDER BY location', 
                              ('available',)).fetchall()
    locations = [row['location'] for row in all_products if row['location']]
    
    db.close()
    
    return render_template('buy_items.html', 
                         products=products,
                         category=category,
                         location=location,
                         min_price=min_price or '',
                         max_price=max_price or '',
                         sort=sort,
                         is_featured=is_featured == '1',
                         categories=CATEGORIES,
                         locations=locations)

@app.route('/remove-from-cart/<int:product_id>', methods=['POST'])
@login_required
def remove_from_cart(product_id):
    if 'cart' in session:
        if product_id in session['cart']:
            session['cart'].remove(product_id)
            session.modified = True
            flash('Item removed from cart.', 'info')
    return redirect(url_for('cart'))

@app.route('/add-review/<int:product_id>', methods=['POST'])
@login_required
def add_review(product_id):
    rating = request.form.get('rating', type=int)
    review_text = request.form.get('review_text')
    
    review = Review(
        product_id=product_id,
        buyer_id=session['user_id'],
        rating=rating,
        review_text=review_text
    )

    db.session.add(review)
    db.session.commit()
    
    flash('Review submitted successfully!', 'success')
    return redirect(url_for('product_detail', product_id=product_id))

@app.route('/seller-profile/<int:user_id>')
def seller_profile(user_id):
    seller = User.query.get_or_404(user_id)
    return render_template('seller_profile.html', seller=seller)

@app.route('/add-to-cart/<int:product_id>', methods=['POST'])
@login_required
def add_to_cart(product_id):
    if 'cart' not in session:
        session['cart'] = []
    
    if product_id not in session['cart']:
        session['cart'].append(product_id)
        session.modified = True
        
        if request.headers.get('Content-Type') == 'application/json':
            return jsonify({'success': True, 'message': 'Product added to cart'})
            
        flash('Added to cart!', 'success')
    else:
        if request.headers.get('Content-Type') == 'application/json':
            return jsonify({'success': False, 'error': 'Already in cart'})
        flash('Item already in cart.', 'info')
    
    return redirect(url_for('product_detail', product_id=product_id))

@app.route('/cart')
@login_required
def cart():
    cart_ids = session.get('cart', [])
    products = Product.query.filter(Product.id.in_(cart_ids)).all() if cart_ids else []
    total = sum(p.price for p in products)
    return render_template('cart.html', products=products, total=total)

@app.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    cart_ids = session.get('cart', [])
    if not cart_ids:
        flash('Your cart is empty.', 'info')
        return redirect(url_for('cart'))
    
    products = Product.query.filter(Product.id.in_(cart_ids)).all()
    total = sum(p.price for p in products)
    
    if request.method == 'POST':
        # Create Order
        new_order = Order(
            buyer_id=session['user_id'],
            total_price=total,
            status='Pending',
            payment_status='pending'
        )
        # For legacy compatibility, if it's a single item ordere, set product_id
        if len(products) == 1:
            new_order.product_id = products[0].id
            
        db.session.add(new_order)
        db.session.flush()
        
        for p in products:
            item = OrderItem(
                order_id=new_order.id,
                product_id=p.id,
                price=p.price
            )
            db.session.add(item)
            p.status = 'sold'
        
        db.session.commit()
        session['cart'] = []
        session.modified = True
        
        # Create Notification
        notif = Notification(
            user_id=session['user_id'],
            message=f"Order #{new_order.id} placed successfully for ${total:.2f}."
        )
        db.session.add(notif)
        db.session.commit()
        
        flash('Order placed successfully!', 'success')
        return redirect(url_for('my_orders'))
        
    return render_template('checkout.html', products=products, total=total)

@app.context_processor
def inject_notifications():
    if 'user_id' in session:
        unread_count = Notification.query.filter_by(user_id=session['user_id'], is_read=False).count()
        notifications = Notification.query.filter_by(user_id=session['user_id']).order_by(Notification.created_at.desc()).limit(5).all()
        return dict(unread_notifications_count=unread_count, recent_notifications=notifications)
    return dict(unread_notifications_count=0, recent_notifications=[])

# Removed duplicate /notifications/mark-read route

@app.route('/notifications')
@login_required
def notifications():
    # Mark all notifications as read when viewing the notifications page
    Notification.query.filter_by(user_id=session['user_id'], is_read=False).update({Notification.is_read: True})
    db.session.commit()
    
    notifs = Notification.query.filter_by(user_id=session['user_id']).order_by(Notification.created_at.desc()).all()
    return render_template('notifications.html', notifications=notifs)

@app.route('/api/notifications')
@login_required
def get_notifications_json():
    """Get notifications as JSON for bell dropdown"""
    notifs = Notification.query.filter_by(user_id=session['user_id']).order_by(Notification.created_at.desc()).limit(8).all()
    unread_count = Notification.query.filter_by(user_id=session['user_id'], is_read=False).count()
    
    notifications_list = []
    for n in notifs:
        notifications_list.append({
            'id': n.id,
            'title': 'Notification', # Default title if not in model
            'message': n.message,
            'product_id': n.product_id,
            'created_at': n.created_at.strftime('%Y-%m-%d %H:%M') if n.created_at else 'N/A',
            'is_read': n.is_read
        })
    
    return jsonify({
        'success': True,
        'notifications': notifications_list,
        'unread_count': unread_count
    })

@app.route('/notification/click/<int:notification_id>')
@login_required
def notification_click(notification_id):
    """Handle notification click"""
    notification = Notification.query.get_or_404(notification_id)
    if notification.user_id != session['user_id']:
        abort(403)
        
    notification.is_read = True
    db.session.commit()
    
    if notification.product_id:
        return redirect(url_for('product_detail', product_id=notification.product_id))
    return redirect(url_for('notifications'))

@app.route('/admin')
@login_required
def admin_dashboard():
    # Only allow admin users
    user = User.query.get(session['user_id'])
    if not user.is_admin:
        flash('Access denied. Admins only.', 'danger')
        return redirect(url_for('index'))
    
    users_count = User.query.count()
    products_count = Product.query.count()
    orders_count = Order.query.count()
    
    recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
    recent_products = Product.query.order_by(Product.created_at.desc()).limit(5).all()
    
    return render_template('admin_dashboard.html', 
                         users_count=users_count, 
                         products_count=products_count, 
                         orders_count=orders_count,
                         recent_users=recent_users,
                         recent_products=recent_products)

@app.route('/admin/users')
@admin_required
def admin_users():
    users = User.query.order_by(User.created_at.desc()).all()
    # Format for template which expects dict-like access and product_count
    formatted_users = []
    for u in users:
        formatted_users.append({
            'id': u.id,
            'username': u.username,
            'email': u.email,
            'location': u.location,
            'is_admin': u.is_admin,
            'created_at': u.created_at.strftime('%Y-%m-%d') if u.created_at else 'N/A',
            'product_count': len(u.products)
        })
    return render_template('admin_users.html', users=formatted_users)

@app.route('/admin/users/make-admin/<int:user_id>', methods=['POST'])
@admin_required
def make_user_admin(user_id):
    user = User.query.get_or_404(user_id)
    user.is_admin = True
    db.session.commit()
    flash(f'User {user.username} is now an admin.', 'success')
    return redirect(url_for('admin_users'))

@app.route('/admin/users/remove-admin/<int:user_id>', methods=['POST'])
@admin_required
def remove_user_admin(user_id):
    if user_id == session['user_id']:
        flash('You cannot remove your own admin status.', 'danger')
        return redirect(url_for('admin_users'))
    user = User.query.get_or_404(user_id)
    user.is_admin = False
    db.session.commit()
    flash(f'User {user.username} is no longer an admin.', 'info')
    return redirect(url_for('admin_users'))

@app.route('/admin/products')
@admin_required
def admin_products():
    products = Product.query.order_by(Product.created_at.desc()).all()
    # Format for template compatibility
    formatted_products = []
    for p in products:
        formatted_products.append({
            'id': p.id,
            'name': p.name,
            'price': p.price,
            'category': p.category,
            'status': p.status,
            'created_at': p.created_at.strftime('%Y-%m-%d') if p.created_at else 'N/A',
            'username': p.seller.username if p.seller else 'Unknown'
        })
    return render_template('admin_products.html', products=formatted_products)

@app.route('/admin/orders')
@admin_required
def admin_orders():
    orders = Order.query.order_by(Order.created_at.desc()).all()
    # Format for template compatibility
    formatted_orders = []
    for o in orders:
        formatted_orders.append({
            'id': o.id,
            'order_date': o.created_at.strftime('%Y-%m-%d %H:%M') if o.created_at else 'N/A',
            'status': o.status,
            'total': o.total_price,
            'buyer_name': o.buyer.username if o.buyer else 'Unknown'
        })
    return render_template('admin_orders.html', orders=formatted_orders)

@app.route('/admin/subscriptions')
@admin_required
def admin_subscriptions():
    db = get_db()
    
    # Get subscription statistics
    active_subscriptions = db.execute(
        'SELECT COUNT(*) as count FROM subscriptions WHERE status = ? AND expiry_date > datetime("now")',
        ('active',)
    ).fetchone()['count']
    
    subscriptions_revenue = db.execute(
        'SELECT SUM(price) as total FROM subscriptions WHERE status = ? AND expiry_date > datetime("now")',
        ('active',)
    ).fetchone()['total'] or 0
    
    # Get subscription breakdown by plan
    plan_stats = db.execute('''
        SELECT plan_name, COUNT(*) as count, SUM(price) as revenue
        FROM subscriptions
        WHERE status = ? AND expiry_date > datetime("now")
        GROUP BY plan_name
    ''', ('active',)).fetchall()
    
    # Get recent subscriptions
    recent_subscriptions = db.execute('''
        SELECT s.id, s.plan_name, s.price, s.start_date, s.expiry_date,
               u.username, u.email
        FROM subscriptions s
        JOIN users u ON s.user_id = u.id
        ORDER BY s.start_date DESC
        LIMIT 10
    ''').fetchall()
    
    db.close()
    
    return render_template('admin_subscriptions.html',
                         active_subscriptions=active_subscriptions,
                         subscriptions_revenue=subscriptions_revenue,
                         plan_stats=plan_stats,
                         recent_subscriptions=recent_subscriptions)

@app.route('/buy/<int:product_id>', methods=['POST'])
@login_required
def buy_product(product_id):
    db = get_db()
    product = db.execute('SELECT * FROM products WHERE id = ?', (product_id,)).fetchone()
    db.close()
    
    if product is None:
        flash('Product not found.', 'danger')
        return redirect(url_for('index'))
    
    if product['user_id'] == session['user_id']:
        flash('You cannot buy your own products.', 'warning')
        return redirect(url_for('product_detail', product_id=product_id))
    
    # Redirect to payment initiation
    return redirect(url_for('initiate_payment', product_id=product_id))

@app.route('/my-orders')
@login_required
def my_orders():
    user_id = session['user_id']
    orders_list = Order.query.filter_by(buyer_id=user_id).order_by(Order.created_at.desc()).all()
    
    formatted_orders = []
    for o in orders_list:
        formatted_orders.append({
            'id': o.id,
            'status': o.status,
            'order_date': o.created_at.strftime('%Y-%m-%d') if o.created_at else 'N/A',
            'payment_status': o.payment_status,
            'razorpay_payment_id': None, # Add if needed
            'name': o.product.name if o.product else 'Unknown Product',
            'price': o.product.price if o.product else 0,
            'image': o.product.image if o.product else None,
            'username': o.product.seller.username if o.product and o.product.seller else 'Unknown'
        })
    
    return render_template('my_orders.html', orders=formatted_orders)

@app.route('/seller-orders')
@login_required
def seller_orders():
    user_id = session['user_id']
    
    # Get all purchase requests (orders where user is the seller)
    seller_orders_list = Order.query.join(Product).filter(Product.user_id == user_id).order_by(Order.created_at.desc()).all()
    
    formatted_orders = []
    for o in seller_orders_list:
        formatted_orders.append({
            'id': o.id,
            'status': o.status.lower(), # template expects lowercase
            'order_date': o.created_at.strftime('%Y-%m-%d') if o.created_at else 'N/A',
            'payment_status': o.payment_status,
            'razorpay_payment_id': None, # Add if needed
            'name': o.product.name if o.product else 'Unknown Product',
            'price': o.product.price if o.product else 0,
            'image': o.product.image if o.product else None,
            'username': o.buyer.username if o.buyer else 'Unknown',
            'email': o.buyer.email if o.buyer else 'N/A',
            'product_id': o.product_id
        })
    
    # Get all products listed for sale by this seller
    products_for_sale = Product.query.filter_by(user_id=user_id, status='available').order_by(Product.created_at.desc()).all()
    
    formatted_products = []
    for p in products_for_sale:
        formatted_products.append({
            'id': p.id,
            'name': p.name,
            'price': p.price,
            'image': p.image,
            'order_date': p.created_at.strftime('%Y-%m-%d') if p.created_at else 'N/A',
            'status': p.status
        })
    
    return render_template('seller_orders.html', orders=formatted_orders, products=formatted_products)

@app.route('/approve-order/<int:order_id>', methods=['POST'])
@login_required
def approve_order(order_id):
    order = Order.query.get_or_404(order_id)
    
    # Security check: User must be the seller
    if not order.product or order.product.user_id != session['user_id']:
        flash('Unauthorized access or order not found.', 'danger')
        return redirect(url_for('seller_orders'))
        
    order.status = 'approved'
    db.session.commit()
    
    # Notify buyer
    create_notification(order.buyer_id, 'Order Approved', f"Your order for '{order.product.name}' has been approved!", order.product_id)
    
    flash('Order approved!', 'success')
    return redirect(url_for('seller_orders'))

@app.route('/reject-order/<int:order_id>', methods=['POST'])
@login_required
def reject_order(order_id):
    order = Order.query.get_or_404(order_id)
    
    # Security check: User must be the seller
    if not order.product or order.product.user_id != session['user_id']:
        flash('Unauthorized access or order not found.', 'danger')
        return redirect(url_for('seller_orders'))
        
    order.status = 'rejected'
    db.session.commit()
    
    # Notify buyer
    create_notification(order.buyer_id, 'Order Rejected', f"Your order for '{order.product.name}' has been rejected.")
    
    flash('Order rejected!', 'success')
    return redirect(url_for('seller_orders'))

# Payment Routes

@app.route('/initiate-payment/<int:product_id>', methods=['GET', 'POST'])
@login_required
def initiate_payment(product_id):
    if not razorpay_client:
        flash('Payment system not configured. Please check environment variables.', 'danger')
        return redirect(url_for('product_detail', product_id=product_id))
    
    db = get_db()
    product = db.execute('''
        SELECT p.*, u.email, u.username FROM products p
        JOIN users u ON p.user_id = u.id
        WHERE p.id = ?
    ''', (product_id,)).fetchone()
    db.close()
    
    if product is None:
        flash('Product not found.', 'danger')
        return redirect(url_for('index'))
    
    if product['user_id'] == session['user_id']:
        flash('You cannot buy your own products.', 'warning')
        return redirect(url_for('product_detail', product_id=product_id))
    
    # Get buyer email
    db = get_db()
    buyer = db.execute('SELECT email FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    db.close()
    
    # Create Razorpay Order
    try:
        amount_in_paise = int(float(product['price']) * 100)  # Convert to paise
        razorpay_order = razorpay_client.order.create(dict(
            amount=amount_in_paise,
            currency='INR',
            payment_capture='1'
        ))
        
        # Create order in database
        db = get_db()
        cursor = db.cursor()
        cursor.execute('''
            INSERT INTO orders (buyer_id, product_id, status, payment_status, razorpay_order_id)
            VALUES (?, ?, ?, ?, ?)
        ''', (session['user_id'], product_id, 'pending', 'pending', razorpay_order['id']))
        db.commit()
        order_id = cursor.lastrowid
        
        # Create notification for buyer
        create_notification(session['user_id'], 'Payment Pending', f"Purchase initiated for '{product['name']}' - Please complete the payment", product_id)
        
        db.close()
        
        return render_template('payment.html',
                             razorpay_order_id=razorpay_order['id'],
                             razorpay_key_id=RAZORPAY_KEY_ID,
                             amount=product['price'],
                             product_name=product['name'],
                             buyer_email=buyer['email'],
                             buyer_name=session['username'],
                             product_id=product_id,
                             order_id=order_id)
    
    except Exception as e:
        flash(f'Error creating payment: {str(e)}', 'danger')
        return redirect(url_for('product_detail', product_id=product_id))

@app.route('/verify-payment', methods=['POST'])
@login_required
def verify_payment():
    try:
        payment_id = request.form.get('razorpay_payment_id')
        order_id = request.form.get('razorpay_order_id')
        signature = request.form.get('razorpay_signature')
        db_order_id = request.form.get('order_id')
        
        # Verify signature
        message = f"{order_id}|{payment_id}"
        generated_signature = hmac.new(
            RAZORPAY_KEY_SECRET.encode(),
            message.encode(),
            hashlib.sha256
        ).hexdigest()
        
        if generated_signature == signature:
            # Payment successful - Update order
            db = get_db()
            order = db.execute('SELECT product_id FROM orders WHERE id = ?', (db_order_id,)).fetchone()
            product = db.execute('SELECT user_id, name FROM products WHERE id = ?', (order['product_id'],)).fetchone()
            seller = db.execute('SELECT username FROM users WHERE id = ?', (product['user_id'],)).fetchone()
            
            db.execute('''
                UPDATE orders 
                SET payment_status = ?, payment_id = ?, 
                    razorpay_payment_id = ?, razorpay_signature = ?,
                    status = ?
                WHERE id = ? AND buyer_id = ?
            ''', ('completed', payment_id, payment_id, signature, 'pending', db_order_id, session['user_id']))
            db.commit()
            
            # Create notification for seller
            create_notification(product['user_id'], 'New Purchase Request', f"New purchase request for '{product['name']}'", order['product_id'])
            
            # Create notification for buyer
            create_notification(session['user_id'], 'Payment Successful', f"Successfully purchased '{product['name']}' from {seller['username']}. Check your orders.", order['product_id'])
            
            db.close()
            
            flash('Payment successful! Your order has been placed.', 'success')
            return redirect(url_for('payment_success', order_id=db_order_id))
        else:
            # Signature mismatch
            db = get_db()
            db.execute('''
                UPDATE orders SET payment_status = ?
                WHERE id = ? AND buyer_id = ?
            ''', ('failed', db_order_id, session['user_id']))
            db.commit()
            db.close()
            
            flash('Payment verification failed.', 'danger')
            return redirect(url_for('payment_failure', order_id=db_order_id))
    
    except Exception as e:
        flash(f'Error verifying payment: {str(e)}', 'danger')
        return redirect(url_for('my_orders'))

@app.route('/payment-success/<int:order_id>')
@login_required
def payment_success(order_id):
    db = get_db()
    order = db.execute('''
        SELECT o.id, o.razorpay_payment_id, o.order_date, 
               p.name, p.price, p.image, u.username, u.email
        FROM orders o
        JOIN products p ON o.product_id = p.id
        JOIN users u ON p.user_id = u.id
        WHERE o.id = ? AND o.buyer_id = ?
    ''', (order_id, session['user_id'])).fetchone()
    db.close()
    
    if order is None:
        flash('Order not found.', 'danger')
        return redirect(url_for('my_orders'))
    
    return render_template('payment_success.html', order=order)

@app.route('/payment-failure/<int:order_id>')
@login_required
def payment_failure(order_id):
    db = get_db()
    order = db.execute('''
        SELECT o.id, o.product_id, p.name, p.price
        FROM orders o
        JOIN products p ON o.product_id = p.id
        WHERE o.id = ? AND o.buyer_id = ?
    ''', (order_id, session['user_id'])).fetchone()
    db.close()
    
    if order is None:
        flash('Order not found.', 'danger')
        return redirect(url_for('my_orders'))
    
    # Create notification for buyer about payment failure
    create_notification(session['user_id'], 'Payment Failed', f"Payment failed for '{order['name']}' - Please try again", order['product_id'])
    
    return render_template('payment_failure.html', order=order)

# Subscription Routes

@app.route('/subscription')
@app.route('/subscription-plans')
@login_required
def subscription_plans():
    db = get_db()
    user_subscription = db.execute(
        'SELECT * FROM subscriptions WHERE user_id = ? AND status = ? AND expiry_date > datetime("now")',
        (session['user_id'], 'active')
    ).fetchone()
    db.close()
    
    return render_template('subscription.html', 
                         plans=SUBSCRIPTION_PLANS, 
                         user_subscription=user_subscription)

@app.route('/subscribe/<plan_id>', methods=['GET', 'POST'])
@login_required
def subscribe(plan_id):
    if plan_id not in SUBSCRIPTION_PLANS:
        flash('Invalid subscription plan.', 'danger')
        return redirect(url_for('subscription_plans'))
    
    plan = SUBSCRIPTION_PLANS[plan_id]
    
    # Handle free plan - no payment needed
    if plan['price'] == 0:
        try:
            start_date = datetime.now()
            expiry_date = start_date + timedelta(days=plan['duration_days'])
            
            db = get_db()
            db.execute('''
                INSERT INTO subscriptions (user_id, plan_name, price, start_date, expiry_date, status, payment_status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (session['user_id'], plan['name'], plan['price'], start_date, expiry_date, 'active', 'completed'))
            db.commit()
            db.close()
            
            flash(f'Welcome to {plan["name"]}! You can now list up to {plan["product_limit"]} products.', 'success')
            return redirect(url_for('dashboard'))
        except Exception as e:
            flash(f'Error activating free plan: {str(e)}', 'danger')
            return redirect(url_for('subscription_plans'))
    
    # Handle paid plans - redirect to payment method selection
    if not razorpay_client:
        flash('Payment system not configured. Please check environment variables.', 'danger')
        return redirect(url_for('subscription_plans'))
    
    try:
        # Create Razorpay Order for subscription
        amount_in_paise = int(float(plan['price']) * 100)  # Convert to paise
        razorpay_order = razorpay_client.order.create(dict(
            amount=amount_in_paise,
            currency='INR',
            payment_capture='1'
        ))
        
        # Redirect to payment method selection page
        return render_template('select_payment_method.html',
                             razorpay_order_id=razorpay_order['id'],
                             plan_id=plan_id,
                             plan_name=plan['name'],
                             amount=plan['price'])
    
    except Exception as e:
        flash(f'Error creating payment: {str(e)}', 'danger')
        return redirect(url_for('subscription_plans'))

@app.route('/initiate-subscription-payment', methods=['POST'])
@login_required
def initiate_subscription_payment():
    try:
        plan_id = request.form.get('plan_id')
        payment_method = request.form.get('payment_method', 'upi')
        razorpay_order_id = request.form.get('razorpay_order_id')
        
        if plan_id not in SUBSCRIPTION_PLANS:
            flash('Invalid subscription plan.', 'danger')
            return redirect(url_for('subscription_plans'))
        
        plan = SUBSCRIPTION_PLANS[plan_id]
        
        # Get user information
        db = get_db()
        user = db.execute('SELECT email FROM users WHERE id = ?', (session['user_id'],)).fetchone()
        db.close()
        
        # Map payment method to Razorpay method string
        method_mapping = {
            'upi': 'upi',
            'card': 'card',
            'netbanking': 'netbanking',
            'wallet': 'wallet',
            'emi': 'emandate',
            'paylater': 'paylater'
        }
        
        razorpay_method = method_mapping.get(payment_method, 'upi')
        
        # Proceed to payment with selected method
        return render_template('subscription_payment.html',
                             razorpay_order_id=razorpay_order_id,
                             razorpay_key_id=RAZORPAY_KEY_ID,
                             plan_id=plan_id,
                             plan_name=plan['name'],
                             amount=plan['price'],
                             user_email=user['email'],
                             user_name=session['username'],
                             payment_method=payment_method,
                             razorpay_method=razorpay_method)
    
    except Exception as e:
        flash(f'Error processing payment: {str(e)}', 'danger')
        return redirect(url_for('subscription_plans'))

@app.route('/verify-subscription-payment', methods=['POST'])
@login_required
def verify_subscription_payment():
    try:
        payment_id = request.form.get('razorpay_payment_id')
        order_id = request.form.get('razorpay_order_id')
        signature = request.form.get('razorpay_signature')
        plan_id = request.form.get('plan_id')
        
        if plan_id not in SUBSCRIPTION_PLANS:
            flash('Invalid subscription plan.', 'danger')
            return redirect(url_for('subscription_plans'))
        
        # Verify signature
        message = f"{order_id}|{payment_id}"
        generated_signature = hmac.new(
            RAZORPAY_KEY_SECRET.encode(),
            message.encode(),
            hashlib.sha256
        ).hexdigest()
        
        if generated_signature == signature:
            # Payment successful - Create subscription
            plan = SUBSCRIPTION_PLANS[plan_id]
            start_date = datetime.now()
            expiry_date = start_date + timedelta(days=plan['duration_days'])
            
            db = get_db()
            db.execute('''
                INSERT INTO subscriptions (user_id, plan_name, price, start_date, expiry_date, status, razorpay_payment_id)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (session['user_id'], plan['name'], plan['price'], start_date, expiry_date, 'active', payment_id))
            db.execute('''
                INSERT INTO payments (user_id, amount, payment_method, transaction_id, status)
                VALUES (?, ?, ?, ?, ?)
            ''', (session['user_id'], plan['price'], 'razorpay', payment_id, 'completed'))
            db.commit()
            db.close()
            
            flash(f'Subscription to {plan["name"]} successful! You can now list products.', 'success')
            return redirect(url_for('dashboard'))
        else:
            # Signature mismatch
            flash('Payment verification failed.', 'danger')
            return redirect(url_for('subscription_plans'))
    
    except Exception as e:
        flash(f'Error verifying payment: {str(e)}', 'danger')
        return redirect(url_for('subscription_plans'))

@app.route('/my-subscription')
@login_required
def my_subscription():
    db = get_db()
    subscription = db.execute(
        'SELECT * FROM subscriptions WHERE user_id = ? AND status = ? ORDER BY expiry_date DESC LIMIT 1',
        (session['user_id'], 'active')
    ).fetchone()
    db.close()
    
    return render_template('my_subscription.html', subscription=subscription, plans=SUBSCRIPTION_PLANS)


@app.route('/payment-history')
@login_required
def payment_history():
    db = get_db()
    payments = db.execute('''
        SELECT p.id, p.amount, p.payment_method, p.transaction_id, p.status, p.created_at,
               u.username
        FROM payments p
        JOIN users u ON p.user_id = u.id
        WHERE p.user_id = ?
        ORDER BY p.created_at DESC
    ''', (session['user_id'],)).fetchall()
    db.close()
    return render_template('payment_history.html', payments=payments)


# Chat Routes

@app.route('/start-chat/<int:product_id>')
def start_chat(product_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    buyer_id = session['user_id']

    conn = get_db()
    cur = conn

    # get product seller
    product = cur.execute("SELECT user_id FROM products WHERE id=?", (product_id,)).fetchone()

    if not product:
        conn.close()
        return "Product not found"

    seller_id = product['user_id']
    
    # Prevent self chat
    if buyer_id == seller_id:
        conn.close()
        flash('You cannot chat with yourself.', 'warning')
        return redirect(url_for('product_detail', product_id=product_id))

    # check if conversation exists
    conversation = cur.execute("""
        SELECT id FROM conversations
        WHERE buyer_id=? AND seller_id=? AND product_id=?
    """, (buyer_id, seller_id, product_id)).fetchone()

    if conversation:
        conversation_id = conversation['id']
    else:
        cur.execute("""
            INSERT INTO conversations (buyer_id, seller_id, product_id)
            VALUES (?, ?, ?)
        """, (buyer_id, seller_id, product_id))
        conn.commit()
        # Ensure we get the correct last inserted row ID for this connection
        conversation_id = cur.execute("SELECT last_insert_rowid()").fetchone()[0]

    conn.close()

    return redirect(url_for('chat', conversation_id=conversation_id))

@app.route('/chat/<int:conversation_id>')
@login_required
def chat(conversation_id):
    """Chat page - displays conversation between buyer and seller"""
    db = get_db()
    current_user_id = session['user_id']
    
    # Get conversation details
    conversation = db.execute('''
        SELECT c.*, p.name as product_name, p.image as product_image, p.user_id as seller_user_id 
        FROM conversations c
        JOIN products p ON c.product_id = p.id
        WHERE c.id = ?
    ''', (conversation_id,)).fetchone()
    
    if not conversation:
        db.close()
        flash('Conversation not found.', 'danger')
        return redirect(url_for('my_chats'))
        
    # Security: Allow access only if user is buyer or seller in this conversation
    if current_user_id not in (conversation['buyer_id'], conversation['seller_id']):
        db.close()
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('index'))
        
    other_user_id = conversation['seller_id'] if current_user_id == conversation['buyer_id'] else conversation['buyer_id']
    
    product = db.execute('SELECT * FROM products WHERE id = ?', (conversation['product_id'],)).fetchone()
    other_user = db.execute('SELECT * FROM users WHERE id = ?', (other_user_id,)).fetchone()
    
    # Get chat history for this conversation
    messages = db.execute('''
        SELECT m.*, u.username FROM messages m
        JOIN users u ON m.sender_id = u.id
        WHERE m.conversation_id = ?
        ORDER BY m.timestamp ASC
    ''', (conversation_id,)).fetchall()
    
    # Mark all notifications as read when user opens the chat
    db.execute('''
        UPDATE notifications 
        SET is_read = 1 
        WHERE user_id = ? 
    ''', (current_user_id,))
    db.commit()
    db.close()
    
    return render_template('chat.html', 
                         product=product,
                         conversation=conversation,
                         other_user=other_user,
                         messages=messages,
                         current_user_id=current_user_id)

@app.route('/send-message', methods=['POST'])
@login_required
def send_message():
    data = request.get_json()
    conversation_id = data.get('conversation_id')
    message_text = data.get('message_text', '').strip()
    
    if not all([conversation_id, message_text]):
        return jsonify({'success': False, 'error': 'Missing required fields'}), 400
        
    if len(message_text) == 0 or len(message_text) > 5000:
        return jsonify({'success': False, 'error': 'Message must be between 1-5000 characters'}), 400
        
    sender_id = session['user_id']
    db = get_db()
    
    # Verify conversation
    conversation = db.execute('SELECT * FROM conversations WHERE id = ?', (conversation_id,)).fetchone()
    if not conversation:
        db.close()
        return jsonify({'success': False, 'error': 'Conversation not found'}), 404
        
    if sender_id not in (conversation['buyer_id'], conversation['seller_id']):
        db.close()
        return jsonify({'success': False, 'error': 'Unauthorized'}), 403
        
    receiver_id = conversation['seller_id'] if sender_id == conversation['buyer_id'] else conversation['buyer_id']
    product_id = conversation['product_id']
    
    # Insert message
    db.execute('''
        INSERT INTO messages (sender_id, receiver_id, product_id, message_text, is_read, conversation_id)
        VALUES (?, ?, ?, ?, 0, ?)
    ''', (sender_id, receiver_id, product_id, message_text, conversation_id))
    db.commit()
    
    # Get the inserted message with username
    message = db.execute('''
        SELECT m.*, u.username FROM messages m
        JOIN users u ON m.sender_id = u.id
        WHERE m.id = (SELECT MAX(id) FROM messages WHERE conversation_id = ? AND sender_id = ?)
    ''', (conversation_id, sender_id)).fetchone()
    
    db.close()
    
    # Create notification for receiver
    notification_message = "You received a new message about your product."
    create_notification(int(receiver_id), 'New Message', notification_message, product_id)
    
    return jsonify({
        'success': True,
        'message': {
            'id': message['id'],
            'sender': message['username'],
            'sender_id': sender_id,
            'text': message['message_text'],
            'timestamp': message['timestamp'],
            'is_own': True
        }
    })

@app.route('/my-chats')
@login_required
def my_chats():
    """Display all user's conversations"""
    db = get_db()
    
    # Get all conversations for user with last message time
    conversations = db.execute('''
        SELECT c.*, p.name as product_name, p.image as product_image,
               CASE WHEN c.buyer_id = ? THEN c.seller_id ELSE c.buyer_id END as other_user_id,
               u.username as other_username,
               (SELECT MAX(timestamp) FROM messages m WHERE m.conversation_id = c.id) as last_message_time
        FROM conversations c
        JOIN products p ON c.product_id = p.id
        JOIN users u ON u.id = CASE WHEN c.buyer_id = ? THEN c.seller_id ELSE c.buyer_id END
        WHERE c.buyer_id = ? OR c.seller_id = ?
        ORDER BY last_message_time DESC
    ''', (session['user_id'], session['user_id'], session['user_id'], session['user_id'])).fetchall()
    
    db.close()
    
    return render_template('my_chats.html', conversations=conversations)

# Chat API Routes

@app.route('/api/send_typing', methods=['POST'])
@login_required
def send_typing():
    """Handle typing status indicator"""
    data = request.get_json()
    conversation_id = data.get('conversation_id')
    
    if not conversation_id:
        return jsonify({'success': False, 'error': 'Missing required fields'}), 400
    
    sender_id = session['user_id']
    
    db = get_db()
    
    # Verify conversation exists
    conversation = db.execute('SELECT * FROM conversations WHERE id = ?', (conversation_id,)).fetchone()
    if not conversation:
        db.close()
        return jsonify({'success': False, 'error': 'Conversation not found'}), 404
    
    if sender_id not in (conversation['buyer_id'], conversation['seller_id']):
        db.close()
        return jsonify({'success': False, 'error': 'Unauthorized'}), 403
        
    db.close()
    return jsonify({'success': True})

@app.route('/api/get_messages_json/<int:conversation_id>')
@login_required
def get_messages_json(conversation_id):
    """Get chat messages for a conversation as JSON, optionally since a specific message ID"""
    since_id = request.args.get('since', 0, type=int)
    
    db = get_db()
    
    # Verify conversation exists and user is part of it
    conversation = db.execute('SELECT * FROM conversations WHERE id = ?', (conversation_id,)).fetchone()
    if not conversation:
        db.close()
        return jsonify({'success': False, 'error': 'Conversation not found'}), 404
        
    current_user_id = session['user_id']
    if current_user_id not in (conversation['buyer_id'], conversation['seller_id']):
        db.close()
        return jsonify({'success': False, 'error': 'Unauthorized'}), 403
    
    if since_id > 0:
        messages = db.execute('''
            SELECT m.id, m.sender_id, m.receiver_id, m.message_text, m.timestamp, m.is_read, m.conversation_id,
                   u.username as sender_name
            FROM messages m
            JOIN users u ON m.sender_id = u.id
            WHERE m.conversation_id = ? AND m.id > ?
            ORDER BY m.timestamp ASC
        ''', (conversation_id, since_id)).fetchall()
    else:
        messages = db.execute('''
            SELECT m.id, m.sender_id, m.receiver_id, m.message_text, m.timestamp, m.is_read, m.conversation_id,
                   u.username as sender_name
            FROM messages m
            JOIN users u ON m.sender_id = u.id
            WHERE m.conversation_id = ?
            ORDER BY m.timestamp ASC
        ''', (conversation_id,)).fetchall()
    
    db.close()
    
    messages_list = []
    for msg in messages:
        messages_list.append({
            'id': msg['id'],
            'sender_id': msg['sender_id'],
            'sender_name': msg['sender_name'],
            'receiver_id': msg['receiver_id'],
            'text': msg['message_text'],
            'timestamp': msg['timestamp'],
            'is_read': msg['is_read'],
            'is_own': msg['sender_id'] == current_user_id
        })
    
    return jsonify({
        'success': True,
        'messages': messages_list,
        'conversation_id': conversation_id
    })

# Review Routes

@app.route('/review/<int:product_id>', methods=['GET', 'POST'])
@login_required
def review(product_id):
    db = get_db()
    product = db.execute('SELECT * FROM products WHERE id = ?', (product_id,)).fetchone()
    db.close()
    
    if product is None:
        flash('Product not found.', 'danger')
        return redirect(url_for('index'))
    
    # Check if user has purchased this product
    db = get_db()
    order = db.execute('''
        SELECT * FROM orders WHERE buyer_id = ? AND product_id = ? 
        AND payment_status = 'completed'
    ''', (session['user_id'], product_id)).fetchone()
    db.close()
    
    if not order:
        flash('You can only review products you have purchased.', 'warning')
        return redirect(url_for('product_detail', product_id=product_id))
    
    # Check if user already reviewed this product
    db = get_db()
    existing_review = db.execute(
        'SELECT * FROM reviews WHERE product_id = ? AND buyer_id = ?',
        (product_id, session['user_id'])
    ).fetchone()
    db.close()
    
    if request.method == 'POST':
        rating = request.form.get('rating', type=int)
        review_text = request.form.get('review_text', '')
        
        if not rating or rating < 1 or rating > 5:
            flash('Please provide a valid rating (1-5).', 'danger')
            return redirect(url_for('review', product_id=product_id))
        
        db = get_db()
        
        if existing_review:
            # Update existing review
            db.execute('''
                UPDATE reviews SET rating = ?, review_text = ? 
                WHERE product_id = ? AND buyer_id = ?
            ''', (rating, review_text, product_id, session['user_id']))
            message = 'Review updated successfully!'
        else:
            # Create new review
            db.execute('''
                INSERT INTO reviews (product_id, buyer_id, rating, review_text)
                VALUES (?, ?, ?, ?)
            ''', (product_id, session['user_id'], rating, review_text))
            message = 'Review added successfully!'
        
        db.commit()
        db.close()
        
        flash(message, 'success')
        return redirect(url_for('product_detail', product_id=product_id))
    
    return render_template('review.html', 
                         product=product, 
                         existing_review=existing_review)

# Wishlist Routes

@app.route('/wishlist')
@login_required
def wishlist():
    db = get_db()
    favorites = db.execute('''
        SELECT f.id, p.*, u.username FROM favorites f
        JOIN products p ON f.product_id = p.id
        JOIN users u ON p.user_id = u.id
        WHERE f.user_id = ?
        ORDER BY f.created_at DESC
    ''', (session['user_id'],)).fetchall()
    db.close()
    
    return render_template('wishlist.html', favorites=favorites)

@app.route('/add-to-wishlist/<int:product_id>', methods=['POST'])
@login_required
def add_to_wishlist(product_id):
    db = get_db()
    
    # Check if product exists
    product = db.execute('SELECT * FROM products WHERE id = ?', (product_id,)).fetchone()
    if not product:
        return jsonify({'success': False, 'error': 'Product not found'}), 404
    
    # Check if already in wishlist
    existing = db.execute(
        'SELECT * FROM favorites WHERE user_id = ? AND product_id = ?',
        (session['user_id'], product_id)
    ).fetchone()
    
    if existing:
        # Remove from wishlist
        db.execute('DELETE FROM favorites WHERE user_id = ? AND product_id = ?',
                  (session['user_id'], product_id))
        db.commit()
        # Create notification for buyer
        create_notification(session['user_id'], 'Removed from Wishlist', f"'{product['name']}' removed from your wishlist", product_id)
        db.close()
        return jsonify({'success': True, 'action': 'removed', 'message': 'Removed from wishlist'})
    else:
        # Add to wishlist
        db.execute('''
            INSERT INTO favorites (user_id, product_id)
            VALUES (?, ?)
        ''', (session['user_id'], product_id))
        db.commit()
        # Create notification for buyer
        create_notification(session['user_id'], 'Added to Wishlist', f"'{product['name']}' added to your wishlist", product_id)
        db.close()
        return jsonify({'success': True, 'action': 'added', 'message': 'Added to wishlist'})

@app.route('/remove-from-wishlist/<int:product_id>', methods=['POST'])
@login_required
def remove_from_wishlist(product_id):
    db = get_db()
    db.execute('DELETE FROM favorites WHERE user_id = ? AND product_id = ?',
              (session['user_id'], product_id))
    db.commit()
    db.close()
    
    flash('Removed from wishlist.', 'success')
    return redirect(url_for('wishlist'))

# Recommendations Route

@app.route('/recommendations')
def recommendations():
    if 'user_id' not in session:
        db = get_db()
        recommended_products = db.execute(
            'SELECT * FROM products ORDER BY created_at DESC LIMIT 12'
        ).fetchall()
        db.close()
    else:
        recommended_products = get_buyer_recommendations(session['user_id'])
    
    return render_template('recommendations.html', recommendations=recommended_products)

@app.route('/sustainability')
def sustainability_impact():
    """Display platform sustainability impact"""
    sustainability_stats = get_sustainability_stats()
    
    # Calculate some additional insights
    insights = {
        'landfill_space_saved': sustainability_stats['waste_reduced_kg'] / 1000,  # Convert to tons
        'equivalent_trees': sustainability_stats['carbon_saved_kg'] / 21,  # Average tree absorbs ~21kg CO2/year
        'fuel_savings_liters': sustainability_stats['carbon_saved_kg'] / 2.3  # ~2.3kg CO2 per liter of fuel
    }
    
    return render_template('sustainability.html',
                         stats=sustainability_stats,
                         insights=insights)

# Error Handlers
@app.errorhandler(404)
def not_found_error(error):
    """Handle 404 errors"""
    return render_template('404.html'), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return render_template('500.html'), 500


@app.errorhandler(403)
def forbidden_error(error):
    """Handle 403 forbidden errors"""
    return render_template('403.html'), 403


if __name__ == '__main__':
    init_db()
    
    # Check for command line arguments to create admin user
    if len(sys.argv) > 1:
        if sys.argv[1] == 'create-admin':
            if len(sys.argv) < 4:
                print('Usage: python app.py create-admin <username> <email> <password> [location]')
                sys.exit(1)
            
            username = sys.argv[2]
            email = sys.argv[3]
            password = sys.argv[4]
            location = sys.argv[5] if len(sys.argv) > 5 else ''
            
            create_admin_user(username, email, password, location)
            sys.exit(0)
    
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)