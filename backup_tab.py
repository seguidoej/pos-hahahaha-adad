import tkinter as tk
from tkinter import messagebox, filedialog
import shutil
import os
from datetime import datetime
from config import DB_FILE  # ✅ FIXED import

class BackupTab(tk.Frame):
    def __init__(self, master, user, theme):
        super().__init__(master, bg=theme["bg"])
        self.theme = theme
        self.user = user
        self.build_ui()

    def build_ui(self):
        title = tk.Label(self, text="📥 Backup Database", font=("Poppins", 16, "bold"),
                         bg=self.theme["bg"], fg=self.theme["fg"])
        title.pack(pady=20)

        info = tk.Label(self, text="Click the button below to manually back up your database.",
                        font=("Poppins", 10), bg=self.theme["bg"], fg=self.theme["fg"])
        info.pack(pady=10)

        backup_btn = tk.Button(
            self,
            text="💾 Create Backup Now",
            font=("Poppins", 12, "bold"),
            bg="#007bff",
            fg="white",
            padx=20,
            pady=8,
            command=self.create_backup
        )
        backup_btn.pack(pady=10)

    def create_backup(self):
        backup_dir = filedialog.askdirectory(title="Select Backup Folder")
        if not backup_dir:
            return

        try:
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            backup_filename = f"bikeshop_backup_{timestamp}.db"
            backup_path = os.path.join(backup_dir, backup_filename)
            shutil.copy(DB_FILE, backup_path)  # ✅ FIXED variable
            messagebox.showinfo("Success", f"Backup created:\n{backup_filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create backup:\n{e}")
