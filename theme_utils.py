import tkinter as tk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

def apply_dark_theme_to_treeview(tree, theme):
    """Apply dark theme styling to a treeview widget with borders and grid lines"""
    style = ttk.Style()
    
    # Configure treeview style with borders
    style.theme_use("default")
    style.configure(
        "Treeview",
        background=theme["bg"],
        foreground=theme["fg"],
        fieldbackground=theme["bg"],
        borderwidth=1,
        relief="solid",
        font=("Poppins", 9),
        rowheight=25
    )
    
    # Configure treeview headings with borders
    style.configure(
        "Treeview.Heading",
        background=theme["button_bg"],
        foreground=theme["fg"],
        relief="solid",
        borderwidth=1,
        font=("Poppins", 10, "bold")
    )
    
    # Configure selected row
    style.map(
        "Treeview",
        background=[("selected", theme["select_bg"])],
        foreground=[("selected", theme["select_fg"])]
    )
    
    # Configure alternating row colors with subtle borders
    style.map(
        "Treeview",
        background=[
            ("alternate", theme["button_bg"]),
            ("selected", theme["select_bg"])
        ]
    )
    
    # Enable alternating row colors
    tree.tag_configure("oddrow", background=theme["bg"])
    tree.tag_configure("evenrow", background=theme["button_bg"])
    
    # Add grid lines by configuring the treeview widget directly
    tree.configure(
        show="tree headings",
        selectmode="browse",
        height=20  # Show more rows by default
    )
    
    # Configure column borders and spacing
    for col in tree["columns"]:
        tree.column(col, anchor="center", width=120, stretch=True)
    
    # Configure the tree column (first column)
    tree.column("#0", anchor="w", width=180, stretch=True)

def apply_dark_theme_to_combobox(combo, theme):
    """Apply dark theme styling to a combobox widget"""
    style = ttk.Style()
    
    style.configure(
        "TCombobox",
        background=theme["entry_bg"],
        foreground=theme["fg"],
        fieldbackground=theme["entry_bg"],
        borderwidth=1,
        relief="solid",
        font=("Poppins", 10)
    )
    
    style.map(
        "TCombobox",
        background=[("readonly", theme["entry_bg"])],
        foreground=[("readonly", theme["fg"])]
    )

def apply_dark_theme_to_entry(entry, theme):
    """Apply dark theme styling to an entry widget"""
    entry.configure(
        background=theme["entry_bg"],
        foreground=theme["fg"],
        insertbackground=theme["fg"],
        relief="solid",
        borderwidth=1
    )

def apply_dark_theme_to_button(button, theme, hover_color=None):
    """Apply dark theme styling to a button widget"""
    button.configure(
        background=theme["button_bg"],
        foreground=theme["fg"],
        relief="flat",
        borderwidth=0,
        font=("Poppins", 10),
        cursor="hand2"
    )
    
    if hover_color is None:
        hover_color = theme["button_hover"]
    
    # Bind hover effects
    button.bind("<Enter>", lambda e: button.configure(background=hover_color))
    button.bind("<Leave>", lambda e: button.configure(background=theme["button_bg"]))

def create_dark_frame(parent, theme, **kwargs):
    """Create a frame with dark theme styling"""
    frame = tk.Frame(parent, background=theme["bg"], **kwargs)
    return frame

def create_dark_label(parent, text, theme, **kwargs):
    """Create a label with dark theme styling"""
    # Remove font from kwargs if it exists to avoid conflict
    custom_font = kwargs.pop('font', None)
    
    label = tk.Label(
        parent, 
        text=text,
        background=theme["bg"],
        foreground=theme["fg"],
        font=custom_font or ("Poppins", 10),
        **kwargs
    )
    return label

def create_dark_label_frame(parent, text, theme, **kwargs):
    """Create a label frame with dark theme styling and borders"""
    # Remove font from kwargs if it exists to avoid conflict
    custom_font = kwargs.pop('font', None)
    
    frame = tk.LabelFrame(
        parent,
        text=text,
        background=theme["bg"],
        foreground=theme["fg"],
        font=custom_font or ("Poppins", 10, "bold"),
        relief="solid",
        borderwidth=2,
        **kwargs
    )
    return frame

def configure_matplotlib_dark_theme(theme):
    """Configure matplotlib to use dark theme"""
    plt.style.use('dark_background')
    
    # Set figure facecolor
    plt.rcParams['figure.facecolor'] = theme["bg"]
    plt.rcParams['axes.facecolor'] = theme["bg"]
    plt.rcParams['savefig.facecolor'] = theme["bg"]
    
    # Set text colors
    plt.rcParams['text.color'] = theme["fg"]
    plt.rcParams['axes.labelcolor'] = theme["fg"]
    plt.rcParams['xtick.color'] = theme["fg"]
    plt.rcParams['ytick.color'] = theme["fg"]
    
    # Set grid colors
    plt.rcParams['grid.color'] = theme["button_bg"]
    plt.rcParams['grid.alpha'] = 0.3

def create_styled_treeview(parent, columns, theme, **kwargs):
    """Create a treeview with dark theme styling and borders"""
    tree = ttk.Treeview(parent, columns=columns, show="headings", **kwargs)
    apply_dark_theme_to_treeview(tree, theme)
    
    # Configure columns with better spacing
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, anchor="center", width=120, stretch=True)
    
    return tree

def create_styled_treeview_with_tree(parent, columns, theme, **kwargs):
    """Create a treeview with tree structure and dark theme styling"""
    tree = ttk.Treeview(parent, columns=columns, show="tree headings", **kwargs)
    apply_dark_theme_to_treeview(tree, theme)
    
    # Configure columns with better spacing
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, anchor="center", width=120, stretch=True)
    
    # Configure the tree column (first column)
    tree.column("#0", anchor="w", width=180, stretch=True)
    tree.heading("#0", text="Product Name")
    
    return tree

def create_styled_combobox(parent, values, theme, **kwargs):
    """Create a combobox with dark theme styling"""
    combo = ttk.Combobox(parent, values=values, state="readonly", **kwargs)
    apply_dark_theme_to_combobox(combo, theme)
    return combo

def create_styled_entry(parent, theme, **kwargs):
    """Create an entry with dark theme styling"""
    # Remove font from kwargs if it exists to avoid conflict
    custom_font = kwargs.pop('font', None)
    
    entry = tk.Entry(parent, **kwargs)
    apply_dark_theme_to_entry(entry, theme)
    
    # Apply custom font if provided
    if custom_font:
        entry.configure(font=custom_font)
    
    return entry

def create_styled_button(parent, text, command, theme, **kwargs):
    """Create a button with dark theme styling"""
    button = tk.Button(parent, text=text, command=command, **kwargs)
    apply_dark_theme_to_button(button, theme)
    return button

def apply_dark_theme_to_scrollbar(scrollbar, theme):
    """Apply dark theme styling to a scrollbar widget"""
    style = ttk.Style()
    
    style.configure(
        "Vertical.TScrollbar",
        background=theme["button_bg"],
        bordercolor=theme["button_bg"],
        arrowcolor=theme["fg"],
        troughcolor=theme["bg"],
        width=8,
        relief="flat"
    )
    
    style.configure(
        "Horizontal.TScrollbar",
        background=theme["button_bg"],
        bordercolor=theme["button_bg"],
        arrowcolor=theme["fg"],
        troughcolor=theme["bg"],
        width=8,
        relief="flat"
    )
    
    # Apply the style to the scrollbar
    if scrollbar.cget("orient") == "vertical":
        scrollbar.configure(style="Vertical.TScrollbar")
    else:
        scrollbar.configure(style="Horizontal.TScrollbar")
