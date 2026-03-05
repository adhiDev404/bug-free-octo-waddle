import sqlite3
import csv
import io
import hashlib
import os
from datetime import datetime, timedelta

def hash_password(password):
    """Hash password with SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def init_db():
    conn = sqlite3.connect('restaurant.db')
    c = conn.cursor()
    # Create table for Bills
    c.execute('''CREATE TABLE IF NOT EXISTS bills
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  date TEXT NOT NULL,
                  total_amount REAL NOT NULL)''')
    
    # Create table for Bill Items
    c.execute('''CREATE TABLE IF NOT EXISTS bill_items
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  bill_id INTEGER NOT NULL,
                  item_name TEXT NOT NULL,
                  price REAL NOT NULL,
                  quantity INTEGER NOT NULL,
                  amount REAL NOT NULL,
                  FOREIGN KEY (bill_id) REFERENCES bills (id))''')

    # Create table for Menu
    c.execute('''CREATE TABLE IF NOT EXISTS menu
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT NOT NULL UNIQUE,
                  price REAL NOT NULL,
                  image_url TEXT DEFAULT '',
                  category TEXT DEFAULT 'Main Course')''')
    
    # Add columns if they don't exist (for existing databases)
    try:
        c.execute("ALTER TABLE menu ADD COLUMN image_url TEXT DEFAULT ''")
    except sqlite3.OperationalError:
        pass
    try:
        c.execute("ALTER TABLE menu ADD COLUMN category TEXT DEFAULT 'Main Course'")
    except sqlite3.OperationalError:
        pass

    # Create table for Reservations
    c.execute('''CREATE TABLE IF NOT EXISTS reservations
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  customer_name TEXT NOT NULL,
                  customer_phone TEXT NOT NULL,
                  booking_date TEXT NOT NULL,
                  booking_time TEXT NOT NULL,
                  table_number INTEGER NOT NULL,
                  status TEXT DEFAULT 'Booked',
                  total_amount REAL DEFAULT 0.0,
                  created_at TEXT DEFAULT CURRENT_TIMESTAMP)''')

    # Create table for Reservation Items (pre-ordered menu items)
    c.execute('''CREATE TABLE IF NOT EXISTS reservation_items
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  reservation_id INTEGER NOT NULL,
                  item_name TEXT NOT NULL,
                  price REAL NOT NULL,
                  quantity INTEGER NOT NULL,
                  amount REAL NOT NULL,
                  FOREIGN KEY (reservation_id) REFERENCES reservations (id))''')


    # Create table for Users (Admin & Super Admin)
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  username TEXT NOT NULL UNIQUE,
                  password TEXT NOT NULL,
                  role TEXT NOT NULL,
                  created_at TEXT DEFAULT CURRENT_TIMESTAMP)''')

    # Seed default users if empty
    c.execute("SELECT count(*) FROM users")
    if c.fetchone()[0] == 0:
        default_users = [
            ('admin', hash_password('admin123'), 'admin'),
            ('superadmin', hash_password('super123'), 'superadmin')
        ]
        c.executemany("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", default_users)
        print("Default users created: admin/admin123, superadmin/super123")

    # Seed Menu if empty
    c.execute("SELECT count(*) FROM menu")
    if c.fetchone()[0] == 0:
        south_indian_menu = [
            # Dosa Varieties
            ('Plain Dosa', 50.00, 'https://images.unsplash.com/photo-1668236543090-82eb5eaf701b?w=300&h=200&fit=crop', 'South Indian'),
            ('Masala Dosa', 80.00, 'https://images.unsplash.com/photo-1668236543090-82eb5eaf701b?w=300&h=200&fit=crop', 'South Indian'),
            ('Ghee Roast Dosa', 90.00, 'https://images.unsplash.com/photo-1630383249896-424e482df921?w=300&h=200&fit=crop', 'South Indian'),
            ('Mysore Masala Dosa', 100.00, 'https://images.unsplash.com/photo-1630383249896-424e482df921?w=300&h=200&fit=crop', 'South Indian'),
            ('Rava Dosa', 70.00, 'https://images.unsplash.com/photo-1567337710282-00832b415979?w=300&h=200&fit=crop', 'South Indian'),
            ('Onion Dosa', 75.00, 'https://images.unsplash.com/photo-1567337710282-00832b415979?w=300&h=200&fit=crop', 'South Indian'),
            ('Paper Dosa', 85.00, 'https://images.unsplash.com/photo-1630383249896-424e482df921?w=300&h=200&fit=crop', 'South Indian'),
            ('Set Dosa', 60.00, 'https://images.unsplash.com/photo-1668236543090-82eb5eaf701b?w=300&h=200&fit=crop', 'South Indian'),
            
            # Idli Varieties
            ('Idli (2 pcs)', 40.00, 'https://images.unsplash.com/photo-1589301760014-d929f3979dbc?w=300&h=200&fit=crop', 'South Indian'),
            ('Idli Sambhar', 60.00, 'https://images.unsplash.com/photo-1589301760014-d929f3979dbc?w=300&h=200&fit=crop', 'South Indian'),
            ('Ghee Podi Idli', 70.00, 'https://images.unsplash.com/photo-1589301760014-d929f3979dbc?w=300&h=200&fit=crop', 'South Indian'),
            ('Mini Idli Sambhar', 80.00, 'https://images.unsplash.com/photo-1589301760014-d929f3979dbc?w=300&h=200&fit=crop', 'South Indian'),
            
            # Vada Varieties
            ('Medu Vada (2 pcs)', 50.00, 'https://images.unsplash.com/photo-1630383249896-424e482df921?w=300&h=200&fit=crop', 'South Indian'),
            ('Sambhar Vada', 60.00, 'https://images.unsplash.com/photo-1630383249896-424e482df921?w=300&h=200&fit=crop', 'South Indian'),
            ('Curd Vada', 65.00, 'https://images.unsplash.com/photo-1630383249896-424e482df921?w=300&h=200&fit=crop', 'South Indian'),
            ('Masala Vada', 45.00, 'https://images.unsplash.com/photo-1630383249896-424e482df921?w=300&h=200&fit=crop', 'South Indian'),
            
            # Uttapam Varieties
            ('Plain Uttapam', 60.00, 'https://images.unsplash.com/photo-1630383249896-424e482df921?w=300&h=200&fit=crop', 'South Indian'),
            ('Onion Uttapam', 70.00, 'https://images.unsplash.com/photo-1630383249896-424e482df921?w=300&h=200&fit=crop', 'South Indian'),
            ('Tomato Uttapam', 70.00, 'https://images.unsplash.com/photo-1630383249896-424e482df921?w=300&h=200&fit=crop', 'South Indian'),
            ('Mixed Uttapam', 85.00, 'https://images.unsplash.com/photo-1630383249896-424e482df921?w=300&h=200&fit=crop', 'South Indian'),
            
            # Rice Items
            ('Curd Rice', 60.00, 'https://images.unsplash.com/photo-1596797038530-2c107229654b?w=300&h=200&fit=crop', 'South Indian'),
            ('Lemon Rice', 70.00, 'https://images.unsplash.com/photo-1596797038530-2c107229654b?w=300&h=200&fit=crop', 'South Indian'),
            ('Tamarind Rice', 70.00, 'https://images.unsplash.com/photo-1596797038530-2c107229654b?w=300&h=200&fit=crop', 'South Indian'),
            ('Coconut Rice', 75.00, 'https://images.unsplash.com/photo-1596797038530-2c107229654b?w=300&h=200&fit=crop', 'South Indian'),
            ('Bisi Bele Bath', 90.00, 'https://images.unsplash.com/photo-1596797038530-2c107229654b?w=300&h=200&fit=crop', 'South Indian'),
            ('Pongal', 70.00, 'https://images.unsplash.com/photo-1596797038530-2c107229654b?w=300&h=200&fit=crop', 'South Indian'),
            
            # Biryani
            ('Chicken Biryani', 250.00, 'https://images.unsplash.com/photo-1563379091339-03b21ab4a4f8?w=300&h=200&fit=crop', 'Biryani'),
            ('Mutton Biryani', 350.00, 'https://images.unsplash.com/photo-1642821373181-696a54913e93?w=300&h=200&fit=crop', 'Biryani'),
            ('Veg Biryani', 180.00, 'https://images.unsplash.com/photo-1563379091339-03b21ab4a4f8?w=300&h=200&fit=crop', 'Biryani'),
            ('Egg Biryani', 200.00, 'https://images.unsplash.com/photo-1563379091339-03b21ab4a4f8?w=300&h=200&fit=crop', 'Biryani'),
            
            # Kerala Specials
            ('Appam (2 pcs)', 50.00, 'https://images.unsplash.com/photo-1630383249896-424e482df921?w=300&h=200&fit=crop', 'Kerala'),
            ('Appam with Stew', 120.00, 'https://images.unsplash.com/photo-1630383249896-424e482df921?w=300&h=200&fit=crop', 'Kerala'),
            ('Puttu & Kadala', 80.00, 'https://images.unsplash.com/photo-1630383249896-424e482df921?w=300&h=200&fit=crop', 'Kerala'),
            ('Kerala Parotta', 40.00, 'https://images.unsplash.com/photo-1630383249896-424e482df921?w=300&h=200&fit=crop', 'Kerala'),
            ('Parotta with Salna', 90.00, 'https://images.unsplash.com/photo-1630383249896-424e482df921?w=300&h=200&fit=crop', 'Kerala'),
            
            # Beverages
            ('Filter Coffee', 30.00, 'https://images.unsplash.com/photo-1509042239860-f550ce710b93?w=300&h=200&fit=crop', 'Beverages'),
            ('Masala Tea', 25.00, 'https://images.unsplash.com/photo-1571934811356-5cc061b6821f?w=300&h=200&fit=crop', 'Beverages'),
            ('Buttermilk', 30.00, 'https://images.unsplash.com/photo-1626200419199-391ae4be7a41?w=300&h=200&fit=crop', 'Beverages'),
            ('Sweet Lassi', 60.00, 'https://images.unsplash.com/photo-1626200419199-391ae4be7a41?w=300&h=200&fit=crop', 'Beverages'),
            ('Mango Lassi', 80.00, 'https://images.unsplash.com/photo-1626200419199-391ae4be7a41?w=300&h=200&fit=crop', 'Beverages'),
            ('Rose Milk', 50.00, 'https://images.unsplash.com/photo-1626200419199-391ae4be7a41?w=300&h=200&fit=crop', 'Beverages'),
            ('Badam Milk', 70.00, 'https://images.unsplash.com/photo-1626200419199-391ae4be7a41?w=300&h=200&fit=crop', 'Beverages'),
            
            # Sweets
            ('Gulab Jamun (2 pcs)', 50.00, 'https://images.unsplash.com/photo-1666190050431-e43f3919d2d5?w=300&h=200&fit=crop', 'Desserts'),
            ('Rasmalai (2 pcs)', 70.00, 'https://images.unsplash.com/photo-1666190050431-e43f3919d2d5?w=300&h=200&fit=crop', 'Desserts'),
            ('Kesari', 50.00, 'https://images.unsplash.com/photo-1666190050431-e43f3919d2d5?w=300&h=200&fit=crop', 'Desserts'),
            ('Payasam', 60.00, 'https://images.unsplash.com/photo-1666190050431-e43f3919d2d5?w=300&h=200&fit=crop', 'Desserts'),
            ('Mysore Pak', 40.00, 'https://images.unsplash.com/photo-1666190050431-e43f3919d2d5?w=300&h=200&fit=crop', 'Desserts'),
            
            # Snacks
            ('Samosa (2 pcs)', 30.00, 'https://images.unsplash.com/photo-1601050690597-df0568f70950?w=300&h=200&fit=crop', 'Snacks'),
            ('Bajji/Pakoda', 40.00, 'https://images.unsplash.com/photo-1601050690597-df0568f70950?w=300&h=200&fit=crop', 'Snacks'),
            ('Bonda', 35.00, 'https://images.unsplash.com/photo-1601050690597-df0568f70950?w=300&h=200&fit=crop', 'Snacks'),
            ('Punugulu', 50.00, 'https://images.unsplash.com/photo-1601050690597-df0568f70950?w=300&h=200&fit=crop', 'Snacks'),
        ]
        c.executemany("INSERT INTO menu (name, price, image_url, category) VALUES (?, ?, ?, ?)", south_indian_menu)
        print("Menu seeded with South Indian items.")

    conn.commit()
    conn.close()

# ============ Authentication Functions ============

def verify_user(username, password, role=None):
    """Verify user credentials and optionally check role"""
    conn = sqlite3.connect('restaurant.db')
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    hashed = hash_password(password)
    if role:
        c.execute("SELECT * FROM users WHERE username=? AND password=? AND role=?", (username, hashed, role))
    else:
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, hashed))
    
    user = c.fetchone()
    conn.close()
    return dict(user) if user else None

def get_user_by_id(user_id):
    conn = sqlite3.connect('restaurant.db')
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT id, username, role FROM users WHERE id=?", (user_id,))
    user = c.fetchone()
    conn.close()
    return dict(user) if user else None

# ============ Analytics Functions ============

def get_dashboard_stats():
    """Get statistics for super admin dashboard"""
    conn = sqlite3.connect('restaurant.db')
    c = conn.cursor()
    
    today = datetime.now().strftime("%Y-%m-%d")
    this_month = datetime.now().strftime("%Y-%m")
    
    stats = {}
    
    # Total Sales (All Time)
    c.execute("SELECT COALESCE(SUM(total_amount), 0) FROM bills")
    stats['total_sales'] = c.fetchone()[0]
    
    # Today's Sales
    c.execute("SELECT COALESCE(SUM(total_amount), 0) FROM bills WHERE date LIKE ?", (f"{today}%",))
    stats['today_sales'] = c.fetchone()[0]
    
    # This Month's Sales
    c.execute("SELECT COALESCE(SUM(total_amount), 0) FROM bills WHERE date LIKE ?", (f"{this_month}%",))
    stats['month_sales'] = c.fetchone()[0]
    
    # Total Bills Count
    c.execute("SELECT COUNT(*) FROM bills")
    stats['total_bills'] = c.fetchone()[0]
    
    # Today's Bills Count
    c.execute("SELECT COUNT(*) FROM bills WHERE date LIKE ?", (f"{today}%",))
    stats['today_bills'] = c.fetchone()[0]
    
    # Total Menu Items
    c.execute("SELECT COUNT(*) FROM menu")
    stats['total_items'] = c.fetchone()[0]
    
    # Average Bill Value
    c.execute("SELECT COALESCE(AVG(total_amount), 0) FROM bills")
    stats['avg_bill'] = round(c.fetchone()[0], 2)
    
    conn.close()
    return stats

def get_popular_items(limit=10):
    """Get most ordered items"""
    conn = sqlite3.connect('restaurant.db')
    c = conn.cursor()
    c.execute("""
        SELECT item_name, SUM(quantity) as total_qty, SUM(amount) as total_amount
        FROM bill_items 
        GROUP BY item_name 
        ORDER BY total_qty DESC 
        LIMIT ?
    """, (limit,))
    items = [{'name': row[0], 'quantity': row[1], 'amount': row[2]} for row in c.fetchall()]
    conn.close()
    return items

def get_sales_by_date(days=7):
    """Get sales data for last N days"""
    conn = sqlite3.connect('restaurant.db')
    c = conn.cursor()
    
    sales_data = []
    for i in range(days - 1, -1, -1):
        date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
        c.execute("SELECT COALESCE(SUM(total_amount), 0), COUNT(*) FROM bills WHERE date LIKE ?", (f"{date}%",))
        row = c.fetchone()
        sales_data.append({
            'date': date,
            'sales': row[0],
            'bills': row[1]
        })
    
    conn.close()
    return sales_data

def get_recent_bills(limit=10):
    """Get most recent bills"""
    conn = sqlite3.connect('restaurant.db')
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM bills ORDER BY id DESC LIMIT ?", (limit,))
    bills = [dict(row) for row in c.fetchall()]
    conn.close()
    return bills

def get_category_sales():
    """Get sales by category"""
    conn = sqlite3.connect('restaurant.db')
    c = conn.cursor()
    c.execute("""
        SELECT m.category, SUM(bi.amount) as total
        FROM bill_items bi
        LEFT JOIN menu m ON bi.item_name = m.name
        GROUP BY m.category
        ORDER BY total DESC
    """)
    categories = [{'category': row[0] or 'Other', 'total': row[1]} for row in c.fetchall()]
    conn.close()
    return categories

def save_bill(bill_data):
    conn = sqlite3.connect('restaurant.db')
    c = conn.cursor()
    
    # Insert Bill
    c.execute("INSERT INTO bills (date, total_amount) VALUES (?, ?)", 
              (bill_data['date'], bill_data['total_amount']))
    bill_id = c.lastrowid
    
    # Insert Bill Items
    for item in bill_data['items']:
        c.execute("INSERT INTO bill_items (bill_id, item_name, price, quantity, amount) VALUES (?, ?, ?, ?, ?)",
                  (bill_id, item['name'], item['price'], item['quantity'], item['amount']))
        
    conn.commit()
    conn.close()
    return bill_id

def get_all_bills():
    conn = sqlite3.connect('restaurant.db')
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM bills ORDER BY id DESC")
    bills = [dict(row) for row in c.fetchall()]
    conn.close()
    return bills

def get_bill_details(bill_id):
    conn = sqlite3.connect('restaurant.db')
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    c.execute("SELECT * FROM bills WHERE id = ?", (bill_id,))
    bill = dict(c.fetchone())
    
    c.execute("SELECT * FROM bill_items WHERE bill_id = ?", (bill_id,))
    items = [dict(row) for row in c.fetchall()]
    
    conn.close()
    return {'bill': bill, 'items': items}

# Menu Functions
def get_menu():
    conn = sqlite3.connect('restaurant.db')
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM menu ORDER BY name")
    menu = [dict(row) for row in c.fetchall()]
    conn.close()
    return menu

def add_menu_item(name, price, image_url='', category='Main Course'):
    try:
        conn = sqlite3.connect('restaurant.db')
        c = conn.cursor()
        c.execute("INSERT INTO menu (name, price, image_url, category) VALUES (?, ?, ?, ?)", (name, price, image_url, category))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False

def update_menu_item(item_id, name, price, image_url, category='Main Course'):
    try:
        conn = sqlite3.connect('restaurant.db')
        c = conn.cursor()
        c.execute("UPDATE menu SET name=?, price=?, image_url=?, category=? WHERE id=?", (name, price, image_url, category, item_id))
        conn.commit()
        conn.close()
        return True
    except Exception:
        return False

def delete_menu_item(item_id):
    try:
        conn = sqlite3.connect('restaurant.db')
        c = conn.cursor()
        c.execute("DELETE FROM menu WHERE id=?", (item_id,))
        conn.commit()
        conn.close()
        return True
    except Exception:
        return False

def get_menu_item(item_id):
    conn = sqlite3.connect('restaurant.db')
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM menu WHERE id=?", (item_id,))
    item = c.fetchone()
    conn.close()
    return dict(item) if item else None

# Export Function
def export_bills_csv(filter_type, start_date=None, end_date=None):
    conn = sqlite3.connect('restaurant.db')
    c = conn.cursor()
    
    query = "SELECT b.id, b.date, b.total_amount, bi.item_name, bi.quantity, bi.price, bi.amount FROM bills b JOIN bill_items bi ON b.id = bi.bill_id"
    params = []

    if filter_type == 'today':
        today = datetime.now().strftime("%Y-%m-%d")
        query += " WHERE b.date LIKE ?"
        params.append(f"{today}%")
    elif filter_type == 'last_6_months':
        six_months_ago = (datetime.now() - timedelta(days=180)).strftime("%Y-%m-%d")
        query += " WHERE b.date >= ?"
        params.append(six_months_ago)
    elif filter_type == 'custom':
        if start_date and end_date:
            # Assuming dates come as YYYY-MM-DD, and stored as YYYY-MM-DD HH:MM:SS
            query += " WHERE b.date BETWEEN ? AND ?"
            params.append(f"{start_date} 00:00:00")
            params.append(f"{end_date} 23:59:59")
            
    query += " ORDER BY b.id DESC"
    
    c.execute(query, params)
    rows = c.fetchall()
    conn.close()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Bill ID', 'Date', 'Total Bill Amount', 'Item Name', 'Quantity', 'Item Price', 'Item Total'])
    writer.writerows(rows)
    
    return output.getvalue()

# ============ Reservation Functions ============

def save_reservation(data):
    conn = sqlite3.connect('restaurant.db')
    c = conn.cursor()
    
    # Insert Reservation
    c.execute("""INSERT INTO reservations 
                 (customer_name, customer_phone, booking_date, booking_time, table_number, total_amount) 
                 VALUES (?, ?, ?, ?, ?, ?)""", 
              (data['customer_name'], data['customer_phone'], data['booking_date'], 
               data['booking_time'], data['table_number'], data.get('total_amount', 0.0)))
    reservation_id = c.lastrowid
    
    # Insert Reservation Items
    for item in data.get('items', []):
        c.execute("""INSERT INTO reservation_items 
                     (reservation_id, item_name, price, quantity, amount) 
                     VALUES (?, ?, ?, ?, ?)""",
                  (reservation_id, item['name'], item['price'], item['quantity'], item['amount']))
        
    conn.commit()
    conn.close()
    return reservation_id

def get_all_reservations():
    conn = sqlite3.connect('restaurant.db')
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM reservations ORDER BY booking_date DESC, booking_time DESC")
    reservations = [dict(row) for row in c.fetchall()]
    conn.close()
    return reservations

def update_reservation_status(reservation_id, status):
    try:
        conn = sqlite3.connect('restaurant.db')
        c = conn.cursor()
        c.execute("UPDATE reservations SET status=? WHERE id=?", (status, reservation_id))
        conn.commit()
        conn.close()
        return True
    except Exception:
        return False

def get_reserved_tables(date, time):
    conn = sqlite3.connect('restaurant.db')
    c = conn.cursor()
    c.execute("SELECT table_number FROM reservations WHERE booking_date=? AND booking_time=? AND status != 'Cancelled'", (date, time))
    tables = [row[0] for row in c.fetchall()]
    conn.close()
    return tables
