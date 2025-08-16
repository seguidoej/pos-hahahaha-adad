import tkinter as tk
from tkinter import filedialog, messagebox
import csv
from db import get_connection

class ImportTab(tk.Frame):
    def __init__(self, master, user, theme):
        super().__init__(master, bg=theme["bg"])
        self.user = user
        self.theme = theme
        self.build_ui()

    def build_ui(self):
        tk.Label(
            self,
            text="📂 Import Inventory",
            font=("Poppins", 16, "bold"),
            bg=self.theme["bg"],
            fg=self.theme["fg"]
        ).pack(pady=(25, 10))

        tk.Label(
            self,
            text="Upload exported inventory CSV file (Name, Price, Stock, Barcode)",
            font=("Poppins", 10),
            bg=self.theme["bg"],
            fg=self.theme["fg"]
        ).pack(pady=(0, 15))

        tk.Button(
            self,
            text="📁 Choose CSV File to Import",
            font=("Poppins", 11, "bold"),
            bg="#0ea5e9",
            fg="white",
            padx=15,
            pady=6,
            command=self.import_products,
            cursor="hand2",
            relief="flat"
        ).pack(pady=10)

    def import_products(self):
        file_path = filedialog.askopenfilename(
            title="Import File",
            filetypes=[("CSV Files", "*.csv")]
        )
        if not file_path:
            return

        try:
            with open(file_path, "r", encoding="utf-8") as file:
                reader = csv.reader(file)
                headers = next(reader, None)  # skip header row

                inserted = 0
                skipped = 0

                conn = get_connection()
                c = conn.cursor()

                for row in reader:
                    if len(row) != 4:
                        skipped += 1
                        continue

                    name, price, stock, barcode = [x.strip() for x in row]

                    if not name:
                        skipped += 1
                        continue

                    try:
                        price = float(price)
                        stock = int(stock)
                    except:
                        skipped += 1
                        continue

                    # Check for duplicate by name OR barcode
                    c.execute("SELECT id FROM products WHERE LOWER(name)=? OR barcode=?", (name.lower(), barcode))
                    if c.fetchone():
                        skipped += 1
                        continue

                    c.execute(
                        "INSERT INTO products (name, price, stock, barcode) VALUES (?, ?, ?, ?)",
                        (name, price, stock, barcode)
                    )
                    inserted += 1

                conn.commit()
                conn.close()

                messagebox.showinfo("Import Result", f"✅ Imported: {inserted} items\n❌ Skipped: {skipped}")

        except Exception as e:
            messagebox.showerror("Import Error", f"An error occurred:\n{e}")
