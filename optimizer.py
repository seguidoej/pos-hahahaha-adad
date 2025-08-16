# optimizer.py
import sqlite3
import threading
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import traceback
import os

# --- 1. Threaded task wrapper to prevent UI freezing ---
def run_in_thread(func, *args, **kwargs):
    threading.Thread(target=lambda: safe_call(func, *args, **kwargs), daemon=True).start()

# --- 2. Universal error catcher for stability ---
def safe_call(func, *args, **kwargs):
    try:
        return func(*args, **kwargs)
    except Exception as e:
        traceback.print_exc()
        messagebox.showerror("System Error", f"An error occurred:\n{str(e)}")

# --- 3. Clean and destroy all widgets inside a frame ---
def clear_frame(frame):
    for widget in frame.winfo_children():
        widget.destroy()

# --- 4. Smart image loader with caching and error handling ---
_image_cache = {}
def load_image(path, size=(100, 100)):
    key = (path, size)
    if key not in _image_cache:
        try:
            img = Image.open(path).resize(size)
            _image_cache[key] = ImageTk.PhotoImage(img)
        except Exception as e:
            messagebox.showerror("Image Error", f"Failed to load image '{path}': {e}")
            return None
    return _image_cache[key]

# --- 5. SQLite connection handler with centralized execution ---
class DB:
    def __init__(self, path='pos.db'):
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.cursor = self.conn.cursor()

    def run(self, query, params=(), fetch=True):
        try:
            self.cursor.execute(query, params)
            self.conn.commit()
            if fetch:
                return self.cursor.fetchall()
        except Exception as e:
            messagebox.showerror("DB Error", str(e))
            return []

    def run_many(self, query, data_list):
        try:
            self.cursor.executemany(query, data_list)
            self.conn.commit()
        except Exception as e:
            messagebox.showerror("DB Batch Error", str(e))

    def close(self):
        self.conn.close()

# --- 6. Low stock check with callback and threading ---
def check_low_stock(db: DB, threshold=5, callback=None):
    def check():
        try:
            result = db.run("SELECT name, stock FROM products WHERE stock <= ?", (threshold,))
            if callback:
                callback(result)
        except Exception as e:
            messagebox.showerror("Stock Check Error", str(e))
    run_in_thread(check)

# --- 7. (Optional) Monitor memory usage if psutil is installed ---
def monitor_memory():
    try:
        import psutil
        pid = os.getpid()
        process = psutil.Process(pid)
        mem = process.memory_info().rss / 1024 / 1024
        print(f"[Memory Usage]: {mem:.2f} MB")
    except ImportError:
        print("psutil not installed — memory monitor skipped.")
