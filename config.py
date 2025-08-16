import sys
import os

APP_NAME = "💼 Saanman PH POS"
USE_DARK_MODE = True

# ✅ Safe base directory (works for .exe and .py)
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)  # If running as .exe
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))  # If running as .py

# ✅ Use user-safe data directory for runtime files (for setup-installed apps)
USER_DATA_DIR = os.path.join(os.environ.get("APPDATA", BASE_DIR), "NegosyoSoftPOS")
os.makedirs(USER_DATA_DIR, exist_ok=True)

# ✅ All runtime files go here to prevent permission errors
DB_FILE = os.path.join(USER_DATA_DIR, "database.db")
BACKUP_DIR = os.path.join(USER_DATA_DIR, "backup")
NOTES_FILE = os.path.join(USER_DATA_DIR, "notes.txt")

# ✅ 🔧 Force receipts to be saved in your actual folder (near your app)
RECEIPTS_DIR = os.path.abspath("receipts")
os.makedirs(RECEIPTS_DIR, exist_ok=True)

# 🔐 Roles and Categories
ROLES = ["Admin",  "Cashier"]

# Generic categories for any business
ALL_CATEGORIES = [
    "FOOD & BEVERAGES",
    "ELECTRONICS",
    "CLOTHING & ACCESSORIES", 
    "HOME & GARDEN",
    "HEALTH & BEAUTY",
    "SPORTS & OUTDOOR",
    "BOOKS & STATIONERY",
    "AUTOMOTIVE",
    "TOYS & GAMES",
    "OFFICE SUPPLIES",
    "PET SUPPLIES",
    "JEWELRY & WATCHES",
    "MUSICAL INSTRUMENTS",
    "ART & CRAFTS",
    "OTHER"
]

# Categories that might have sizes (can be customized per business)
CATEGORIES_WITH_SIZES = {
    "CLOTHING & ACCESSORIES": ["XS", "S", "M", "L", "XL", "XXL"],
    "FOOTWEAR": ["5", "6", "7", "8", "9", "10", "11", "12"],
    "ELECTRONICS": ["Small", "Medium", "Large"],
    "HOME & GARDEN": ["Small", "Medium", "Large"]
}

LOW_STOCK_ALERT = 5

# ✅ Theme Picker
DARK_THEME = {
    "bg": "#0f172a", "fg": "#f1f5f9", "button_bg": "#1e293b",
    "button_hover": "#334155", "entry_bg": "#1e1b4b",
    "select_bg": "#38bdf8", "select_fg": "#0f172a"
}

LIGHT_THEME = {
    "bg": "#fefce8", "fg": "#111827", "button_bg": "#facc15",
    "button_hover": "#fbbf24", "entry_bg": "#ffffff",
    "select_bg": "#93c5fd", "select_fg": "#1e3a8a"
}

CURRENT_THEME = DARK_THEME if USE_DARK_MODE else LIGHT_THEME
CATEGORIES = ALL_CATEGORIES
SIZE_CATEGORIES = CATEGORIES_WITH_SIZES
