import tkinter as tk
from tkinter import messagebox, ttk, filedialog
from datetime import datetime, timedelta
from db import get_connection, log_action
from theme_utils import (
    create_dark_frame,
    create_dark_label,
    create_dark_label_frame,
    create_styled_treeview,
    create_styled_entry
)


class AdminReturnsTab(tk.Frame):
    def __init__(self, master, user, theme):
        super().__init__(master, bg=theme["bg"])
        self.user = user
        self.theme = theme
        
        # Check if user is admin
        if user.get('role', '').lower() != 'admin':
            self.show_access_denied()
            return
            
        self.build_ui()

    def build_ui(self):
        # Header
        header_frame = create_dark_frame(self, self.theme)
        header_frame.pack(fill="x", padx=15, pady=10)
        
        create_dark_label(
            header_frame, 
            "📊 Returns Monitoring Dashboard", 
            self.theme, 
            font=("Poppins", 18, "bold"),
            fg="#8b5cf6"
        ).pack(side="left")
        
        # Status indicator
        create_dark_label(
            header_frame, 
            "🟢 Admin Monitoring Active", 
            self.theme, 
            font=("Poppins", 12),
            fg="#10b981"
        ).pack(side="right")

        # KPI Cards
        kpi_frame = create_dark_frame(self, self.theme)
        kpi_frame.pack(fill="x", padx=15, pady=10)
        
        # Create KPI cards
        self.create_kpi_card(kpi_frame, "📦", "Total Returns Today", "0", "#10b981", "#059669")
        self.create_kpi_card(kpi_frame, "💰", "Total Refunds Today", "₱0.00", "#3b82f6", "#1d4ed8")
        self.create_kpi_card(kpi_frame, "👥", "Active Cashiers", "0", "#f59e0b", "#d97706")
        self.create_kpi_card(kpi_frame, "📈", "Avg Return Value", "₱0.00", "#8b5cf6", "#7c3aed")

        # Main content area
        content_frame = create_dark_frame(self, self.theme)
        content_frame.pack(fill="both", expand=True, padx=15, pady=10)
        
        # Left panel - Filters and Controls
        left_panel = create_dark_frame(content_frame, self.theme)
        left_panel.pack(side="left", fill="y", padx=(0, 10))
        
        # Filters section
        filters_frame = create_dark_label_frame(left_panel, "🔍 Filters & Controls", self.theme)
        filters_frame.pack(fill="x", pady=(0, 10))
        
        # Date range filter
        date_frame = create_dark_frame(filters_frame, self.theme)
        date_frame.pack(fill="x", padx=15, pady=10)
        
        create_dark_label(
            date_frame, 
            "📅 Date Range:", 
            self.theme, 
            font=("Poppins", 11, "bold")
        ).pack(anchor="w", pady=(0, 5))
        
        # Date inputs
        date_inputs_frame = create_dark_frame(date_frame, self.theme)
        date_inputs_frame.pack(fill="x", pady=(0, 10))
        
        create_dark_label(date_inputs_frame, "From:", self.theme, font=("Poppins", 10)).pack(side="left", padx=(0, 5))
        self.date_from = create_styled_entry(date_inputs_frame, self.theme, font=("Poppins", 10), width=12)
        self.date_from.pack(side="left", padx=(0, 10))
        self.date_from.insert(0, (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d"))
        
        create_dark_label(date_inputs_frame, "To:", self.theme, font=("Poppins", 10)).pack(side="left", padx=(0, 5))
        self.date_to = create_styled_entry(date_inputs_frame, self.theme, font=("Poppins", 10), width=12)
        self.date_to.pack(side="left")
        self.date_to.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        # Cashier filter
        cashier_frame = create_dark_frame(filters_frame, self.theme)
        cashier_frame.pack(fill="x", padx=15, pady=10)
        
        create_dark_label(
            cashier_frame, 
            "👤 Cashier Filter:", 
            self.theme, 
            font=("Poppins", 11, "bold")
        ).pack(anchor="w", pady=(0, 5))
        
        self.cashier_var = tk.StringVar(value="All Cashiers")
        self.cashier_combo = ttk.Combobox(
            cashier_frame,
            textvariable=self.cashier_var,
            values=["All Cashiers"],
            font=("Poppins", 10),
            state="readonly",
            width=20
        )
        self.cashier_combo.pack(fill="x")
        
        # Product filter
        product_frame = create_dark_frame(filters_frame, self.theme)
        product_frame.pack(fill="x", padx=15, pady=10)
        
        create_dark_label(
            product_frame, 
            "📦 Product Filter:", 
            self.theme, 
            font=("Poppins", 11, "bold")
        ).pack(anchor="w", pady=(0, 5))
        
        self.product_var = tk.StringVar()
        self.product_var.trace_add("write", lambda *args: self.load_returns())
        product_entry = create_styled_entry(
            product_frame, 
            self.theme, 
            textvariable=self.product_var,
            font=("Poppins", 10),
            width=25
        )
        product_entry.pack(fill="x")
        
        # Control buttons
        buttons_frame = create_dark_frame(filters_frame, self.theme)
        buttons_frame.pack(fill="x", padx=15, pady=15)
        
        # Apply filters button
        apply_btn = tk.Button(
            buttons_frame, 
            text="🔍 Apply Filters", 
            command=self.load_returns,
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
        apply_btn.pack(fill="x", pady=(0, 5))
        
        # Export button
        export_btn = tk.Button(
            buttons_frame, 
            text="📤 Export Data", 
            command=self.export_returns,
            font=("Poppins", 11, "bold"),
            bg="#8b5cf6",
            fg="white",
            activebackground="#7c3aed",
            activeforeground="white",
            relief="flat",
            padx=20,
            pady=8,
            cursor="hand2"
        )
        export_btn.pack(fill="x", pady=(0, 5))
        
        # Refresh button
        refresh_btn = tk.Button(
            buttons_frame, 
            text="🔄 Refresh", 
            command=self.refresh_data,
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
        refresh_btn.pack(fill="x", pady=(0, 5))
        
        # Refresh Cashiers button
        refresh_cashiers_btn = tk.Button(
            buttons_frame, 
            text="👥 Refresh Cashiers", 
            command=self.load_cashiers,
            font=("Poppins", 10, "bold"),
            bg="#f59e0b",
            fg="white",
            activebackground="#d97706",
            activeforeground="white",
            relief="flat",
            padx=15,
            pady=6,
            cursor="hand2"
        )
        refresh_cashiers_btn.pack(fill="x")
        
        # Right panel - Returns Data
        right_panel = create_dark_frame(content_frame, self.theme)
        right_panel.pack(side="right", fill="both", expand=True)
        
        # Returns table section
        table_frame = create_dark_label_frame(right_panel, "📋 Returns Data", self.theme)
        table_frame.pack(fill="both", expand=True)
        
        # Returns table
        self.returns_tree = create_styled_treeview(
            table_frame,
            ("Date", "Time", "Cashier", "Customer", "Product", "Qty", "Refund", "Status"),
            self.theme,
            height=20
        )
        self.returns_tree.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Load initial data
        self.load_cashiers()
        self.load_returns()
        self.update_kpis()
        
        # Bind tab visibility to refresh cashiers
        self.bind("<Visibility>", self.on_tab_visible)

    def create_kpi_card(self, parent, icon, title, value, color1, color2):
        """Create a KPI card"""
        card = tk.Frame(parent, bg=color1, relief="flat", bd=0)
        card.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        
        # Icon and title
        header_frame = tk.Frame(card, bg=color1)
        header_frame.pack(fill="x", padx=15, pady=(10, 5))
        
        tk.Label(
            header_frame,
            text=icon,
            font=("Poppins", 16),
            bg=color1,
            fg="white"
        ).pack(side="left")
        
        tk.Label(
            header_frame,
            text=title,
            font=("Poppins", 10),
            bg=color1,
            fg="white"
        ).pack(side="left", padx=(5, 0))
        
        # Value
        value_label = tk.Label(
            card,
            text=value,
            font=("Poppins", 18, "bold"),
            bg=color1,
            fg="white"
        )
        value_label.pack(pady=(0, 10))
        
        # Store reference for updates
        setattr(self, f"{title.lower().replace(' ', '_').replace('&', 'and')}_label", value_label)

    def on_tab_visible(self, event=None):
        """Called when tab becomes visible - refresh cashier list"""
        self.load_cashiers()

    def show_access_denied(self):
        """Show access denied message for non-admins"""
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
            "This returns monitoring interface is for ADMINS only.",
            self.theme,
            font=("Poppins", 14),
            fg="#f59e0b"
        ).pack(pady=10)
        
        create_dark_label(
            access_frame,
            "Cashiers can process returns in the Returns tab.",
            self.theme,
            font=("Poppins", 12),
            fg="#6b7280"
        ).pack(pady=10)

    def load_cashiers(self):
        """Load cashier list for filter"""
        try:
            conn = get_connection()
            cursor = conn.cursor()
            # Get all cashier accounts from users table
            cursor.execute("SELECT username FROM users WHERE role = 'Cashier' ORDER BY username")
            cashiers = [row[0] for row in cursor.fetchall()]
            conn.close()
            
            # Update combobox values using stored reference
            self.cashier_combo['values'] = ["All Cashiers"] + cashiers
            print(f"Loaded {len(cashiers)} cashiers: {cashiers}")  # Debug print
        except Exception as e:
            print(f"Error loading cashiers: {e}")

    def load_returns(self):
        """Load returns data with filters"""
        for item in self.returns_tree.get_children():
            self.returns_tree.delete(item)

        try:
            conn = get_connection()
            cursor = conn.cursor()
            
            # Build query with filters
            query = """
                SELECT date, time, processed_by, customer_name, product_name, quantity, refund_amount
                FROM returns 
                WHERE 1=1
            """
            params = []
            
            # Date range filter
            if self.date_from.get() and self.date_to.get():
                query += " AND date BETWEEN ? AND ?"
                params.extend([self.date_from.get(), self.date_to.get()])
            
            # Cashier filter
            if self.cashier_var.get() != "All Cashiers":
                query += " AND processed_by = ?"
                params.append(self.cashier_var.get())
            
            # Product filter
            if self.product_var.get().strip():
                query += " AND product_name LIKE ?"
                params.append(f"%{self.product_var.get().strip()}%")
            
            query += " ORDER BY date DESC, time DESC"
            
            cursor.execute(query, params)
            returns = cursor.fetchall()
            conn.close()

            for date, time, cashier, customer, product, qty, refund in returns:
                # Add status based on refund amount
                status = "✅ Processed" if refund > 0 else "❌ Failed"
                
                self.returns_tree.insert("", "end", values=(
                    date, time, cashier, customer, product, qty, f"₱{refund:.2f}", status
                ))
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load returns: {e}")

    def update_kpis(self):
        """Update KPI cards with current data"""
        try:
            conn = get_connection()
            cursor = conn.cursor()
            
            # Total returns today
            today = datetime.now().strftime("%Y-%m-%d")
            cursor.execute("SELECT COUNT(*) FROM returns WHERE date = ?", (today,))
            total_returns = cursor.fetchone()[0]
            
            # Total refunds today
            cursor.execute("SELECT SUM(refund_amount) FROM returns WHERE date = ?", (today,))
            total_refunds = cursor.fetchone()[0] or 0
            
            # Active cashiers today
            cursor.execute("SELECT COUNT(DISTINCT processed_by) FROM returns WHERE date = ?", (today,))
            active_cashiers = cursor.fetchone()[0]
            
            # Average return value
            cursor.execute("SELECT AVG(refund_amount) FROM returns WHERE date = ?", (today,))
            avg_return = cursor.fetchone()[0] or 0
            
            conn.close()
            
            # Update labels
            self.total_returns_today_label.config(text=str(total_returns))
            self.total_refunds_today_label.config(text=f"₱{total_refunds:.2f}")
            self.active_cashiers_label.config(text=str(active_cashiers))
            self.avg_return_value_label.config(text=f"₱{avg_return:.2f}")
            
        except Exception as e:
            print(f"Error updating KPIs: {e}")

    def refresh_data(self):
        """Refresh all data"""
        self.load_cashiers()
        self.load_returns()
        self.update_kpis()
        messagebox.showinfo("Success", "Data refreshed successfully!")

    def export_returns(self):
        """Export filtered returns data to CSV"""
        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv")],
                title="Export Returns Data"
            )
            if filename:
                conn = get_connection()
                cursor = conn.cursor()
                
                # Use same query as load_returns
                query = """
                    SELECT date, time, processed_by, customer_name, product_name, quantity, refund_amount
                    FROM returns 
                    WHERE 1=1
                """
                params = []
                
                if self.date_from.get() and self.date_to.get():
                    query += " AND date BETWEEN ? AND ?"
                    params.extend([self.date_from.get(), self.date_to.get()])
                
                if self.cashier_var.get() != "All Cashiers":
                    query += " AND processed_by = ?"
                    params.append(self.cashier_var.get())
                
                if self.product_var.get().strip():
                    query += " AND product_name LIKE ?"
                    params.append(f"%{self.product_var.get().strip()}%")
                
                query += " ORDER BY date DESC, time DESC"
                
                cursor.execute(query, params)
                returns = cursor.fetchall()
                conn.close()
                
                with open(filename, 'w', newline='', encoding='utf-8') as file:
                    import csv
                    writer = csv.writer(file)
                    writer.writerow(['Date', 'Time', 'Cashier', 'Customer', 'Product', 'Quantity', 'Refund Amount'])
                    writer.writerows(returns)
                
                messagebox.showinfo("Success", f"Returns data exported to {filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export: {e}")
