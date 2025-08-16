import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import os
import json
from datetime import datetime
from config import NOTES_FILE

class NotesTab(tk.Frame):
    def __init__(self, master, user, theme):
        super().__init__(master, bg=theme["bg"])
        self.user = user
        self.theme = theme
        self.notes = []
        self.note_widgets = []
        self.build_ui()
        self.load_notes()

    def build_ui(self):
        header = tk.Frame(self, bg=self.theme["bg"])
        header.pack(fill="x", padx=30, pady=(20, 0))

        tk.Label(
            header,
            text="📝 Notes & Reminders",
            font=("Poppins", 16, "bold"),
            bg=self.theme["bg"],
            fg=self.theme["fg"]
        ).pack(side="left")

        tk.Button(
            header,
            text="➕ Add Note",
            font=("Poppins", 11, "bold"),
            bg="#3b82f6",
            fg="white",
            command=self.add_note
        ).pack(side="right")

        search_frame = tk.Frame(self, bg=self.theme["bg"])
        search_frame.pack(fill="x", padx=30, pady=(10, 5))

        tk.Label(search_frame, text="🔍 Search:", bg=self.theme["bg"], fg=self.theme["fg"], font=("Poppins", 10)).pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self.display_notes())
        tk.Entry(search_frame, textvariable=self.search_var, font=("Poppins", 10), bg="#3a3a3a", fg=self.theme["fg"], width=40, insertbackground="white").pack(side="left", padx=(5, 0))

        self.canvas = tk.Canvas(self, bg=self.theme["bg"], highlightthickness=0)
        self.scroll_frame = tk.Frame(self.canvas, bg=self.theme["bg"])
        self.scrollbar = tk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True, padx=30, pady=10)
        self.canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw")
        self.scroll_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))

    def load_notes(self):
        if os.path.exists(NOTES_FILE):
            with open(NOTES_FILE, "r", encoding="utf-8") as file:
                try:
                    self.notes = json.load(file)
                except json.JSONDecodeError:
                    self.notes = []
        self.display_notes()

    def save_all_notes(self):
        with open(NOTES_FILE, "w", encoding="utf-8") as file:
            json.dump(self.notes, file, indent=2, ensure_ascii=False)

    def add_note(self):
        def save_note():
            title = title_var.get().strip()
            if not title:
                messagebox.showerror("Error", "Title cannot be empty", parent=popup)
                return
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            note = {
                "title": title,
                "user": self.user["username"],
                "timestamp": timestamp,
                "content": ""
            }
            self.notes.insert(0, note)
            self.display_notes()
            self.save_all_notes()
            popup.destroy()

        popup = tk.Toplevel(self)
        popup.title("Add Note")
        popup.configure(bg=self.theme["bg"])
        popup.resizable(False, False)
        popup.transient(self)
        popup.grab_set()

        # Centering
        popup.update_idletasks()
        width, height = 300, 140
        x = self.winfo_rootx() + (self.winfo_width() // 2) - (width // 2)
        y = self.winfo_rooty() + (self.winfo_height() // 2) - (height // 2)
        popup.geometry(f"{width}x{height}+{x}+{y}")

        tk.Label(popup, text="New Note Title", font=("Poppins", 11, "bold"),
                bg=self.theme["bg"], fg=self.theme["fg"]).pack(pady=(20, 5))
        title_var = tk.StringVar()
        entry = tk.Entry(popup, textvariable=title_var, font=("Poppins", 10),
                         bg="#3a3a3a", fg="white", insertbackground="white", width=30)
        entry.pack(pady=5)
        entry.focus()

        btn = tk.Button(popup, text="💾 Save", command=save_note,
                        bg="#28a745", fg="white", font=("Poppins", 10, "bold"))
        btn.pack(pady=10)

        entry.bind("<Return>", lambda e: save_note())

    def display_notes(self):
        # Clear existing widgets
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        search_term = self.search_var.get().lower()
        filtered_notes = [note for note in self.notes if search_term in note["title"].lower()]

        for idx, note in enumerate(filtered_notes):
            frame = tk.Frame(self.scroll_frame, bg="#1e1e1e", pady=8, padx=8, bd=1, relief="ridge")
            frame.pack(fill="x", padx=10, pady=5)

            title_label = tk.Label(frame, text=f"📌 {note['title']}", font=("Poppins", 11, "bold"), bg="#1e1e1e", fg="#facc15")
            title_label.pack(anchor="w")

            meta = f"By {note['user']} on {note['timestamp']}"
            tk.Label(frame, text=meta, font=("Poppins", 9, "italic"), bg="#1e1e1e", fg="#ccc").pack(anchor="w")

            text = tk.Text(frame, height=4, wrap="word", font=("Poppins", 10), bg="#2a2a2a", fg="white", insertbackground="white")
            text.pack(fill="x", pady=5)
            text.insert("1.0", note.get("content", ""))
            text.config(state="disabled")

            def enable_edit(text_widget=text):
                text_widget.config(state="normal")
                text_widget.focus()

            def save_note(index=idx, text_widget=text):
                content = text_widget.get("1.0", "end-1c")
                self.notes[index]["content"] = content
                self.save_all_notes()
                text_widget.config(state="disabled")
                messagebox.showinfo("Success", "Note saved!")

            def delete_note(index=idx):
                if messagebox.askyesno("Confirm", "Delete this note?"):
                    del self.notes[index]
                    self.save_all_notes()
                    self.display_notes()

            btns = tk.Frame(frame, bg="#1e1e1e")
            btns.pack(fill="x", pady=5)

            tk.Button(btns, text="✏️ Edit", font=("Poppins", 9), command=enable_edit, bg="#0ea5e9", fg="white").pack(side="left", padx=5)
            tk.Button(btns, text="💾 Save", font=("Poppins", 9), command=save_note, bg="#16a34a", fg="white").pack(side="left", padx=5)
            tk.Button(btns, text="🗑 Delete", font=("Poppins", 9), command=delete_note, bg="#dc2626", fg="white").pack(side="left", padx=5)
