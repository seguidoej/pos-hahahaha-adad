import tkinter as tk
from db import get_connection
from optimizer import (
    DB,
    run_in_thread,
    safe_call,
    clear_frame,
    load_image,
    check_low_stock
)


class NotificationBell(tk.Frame):
    def __init__(self, master, theme):
        super().__init__(master, bg=theme["bg"])
        self.theme = theme
        self.notifications = []
        self.popup = None

        self.bell_btn = tk.Label(self, text="🔔", font=("Arial", 18), bg=self.theme["bg"], fg=self.theme["fg"], cursor="hand2")
        self.bell_btn.pack()
        self.bell_btn.bind("<Button-1>", self.toggle_popup)

        self.dot = tk.Canvas(self, width=10, height=10, bg=self.theme["bg"], highlightthickness=0)
        self.dot.place_forget()

        self.refresh()

    def refresh(self):
        self.notifications = self._fetch_notifications()
        if self.notifications:
            self.dot.place(relx=1, rely=0, anchor="ne")
            self.dot.delete("all")
            self.dot.create_oval(2, 2, 8, 8, fill="red", outline="")
        else:
            self.dot.place_forget()

        if self.popup and self.popup.winfo_exists():
            self._build_popup_contents()

    def toggle_popup(self, event=None):
        if self.popup and self.popup.winfo_exists():
            self.popup.destroy()
            return

        self.popup = tk.Toplevel(self)
        self.popup.overrideredirect(True)
        self.popup.configure(bg=self.theme["bg"], bd=1, relief="solid")

        x = self.winfo_rootx()
        y = self.winfo_rooty() + self.winfo_height()

        # Adjust size based on number of notifications (max 6 visible)
        visible_rows = min(6, len(self.notifications) or 1)
        height = 90 + (visible_rows * 28)

        self.popup.geometry(f"260x{height}+{x - 180}+{y + 4}")
        self._build_popup_contents()

    def _build_popup_contents(self):
        for w in self.popup.winfo_children():
            w.destroy()

        header = tk.Frame(self.popup, bg=self.theme["bg"])
        header.pack(fill="x", padx=8, pady=(6, 0))

        tk.Label(header, text="🔔 Notifications", bg=self.theme["bg"], fg=self.theme["fg"],
                 font=("Poppins", 11, "bold")).pack(side="left")

        # Separator
        tk.Frame(self.popup, bg=self.theme["fg"], height=1).pack(fill="x", padx=8, pady=(4, 6))

        content_frame = tk.Frame(self.popup, bg=self.theme["bg"])
        content_frame.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        canvas = tk.Canvas(content_frame, bg=self.theme["bg"], highlightthickness=0)
        scrollbar = tk.Scrollbar(content_frame, orient="vertical", command=canvas.yview)
        scrollable = tk.Frame(canvas, bg=self.theme["bg"])

        scrollable.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Table header + refresh left aligned with it
        header_row = tk.Frame(scrollable, bg=self.theme["bg"])
        tk.Label(header_row, text="Product", font=("Poppins", 9, "bold"),
                 bg=self.theme["bg"], fg="white", width=15, anchor="w").pack(side="left")
        tk.Label(header_row, text="Stock", font=("Poppins", 9, "bold"),
                 bg=self.theme["bg"], fg="white", width=6, anchor="e").pack(side="left")

        # Refresh button beside headers (levelled)
        refresh_btn = tk.Label(header_row, text="🔄", bg=self.theme["bg"], fg="white",
                               font=("Poppins", 9, "bold"), cursor="hand2")
        refresh_btn.pack(side="right", padx=(10, 0))
        refresh_btn.bind("<Button-1>", lambda e: self.refresh())

        header_row.pack(fill="x", pady=(0, 4))

        # Notifications content
        if not self.notifications:
            tk.Label(scrollable, text="✅ No new notifications", bg=self.theme["bg"],
                     fg=self.theme["fg"], font=("Poppins", 9)).pack(pady=6, anchor="w")
        else:
            for name, stock in self.notifications:
                row = tk.Frame(scrollable, bg=self.theme["bg"])
                tk.Label(row, text=name, font=("Poppins", 9),
                         bg=self.theme["bg"], fg="white", width=15, anchor="w").pack(side="left")
                tk.Label(row, text=str(stock), font=("Poppins", 9, "bold"),
                         bg=self.theme["bg"], fg="red", width=6, anchor="e").pack(side="left")
                row.pack(fill="x", pady=1)

    def _fetch_notifications(self):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT name, stock FROM products WHERE stock <= 10")
        rows = cur.fetchall()
        conn.close()
        return rows
