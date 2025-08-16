import tkinter as tk
from tkinter import messagebox, simpledialog
import os
import socket

from config import APP_NAME, USE_DARK_MODE, LIGHT_THEME, DARK_THEME
from db import init_db
from auth import LoginWindow
from inventory import InventoryTab
from sales import SalesTab
from reports import ReportsTab
from settings_tab import SettingsTab
from dashboard_tab import DashboardTab
from customers_tab import CustomersTab
from best_sellers_tab import BestSellersTab
from sales_chart_tab import SalesChartTab
from returns import ReturnTab
from admin_returns_tab import AdminReturnsTab
from backup_tab import BackupTab
from receipts_tab import ReceiptsTab
from notes_tab import NotesTab
from import_tab import ImportTab
from sidebar import Sidebar
from notifications import NotificationBell
from optimizer import (
    DB,
    run_in_thread,  
    safe_call,
    clear_frame,
    load_image,
    check_low_stock
)

from license import check_license_gui, load_cache  # ✅ Added load_cache

# ✅ Initialize DB
init_db()

class BikeShopApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.geometry("1280x720")
        self.minsize(1200, 700)  # Set minimum window size to ensure buttons are visible
        self.resizable(True, True)

        self.current_user = None
        self.theme = DARK_THEME if USE_DARK_MODE else LIGHT_THEME
        self.fullscreen_mode = False
        self.sidebar = None
        self.topbar = None

        # Apply basic styling
        self.configure(bg=self.theme["bg"])

        self.container = tk.Frame(self, bg=self.theme["bg"])
        self.container.pack(fill="both", expand=True)

        self.sidebar = None
        self.tab_frame = None
        self.user_label = None
        self.notification_bell = None

        self.withdraw()  # Hide while checking license

        # ✅ Check license before proceeding
        if not self.run_license_checker():
            self.destroy()
            return

        LoginWindow(self)

    def run_license_checker(self):
        # ✅ Check if local cache is already valid
        cache = load_cache()
        if cache:
            print("🔐 Found cached license. Verifying...")
            is_valid, _ = check_license_gui()
            if is_valid:
                print("✅ Cached license is valid. Skipping prompt.")
                return True
            else:
                print("❌ Cache invalid. Falling back to manual entry.")

        # ❗ Prompt for license key only if no valid cache
        license_key = simpledialog.askstring(
            "License Activation - NegosyoSoft",
            "🔐 Please enter your license key to continue:",
            parent=self
        )
        if license_key is None:
            return False
        return self.show_loading_popup(license_key.strip())

    def show_loading_popup(self, license_key):
        popup = tk.Toplevel(self)
        popup.title("🔄 Verifying License")
        popup.geometry("300x200")
        popup.configure(bg="#1e1e1e")
        popup.resizable(False, False)
        popup.grab_set()

        label_status = tk.Label(popup, text="Connecting to Internet...", fg="white", bg="#1e1e1e", font=("Poppins", 10))
        label_status.pack(pady=20)

        canvas = tk.Canvas(popup, width=60, height=60, bg="#1e1e1e", highlightthickness=0)
        canvas.pack()
        arc = canvas.create_arc((10, 10, 50, 50), start=0, extent=30, style="arc", outline="#00f0ff", width=4)

        result = {"valid": False}
        angle = [0]

        def animate():
            angle[0] = (angle[0] + 8) % 360
            canvas.itemconfig(arc, start=angle[0])
            popup.after(50, animate)

        def check_network():
            try:
                socket.create_connection(("8.8.8.8", 53), timeout=2)
                return True
            except:
                return False

        def verify_step_1():
            if not check_network():
                label_status.config(text="🌐 Network ERROR. Please connect to internet.")
                popup.after(3000, popup.destroy)
                return
            label_status.config(text="🔌 Connecting to database...")
            popup.after(1500, verify_step_2)

        def verify_step_2():
            label_status.config(text="🧠 Verifying license...")
            popup.after(1500, verify_license)

        def verify_license():
            try:
                is_valid, _ = check_license_gui(license_key)
            except:
                is_valid = False

            if is_valid:
                result["valid"] = True
                popup.destroy()
            else:
                messagebox.showerror("❌ Invalid License", "License is invalid, expired, or already used.")
                popup.destroy()

        popup.after(200, animate)
        popup.after(1000, verify_step_1)
        self.wait_window(popup)
        return result["valid"]

    def create_ui(self, nav_commands):
        for widget in self.container.winfo_children():
            widget.destroy()

        self.sidebar = Sidebar(self.container, self.theme, nav_commands)
        self.sidebar.pack(side="left", fill="y")

        self.topbar = tk.Frame(self.container, bg=self.theme["bg"], height=60)
        self.topbar.pack(side="top", fill="x", padx=10, pady=5)

        logo_label = tk.Label(
            self.topbar,
            text=APP_NAME,
            fg=self.theme["fg"],
            bg=self.theme["bg"],
            font=("Poppins", 16, "bold")
        )
        logo_label.pack(side="left", padx=20)

        self.notification_bell = NotificationBell(self.topbar, self.theme)
        self.notification_bell.pack(side="right", padx=10)

        self.user_label = tk.Label(
            self.topbar,
            text="",
            bg=self.theme["bg"],
            fg=self.theme["fg"],
            font=("Poppins", 10, "italic")
        )
        self.user_label.pack(side="right", padx=10)

        self.tab_frame = tk.Frame(self.container, bg=self.theme["bg"])
        self.tab_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.add_watermark()

    def add_watermark(self):
        self.watermark_label = tk.Label(
            self,
            text="SaanmanPh | Contact Person: Mae Antonio | OWNED BY: NEGOSYOSOFT",
            fg="#888",
            bg=self.theme["bg"],
            font=("Poppins", 9, "bold")
        )
        self.watermark_label.place(relx=1.0, rely=1.0, anchor="se", x=-10, y=-5)

    def login_success(self, user):
        self.current_user = user
        role = user['role']

        if role == "Cashier":
            nav_commands = {
                "dashboard": self.show_dashboard,
                "inventory": self.show_inventory,
                "sell": self.show_sales,
                "services": self.show_services,
                "receipts": self.show_receipts,
                "logout": self.logout
            }
        else:
            nav_commands = {
                "dashboard": self.show_dashboard,
                "inventory": self.show_inventory,
                "sell": self.show_sales,
                "reports": self.show_reports,
                "sales_chart": self.show_sales_chart,
                "customers": self.show_customers,
                "bestsellers": self.show_bestsellers,
                "services": self.show_admin_returns,
                "backup": self.show_backup,
                "receipts": self.show_receipts,
                "notes": self.show_notes,
                "import": self.show_import,
                "settings": self.show_settings,
                "logout": self.logout
            }

        self.create_ui(nav_commands)
        self.user_label.config(text=f"Logged in as: {user['username']} ({role})")
        self.deiconify()

        if self.notification_bell:
            self.notification_bell.refresh()

        self.show_dashboard()
        
        # Add F11 fullscreen binding for cashiers
        if role == "Cashier":
            self.bind("<F11>", self.toggle_fullscreen)
            
        # Bind window resize event to ensure proper layout
        self.bind("<Configure>", self.on_window_resize)

    def toggle_fullscreen(self, event=None):
        """Toggle fullscreen mode for POS tab (cashiers only)"""
        if not self.current_user or self.current_user.get("role", "").lower() != "cashier":
            return
        
        # Only allow fullscreen when on POS tab
        current_tab = self.tab_frame.winfo_children()
        if not current_tab or not hasattr(current_tab[0], '__class__') or current_tab[0].__class__.__name__ != 'SalesTab':
            return
        
        self.fullscreen_mode = not self.fullscreen_mode
        
        if self.fullscreen_mode:
            # Enter fullscreen mode
            self.sidebar.pack_forget()
            self.topbar.pack_forget()
            self.watermark_label.place_forget()
            
            # Expand tab frame to fill entire window
            self.tab_frame.pack(fill="both", expand=True, padx=0, pady=0)
            
            # Show fullscreen indicator
            self.show_fullscreen_indicator()
        else:
            # Exit fullscreen mode - Force proper layout restoration
            self.exit_fullscreen_mode()

    def exit_fullscreen_mode(self):
        """Properly exit fullscreen mode and restore normal layout"""
        # First, ensure we're not in fullscreen mode
        self.fullscreen_mode = False
        
        # Clear any existing layout
        self.sidebar.pack_forget()
        self.topbar.pack_forget()
        self.tab_frame.pack_forget()
        
        # Force update to clear any layout issues
        self.update_idletasks()
        
        # Restore normal layout step by step
        # 1. Restore sidebar
        self.sidebar.pack(side="left", fill="y")
        
        # 2. Restore topbar
        self.topbar.pack(side="top", fill="x", padx=10, pady=5)
        
        # 3. Restore tab frame with proper padding
        self.tab_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # 4. Restore watermark
        self.add_watermark()
        
        # 5. Hide fullscreen indicator
        self.hide_fullscreen_indicator()
        
        # Force another update to ensure everything is properly positioned
        self.update_idletasks()
        
        # Additional safety check - ensure sidebar is visible
        if not self.sidebar.winfo_ismapped():
            self.sidebar.pack(side="left", fill="y")
        if not self.topbar.winfo_ismapped():
            self.topbar.pack(side="top", fill="x", padx=10, pady=5)

    def on_window_resize(self, event=None):
        """Handle window resize events to ensure proper layout"""
        # Only handle if this is a window resize (not widget resize)
        if event and event.widget == self:
            # If not in fullscreen mode, ensure sidebar and topbar are visible
            if not self.fullscreen_mode:
                if not self.sidebar.winfo_ismapped():
                    self.sidebar.pack(side="left", fill="y")
                if not self.topbar.winfo_ismapped():
                    self.topbar.pack(side="top", fill="x", padx=10, pady=5)

    def show_fullscreen_indicator(self):
        """Show fullscreen indicator"""
        if hasattr(self, 'fullscreen_indicator'):
            self.fullscreen_indicator.destroy()
        
        self.fullscreen_indicator = tk.Label(
            self,
            text="🔍 FULLSCREEN MODE - Press F11 to exit",
            fg="#10b981",
            bg=self.theme["bg"],
            font=("Poppins", 10, "bold")
        )
        self.fullscreen_indicator.place(relx=0.5, rely=0.02, anchor="n")

    def hide_fullscreen_indicator(self):
        """Hide fullscreen indicator"""
        if hasattr(self, 'fullscreen_indicator'):
            self.fullscreen_indicator.destroy()

    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.destroy()
            os.system(f'python "{__file__}"')

    def show_tab(self, tab_class):
        # Exit fullscreen mode if switching away from POS tab
        if self.fullscreen_mode and tab_class.__name__ != 'SalesTab':
            self.exit_fullscreen_mode()
        
        for widget in self.tab_frame.winfo_children():
            widget.destroy()
        tab = tab_class(self.tab_frame, self.current_user, self.theme)
        tab.pack(fill="both", expand=True)

    def show_dashboard(self): self.show_tab(DashboardTab)
    def show_inventory(self): self.show_tab(InventoryTab)
    def show_sales(self): self.show_tab(SalesTab)
    def show_reports(self): self.show_tab(ReportsTab)
    def show_sales_chart(self): self.show_tab(SalesChartTab)
    def show_customers(self): self.show_tab(CustomersTab)
    def show_bestsellers(self): self.show_tab(BestSellersTab)
    def show_services(self): self.show_tab(ReturnTab)
    def show_admin_returns(self): self.show_tab(AdminReturnsTab)
    def show_backup(self): self.show_tab(BackupTab)
    def show_receipts(self): self.show_tab(ReceiptsTab)
    def show_notes(self): self.show_tab(NotesTab)
    def show_import(self): self.show_tab(ImportTab)
    def show_settings(self): self.show_tab(SettingsTab)

# ✅ Start the app
if __name__ == "__main__":
    app = BikeShopApp()
    app.mainloop()
