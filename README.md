# Restaurant Billing App

A simple, efficient, and robust Restaurant Billing Application built with **Flask (Python)** for the backend and **HTML/CSS/JS** for the frontend. It features a complete billing interface, admin dashboard, Indian menu support, and CSV exports.

## Features
- **Billing Interface**: User-friendly interface to add items, calculate totals, and generate bills.
- **Indian Menu**: Pre-loaded with popular Indian food items and currency (₹).
- **Auto-Complete**: Smart item search with auto-filling prices.
- **Print Receipts**: One-click save and print functionality for bills.
- **Admin Dashboard**: View all past bills and detailed receipts.
- **Menu Management**: Add new items to the menu directly from the admin panel.
- **Data Export**: Export bill logs to CSV (Today, Last 6 Months, or Custom Range).
- **Architecture**: Follows MVC (Model-View-Controller) pattern.

## Prerequisites
- Python 3.x installed on your system.

## Setup & Installation

1.  **Clone the directory** (if you haven't already):
    ```bash
    # Navigate to the project directory
    cd /path/to/project
    ```

2.  **Create a Virtual Environment** (Recommended):
    ```bash
    python3 -m venv venv
    source venv/bin/activate  # On Windows use: venv\Scripts\activate
    ```

3.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
    *Note: The main dependency is `flask`.*

## Running the Application

1.  **Start the Flask Server**:
    ```bash
    python app.py
    ```

2.  **Access the App**:
    Open your web browser and go to:
    [http://127.0.0.1:5000](http://127.0.0.1:5000)

## Usage Guide

### Billing
1.  **Select Item**: Start typing in the "Item Name" field (e.g., "Biryani") and select from the dropdown.
2.  **Add Item**: The price fills automatically. Enter quantity and click "Add to Bill".
3.  **Save & Print**: Once done, click "Save & Print Bill".

### Admin & Reports
1.  Click the **"Admin / Logs"** link in the navigation bar.
2.  **View Bills**: See a list of all bills. Click "View Details" to see individual items.
3.  **Manage Menu**: Add new items using the form at the top.
4.  **Export**: Use the buttons to download CSV reports of your sales.

## Project Structure
- `app.py`: Main Flask application (Controller).
- `models.py`: Database models and logic (Model).
- `templates/`: HTML files (View).
- `static/`: CSS and JavaScript files.
- `restaurant.db`: SQLite database (auto-created).
