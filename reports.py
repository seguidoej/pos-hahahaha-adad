import tkinter as tk
from tkinter import messagebox, filedialog, ttk
from datetime import datetime, timedelta
import csv
from db import get_connection
from theme_utils import (
    create_dark_frame,
    create_dark_label,
    create_dark_label_frame,
    create_styled_treeview,
    create_styled_combobox,
    create_styled_button,
    create_styled_entry
)
from tkcalendar import DateEntry

class ReportsTab(tk.Frame):
    def __init__(self, parent, user, theme):
        super().__init__(parent, bg=theme["bg"])
        self.user = user
        self.theme = theme
        self.selected_transaction = None
        self.create_widgets()

    def create_widgets(self):
        # Header
        header_frame = create_dark_frame(self, self.theme)
        header_frame.pack(fill="x", padx=10, pady=5)
        
        # Enhanced header with gradient effect
        title_frame = create_dark_frame(header_frame, self.theme)
        title_frame.pack(side="left")
        
        create_dark_label(
            title_frame, 
            "📊 Transaction Reports", 
            self.theme, 
            font=("Poppins", 18, "bold"),
            fg="#10b981"
        ).pack(side="left")
        
        # Add subtitle
        subtitle_frame = create_dark_frame(header_frame, self.theme)
        subtitle_frame.pack(side="right")
        
        create_dark_label(
            subtitle_frame, 
            "📈 Sales Analytics & Reports", 
            self.theme, 
            font=("Poppins", 12),
            fg="#8b5cf6"
        ).pack(side="right")

        # Controls
        controls_frame = create_dark_frame(self, self.theme)
        controls_frame.pack(fill="x", padx=10, pady=5)

        # Date selection with calendar
        date_frame = create_dark_frame(controls_frame, self.theme)
        date_frame.pack(side="left", padx=(0, 20))
        
        create_dark_label(
            date_frame, 
            "📅 Select Date:", 
            self.theme,
            font=("Poppins", 10, "bold")
        ).pack(side="left", padx=(0, 10))
        
        # Calendar widget
        self.date_calendar = DateEntry(
            date_frame,
            width=15,
            background=self.theme["bg"],
            foreground=self.theme["fg"],
            borderwidth=2,
            relief="flat",
            font=("Poppins", 10),
            date_pattern='yyyy-mm-dd',
            firstweekday='sunday',
            showweeknumbers=False,
            selectmode='day',
            year=datetime.now().year,
            month=datetime.now().month,
            day=datetime.now().day
        )
        self.date_calendar.pack(side="left", padx=(0, 10))
        
        # Store the selected date
        self.date_var = tk.StringVar(value=self.date_calendar.get_date().strftime("%Y-%m-%d"))
        
        # Update date_var when calendar selection changes
        self.date_calendar.bind("<<DateEntrySelected>>", self.on_date_selected)
        
        # Today button - Quick access to today's date
        today_btn = tk.Button(
            date_frame, 
            text="📅 Today", 
            command=self.set_today_date,
            font=("Poppins", 9, "bold"),
            bg="#059669",
            fg="white",
            activebackground="#047857",
            activeforeground="white",
            relief="flat",
            padx=10,
            pady=3,
            cursor="hand2"
        )
        today_btn.pack(side="left", padx=(0, 10))
        
        # Load button - Blue
        load_btn = tk.Button(
            date_frame, 
            text="📅 Load", 
            command=self.load_transactions_by_date,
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
        load_btn.pack(side="left")

        # View options
        view_frame = create_dark_frame(controls_frame, self.theme)
        view_frame.pack(side="left", padx=(0, 20))
        
        # All Transactions button - Green
        all_trans_btn = tk.Button(
            view_frame, 
            text="📋 All Transactions", 
            command=self.load_all_transactions,
            font=("Poppins", 10, "bold"),
            bg="#10b981",
            fg="white",
            activebackground="#059669",
            activeforeground="white",
            relief="flat",
            padx=15,
            pady=5,
            cursor="hand2"
        )
        all_trans_btn.pack(side="left", padx=(0, 10))
        
        # By Date button - Purple
        by_date_btn = tk.Button(
            view_frame, 
            text="📅 By Date", 
            command=self.load_transactions_by_date,
            font=("Poppins", 10, "bold"),
            bg="#8b5cf6",
            fg="white",
            activebackground="#7c3aed",
            activeforeground="white",
            relief="flat",
            padx=15,
            pady=5,
            cursor="hand2"
        )
        by_date_btn.pack(side="left", padx=(0, 10))
        
        # Refresh button - Orange
        refresh_btn = tk.Button(
            view_frame, 
            text="🔄 Refresh", 
            command=self.refresh_data,
            font=("Poppins", 10, "bold"),
            bg="#f59e0b",
            fg="white",
            activebackground="#d97706",
            activeforeground="white",
            relief="flat",
            padx=15,
            pady=5,
            cursor="hand2"
        )
        refresh_btn.pack(side="left")

        # Export buttons
        export_frame = create_dark_frame(controls_frame, self.theme)
        export_frame.pack(side="right")
        
        # Export CSV button - Teal
        csv_btn = tk.Button(
            export_frame, 
            text="📄 Export CSV", 
            command=self.export_csv,
            font=("Poppins", 10, "bold"),
            bg="#06b6d4",
            fg="white",
            activebackground="#0891b2",
            activeforeground="white",
            relief="flat",
            padx=15,
            pady=5,
            cursor="hand2"
        )
        csv_btn.pack(side="left", padx=(0, 10))
        
        # Export TXT button - Indigo
        txt_btn = tk.Button(
            export_frame, 
            text="📝 Export TXT", 
            command=self.export_txt,
            font=("Poppins", 10, "bold"),
            bg="#6366f1",
            fg="white",
            activebackground="#4f46e5",
            activeforeground="white",
            relief="flat",
            padx=15,
            pady=5,
            cursor="hand2"
        )
        txt_btn.pack(side="left")

        # Enhanced Summary frame with colorful styling
        summary_frame = create_dark_label_frame(self, "📊 Summary Statistics", self.theme)
        summary_frame.pack(fill="x", padx=10, pady=5)
        
        # Summary content with better layout
        summary_content = create_dark_frame(summary_frame, self.theme)
        summary_content.pack(fill="x", padx=15, pady=10)
        
        # Main summary label with enhanced styling
        self.summary_label = create_dark_label(
            summary_content, 
            "Total Transactions: 0 | Total Sales: ₱0.00", 
            self.theme, 
            font=("Poppins", 14, "bold"),
            fg="#10b981"
        )
        self.summary_label.pack(pady=5)
        
        # Add status indicator
        status_frame = create_dark_frame(summary_content, self.theme)
        status_frame.pack(fill="x", pady=(5, 0))
        
        create_dark_label(
            status_frame, 
            "🟢 Reports System Ready", 
            self.theme, 
            font=("Poppins", 10),
            fg="#10b981"
        ).pack(side="left")
        
        create_dark_label(
            status_frame, 
            "💡 Double-click transactions to view details", 
            self.theme, 
            font=("Poppins", 10),
            fg="#8b5cf6"
        ).pack(side="right")

        # Main content area - Full width transactions table
        content_frame = create_dark_frame(self, self.theme)
        content_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Transactions table - Full width
        transactions_frame = create_dark_label_frame(content_frame, "🛒 Transactions", self.theme)
        transactions_frame.pack(fill="both", expand=True)
        
        self.transactions_tree = create_styled_treeview(
            transactions_frame,
            ("Transaction ID", "Date", "Time", "Items", "Total", "Cashier"),
            self.theme,
            height=20
        )
        
        # Set column widths to prevent overlap
        self.transactions_tree.column("#0", width=0, stretch=False)  # Hide first column
        self.transactions_tree.column("Transaction ID", width=150, minwidth=150)
        self.transactions_tree.column("Date", width=100, minwidth=100)
        self.transactions_tree.column("Time", width=80, minwidth=80)
        self.transactions_tree.column("Items", width=60, minwidth=60)
        self.transactions_tree.column("Total", width=100, minwidth=100)
        self.transactions_tree.column("Cashier", width=100, minwidth=100)
        # Add scrollbars to transactions table
        transactions_scroll_y = ttk.Scrollbar(transactions_frame, orient="vertical", command=self.transactions_tree.yview)
        transactions_scroll_x = ttk.Scrollbar(transactions_frame, orient="horizontal", command=self.transactions_tree.xview)
        self.transactions_tree.configure(yscrollcommand=transactions_scroll_y.set, xscrollcommand=transactions_scroll_x.set)
        
        # Pack scrollbars and tree
        transactions_scroll_y.pack(side="right", fill="y")
        transactions_scroll_x.pack(side="bottom", fill="x")
        self.transactions_tree.pack(fill="both", expand=True, padx=(0, 10), pady=(0, 10))
        
        self.transactions_tree.bind("<<TreeviewSelect>>", self.on_transaction_select)
        self.transactions_tree.bind("<Double-1>", self.show_transaction_modal)

        # Load initial data
        self.load_all_transactions()

    def on_date_selected(self, event=None):
        """Handle date selection from calendar"""
        try:
            selected_date = self.date_calendar.get_date()
            self.date_var.set(selected_date.strftime("%Y-%m-%d"))
            
            # Update status
            self.update_status(f"📅 Date selected: {selected_date.strftime('%B %d, %Y')}")
            
            # Optionally auto-load transactions for selected date
            # Uncomment the line below if you want automatic loading
            # self.load_transactions_by_date()
            
        except Exception as e:
            print(f"Date selection error: {e}")

    def update_status(self, message):
        """Update status message in summary section"""
        try:
            # Find and update status label if it exists
            for widget in self.winfo_children():
                if hasattr(widget, 'winfo_children'):
                    for child in widget.winfo_children():
                        if hasattr(child, 'winfo_children'):
                            for grandchild in child.winfo_children():
                                if isinstance(grandchild, tk.Label) and "🟢 Reports System Ready" in grandchild.cget("text"):
                                    grandchild.config(text=message, fg="#f59e0b")
                                    return
        except Exception as e:
            print(f"Status update error: {e}")

    def set_today_date(self):
        """Set calendar to today's date"""
        try:
            today = datetime.now()
            self.date_calendar.set_date(today)
            self.date_var.set(today.strftime("%Y-%m-%d"))
            self.update_status(f"📅 Set to today: {today.strftime('%B %d, %Y')}")
        except Exception as e:
            print(f"Set today date error: {e}")

    def load_all_transactions(self):
        """Load all transactions grouped by transaction ID"""
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT 
                transaction_id,
                date,
                time,
                sold_by,
                SUM(total_price) as total_amount,
                COUNT(*) as item_count
            FROM sales 
            WHERE transaction_id IS NOT NULL
            GROUP BY transaction_id, date, time, sold_by
            ORDER BY date DESC, time DESC
        """)
        
        transactions = cursor.fetchall()
        conn.close()
        
        self.populate_transactions_table(transactions, "All Transactions")

    def load_transactions_by_date(self):
        """Load transactions for a specific date"""
        date = self.date_var.get()
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT 
                transaction_id,
                date,
                time,
                sold_by,
                SUM(total_price) as total_amount,
                COUNT(*) as item_count
            FROM sales 
            WHERE transaction_id IS NOT NULL AND date = ?
            GROUP BY transaction_id, date, time, sold_by
            ORDER BY time DESC
        """, (date,))
        
        transactions = cursor.fetchall()
        conn.close()
        
        self.populate_transactions_table(transactions, f"Transactions for {date}")

    def populate_transactions_table(self, transactions, title):
        """Populate the transactions table"""
        for item in self.transactions_tree.get_children():
            self.transactions_tree.delete(item)

        total_transactions = 0
        total_sales = 0.0
        
        for transaction in transactions:
            transaction_id, date, time, cashier, total_amount, item_count = transaction
            total_transactions += 1
            total_sales += float(total_amount)
            
            self.transactions_tree.insert("", "end", values=(
                transaction_id,
                date,
                time,
                item_count,
                f"₱{float(total_amount):.2f}",
                cashier
            ))

        self.summary_label.config(text=f"{title} | Total Transactions: {total_transactions} | Total Sales: ₱{total_sales:.2f}")

    def on_transaction_select(self, event=None):
        """Handle transaction selection - highlight the row"""
        selected = self.transactions_tree.selection()
        if selected:
            # Just highlight the selection, don't load details
            pass

    def show_transaction_modal(self, event=None):
        """Show transaction details in a modal popup"""
        selected = self.transactions_tree.selection()
        if not selected:
            return
            
        transaction_id = self.transactions_tree.item(selected[0])['values'][0]
        self.create_transaction_modal(transaction_id)

    def create_transaction_modal(self, transaction_id):
        """Create a modal popup with transaction details"""
        # Create modal window
        modal = tk.Toplevel(self)
        modal.title(f"Transaction Details - {transaction_id}")
        modal.geometry("800x600")
        modal.configure(bg=self.theme["bg"])
        modal.resizable(True, True)
        modal.grab_set()  # Make modal modal
        
        # Center the modal
        modal.update_idletasks()
        x = (modal.winfo_screenwidth() // 2) - 400
        y = (modal.winfo_screenheight() // 2) - 300
        modal.geometry(f"800x600+{x}+{y}")
        
        # Header
        header_frame = create_dark_frame(modal, self.theme)
        header_frame.pack(fill="x", padx=10, pady=10)
        
        create_dark_label(
            header_frame,
            f"📋 Transaction Details - {transaction_id}",
            self.theme,
            font=("Poppins", 16, "bold")
        ).pack(side="left")
        
        # Close button - Red
        close_btn = tk.Button(
            header_frame,
            text="❌ Close",
            command=modal.destroy,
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
        close_btn.pack(side="right")
        
        # Get transaction data
        conn = get_connection()
        cursor = conn.cursor()
        
        # Get transaction info
        cursor.execute("""
            SELECT 
                transaction_id,
                date,
                time,
                sold_by,
                SUM(total_price) as total_amount,
                COUNT(*) as item_count
            FROM sales 
            WHERE transaction_id = ?
            GROUP BY transaction_id, date, time, sold_by
        """, (transaction_id,))
        
        transaction_info = cursor.fetchone()
        
        if transaction_info:
            # Transaction info section
            info_frame = create_dark_label_frame(modal, "📊 Transaction Information", self.theme)
            info_frame.pack(fill="x", padx=10, pady=5)
            
            info_content = create_dark_frame(info_frame, self.theme)
            info_content.pack(fill="x", padx=10, pady=10)
            
            # Create info rows
            self.create_info_row(info_content, "Transaction ID:", transaction_info[0], "#3b82f6")
            self.create_info_row(info_content, "Date:", transaction_info[1], "#10b981")
            self.create_info_row(info_content, "Time:", transaction_info[2], "#f59e0b")
            self.create_info_row(info_content, "Cashier:", transaction_info[3], "#8b5cf6")
            self.create_info_row(info_content, "Total Items:", str(transaction_info[5]), "#ef4444")
            self.create_info_row(info_content, "Total Amount:", f"₱{float(transaction_info[4]):.2f}", "#059669", True)
            
            # Get all items in the transaction
            cursor.execute("""
                SELECT 
                    product_name,
                    quantity,
                    price,
                    total_price
                FROM sales 
                WHERE transaction_id = ?
                ORDER BY id
            """, (transaction_id,))
            
            items = cursor.fetchall()
            
            # Items table section
            items_frame = create_dark_label_frame(modal, f"🛍️ Items Sold ({len(items)} items)", self.theme)
            items_frame.pack(fill="both", expand=True, padx=10, pady=5)
            
            # Create items table with scrollbars
            items_container = create_dark_frame(items_frame, self.theme)
            items_container.pack(fill="both", expand=True, padx=5, pady=5)
            
            # Items tree with scrollbars
            items_tree = create_styled_treeview(
                items_container,
                ("Product Name", "Quantity", "Price", "Total"),
                self.theme,
                height=15
            )
            
            # Add scrollbars
            items_scroll_y = ttk.Scrollbar(items_container, orient="vertical", command=items_tree.yview)
            items_scroll_x = ttk.Scrollbar(items_container, orient="horizontal", command=items_tree.xview)
            items_tree.configure(yscrollcommand=items_scroll_y.set, xscrollcommand=items_scroll_x.set)
            
            # Pack scrollbars and tree
            items_scroll_y.pack(side="right", fill="y")
            items_scroll_x.pack(side="bottom", fill="x")
            items_tree.pack(fill="both", expand=True, padx=(0, 10), pady=(0, 10))
            
            # Populate items
            for item in items:
                product_name, quantity, price, total_price = item
                items_tree.insert("", "end", values=(
                    product_name,
                    quantity,
                    f"₱{float(price):.2f}",
                    f"₱{float(total_price):.2f}"
                ))
            
            # Summary section
            summary_frame = create_dark_label_frame(modal, "📊 Summary", self.theme)
            summary_frame.pack(fill="x", padx=10, pady=5)
            
            summary_content = create_dark_frame(summary_frame, self.theme)
            summary_content.pack(fill="x", padx=10, pady=10)
            
            create_dark_label(
                summary_content,
                f"Total Items: {len(items)} | Total Amount: ₱{float(transaction_info[4]):.2f}",
                self.theme,
                font=("Poppins", 12, "bold"),
                fg="#10b981"
            ).pack()
            
        else:
            # Error message
            error_frame = create_dark_frame(modal, self.theme)
            error_frame.pack(fill="both", expand=True, padx=10, pady=10)
            
            create_dark_label(
                error_frame,
                "❌ Transaction not found",
                self.theme,
                font=("Poppins", 14, "bold"),
                fg="#ef4444"
            ).pack(expand=True)
        
        conn.close()

    def create_info_row(self, parent, label, value, color, is_bold=False):
        """Create a styled info row"""
        row_frame = create_dark_frame(parent, self.theme)
        row_frame.pack(fill="x", pady=2)
        
        font = ("Poppins", 11, "bold") if is_bold else ("Poppins", 11)
        
        create_dark_label(
            row_frame,
            label,
            self.theme,
            font=font,
            fg=color
        ).pack(side="left")
        
        create_dark_label(
            row_frame,
            value,
            self.theme,
            font=font,
            fg="white"
        ).pack(side="right")

    def refresh_data(self):
        """Refresh the current view"""
        if self.date_var.get() == datetime.now().strftime("%Y-%m-%d"):
            self.load_transactions_by_date()
        else:
            self.load_all_transactions()

    def export_csv(self):
        """Export transactions to CSV"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if filename:
            with open(filename, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(["Transaction ID", "Date", "Time", "Items", "Total", "Cashier"])
                for item in self.transactions_tree.get_children():
                    values = self.transactions_tree.item(item)['values']
                    writer.writerow(values)
            messagebox.showinfo("Success", f"Transactions exported to {filename}")

    def export_txt(self):
        """Export transactions to TXT"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if filename:
            with open(filename, 'w', encoding='utf-8') as file:
                file.write("TRANSACTION REPORT\n")
                file.write("=" * 50 + "\n\n")
                for item in self.transactions_tree.get_children():
                    values = self.transactions_tree.item(item)['values']
                    file.write(f"Transaction ID: {values[0]}\n")
                    file.write(f"Date: {values[1]}\n")
                    file.write(f"Time: {values[2]}\n")
                    file.write(f"Items: {values[3]}\n")
                    file.write(f"Total: {values[4]}\n")
                    file.write(f"Cashier: {values[5]}\n")
                    file.write("-" * 30 + "\n")
            messagebox.showinfo("Success", f"Transactions exported to {filename}")
