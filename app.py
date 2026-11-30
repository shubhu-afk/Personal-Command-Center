# Personal Command Center - desktop GUI
import os
import platform
import subprocess
from pathlib import Path
from datetime import date
import tkinter as tk
from tkinter import messagebox, filedialog

import customtkinter as ctk
from core.database import initialize
from modules import tasks, notes, expenses, system_info, file_manager

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

BG, SIDE, CARD = "#0B1120", "#111A2E", "#172238"
WHITE, MUTED, BLUE = "#F4F7FB", "#93A4BD", "#4F8CFF"
GREEN, RED, GOLD = "#25C685", "#F06A75", "#F4B84A"


# Main application window and navigation
class CommandCenter(ctk.CTk):

    # Initializes the database and builds the application shell
    def __init__(self):
        super().__init__()
        initialize()
        self.title("Personal Command Center")
        self.geometry("1180x760")
        self.minsize(950, 620)
        self.configure(fg_color=BG)
        self.sidebar = ctk.CTkFrame(self, width=220, fg_color=SIDE, corner_radius=0)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        self.body = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        self.body.pack(side="right", fill="both", expand=True)
        self.build_sidebar()
        self.dashboard()

    # Builds the left navigation panel
    def build_sidebar(self):
        ctk.CTkLabel(self.sidebar, text="◈  COMMAND\n     CENTER",
                     justify="left", text_color=WHITE,
                     font=ctk.CTkFont(size=22, weight="bold")).pack(anchor="w", padx=22, pady=(30, 38))
        ctk.CTkLabel(self.sidebar, text="WORKSPACE", text_color=MUTED,
                     font=ctk.CTkFont(size=10, weight="bold")).pack(anchor="w", padx=22, pady=(0, 10))
        self.nav = {}
        for label, symbol, method in [
            ("Dashboard", "⌂", self.dashboard), ("Tasks", "✓", self.task_page),
            ("Notes", "▤", self.note_page), ("Expenses", "↗", self.expense_page),
            ("File Manager", "▣", self.file_page), ("System Info", "⚙", self.system_page)]:
            button = ctk.CTkButton(self.sidebar, text=f"  {symbol}     {label}",
                                   anchor="w", height=43, fg_color="transparent",
                                   hover_color="#233653", text_color=MUTED,
                                   command=method)
            button.pack(fill="x", padx=12, pady=3)
            self.nav[label] = button
        ctk.CTkLabel(self.sidebar, text="LOCAL • PRIVATE • PERSONAL",
                     text_color="#65758E", font=ctk.CTkFont(size=9)).pack(side="bottom", pady=22)

    # Prepares a page header and scrollable content area
    def page(self, title, subtitle, active):
        for child in self.body.winfo_children():
            child.destroy()
        for name, button in self.nav.items():
            button.configure(fg_color="#233B61" if name == active else "transparent",
                             text_color=WHITE if name == active else MUTED)
        head = ctk.CTkFrame(self.body, fg_color="transparent")
        head.pack(fill="x", padx=32, pady=(27, 18))
        ctk.CTkLabel(head, text=title, text_color=WHITE,
                     font=ctk.CTkFont(size=27, weight="bold")).pack(anchor="w")
        ctk.CTkLabel(head, text=subtitle, text_color=MUTED,
                     font=ctk.CTkFont(size=12)).pack(anchor="w", pady=(5, 0))
        area = ctk.CTkScrollableFrame(self.body, fg_color="transparent")
        area.pack(fill="both", expand=True, padx=25, pady=(0, 18))
        return area

    # Displays a dashboard statistic card
    def stat(self, parent, label, value, note, color=BLUE):
        card = ctk.CTkFrame(parent, fg_color=CARD, corner_radius=14)
        card.pack(side="left", fill="both", expand=True, padx=5)
        ctk.CTkLabel(card, text=label.upper(), text_color=MUTED,
                     font=ctk.CTkFont(size=10, weight="bold")).pack(anchor="w", padx=15, pady=(14, 6))
        ctk.CTkLabel(card, text=str(value), text_color=WHITE,
                     font=ctk.CTkFont(size=24, weight="bold")).pack(anchor="w", padx=15)
        ctk.CTkLabel(card, text=note, text_color=color,
                     font=ctk.CTkFont(size=10)).pack(anchor="w", padx=15, pady=(4, 14))

    # Displays a section title
    def section(self, parent, title):
        ctk.CTkLabel(parent, text=title, text_color=WHITE,
                     font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="w", padx=6, pady=(20, 9))

    # Displays a short empty-state message
    def empty(self, parent, message):
        ctk.CTkLabel(parent, text=message, text_color=MUTED).pack(anchor="w", padx=12, pady=12)

    # Shows the overview and quick navigation
    def dashboard(self):
        page = self.page("Good to see you.", "Your personal workspace at a glance.", "Dashboard")
        banner = ctk.CTkFrame(page, fg_color="#182E50", corner_radius=15)
        banner.pack(fill="x", padx=5, pady=(0, 14))
        ctk.CTkLabel(banner, text="YOUR DAY, IN ONE PLACE", text_color="#A9C8FF",
                     font=ctk.CTkFont(size=10, weight="bold")).pack(anchor="w", padx=20, pady=(17, 5))
        ctk.CTkLabel(banner, text="Plan clearly. Get things done.", text_color=WHITE,
                     font=ctk.CTkFont(size=22, weight="bold")).pack(anchor="w", padx=20)
        ctk.CTkLabel(banner, text=date.today().strftime("%A, %d %B %Y"),
                     text_color="#C0D2EC").pack(anchor="w", padx=20, pady=(5, 17))
        total, done, pending = tasks.summary()
        done, pending = done or 0, pending or 0
        income, spent, balance = expenses.summary()
        cards = ctk.CTkFrame(page, fg_color="transparent")
        cards.pack(fill="x")
        self.stat(cards, "Total tasks", total, "All tasks")
        self.stat(cards, "Completed", done, "Finished", GREEN)
        self.stat(cards, "Pending", pending, "To do", GOLD)
        self.stat(cards, "Net balance", f"₹{balance:,.2f}", "Income minus expenses", GREEN if balance >= 0 else RED)
        self.section(page, "Quick actions")
        quick = ctk.CTkFrame(page, fg_color="transparent")
        quick.pack(fill="x")
        for label, method in [("＋  Add a task", self.task_page),
                              ("▤  Write a note", self.note_page),
                              ("↗  Add a transaction", self.expense_page)]:
            ctk.CTkButton(quick, text=label, height=42, fg_color=CARD,
                          hover_color="#263A59", command=method).pack(side="left", expand=True, fill="x", padx=5)
        self.section(page, "Recent tasks")
        recent = tasks.all_tasks()[:5]
        if not recent:
            self.empty(page, "No tasks yet. Open Tasks to add your first one.")
        for _, title, priority, due, completed in recent:
            self.row(page, title, f"{priority} priority • " + ("Completed" if completed else "Pending") + (f" • Due {due}" if due else ""))

    # Creates a reusable compact row
    def row(self, parent, title, detail, color=BLUE):
        frame = ctk.CTkFrame(parent, fg_color=CARD, corner_radius=10)
        frame.pack(fill="x", padx=5, pady=4)
        ctk.CTkFrame(frame, width=4, fg_color=color, corner_radius=2).pack(side="left", fill="y", padx=(9, 11), pady=9)
        box = ctk.CTkFrame(frame, fg_color="transparent")
        box.pack(side="left", fill="x", expand=True, pady=9)
        ctk.CTkLabel(box, text=title, text_color=WHITE,
                     font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w")
        ctk.CTkLabel(box, text=detail, text_color=MUTED,
                     font=ctk.CTkFont(size=10)).pack(anchor="w", pady=(2, 0))

    # Shows task creation, search, completion, and deletion
    def task_page(self):
        page = self.page("Tasks", "Capture your work and keep track of what matters.", "Tasks")
        form = ctk.CTkFrame(page, fg_color=CARD, corner_radius=13)
        form.pack(fill="x", padx=5, pady=(0, 12))
        title = ctk.CTkEntry(form, placeholder_text="What needs to be done?", height=37)
        title.pack(side="left", fill="x", expand=True, padx=(12, 5), pady=12)
        priority = ctk.CTkOptionMenu(form, values=["Low", "Medium", "High"], width=105)
        priority.set("Medium")
        priority.pack(side="left", padx=5)
        due = ctk.CTkEntry(form, placeholder_text="Due date YYYY-MM-DD", width=165, height=37)
        due.pack(side="left", padx=5)
        search = ctk.CTkEntry(page, placeholder_text="Search tasks...", height=35)
        search.pack(fill="x", padx=5, pady=(0, 8))
        listing = ctk.CTkFrame(page, fg_color="transparent")
        listing.pack(fill="both", expand=True)

        # Refreshes the task list
        def refresh(*_):
            for child in listing.winfo_children():
                child.destroy()
            rows = tasks.all_tasks(search.get())
            if not rows:
                self.empty(listing, "No matching tasks.")
            for tid, name, level, due_date, completed in rows:
                line = ctk.CTkFrame(listing, fg_color=CARD, corner_radius=10)
                line.pack(fill="x", pady=4)
                state = tk.BooleanVar(value=bool(completed))
                ctk.CTkCheckBox(line, text="", variable=state, width=25,
                                command=lambda i=tid, v=state: (tasks.complete(i, v.get()), refresh())).pack(side="left", padx=12, pady=13)
                ctk.CTkLabel(line, text=name, text_color=MUTED if completed else WHITE,
                             anchor="w").pack(side="left", fill="x", expand=True, padx=5)
                ctk.CTkLabel(line, text=f"{level} • {due_date or 'No due date'}",
                             text_color=MUTED).pack(side="left", padx=8)
                ctk.CTkButton(line, text="Delete", width=60, height=28, fg_color="#482833",
                              hover_color="#67313D",
                              command=lambda i=tid: (tasks.remove(i), refresh())).pack(side="right", padx=10)
        # Validates and saves a task
        def add_task():
            name, due_value = title.get().strip(), due.get().strip()
            if not name:
                messagebox.showwarning("Missing title", "Enter a task title.")
                return
            if due_value:
                try:
                    date.fromisoformat(due_value)
                except ValueError:
                    messagebox.showwarning("Invalid date", "Use YYYY-MM-DD.")
                    return
            tasks.add(name, priority.get(), due_value)
            self.task_page()
        ctk.CTkButton(form, text="＋ Add", width=75, command=add_task).pack(side="left", padx=10)
        search.bind("<KeyRelease>", refresh)
        refresh()

    # Shows a two-panel notes list and editor
    def note_page(self):
        page = self.page("Notes", "Keep ideas, reminders, and useful information together.", "Notes")
        layout = ctk.CTkFrame(page, fg_color="transparent")
        layout.pack(fill="both", expand=True, padx=5)
        left = ctk.CTkFrame(layout, width=235, fg_color=CARD, corner_radius=12)
        left.pack(side="left", fill="y", padx=(0, 10))
        left.pack_propagate(False)
        right = ctk.CTkFrame(layout, fg_color=CARD, corner_radius=12)
        right.pack(side="right", fill="both", expand=True)
        ctk.CTkLabel(left, text="YOUR NOTES", text_color=MUTED).pack(anchor="w", padx=12, pady=12)
        note_list = ctk.CTkScrollableFrame(left, fg_color="transparent")
        note_list.pack(fill="both", expand=True, padx=6)
        selected = {"id": None}
        note_title = ctk.CTkEntry(right, placeholder_text="Note title", height=38)
        note_title.pack(fill="x", padx=13, pady=(13, 8))
        editor = ctk.CTkTextbox(right, corner_radius=8)
        editor.pack(fill="both", expand=True, padx=13, pady=(0, 10))
        actions = ctk.CTkFrame(right, fg_color="transparent")
        actions.pack(fill="x", padx=13, pady=(0, 13))

        # Starts a blank note
        def new_note():
            selected["id"] = None
            note_title.delete(0, "end")
            editor.delete("1.0", "end")
        # Loads a note into the editor
        def load_note(note_id):
            for item in notes.all_notes():
                if item[0] == note_id:
                    selected["id"] = note_id
                    note_title.delete(0, "end")
                    note_title.insert(0, item[1])
                    editor.delete("1.0", "end")
                    editor.insert("1.0", item[2])
                    break
        # Saves the note being edited
        def save_note():
            heading = note_title.get().strip()
            if not heading:
                messagebox.showwarning("Missing title", "Enter a note title.")
                return
            notes.save(selected["id"], heading, editor.get("1.0", "end").strip())
            self.note_page()
        # Deletes the selected note
        def delete_note():
            if selected["id"] is None:
                messagebox.showinfo("No note selected", "Select a saved note first.")
            elif messagebox.askyesno("Delete note", "Delete this note?"):
                notes.remove(selected["id"])
                self.note_page()
        ctk.CTkButton(actions, text="＋ New", command=new_note, fg_color="#263A59").pack(side="left")
        ctk.CTkButton(actions, text="Delete", command=delete_note, fg_color="#482833").pack(side="right")
        ctk.CTkButton(actions, text="Save note", command=save_note).pack(side="right", padx=7)
        for nid, heading, body, updated in notes.all_notes():
            ctk.CTkButton(note_list, text=heading, anchor="w", fg_color="transparent",
                          hover_color="#263A59", command=lambda i=nid: load_note(i)).pack(fill="x", pady=2)
        new_note()

    # Shows income, expenses, and transaction history
    def expense_page(self):
        page = self.page("Expenses", "Track your income and spending in one place.", "Expenses")
        income, spent, balance = expenses.summary()
        cards = ctk.CTkFrame(page, fg_color="transparent")
        cards.pack(fill="x", pady=(0, 12))
        self.stat(cards, "Income", f"₹{income:,.2f}", "Money received", GREEN)
        self.stat(cards, "Expenses", f"₹{spent:,.2f}", "Money spent", RED)
        self.stat(cards, "Balance", f"₹{balance:,.2f}", "Income minus expenses")
        form = ctk.CTkFrame(page, fg_color=CARD, corner_radius=12)
        form.pack(fill="x", padx=5, pady=6)
        desc = ctk.CTkEntry(form, placeholder_text="Description", height=36)
        desc.pack(side="left", fill="x", expand=True, padx=(10, 4), pady=11)
        amount = ctk.CTkEntry(form, placeholder_text="Amount ₹", width=105, height=36)
        amount.pack(side="left", padx=4)
        category = ctk.CTkOptionMenu(form, values=["Other", "Food", "Travel", "Shopping", "Bills", "Study", "Salary"], width=105)
        category.pack(side="left", padx=4)
        kind = ctk.CTkOptionMenu(form, values=["Expense", "Income"], width=95)
        kind.pack(side="left", padx=4)
        entry_date = ctk.CTkEntry(form, width=120, height=36)
        entry_date.insert(0, date.today().isoformat())
        entry_date.pack(side="left", padx=4)
        # Validates and stores a transaction
        def add_entry():
            try:
                value = float(amount.get())
                date.fromisoformat(entry_date.get().strip())
                if value <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showwarning("Invalid details", "Enter a positive amount and date YYYY-MM-DD.")
                return
            if not desc.get().strip():
                messagebox.showwarning("Missing description", "Enter a description.")
                return
            expenses.add(desc.get().strip(), value, category.get(), kind.get(), entry_date.get().strip())
            self.expense_page()
        ctk.CTkButton(form, text="＋", width=42, command=add_entry).pack(side="left", padx=8)
        self.section(page, "Transaction history")
        for eid, description, value, cat, entry_kind, when in expenses.all_entries():
            color = GREEN if entry_kind == "Income" else RED
            row = ctk.CTkFrame(page, fg_color=CARD, corner_radius=9)
            row.pack(fill="x", padx=5, pady=3)
            ctk.CTkLabel(row, text=f"{description}  •  {cat}  •  {when}",
                         text_color=WHITE, anchor="w").pack(side="left", fill="x", expand=True, padx=12, pady=12)
            ctk.CTkLabel(row, text=f"{'+' if entry_kind == 'Income' else '-'}₹{value:,.2f}",
                         text_color=color).pack(side="left", padx=8)
            ctk.CTkButton(row, text="×", width=28, fg_color="#482833",
                          command=lambda i=eid: (expenses.remove(i), self.expense_page())).pack(side="right", padx=8)

    # Opens files and folders with the operating system
    def open_path(self, path):
        try:
            if platform.system() == "Windows":
                os.startfile(path)
            elif platform.system() == "Darwin":
                subprocess.Popen(["open", path])
            else:
                subprocess.Popen(["xdg-open", path])
        except Exception as error:
            messagebox.showerror("Open failed", str(error))

    # Displays a simple non-destructive folder browser
    def file_page(self):
        page = self.page("File Manager", "Browse folders on your computer. This page does not delete or move files.", "File Manager")
        path = ctk.CTkEntry(page, height=37)
        path.pack(fill="x", padx=5, pady=(0, 8))
        path.insert(0, str(Path.home()))
        listing = ctk.CTkFrame(page, fg_color="transparent")
        listing.pack(fill="both", expand=True, padx=5)
        # Loads the selected folder contents
        def load(folder=None):
            target = folder or path.get().strip()
            try:
                items = file_manager.list_folder(target)
            except (ValueError, OSError) as error:
                messagebox.showerror("Folder unavailable", str(error))
                return
            path.delete(0, "end")
            path.insert(0, str(Path(target).expanduser()))
            for child in listing.winfo_children():
                child.destroy()
            if not items:
                self.empty(listing, "This folder is empty.")
            for name, kind, size, full_path in items:
                row = ctk.CTkFrame(listing, fg_color=CARD, corner_radius=8)
                row.pack(fill="x", pady=3)
                ctk.CTkLabel(row, text=("▰  " if kind == "Folder" else "▧  ") + name,
                             text_color=WHITE, anchor="w").pack(side="left", fill="x", expand=True, padx=10, pady=9)
                ctk.CTkLabel(row, text=size or kind, text_color=MUTED).pack(side="left", padx=7)
                ctk.CTkButton(row, text="Open", width=55, height=27,
                              command=lambda p=full_path: self.open_path(p)).pack(side="right", padx=8)
        controls = ctk.CTkFrame(page, fg_color="transparent")
        controls.pack(fill="x", padx=5, pady=8)
        ctk.CTkButton(controls, text="Go", command=lambda: load()).pack(side="left", padx=3)
        ctk.CTkButton(controls, text="Choose folder", fg_color="#263A59",
                      command=lambda: (lambda p: load(p) if p else None)(filedialog.askdirectory())).pack(side="left", padx=3)
        ctk.CTkButton(controls, text="Parent folder", fg_color="#263A59",
                      command=lambda: load(str(Path(path.get()).parent))).pack(side="left", padx=3)
        load()

    # Displays basic hardware and operating system information
    def system_page(self):
        page = self.page("System Info", "A quick overview of this computer.", "System Info")
        ctk.CTkButton(page, text="↻ Refresh", command=self.system_page).pack(anchor="e", padx=5, pady=5)
        for label, value in system_info.get_info():
            row = ctk.CTkFrame(page, fg_color=CARD, corner_radius=9)
            row.pack(fill="x", padx=5, pady=4)
            ctk.CTkLabel(row, text=label, text_color=MUTED, width=175, anchor="w").pack(side="left", padx=13, pady=12)
            ctk.CTkLabel(row, text=value, text_color=WHITE, anchor="w").pack(side="left", padx=8)


# Launches the application
if __name__ == "__main__":
    app = CommandCenter()
    app.mainloop()
