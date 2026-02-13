import os
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime
import matplotlib.pyplot as plt
from PIL import Image, ImageTk

TEXT = "#0f172a"
MUTED = "#475569"
ACCENT = "#2563eb"

BMI_COLORS = {
    "Underweight": "#f59e0b",
    "Normal": "#16a34a",
    "Overweight": "#ea580c",
    "Obese": "#dc2626"
}

DB_NAME = "bmi_records.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS bmi_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            weight REAL NOT NULL,
            height REAL NOT NULL,
            bmi REAL NOT NULL,
            category TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def insert_record(name, weight, height, bmi, category):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO bmi_history (name, weight, height, bmi, category, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (name, weight, height, bmi, category, datetime.now().strftime("%Y-%m-%d %H:%M")))
    conn.commit()
    conn.close()


def fetch_records(filter_name=None):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    if filter_name and filter_name.strip():
        cur.execute("SELECT * FROM bmi_history WHERE name=? ORDER BY id DESC", (filter_name.strip(),))
    else:
        cur.execute("SELECT * FROM bmi_history ORDER BY id DESC")
    rows = cur.fetchall()
    conn.close()
    return rows


def delete_record(record_id):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("DELETE FROM bmi_history WHERE id=?", (record_id,))
    conn.commit()
    conn.close()

def bmi_category(bmi):
    if bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Normal"
    elif bmi < 30:
        return "Overweight"
    else:
        return "Obese"


def validate_inputs(name, weight_str, height_str):
    if not name.strip():
        return False, "Name cannot be empty."

    try:
        weight = float(weight_str)
        height = float(height_str)
    except ValueError:
        return False, "Weight and Height must be numbers."

    if weight <= 0 or weight > 400:
        return False, "Weight must be between 1 and 400 kg."
    if height <= 0 or height > 2.8:
        return False, "Height must be between 0.5 and 2.8 meters."

    return True, (weight, height)

class AdvancedBMICalculator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("BMI Calculator")
        self.geometry("1000x620")
        self.resizable(False, False)

        base_dir = os.path.dirname(os.path.abspath(__file__))
        bg_path = os.path.join(base_dir, "assets", "bmi_bg.png")

        try:
            img = Image.open(bg_path).resize((1000, 620))
            self.bg_photo = ImageTk.PhotoImage(img)
            bg = tk.Label(self, image=self.bg_photo)
            bg.place(x=0, y=0, relwidth=1, relheight=1)
        except FileNotFoundError:
            self.configure(bg="#f1f5f9")

        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure("TLabel", foreground=TEXT, font=("Segoe UI", 10))
        style.configure("Title.TLabel", foreground=ACCENT, font=("Segoe UI", 18, "bold"))
        style.configure("Card.TLabelframe", padding=12)
        style.configure("Card.TLabelframe.Label", foreground=TEXT, font=("Segoe UI", 10, "bold"))

        self.container = tk.Frame(self, bg="#000000", bd=0)
        self.container.place(x=20, y=20, width=960, height=580)
        self.container.configure(bg="#ffffff") 

        self._build_ui()
        self.refresh_table()

    def _build_ui(self):
        
        ttk.Label(self.container, text=" BMI Calculator", style="Title.TLabel").pack(anchor="w", padx=10, pady=(10, 5))
        ttk.Label(self.container, text=" DB History • Trend Graph", foreground=MUTED, font=("Segoe UI", 10)).pack(anchor="w", padx=12)

        
        input_card = ttk.LabelFrame(self.container, text="Enter Details", style="Card.TLabelframe")
        input_card.pack(fill="x", padx=10, pady=12)

        self.name_var = tk.StringVar()
        self.weight_var = tk.StringVar()
        self.height_var = tk.StringVar()
        self.filter_name_var = tk.StringVar()

        ttk.Label(input_card, text="Name").grid(row=0, column=0, padx=8, pady=6, sticky="w")
        ttk.Entry(input_card, textvariable=self.name_var, width=18).grid(row=0, column=1, padx=8, pady=6)

        ttk.Label(input_card, text="Weight (kg)").grid(row=0, column=2, padx=8, pady=6, sticky="w")
        ttk.Entry(input_card, textvariable=self.weight_var, width=10).grid(row=0, column=3, padx=8, pady=6)

        ttk.Label(input_card, text="Height (m)").grid(row=0, column=4, padx=8, pady=6, sticky="w")
        ttk.Entry(input_card, textvariable=self.height_var, width=10).grid(row=0, column=5, padx=8, pady=6)

        ttk.Button(input_card, text="Calculate & Save", command=self.calculate_and_save).grid(row=0, column=6, padx=10, pady=6)
        ttk.Button(input_card, text="Clear Inputs", command=self.clear_inputs).grid(row=0, column=7, padx=6, pady=6)

        result_card = ttk.LabelFrame(self.container, text="Result", style="Card.TLabelframe")
        result_card.pack(fill="x", padx=10, pady=8)

        self.result_label = ttk.Label(result_card, text="BMI: --   Category: --", font=("Segoe UI", 14, "bold"))
        self.result_label.pack(anchor="w", padx=8, pady=8)

        action_bar = ttk.Frame(self.container)
        action_bar.pack(fill="x", padx=10, pady=(6, 6))

        ttk.Label(action_bar, text="Filter by Name:", foreground=MUTED).pack(side="left")
        ttk.Entry(action_bar, textvariable=self.filter_name_var, width=18).pack(side="left", padx=8)
        ttk.Button(action_bar, text="Apply Filter", command=self.refresh_table).pack(side="left", padx=6)
        ttk.Button(action_bar, text="Show BMI Trend", command=self.show_trend_graph).pack(side="left", padx=6)
        ttk.Button(action_bar, text="Delete Selected", command=self.delete_selected).pack(side="left", padx=6)

        table_card = ttk.LabelFrame(self.container, text="BMI History", style="Card.TLabelframe")
        table_card.pack(fill="both", expand=True, padx=10, pady=(6, 10))

        cols = ("ID", "Name", "Weight", "Height", "BMI", "Category", "DateTime")
        self.tree = ttk.Treeview(table_card, columns=cols, show="headings", height=13)
        for col in cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120)
        self.tree.column("ID", width=50)
        self.tree.column("Category", width=130)
        self.tree.pack(side="left", fill="both", expand=True)

        scroll = ttk.Scrollbar(table_card, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewSelect>>", self.on_select_row)

    def calculate_and_save(self):
        name = self.name_var.get()
        valid, data = validate_inputs(name, self.weight_var.get(), self.height_var.get())
        if not valid:
            messagebox.showerror("Invalid Input", data)
            return

        weight, height = data
        bmi = weight / (height * height)
        bmi_rounded = round(bmi, 2)
        category = bmi_category(bmi)

        self.result_label.config(
            text=f"BMI: {bmi_rounded}   Category: {category}",
            foreground=BMI_COLORS.get(category, TEXT)
        )

        insert_record(name.strip(), weight, height, bmi_rounded, category)
        self.refresh_table()

    def refresh_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        rows = fetch_records(self.filter_name_var.get().strip())
        for row in rows:
            self.tree.insert("", "end", values=row)

    def clear_inputs(self):
        self.name_var.set("")
        self.weight_var.set("")
        self.height_var.set("")
        self.result_label.config(text="BMI: --   Category: --", foreground=TEXT)

    def on_select_row(self, event):
        sel = self.tree.selection()
        if not sel:
            return
        values = self.tree.item(sel[0], "values")
        self.name_var.set(values[1])
        self.weight_var.set(values[2])
        self.height_var.set(values[3])
        
        self.result_label.config(
            text=f"BMI: {values[4]}   Category: {values[5]}",
            foreground=BMI_COLORS.get(values[5], TEXT)
        )

    def delete_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("No Selection", "Select a row to delete.")
            return
        record_id = self.tree.item(sel[0], "values")[0]
        delete_record(record_id)
        self.refresh_table()

    def show_trend_graph(self):
        name = self.filter_name_var.get().strip()
        if not name:
            messagebox.showwarning("Name Required", "Enter a name in Filter to plot trend graph.")
            return

        rows = fetch_records(name)
        if not rows:
            messagebox.showinfo("No Data", f"No records found for '{name}'.")
            return

        rows = list(reversed(rows))
        dates = [r[6] for r in rows]
        bmis = [float(r[4]) for r in rows]

        plt.figure()
        plt.plot(dates, bmis, marker="o")
        plt.xticks(rotation=45, ha="right")
        plt.title(f"BMI Trend for {name}")
        plt.xlabel("Date & Time")
        plt.ylabel("BMI")
        plt.tight_layout()
        plt.show()


if __name__ == "__main__":
    init_db()
    app = AdvancedBMICalculator()
    app.mainloop()
