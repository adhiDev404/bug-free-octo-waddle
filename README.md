# Restaurant Billing App

A simple, efficient, and robust Restaurant Billing Application built with **Flask (Python)** for the backend and **HTML/CSS/JS** for the frontend. It features a complete billing interface, admin dashboard, South Indian menu support, image uploads, and CSV exports.

## Features
- **Billing Interface**: User-friendly interface with food images, click to add items with quantity selection.
- **South Indian Menu**: 50+ pre-loaded South Indian food items with categories (Dosa, Idli, Biryani, Kerala, etc.).
- **Image Upload**: Upload food images or use Unsplash URLs.
- **Category Filter**: Filter menu items by category on billing page.
- **Print Receipts**: One-click save and print functionality for bills.
- **Admin Dashboard**: View all past bills and export reports (login required).
- **Super Admin Dashboard**: Full analytics with sales charts, popular items, and menu management.
- **Menu Management**: Add, edit, delete menu items with images and categories.
- **Data Export**: Export bill logs to CSV (Today, Last 6 Months, or Custom Range).
- **Authentication**: Separate login for Admin and Super Admin.
- **Architecture**: Follows MVC (Model-View-Controller) pattern.

## 🔐 Login Credentials

| Role | Username | Password | Access |
|------|----------|----------|--------|
| **Admin** | `admin` | `admin123` | Bill logs, Export reports |
| **Super Admin** | `superadmin` | `super123` | Full dashboard, Analytics, Menu management |

## Prerequisites
- Python 3.x installed on your system.

## Setup & Installation

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/adhiDev404/bug-free-octo-waddle.git
    cd bug-free-octo-waddle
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

### Billing (Public)
1.  **Browse Menu**: Food items are displayed as cards with images.
2.  **Filter**: Use search or category dropdown to filter items.
3.  **Add Item**: Click on any item, select quantity, and add to bill.
4.  **Adjust Quantity**: Use +/- buttons directly in the bill.
5.  **Save & Print**: Click "Save & Print Bill" when done.

### Admin Dashboard (`/admin/login`)
1.  Login with: `admin` / `admin123`
2.  **View Bills**: See all past bills with details.
3.  **Export**: Download CSV reports by date range.

### Super Admin Dashboard (`/superadmin/login`)
1.  Login with: `superadmin` / `super123`
2.  **Analytics**: View total sales, today's sales, monthly sales.
3.  **Charts**: Sales trend (7 days) and category-wise breakdown.
4.  **Popular Items**: See top 10 most ordered items.
5.  **Menu Management**: Add/Edit/Delete menu items with images.

## Project Structure
```
├── app.py                 # Main Flask application (Controller)
├── models.py              # Database models and logic (Model)
├── templates/
│   ├── index.html         # Billing interface
│   ├── admin.html         # Admin bill logs
│   ├── login.html         # Login page
│   ├── superadmin.html    # Menu management
│   └── superadmin_dashboard.html  # Analytics dashboard
├── static/
│   ├── css/style.css      # Styles
│   ├── js/script.js       # Frontend logic
│   └── uploads/           # Uploaded images
└── restaurant.db          # SQLite database (auto-created)
```

## Menu Categories
- 🍳 **South Indian**: Dosa, Idli, Vada, Uttapam, Rice items
- 🍗 **Biryani**: Chicken, Mutton, Veg, Egg
- 🥥 **Kerala**: Appam, Puttu, Parotta
- ☕ **Beverages**: Coffee, Tea, Lassi, Buttermilk
- 🍮 **Desserts**: Gulab Jamun, Payasam, Kesari
- 🥟 **Snacks**: Samosa, Bajji, Bonda
