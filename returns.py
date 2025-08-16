import tkinter as tk
from tkinter import messagebox, ttk, filedialog
from datetime import datetime
from db import get_connection, log_action
from theme_utils import (
    create_dark_frame,
    create_dark_label,
    create_dark_label_frame,
    create_styled_treeview,
    create_styled_entry
)


class ReturnTab(tk.Frame):
    def __init__(self, master, user, theme):
        super().__init__(master, bg=theme["bg"])
        self.user = user
        self.theme = theme
        
        # Check if user is cashier
        if user.get('role', '').lower() != 'cashier':
            self.show_access_denied()
            return
            
        self.build_ui()

    def build_ui(self):
        # Header with title and status
        header_frame = create_dark_frame(self, self.theme)
        header_frame.pack(fill="x", padx=20, pady=(15, 10))
        
        # Title
        title_label = create_dark_label(
            header_frame, 
            "🔄 Product Returns", 
            self.theme, 
            font=("Poppins", 20, "bold"),
            fg="#ef4444"
        )
        title_label.pack(side="left")
        
        # Status indicator
        status_label = create_dark_label(
            header_frame, 
            "● System Ready", 
            self.theme, 
            font=("Poppins", 12),
            fg="#10b981"
        )
        status_label.pack(side="right", pady=5)

        # Main container
        main_container = create_dark_frame(self, self.theme)
        main_container.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Left side - Return Form
        left_side = create_dark_frame(main_container, self.theme)
        left_side.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        # Right side - Product Selection
        right_side = create_dark_frame(main_container, self.theme)
        right_side.pack(side="right", fill="both", expand=True, padx=(10, 0))
        
        # ===== LEFT SIDE: RETURN FORM =====
        form_section = create_dark_label_frame(left_side, "📝 Return Details", self.theme)
        form_section.pack(fill="both", expand=True)
        
        # Customer Information
        customer_section = create_dark_frame(form_section, self.theme)
        customer_section.pack(fill="x", padx=20, pady=10)
        
        create_dark_label(
            customer_section, 
            "👤 Customer Name", 
            self.theme, 
            font=("Poppins", 12, "bold"),
            fg="#3b82f6"
        ).pack(anchor="w", pady=(0, 5))
        
        self.customer_entry = create_styled_entry(
            customer_section, 
            self.theme, 
            font=("Poppins", 12),
            width=35
        )
        self.customer_entry.pack(fill="x")
        
        # Selected Product Display
        product_display_section = create_dark_frame(form_section, self.theme)
        product_display_section.pack(fill="x", padx=20, pady=10)
        
        create_dark_label(
            product_display_section, 
            "📦 Selected Product", 
            self.theme, 
            font=("Poppins", 12, "bold"),
            fg="#3b82f6"
        ).pack(anchor="w", pady=(0, 5))
        
        # Product info display
        self.product_info_frame = create_dark_frame(product_display_section, self.theme)
        self.product_info_frame.configure(bg="#1f2937", relief="solid", bd=1)
        self.product_info_frame.pack(fill="x", pady=(0, 5))
        
        self.product_name_label = create_dark_label(
            self.product_info_frame, 
            "No product selected", 
            self.theme, 
            font=("Poppins", 11),
            fg="#9ca3af"
        )
        self.product_name_label.pack(anchor="w", padx=15, pady=8)
        
        # Return Quantity
        quantity_section = create_dark_frame(form_section, self.theme)
        quantity_section.pack(fill="x", padx=20, pady=10)
        
        create_dark_label(
            quantity_section, 
            "🔢 Return Quantity", 
            self.theme, 
            font=("Poppins", 12, "bold"),
            fg="#3b82f6"
        ).pack(anchor="w", pady=(0, 5))
        
        qty_input_frame = create_dark_frame(quantity_section, self.theme)
        qty_input_frame.pack(fill="x")
        
        self.qty_var = tk.StringVar(value="1")
        self.qty_entry = create_styled_entry(
            qty_input_frame, 
            self.theme, 
            textvariable=self.qty_var,
            font=("Poppins", 12),
            width=15
        )
        self.qty_entry.pack(side="left")
        
        # Refund Amount Display
        refund_section = create_dark_frame(form_section, self.theme)
        refund_section.pack(fill="x", padx=20, pady=10)
        
        create_dark_label(
            refund_section, 
            "💰 Refund Amount", 
            self.theme, 
            font=("Poppins", 12, "bold"),
            fg="#3b82f6"
        ).pack(anchor="w", pady=(0, 5))
        
        self.refund_display_frame = create_dark_frame(refund_section, self.theme)
        self.refund_display_frame.configure(bg="#059669", relief="solid", bd=1)
        self.refund_display_frame.pack(fill="x", pady=(0, 5))
        
        self.refund_amount_label = create_dark_label(
            self.refund_display_frame, 
            "₱0.00", 
            self.theme, 
            font=("Poppins", 16, "bold"),
            fg="white"
        )
        self.refund_amount_label.configure(bg="#059669")
        self.refund_amount_label.pack(padx=15, pady=12)
        
        # Action Buttons
        actions_section = create_dark_frame(form_section, self.theme)
        actions_section.pack(fill="x", padx=20, pady=15)
        
        # Main action button
        self.process_btn = tk.Button(
            actions_section, 
            text="✅ PROCESS RETURN", 
            command=self.confirm_refund,
            font=("Poppins", 14, "bold"),
            bg="#10b981",
            fg="white",
            activebackground="#059669",
            activeforeground="white",
            relief="flat",
            padx=30,
            pady=10,
            cursor="hand2"
        )
        self.process_btn.pack(fill="x", pady=(0, 8))
        
        # Secondary buttons
        secondary_buttons = create_dark_frame(actions_section, self.theme)
        secondary_buttons.pack(fill="x")
        
        self.print_btn = tk.Button(
            secondary_buttons, 
            text="🖨️ Print Receipt", 
            command=self.print_last_receipt,
            font=("Poppins", 11, "bold"),
            bg="#3b82f6",
            fg="white",
            activebackground="#2563eb",
            activeforeground="white",
            relief="flat",
            padx=20,
            pady=6,
            cursor="hand2"
        )
        self.print_btn.pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        self.clear_btn = tk.Button(
            secondary_buttons, 
            text="🗑️ Clear Form", 
            command=self.clear_form,
            font=("Poppins", 11, "bold"),
            bg="#6b7280",
            fg="white",
            activebackground="#4b5563",
            activeforeground="white",
            relief="flat",
            padx=20,
            pady=6,
            cursor="hand2"
        )
        self.clear_btn.pack(side="right", fill="x", expand=True, padx=(5, 0))
        
        # ===== RIGHT SIDE: PRODUCT SELECTION =====
        product_section = create_dark_label_frame(right_side, "📦 Product Selection", self.theme)
        product_section.pack(fill="both", expand=True)
        
        # Search controls
        search_controls = create_dark_frame(product_section, self.theme)
        search_controls.pack(fill="x", padx=20, pady=15)
        
        # Barcode search
        barcode_frame = create_dark_frame(search_controls, self.theme)
        barcode_frame.pack(fill="x", pady=(0, 10))
        
        create_dark_label(
            barcode_frame, 
            "🔍 Scan Barcode", 
            self.theme, 
            font=("Poppins", 11, "bold")
        ).pack(anchor="w", pady=(0, 5))
        
        barcode_input_frame = create_dark_frame(barcode_frame, self.theme)
        barcode_input_frame.pack(fill="x")
        
        self.barcode_var = tk.StringVar()
        self.barcode_entry = create_styled_entry(
            barcode_input_frame, 
            self.theme, 
            textvariable=self.barcode_var,
            font=("Poppins", 11),
            width=20
        )
        self.barcode_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.barcode_entry.bind("<Return>", self.handle_barcode)
        
        search_btn = tk.Button(
            barcode_input_frame, 
            text="🔍 Search", 
            command=self.handle_barcode,
            font=("Poppins", 10, "bold"),
            bg="#3b82f6",
            fg="white",
            activebackground="#2563eb",
            activeforeground="white",
            relief="flat",
            padx=15,
            pady=5,
            cursor="hand2"
        )
        search_btn.pack(side="right")
        
        # Name search
        name_search_frame = create_dark_frame(search_controls, self.theme)
        name_search_frame.pack(fill="x")
        
        create_dark_label(
            name_search_frame, 
            "🔎 Search by Name", 
            self.theme, 
            font=("Poppins", 11, "bold")
        ).pack(anchor="w", pady=(0, 5))
        
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *args: self.load_products())
        self.product_search = create_styled_entry(
            name_search_frame, 
            self.theme, 
            textvariable=self.search_var,
            font=("Poppins", 11),
            width=30
        )
        self.product_search.pack(fill="x")
        
        # Products table
        table_frame = create_dark_frame(product_section, self.theme)
        table_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        create_dark_label(
            table_frame, 
            "📋 Available Products", 
            self.theme, 
            font=("Poppins", 11, "bold"),
            fg="#10b981"
        ).pack(anchor="w", pady=(0, 8))
        
        self.tree = create_styled_treeview(
            table_frame,
            ("Product", "Price", "Stock"),
            self.theme,
            height=6
        )
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", self.on_product_select)
        
        # Load initial data
        self.load_products()

    def show_access_denied(self):
        """Show access denied message for non-cashiers"""
        access_frame = create_dark_frame(self, self.theme)
        access_frame.pack(expand=True, fill="both")
        
        create_dark_label(
            access_frame,
            "🚫 ACCESS DENIED",
            self.theme,
            font=("Poppins", 24, "bold"),
            fg="#ef4444"
        ).pack(pady=50)
        
        create_dark_label(
            access_frame,
            "This returns processing interface is for CASHIERS only.",
            self.theme,
            font=("Poppins", 14),
            fg="#f59e0b"
        ).pack(pady=10)
        
        create_dark_label(
            access_frame,
            "Admins can monitor returns in the Admin Returns tab.",
            self.theme,
            font=("Poppins", 12),
            fg="#6b7280"
        ).pack(pady=10)

    def clear_form(self):
        """Clear all form fields"""
        self.customer_entry.delete(0, tk.END)
        self.barcode_var.set("")
        self.search_var.set("")
        self.qty_var.set("1")
        self.selected_product = None
        self.update_product_display()
        self.update_refund_display()
        messagebox.showinfo("Form Cleared", "All form fields have been cleared.")

    def update_product_display(self):
        """Update the product display section"""
        if hasattr(self, 'selected_product') and self.selected_product:
            # Get product details
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT price, stock FROM products WHERE name = ?", (self.selected_product,))
            result = cursor.fetchone()
            conn.close()
            
            if result:
                price, stock = result
                display_text = f"{self.selected_product}\nPrice: ₱{price} | Stock: {stock} units"
                self.product_name_label.configure(text=display_text, fg="white")
                self.product_info_frame.configure(bg="#1f2937")
        else:
            self.product_name_label.configure(text="No product selected", fg="#9ca3af")
            self.product_info_frame.configure(bg="#1f2937")

    def update_refund_display(self):
        """Update the refund amount display"""
        if hasattr(self, 'selected_product') and self.selected_product:
            try:
                qty = int(self.qty_var.get())
                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute("SELECT price FROM products WHERE name = ?", (self.selected_product,))
                result = cursor.fetchone()
                conn.close()
                
                if result:
                    price = result[0]
                    refund_amount = price * qty
                    self.refund_amount_label.configure(text=f"₱{refund_amount:.2f}")
                    return
            except ValueError:
                pass
        
        self.refund_amount_label.configure(text="₱0.00")

    def print_last_receipt(self):
        """Print the last processed return receipt"""
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT customer_name, product_name, quantity, refund_amount, date, time
                FROM returns 
                ORDER BY date DESC, time DESC 
                LIMIT 1
            """)
            last_return = cursor.fetchone()
            conn.close()
            
            if last_return:
                customer, product, qty, refund, date, time = last_return
                self.show_receipt(customer, product, qty, refund, date, time)
            else:
                messagebox.showwarning("No Returns", "No returns found to print receipt for.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to get last return: {e}")

    def handle_barcode(self, event=None):
        code = self.barcode_var.get().strip()
        if not code:
            return

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT name, price, stock FROM products WHERE barcode = ?", (code,))
        product = cursor.fetchone()
        conn.close()

        if product:
            self.selected_product = product[0]
            self.update_product_display()
            self.update_refund_display()
            messagebox.showinfo("Product Found", f"Product: {product[0]}\nPrice: ₱{product[1]}\nStock: {product[2]}")
        else:
            messagebox.showwarning("Not Found", f"No product with barcode {code}")

    def on_product_select(self, event):
        """Handle product selection from the table"""
        selected = self.tree.selection()
        if selected:
            item = self.tree.item(selected[0])
            product_name = item["values"][0]
            self.selected_product = product_name
            self.update_product_display()
            self.update_refund_display()

    def load_products(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        search_term = self.search_var.get().strip()
        conn = get_connection()
        cursor = conn.cursor()
        
        if search_term:
            cursor.execute("SELECT name, price, stock FROM products WHERE name LIKE ? ORDER BY name", (f"%{search_term}%",))
        else:
            cursor.execute("SELECT name, price, stock FROM products ORDER BY name LIMIT 50")
        
        products = cursor.fetchall()
        conn.close()

        for name, price, stock in products:
            self.tree.insert("", "end", values=(name, f"₱{price}", stock))

    def confirm_refund(self):
        """Process the return and issue refund"""
        customer = self.customer_entry.get().strip()
        product_name = getattr(self, 'selected_product', None)
        qty_str = self.qty_var.get().strip()

        if not all([customer, product_name, qty_str]):
            messagebox.showerror("Error", "Please fill all fields and select a product")
            return

        try:
            qty = int(qty_str)
            if qty <= 0:
                raise ValueError("Quantity must be positive")
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid quantity")
            return

        # Get product details and validate
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT price, stock FROM products WHERE name = ?", (product_name,))
        result = cursor.fetchone()
        
        if not result:
            messagebox.showerror("Error", "Product not found in database")
            conn.close()
            return

        price, current_stock = result[0], result[1]
        refund_amount = price * qty

        # Confirm the return with user
        confirm_msg = f"""
Confirm Return:
===============
Customer: {customer}
Product: {product_name}
Quantity: {qty}
Refund Amount: ₱{refund_amount:.2f}
Current Stock: {current_stock} units
New Stock After Return: {current_stock + qty} units

Do you want to process this return?
        """
        
        if not messagebox.askyesno("Confirm Return", confirm_msg):
            conn.close()
            return

        try:
            # Restock product
            cursor.execute("UPDATE products SET stock = stock + ? WHERE name = ?", (qty, product_name))
            
            # Record return
            current_time = datetime.now().strftime("%H:%M:%S")
            current_date = datetime.now().strftime("%Y-%m-%d")
            cursor.execute("""
                INSERT INTO returns (customer_name, product_name, quantity, refund_amount, date, time, processed_by)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (customer, product_name, qty, refund_amount, current_date, current_time, self.user["username"]))
            
            conn.commit()
            conn.close()

            # Log the action
            try:
                log_action(self.user['username'], "Return", f"Processed return for {customer}: {product_name} x{qty} (₱{refund_amount:.2f})")
            except:
                pass

            # Show success message with option to print receipt
            success_msg = f"""
✅ Return Processed Successfully!

Customer: {customer}
Product: {product_name}
Quantity: {qty}
Refund Amount: ₱{refund_amount:.2f}
Date: {current_date}
Time: {current_time}
Processed by: {self.user['username']}

Would you like to print a receipt?
            """
            
            if messagebox.askyesno("Return Successful", success_msg):
                self.show_receipt(customer, product_name, qty, refund_amount, current_date, current_time)
            
            # Clear form
            self.clear_form()
            
        except Exception as e:
            conn.rollback()
            conn.close()
            messagebox.showerror("Database Error", f"Failed to process return: {e}")

    def show_receipt(self, customer, product, qty, refund, date, time):
        win = tk.Toplevel(self)
        win.title("Return Receipt")
        win.geometry("400x500")
        win.configure(bg=self.theme["bg"])
        win.resizable(False, False)
        win.grab_set()

        receipt_text = f"""
RETURN RECEIPT
==============

Customer: {customer}
Product: {product}
Quantity: {qty}
Refund Amount: ₱{refund:.2f}
Date: {date}
Time: {time}
Processed by: {self.user['username']}

Thank you for your business!
        """

        tk.Label(win, text=receipt_text, justify="left", font=("Poppins", 10),
                bg=self.theme["bg"], fg=self.theme["fg"]).pack(pady=20, padx=20)

        def do_print():
            # Print logic here
            messagebox.showinfo("Print", "Receipt sent to printer")

        btn_frame = tk.Frame(win, bg=self.theme["bg"])
        btn_frame.pack(pady=20)

        tk.Button(win, text="🖨 Print", command=do_print, bg="#007bff", fg="white").pack(side="left", padx=20, pady=10)
        tk.Button(win, text="✅ OK", command=win.destroy, bg="#28a745", fg="white").pack(side="right", padx=20, pady=10)
