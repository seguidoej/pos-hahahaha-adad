import tkinter as tk
from tkinter import messagebox, simpledialog, filedialog, ttk
import os
import shutil
import json
from datetime import datetime
from db import get_connection, log_action, DB_FILE
from config import ROLES

SETTINGS_FILE = "printer_settings.json"

class SettingsTab(tk.Frame):
    def __init__(self, parent, user, theme):
        super().__init__(parent, bg=theme["bg"])
        self.user = user
        self.theme = theme
        self.create_widgets()

    def create_widgets(self):
        # Create a scrollable main container
        main_canvas = tk.Canvas(self, bg=self.theme["bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=main_canvas.yview)
        scrollable_frame = tk.Frame(main_canvas, bg=self.theme["bg"])

        scrollable_frame.bind(
            "<Configure>",
            lambda e: main_canvas.configure(scrollregion=main_canvas.bbox("all"))
        )

        main_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        main_canvas.configure(yscrollcommand=scrollbar.set)

        # Pack the scrollable components
        main_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Store canvas reference for cleanup
        self.main_canvas = main_canvas
        
        # Bind mouse wheel scrolling with proper error handling
        def _on_mousewheel(event):
            try:
                if self.main_canvas and self.main_canvas.winfo_exists():
                    self.main_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
            except tk.TclError:
                # Canvas has been destroyed, ignore the event
                pass
        
        def _on_enter(event):
            try:
                if self.main_canvas and self.main_canvas.winfo_exists():
                    self.main_canvas.bind_all("<MouseWheel>", _on_mousewheel)
            except tk.TclError:
                pass
        
        def _on_leave(event):
            try:
                if self.main_canvas and self.main_canvas.winfo_exists():
                    self.main_canvas.unbind_all("<MouseWheel>")
            except tk.TclError:
                pass
        
        # Bind events with error handling
        try:
            main_canvas.bind("<Enter>", _on_enter)
            main_canvas.bind("<Leave>", _on_leave)
        except tk.TclError:
            pass

        outer_frame = tk.Frame(scrollable_frame, bg=self.theme["bg"])
        outer_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Left side
        left_frame = tk.Frame(outer_frame, bg=self.theme["bg"])
        left_frame.pack(side="left", fill="y", padx=(0, 20))

        # Right side
        right_frame = tk.Frame(outer_frame, bg=self.theme["bg"])
        right_frame.pack(side="right", fill="both", expand=True)

        # Title
        tk.Label(left_frame, text="⚙️ Settings", font=("Poppins", 16, "bold"),
                 bg=self.theme["bg"], fg=self.theme["fg"]).pack(pady=15)

        self.create_password_section(left_frame)
        self.create_username_section(left_frame)
        self.create_printer_section(left_frame)
        self.create_backup_section(left_frame)
        
        # Add reset system section for admin only
        if self.user.get("role", "").lower() == "admin":
            self.create_reset_system_section(left_frame)

        if self.user.get("role", "").lower() == "admin":
            self.create_user_accounts_section(right_frame)
        
        # Bind window resize event to update scroll region
        def on_resize(event):
            try:
                if self.main_canvas and self.main_canvas.winfo_exists():
                    self.main_canvas.configure(scrollregion=self.main_canvas.bbox("all"))
            except tk.TclError:
                pass
        
        self.bind("<Configure>", on_resize)
        
        # Bind destroy event to cleanup
        self.bind("<Destroy>", self.cleanup_events)

    def cleanup_events(self, event=None):
        """Clean up event bindings when tab is destroyed"""
        try:
            if hasattr(self, 'main_canvas') and self.main_canvas and self.main_canvas.winfo_exists():
                self.main_canvas.unbind_all("<MouseWheel>")
        except tk.TclError:
            pass

    def create_password_section(self, parent):
        pw_frame = tk.LabelFrame(parent, text="Change Password", bg=self.theme["bg"], fg=self.theme["fg"], font=("Poppins", 11, "bold"))
        pw_frame.pack(padx=10, pady=5, fill="x")

        tk.Label(pw_frame, text="New Password:", bg=self.theme["bg"], fg=self.theme["fg"], font=("Poppins", 10)).grid(row=0, column=0, padx=10, pady=8, sticky="w")
        self.new_pw_var = tk.StringVar()
        tk.Entry(pw_frame, textvariable=self.new_pw_var, show="*", font=("Poppins", 10), bg="#3a3a3a", fg="white", insertbackground="white").grid(row=0, column=1, padx=5, pady=5)
        tk.Button(pw_frame, text="🔒 Update", bg="#28a745", fg="white", font=("Poppins", 10, "bold"), command=self.change_password).grid(row=0, column=2, padx=10, pady=5)

    def create_username_section(self, parent):
        uname_frame = tk.LabelFrame(parent, text="Edit Username", bg=self.theme["bg"], fg=self.theme["fg"], font=("Poppins", 11, "bold"))
        uname_frame.pack(padx=10, pady=5, fill="x")

        tk.Label(uname_frame, text="New Username:", bg=self.theme["bg"], fg=self.theme["fg"], font=("Poppins", 10)).grid(row=0, column=0, padx=10, pady=8, sticky="w")
        self.new_uname_var = tk.StringVar()
        tk.Entry(uname_frame, textvariable=self.new_uname_var, font=("Poppins", 10), bg="#3a3a3a", fg="white", insertbackground="white").grid(row=0, column=1, padx=5, pady=5)
        tk.Button(uname_frame, text="✏️ Update", bg="#007bff", fg="white", font=("Poppins", 10, "bold"), command=self.change_username).grid(row=0, column=2, padx=10, pady=5)

    def create_printer_section(self, parent):
        p_frame = tk.LabelFrame(parent, text="Printer Settings", bg=self.theme["bg"], fg=self.theme["fg"], font=("Poppins", 11, "bold"))
        p_frame.pack(padx=10, pady=5, fill="x")

        self.size_var = tk.StringVar(value="58mm")
        self.font_var = tk.StringVar(value="Large")
        self.name_var = tk.StringVar(value="NEGOSYOSOFT")
        self.addr_var = tk.StringVar(value="CARMEN DDN")
        self.contact_var = tk.StringVar(value="09770989465")

        # Load saved settings if exists
        if os.path.exists(SETTINGS_FILE):
            try:
                with open(SETTINGS_FILE, 'r') as f:
                    data = json.load(f)
                    self.size_var.set(data.get("size", "58mm"))
                    self.font_var.set(data.get("font", "Large"))
                    self.name_var.set(data.get("name", "NEGOSYOSOFT"))
                    self.addr_var.set(data.get("address", "CARMEN DDN"))
                    self.contact_var.set(data.get("contact", "09770989465"))
            except:
                pass

        tk.Label(p_frame, text="Printer Size:", font=("Poppins", 10), bg=self.theme["bg"], fg=self.theme["fg"]).grid(row=0, column=0, sticky="w", padx=10, pady=5)
        ttk.Combobox(p_frame, textvariable=self.size_var, values=["58mm", "80mm"], state="readonly").grid(row=0, column=1, pady=5, padx=5)

        tk.Label(p_frame, text="Font Size:", font=("Poppins", 10), bg=self.theme["bg"], fg=self.theme["fg"]).grid(row=1, column=0, sticky="w", padx=10, pady=5)
        ttk.Combobox(p_frame, textvariable=self.font_var, values=["Small", "Medium", "Large"], state="readonly").grid(row=1, column=1, pady=5, padx=5)

        tk.Label(p_frame, text="Business Name:", font=("Poppins", 10), bg=self.theme["bg"], fg=self.theme["fg"]).grid(row=2, column=0, sticky="w", padx=10, pady=5)
        tk.Entry(p_frame, textvariable=self.name_var, bg="#3a3a3a", fg="white", insertbackground="white").grid(row=2, column=1, pady=5, padx=5)

        tk.Label(p_frame, text="Address:", font=("Poppins", 10), bg=self.theme["bg"], fg=self.theme["fg"]).grid(row=3, column=0, sticky="w", padx=10, pady=5)
        tk.Entry(p_frame, textvariable=self.addr_var, bg="#3a3a3a", fg="white", insertbackground="white").grid(row=3, column=1, pady=5, padx=5)

        tk.Label(p_frame, text="Contact Number:", font=("Poppins", 10), bg=self.theme["bg"], fg=self.theme["fg"]).grid(row=4, column=0, sticky="w", padx=10, pady=5)
        tk.Entry(p_frame, textvariable=self.contact_var, bg="#3a3a3a", fg="white", insertbackground="white").grid(row=4, column=1, pady=5, padx=5)

        tk.Button(p_frame, text="💾 Save Printer Settings", bg="#6f42c1", fg="white", font=("Poppins", 10, "bold"),
                  command=self.save_printer_settings).grid(row=5, columnspan=2, pady=10)

    def save_printer_settings(self):
        settings = {
            "size": self.size_var.get(),
            "font": self.font_var.get(),
            "name": self.name_var.get(),
            "address": self.addr_var.get(),
            "contact": self.contact_var.get()
        }
        try:
            with open(SETTINGS_FILE, 'w') as f:
                json.dump(settings, f, indent=2)
            messagebox.showinfo("Success", "Printer settings saved successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save settings: {e}")

    def create_backup_section(self, parent):
        tk.Button(parent, text="📁 Backup Database", bg="#17a2b8", fg="white", font=("Poppins", 11, "bold"),
                  command=self.backup_database, padx=20, pady=10).pack(padx=10, pady=5, fill="x")

    def create_reset_system_section(self, parent):
        """Create the reset system section for admin users"""
        # Create a container frame with minimum width
        container_frame = tk.Frame(parent, bg=self.theme["bg"])
        container_frame.pack(padx=10, pady=5, fill="x")
        container_frame.configure(width=400)
        
        reset_frame = tk.LabelFrame(container_frame, text="⚠️ System Reset", bg=self.theme["bg"], fg="#ef4444", font=("Poppins", 11, "bold"))
        reset_frame.pack(fill="x", expand=True)
        
        # Warning label
        warning_label = tk.Label(
            reset_frame, 
            text="⚠️ DANGER: This will permanently delete ALL data!",
            bg=self.theme["bg"], 
            fg="#ef4444", 
            font=("Poppins", 10, "bold")
        )
        warning_label.pack(pady=(10, 5))
        
        # Description
        desc_label = tk.Label(
            reset_frame, 
            text="• All inventory items\n• All sales transactions\n• All user records\n• All system data",
            bg=self.theme["bg"], 
            fg="#fca5a5", 
            font=("Poppins", 9),
            justify="left"
        )
        desc_label.pack(pady=(0, 8))
        
        # Reset button with confirmation - Compact design
        reset_btn = tk.Button(
            reset_frame, 
            text="🗑️ RESET SYSTEM", 
            bg="#ef4444", 
            fg="white", 
            font=("Poppins", 10, "bold"),
            command=self.show_reset_confirmation,
            relief="flat",
            padx=20,
            pady=10,
            cursor="hand2"
        )
        reset_btn.pack(pady=(0, 8), fill="x", padx=10)
        
        # Additional warning
        final_warning = tk.Label(
            reset_frame, 
            text="This action cannot be undone!",
            bg=self.theme["bg"], 
            fg="#dc2626", 
            font=("Poppins", 9, "bold")
        )
        final_warning.pack(pady=(0, 8))

    def create_user_accounts_section(self, parent):
        frame = tk.LabelFrame(parent, text="👤 User Accounts", bg=self.theme["bg"], fg=self.theme["fg"], font=("Poppins", 11, "bold"))
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.user_tree = ttk.Treeview(frame, columns=("Username", "Role"), show="headings")
        self.user_tree.heading("Username", text="Username")
        self.user_tree.heading("Role", text="Role")
        self.user_tree.pack(fill="both", expand=True, padx=10, pady=10)

        btns = tk.Frame(frame, bg=self.theme["bg"])
        btns.pack(fill="x", padx=10, pady=5)

        tk.Button(btns, text="➕ Add", bg="#28a745", fg="white", font=("Poppins", 9), command=self.add_user).pack(side="left", padx=5)
        tk.Button(btns, text="🛠 Change Role", bg="#ffc107", fg="black", font=("Poppins", 9), command=self.change_role).pack(side="left", padx=5)
        tk.Button(btns, text="🗑 Delete", bg="#dc3545", fg="white", font=("Poppins", 9), command=self.delete_user).pack(side="left", padx=5)

        self.load_users()

    def load_users(self):
        for item in self.user_tree.get_children():
            self.user_tree.delete(item)

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT username, role FROM users ORDER BY username")
        users = cursor.fetchall()
        conn.close()

        for username, role in users:
            self.user_tree.insert("", "end", values=(username, role))

    def add_user(self):
        def save():
            username = user_var.get().strip()
            password = pw_var.get().strip()
            role = role_var.get()

            if not username or not password:
                messagebox.showerror("Error", "Please fill all fields")
                return

            conn = get_connection()
            cursor = conn.cursor()
            try:
                cursor.execute("INSERT INTO users (username, password, role, created_at) VALUES (?, ?, ?, datetime('now'))", (username, password, role))
                conn.commit()
                messagebox.showinfo("Success", "User added successfully!")
                self.load_users()
                win.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add user: {e}")
            finally:
                conn.close()

        win = tk.Toplevel(self)
        win.title("Add User")
        win.geometry("300x250")
        win.configure(bg=self.theme["bg"])
        win.resizable(False, False)
        win.grab_set()

        user_var = tk.StringVar()
        pw_var = tk.StringVar()
        role_var = tk.StringVar(value="Cashier")

        tk.Label(win, text="Username:", font=("Poppins", 10)).pack(pady=3)
        tk.Entry(win, textvariable=user_var, bg="#3a3a3a", fg="white", insertbackground="white").pack(pady=3)
        tk.Label(win, text="Password:", font=("Poppins", 10)).pack(pady=3)
        tk.Entry(win, textvariable=pw_var, show="*", bg="#3a3a3a", fg="white", insertbackground="white").pack(pady=3)
        tk.Label(win, text="Role:", font=("Poppins", 10)).pack(pady=3)
        ttk.Combobox(win, values=ROLES, textvariable=role_var, state="readonly").pack(pady=3)

        tk.Button(win, text="💾 Save", bg="#28a745", fg="white", font=("Poppins", 10, "bold"), command=save).pack(pady=10)

    def change_role(self):
        selected = self.user_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a user first")
            return

        username = self.user_tree.item(selected[0])["values"][0]
        new_role = simpledialog.askstring("Change Role", f"Enter new role for {username}:", initialvalue="Cashier")
        if new_role and new_role in ROLES:
            conn = get_connection()
            cursor = conn.cursor()
            try:
                cursor.execute("UPDATE users SET role = ? WHERE username = ?", (new_role, username))
                conn.commit()
                messagebox.showinfo("Success", f"Role changed to {new_role}")
                self.load_users()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to change role: {e}")
            finally:
                conn.close()

    def delete_user(self):
        selected = self.user_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a user first")
            return

        username = self.user_tree.item(selected[0])["values"][0]
        if username == self.user["username"]:
            messagebox.showerror("Error", "You cannot delete your own account")
            return

        if messagebox.askyesno("Confirm", f"Are you sure you want to delete user '{username}'?"):
            conn = get_connection()
            cursor = conn.cursor()
            try:
                cursor.execute("DELETE FROM users WHERE username = ?", (username,))
                conn.commit()
                messagebox.showinfo("Success", "User deleted successfully!")
                self.load_users()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete user: {e}")
            finally:
                conn.close()

    def backup_database(self):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"backup_{timestamp}.db"
        
        try:
            shutil.copy2(DB_FILE, backup_filename)
            messagebox.showinfo("Success", f"Database backed up to: {backup_filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to backup database: {e}")

    def change_password(self):
        new_password = self.new_pw_var.get().strip()
        if not new_password:
            messagebox.showerror("Error", "Please enter a new password")
            return

        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("UPDATE users SET password = ? WHERE username = ?", (new_password, self.user["username"]))
            conn.commit()
            messagebox.showinfo("Success", "Password updated successfully!")
            self.new_pw_var.set("")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update password: {e}")
        finally:
            conn.close()

    def change_username(self):
        new_username = self.new_uname_var.get().strip()
        if not new_username:
            messagebox.showerror("Error", "Please enter a new username")
            return

        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("UPDATE users SET username = ? WHERE username = ?", (new_username, self.user["username"]))
            conn.commit()
            messagebox.showinfo("Success", "Username updated successfully!")
            self.new_uname_var.set("")
            # Update current user
            self.user["username"] = new_username
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update username: {e}")
        finally:
            conn.close()

    def show_reset_confirmation(self):
        """Show confirmation dialog for system reset"""
        # First confirmation
        first_confirm = messagebox.askyesno(
            "⚠️ SYSTEM RESET CONFIRMATION", 
            "Are you absolutely sure you want to reset the entire system?\n\n"
            "This will permanently delete:\n"
            "• ALL inventory items\n"
            "• ALL sales transactions\n"
            "• ALL user records (except current admin)\n"
            "• ALL system data\n\n"
            "This action CANNOT be undone!",
            icon="warning"
        )
        
        if not first_confirm:
            return
        
        # Second confirmation with password
        password = simpledialog.askstring(
            "🔐 ADMIN PASSWORD REQUIRED",
            "Enter your admin password to confirm system reset:",
            show="*"
        )
        
        if not password:
            messagebox.showinfo("Cancelled", "System reset cancelled.")
            return
        
        # Verify password
        conn = get_connection()
        cursor = conn.cursor()
        try:
            # First, let's check what user we're dealing with
            print(f"Current user: {self.user}")
            print(f"Username: {self.user.get('username', 'Not found')}")
            print(f"Role: {self.user.get('role', 'Not found')}")
            
            # Check if user exists and get their details
            cursor.execute("SELECT username, password, role FROM users WHERE username = ?", (self.user["username"],))
            user_result = cursor.fetchone()
            
            # Debug: Show all users in database
            cursor.execute("SELECT username, role FROM users")
            all_users = cursor.fetchall()
            print(f"All users in database: {all_users}")
            
            # Debug: Check table structure
            cursor.execute("PRAGMA table_info(users)")
            table_info = cursor.fetchall()
            print(f"Users table structure: {table_info}")
            
            if not user_result:
                messagebox.showerror("Error", f"User '{self.user['username']}' not found in database. System reset cancelled.")
                return
            
            username, stored_password, user_role = user_result
            print(f"Found user: {username}, Role: {user_role}")
            
            # Check if user is admin
            if user_role.lower() != 'admin':
                messagebox.showerror("Error", f"User '{username}' is not an admin (role: {user_role}). Only admins can reset the system.")
                return
            
            # Debug: Show password comparison (remove in production)
            print(f"Entered password: '{password}'")
            print(f"Stored password: '{stored_password}'")
            print(f"Passwords match: {password == stored_password}")
            
            # Try multiple comparison methods
            password_matches = (
                password == stored_password or
                password.strip() == stored_password.strip() or
                password == stored_password.strip() or
                password.strip() == stored_password
            )
            
            if not password_matches:
                # Fallback: Try to verify by attempting login (without role check)
                try:
                    cursor.execute("SELECT COUNT(*) FROM users WHERE username = ? AND password = ?", 
                                 (self.user["username"], password))
                    login_check = cursor.fetchone()[0]
                    
                    if login_check == 0:
                        messagebox.showerror("Error", "Incorrect password. System reset cancelled.")
                        return
                    else:
                        print("Password verified through login check (without role)")
                        # Double-check role after password verification
                        if user_role.lower() != 'admin':
                            messagebox.showerror("Error", f"User '{username}' is not an admin (role: {user_role}). Only admins can reset the system.")
                            return
                except Exception as e:
                    print(f"Login check failed: {e}")
                    messagebox.showerror("Error", "Incorrect password. System reset cancelled.")
                    return
                
        except Exception as e:
            messagebox.showerror("Error", f"Password verification failed: {e}")
            return
        finally:
            conn.close()
        
        # Final confirmation
        final_confirm = messagebox.askyesno(
            "🚨 FINAL WARNING",
            "This is your LAST chance to cancel!\n\n"
            "Clicking YES will:\n"
            "• Delete ALL data permanently\n"
            "• Reset the system to factory settings\n"
            "• Keep only the current admin user\n\n"
            "Are you 100% sure you want to proceed?",
            icon="error"
        )
        
        if final_confirm:
            self.execute_system_reset()
        else:
            messagebox.showinfo("Cancelled", "System reset cancelled.")

    def execute_system_reset(self):
        """Execute the system reset"""
        try:
            conn = get_connection()
            cursor = conn.cursor()
            
            # Log the reset action first
            try:
                log_action(self.user["username"], "System Reset", "Complete system reset executed")
            except:
                pass  # Ignore logging errors during reset
            
            # Delete all data from tables
            tables_to_reset = [
                "products",
                "sales", 
                "logs",
                "returns",
                "customers"
            ]
            
            for table in tables_to_reset:
                try:
                    cursor.execute(f"DELETE FROM {table}")
                    print(f"Cleared table: {table}")
                except Exception as e:
                    print(f"Error clearing table {table}: {e}")
            
            # Reset auto-increment counters
            try:
                cursor.execute("DELETE FROM sqlite_sequence WHERE name IN ('products', 'sales', 'logs', 'returns', 'customers')")
                print("Reset auto-increment counters")
            except Exception as e:
                print(f"Error resetting counters: {e}")
            
            # Commit the changes
            conn.commit()
            conn.close()
            
            # Show success message
            messagebox.showinfo(
                "✅ SYSTEM RESET COMPLETE",
                "The system has been successfully reset!\n\n"
                "All data has been permanently deleted.\n"
                "The system is now clean and ready for use.\n\n"
                "You may need to restart the application for all changes to take effect."
            )
            
            # Log the successful reset
            try:
                log_action(self.user["username"], "System Reset", "System reset completed successfully")
            except:
                pass  # Ignore logging errors during reset
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to reset system: {e}")
            # Log the error
            try:
                log_action(self.user["username"], "System Reset Error", f"Failed to reset system: {e}")
            except:
                pass  # Ignore logging errors during reset
