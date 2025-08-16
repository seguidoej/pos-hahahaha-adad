import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
from db import get_connection, log_action
from datetime import datetime
from printer import print_text_receipt
from drawer import open_drawer
from theme_utils import (
    create_dark_frame,
    create_dark_label,
    create_dark_label_frame,
    create_styled_treeview,
    create_styled_button,
    create_styled_entry,
    apply_dark_theme_to_treeview
)

class SalesTab(tk.Frame):
    def __init__(self, parent, user, theme):
        super().__init__(parent, bg=theme["bg"])
        self.user = user
        self.theme = theme
        self.fullscreen = False
        self.discount_type = tk.StringVar(value="None")
        self.discount_rates = {
            "None": 0.0,
            "Senior": 0.2,
            "PWD": 0.2,
        }
        self.create_widgets()
        
        # Add fullscreen hint for cashiers
        if self.user.get("role", "").lower() == "cashier":
            self.add_fullscreen_hint()

    def add_fullscreen_hint(self):
        """Add fullscreen hint for cashiers"""
        # Create a subtle hint in the top-right corner
        hint_frame = create_dark_frame(self, self.theme)
        hint_frame.place(relx=0.98, rely=0.02, anchor="ne")
        
        hint_label = create_dark_label(
            hint_frame,
            "🖥️ F11: Fullscreen",
            self.theme,
            font=("Poppins", 9, "italic"),
            fg="#6b7280"
        )
        hint_label.pack(padx=5, pady=2)
        
        # Auto-hide the hint after 5 seconds
        self.after(5000, lambda: hint_frame.destroy())

    def create_widgets(self):
        # Main container with professional POS layout
        main_container = create_dark_frame(self, self.theme)
        main_container.pack(fill="both", expand=True, padx=5, pady=5)

        # Top header with transaction info
        header_frame = create_dark_frame(main_container, self.theme)
        header_frame.pack(fill="x", pady=(0, 5))
        
        # Transaction header
        transaction_header = create_dark_label(
            header_frame,
            "💳 POS TRANSACTION SYSTEM",
            self.theme,
            font=("Poppins", 16, "bold")
        )
        transaction_header.pack(side="left")
        
        # Cashier info with fullscreen hint
        if self.user.get("role", "").lower() == "cashier":
            cashier_info = create_dark_label(
                header_frame,
                f"Cashier: {self.user.get('username', 'Unknown')} | F11: Fullscreen",
                self.theme,
                font=("Poppins", 11)
            )
        else:
            cashier_info = create_dark_label(
                header_frame,
                f"Cashier: {self.user.get('username', 'Unknown')}",
                self.theme,
                font=("Poppins", 11)
            )
        cashier_info.pack(side="right")

        # Main content area - split into left and right panels
        content_frame = create_dark_frame(main_container, self.theme)
        content_frame.pack(fill="both", expand=True)
        
        # Left Panel - Order Management (65% width)
        left_panel = create_dark_frame(content_frame, self.theme)
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 5))
        
        # Right Panel - Payment and Controls (35% width)
        right_panel = create_dark_frame(content_frame, self.theme)
        right_panel.pack(side="right", fill="both", padx=(5, 0))

        # === LEFT PANEL - ORDER MANAGEMENT ===
        
        # Barcode input section - Made the main focus
        barcode_header_frame = create_dark_frame(left_panel, self.theme)
        barcode_header_frame.pack(fill="x", pady=(0, 8))
        
        # Main barcode input label
        barcode_title = create_dark_label(
            barcode_header_frame,
            "🔍 MANUAL BARCODE INPUT",
            self.theme,
            font=("Poppins", 16, "bold"),
            fg="#3b82f6"
        )
        barcode_title.pack(side="left")
        
        # Item count badge
        self.item_count_label = create_dark_label(
            barcode_header_frame,
            "Items: 0",
            self.theme,
            font=("Poppins", 12, "bold"),
            fg="#f59e0b"
        )
        self.item_count_label.pack(side="right")

        # Large barcode input field
        barcode_input_frame = create_dark_label_frame(left_panel, "📱 TYPE OR SCAN BARCODE", self.theme)
        barcode_input_frame.pack(fill="x", pady=(0, 8))
        
        # Barcode input field - Made very prominent
        input_container = create_dark_frame(barcode_input_frame, self.theme)
        input_container.pack(fill="x", padx=15, pady=15)
        
        self.barcode_var = tk.StringVar()
        self.barcode_entry = create_styled_entry(
            input_container, 
            self.theme, 
            textvariable=self.barcode_var, 
            font=("Poppins", 18, "bold"),
            width=30
        )
        self.barcode_entry.pack(fill="x", pady=5)
        self.barcode_entry.configure(
            bg="#1e293b",
            fg="white",
            insertbackground="white",
            relief="solid",
            borderwidth=3
        )
        
        # Bind both Enter key and manual typing
        self.barcode_entry.bind("<Return>", self.handle_barcode)
        self.barcode_entry.bind("<KP_Enter>", self.handle_barcode)  # Numpad Enter
        self.barcode_entry.bind("<KeyRelease>", self.on_barcode_typing)
        
        # Control buttons for barcode input
        barcode_buttons_frame = create_dark_frame(barcode_input_frame, self.theme)
        barcode_buttons_frame.pack(fill="x", padx=15, pady=(0, 15))
        
        # Top row buttons
        top_barcode_buttons = create_dark_frame(barcode_buttons_frame, self.theme)
        top_barcode_buttons.pack(fill="x", pady=(0, 8))
        
        self.create_colorful_button(
            top_barcode_buttons,
            "🔍 SEARCH PRODUCT",
            self.handle_barcode,
            "#3b82f6", "#60a5fa", "#93c5fd"
        ).pack(side="left", padx=(0, 8), fill="x", expand=True)
        
        self.create_colorful_button(
            top_barcode_buttons,
            "📋 FIND BY NAME",
            self.show_product_search,
            "#059669", "#10b981", "#6ee7b7"
        ).pack(side="left", padx=(0, 8), fill="x", expand=True)
        
        # Bottom row buttons
        bottom_barcode_buttons = create_dark_frame(barcode_buttons_frame, self.theme)
        bottom_barcode_buttons.pack(fill="x")
        
        self.create_colorful_button(
            bottom_barcode_buttons,
            "🗑️ CLEAR FIELD",
            self.clear_barcode,
            "#6b7280", "#9ca3af", "#d1d5db"
        ).pack(side="left", padx=(0, 8), fill="x", expand=True)
        
        self.create_colorful_button(
            bottom_barcode_buttons,
            "⌨️ FOCUS (F3)",
            self.focus_barcode,
            "#8b5cf6", "#a78bfa", "#c4b5fd"
        ).pack(side="right", fill="x", expand=True)

        # Order tree with enhanced styling
        order_frame = create_dark_label_frame(left_panel, "🛒 CURRENT ORDER", self.theme)
        order_frame.pack(fill="both", expand=True, pady=(0, 8))

        self.order_tree = create_styled_treeview(
            order_frame, 
            ("ID", "Name", "Qty", "Price", "Total"), 
            self.theme, 
            height=12
        )
        self.order_tree.pack(fill="both", expand=True, pady=5, padx=5)
        self.order_tree.bind("<Delete>", self.remove_selected_item)
        self.order_tree.bind('<Double-1>', self.add_quantity_popup)
        self.order_tree.bind('<<TreeviewSelect>>', lambda e: self.update_overall_total())

        # Item control buttons with colorful styling
        item_ctrl_frame = create_dark_frame(left_panel, self.theme)
        item_ctrl_frame.pack(fill="x", pady=(0, 8))

        # Colorful control buttons
        self.create_colorful_button(
            item_ctrl_frame, 
            "➖ DECREASE", 
            self.decrease_quantity, 
            "#dc2626", "#ef4444", "#fca5a5"
        ).pack(side="left", padx=2, fill="x", expand=True)
        
        self.create_colorful_button(
            item_ctrl_frame, 
            "➕ INCREASE", 
            self.increase_quantity, 
            "#059669", "#10b981", "#6ee7b7"
        ).pack(side="left", padx=2, fill="x", expand=True)
        
        self.create_colorful_button(
            item_ctrl_frame, 
            "🗑️ REMOVE", 
            self.remove_selected_item, 
            "#dc2626", "#ef4444", "#fca5a5"
        ).pack(side="left", padx=2, fill="x", expand=True)



        # === RIGHT PANEL - PAYMENT AND CONTROLS ===
        
        # Payment section
        payment_frame = create_dark_label_frame(right_panel, "💳 PAYMENT", self.theme)
        payment_frame.pack(fill="x", pady=(0, 8))

        # Payment type
        payment_type_frame = create_dark_frame(payment_frame, self.theme)
        payment_type_frame.pack(fill="x", padx=10, pady=5)
        
        create_dark_label(
            payment_type_frame, 
            "Payment Method:", 
            self.theme, 
            font=("Poppins", 11, "bold")
        ).pack(anchor="w")
        
        payment_type_label = create_dark_label(
            payment_type_frame, 
            "💵 CASH", 
            self.theme, 
            font=("Poppins", 14, "bold"),
            fg="#10b981"
        )
        payment_type_label.pack(anchor="w", pady=(5, 0))

        # Order summary with colorful styling
        summary_frame = create_dark_label_frame(right_panel, "💰 ORDER SUMMARY", self.theme)
        summary_frame.pack(fill="x", pady=(0, 8))

        # Summary fields with better styling
        self.subtotal_var = tk.StringVar(value="₱0.00")
        self.total_var = tk.StringVar(value="₱0.00")
        self.cash_var = tk.StringVar(value="")
        self.change_var = tk.StringVar(value="₱0.00")

        # Create summary rows with colorful styling
        self.create_summary_row(summary_frame, "Subtotal:", self.subtotal_var, "#f59e0b")
        self.create_summary_row(summary_frame, "Total:", self.total_var, "#10b981", is_bold=True)
        
        # Cash input with special styling
        cash_frame = create_dark_frame(summary_frame, self.theme)
        cash_frame.pack(fill="x", padx=10, pady=5)

        create_dark_label(
            cash_frame, 
            "Cash Received:", 
            self.theme, 
            font=("Poppins", 12, "bold"),
            fg="#3b82f6"
        ).pack(anchor="w")
        
        self.cash_entry = create_styled_entry(
            cash_frame, 
            self.theme, 
            textvariable=self.cash_var,
            font=("Poppins", 16, "bold"),
            width=15
        )
        self.cash_entry.pack(fill="x", pady=5)
        self.cash_entry.configure(
            bg="#1e293b",
            fg="white",
            insertbackground="white",
            relief="solid",
            borderwidth=2
        )
        
        self.create_summary_row(summary_frame, "Change:", self.change_var, "#8b5cf6")

        self.cash_entry.bind("<KeyRelease>", self.update_change)
        self.cash_entry.bind("<Return>", self.sell_all)

        # Main action buttons with professional POS styling
        action_frame = create_dark_label_frame(right_panel, "🎯 MAIN ACTIONS", self.theme)
        action_frame.pack(fill="x", pady=(0, 8))

        # Large, colorful action buttons
        self.create_large_button(
            action_frame,
            "💳 COMPLETE SALE",
            self.sell_all, 
            "#059669", "#10b981", "#6ee7b7",
            font=("Poppins", 13, "bold")
        ).pack(fill="x", padx=10, pady=5)
        
        self.create_large_button(
            action_frame,
            "❌ VOID ORDER",
            self.clear_order, 
            "#dc2626", "#ef4444", "#fca5a5",
            font=("Poppins", 13, "bold")
        ).pack(fill="x", padx=10, pady=5)

        # Function keys section
        function_frame = create_dark_label_frame(right_panel, "⌨️ FUNCTION KEYS", self.theme)
        function_frame.pack(fill="x", pady=(0, 8))

        # Function key buttons
        func_buttons_frame = create_dark_frame(function_frame, self.theme)
        func_buttons_frame.pack(fill="x", padx=10, pady=8)
        
        self.create_function_button(
            func_buttons_frame,
            "F1\nSELL",
            self.sell_all,
            "#059669"
        ).grid(row=0, column=0, padx=3, pady=5, sticky="ew")
        
        self.create_function_button(
            func_buttons_frame,
            "F2\nVOID",
            self.clear_order,
            "#dc2626"
        ).grid(row=0, column=1, padx=3, pady=5, sticky="ew")
        
        self.create_function_button(
            func_buttons_frame,
            "F3\nBARCODE",
            self.focus_barcode,
            "#8b5cf6"
        ).grid(row=0, column=2, padx=3, pady=5, sticky="ew")
        
        self.create_function_button(
            func_buttons_frame,
            "ESC\nCASH",
            self.focus_cash,
            "#3b82f6"
        ).grid(row=0, column=3, padx=3, pady=5, sticky="ew")

        # Status bar with shortcuts info
        status_frame = create_dark_frame(right_panel, self.theme)
        status_frame.pack(fill="x", pady=(8, 0))
        
        self.status_label = create_dark_label(
            status_frame, 
            "🟢 Ready for transaction", 
            self.theme, 
            font=("Poppins", 11, "bold"),
            fg="#10b981"
        )
        self.status_label.pack(side="left")
        
        # Shortcuts info
        shortcuts_label = create_dark_label(
            status_frame,
            "F1:Sell | F2:Void | F3:Barcode | ESC:Cash | Ctrl+F:Search",
            self.theme,
            font=("Poppins", 8, "italic"),
            fg="#6b7280"
        )
        shortcuts_label.pack(side="right")

        # Bind global shortcuts
        self.bind_all("<F1>", lambda e: self.sell_all())
        self.bind_all("<F2>", lambda e: self.clear_order())
        self.bind_all("<Escape>", lambda e: self.focus_cash())
        self.bind_all("<F3>", lambda e: self.focus_barcode())
        self.bind_all("<Control-b>", lambda e: self.focus_barcode())
        self.bind_all("<Control-s>", lambda e: self.sell_all())
        self.bind_all("<Control-c>", lambda e: self.clear_order())
        self.bind_all("<Control-f>", lambda e: self.show_product_search())
        
        # Initialize the display
        self.update_overall_total()

    def create_colorful_button(self, parent, text, command, bg_color, hover_color, active_color):
        """Create a colorful button with hover effects"""
        button = tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg_color,
            fg="white",
            font=("Poppins", 9, "bold"),
            relief="flat",
            borderwidth=0,
            cursor="hand2",
            padx=8,
            pady=6
        )
        
        # Bind hover effects
        button.bind("<Enter>", lambda e: button.configure(bg=hover_color))
        button.bind("<Leave>", lambda e: button.configure(bg=bg_color))
        button.bind("<Button-1>", lambda e: button.configure(bg=active_color))
        button.bind("<ButtonRelease-1>", lambda e: button.configure(bg=hover_color))
        
        return button

    def create_large_button(self, parent, text, command, bg_color, hover_color, active_color, font=None):
        """Create a large, prominent button"""
        if font is None:
            font = ("Poppins", 11, "bold")
            
        button = tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg_color,
            fg="white",
            font=font,
            relief="flat",
            borderwidth=0,
            cursor="hand2",
            padx=15,
            pady=10
        )
        
        # Bind hover effects
        button.bind("<Enter>", lambda e: button.configure(bg=hover_color))
        button.bind("<Leave>", lambda e: button.configure(bg=bg_color))
        button.bind("<Button-1>", lambda e: button.configure(bg=active_color))
        button.bind("<ButtonRelease-1>", lambda e: button.configure(bg=hover_color))
        
        return button

    def create_function_button(self, parent, text, command, bg_color):
        """Create a function key button"""
        button = tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg_color,
            fg="white",
            font=("Poppins", 9, "bold"),
            relief="flat",
            borderwidth=0,
            cursor="hand2",
            padx=10,
            pady=8
        )
        
        # Bind hover effects
        button.bind("<Enter>", lambda e: button.configure(bg=self.lighten_color(bg_color)))
        button.bind("<Leave>", lambda e: button.configure(bg=bg_color))
        
        return button

    def create_summary_row(self, parent, label, var, color, is_bold=False):
        """Create a summary row with colored styling"""
        frame = create_dark_frame(parent, self.theme)
        frame.pack(fill="x", padx=10, pady=3)
        
        font = ("Poppins", 12, "bold") if is_bold else ("Poppins", 11)

        lbl = create_dark_label(
            frame, 
            label, 
            self.theme, 
            font=font,
            fg=color
        )
        lbl.pack(side="left")

        # Create label with textvariable for dynamic updates
        val = tk.Label(
            frame, 
            textvariable=var, 
            bg=self.theme["bg"],
            fg=color,
            font=font
        )
        val.pack(side="right")
        
        return val

    def lighten_color(self, color):
        """Lighten a hex color for hover effects"""
        # Simple color lightening - you can enhance this
        if color.startswith("#"):
            color = color[1:]
        r, g, b = int(color[:2], 16), int(color[2:4], 16), int(color[4:], 16)
        r = min(255, r + 30)
        g = min(255, g + 30)
        b = min(255, b + 30)
        return f"#{r:02x}{g:02x}{b:02x}"

    def update_overall_total(self):
        try:
            total = 0.0
            item_count = 0
            for item in self.order_tree.get_children():
                values = self.order_tree.item(item)["values"]
                if len(values) >= 4:
                    try:
                        total += float(values[4])  # Total column
                        item_count += 1
                    except (ValueError, IndexError):
                        pass
                    
            self.subtotal_var.set(f"₱{total:.2f}")
            self.total_var.set(f"₱{total:.2f}")
            self.item_count_label.config(text=f"Items: {item_count}")
            self.update_change()
                    
            # Update status
            if item_count > 0:
                self.status_label.config(text=f"🟡 Order ready - {item_count} items (Total: ₱{total:.2f})", fg="#f59e0b")
            else:
                self.status_label.config(text="🟢 Ready for transaction", fg="#10b981")
        except Exception as e:
            print(f"Update total error: {e}")
            self.status_label.config(text="🔴 Error updating total", fg="#dc2626")

    def update_change(self, event=None):
        try:
            total_str = self.total_var.get().replace("₱", "")
            cash_str = self.cash_var.get() or "0"
            total = float(total_str)
            cash = float(cash_str)
            change = cash - total
            
            if change >= 0:
                self.change_var.set(f"₱{change:.2f}")
                self.status_label.config(text="🟢 Ready to complete sale", fg="#10b981")
            else:
                self.change_var.set(f"₱{change:.2f}")
                self.status_label.config(text="🔴 Insufficient cash", fg="#dc2626")
        except ValueError:
            self.change_var.set("₱0.00")

    def remove_selected_item(self, event=None):
        selected = self.order_tree.selection()
        if selected:
            self.order_tree.delete(selected[0])
            self.update_overall_total()
            self.status_label.config(text="🟡 Item removed", fg="#f59e0b")

    def decrease_quantity(self, event=None):
        selected = self.order_tree.selection()
        if not selected:
            self.status_label.config(text="🔴 No item selected", fg="#dc2626")
            return
        item = selected[0]
        values = self.order_tree.item(item)["values"]
        if len(values) >= 3:
            try:
                qty = int(values[2])
                if qty > 1:
                    price = float(values[3])
                    new_qty = qty - 1
                    new_total = price * new_qty
                    self.order_tree.item(item, values=(values[0], values[1], new_qty, f"{price:.2f}", f"{new_total:.2f}"))
                    self.update_overall_total()
                    self.status_label.config(text="🟡 Quantity decreased", fg="#f59e0b")
                else:
                    self.order_tree.delete(item)
                    self.update_overall_total()
                    self.status_label.config(text="🟡 Item removed", fg="#f59e0b")
            except (ValueError, IndexError):
                pass

    def increase_quantity(self, event=None):
        selected = self.order_tree.selection()
        if not selected:
            self.status_label.config(text="🔴 No item selected", fg="#dc2626")
            return
        item = selected[0]
        values = self.order_tree.item(item)["values"]
        if len(values) >= 3:
            try:
                qty = int(values[2])
                price = float(values[3])
                new_qty = qty + 1
                new_total = price * new_qty
                self.order_tree.item(item, values=(values[0], values[1], new_qty, f"{price:.2f}", f"{new_total:.2f}"))
                self.update_overall_total()
                self.status_label.config(text="🟡 Quantity increased", fg="#f59e0b")
            except (ValueError, IndexError):
                pass

    def global_barcode_handler(self, event=None):
        # Only handle if this tab is visible (prevents ghost scans)
        if self.winfo_viewable():
            self.handle_barcode()

    def handle_barcode(self, event=None):
        barcode = self.barcode_var.get().strip()
        if not barcode:
            self.status_label.config(text="🔴 Please enter a barcode", fg="#dc2626")
            return

        # Show searching status
        self.status_label.config(text="🔍 Searching...", fg="#f59e0b")

        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT name, barcode, price, stock FROM products WHERE barcode = ? AND price IS NOT NULL", (barcode,))
            product = cursor.fetchone()
            conn.close()

            if product and product[2] is not None:  # Check if price exists
                name, barcode, price, stock = product
                
                # Check if product already in order
                for item in self.order_tree.get_children():
                    values = self.order_tree.item(item)["values"]
                    if values[0] == barcode:  # Barcode column
                        # Increase quantity
                        qty = int(values[2]) + 1
                        price_val = float(values[3])
                        total = price_val * qty
                        self.order_tree.item(item, values=(values[0], values[1], qty, f"{price_val:.2f}", f"{total:.2f}"))
                        self.update_overall_total()
                        self.barcode_var.set("")
                        self.status_label.config(text="🟢 Quantity updated", fg="#10b981")
                        return

                # Add new product
                price_val = float(price)
                total = price_val * 1
                self.order_tree.insert("", "end", values=(
                    barcode,  # barcode
                    name,     # name
                    1,        # qty
                    f"{price_val:.2f}",  # price formatted
                    f"{total:.2f}"       # total formatted
                ))
                self.update_overall_total()
                self.barcode_var.set("")
                self.status_label.config(text="🟢 Product added", fg="#10b981")
            else:
                self.status_label.config(text="🔴 Product not found", fg="#dc2626")
                # Keep the barcode in the field for manual correction
                self.barcode_entry.focus_set()
                
        except Exception as e:
            self.status_label.config(text="🔴 Search error", fg="#dc2626")
            print(f"Barcode search error: {e}")

    def add_quantity_popup(self, event=None):
        selected = self.order_tree.selection()
        if not selected:
            return

        qty = simpledialog.askinteger("Change Quantity", "Enter new quantity:", minvalue=1)
        if qty is not None:
            item = selected[0]
            values = self.order_tree.item(item)["values"]
            if len(values) >= 3:
                price = float(values[3])
                total = price * qty
                self.order_tree.item(item, values=(values[0], values[1], qty, f"{price:.2f}", f"{total:.2f}"))
                self.update_overall_total()
                self.status_label.config(text="🟡 Quantity updated", fg="#f59e0b")

    def sell_all(self, event=None):
        print(f"F1 pressed - sell_all called")  # Debug print
        if not self.order_tree.get_children():
            messagebox.showwarning("Empty Order", "Please add items to the order first.")
            self.status_label.config(text="🔴 No items in order", fg="#dc2626")
            return

        try:
            cash_str = self.cash_var.get() or "0"
            total_str = self.total_var.get().replace("₱", "").replace(",", "")
            cash = float(cash_str)
            total = float(total_str)
            if cash < total:
                messagebox.showerror("Insufficient Cash", f"Cash (₱{cash:.2f}) is less than total (₱{total:.2f})")
                self.status_label.config(text="🔴 Insufficient cash", fg="#dc2626")
                return
        except ValueError:
            messagebox.showerror("Invalid Amount", "Please enter valid cash amount.")
            self.status_label.config(text="🔴 Invalid cash amount", fg="#dc2626")
            return

        # Process sale
        conn = get_connection()
        cursor = conn.cursor()
        current_time = datetime.now().strftime("%H:%M:%S")
        current_date = datetime.now().strftime("%Y-%m-%d")
        
        # Generate unique transaction ID
        transaction_id = f"TXN{current_date.replace('-', '')}{current_time.replace(':', '')}"

        for item in self.order_tree.get_children():
            values = self.order_tree.item(item)["values"]
            barcode = values[0]
            name = values[1]
            qty = int(values[2])
            price = float(values[3])  # Already formatted as string, but float() can handle it
            total_price = float(values[4])  # Already formatted as string, but float() can handle it

            # Insert sale record with transaction ID
            cursor.execute("""
                INSERT INTO sales (transaction_id, product_name, quantity, price, total_price, sold_by, date, time)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (transaction_id, name, qty, price, total_price, self.user['username'], current_date, current_time))

            # Update inventory
            cursor.execute("UPDATE products SET stock = stock - ? WHERE barcode = ?", (qty, barcode))

        conn.commit()
        conn.close()

        # Print receipt - pass the actual item values, not tree IDs
        try:
            receipt_items = []
            for item in self.order_tree.get_children():
                values = self.order_tree.item(item)["values"]
                # Convert values to match printer expectations: [barcode, name, qty, price, total]
                # Our treeview: [barcode, name, qty, price, total] - this should work
                receipt_items.append(values)
            
            # Convert string values to proper format for printer
            cash_value = float(self.cash_var.get() or "0")
            total_value = float(self.total_var.get().replace("₱", "").replace(",", ""))
            change_value = float(self.change_var.get().replace("₱", "").replace(",", ""))
            
            print_text_receipt(receipt_items, total_value, cash_value, change_value, self.user['username'])
            open_drawer()
        except Exception as e:
            print(f"Receipt printing error: {e}")
            # Continue with sale even if printing fails

        # Log action
        try:
            log_action(self.user['username'], "Sale", f"Completed sale of ₱{total:.2f}")
        except Exception as e:
            print(f"Log action error: {e}")

        # Show success message
        self.status_label.config(text="🟢 Sale completed successfully!", fg="#10b981")

        # Clear order
        self.clear_order()

    def clear_order(self, event=None):
        for item in self.order_tree.get_children():
            self.order_tree.delete(item)
        self.barcode_var.set("")
        self.cash_var.set("")
        self.subtotal_var.set("₱0.00")
        self.total_var.set("₱0.00")
        self.change_var.set("₱0.00")
        self.item_count_label.config(text="Items: 0")
        self.status_label.config(text="🟢 Ready for transaction", fg="#10b981")
        self.barcode_entry.focus()

    def on_barcode_typing(self, event=None):
        """Handle manual barcode typing with auto-search"""
        barcode = self.barcode_var.get().strip()
        
        # Auto-search when barcode is long enough (typical barcode length)
        if len(barcode) >= 6:  # Reduced from 8 to 6 for faster response
            # Reduced delay for faster response
            self.after(200, self.auto_search_barcode)
    
    def auto_search_barcode(self):
        """Auto-search barcode after typing delay"""
        barcode = self.barcode_var.get().strip()
        if barcode and len(barcode) >= 6:  # Reduced from 8 to 6
            self.handle_barcode()
    
    def clear_barcode(self, event=None):
        """Clear the barcode input field"""
        self.barcode_var.set("")
        self.barcode_entry.focus_set()
        self.status_label.config(text="🟢 Barcode field cleared", fg="#10b981")
    
    def show_product_search(self, event=None):
        """Show product search dialog"""
        dialog = tk.Toplevel(self)
        dialog.title("📋 Product Search")
        dialog.geometry("500x400")
        dialog.configure(bg=self.theme["bg"])
        dialog.resizable(False, False)
        dialog.grab_set()
        
        # Center the dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - 250
        y = (dialog.winfo_screenheight() // 2) - 200
        dialog.geometry(f"500x400+{x}+{y}")
        
        # Title
        create_dark_label(
            dialog, 
            "📋 Search Products by Name", 
            self.theme, 
            font=("Poppins", 16, "bold")
        ).pack(pady=15)
        
        # Search input
        search_frame = create_dark_frame(dialog, self.theme)
        search_frame.pack(fill="x", padx=20, pady=10)
        
        create_dark_label(
            search_frame, 
            "Enter product name:", 
            self.theme, 
            font=("Poppins", 11, "bold")
        ).pack(anchor="w", pady=(0, 5))
        
        self.search_var = tk.StringVar()
        search_entry = create_styled_entry(
            search_frame, 
            self.theme, 
            textvariable=self.search_var,
            font=("Poppins", 12),
            width=40
        )
        search_entry.pack(fill="x", pady=(0, 10))
        search_entry.bind("<Return>", lambda e: self.search_products(dialog))
        search_entry.focus_set()
        
        # Search button
        self.create_colorful_button(
            search_frame,
            "🔍 SEARCH",
            lambda: self.search_products(dialog),
            "#3b82f6", "#60a5fa", "#93c5fd"
        ).pack(fill="x", pady=(0, 10))
        
        # Results frame
        results_frame = create_dark_label_frame(dialog, "📋 Search Results", self.theme)
        results_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Results tree
        self.search_tree = create_styled_treeview(
            results_frame,
            ("Barcode", "Name", "Price", "Stock"),
            self.theme,
            height=8
        )
        self.search_tree.pack(fill="both", expand=True, pady=5, padx=5)
        self.search_tree.bind("<Double-1>", lambda e: self.select_product_from_search(dialog))
        
        # Buttons
        button_frame = create_dark_frame(dialog, self.theme)
        button_frame.pack(fill="x", padx=20, pady=15)
        
        self.create_colorful_button(
            button_frame,
            "✅ SELECT",
            lambda: self.select_product_from_search(dialog),
            "#059669", "#10b981", "#6ee7b7"
        ).pack(side="left", padx=(0, 10), fill="x", expand=True)
        
        self.create_colorful_button(
            button_frame,
            "❌ CANCEL",
            dialog.destroy,
            "#dc2626", "#ef4444", "#fca5a5"
        ).pack(side="right", fill="x", expand=True)
    
    def search_products(self, dialog):
        """Search products by name"""
        search_term = self.search_var.get().strip()
        if not search_term:
            messagebox.showwarning("Warning", "Please enter a search term!")
            return
        
        # Clear previous results
        for item in self.search_tree.get_children():
            self.search_tree.delete(item)
        
        # Search in database
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT barcode, name, price, stock 
            FROM products 
            WHERE name LIKE ? OR barcode LIKE ?
            ORDER BY name ASC
            LIMIT 50
        """, (f"%{search_term}%", f"%{search_term}%"))
        
        products = cursor.fetchall()
        conn.close()
        
        if products:
            for product in products:
                self.search_tree.insert("", "end", values=product)
            dialog.title(f"📋 Product Search - Found {len(products)} products")
        else:
            dialog.title("📋 Product Search - No results found")
            messagebox.showinfo("No Results", f"No products found matching '{search_term}'")
    
    def select_product_from_search(self, dialog):
        """Select a product from search results"""
        selected = self.search_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a product!")
            return
        
        values = self.search_tree.item(selected[0])["values"]
        barcode = values[0]
        
        # Set the barcode and close dialog
        self.barcode_var.set(barcode)
        dialog.destroy()
        
        # Process the selected product
        self.handle_barcode()
    
    def focus_barcode(self, event=None):
        """Focus the barcode input field"""
        try:
            self.barcode_entry.focus_set()
            self.barcode_entry.select_range(0, tk.END)  # Select all text for easy replacement
            self.status_label.config(text="🟡 Barcode input focused (F3)", fg="#f59e0b")
        except Exception as e:
            print(f"Focus barcode error: {e}")

    def focus_cash(self, event=None):
        """Focus the cash input field"""
        try:
            self.cash_entry.focus_set()
            self.cash_entry.select_range(0, tk.END)  # Select all text for easy replacement
            self.status_label.config(text="🟡 Cash input focused (ESC)", fg="#f59e0b")
        except Exception as e:
            print(f"Focus cash error: {e}")