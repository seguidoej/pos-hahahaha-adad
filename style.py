# style.py
from tkinter import ttk

def apply_modern_style(root, theme):
    """Apply basic modern styling to tkinter widgets"""
    # Set window background
    root.configure(bg=theme["bg"])
    
    try:
        # Basic ttk styling
        style = ttk.Style(root)
        style.theme_use('clam')
        
        # Simple label styling
        style.configure("TLabel", 
                       background=theme["bg"], 
                       foreground=theme["fg"])
        
        # Simple frame styling  
        style.configure("TFrame", background=theme["bg"])
        
        # Simple treeview styling
        style.configure("Treeview",
                       background=theme["entry_bg"],
                       foreground=theme["fg"],
                       fieldbackground=theme["entry_bg"])
                       
    except Exception as e:
        print(f"Style warning: {e}")
        # Continue without ttk styling
        pass
