from flask import Flask, render_template, request, jsonify, Response, redirect, url_for, session, flash
from datetime import datetime
from functools import wraps
import models
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'restaurant_secret_key_2026_tasty_bites'

# Configure Upload Folder
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

# Create uploads folder if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize Database
models.init_db()

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ============ Authentication Decorators ============

def login_required(role=None):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                flash('Please login to access this page', 'error')
                if role == 'superadmin':
                    return redirect(url_for('superadmin_login'))
                return redirect(url_for('admin_login'))
            if role and session.get('role') != role:
                flash('You do not have permission to access this page', 'error')
                return redirect(url_for('home'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# ============ Public Routes ============

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/reservations')
def reservations():
    return render_template('reservations.html')

# ============ Admin Routes ============

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = models.verify_user(username, password)
        if user and user['role'] in ['admin', 'superadmin']:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            flash(f'Welcome, {username}!', 'success')
            return redirect(url_for('admin'))
        else:
            flash('Invalid credentials or insufficient permissions', 'error')
    
    return render_template('login.html', login_type='admin')

@app.route('/admin')
@login_required(role=None)
def admin():
    if session.get('role') not in ['admin', 'superadmin']:
        flash('Access denied', 'error')
        return redirect(url_for('admin_login'))
    return render_template('admin.html')

@app.route('/admin/reservations')
@login_required(role=None)
def admin_reservations():
    if session.get('role') not in ['admin', 'superadmin']:
        flash('Access denied', 'error')
        return redirect(url_for('admin_login'))
    return render_template('admin_reservations.html')

# ============ Super Admin Routes ============

@app.route('/superadmin/login', methods=['GET', 'POST'])
def superadmin_login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = models.verify_user(username, password, role='superadmin')
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            flash(f'Welcome Super Admin, {username}!', 'success')
            return redirect(url_for('superadmin_dashboard'))
        else:
            flash('Invalid credentials or not a super admin', 'error')
    
    return render_template('login.html', login_type='superadmin')

@app.route('/superadmin')
@login_required(role='superadmin')
def superadmin_dashboard():
    return render_template('superadmin_dashboard.html')

@app.route('/superadmin/menu')
@login_required(role='superadmin')
def superadmin_menu():
    return render_template('superadmin.html')

# ============ Logout ============

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out', 'success')
    return redirect(url_for('home'))

# ============ Image Upload API ============

@app.route('/api/upload', methods=['POST'])
def upload_image():
    if 'image' not in request.files:
        return jsonify({"status": "error", "message": "No image file provided"}), 400
    
    file = request.files['image']
    if file.filename == '':
        return jsonify({"status": "error", "message": "No file selected"}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # Add timestamp to make filename unique
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_")
        filename = timestamp + filename
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Return the URL path
        image_url = url_for('static', filename=f'uploads/{filename}')
        return jsonify({"status": "success", "image_url": image_url})
    
    return jsonify({"status": "error", "message": "Invalid file type"}), 400

# ============ Analytics API ============

@app.route('/api/analytics/stats', methods=['GET'])
@login_required(role='superadmin')
def get_analytics_stats():
    try:
        stats = models.get_dashboard_stats()
        return jsonify(stats)
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/analytics/popular-items', methods=['GET'])
@login_required(role='superadmin')
def get_popular_items():
    try:
        items = models.get_popular_items()
        return jsonify(items)
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/analytics/sales-by-date', methods=['GET'])
@login_required(role='superadmin')
def get_sales_by_date():
    try:
        days = request.args.get('days', 7, type=int)
        sales = models.get_sales_by_date(days)
        return jsonify(sales)
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/analytics/recent-bills', methods=['GET'])
@login_required(role='superadmin')
def get_recent_bills():
    try:
        limit = request.args.get('limit', 10, type=int)
        bills = models.get_recent_bills(limit)
        return jsonify(bills)
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/analytics/category-sales', methods=['GET'])
@login_required(role='superadmin')
def get_category_sales():
    try:
        categories = models.get_category_sales()
        return jsonify(categories)
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/save_bill', methods=['POST'])
def save_bill():
    data = request.json
    # Add server-side timestamp
    data['date'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    try:
        bill_id = models.save_bill(data)
        return jsonify({"status": "success", "bill_id": bill_id, "message": "Bill saved successfully!"}), 201
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/bills', methods=['GET'])
def get_bills():
    try:
        bills = models.get_all_bills()
        return jsonify(bills)
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/bill/<int:bill_id>', methods=['GET'])
def get_bill_details(bill_id):
    try:
        details = models.get_bill_details(bill_id)
        return jsonify(details)
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

# Menu APIs
@app.route('/api/menu', methods=['GET'])
def get_menu():
    try:
        menu = models.get_menu()
        return jsonify(menu)
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/menu', methods=['POST'])
def add_menu_item():
    data = request.json
    name = data.get('name')
    price = data.get('price')
    image_url = data.get('image_url', '')
    category = data.get('category', 'Main Course')
    
    if not name or not price:
        return jsonify({"status": "error", "message": "Missing name or price"}), 400
        
    try:
        success = models.add_menu_item(name, float(price), image_url, category)
        if success:
            return jsonify({"status": "success", "message": "Item added successfully"})
        else:
            return jsonify({"status": "error", "message": "Item already exists"}), 409
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/menu/<int:item_id>', methods=['GET'])
def get_menu_item(item_id):
    try:
        item = models.get_menu_item(item_id)
        if item:
            return jsonify(item)
        return jsonify({"status": "error", "message": "Item not found"}), 404
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/menu/<int:item_id>', methods=['PUT'])
def update_menu_item(item_id):
    data = request.json
    name = data.get('name')
    price = data.get('price')
    image_url = data.get('image_url', '')
    category = data.get('category', 'Main Course')
    
    if not name or not price:
        return jsonify({"status": "error", "message": "Missing name or price"}), 400
        
    try:
        success = models.update_menu_item(item_id, name, float(price), image_url, category)
        if success:
            return jsonify({"status": "success", "message": "Item updated successfully"})
        else:
            return jsonify({"status": "error", "message": "Failed to update item"}), 500
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/menu/<int:item_id>', methods=['DELETE'])
def delete_menu_item(item_id):
    try:
        success = models.delete_menu_item(item_id)
        if success:
            return jsonify({"status": "success", "message": "Item deleted successfully"})
        else:
            return jsonify({"status": "error", "message": "Failed to delete item"}), 500
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

# Export API
@app.route('/api/export', methods=['GET'])
def export_bills():
    filter_type = request.args.get('filter')
    start_date = request.args.get('start')
    end_date = request.args.get('end')
    
    try:
        csv_data = models.export_bills_csv(filter_type, start_date, end_date)
        return Response(
            csv_data,
            mimetype="text/csv",
            headers={"Content-disposition": f"attachment; filename=bills_export_{filter_type}.csv"}
        )
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

# ============ Reservation APIs ============

@app.route('/api/reservations', methods=['POST'])
def create_reservation():
    data = request.json
    
    required_fields = ['customer_name', 'customer_phone', 'booking_date', 'booking_time', 'table_number']
    for field in required_fields:
        if not data.get(field):
            return jsonify({"status": "error", "message": f"Missing {field}"}), 400
            
    try:
        res_id = models.save_reservation(data)
        return jsonify({"status": "success", "reservation_id": res_id, "message": "Reservation successful!"}), 201
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/reservations', methods=['GET'])
def get_reservations():
    try:
        reservations = models.get_all_reservations()
        return jsonify(reservations)
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/reservations/<int:res_id>/status', methods=['PUT'])
def update_reservation_status(res_id):
    data = request.json
    status = data.get('status')
    
    if not status:
        return jsonify({"status": "error", "message": "Missing status"}), 400
        
    try:
        success = models.update_reservation_status(res_id, status)
        if success:
            return jsonify({"status": "success", "message": "Reservation status updated successfully"})
        else:
            return jsonify({"status": "error", "message": "Failed to update status"}), 500
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/tables/status', methods=['GET'])
def get_tables_status():
    date = request.args.get('date')
    time = request.args.get('time')
    
    if not date or not time:
        return jsonify({"status": "error", "message": "Missing date or time"}), 400
        
    try:
        tables = models.get_reserved_tables(date, time)
        return jsonify({"status": "success", "reserved_tables": tables})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
