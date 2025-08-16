import tkinter as tk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from datetime import datetime, timedelta
from db import get_connection
from theme_utils import (
    create_dark_label_frame, 
    create_styled_treeview, 
    configure_matplotlib_dark_theme,
    create_dark_frame,
    create_dark_label
)

class DashboardTab(tk.Frame):
    def __init__(self, parent, user, theme):
        super().__init__(parent, bg=theme["bg"])
        self.user = user
        self.theme = theme
        configure_matplotlib_dark_theme(theme)
        
        # Initialize update IDs
        self.clock_update_id = None
        self.dashboard_update_id = None
        self.transactions_update_id = None
        
        self.create_widgets()
        self.start_real_time_updates()
        
        # Bind destroy event to cleanup
        self.bind("<Destroy>", self.cleanup_updates)

    def create_widgets(self):
        # 🎨 Colorful Header
        header_frame = create_dark_frame(self, self.theme)
        header_frame.pack(fill="x", padx=15, pady=10)
        
        # Main title with gradient effect
        title_frame = create_dark_frame(header_frame, self.theme)
        title_frame.pack(side="left")
        
        create_dark_label(
            title_frame,
            "🚀 SAANMAN PH POS DASHBOARD",
            self.theme,
            font=("Poppins", 20, "bold"),
            fg="#10b981"
        ).pack(side="left")
        
        # Real-time clock with colorful styling
        clock_frame = create_dark_frame(header_frame, self.theme)
        clock_frame.pack(side="right")
        
        self.clock_label = create_dark_label(
            clock_frame, 
            datetime.now().strftime("%H:%M:%S"), 
            self.theme, 
            font=("Poppins", 18, "bold"),
            fg="#f59e0b"
        )
        self.clock_label.pack()
        
        self.date_label = create_dark_label(
            clock_frame,
            datetime.now().strftime("%B %d, %Y"),
            self.theme,
            font=("Poppins", 12),
            fg="#8b5cf6"
        )
        self.date_label.pack()
        
        # 🔥 Real-time KPI Cards with animations
        kpi_frame = create_dark_frame(self, self.theme)
        kpi_frame.pack(fill="x", padx=15, pady=10)
        
        # Create colorful KPI cards
        self.create_kpi_card(kpi_frame, "💰", "Today's Sales", "₱0.00", "#10b981", "#059669")
        self.create_kpi_card(kpi_frame, "📦", "Items Sold", "0", "#3b82f6", "#1d4ed8")
        self.create_kpi_card(kpi_frame, "🛒", "Transactions", "0", "#f59e0b", "#d97706")
        self.create_kpi_card(kpi_frame, "📈", "Growth %", "0%", "#8b5cf6", "#7c3aed")
        
        # 📊 Main Content Area
        content_frame = create_dark_frame(self, self.theme)
        content_frame.pack(fill="both", expand=True, padx=15, pady=10)
        
        # Left Panel - Charts and Analytics (60% width)
        left_panel = create_dark_frame(content_frame, self.theme)
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        # Sales Chart
        chart_frame = create_dark_label_frame(left_panel, "📊 Sales Trend (7 Days)", self.theme)
        chart_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        self.chart_canvas = None
        self.create_sales_chart(chart_frame)
        
        # Inventory Status
        inventory_frame = create_dark_label_frame(left_panel, "📦 Inventory Status", self.theme)
        inventory_frame.pack(fill="both", expand=True)
        
        self.create_inventory_widgets(inventory_frame)
        
        # Right Panel - Live Data and Quick Actions (40% width)
        right_panel = create_dark_frame(content_frame, self.theme)
        right_panel.pack(side="right", fill="both", padx=(10, 0))
        
        # Live Transactions
        transactions_frame = create_dark_label_frame(right_panel, "🔄 Live Transactions", self.theme)
        transactions_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        self.create_transactions_widget(transactions_frame)
        
        # Quick Stats
        stats_frame = create_dark_label_frame(right_panel, "⚡ Quick Stats", self.theme)
        stats_frame.pack(fill="both", expand=True)
        
        self.create_quick_stats_widget(stats_frame)
        
        # 🎯 User Info and System Status
        footer_frame = create_dark_frame(self, self.theme)
        footer_frame.pack(fill="x", padx=15, pady=10)
        
        # User info
        user_info = create_dark_label(
            footer_frame,
            f"👤 {self.user['username'].upper()} ({self.user['role'].upper()}) | 🕐 Last Updated: {datetime.now().strftime('%H:%M:%S')}",
            self.theme,
            font=("Poppins", 11, "bold"),
            fg="#10b981"
        )
        user_info.pack(side="left")
        
        # System status
        self.system_status = create_dark_label(
            footer_frame,
            "🟢 System Online",
            self.theme,
            font=("Poppins", 11, "bold"),
            fg="#10b981"
        )
        self.system_status.pack(side="right")

    def create_kpi_card(self, parent, icon, title, value, color1, color2):
        """Create a colorful KPI card with gradient effect"""
        card = tk.Frame(parent, bg=color1, relief="flat", bd=0)
        card.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        
        # Card content
        content_frame = tk.Frame(card, bg=color2, relief="raised", bd=2)
        content_frame.pack(fill="both", expand=True, padx=2, pady=2)
        
        # Icon
        icon_label = tk.Label(
            content_frame, 
            text=icon, 
            font=("Arial", 24), 
            bg=color2, 
            fg="white"
        )
        icon_label.pack(pady=(15, 5))
        
        # Title
        title_label = tk.Label(
            content_frame, 
            text=title, 
            font=("Poppins", 10, "bold"), 
            bg=color2, 
            fg="white"
        )
        title_label.pack()
        
        # Value (will be updated in real-time)
        value_label = tk.Label(
            content_frame, 
            text=value, 
            font=("Poppins", 14, "bold"), 
            bg=color2, 
            fg="white"
        )
        value_label.pack(pady=(5, 15))
        
        # Store reference for updates
        if "Today's Sales" in title:
            self.sales_value_label = value_label
        elif "Items Sold" in title:
            self.items_value_label = value_label
        elif "Transactions" in title:
            self.transactions_value_label = value_label
        elif "Growth %" in title:
            self.growth_value_label = value_label

    def create_sales_chart(self, parent):
        """Create animated sales chart"""
        try:
            fig, ax = plt.subplots(figsize=(6, 3), dpi=100, facecolor=self.theme["bg"])
            
            # Get sales data
            days = []
            totals = [0] * 7
            
            for i in range(7):
                date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
                days.insert(0, date)
            
            data = self.get_sales_data()
            for d, t in data:
                if d in days:
                    try:
                        totals[days.index(d)] = float(t)
                    except:
                        totals[days.index(d)] = 0

            # Create colorful chart
            colors = ['#10b981', '#3b82f6', '#f59e0b', '#8b5cf6', '#ef4444', '#06b6d4', '#84cc16']
            bars = ax.bar(days, totals, color=colors, alpha=0.8, edgecolor='white', linewidth=1)
            
            # Add value labels on bars
            for bar, total in zip(bars, totals):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + max(totals)*0.01,
                       f'₱{total:.0f}', ha='center', va='bottom', color='white', fontsize=8)
            
            ax.set_title("Daily Sales Performance", fontsize=12, color='white', pad=15)
            ax.tick_params(axis='x', labelrotation=45, colors='white')
            ax.tick_params(axis='y', colors='white')
            ax.grid(True, linestyle='--', alpha=0.3, color='white')
            ax.set_facecolor(self.theme["bg"])
            
            # Remove spines
            for spine in ax.spines.values():
                spine.set_color('white')
                spine.set_linewidth(0.5)
            
            fig.tight_layout()

            self.chart_canvas = FigureCanvasTkAgg(fig, master=parent)
            self.chart_canvas.draw()
            self.chart_canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
            
        except Exception as e:
            print(f"Chart creation error: {e}")

    def create_inventory_widgets(self, parent):
        """Create inventory status widgets"""
        # Low stock alert
        low_stock_frame = create_dark_frame(parent, self.theme)
        low_stock_frame.pack(fill="x", padx=10, pady=5)
        
        self.low_stock_label = create_dark_label(
            low_stock_frame,
            "🔴 Low Stock Items: Loading...",
            self.theme,
            font=("Poppins", 11, "bold"),
            fg="#ef4444"
        )
        self.low_stock_label.pack(side="left")
        
        # Total products
        total_products_frame = create_dark_frame(parent, self.theme)
        total_products_frame.pack(fill="x", padx=10, pady=5)
        
        self.total_products_label = create_dark_label(
            total_products_frame,
            "📦 Total Products: Loading...",
            self.theme,
            font=("Poppins", 11),
            fg="#3b82f6"
        )
        self.total_products_label.pack(side="left")
        
        # Out of stock
        out_of_stock_frame = create_dark_frame(parent, self.theme)
        out_of_stock_frame.pack(fill="x", padx=10, pady=5)
        
        self.out_of_stock_label = create_dark_label(
            out_of_stock_frame,
            "⚠️ Out of Stock: Loading...",
            self.theme,
            font=("Poppins", 11),
            fg="#f59e0b"
        )
        self.out_of_stock_label.pack(side="left")

    def create_transactions_widget(self, parent):
        """Create live transactions widget"""
        # Transaction counter
        counter_frame = create_dark_frame(parent, self.theme)
        counter_frame.pack(fill="x", padx=10, pady=5)
        
        self.transaction_counter_label = create_dark_label(
            counter_frame,
            "🔄 Today's Transactions: 0",
            self.theme,
            font=("Poppins", 12, "bold"),
            fg="#10b981"
        )
        self.transaction_counter_label.pack()
        
        # Recent transactions table with proper sizing
        table_frame = create_dark_frame(parent, self.theme)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Create treeview with scrollbars
        self.recent_tree = create_styled_treeview(
            table_frame,
            ("Product", "Qty", "Total", "Time"),
            self.theme,
            height=6  # Reduced height to prevent cropping
        )
        
        # Add scrollbars
        tree_scroll_y = ttk.Scrollbar(table_frame, orient="vertical", command=self.recent_tree.yview)
        tree_scroll_x = ttk.Scrollbar(table_frame, orient="horizontal", command=self.recent_tree.xview)
        self.recent_tree.configure(yscrollcommand=tree_scroll_y.set, xscrollcommand=tree_scroll_x.set)
        
        # Set column widths to prevent overlap
        self.recent_tree.column("#0", width=0, stretch=False)  # Hide first column
        self.recent_tree.column("Product", width=120, minwidth=120)
        self.recent_tree.column("Qty", width=50, minwidth=50)
        self.recent_tree.column("Total", width=80, minwidth=80)
        self.recent_tree.column("Time", width=80, minwidth=80)
        
        # Pack scrollbars and tree
        tree_scroll_y.pack(side="right", fill="y")
        tree_scroll_x.pack(side="bottom", fill="x")
        self.recent_tree.pack(fill="both", expand=True, padx=(0, 10), pady=(0, 10))

    def create_quick_stats_widget(self, parent):
        """Create quick stats widget"""
        # Top selling product
        top_product_frame = create_dark_frame(parent, self.theme)
        top_product_frame.pack(fill="x", padx=10, pady=5)
        
        self.top_product_label = create_dark_label(
            top_product_frame,
            "🔥 Top Product: Loading...",
            self.theme,
            font=("Poppins", 11, "bold"),
            fg="#f59e0b"
        )
        self.top_product_label.pack()
        
        # Average transaction value
        avg_frame = create_dark_frame(parent, self.theme)
        avg_frame.pack(fill="x", padx=10, pady=5)
        
        self.avg_transaction_label = create_dark_label(
            avg_frame,
            "📊 Avg Transaction: Loading...",
            self.theme, 
            font=("Poppins", 11),
            fg="#8b5cf6"
        )
        self.avg_transaction_label.pack()
        
        # Peak hours
        peak_frame = create_dark_frame(parent, self.theme)
        peak_frame.pack(fill="x", padx=10, pady=5)
        
        self.peak_hours_label = create_dark_label(
            peak_frame,
            "⏰ Peak Hours: Loading...",
            self.theme,
            font=("Poppins", 11),
            fg="#06b6d4"
        )
        self.peak_hours_label.pack()

    def start_real_time_updates(self):
        """Start real-time updates for all widgets"""
        # Use proper method references to prevent invalid command errors
        self.update_clock()
        self.update_dashboard_data()
        self.update_recent_transactions()
        
        # Store update IDs to prevent conflicts
        self.clock_update_id = None
        self.dashboard_update_id = None
        self.transactions_update_id = None

    def update_clock(self):
        """Update clock in real-time"""
        try:
            now = datetime.now()
            self.clock_label.config(text=now.strftime("%H:%M:%S"))
            self.date_label.config(text=now.strftime("%B %d, %Y"))
            
            # Cancel previous update if exists
            if hasattr(self, 'clock_update_id') and self.clock_update_id:
                self.after_cancel(self.clock_update_id)
            
            # Schedule next update
            self.clock_update_id = self.after(1000, self.update_clock)
        except Exception as e:
            print(f"Clock update error: {e}")

    def update_dashboard_data(self):
        """Update all dashboard data in real-time"""
        try:
            today = datetime.now().strftime("%Y-%m-%d")
            yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
            
            # Update KPI cards
            total_sales = self.get_total_sales(today)
            items_sold = self.get_total_items_sold(today)
            transaction_count = self.get_transaction_count(today)
            yesterday_sales = self.get_total_sales(yesterday)
            
            growth = ((total_sales - yesterday_sales) / yesterday_sales * 100) if yesterday_sales > 0 else 0.0
            
            if hasattr(self, 'sales_value_label'):
                self.sales_value_label.config(text=f"₱{total_sales:.2f}")
            if hasattr(self, 'items_value_label'):
                self.items_value_label.config(text=str(items_sold))
            if hasattr(self, 'transactions_value_label'):
                self.transactions_value_label.config(text=str(transaction_count))
            if hasattr(self, 'growth_value_label'):
                self.growth_value_label.config(text=f"{growth:.1f}%")
            
            # Update inventory status
            self.update_inventory_status()
            
            # Update quick stats
            self.update_quick_stats(today)
            
            # Update transaction counter
            if hasattr(self, 'transaction_counter_label'):
                self.transaction_counter_label.config(text=f"🔄 Today's Transactions: {transaction_count}")
            
            # Update system status
            self.system_status.config(text="🟢 System Online", fg="#10b981")
            
        except Exception as e:
            print(f"Dashboard update error: {e}")
            self.system_status.config(text="🔴 Update Error", fg="#ef4444")
        
        # Cancel previous update if exists
        if hasattr(self, 'dashboard_update_id') and self.dashboard_update_id:
            self.after_cancel(self.dashboard_update_id)
        
        # Schedule next update every 30 seconds
        self.dashboard_update_id = self.after(30000, self.update_dashboard_data)

    def update_inventory_status(self):
        """Update inventory status"""
        try:
            conn = get_connection()
            cursor = conn.cursor()
            
            # Total products
            cursor.execute("SELECT COUNT(*) FROM products")
            total_products = cursor.fetchone()[0]
            
            # Low stock items (< 5)
            cursor.execute("SELECT COUNT(*) FROM products WHERE stock < 5 AND stock > 0")
            low_stock = cursor.fetchone()[0]
            
            # Out of stock
            cursor.execute("SELECT COUNT(*) FROM products WHERE stock = 0")
            out_of_stock = cursor.fetchone()[0]
            
            conn.close()
            
            # Update labels
            if hasattr(self, 'total_products_label'):
                self.total_products_label.config(text=f"📦 Total Products: {total_products}")
            if hasattr(self, 'low_stock_label'):
                self.low_stock_label.config(text=f"🔴 Low Stock Items: {low_stock}")
            if hasattr(self, 'out_of_stock_label'):
                self.out_of_stock_label.config(text=f"⚠️ Out of Stock: {out_of_stock}")
                
        except Exception as e:
            print(f"Inventory status update error: {e}")

    def update_quick_stats(self, date):
        """Update quick statistics"""
        try:
            conn = get_connection()
            cursor = conn.cursor()
            
            # Top product
            cursor.execute("""
                SELECT product_name, SUM(quantity) as total_qty
                FROM sales 
                WHERE date = ? AND product_name IS NOT NULL
                GROUP BY product_name 
                ORDER BY total_qty DESC 
                LIMIT 1
            """, (date,))
            top_product = cursor.fetchone()
            
            # Average transaction value
            cursor.execute("""
                SELECT AVG(total_price) as avg_price
                FROM sales 
                WHERE date = ?
            """, (date,))
            avg_result = cursor.fetchone()
            
            # Peak hours (most sales between 9 AM and 6 PM)
            cursor.execute("""
                SELECT time, COUNT(*) as count
                FROM sales 
                WHERE date = ? 
                GROUP BY time
                ORDER BY count DESC
                LIMIT 1
            """, (date,))
            peak_time = cursor.fetchone()
            
            conn.close()
            
            # Update labels
            if hasattr(self, 'top_product_label'):
                if top_product:
                    self.top_product_label.config(text=f"🔥 Top Product: {top_product[0]} ({top_product[1]} sold)")
                else:
                    self.top_product_label.config(text="🔥 Top Product: No sales today")
            
            if hasattr(self, 'avg_transaction_label'):
                if avg_result and avg_result[0]:
                    self.avg_transaction_label.config(text=f"📊 Avg Transaction: ₱{float(avg_result[0]):.2f}")
                else:
                    self.avg_transaction_label.config(text="📊 Avg Transaction: ₱0.00")
            
            if hasattr(self, 'peak_hours_label'):
                if peak_time:
                    self.peak_hours_label.config(text=f"⏰ Peak Hours: {peak_time[0]}")
                else:
                    self.peak_hours_label.config(text="⏰ Peak Hours: No data")
                    
        except Exception as e:
            print(f"Quick stats update error: {e}")

    def update_recent_transactions(self):
        """Update recent transactions table"""
        try:
            today = datetime.now().strftime("%Y-%m-%d")
            
            # Clear existing items
            for item in self.recent_tree.get_children():
                self.recent_tree.delete(item)
            
            # Get recent sales
            recent_sales = self.get_recent_sales(today)
            
            # Add to tree
            for sale in recent_sales:
                product_name, quantity, total_price, time, sold_by = sale
                self.recent_tree.insert("", "end", values=(
                    product_name[:20] + "..." if len(product_name) > 20 else product_name,
                    quantity,
                    f"₱{float(total_price):.2f}",
                    time
                ))
                
        except Exception as e:
            print(f"Recent transactions update error: {e}")
        
        # Cancel previous update if exists
        if hasattr(self, 'transactions_update_id') and self.transactions_update_id:
            self.after_cancel(self.transactions_update_id)
        
        # Schedule next update every 15 seconds
        self.transactions_update_id = self.after(15000, self.update_recent_transactions)

    def get_total_sales(self, date):
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT SUM(total_price) FROM sales WHERE date = ?", (date,))
        result = c.fetchone()[0]
        conn.close()
        return float(result) if result else 0.0

    def get_total_items_sold(self, date):
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT SUM(quantity) FROM sales WHERE date = ?", (date,))
        result = c.fetchone()[0]
        conn.close()
        return int(result) if result else 0

    def get_transaction_count(self, date):
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT COUNT(DISTINCT transaction_id) FROM sales WHERE date = ? AND transaction_id IS NOT NULL", (date,))
        result = c.fetchone()[0]
        conn.close()
        return int(result) if result else 0

    def get_top_product(self, date):
        conn = get_connection()
        c = conn.cursor()
        c.execute("""
            SELECT product_name, SUM(quantity) as total_qty
            FROM sales 
            WHERE date = ? AND product_name IS NOT NULL
            GROUP BY product_name 
            ORDER BY total_qty DESC 
            LIMIT 1
        """, (date,))
        result = c.fetchone()
        conn.close()
        return result

    def get_recent_sales(self, date):
        conn = get_connection()
        c = conn.cursor()
        c.execute("""
            SELECT product_name, quantity, total_price, time, sold_by
            FROM sales 
            WHERE date = ? AND product_name IS NOT NULL
            ORDER BY time DESC 
            LIMIT 10
        """, (date,))
        results = c.fetchall()
        conn.close()
        return results

    def get_sales_data(self):
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT date, SUM(total_price) FROM sales GROUP BY date ORDER BY date DESC LIMIT 7")
        results = c.fetchall()
        conn.close()
        return results

    def cleanup_updates(self, event=None):
        """Clean up all scheduled updates when widget is destroyed"""
        try:
            if hasattr(self, 'clock_update_id') and self.clock_update_id:
                self.after_cancel(self.clock_update_id)
                self.clock_update_id = None
            
            if hasattr(self, 'dashboard_update_id') and self.dashboard_update_id:
                self.after_cancel(self.dashboard_update_id)
                self.dashboard_update_id = None
            
            if hasattr(self, 'transactions_update_id') and self.transactions_update_id:
                self.after_cancel(self.transactions_update_id)
                self.transactions_update_id = None
        except Exception as e:
            print(f"Cleanup error: {e}")
