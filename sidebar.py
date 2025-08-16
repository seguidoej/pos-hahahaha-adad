import tkinter as tk
import threading
from optimizer import (
    DB,
    run_in_thread,
    safe_call,
    clear_frame,
    load_image,
    check_low_stock
)

class Sidebar(tk.Frame):
    def __init__(self, master, theme, nav_commands):
        super().__init__(master, bg=theme["bg"])
        self.theme = theme
        self.nav_commands = nav_commands
        self.configure(width=200, relief="flat", bd=0, highlightthickness=0)
        self.build_sidebar()

    def build_sidebar(self):
        self.gradient = tk.Canvas(self, width=200, height=1000, highlightthickness=0, bg=self.theme["bg"])
        self.gradient.pack(fill="both", expand=True)
        self.create_gradient(self.gradient)

        # All sidebar buttons and their corresponding nav_command keys
        all_buttons = [
            ("📈  Dashboard", "dashboard"),
            ("📦  Inventory", "inventory"),
            ("💰  POS", "sell"),
            ("📊  Reports", "reports"),
            ("📊  Sales Chart", "sales_chart"),
            ("📇  Customers", "customers"),
            ("📌  Best Sellers", "bestsellers"),
            ("🔁  Return", "services"),
            ("📥  Backup", "backup"),
            ("🧾  Receipts", "receipts"),
            ("📝  Notes", "notes"),
            ("📂  Import", "import"),
            ("⚙️  Settings", "settings")
        ]

        self.sidebar_buttons = []

        for label, key in all_buttons:
            command = self.nav_commands.get(key)
            if command:
                frame = tk.Frame(self.gradient, bg="#2c2f48")
                frame.pack(fill="x", pady=4, padx=5)

                btn = tk.Label(
                    frame,
                    text=label,
                    bg="#2c2f48",
                    fg="white",
                    font=("Poppins", 12, "bold"),
                    padx=20,
                    pady=12,
                    anchor="w",
                    cursor="hand2",
                    relief="flat",
                    bd=0
                )
                btn.pack(fill="x", expand=True)
                btn.bind("<Enter>", lambda e, b=btn: self.animate_hover(b, entering=True))
                btn.bind("<Leave>", lambda e, b=btn: self.animate_hover(b, entering=False))
                btn.bind("<Button-1>", lambda e, cmd=command: cmd())

                self.sidebar_buttons.append(btn)

        # Logout button
        logout_frame = tk.Frame(self.gradient, bg="#2c2f48")
        logout_frame.pack(side="bottom", fill="x", pady=10, padx=5)
        logout = tk.Label(
            logout_frame,
            text="🔓  Logout",
            bg="#2c2f48",
            fg="white",
            font=("Poppins", 12, "bold"),
            padx=20,
            pady=12,
            anchor="w",
            cursor="hand2",
            relief="flat",
            bd=0
        )
        logout.pack(fill="x", expand=True)
        logout.bind("<Enter>", lambda e: self.animate_hover(logout, entering=True))
        logout.bind("<Leave>", lambda e: self.animate_hover(logout, entering=False))
        logout.bind("<Button-1>", lambda e: self.nav_commands["logout"]())

    def create_gradient(self, canvas):
        steps = 100
        for i in range(steps):
            r = int(44 + (75 - 44) * (i / steps))
            g = int(47 + (0 - 47) * (i / steps))
            b = int(72 + (130 - 72) * (i / steps))
            color = f"#{r:02x}{g:02x}{b:02x}"
            canvas.create_rectangle(0, i * 10, 200, (i + 1) * 10, outline="", fill=color)

    def animate_hover(self, widget, entering=True):
        def step():
            current_color = widget.cget("bg")
            target_color = "#41456a" if entering else "#2c2f48"
            widget.config(bg=target_color)
        threading.Thread(target=step).start()
