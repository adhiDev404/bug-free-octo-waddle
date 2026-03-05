# 🍽️ Tasty Bites Restaurant Management App

A full-featured Restaurant Management System built with **Flask (Python)** for the backend and **HTML/CSS/JS** for the frontend. Includes a complete billing interface, table reservation system with visual table grid, admin dashboards, analytics, menu management, and CSV exports.

---

## ✨ Features

### 🧾 Billing
- **Menu Grid**: Food items displayed as cards with images and prices.
- **Category Filter & Search**: Filter by category or search by item name.
- **Quantity Modal**: Click any item to choose quantity before adding to the bill.
- **Bill Management**: Add, update quantity, and remove items from the current bill.
- **Save & Print**: One-click save and print receipt with auto-timestamp.

### 📅 Table Reservations *(New)*
- **Visual Table Grid**: Interactive T1–T10 number pad showing real-time availability.
  - 🟢 **Green** = Table available for the selected date & time.
  - 🟡 **Yellow** = Table already reserved — cannot be selected.
  - 🔵 **Blue** = Your currently selected table.
- **Pre-order Menu**: Add food items to a reservation in advance.
- **Double Booking Prevention**: The table grid is refreshed live when date/time is changed — reserved tables are blocked automatically.
- **Cancellation**: Admin can cancel reservations, which instantly releases the table.
- **Reservation Validation**: Name, phone (7–15 digits), date, time, and table are all required.

### 👤 Admin Dashboard
- **Bill Logs**: View all past bills with details and totals.
- **Reservation Management**: View all reservations with status (Booked / Completed / Cancelled).
- **Action Buttons**: Mark reservations as Completed or Cancelled.
- **Data Export**: Download CSV reports filtered by Today, Last 6 Months, or Custom Date Range.

### 📊 Super Admin Dashboard
- **Sales Analytics**: Total sales, today's sales, monthly revenue, average bill value.
- **Charts**: 7-day sales trend line chart + category-wise doughnut chart.
- **Popular Items**: Top 10 most ordered items by quantity.
- **Menu Management**: Add, edit, delete menu items with image upload or URL.

### 🔐 Authentication
- Separate login for **Admin** and **Super Admin** with hashed passwords.

---

## 🔐 Login Credentials

| Role | Username | Password | Access |
|------|----------|----------|--------|
| **Admin** | `admin` | `admin123` | Bill logs, Reservations, Export reports |
| **Super Admin** | `superadmin` | `super123` | Full dashboard, Analytics, Menu management |

---

## 🚀 Setup & Installation

### Prerequisites
- Python 3.x installed on your system.

### Steps

1. **Clone the repository**:
    ```bash
    git clone https://github.com/adhiDev404/bug-free-octo-waddle.git
    cd bug-free-octo-waddle
    ```

2. **Create a Virtual Environment** (Recommended):
    ```bash
    python -m venv venv
    # Windows:
    venv\Scripts\activate
    # macOS/Linux:
    source venv/bin/activate
    ```

3. **Install Dependencies**:
    ```bash
    pip install flask werkzeug
    ```

4. **Run the Application**:
    ```bash
    python app.py
    ```

5. **Open in Browser**:
    ```
    http://127.0.0.1:5000
    ```

The SQLite database (`restaurant.db`) and uploads folder are created automatically on first run.

---

## 🗺️ Routes / Pages

| URL | Access | Description |
|-----|--------|-------------|
| `/` | Public | Billing interface |
| `/reservations` | Public | Book a table with pre-order |
| `/admin/login` | Public | Admin login |
| `/admin` | Admin | Bill logs & CSV export |
| `/admin/reservations` | Admin | Manage all reservations |
| `/superadmin/login` | Public | Super Admin login |
| `/superadmin` | Super Admin | Analytics dashboard |
| `/superadmin/menu` | Super Admin | Menu item management |

---

## 🌐 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/menu` | Get all menu items |
| `POST` | `/api/menu` | Add a new menu item |
| `PUT` | `/api/menu/<id>` | Update a menu item |
| `DELETE` | `/api/menu/<id>` | Delete a menu item |
| `POST` | `/api/save_bill` | Save a bill |
| `GET` | `/api/bills` | Get all bills |
| `GET` | `/api/bill/<id>` | Get bill details |
| `POST` | `/api/reservations` | Create a reservation |
| `GET` | `/api/reservations` | Get all reservations |
| `PUT` | `/api/reservations/<id>/status` | Update reservation status |
| `GET` | `/api/tables/status?date=&time=` | Get reserved tables for a time slot |
| `GET` | `/api/export?filter=` | Export bills as CSV |
| `POST` | `/api/upload` | Upload a menu item image |

---

## 📁 Project Structure

```
├── app.py                        # Main Flask app — routes & controllers
├── models.py                     # SQLite database models & queries
├── restaurant.db                 # SQLite database (auto-created)
├── requirements.txt              # Python dependencies
├── templates/
│   ├── index.html                # Billing interface
│   ├── reservations.html         # Public table booking page
│   ├── admin.html                # Admin — bill logs
│   ├── admin_reservations.html   # Admin — reservation management
│   ├── login.html                # Shared login page
│   ├── superadmin.html           # Super Admin — menu management
│   └── superadmin_dashboard.html # Super Admin — analytics dashboard
├── static/
│   ├── css/style.css             # Global styles
│   ├── js/script.js              # Frontend billing logic
│   └── uploads/                  # Uploaded menu item images
└── BILLS/                        # Bill-related resources
```

---

## 🍛 Menu Categories (50+ Items Pre-loaded)

| Category | Items |
|----------|-------|
| 🍳 **South Indian** | Plain Dosa, Masala Dosa, Ghee Roast, Idli, Medu Vada, Uttapam, Pongal, ... |
| 🍗 **Biryani** | Chicken, Mutton, Veg, Egg |
| 🥥 **Kerala** | Appam, Puttu & Kadala, Kerala Parotta, ... |
| ☕ **Beverages** | Filter Coffee, Masala Tea, Lassi, Buttermilk, Badam Milk, ... |
| 🍮 **Desserts** | Gulab Jamun, Rasmalai, Kesari, Payasam, Mysore Pak |
| 🥟 **Snacks** | Samosa, Bajji/Pakoda, Bonda, Punugulu |

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Python 3, Flask |
| Database | SQLite (via `sqlite3`) |
| Frontend | HTML5, Vanilla CSS, JavaScript |
| Auth | SHA-256 hashed passwords, Flask sessions |
| Charts | Chart.js |
| Image Upload | Werkzeug `secure_filename` |

---

## 👨‍💻 Author

**adhiDev404** — [adhithanr@karunya.edu.in](mailto:adhithanr@karunya.edu.in)

GitHub: [https://github.com/adhiDev404/bug-free-octo-waddle](https://github.com/adhiDev404/bug-free-octo-waddle)
