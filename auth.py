import tkinter as tk
from tkinter import messagebox, ttk
import time
import threading
import os
import sys
from PIL import Image, ImageTk, ImageDraw

from db import get_connection, log_action

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


class LoginWindow(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.title("POS Login")
        self.configure(bg="#1e1e2e")
        self.geometry("500x500")
        self.resizable(False, False)

        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - 250
        y = (self.winfo_screenheight() // 2) - 250
        self.geometry(f"500x500+{x}+{y}")

        self.username_var = tk.StringVar()
        self.password_var = tk.StringVar()

        outer_box = tk.Frame(self, bg="#1e1e2e")
        outer_box.place(relx=0.5, rely=0.5, anchor="center")

        # 🔽 Load and display banner image with rounded corners
        try:
            banner_path = resource_path("logo.png")
            banner_img = Image.open(banner_path).convert("RGBA")
            banner_img = banner_img.resize((320, 120), Image.LANCZOS)

            radius = 20
            mask = Image.new("L", banner_img.size, 0)
            draw = ImageDraw.Draw(mask)
            draw.rounded_rectangle([(0, 0), banner_img.size], radius=radius, fill=255)

            rounded_banner = Image.new("RGBA", banner_img.size)
            rounded_banner.paste(banner_img, (0, 0), mask=mask)

            self.banner = ImageTk.PhotoImage(rounded_banner)
            banner_label = tk.Label(outer_box, image=self.banner, bg="#1e1e2e")
            banner_label.pack(pady=(5, 10))
        except Exception as e:
            print(f"❌ Banner failed to load:", e)
            tk.Label(outer_box, text="SAANMAN PH POS", font=("Poppins", 16, "bold"),
                     fg="white", bg="#1e1e2e").pack(pady=(20, 10))

        # Login Form
        self.form = tk.Frame(outer_box, bg="#1e1e2e")
        self.form.pack(pady=10)

        tk.Label(self.form, text="👤 Username", font=("Poppins", 10),
                 bg="#1e1e2e", fg="white", anchor="w").pack(anchor="w")
        username_entry = tk.Entry(self.form, textvariable=self.username_var, font=("Poppins", 11), width=30, bg="#3a3a3a", fg="white", insertbackground="white")
        username_entry.pack(ipady=6, pady=(5, 15))

        tk.Label(self.form, text="🔒 Password", font=("Poppins", 10),
                 bg="#1e1e2e", fg="white", anchor="w").pack(anchor="w")
        self.password_entry = tk.Entry(self.form, textvariable=self.password_var, show="*", font=("Poppins", 11), width=30, bg="#3a3a3a", fg="white", insertbackground="white")
        self.password_entry.pack(ipady=6, pady=(5, 15))

        self.show_pass_var = tk.BooleanVar()
        show_pass_check = tk.Checkbutton(
            self.form,
            text="Show Password",
            variable=self.show_pass_var,
            command=self.toggle_password,
            bg="#1e1e2e",
            fg="white",
            font=("Poppins", 9),
            activebackground="#1e1e2e",
            activeforeground="white",
            selectcolor="#1e1e2e"
        )
        show_pass_check.pack(anchor="w", pady=(0, 20))

        username_entry.bind("<Return>", lambda e: self.login())
        self.password_entry.bind("<Return>", lambda e: self.login())

        self.login_btn = tk.Label(
            outer_box,
            text="🔐 LOGIN",
            font=("Poppins", 12, "bold"),
            bg="#007bff",
            fg="white",
            cursor="hand2",
            padx=20,
            pady=10
        )
        self.login_btn.pack(pady=10)
        self.login_btn.bind("<Button-1>", lambda e: self.login())

        # Footer
        footer_frame = tk.Frame(outer_box, bg="#1e1e2e")
        footer_frame.pack(pady=(20, 10))
        
        tk.Label(footer_frame, text="SaanmanPh", font=("Poppins", 10, "bold"),
                 bg="#1e1e2e", fg="white").pack()
        tk.Label(footer_frame, text="Contact Person: Mae Antonio", font=("Poppins", 9),
                 bg="#1e1e2e", fg="#cccccc").pack()
        tk.Label(footer_frame, text="OWNED BY: NEGOSYOSOFT", font=("Poppins", 9, "bold"),
                 bg="#1e1e2e", fg="#007bff").pack()

        # Check if first time setup
        self.check_first_time()

        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.grab_set()

    def toggle_password(self):
        if self.show_pass_var.get():
            self.password_entry.config(show="")
        else:
            self.password_entry.config(show="*")

    def check_first_time(self):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM users")
        count = cursor.fetchone()[0]
        conn.close()

        if count == 0:
            self.create_admin()

    def create_admin(self):
        def save_admin():
            username = admin_user_var.get().strip()
            password = admin_pw_var.get().strip()

            if not username or not password:
                messagebox.showerror("Error", "Please fill all fields")
                return

            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO users (username, password, role, created_at)
                VALUES (?, ?, ?, datetime('now'))
            """, (username, password, "Admin"))
            conn.commit()
            conn.close()

            messagebox.showinfo("Success", "Admin account created!")
            admin_win.destroy()

        admin_win = tk.Toplevel(self)
        admin_win.title("Create Admin Account")
        admin_win.geometry("400x300")
        admin_win.configure(bg="#1e1e2e")
        admin_win.resizable(False, False)
        admin_win.grab_set()

        admin_win.update_idletasks()
        x = (admin_win.winfo_screenwidth() // 2) - 200
        y = (admin_win.winfo_screenheight() // 2) - 150
        admin_win.geometry(f"400x300+{x}+{y}")

        tk.Label(admin_win, text="👑 Create Admin Account", font=("Poppins", 14, "bold"),
                bg="#1e1e2e", fg="white").pack(pady=20)

        form = tk.Frame(admin_win, bg="#1e1e2e")
        form.pack(pady=10)

        tk.Label(form, text="Username:", font=("Poppins", 10), bg="#1e1e2e", fg="white").pack(anchor="w")
        admin_user_var = tk.StringVar()
        tk.Entry(form, textvariable=admin_user_var, font=("Poppins", 11), width=30, bg="#3a3a3a", fg="white", insertbackground="white").pack(ipady=6, pady=(5, 15))

        tk.Label(form, text="Password:", font=("Poppins", 10), bg="#1e1e2e", fg="white").pack(anchor="w")
        admin_pw_var = tk.StringVar()
        tk.Entry(form, textvariable=admin_pw_var, show="*", font=("Poppins", 11), width=30, bg="#3a3a3a", fg="white", insertbackground="white").pack(ipady=6, pady=(5, 15))

        tk.Button(form, text="💾 Create Admin", command=save_admin, bg="#28a745", fg="white", font=("Poppins", 11, "bold"), padx=20, pady=8).pack(pady=10)

    def login(self):
        username = self.username_var.get().strip()
        password = self.password_var.get().strip()

        if not username or not password:
            self.show_dark_error("Error", "Please enter username and password")
            return

        self.animate_login(username, password)

    def animate_login(self, username, password):
        def run_auth():
            try:
                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, password))
                user = cursor.fetchone()
                conn.close()

                if user:
                    user_data = {
                        'id': user[0],
                        'username': user[1],
                        'role': user[3]
                    }
                    log_action(user_data['username'], "Login", "User logged in successfully")
                    self.master.after(0, lambda: self.master.login_success(user_data))
                    self.master.after(0, self.destroy)
                else:
                    self.master.after(0, lambda: self.show_dark_error("Login Failed", "Invalid username or password"))
                    self.master.after(0, lambda: self.password_entry.focus())

            except Exception as e:
                self.master.after(0, lambda: self.show_dark_error("Error", f"Database error: {str(e)}"))

        # Show loading animation
        self.login_btn.config(text="🔄 Logging in...", bg="#ffc107", fg="black")
        self.update()

        # Run authentication in separate thread
        auth_thread = threading.Thread(target=run_auth)
        auth_thread.daemon = True
        auth_thread.start()

    def show_dark_error(self, title, message):
        error_win = tk.Toplevel(self)
        error_win.title(title)
        error_win.geometry("400x200")
        error_win.configure(bg="#1e1e2e")
        error_win.resizable(False, False)
        error_win.grab_set()

        error_win.update_idletasks()
        x = (error_win.winfo_screenwidth() // 2) - 200
        y = (error_win.winfo_screenheight() // 2) - 100
        error_win.geometry(f"400x200+{x}+{y}")

        tk.Label(error_win, text="❌ " + title, font=("Poppins", 14, "bold"),
                bg="#1e1e2e", fg="#dc3545").pack(pady=20)

        tk.Label(error_win, text=message, font=("Poppins", 11),
                bg="#1e1e2e", fg="white", wraplength=350).pack(pady=10)

        tk.Button(error_win, text="OK", command=error_win.destroy,
                 bg="#007bff", fg="white", font=("Poppins", 11, "bold"), padx=20, pady=8).pack(pady=20)

    def on_close(self):
        self.master.destroy()
