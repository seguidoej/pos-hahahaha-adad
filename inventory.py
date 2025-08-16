# ... [no changes to imports]
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
from db import get_connection, log_action
from optimizer import (
    DB,
    run_in_thread,
    safe_call,
    clear_frame,
    load_image,
    check_low_stock
)
from tkcalendar import DateEntry
from theme_utils import (
    create_dark_frame,
    create_dark_label,
    create_dark_label_frame,
    create_styled_treeview,
    create_styled_treeview_with_tree,
    create_styled_button,
    create_styled_entry,
    apply_dark_theme_to_treeview,
    apply_dark_theme_to_scrollbar,
    create_styled_combobox
)
from datetime import datetime
from config import DARK_THEME

class InventoryTab(tk.Frame):
    def __init__(self, parent, user, theme):
        super().__init__(parent, bg=theme["bg"])
        self.user = user
        self.theme = theme
        self.selected_product_id = None
        self.create_widgets()
        self.load_master_detail_products()
        self.bind_all("<Control-f>", lambda e: self.focus_search())

    def create_widgets(self):
        # Check user role
        is_cashier = self.user.get("role", "").lower() == "cashier"
        
        # Header with title
        header_frame = create_dark_frame(self, self.theme)
        header_frame.pack(fill="x", padx=15, pady=(10, 5))
        
        if is_cashier:
            create_dark_label(
                header_frame, 
                "🔍 Product Search (Cashier Mode)", 
                self.theme, 
                font=("Poppins", 16, "bold")
            ).pack(side="left")
            
            # Add cashier info
            create_dark_label(
                header_frame, 
                f"👤 {self.user.get('username', 'Cashier')} - Search Only", 
                self.theme, 
                font=("Poppins", 10, "italic"),
                fg="#6b7280"
            ).pack(side="right")
        else:
            create_dark_label(
                header_frame, 
                "📦 Inventory Management", 
                self.theme, 
                font=("Poppins", 16, "bold")
            ).pack(side="left")

        # Search and controls frame
        search_frame = create_dark_frame(self, self.theme)
        search_frame.pack(fill="x", padx=15, pady=5)
        
        # Search section
        search_section = create_dark_frame(search_frame, self.theme)
        search_section.pack(side="left", fill="x", expand=True)
        
        create_dark_label(
            search_section, 
            "🔍 Search:", 
            self.theme, 
            font=("Poppins", 10)
        ).pack(side="left", padx=(0, 5))
        
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *args: self.load_master_detail_products())
        self.search_entry = create_styled_entry(
            search_section, 
            self.theme, 
            textvariable=self.search_var, 
            width=30, 
            font=("Poppins", 10)
        )
        self.search_entry.pack(side="left", padx=(0, 10))
        
        # Filter section
        filter_section = create_dark_frame(search_frame, self.theme)
        filter_section.pack(side="left", padx=(0, 20))
        
        create_dark_label(
            filter_section, 
            "🔍 Filter:", 
            self.theme, 
            font=("Poppins", 10)
        ).pack(side="left", padx=(0, 5))
        
        self.filter_var = tk.StringVar(value="All")
        filter_combo = create_styled_combobox(
            filter_section,
            ["All", "Low Stock", "Out of Stock", "In Stock"],
            self.theme,
            textvariable=self.filter_var,
            width=12
        )
        filter_combo.pack(side="left")
        filter_combo.bind("<<ComboboxSelected>>", lambda e: self.apply_filter())
        
        # Action buttons section - Only show for non-cashiers
        if not is_cashier:
            action_frame = create_dark_frame(self, self.theme)
            action_frame.pack(fill="x", padx=15, pady=5)
            
            is_admin = self.user.get("role", "").lower() == "admin"
        
            # ADD ITEM button - Green
            add_btn = tk.Button(
                action_frame, 
                text="➕ ADD ITEM", 
                command=self.show_add_item_dialog,
                font=("Poppins", 11, "bold"),
                bg="#10b981",
                fg="white",
                activebackground="#059669",
                activeforeground="white",
                relief="flat",
                padx=20,
                pady=8,
                cursor="hand2"
            )
            add_btn.pack(side="left", padx=(0, 10))
            
            # RESTOCK button - Blue
            restock_btn = tk.Button(
                action_frame, 
                text="📦 RESTOCK", 
                command=self.show_restock_dialog,
                font=("Poppins", 11, "bold"),
                bg="#3b82f6",
                fg="white",
                activebackground="#2563eb",
                activeforeground="white",
                relief="flat",
                padx=20,
                pady=8,
                cursor="hand2"
            )
            restock_btn.pack(side="left", padx=(0, 10))
        
            if is_admin:
                # DELETE SELECTED button - Red
                delete_btn = tk.Button(
                    action_frame, 
                    text="🗑️ DELETE SELECTED", 
                    command=self.delete_selected_products,
                    font=("Poppins", 11, "bold"),
                    bg="#ef4444",
                    fg="white",
                    activebackground="#dc2626",
                    activeforeground="white",
                    relief="flat",
                    padx=20,
                    pady=8,
                    cursor="hand2"
                )
                delete_btn.pack(side="left", padx=(0, 10))
                
                # Import button - Purple
                import_btn = tk.Button(
                    action_frame, 
                    text="📥 Import", 
                    command=self.import_products,
                    font=("Poppins", 11, "bold"),
                    bg="#8b5cf6",
                    fg="white",
                    activebackground="#7c3aed",
                    activeforeground="white",
                    relief="flat",
                    padx=15,
                    pady=8,
                    cursor="hand2"
                )
                import_btn.pack(side="left", padx=(0, 10))
            
            # Export button - Orange
            export_btn = tk.Button(
                action_frame, 
                text="📤 Export", 
                command=self.export_inventory,
                font=("Poppins", 11, "bold"),
                bg="#f59e0b",
                fg="white",
                activebackground="#d97706",
                activeforeground="white",
                relief="flat",
                padx=15,
                pady=8,
                cursor="hand2"
            )
            export_btn.pack(side="left")

        # Master-detail table with enhanced borders
        if is_cashier:
            table_frame = create_dark_label_frame(self, "📋 Product Search Results (Read-Only)", self.theme)
        else:
            table_frame = create_dark_label_frame(self, "📋 Product List", self.theme)
        table_frame.pack(fill="both", expand=True, padx=15, pady=10)
        
        # Add inner padding frame for better spacing
        inner_frame = create_dark_frame(table_frame, self.theme)
        inner_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Create treeview with enhanced styling
        self.tree = create_styled_treeview_with_tree(
            inner_frame,
            columns=("Barcode", "Total Stock", "Price", "Date Delivered", "Shelf No.", "Description"),
            theme=self.theme
        )
        
        # Create a frame for treeview and scrollbars with pack layout
        tree_container = create_dark_frame(inner_frame, self.theme)
        tree_container.pack(fill="both", expand=True)
        
        # Add scrollbars for better navigation with theme styling
        tree_scroll_y = ttk.Scrollbar(tree_container, orient="vertical", command=self.tree.yview)
        tree_scroll_x = ttk.Scrollbar(tree_container, orient="horizontal", command=self.tree.xview)
        
        # Apply theme styling to scrollbars
        apply_dark_theme_to_scrollbar(tree_scroll_y, self.theme)
        apply_dark_theme_to_scrollbar(tree_scroll_x, self.theme)
        
        self.tree.configure(yscrollcommand=tree_scroll_y.set, xscrollcommand=tree_scroll_x.set)
        
        # Use pack layout for consistent geometry management
        tree_scroll_y.pack(side="right", fill="y")
        tree_scroll_x.pack(side="bottom", fill="x")
        self.tree.pack(side="left", fill="both", expand=True)
        
        # Bind events
        self.tree.bind('<<TreeviewOpen>>', self.on_treeview_open)
        self.tree.bind('<<TreeviewClose>>', self.on_treeview_close)
        self.tree.bind('<<TreeviewSelect>>', self.on_tree_select)
        
        # Only allow editing for non-cashiers
        if not is_cashier:
            self.tree.bind('<Double-1>', self.edit_product_popup)
        
        # Bind keyboard shortcuts - Only for non-cashiers
        if not is_cashier:
            self.tree.bind('<Control-a>', self.select_all_products)
            self.tree.bind('<Control-A>', self.select_all_products)
            self.tree.bind('<Delete>', self.delete_selected_products)
            self.tree.bind('<Control-d>', self.delete_selected_products)
            self.tree.bind('<Control-D>', self.delete_selected_products)
        
        # Status bar with keyboard shortcuts
        status_frame = create_dark_frame(self, self.theme)
        status_frame.pack(side="bottom", fill="x", padx=15, pady=5)
        
        if is_cashier:
            self.status_label = create_dark_label(
                status_frame, 
                "🔍 Search Mode - Read Only Access", 
                self.theme, 
                font=("Poppins", 9, "italic"),
                fg="#6b7280"
            )
            self.status_label.pack(side="left")
            
            # Cashier shortcuts info
            shortcuts_label = create_dark_label(
                status_frame,
                "Ctrl+F: Focus Search | Search products by name, barcode, or description",
                self.theme,
                font=("Poppins", 8),
                fg="#6b7280"
            )
        else:
            self.status_label = create_dark_label(
                status_frame, 
                "Ready", 
                self.theme, 
                font=("Poppins", 9, "italic")
            )
            self.status_label.pack(side="left")
            
            # Keyboard shortcuts info
            shortcuts_label = create_dark_label(
                status_frame,
                "Ctrl+A: Select All | Delete/Ctrl+D: Delete Selected | Button: Delete Selected",
                self.theme,
            font=("Poppins", 8, "italic"),
            fg="#6b7280"
        )
        shortcuts_label.pack(side="right")
        
        # Store the is_cashier flag for later use
        self.is_cashier = is_cashier
        
        self.load_master_detail_products()

    def check_cashier_access(self):
        """Check if current user is a cashier and show access denied message"""
        if self.is_cashier:
            messagebox.showwarning(
                "Access Denied", 
                "Cashiers can only search products. This action requires admin privileges."
            )
            return True
        return False

    def show_add_item_dialog(self):
        """Show dialog to add new item"""
        if self.check_cashier_access():
            return
            
        dialog = tk.Toplevel(self)
        dialog.title("➕ Add New Item")
        dialog.geometry("500x600")
        dialog.configure(bg=self.theme["bg"])
        dialog.resizable(False, False)
        dialog.grab_set()
        
        # Center the dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - 250
        y = (dialog.winfo_screenheight() // 2) - 300
        dialog.geometry(f"500x600+{x}+{y}")
        
        # Title
        create_dark_label(
            dialog, 
            "➕ Add New Product", 
            self.theme, 
            font=("Poppins", 16, "bold")
        ).pack(pady=20)
        
        # Form frame
        form_frame = create_dark_frame(dialog, self.theme)
        form_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Product details
        fields = [
            ("Product Name:", "name_var"),
            ("Barcode:", "barcode_var"),
            ("Price:", "price_var"),
            ("Stock Quantity:", "stock_var"),
            ("Shelf Number:", "shelf_var"),
            ("Description:", "description_var"),
            ("Date Delivered:", "date_var")
        ]
        
        self.form_vars = {}
        
        for i, (label_text, var_name) in enumerate(fields):
            field_frame = create_dark_frame(form_frame, self.theme)
            field_frame.pack(fill="x", pady=5)
            
            create_dark_label(
                field_frame, 
                label_text, 
                self.theme, 
                font=("Poppins", 10, "bold")
            ).pack(anchor="w")
            
            if var_name == "date_var":
                # Date entry with current date
                self.form_vars[var_name] = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
                date_entry = create_styled_entry(
                    field_frame, 
                    self.theme, 
                    textvariable=self.form_vars[var_name],
                    width=30
                )
                date_entry.pack(fill="x", pady=2)
            else:
                # Regular text entry
                self.form_vars[var_name] = tk.StringVar()
                entry = create_styled_entry(
                    field_frame, 
                    self.theme, 
                    textvariable=self.form_vars[var_name],
                    width=30
                )
                entry.pack(fill="x", pady=2)
        
        # Buttons
        button_frame = create_dark_frame(dialog, self.theme)
        button_frame.pack(fill="x", padx=20, pady=20)
        
        # Save button - Green
        save_btn = tk.Button(
            button_frame, 
            text="💾 Save Product", 
            command=lambda: self.save_new_product(dialog),
            font=("Poppins", 11, "bold"),
            bg="#10b981",
            fg="white",
            activebackground="#059669",
            activeforeground="white",
            relief="flat",
            padx=20,
            pady=8,
            cursor="hand2"
        )
        save_btn.pack(side="left", padx=(0, 10))
        
        # Cancel button - Gray
        cancel_btn = tk.Button(
            button_frame, 
            text="❌ Cancel", 
            command=dialog.destroy,
            font=("Poppins", 11, "bold"),
            bg="#6b7280",
            fg="white",
            activebackground="#4b5563",
            activeforeground="white",
            relief="flat",
            padx=20,
            pady=8,
            cursor="hand2"
        )
        cancel_btn.pack(side="left")

    def save_new_product(self, dialog):
        """Save the new product to database"""
        try:
            # Get values from form
            name = self.form_vars["name_var"].get().strip()
            barcode = self.form_vars["barcode_var"].get().strip()
            price = float(self.form_vars["price_var"].get().strip())
            stock = int(self.form_vars["stock_var"].get().strip())
            shelf_no = self.form_vars["shelf_var"].get().strip()
            description = self.form_vars["description_var"].get().strip()
            date_delivered = self.form_vars["date_var"].get().strip()
            
            # Validation
            if not all([name, barcode, shelf_no]):
                messagebox.showerror("Error", "Please fill all required fields!")
                return
            
            if price <= 0 or stock < 0:
                messagebox.showerror("Error", "Price must be positive and stock must be non-negative!")
                return
            
            # Check for duplicate barcode
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM products WHERE barcode = ?", (barcode,))
            if cursor.fetchone():
                messagebox.showerror("Error", "Barcode already exists!")
                conn.close()
                return
            
            # Insert new product
            cursor.execute("""
                INSERT INTO products (name, barcode, price, stock, shelf_no, description, date_delivered)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (name, barcode, price, stock, shelf_no, description, date_delivered))
            
            conn.commit()
            conn.close()
            
            messagebox.showinfo("Success", f"Product '{name}' added successfully!")
            dialog.destroy()
            self.load_master_detail_products()
            self.status_label.config(text=f"✅ Added: {name}")
            
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numbers for price and stock!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add product: {str(e)}")

    def show_bulk_delete_dialog(self):
        """Show dialog for bulk delete with filters"""
        dialog = tk.Toplevel(self)
        dialog.title("🗑️ Bulk Delete Products")
        dialog.geometry("600x500")
        dialog.configure(bg=self.theme["bg"])
        dialog.resizable(False, False)
        dialog.grab_set()
        
        # Center the dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - 300
        y = (dialog.winfo_screenheight() // 2) - 250
        dialog.geometry(f"600x500+{x}+{y}")
        
        # Title
        create_dark_label(
            dialog, 
            "🗑️ Bulk Delete Products", 
            self.theme, 
            font=("Poppins", 16, "bold")
        ).pack(pady=20)
        
        # Filter options
        filter_frame = create_dark_label_frame(dialog, "🔍 Select Products to Delete", self.theme)
        filter_frame.pack(fill="x", padx=20, pady=10)
        
        # Filter options
        self.delete_filter_var = tk.StringVar(value="selected")
        filter_options = [
            ("Selected Products", "selected"),
            ("All Products", "all"),
            ("Out of Stock Products", "out_of_stock"),
            ("Low Stock Products (< 5)", "low_stock")
        ]
        
        for text, value in filter_options:
            tk.Radiobutton(
                filter_frame,
                text=text,
                variable=self.delete_filter_var,
                value=value,
                bg=self.theme["bg"],
                fg=self.theme["fg"],
                font=("Poppins", 10),
                selectcolor=self.theme["button_bg"]
            ).pack(anchor="w", padx=20, pady=5)
        

        
        # Preview section
        preview_frame = create_dark_label_frame(dialog, "👀 Preview (Products to be deleted)", self.theme)
        preview_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        self.preview_tree = create_styled_treeview(
            preview_frame,
            ("Barcode", "Stock", "Price"),
            self.theme,
            height=8
        )
        self.preview_tree.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Buttons
        button_frame = create_dark_frame(dialog, self.theme)
        button_frame.pack(fill="x", padx=20, pady=20)
        
        create_styled_button(
            button_frame, 
            "👀 Preview", 
            self.preview_delete_products, 
            self.theme,
            font=("Poppins", 11),
            padx=15,
            pady=8
        ).pack(side="left", padx=(0, 10))
        
        create_styled_button(
            button_frame, 
            "🗑️ Delete Selected", 
            lambda: self.confirm_bulk_delete(dialog), 
            self.theme,
            font=("Poppins", 11, "bold"),
            padx=15,
            pady=8
        ).pack(side="left", padx=(0, 10))
        
        create_styled_button(
            button_frame, 
            "❌ Cancel", 
            dialog.destroy, 
            self.theme,
            font=("Poppins", 11),
            padx=15,
            pady=8
        ).pack(side="left")

    def preview_delete_products(self):
        """Preview products that will be deleted"""
        # Clear preview tree
        for item in self.preview_tree.get_children():
            self.preview_tree.delete(item)
        
        filter_type = self.delete_filter_var.get()
        
        conn = get_connection()
        cursor = conn.cursor()
        
        if filter_type == "selected":
            # Get selected products from main tree
            selected_items = self.tree.selection()
            if not selected_items:
                messagebox.showwarning("Warning", "Please select products to delete!")
                conn.close()
                return
            
            for item in selected_items:
                values = self.tree.item(item)['values']
                if values:
                    self.preview_tree.insert("", "end", values=values[:4])  # Name, Barcode, Stock, Price
        
        elif filter_type == "all":
            cursor.execute("SELECT name, barcode, stock, price FROM products")
            products = cursor.fetchall()
            for product in products:
                self.preview_tree.insert("", "end", values=product)
        
        elif filter_type == "out_of_stock":
            cursor.execute("SELECT name, barcode, stock, price FROM products WHERE stock = 0")
            products = cursor.fetchall()
            for product in products:
                self.preview_tree.insert("", "end", values=product)
        
        elif filter_type == "low_stock":
            cursor.execute("SELECT name, barcode, stock, price FROM products WHERE stock < 5 AND stock > 0")
            products = cursor.fetchall()
            for product in products:
                self.preview_tree.insert("", "end", values=product)
        

        
        conn.close()
        
        count = len(self.preview_tree.get_children())
        messagebox.showinfo("Preview", f"Found {count} products to delete.")

    def confirm_bulk_delete(self, dialog):
        """Confirm and execute bulk delete"""
        count = len(self.preview_tree.get_children())
        if count == 0:
            messagebox.showwarning("Warning", "No products to delete!")
            return
        
        result = messagebox.askyesno(
            "Confirm Delete", 
            f"Are you sure you want to delete {count} products?\n\nThis action cannot be undone!"
        )
        
        if result:
            try:
                conn = get_connection()
                cursor = conn.cursor()
                
                deleted_count = 0
                for item in self.preview_tree.get_children():
                    values = self.preview_tree.item(item)['values']
                    barcode = values[1]  # Barcode is second column
                    
                    cursor.execute("DELETE FROM products WHERE barcode = ?", (barcode,))
                    deleted_count += cursor.rowcount
                
                conn.commit()
                conn.close()
                
                messagebox.showinfo("Success", f"Successfully deleted {deleted_count} products!")
                dialog.destroy()
                self.load_master_detail_products()
                self.status_label.config(text=f"🗑️ Deleted {deleted_count} products")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete products: {str(e)}")

    def apply_filter(self):
        """Apply filter to the product list"""
        filter_type = self.filter_var.get()
        self.load_master_detail_products(filter_type)
        
        # Update status
        if filter_type == "Low Stock":
            self.status_label.config(text="🔍 Showing: Low Stock Items (< 5)")
        elif filter_type == "Out of Stock":
            self.status_label.config(text="🔍 Showing: Out of Stock Items")
        elif filter_type == "In Stock":
            self.status_label.config(text="🔍 Showing: In Stock Items")
        else:
            self.status_label.config(text="🔍 Showing: All Items")

    def check_focus_and_add_product(self, event=None):
        # Require all fields to be filled before adding
        if self.user.get("role", "").lower() != "admin":
            return
        name = self.name_var.get().strip()
        price = self.price_var.get().strip()
        barcode = self.barcode_var.get().strip()
        stock = self.stock_var.get().strip()
        date_delivered = self.date_delivered_var.get().strip()
        shelf_no = self.shelf_no_var.get().strip()
        description = self.description_var.get().strip()
        if not all([name, price, barcode, stock, date_delivered, shelf_no, description]):
            messagebox.showwarning("Incomplete", "Please complete all fields before adding.")
            return
        try:
            float(price)
            int(stock)
        except ValueError:
            messagebox.showerror("Invalid", "Price must be a number, and Stock must be an integer.")
            return
        self.add_product()

    def focus_search(self):
        self.search_entry.focus_set()

    def show_toast(self, msg):
        self.toast_label.config(text=msg)
        self.toast_label.after(2000, lambda: self.toast_label.config(text=""))

    # Remove or disable old load_products function to prevent column mismatches
    # def load_products(self):
    #     pass

    def load_master_detail_products(self, filter_type="All"):
        dark_bg = self.theme["bg"]
        for i in self.tree.get_children():
            self.tree.delete(i)
        
        conn = get_connection()
        c = conn.cursor()
        
        # Build query based on filter
        base_query = """
            SELECT name, barcode, SUM(stock), price, shelf_no, description 
            FROM products 
        """
        
        search_term = self.search_var.get().strip()
        where_conditions = []
        params = []
        
        # Add search condition
        if search_term:
            where_conditions.append("(name LIKE ? OR barcode LIKE ? OR description LIKE ?)")
            search_pattern = f"%{search_term}%"
            params.extend([search_pattern, search_pattern, search_pattern])
        
        # Add filter conditions
        if filter_type == "Low Stock":
            where_conditions.append("stock < 5 AND stock > 0")
        elif filter_type == "Out of Stock":
            where_conditions.append("stock = 0")
        elif filter_type == "In Stock":
            where_conditions.append("stock > 0")
        
        # Combine conditions
        if where_conditions:
            base_query += " WHERE " + " AND ".join(where_conditions)
        
        base_query += " GROUP BY name, barcode, price, shelf_no, description ORDER BY name ASC"
        
        c.execute(base_query, params)
        products = c.fetchall()
        
        for i, (name, barcode, total_stock, price, shelf_no, description) in enumerate(products):
            # Color coding based on stock level
            if total_stock == 0:
                tag = "out_of_stock"
            elif total_stock < 5:
                tag = "low_stock"
            else:
                tag = "in_stock"
            
            # Add alternating row color tag
            row_tag = "evenrow" if i % 2 == 0 else "oddrow"
            tags = (tag, row_tag)
            
            item = self.tree.insert("", "end", text=name, values=(
                barcode, 
                total_stock, 
                f"₱{price:.2f}" if price else "₱0.00", 
                "",  # Date delivered placeholder
                shelf_no, 
                description or ""
            ), tags=tags)
            
            # Add child items for individual stock entries
            c.execute("""
                SELECT stock, date_delivered 
                FROM products 
                WHERE name = ? AND barcode = ? 
                ORDER BY date_delivered DESC
            """, (name, barcode))
            
            batches = c.fetchall()
            for stock, date_delivered in batches:
                self.tree.insert(item, "end", text=f"Batch: {date_delivered}", values=(
                    "", "", f"Qty: {stock}", date_delivered, "", ""
                ), tags=("batch",))
        
        conn.close()
        
        # Configure tags for color coding with theme compatibility
        if self.theme == DARK_THEME:
            # Dark theme colors
            self.tree.tag_configure("out_of_stock", background="#4c1d1d", foreground="#fca5a5")
            self.tree.tag_configure("low_stock", background="#451a03", foreground="#fdba74")
            self.tree.tag_configure("in_stock", background="#14532d", foreground="#86efac")
            self.tree.tag_configure("batch", background="#1e293b", foreground="#cbd5e1")
        else:
            # Light theme colors
            self.tree.tag_configure("out_of_stock", background="#ffebee", foreground="#c62828")
            self.tree.tag_configure("low_stock", background="#fff3e0", foreground="#ef6c00")
            self.tree.tag_configure("in_stock", background="#e8f5e8", foreground="#2e7d32")
            self.tree.tag_configure("batch", background="#f5f5f5", foreground="#424242")
        
        # Update status
        self.status_label.config(text=f"Loaded {len(products)} products")

    def refresh_table_styling(self):
        """Refresh the table styling to match current theme"""
        # Reapply theme to treeview
        apply_dark_theme_to_treeview(self.tree, self.theme)
        
        # Reload data to apply new styling
        self.load_master_detail_products()

    def add_product(self):
        if self.user.get("role", "").lower() != "admin":
            return
        name = self.name_var.get().strip()
        barcode = self.barcode_var.get().strip()
        description = self.description_var.get().strip()
        price = self.price_var.get().strip()
        stock = self.stock_var.get().strip()
        date_delivered = self.date_delivered_var.get().strip()
        shelf_no = self.shelf_no_var.get().strip()
        try:
            price = float(price)
            stock = int(stock)
        except:
            messagebox.showerror("Invalid", "Price and stock must be numbers.")
            return

        if not name:
            messagebox.showerror("Missing", "Product name is required.")
            return

        if not barcode:
            messagebox.showerror("Missing", "Barcode is required.")
            return

        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT id FROM products WHERE LOWER(name)=? OR barcode=?", (name.lower(), barcode))
        if c.fetchone():
            messagebox.showerror("Duplicate Product", f"Product '{name}' or barcode already exists.")
            conn.close()
            return

        c.execute("INSERT INTO products (name, barcode, description, price, stock, date_delivered, shelf_no) VALUES (?, ?, ?, ?, ?, ?, ?)",
                  (name, barcode, description, price, stock, date_delivered, shelf_no))
        conn.commit()
        conn.close()
        log_action(f"Added product {name}", self.user["username"])
        self.name_var.set("")
        self.barcode_var.set("")
        self.description_var.set("")
        self.price_var.set("")
        self.stock_var.set("")
        self.date_delivered_var.set("")
        self.shelf_no_var.set("")
        self.load_products()
        self.entries["name"].focus_set()
        self.show_toast(f"✅ Added: {name}")

    def edit_product_popup(self, event=None):
        if self.check_cashier_access():
            return
        if self.user.get("role", "").lower() != "admin":
            return
        selected = self.tree.selection()
        if not selected:
            return
        pid = selected[0]
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT name, barcode, description, price, stock, date_delivered, shelf_no FROM products WHERE id=?", (pid,))
        (current_name, current_barcode, current_description, current_price, current_stock, current_date_delivered, current_shelf_no) = c.fetchone()
        conn.close()

        popup = tk.Toplevel(self)
        popup.title(f"Update Product")
        popup.geometry("400x500")
        popup.resizable(False, False)
        popup.configure(bg=self.theme["bg"])

        name_var = tk.StringVar(value=current_name)
        tk.Label(popup, text="Edit Name:", bg=self.theme["bg"], fg=self.theme["fg"]).pack(pady=(10, 2))
        ttk.Entry(popup, textvariable=name_var).pack()

        barcode_var = tk.StringVar(value=current_barcode)
        tk.Label(popup, text=f"Barcode:", bg=self.theme["bg"], fg=self.theme["fg"]).pack(pady=(8, 2))
        ttk.Entry(popup, textvariable=barcode_var).pack()

        description_var = tk.StringVar(value=current_description)
        tk.Label(popup, text="Description:", bg=self.theme["bg"], fg=self.theme["fg"]).pack(pady=(8, 2))
        ttk.Entry(popup, textvariable=description_var).pack()

        price_var = tk.StringVar(value=str(current_price))
        tk.Label(popup, text="New Price:", bg=self.theme["bg"], fg=self.theme["fg"]).pack()
        ttk.Entry(popup, textvariable=price_var).pack()

        stock_var = tk.StringVar(value="")
        tk.Label(popup, text="Add Stock (e.g. +10):", bg=self.theme["bg"], fg=self.theme["fg"]).pack()
        ttk.Entry(popup, textvariable=stock_var).pack()

        date_delivered_var = tk.StringVar(value=current_date_delivered)
        tk.Label(popup, text="Date Delivered:", bg=self.theme["bg"], fg=self.theme["fg"]).pack(pady=(8, 2))
        ttk.Entry(popup, textvariable=date_delivered_var).pack()

        shelf_no_var = tk.StringVar(value=current_shelf_no)
        tk.Label(popup, text="Shelf No.:", bg=self.theme["bg"], fg=self.theme["fg"]).pack(pady=(8, 2))
        ttk.Entry(popup, textvariable=shelf_no_var).pack()

        def save_changes():
            try:
                new_name = name_var.get().strip()
                new_barcode = barcode_var.get().strip()
                new_description = description_var.get().strip()
                new_price = float(price_var.get())
                added_stock = int(stock_var.get()) if stock_var.get() else 0
                new_date_delivered = date_delivered_var.get().strip()
                new_shelf_no = shelf_no_var.get().strip()
                if not new_name:
                    raise ValueError("Name required")
            except:
                messagebox.showerror("Invalid", "Enter valid data for all fields.")
                return

            updated_stock = current_stock + added_stock

            conn = get_connection()
            c = conn.cursor()
            c.execute("UPDATE products SET name=?, barcode=?, description=?, price=?, stock=?, date_delivered=?, shelf_no=? WHERE id=?",
                      (new_name, new_barcode, new_description, new_price, updated_stock, new_date_delivered, new_shelf_no, pid))
            conn.commit()
            conn.close()
            log_action(f"Updated {new_name} to ₱{new_price:.2f}, stock now {updated_stock}", self.user["username"])
            self.load_products()
            popup.destroy()
            messagebox.showinfo("Success", f"✅ Product '{new_name}' updated.")

        # Save button - Green
        save_btn = tk.Button(
            popup, 
            text="💾 Save", 
            command=save_changes,
            font=("Poppins", 11, "bold"),
            bg="#10b981",
            fg="white",
            activebackground="#059669",
            activeforeground="white",
            relief="flat",
            padx=20,
            pady=8,
            cursor="hand2"
        )
        save_btn.pack(pady=10)

    def delete_product(self):
        if self.check_cashier_access():
            return
        if self.user.get("role", "").lower() != "admin":
            return
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a product to delete.")
            return
        pid = selected[0]
        item = self.tree.item(pid)
        product_name = item['text'] # Changed from item['values'][0] to item['text']
        confirm = messagebox.askyesno("Delete Product", f"Delete '{product_name}' from inventory?")
        if confirm:
            conn = get_connection()
            c = conn.cursor()
            try:
                c.execute("DELETE FROM products WHERE id = ?", (pid,))
                conn.commit()
                log_action(f"Deleted product {product_name}", self.user["username"])
                self.load_products()
                messagebox.showinfo("Deleted", f"'{product_name}' deleted.")
            except Exception as e:
                messagebox.showerror("Error", f"Could not delete product: {e}")
            finally:
                conn.close()

    def export_inventory(self):
        if self.check_cashier_access():
            return
        if self.user.get("role", "").lower() != "admin":
            return
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT name, barcode, description, price, stock, date_delivered, shelf_no FROM products ORDER BY name ASC")
        products = c.fetchall()
        conn.close()

        if not products:
            messagebox.showinfo("Export", "No products to export.")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
            title="Save Inventory Export"
        )

        if not file_path:
            return

        with open(file_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Product Name", "Barcode", "Description", "Price", "Stock", "Date Delivered", "Shelf No."])
            for row in products:
                writer.writerow(row)

        log_action("Exported inventory", self.user["username"])
        messagebox.showinfo("Exported", f"Exported to:\n{file_path}")

    def import_products(self):
        if self.check_cashier_access():
            return
        from tkinter import filedialog
        import csv
        file_path = filedialog.askopenfilename(title="Import Products CSV", filetypes=[("CSV Files", "*.csv")])
        if not file_path:
            return
        with open(file_path, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            expected_cols = ["Name", "Barcode", "Price", "Stock", "Date Delivered", "Shelf No.", "Description"]
            # Fix: allow for extra whitespace or case differences in CSV headers
            actual_cols = [col.strip() for col in reader.fieldnames]
            if actual_cols != expected_cols:
                messagebox.showerror("Import Error", f"CSV columns must be: {', '.join(expected_cols)}\nFound: {', '.join(actual_cols)}")
                return
            conn = get_connection()
            c = conn.cursor()
            imported = 0
            for row in reader:
                try:
                    name = row["Name"].strip()
                    barcode = row["Barcode"].strip()
                    price = float(row["Price"].replace('₱','').strip())
                    stock = int(row["Stock"].strip())
                    date_delivered = row["Date Delivered"].strip()
                    shelf_no = row["Shelf No."].strip()
                    description = row["Description"].strip()
                    c.execute("INSERT INTO products (name, barcode, price, stock, date_delivered, shelf_no, description) VALUES (?, ?, ?, ?, ?, ?, ?)",
                              (name, barcode, price, stock, date_delivered, shelf_no, description))
                    imported += 1
                except Exception as e:
                    continue
            conn.commit()
            conn.close()
            messagebox.showinfo("Import Complete", f"Imported {imported} products from {file_path}")
            self.load_master_detail_products()

    def on_tree_select(self, event=None):
        if hasattr(self, 'delete_btn'):
            selected = self.tree.selection()
            if selected:
                self.delete_btn.config(state="normal")
            else:
                self.delete_btn.config(state="disabled")

    def select_all_products(self, event=None):
        """Select all main product items (Ctrl+A)"""
        # Clear current selection
        self.tree.selection_remove(self.tree.selection())
        
        # Select all main product items (not batch items)
        all_items = self.tree.get_children()
        main_products = []
        
        for item in all_items:
            parent = self.tree.parent(item)
            if parent == "":  # Only main product items, not batch items
                main_products.append(item)
        
        # Select all main products
        for item in main_products:
            self.tree.selection_add(item)
        
        count = len(main_products)
        self.status_label.config(text=f"✅ Selected {count} products (Ctrl+A)")
        
        return "break"  # Prevent default behavior
    
    def delete_selected_products(self, event=None):
        """Delete selected products from the tree"""
        if self.check_cashier_access():
            return "break"
            
        selected_items = self.tree.selection()
        if not selected_items:
            messagebox.showwarning("Warning", "Please select products to delete!\n\nUse Ctrl+A to select all products.")
            return
        
        # Filter out batch items (child items)
        products_to_delete = []
        for item in selected_items:
            parent = self.tree.parent(item)
            if parent == "":  # Only main product items, not batch items
                products_to_delete.append(item)
        
        if not products_to_delete:
            messagebox.showwarning("Warning", "Please select main product items to delete!\n\nBatch items cannot be deleted individually.")
            return
        
        # Show confirmation dialog with product details
        count = len(products_to_delete)
        product_names = []
        
        for item in products_to_delete:
            values = self.tree.item(item)['values']
            if values and len(values) > 1:
                product_name = self.tree.item(item)['text']  # Product name is in the tree column
                product_names.append(product_name)
        
        # Create confirmation message
        if count <= 5:
            product_list = "\n".join([f"• {name}" for name in product_names])
            message = f"Are you sure you want to delete {count} product(s)?\n\n{product_list}\n\nThis action cannot be undone!"
        else:
            message = f"Are you sure you want to delete {count} products?\n\nFirst 5 products:\n" + "\n".join([f"• {name}" for name in product_names[:5]]) + f"\n... and {count-5} more\n\nThis action cannot be undone!"
        
        result = messagebox.askyesno("Confirm Delete", message)
        
        if result:
            try:
                conn = get_connection()
                cursor = conn.cursor()
                
                deleted_count = 0
                for item in products_to_delete:
                    values = self.tree.item(item)['values']
                    if values and len(values) > 0:
                        barcode = values[0]  # Barcode is first column
                        
                        # Delete all products with this barcode
                        cursor.execute("DELETE FROM products WHERE barcode = ?", (barcode,))
                        deleted_count += cursor.rowcount
                
                conn.commit()
                conn.close()
                
                messagebox.showinfo("Success", f"Successfully deleted {deleted_count} product(s)!")
                self.load_master_detail_products()
                self.status_label.config(text=f"🗑️ Deleted {deleted_count} products")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete products: {str(e)}")
        
        return "break"  # Prevent default behavior

    def on_treeview_open(self, event=None):
        # No need for special highlight, glow is in the batch row
        pass

    def on_treeview_close(self, event=None):
        pass

    def show_restock_dialog(self):
        """Show dialog to restock selected products"""
        if self.check_cashier_access():
            return
            
        # Check if any product is selected
        selected_items = self.tree.selection()
        if not selected_items:
            messagebox.showwarning("Warning", "Please select a product to restock!")
            return
        
        # Get the selected product details
        item = selected_items[0]
        values = self.tree.item(item)['values']
        if not values:
            messagebox.showwarning("Warning", "Please select a valid product!")
            return
        
        product_name = self.tree.item(item)['text']
        barcode = values[0]
        current_stock = int(values[1]) if values[1] else 0
        
        dialog = tk.Toplevel(self)
        dialog.title("📦 Restock Product")
        dialog.geometry("600x650")
        dialog.configure(bg=self.theme["bg"])
        dialog.resizable(False, False)
        dialog.grab_set()
        
        # Center the dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - 300
        y = (dialog.winfo_screenheight() // 2) - 325
        dialog.geometry(f"600x650+{x}+{y}")
        
        # Title
        create_dark_label(
            dialog, 
            "📦 Restock Product", 
            self.theme, 
            font=("Poppins", 16, "bold")
        ).pack(pady=15)
        
        # Product info frame
        info_frame = create_dark_label_frame(dialog, "📋 Product Information", self.theme)
        info_frame.pack(fill="x", padx=20, pady=5)
        
        # Product details
        details_frame = create_dark_frame(info_frame, self.theme)
        details_frame.pack(fill="x", padx=15, pady=10)
        
        create_dark_label(
            details_frame, 
            f"Product: {product_name}", 
            self.theme, 
            font=("Poppins", 12, "bold")
        ).pack(anchor="w", pady=3)
        
        create_dark_label(
            details_frame, 
            f"Barcode: {barcode}", 
            self.theme, 
            font=("Poppins", 10)
        ).pack(anchor="w", pady=3)
        
        create_dark_label(
            details_frame, 
            f"Current Stock: {current_stock}", 
            self.theme, 
            font=("Poppins", 10)
        ).pack(anchor="w", pady=3)
        
        # Restock form frame
        form_frame = create_dark_label_frame(dialog, "➕ Restock Details", self.theme)
        form_frame.pack(fill="x", padx=20, pady=5)
        
        # Quantity to add
        qty_frame = create_dark_frame(form_frame, self.theme)
        qty_frame.pack(fill="x", padx=15, pady=8)
        
        create_dark_label(
            qty_frame, 
            "Quantity to Add:", 
            self.theme, 
            font=("Poppins", 10, "bold")
        ).pack(anchor="w", pady=3)
        
        self.restock_qty_var = tk.StringVar(value="1")
        qty_entry = create_styled_entry(
            qty_frame, 
            self.theme, 
            textvariable=self.restock_qty_var,
            width=25
        )
        qty_entry.pack(anchor="w", pady=3)
        
        # Date delivered
        date_frame = create_dark_frame(form_frame, self.theme)
        date_frame.pack(fill="x", padx=15, pady=8)
        
        create_dark_label(
            date_frame, 
            "Date Delivered:", 
            self.theme, 
            font=("Poppins", 10, "bold")
        ).pack(anchor="w", pady=3)
        
        self.restock_date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        date_entry = create_styled_entry(
            date_frame, 
            self.theme, 
            textvariable=self.restock_date_var,
            width=25
        )
        date_entry.pack(anchor="w", pady=3)
        
        # Notes
        notes_frame = create_dark_frame(form_frame, self.theme)
        notes_frame.pack(fill="x", padx=15, pady=8)
        
        create_dark_label(
            notes_frame, 
            "Notes (Optional):", 
            self.theme, 
            font=("Poppins", 10, "bold")
        ).pack(anchor="w", pady=3)
        
        self.restock_notes_var = tk.StringVar()
        notes_entry = create_styled_entry(
            notes_frame, 
            self.theme, 
            textvariable=self.restock_notes_var,
            width=50
        )
        notes_entry.pack(anchor="w", pady=3)
        
        # Buttons
        button_frame = create_dark_frame(dialog, self.theme)
        button_frame.pack(fill="x", padx=20, pady=15)
        
        # Restock button - Blue
        restock_btn = tk.Button(
            button_frame, 
            text="📦 Restock", 
            command=lambda: self.execute_restock(dialog, product_name, barcode),
            font=("Poppins", 12, "bold"),
            bg="#3b82f6",
            fg="white",
            activebackground="#2563eb",
            activeforeground="white",
            relief="flat",
            padx=25,
            pady=10,
            cursor="hand2"
        )
        restock_btn.pack(side="left", padx=(0, 15))
        
        # Cancel button - Gray
        cancel_btn = tk.Button(
            button_frame, 
            text="❌ Cancel", 
            command=dialog.destroy,
            font=("Poppins", 12, "bold"),
            bg="#6b7280",
            fg="white",
            activebackground="#4b5563",
            activeforeground="white",
            relief="flat",
            padx=25,
            pady=10,
            cursor="hand2"
        )
        cancel_btn.pack(side="left")

    def execute_restock(self, dialog, product_name, barcode):
        """Execute the restock operation"""
        try:
            # Get restock details
            qty_to_add = int(self.restock_qty_var.get().strip())
            date_delivered = self.restock_date_var.get().strip()
            notes = self.restock_notes_var.get().strip()
            
            # Validation
            if qty_to_add <= 0:
                messagebox.showerror("Error", "Quantity must be greater than 0!")
                return
            
            if not date_delivered:
                messagebox.showerror("Error", "Please enter delivery date!")
                return
            
            # Get current product details
            conn = get_connection()
            cursor = conn.cursor()
            
            # Get current price and other details
            cursor.execute("SELECT price, shelf_no, description FROM products WHERE name = ? AND barcode = ? LIMIT 1", (product_name, barcode))
            result = cursor.fetchone()
            
            if not result:
                messagebox.showerror("Error", "Product not found!")
                conn.close()
                return
            
            price, shelf_no, description = result
            
            # Add new stock entry
            cursor.execute("""
                INSERT INTO products (name, barcode, price, stock, shelf_no, description, date_delivered)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (product_name, barcode, price, qty_to_add, shelf_no, description, date_delivered))
            
            conn.commit()
            conn.close()
            
            messagebox.showinfo("Success", f"Successfully restocked {qty_to_add} units of '{product_name}'!")
            dialog.destroy()
            self.load_master_detail_products()
            self.status_label.config(text=f"📦 Restocked: {product_name} (+{qty_to_add})")
            
            # Log the restock action
            log_action(self.user['username'], "Restock", f"Restocked {qty_to_add} units of {product_name}")
            
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid quantity!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to restock: {str(e)}")
