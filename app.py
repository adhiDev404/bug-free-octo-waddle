from flask import Flask, render_template, request, jsonify, Response
from datetime import datetime
import models

app = Flask(__name__)

# Initialize Database
models.init_db()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/admin')
def admin():
    return render_template('admin.html')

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
    
    if not name or not price:
        return jsonify({"status": "error", "message": "Missing name or price"}), 400
        
    try:
        success = models.add_menu_item(name, float(price))
        if success:
            return jsonify({"status": "success", "message": "Item added successfully"})
        else:
            return jsonify({"status": "error", "message": "Item already exists"}), 409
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

if __name__ == '__main__':
    app.run(debug=True)
