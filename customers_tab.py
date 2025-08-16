import tkinter as tk
from tkinter import messagebox, ttk
from db import get_connection, log_action
from optimizer import (
    DB,
    run_in_thread,
    safe_call,
    clear_frame,
    load_image,
    check_low_stock
)


class CustomersTab(tk.Frame):
    def __init__(self, parent, user, theme):
        super().__init__(parent, bg=theme["bg"])
        self.user = user
        self.theme = theme
        self.create_widgets()
        self.load_customers()

    def create_widgets(self):
        title = tk.Label(self, text="👥 Customer Records", font=("Helvetica", 14, "bold"),
                         bg=self.theme["bg"], fg=self.theme["fg"])
        title.pack(pady=10)

        # Table with hidden ID column
        self.tree = ttk.Treeview(self, columns=("ID", "Name", "Contact", "Notes"), show="headings")
        self.tree.heading("ID", text="ID")
        self.tree.heading("Name", text="Name")
        self.tree.heading("Contact", text="Contact")
        self.tree.heading("Notes", text="Notes")
        self.tree.column("ID", width=0, stretch=False)  # hide ID
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

        btns = tk.Frame(self, bg=self.theme["bg"])
        btns.pack(pady=5)

        tk.Button(btns, text="➕ Add Customer", command=self.add_customer, bg="#28a745", fg="white").pack(side="left", padx=5)
        tk.Button(btns, text="🗑️ Delete Customer", command=self.delete_customer, bg="#dc3545", fg="white").pack(side="left", padx=5)

    def load_customers(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT id, name, contact, notes FROM customers")
        for row in c.fetchall():
            self.tree.insert("", "end", values=row)
        conn.close()

    def add_customer(self):
        win = tk.Toplevel(self)
        win.title("Add Customer")
        win.geometry("300x250")
        win.configure(bg=self.theme["bg"])
        win.grab_set()

        name_var = tk.StringVar()
        contact_var = tk.StringVar()
        notes_var = tk.StringVar()

        tk.Label(win, text="Name:", bg=self.theme["bg"], fg=self.theme["fg"]).pack()
        tk.Entry(win, textvariable=name_var, bg="#3a3a3a", fg="white", insertbackground="white").pack()

        tk.Label(win, text="Contact:", bg=self.theme["bg"], fg=self.theme["fg"]).pack()
        tk.Entry(win, textvariable=contact_var, bg="#3a3a3a", fg="white", insertbackground="white").pack()

        tk.Label(win, text="Notes:", bg=self.theme["bg"], fg=self.theme["fg"]).pack()
        tk.Entry(win, textvariable=notes_var, bg="#3a3a3a", fg="white", insertbackground="white").pack()

        def save():
            if not name_var.get():
                messagebox.showerror("Missing", "Name is required.")
                return
            conn = get_connection()
            c = conn.cursor()
            c.execute("INSERT INTO customers (name, contact, notes) VALUES (?, ?, ?)",
                      (name_var.get(), contact_var.get(), notes_var.get()))
            conn.commit()
            conn.close()
            log_action(f"Added customer {name_var.get()}", self.user["username"])
            self.load_customers()
            win.destroy()

        tk.Button(win, text="Save", command=save, bg="#007bff", fg="white").pack(pady=10)

    def delete_customer(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No selection", "Select a customer to delete.")
            return

        customer_id = self.tree.item(selected[0])["values"][0]
        customer_name = self.tree.item(selected[0])["values"][1]

        if messagebox.askyesno("Confirm", f"Delete customer '{customer_name}'?"):
            conn = get_connection()
            c = conn.cursor()
            c.execute("DELETE FROM customers WHERE id=?", (customer_id,))
            conn.commit()
            conn.close()
            log_action(f"Deleted customer {customer_name}", self.user["username"])
            self.load_customers()
