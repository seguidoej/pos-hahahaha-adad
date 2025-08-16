import os
import json
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont, ImageWin
import win32print
import win32ui
import glob

# === CONFIGURATION ===
RECEIPTS_DIR = "receipts"
CONFIG_PATH = "printer_settings.json"

# Default (fallbacks)
PAGE_WIDTH = 384
IMG_WIDTH = 384
FONT_PATH = "courbd.ttf"
FONT_SIZE = 16
LINE_HEIGHT = 20
CHAR_WIDTH_TARGET = 32

def load_config():
    if not os.path.exists(CONFIG_PATH):
        return {
            "size": "58mm",
            "font": "Medium",
            "name": "NEGOSYOSOFT INFORMATION SYSTEMS",
            "address": "CARMEN, DAVAO DEL NORTE",
            "contact": ""
        }
    with open(CONFIG_PATH, "r") as f:
        return json.load(f)

def get_font_size(size_name):
    sizes = {
        "Small": 14,
        "Medium": 16,
        "Large": 18
    }
    return sizes.get(size_name, 16)

def get_next_receipt_number():
    """Get the next auto-incrementing receipt number (001, 002, etc.)"""
    if not os.path.exists(RECEIPTS_DIR):
        os.makedirs(RECEIPTS_DIR)
        return "001"
    
    # Clean up any existing PNG receipt files (remove them)
    png_files = glob.glob(os.path.join(RECEIPTS_DIR, "*.png"))
    for png_file in png_files:
        try:
            os.remove(png_file)
            print(f"🗑️ Removed old PNG file: {png_file}")
        except Exception as e:
            print(f"❌ Failed to remove PNG file {png_file}: {e}")
    
    # Get all existing BMP files in the receipts directory
    bmp_files = glob.glob(os.path.join(RECEIPTS_DIR, "*.bmp"))
    
    if not bmp_files:
        return "001"
    
    # Extract numbers from existing filenames
    numbers = []
    for file in bmp_files:
        filename = os.path.basename(file)
        # Look for patterns like "001.bmp", "002.bmp", etc.
        if filename.endswith(".bmp"):
            number_part = filename.replace(".bmp", "")
            if number_part.isdigit():
                numbers.append(int(number_part))
            # Also handle old timestamp-based filenames (like "20231201_143022.bmp")
            elif "_" in number_part and len(number_part) > 8:
                # This is likely an old timestamp filename, ignore it for numbering
                continue
    
    if not numbers:
        return "001"
    
    # Get the next number
    next_number = max(numbers) + 1
    return f"{next_number:03d}"  # Format as 001, 002, etc.

def print_text_receipt(order_data, total_price, cash, change, cashier):
    config = load_config()
    printer_size = config.get("size", "58mm")
    font_size = get_font_size(config.get("font", "Medium"))
    business_name = config.get("name", "NEGOSYOSOFT")
    business_address = config.get("address", "")
    business_contact = config.get("contact", "")

    global PAGE_WIDTH, IMG_WIDTH, FONT_SIZE, LINE_HEIGHT, CHAR_WIDTH_TARGET
    if printer_size == "80mm":
        PAGE_WIDTH = 576
        IMG_WIDTH = 576
        FONT_SIZE = font_size
        LINE_HEIGHT = int(FONT_SIZE * 1.25)
        CHAR_WIDTH_TARGET = 48
    else:
        PAGE_WIDTH = 384
        IMG_WIDTH = 384
        FONT_SIZE = font_size
        LINE_HEIGHT = 20
        CHAR_WIDTH_TARGET = 32

    now = datetime.now()
    timestamp_date = now.strftime("%Y-%m-%d")
    timestamp_time = now.strftime("%I:%M %p")
    
    # Get next auto-incrementing receipt number
    receipt_number = get_next_receipt_number()
    filename = f"{receipt_number}.bmp"
    filepath = os.path.join(RECEIPTS_DIR, filename)

    if not os.path.exists(RECEIPTS_DIR):
        os.makedirs(RECEIPTS_DIR)

    try:
        font = ImageFont.truetype(FONT_PATH, FONT_SIZE)
    except:
        font = ImageFont.load_default()

    def format_line(left_text, right_text, total_width=CHAR_WIDTH_TARGET):
        available_right_space = total_width - len(left_text)
        return f"{left_text}{right_text.rjust(available_right_space)}"

    lines = [
        business_name,
        business_address,
    ]
    if business_contact:
        lines.append(business_contact)

    lines += [
        "-" * CHAR_WIDTH_TARGET,
        format_line(timestamp_date, timestamp_time),
        format_line("", f"CASHIER: {cashier.upper()}"),
        "-" * CHAR_WIDTH_TARGET,
        format_line("QTY ITEM        PRICE", "TOTAL"),
        "-" * CHAR_WIDTH_TARGET
    ]

    calculated_subtotal = 0.0

    for item in order_data:
        qty = int(item[2])
        price = float(item[4])  # Original price per unit
        total = qty * price

        calculated_subtotal += total  # correct subtotal

        item_name = str(item[1])
        short_name = item_name[:12].ljust(12)  # Just trim by length only, no vowel removal
        qty_str = str(qty).ljust(3)
        price_str = f"{price:,.2f}".rjust(6)
        total_str = f"{total:,.2f}"

        left = f"{qty_str} {short_name}{price_str}"
        lines.append(format_line(left, total_str))

    calculated_change = cash - calculated_subtotal

    lines += [
        "-" * CHAR_WIDTH_TARGET,
        format_line("SUBTOTAL:", f"P{calculated_subtotal:,.2f}"),
        format_line("CASH:", f"P{cash:,.2f}"),
        format_line("CHANGE:", f"P{calculated_change:,.2f}"),
        "-" * CHAR_WIDTH_TARGET,
        "",
        "(FOR INVENTORY PURPOSES ONLY)"
    ]

    img_height = LINE_HEIGHT * len(lines) + 60
    receipt_img = Image.new("L", (IMG_WIDTH, img_height), 255)
    draw = ImageDraw.Draw(receipt_img)

    y = 20
    for line in lines:
        line_pixel_width = draw.textlength(line, font=font)
        while line_pixel_width > IMG_WIDTH and len(line) > 0:
            line = line[:-1]
            line_pixel_width = draw.textlength(line, font=font)

        x = max(0, (IMG_WIDTH - line_pixel_width) // 2)
        draw.text((x, y), line, font=font, fill=0)
        draw.text((x + 1, y), line, font=font, fill=0)
        y += LINE_HEIGHT

    receipt_img.save(filepath)
    print(f"🖼️ Receipt saved as: {filepath}")

    try:
        printer_name = win32print.GetDefaultPrinter()
        hDC = win32ui.CreateDC()
        hDC.CreatePrinterDC(printer_name)

        hDC.StartDoc("Receipt")
        hDC.StartPage()

        dib = ImageWin.Dib(receipt_img)
        dib.draw(hDC.GetHandleOutput(), (0, 0, PAGE_WIDTH, img_height))

        hDC.EndPage()
        hDC.EndDoc()
        hDC.DeleteDC()

        print(f"✅ Printed to {printer_name}")
    except Exception as e:
        if "No printer" in str(e):
            raise Exception(f"🛑 Printer not found: {e}")
        elif "Access is denied" in str(e):
            raise Exception(f"🛑 Access denied: {e}")
        else:
            raise Exception(f"🛑 Printing error: {e}")

    return filepath
