import tkinter as tk
from tkinter import ttk, messagebox
import secrets
import string

SIMILAR_CHARS = set("O0oIl1|")
AMBIGUOUS_SYMBOLS = set("{}[]()/\\'\"`~,;:.<>")

def strength_label(length, sets_count):
    score = 0
    if length >= 12: score += 2
    elif length >= 8: score += 1

    if sets_count >= 3: score += 2
    elif sets_count == 2: score += 1

    if length >= 16 and sets_count >= 3:
        return "Strong", "#16a34a"
    if score >= 3:
        return "Medium", "#f59e0b"
    return "Weak", "#dc2626"


def build_pool(use_lower, use_upper, use_digits, use_symbols,
               exclude_similar, exclude_ambiguous):
    pools = {}

    if use_lower:
        pools["lower"] = set(string.ascii_lowercase)
    if use_upper:
        pools["upper"] = set(string.ascii_uppercase)
    if use_digits:
        pools["digits"] = set(string.digits)
    if use_symbols:
        pools["symbols"] = set("!@#$%^&*-_=+?")  

    
    for k in list(pools.keys()):
        if exclude_similar:
            pools[k] -= SIMILAR_CHARS
        if exclude_ambiguous:
            pools[k] -= AMBIGUOUS_SYMBOLS
        if not pools[k]:
            del pools[k]
    all_chars = set()
    for s in pools.values():
        all_chars |= s

    return pools, list(all_chars)


def generate_password(length, pools, allowed_chars, enforce_rules=True):
    if length <= 0:
        raise ValueError("Length must be greater than 0.")
    if not pools or not allowed_chars:
        raise ValueError("Select at least one character type (or reduce exclusions).")

    chosen = []

    if enforce_rules:
        if length < len(pools):
            raise ValueError(f"Length must be at least {len(pools)} to satisfy selected rules.")
        for cat, chars_set in pools.items():
            chosen.append(secrets.choice(list(chars_set)))
    while len(chosen) < length:
        chosen.append(secrets.choice(allowed_chars))

    secrets.SystemRandom().shuffle(chosen)
    return "".join(chosen)

class PasswordGeneratorApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Advanced Password Generator")
        self.geometry("720x460")
        self.resizable(False, False)

        self._setup_style()
        self._build_ui()

    def _setup_style(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Title.TLabel", font=("Segoe UI", 18, "bold"), foreground="#2563eb")
        style.configure("Card.TLabelframe.Label", font=("Segoe UI", 10, "bold"))
        style.configure("Big.TButton", font=("Segoe UI", 10, "bold"))
        style.configure("Out.TEntry", font=("Consolas", 12))

    def _build_ui(self):
        top = ttk.Frame(self, padding=14)
        top.pack(fill="x")

        ttk.Label(top, text="Password Generator", style="Title.TLabel").pack(anchor="w")
        ttk.Label(top, text="Generate strong passwords with rules + copy to clipboard.",
                  foreground="#475569").pack(anchor="w", pady=(4, 0))

        card = ttk.LabelFrame(self, text="Options", padding=12, style="Card.TLabelframe")
        card.pack(fill="x", padx=14, pady=12)

        self.length_var = tk.IntVar(value=12)
        ttk.Label(card, text="Length:").grid(row=0, column=0, sticky="w")
        self.length_scale = ttk.Scale(card, from_=6, to=32, orient="horizontal",
                                      command=self._on_length_change)
        self.length_scale.set(self.length_var.get())
        self.length_scale.grid(row=0, column=1, sticky="we", padx=10)

        self.length_label = ttk.Label(card, text="12", width=4)
        self.length_label.grid(row=0, column=2, sticky="w")

        self.lower_var = tk.BooleanVar(value=True)
        self.upper_var = tk.BooleanVar(value=True)
        self.digits_var = tk.BooleanVar(value=True)
        self.symbols_var = tk.BooleanVar(value=False)

        ttk.Checkbutton(card, text="Lowercase (a-z)", variable=self.lower_var).grid(row=1, column=0, sticky="w", pady=(10, 0))
        ttk.Checkbutton(card, text="Uppercase (A-Z)", variable=self.upper_var).grid(row=1, column=1, sticky="w", pady=(10, 0))
        ttk.Checkbutton(card, text="Digits (0-9)", variable=self.digits_var).grid(row=2, column=0, sticky="w")
        ttk.Checkbutton(card, text="Symbols (!@#$...)", variable=self.symbols_var).grid(row=2, column=1, sticky="w")

        self.enforce_var = tk.BooleanVar(value=True)
        self.exclude_similar_var = tk.BooleanVar(value=True)
        self.exclude_ambiguous_var = tk.BooleanVar(value=False)

        ttk.Checkbutton(card, text="Enforce rules (at least 1 from each selected type)",
                        variable=self.enforce_var).grid(row=3, column=0, columnspan=2, sticky="w", pady=(10, 0))
        ttk.Checkbutton(card, text="Exclude similar chars (O/0, l/1, I)",
                        variable=self.exclude_similar_var).grid(row=4, column=0, columnspan=2, sticky="w")
        ttk.Checkbutton(card, text="Exclude ambiguous symbols ({ } [ ] ...)",
                        variable=self.exclude_ambiguous_var).grid(row=5, column=0, columnspan=2, sticky="w")

        card.columnconfigure(1, weight=1)

        out_card = ttk.LabelFrame(self, text="Generated Password", padding=12, style="Card.TLabelframe")
        out_card.pack(fill="x", padx=14, pady=8)

        self.password_var = tk.StringVar()
        self.out_entry = ttk.Entry(out_card, textvariable=self.password_var, style="Out.TEntry")
        self.out_entry.pack(fill="x", padx=6, pady=6)

        bottom = ttk.Frame(self, padding=14)
        bottom.pack(fill="x")

        self.strength_var = tk.StringVar(value="Strength: —")
        self.strength_label = ttk.Label(bottom, textvariable=self.strength_var, font=("Segoe UI", 11, "bold"))
        self.strength_label.pack(side="left")

        ttk.Button(bottom, text="Generate", style="Big.TButton", command=self.on_generate).pack(side="right", padx=6)
        ttk.Button(bottom, text="Copy", style="Big.TButton", command=self.on_copy).pack(side="right", padx=6)
        ttk.Button(bottom, text="Clear", command=self.on_clear).pack(side="right", padx=6)

        self.on_generate()

    def _on_length_change(self, _=None):
        val = int(float(self.length_scale.get()))
        self.length_var.set(val)
        self.length_label.config(text=str(val))

    def on_generate(self):
        try:
            length = self.length_var.get()

            pools, allowed_chars = build_pool(
                use_lower=self.lower_var.get(),
                use_upper=self.upper_var.get(),
                use_digits=self.digits_var.get(),
                use_symbols=self.symbols_var.get(),
                exclude_similar=self.exclude_similar_var.get(),
                exclude_ambiguous=self.exclude_ambiguous_var.get()
            )

            pwd = generate_password(
                length=length,
                pools=pools,
                allowed_chars=allowed_chars,
                enforce_rules=self.enforce_var.get()
            )

            self.password_var.set(pwd)

            sets_count = len(pools)
            label, color = strength_label(length, sets_count)
            self.strength_var.set(f"Strength: {label}")
            self.strength_label.config(foreground=color)

        except Exception as e:
            messagebox.showerror("Cannot Generate Password", str(e))

    def on_copy(self):
        pwd = self.password_var.get()
        if not pwd:
            messagebox.showwarning("Nothing to Copy", "Generate a password first.")
            return
        self.clipboard_clear()
        self.clipboard_append(pwd)
        self.update() 
        messagebox.showinfo("Copied", "Password copied to clipboard!")

    def on_clear(self):
        self.password_var.set("")
        self.strength_var.set("Strength: —")
        self.strength_label.config(foreground="#111827")

    def run(self):
        self.mainloop()


if __name__ == "__main__":
    PasswordGeneratorApp().run()
