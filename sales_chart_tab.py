import tkinter as tk
from tkinter import messagebox, filedialog, ttk
from tkcalendar import DateEntry
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
import sqlite3
from db import get_connection
from datetime import datetime
from optimizer import (
    DB,
    run_in_thread,
    safe_call,
    clear_frame,
    load_image,
    check_low_stock
)


class SalesChartTab(tk.Frame):
    def __init__(self, parent, user, theme):
        super().__init__(parent, bg=theme["bg"])
        self.user = user
        self.theme = theme
        self.chart_type = tk.StringVar(value="bar")
        self.view_type = tk.StringVar(value="daily")

        self.create_widgets()

    def create_widgets(self):
        # --- Controls ---
        controls = tk.Frame(self, bg=self.theme["bg"])
        controls.pack(padx=20, pady=10, anchor="w")

        tk.Label(controls, text="📅 Select Date:", bg=self.theme["bg"], fg=self.theme["fg"], font=("Poppins", 11)).pack(side="left")
        self.date_entry = DateEntry(controls, font=("Poppins", 11), width=12, background='darkblue', foreground='white', borderwidth=2)
        self.date_entry.pack(side="left", padx=5)

        tk.Label(controls, text="📊 Chart Type:", bg=self.theme["bg"], fg=self.theme["fg"], font=("Poppins", 11)).pack(side="left", padx=(20, 5))
        chart_menu = ttk.Combobox(controls, textvariable=self.chart_type, values=["bar", "line"], state="readonly", font=("Poppins", 11), width=8)
        chart_menu.pack(side="left")

        tk.Label(controls, text="🕒 View:", bg=self.theme["bg"], fg=self.theme["fg"], font=("Poppins", 11)).pack(side="left", padx=(20, 5))
        view_menu = ttk.Combobox(controls, textvariable=self.view_type, values=["daily", "monthly"], state="readonly", font=("Poppins", 11), width=10)
        view_menu.pack(side="left")

        generate_btn = tk.Button(controls, text="📈 Generate Chart", command=self.generate_chart, bg="#007bff", fg="white", font=("Poppins", 11))
        generate_btn.pack(side="left", padx=20)

        export_btn = tk.Button(controls, text="💾 Export PNG", command=self.export_chart, bg="#28a745", fg="white", font=("Poppins", 11))
        export_btn.pack(side="left")

        # --- Chart Area ---
        self.chart_area = tk.Frame(self, bg=self.theme["bg"])
        self.chart_area.pack(fill="both", expand=True, padx=20, pady=10)

        self.figure = plt.Figure(figsize=(8, 5), dpi=100, facecolor=self.theme["bg"])
        self.canvas = FigureCanvasTkAgg(self.figure, master=self.chart_area)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    def generate_chart(self):
        conn = get_connection()
        cursor = conn.cursor()

        selected_date = self.date_entry.get_date().strftime("%Y-%m-%d")
        chart_type = self.chart_type.get()
        view = self.view_type.get()

        if view == "daily":
            cursor.execute("""
                SELECT product_name, SUM(quantity)
                FROM sales
                WHERE date = ?
                GROUP BY product_name
            """, (selected_date,))
            title = f"Sales on {selected_date}"
        else:
            selected_month = self.date_entry.get_date().strftime("%Y-%m")
            cursor.execute("""
                SELECT product_name, SUM(quantity)
                FROM sales
                WHERE strftime('%Y-%m', date) = ?
                GROUP BY product_name
            """, (selected_month,))
            title = f"Sales in {selected_month}"

        data = cursor.fetchall()
        conn.close()

        self.figure.clear()
        product_count = len(data)
        dynamic_width = max(8, product_count * 0.5)
        self.figure.set_size_inches(dynamic_width, 5)
        ax = self.figure.add_subplot(111)
        ax.set_facecolor(self.theme["bg"])
        self.figure.set_facecolor(self.theme["bg"])

        if not data:
            ax.text(0.5, 0.5, "No sales data", horizontalalignment='center', verticalalignment='center', transform=ax.transAxes, color='white', fontsize=14)
        else:
            product_names = [row[0] for row in data]
            quantities = [row[1] for row in data]

            if chart_type == "bar":
                ax.bar(product_names, quantities, color='skyblue')
            else:
                ax.plot(product_names, quantities, marker='o', linestyle='-', color='lime')

            ax.set_title(title, color='white')
            ax.set_ylabel("Quantity Sold", color='white')
            ax.set_xlabel("Products", color='white')
            ax.tick_params(colors='white')
            plt.setp(ax.get_xticklabels(), rotation=60, ha='right')
            self.figure.tight_layout(pad=4.0)

        self.canvas.draw()

    def export_chart(self):
        filename = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[["PNG files", "*.png"]])
        if filename:
            self.figure.savefig(filename)
            messagebox.showinfo("Exported", f"Chart saved as {filename}")
