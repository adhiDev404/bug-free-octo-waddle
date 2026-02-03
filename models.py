import sqlite3
import csv
import io
from datetime import datetime, timedelta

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
                  price REAL NOT NULL)''')

    # Seed Menu if empty
    c.execute("SELECT count(*) FROM menu")
    if c.fetchone()[0] == 0:
        indian_menu = [
            ('Chicken Biryani', 250.00),
            ('Mutton Biryani', 350.00),
            ('Masala Dosa', 80.00),
            ('Butter Naan', 40.00),
            ('Paneer Butter Masala', 220.00),
            ('Tandoori Chicken', 300.00),
            ('Idli Sambhar', 60.00),
            ('Samosa', 20.00),
            ('Gulab Jamun', 50.00),
            ('Lassi', 60.00)
        ]
        c.executemany("INSERT INTO menu (name, price) VALUES (?, ?)", indian_menu)
        print("Menu seeded with Indian items.")

    conn.commit()
    conn.close()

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

def add_menu_item(name, price):
    try:
        conn = sqlite3.connect('restaurant.db')
        c = conn.cursor()
        c.execute("INSERT INTO menu (name, price) VALUES (?, ?)", (name, price))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False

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
