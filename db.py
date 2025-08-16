import sqlite3
import os
from datetime import datetime
from config import DB_FILE, BACKUP_DIR
from optimizer import (
    DB,
    run_in_thread,
    safe_call,
    clear_frame,
    load_image,
    check_low_stock
)

# --- Initialize DB if not exists ---
def init_db():
    db_dir = os.path.dirname(DB_FILE)
    if db_dir and not os.path.exists(db_dir):
        os.makedirs(db_dir, exist_ok=True)

    if not os.path.exists(DB_FILE):
        with open(DB_FILE, 'w'):
            pass

    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()

    # --- Tables ---
    c.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        category TEXT,
        size TEXT,
        price REAL NOT NULL,
        stock INTEGER DEFAULT 0
    )""")

    c.execute("PRAGMA table_info(products)")
    columns = [col[1] for col in c.fetchall()]
    if "barcode" not in columns:
        c.execute("ALTER TABLE products ADD COLUMN barcode TEXT")
    if "code" not in columns:
        c.execute("ALTER TABLE products ADD COLUMN code TEXT")
    if "description" not in columns:
        c.execute("ALTER TABLE products ADD COLUMN description TEXT")
    if "shelf_no" not in columns:
        c.execute("ALTER TABLE products ADD COLUMN shelf_no TEXT")
    if "product_code" not in columns:
        c.execute("ALTER TABLE products ADD COLUMN product_code TEXT")
    if "date_delivered" not in columns:
        c.execute("ALTER TABLE products ADD COLUMN date_delivered TEXT")
    if "date_sold" not in columns:
        c.execute("ALTER TABLE products ADD COLUMN date_sold TEXT")

    # Check and add transaction_id column to sales table
    c.execute("PRAGMA table_info(sales)")
    sales_columns = [col[1] for col in c.fetchall()]
    if "transaction_id" not in sales_columns:
        c.execute("ALTER TABLE sales ADD COLUMN transaction_id TEXT")
    if "product_name" not in sales_columns:
        c.execute("ALTER TABLE sales ADD COLUMN product_name TEXT")
    if "price" not in sales_columns:
        c.execute("ALTER TABLE sales ADD COLUMN price REAL")

    c.execute("""CREATE TABLE IF NOT EXISTS sales (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        transaction_id TEXT,
        product_name TEXT NOT NULL,
        quantity INTEGER NOT NULL,
        price REAL NOT NULL,
        total_price REAL NOT NULL,
        date TEXT NOT NULL,
        time TEXT NOT NULL,
        sold_by TEXT NOT NULL
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS customers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        contact TEXT,
        notes TEXT
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        action TEXT NOT NULL,
        performed_by TEXT NOT NULL,
        timestamp TEXT NOT NULL
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS returns (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_name TEXT NOT NULL,
        product_name TEXT NOT NULL,
        refund_amount REAL NOT NULL,
        date TEXT NOT NULL,
        product_id INTEGER,
        FOREIGN KEY(product_id) REFERENCES products(id)
    )""")

    # --- Default Admin ---
    c.execute("SELECT * FROM users WHERE username = 'admin'")
    if not c.fetchone():
        c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", ("admin", "admin", "Admin"))

    conn.commit()
    conn.close()

# --- Get Connection ---
def get_connection():
    conn = sqlite3.connect(DB_FILE, timeout=5.0, isolation_level=None)
    conn.execute("PRAGMA journal_mode=WAL")
    return conn

# --- Insert Log Entry (Fixed to accept existing connection) ---
def log_action(action, performed_by, conn=None):
    close_conn = False
    try:
        if conn is None:
            conn = get_connection()
            close_conn = True

        c = conn.cursor()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        c.execute("INSERT INTO logs (action, performed_by, timestamp) VALUES (?, ?, ?)", (action, performed_by, timestamp))

        if close_conn:
            conn.commit()

    except Exception as e:
        if close_conn:
            conn.rollback()
        print(f"Log error: {e}")
    finally:
        if close_conn:
            conn.close()

# --- Manual Backup ---
def backup_database():
    os.makedirs(BACKUP_DIR, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = os.path.join(BACKUP_DIR, f"bikeshop_backup_{timestamp}.db")
    if os.path.exists(DB_FILE):
        with open(DB_FILE, 'rb') as src, open(backup_file, 'wb') as dst:
            dst.write(src.read())
        return backup_file
    return None

# --- Update Username ---
def update_username(user_id, new_username):
    conn = get_connection()
    c = conn.cursor()
    try:
        c.execute("UPDATE users SET username = ? WHERE id = ?", (new_username, user_id))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

# --- Restock Product (for Returns) ---
def restock_product(product_name, quantity=1):
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE products SET stock = stock + ? WHERE name = ?", (quantity, product_name))
    conn.commit()
    conn.close()

# --- Get Product ID by Name ---
def get_product_id_by_name(name):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT id FROM products WHERE name = ?", (name,))
    result = c.fetchone()
    conn.close()
    return result[0] if result else None

# --- Deduct Sales Entry ---
def deduct_sales_entry(product_id, quantity_to_deduct=1):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""SELECT id, quantity, total_price FROM sales WHERE product_id = ? ORDER BY id DESC LIMIT 1""", (product_id,))
    result = c.fetchone()

    if result:
        sale_id, current_qty, total_price = result
        unit_price = total_price / current_qty if current_qty else 0
        if quantity_to_deduct >= current_qty:
            c.execute("DELETE FROM sales WHERE id = ?", (sale_id,))
        else:
            new_qty = current_qty - quantity_to_deduct
            new_total = unit_price * new_qty
            c.execute("UPDATE sales SET quantity = ?, total_price = ? WHERE id = ?", (new_qty, new_total, sale_id))

        conn.commit()

    conn.close()
