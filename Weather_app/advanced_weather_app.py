import tkinter as tk
from tkinter import ttk, messagebox
import requests
from datetime import datetime

ACCENT = "#2563eb"      
BG = "#f5f7fb"          
CARD = "#ffffff"        
TEXT = "#111827"        
MUTED = "#6b7280"       


def safe_get(url, timeout=12):
    r = requests.get(url, timeout=timeout)
    r.raise_for_status()
    return r.json()

WEATHER_CODE = {
    0: ("Clear sky", "☀️"),
    1: ("Mainly clear", "🌤️"),
    2: ("Partly cloudy", "⛅"),
    3: ("Overcast", "☁️"),
    45: ("Fog", "🌫️"),
    48: ("Rime fog", "🌫️"),
    51: ("Light drizzle", "🌦️"),
    53: ("Moderate drizzle", "🌦️"),
    55: ("Dense drizzle", "🌧️"),
    61: ("Slight rain", "🌧️"),
    63: ("Moderate rain", "🌧️"),
    65: ("Heavy rain", "⛈️"),
    71: ("Slight snow", "🌨️"),
    73: ("Moderate snow", "🌨️"),
    75: ("Heavy snow", "❄️"),
    80: ("Rain showers", "🌦️"),
    81: ("Heavy showers", "🌧️"),
    82: ("Violent showers", "⛈️"),
    95: ("Thunderstorm", "⛈️"),
    99: ("Thunderstorm hail", "⛈️"),
}

def wc_desc_icon(code: int):
    return WEATHER_CODE.get(code, ("Unknown", "❓"))

def geocode_city(name: str):
    url = f"https://geocoding-api.open-meteo.com/v1/search?name={requests.utils.quote(name)}&count=5&language=en&format=json"
    data = safe_get(url)
    return data.get("results", [])

def gps_like_auto_detect():
    data = safe_get("https://ipapi.co/json/")
    label = ", ".join([x for x in [data.get("city"), data.get("region"), data.get("country_name")] if x])
    lat = data.get("latitude")
    lon = data.get("longitude")
    return label, lat, lon

def fetch_forecast(lat, lon, use_fahrenheit=False):
    temp_unit = "fahrenheit" if use_fahrenheit else "celsius"
    wind_unit = "mph" if use_fahrenheit else "kmh"

    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        "&timezone=auto"
        "&current=temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code"
        "&hourly=temperature_2m,relative_humidity_2m,precipitation_probability,weather_code,wind_speed_10m"
        "&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max,weather_code,wind_speed_10m_max"
        f"&temperature_unit={temp_unit}"
        f"&wind_speed_unit={wind_unit}"
    )
    return safe_get(url)

class AdvancedWeatherApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Advanced Weather App (GUI)")
        self.geometry("1120x680")
        self.resizable(False, False)

        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        self.configure(bg=BG)
        s = self.style
        s.configure("TFrame", background=BG)
        s.configure("TLabel", background=BG, foreground=TEXT, font=("Segoe UI", 10))
        s.configure("Header.TLabel", font=("Segoe UI", 18, "bold"), foreground=ACCENT, background=BG)
        s.configure("Sub.TLabel", font=("Segoe UI", 11), foreground=MUTED, background=BG)
        s.configure("Card.TLabelframe", background=CARD)
        s.configure("Card.TLabelframe.Label", background=BG, foreground=TEXT, font=("Segoe UI", 10, "bold"))
        s.configure("Accent.TButton", font=("Segoe UI", 10, "bold"))

        self.unit_var = tk.StringVar(value="C")
        self.city_var = tk.StringVar()
        self.place_var = tk.StringVar()
        self.places = []
        self.lat = None
        self.lon = None
        self._build_ui()

    def _build_ui(self):
        top = ttk.Frame(self, padding=12)
        top.pack(fill="x")

        ttk.Label(top, text="Enter Location (City):", font=("Segoe UI", 10, "bold")).grid(row=0, column=0, sticky="w")
        ttk.Entry(top, textvariable=self.city_var, width=34).grid(row=0, column=1, padx=10)
        ttk.Button(top, text="Search", command=self.search_city).grid(row=0, column=2, padx=6)
        ttk.Button(top, text="Auto Detect (GPS-like)", command=self.auto_detect).grid(row=0, column=3, padx=6)
        ttk.Label(top, text="Unit:", font=("Segoe UI", 10, "bold")).grid(row=0, column=4, padx=(25, 6))
        ttk.Radiobutton(top, text="°C", value="C", variable=self.unit_var, command=self.refresh_if_ready).grid(row=0, column=5)
        ttk.Radiobutton(top, text="°F", value="F", variable=self.unit_var, command=self.refresh_if_ready).grid(row=0, column=6)
        ttk.Label(top, text="Matched Places:", font=("Segoe UI", 10, "bold")).grid(row=1, column=0, sticky="w", pady=(10, 0))
        self.place_combo = ttk.Combobox(top, textvariable=self.place_var, width=60, state="readonly")
        self.place_combo.grid(row=1, column=1, columnspan=3, sticky="w", padx=10, pady=(10, 0))
        self.place_combo.bind("<<ComboboxSelected>>", self.on_place_selected)

        ttk.Button(top, text="Get Weather", command=self.get_weather).grid(row=1, column=4, columnspan=3, padx=6, pady=(10, 0), sticky="e")

        card = ttk.LabelFrame(self, text="Current Conditions", padding=14, style="Card.TLabelframe")
        card.pack(fill="x", padx=12, pady=10)
        self.current_title = ttk.Label(card, text="☁️  Weather", style="Header.TLabel")
        self.current_title.grid(row=0, column=0, sticky="w")
        self.current_details = ttk.Label(card, text="—", font=("Segoe UI", 11))
        self.current_details.grid(row=1, column=0, sticky="w", pady=(6, 0))
        self.current_more = ttk.Label(card, text="—", font=("Segoe UI", 11))
        self.current_more.grid(row=2, column=0, sticky="w", pady=(6, 0))

        mid = ttk.Frame(self, padding=12)
        mid.pack(fill="both", expand=True)

        hourly_frame = ttk.LabelFrame(mid, text="Hourly Forecast (Next 24 Hours)", padding=8)
        hourly_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        self.hourly_tree = ttk.Treeview(
            hourly_frame,
            columns=("time", "icon", "temp", "humidity", "wind", "pop", "condition"),
            show="headings",
            height=16
        )
        cols_w = [
            ("time", 170), ("icon", 60), ("temp", 90), ("humidity", 90),
            ("wind", 90), ("pop", 120), ("condition", 220)
        ]
        for col, w in cols_w:
            self.hourly_tree.heading(col, text=col.upper())
            self.hourly_tree.column(col, width=w)
        self.hourly_tree.pack(side="left", fill="both", expand=True)

        hscroll = ttk.Scrollbar(hourly_frame, orient="vertical", command=self.hourly_tree.yview)
        self.hourly_tree.configure(yscrollcommand=hscroll.set)
        hscroll.pack(side="right", fill="y")

        daily_frame = ttk.LabelFrame(mid, text="Daily Forecast (7 Days)", padding=8)
        daily_frame.grid(row=0, column=1, sticky="nsew")

        self.daily_tree = ttk.Treeview(
            daily_frame,
            columns=("date", "icon", "min", "max", "windmax", "pop", "condition"),
            show="headings",
            height=16
        )
        cols_w2 = [
            ("date", 140), ("icon", 60), ("min", 80), ("max", 80),
            ("windmax", 100), ("pop", 140), ("condition", 220)
        ]
        for col, w in cols_w2:
            self.daily_tree.heading(col, text=col.upper())
            self.daily_tree.column(col, width=w)
        self.daily_tree.pack(side="left", fill="both", expand=True)

        dscroll = ttk.Scrollbar(daily_frame, orient="vertical", command=self.daily_tree.yview)
        self.daily_tree.configure(yscrollcommand=dscroll.set)
        dscroll.pack(side="right", fill="y")

        self.status = ttk.Label(self, text="Tip: Search a city → choose place → Get Weather.", padding=10)
        self.status.pack(fill="x")

        mid.columnconfigure(0, weight=1)
        mid.columnconfigure(1, weight=1)

    def set_status(self, msg: str):
        self.status.config(text=msg)

    def _clear_tree(self, tree):
        for item in tree.get_children():
            tree.delete(item)

    def search_city(self):
        name = self.city_var.get().strip()
        if not name:
            messagebox.showwarning("Input Needed", "Enter a city name (e.g., Chennai, Bengaluru).")
            return
        try:
            self.set_status("Searching places...")
            self.update_idletasks()

            results = geocode_city(name)
            if not results:
                self.places = []
                self.place_combo["values"] = []
                self.place_var.set("")
                self.set_status("No matching places found.")
                messagebox.showinfo("No Results", "No matching places found. Try a different spelling.")
                return

            self.places = results
            values = []
            for r in results:
                parts = [r.get("name"), r.get("admin1"), r.get("country")]
                values.append(", ".join([p for p in parts if p]))

            self.place_combo["values"] = values
            self.place_var.set(values[0])
            self.place_combo.current(0)
            self.on_place_selected()
            self.set_status("Select a place and click Get Weather.")

        except requests.RequestException as e:
            self.set_status("Network error while searching.")
            messagebox.showerror("Network Error", f"Could not search places.\n\n{e}")

    def on_place_selected(self, event=None):
        idx = self.place_combo.current()
        if idx < 0 and self.places:
            idx = 0
        if idx >= 0 and self.places:
            chosen = self.places[idx]
            self.lat = chosen.get("latitude")
            self.lon = chosen.get("longitude")
        else:
            self.lat = None
            self.lon = None

    def auto_detect(self):
        try:
            self.set_status("Auto-detecting location (GPS-like)...")
            self.update_idletasks()

            label, lat, lon = gps_like_auto_detect()
            if lat is None or lon is None:
                raise ValueError("Could not detect location.")
            self.lat, self.lon = lat, lon

            self.city_var.set(label)
            self.place_combo["values"] = [label]
            self.place_var.set(label)
            self.place_combo.current(0)

            self.set_status("Auto-detected. Click Get Weather.")

        except Exception as e:
            self.set_status("Auto-detect failed.")
            messagebox.showerror("Auto Detect Failed", f"Could not auto-detect location.\n\n{e}")

    def refresh_if_ready(self):
        if self.lat is not None and self.lon is not None:
            if len(self.hourly_tree.get_children()) > 0 or len(self.daily_tree.get_children()) > 0:
                self.get_weather()

    def get_weather(self):
        if self.lat is None or self.lon is None:
            messagebox.showwarning("Select Location", "Search a city and select a place (or use Auto Detect).")
            return
        try:
            self.set_status("Fetching weather data...")
            self.update_idletasks()

            use_f = self.unit_var.get() == "F"
            unit_temp = "°F" if use_f else "°C"
            unit_wind = "mph" if use_f else "km/h"

            data = fetch_forecast(self.lat, self.lon, use_fahrenheit=use_f)

            current = data.get("current", {})
            temp = current.get("temperature_2m", None)
            hum = current.get("relative_humidity_2m", None)
            wind = current.get("wind_speed_10m", None)
            wcode = int(current.get("weather_code", -1))
            desc, icon = wc_desc_icon(wcode)

            place = self.place_var.get().strip() or self.city_var.get().strip() or "Selected Location"
            self.current_title.config(text=f"{icon}  {place}")
            self.current_details.config(text=f"{desc} | Temperature: {temp}{unit_temp}")
            self.current_more.config(text=f"Humidity: {hum}% | Wind: {wind} {unit_wind}")

            self._clear_tree(self.hourly_tree)
            hourly = data.get("hourly", {})
            h_time = hourly.get("time", [])
            h_temp = hourly.get("temperature_2m", [])
            h_hum = hourly.get("relative_humidity_2m", [])
            h_pop = hourly.get("precipitation_probability", [])
            h_code = hourly.get("weather_code", [])
            h_wind = hourly.get("wind_speed_10m", [])

            max_rows = min(24, len(h_time))
            for i in range(max_rows):
                t = h_time[i]
                try:
                    dt = datetime.fromisoformat(t)
                    t_fmt = dt.strftime("%d-%b %I:%M %p")
                except Exception:
                    t_fmt = t

                d, ic = wc_desc_icon(int(h_code[i]) if i < len(h_code) else -1)
                row = (
                    t_fmt,
                    ic,
                    f"{h_temp[i]}{unit_temp}",
                    f"{h_hum[i]}%",
                    f"{h_wind[i]} {unit_wind}",
                    f"{h_pop[i]}%",
                    d
                )
                self.hourly_tree.insert("", "end", values=row)

            self._clear_tree(self.daily_tree)
            daily = data.get("daily", {})
            d_time = daily.get("time", [])
            d_min = daily.get("temperature_2m_min", [])
            d_max = daily.get("temperature_2m_max", [])
            d_pop = daily.get("precipitation_probability_max", [])
            d_code = daily.get("weather_code", [])
            d_wind = daily.get("wind_speed_10m_max", [])

            max_days = min(7, len(d_time))
            for i in range(max_days):
                day = d_time[i]
                try:
                    dt = datetime.fromisoformat(day)
                    day_fmt = dt.strftime("%d-%b-%Y")
                except Exception:
                    day_fmt = day

                d, ic = wc_desc_icon(int(d_code[i]) if i < len(d_code) else -1)
                row = (
                    day_fmt,
                    ic,
                    f"{d_min[i]}{unit_temp}",
                    f"{d_max[i]}{unit_temp}",
                    f"{d_wind[i]} {unit_wind}",
                    f"{d_pop[i]}%",
                    d
                )
                self.daily_tree.insert("", "end", values=row)

            self.set_status("Done! Current + Hourly + Daily forecast displayed with icons & wind speed.")

        except requests.RequestException as e:
            self.set_status("Network/API error.")
            messagebox.showerror("Network Error", f"Could not fetch weather data.\n\n{e}")
        except Exception as e:
            self.set_status("Unexpected error.")
            messagebox.showerror("Error", f"Something went wrong.\n\n{e}")


if __name__ == "__main__":
    app = AdvancedWeatherApp()
    app.mainloop()
