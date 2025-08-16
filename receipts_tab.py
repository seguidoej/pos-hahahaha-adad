import tkinter as tk
from tkinter import messagebox
import os
import subprocess
import platform
from config import RECEIPTS_DIR

class ReceiptsTab(tk.Frame):
    def __init__(self, master, user, theme):
        super().__init__(master, bg=theme["bg"])
        self.user = user
        self.theme = theme
        self.build_ui()

    def build_ui(self):
        title = tk.Label(
            self,
            text="📁 Receipt Folder Viewer",
            font=("Poppins", 16, "bold"),
            bg=self.theme["bg"],
            fg=self.theme["fg"]
        )
        title.pack(pady=20)

        open_btn = tk.Button(
            self,
            text="🧾 Open Receipts Folder",
            font=("Poppins", 14, "bold"),
            bg="#22c55e",
            fg="white",
            height=2,
            width=25,
            command=self.open_receipts_folder
        )
        open_btn.pack(pady=40)

        info_label = tk.Label(
            self,
            text="Your printed receipts are saved as .BMP files in this folder.",
            font=("Poppins", 10),
            bg=self.theme["bg"],
            fg=self.theme["fg"],
            wraplength=500,
            justify="center"
        )
        info_label.pack(pady=10)

    def open_receipts_folder(self):
        if not os.path.exists(RECEIPTS_DIR):
            os.makedirs(RECEIPTS_DIR)

        try:
            if platform.system() == "Windows":
                os.startfile(RECEIPTS_DIR)
            elif platform.system() == "Darwin":
                subprocess.run(["open", RECEIPTS_DIR])
            else:
                subprocess.run(["xdg-open", RECEIPTS_DIR])
        except Exception as e:
            messagebox.showerror("Error", f"Could not open folder:\n{e}")
