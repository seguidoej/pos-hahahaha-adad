import tkinter as tk
import platform
import os
import threading
import time
from optimizer import (
    DB,
    run_in_thread,
    safe_call,
    clear_frame,
    load_image,
    check_low_stock
)


def beep():
    system = platform.system()
    if system == "Windows":
        import winsound
        winsound.Beep(1000, 1000)  # 1000 Hz, 1 sec
    else:
        os.system('printf "\a"')  # Simple beep on Unix

def open_drawer():
    threading.Thread(target=beep).start()

    def show_popup():
        popup = tk.Toplevel()
        popup.title("Drawer Opened")
        popup.geometry("260x100")
        popup.configure(bg="black")
        tk.Label(popup, text="💵 CASH DRAWER OPENED", fg="lime", bg="black", font=("Poppins", 12, "bold")).pack(expand=True)
        popup.after(1500, popup.destroy)

    # Run on GUI thread
    root = tk._default_root
    if root:
        root.after(0, show_popup)
