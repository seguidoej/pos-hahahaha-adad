import tkinter as tk
from tkinter import ttk
from db import get_connection
from datetime import datetime

class BestSellersTab(tk.Frame):
    def __init__(self, parent, user, theme):
        super().__init__(parent, bg=theme["bg"])
        self.user = user
        self.theme = theme
        self.create_widgets()
        self.load_best_sellers()

    def create_widgets(self):
        # --- Title ---
        title = tk.Label(self, text="📌 Best Sellers", font=("Poppins", 16, "bold"),
                         bg=self.theme["bg"], fg=self.theme["fg"])
        title.pack(pady=15)

        # --- Filter by Date Range ---
        filter_frame = tk.Frame(self, bg=self.theme["bg"])
        filter_frame.pack(pady=5)

        self.from_date = tk.StringVar(value=datetime.now().strftime("%Y-01-01"))
        self.to_date = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))

        tk.Label(filter_frame, text="From:", bg=self.theme["bg"], fg=self.theme["fg"], font=("Poppins", 10)).grid(row=0, column=0, padx=5, pady=5, sticky="e")
        tk.Entry(filter_frame, textvariable=self.from_date, width=12, font=("Poppins", 10), bg="#3a3a3a", fg="white", insertbackground="white").grid(row=0, column=1, pady=5)
        
        tk.Label(filter_frame, text="To:", bg=self.theme["bg"], fg=self.theme["fg"], font=("Poppins", 10)).grid(row=0, column=2, padx=5, pady=5, sticky="e")
        tk.Entry(filter_frame, textvariable=self.to_date, width=12, font=("Poppins", 10), bg="#3a3a3a", fg="white", insertbackground="white").grid(row=0, column=3, pady=5)

        tk.Button(filter_frame, text="📊 Apply", bg="#007bff", fg="white", font=("Poppins", 10, "bold"),
                  command=self.load_best_sellers).grid(row=0, column=4, padx=10, pady=5)

        # --- Treeview for Best Sellers ---
        self.tree = ttk.Treeview(self, columns=("Product", "Total Sold"), show="headings", height=15)
        self.tree.heading("Product", text="🛒 Product")
        self.tree.heading("Total Sold", text="📦 Total Sold")
        self.tree.column("Product", anchor="center", width=300)
        self.tree.column("Total Sold", anchor="center", width=120)
        self.tree.pack(fill="both", expand=True, padx=20, pady=15)

    def load_best_sellers(self):
        conn = get_connection()
        c = conn.cursor()
        c.execute("""
            SELECT product_name, SUM(quantity) AS total_sold
            FROM sales
            WHERE date BETWEEN ? AND ?
            GROUP BY product_name
            ORDER BY total_sold DESC
        """, (self.from_date.get(), self.to_date.get()))
        rows = c.fetchall()
        conn.close()

        for item in self.tree.get_children():
            self.tree.delete(item)
        for name, qty in rows:
            self.tree.insert("", "end", values=(name, qty))
