import json
import tkinter as tk
from tkinter import ttk, messagebox
import random
import time
import threading
import pyttsx3

# =========================
# VOICE ENGINE SETUP
# =========================
engine = pyttsx3.init()
engine.setProperty('rate', 150)
engine.setProperty('volume', 1.0)
voice_lock = threading.Lock()

def speak(text):
    def run():
        with voice_lock:
            engine.say(text)
            engine.runAndWait()
    threading.Thread(target=run, daemon=True).start()

# =========================
# LOAD JSON FILES (if exist)
# =========================
try:
    with open("IP3.json", "r") as f:
        warehouse_data = json.load(f)
    warehouses = warehouse_data.get("warehouses", [])
except:
    warehouses = []

try:
    with open("Sack.json", "r") as f:
        sack_data = json.load(f)
    sacks = sack_data.get("sacks", [])
except:
    sacks = []

# =========================
# DUMMY RETAILER DATA
# =========================
shops = [{"shop_id": f"ARD {i+1}", "location": f"Location {i+1}"} for i in range(50)]
grain_types = ["Wheat", "Rice", "Maize"]

for shop in shops:
    for i in range(random.randint(5, 15)):
        sack = {
            "sack_id": f"{shop['shop_id']}-S{i+1:03d}",
            "grain_type": random.choice(grain_types),
            "total_mass": random.randint(50, 500),
            "moisture_level": round(random.uniform(10, 20), 2),
            "pest_detection": random.choice(["Yes", "No"]),
            "quality_grade": random.choice(["A", "B", "C"]),
            "temperature": round(random.uniform(20, 35),1),
            "humidity": round(random.uniform(40, 70),1),
            "vehicle_no": f"KL-{random.randint(1,99):02d}-AB-{random.randint(1000,9999)}",
            "dispatch_warehouse": f"WH-{random.randint(1,20)}",
            "dispatch_time": time.strftime("%d-%m-%Y %H:%M:%S", time.localtime(time.time() - random.randint(0,100000))),
            "shop_id": shop["shop_id"],
            "received": random.choice([True, False])
        }
        sacks.append(sack)

# =========================
# UTILITY: SORT COLUMN
# =========================
def sort_column(tree, col, reverse):
    try:
        l = [(tree.set(k, col), k) for k in tree.get_children('')]
        try:
            l.sort(reverse=reverse, key=lambda t: float(t[0]))
        except:
            l.sort(reverse=reverse, key=lambda t: t[0])
        for index, (val, k) in enumerate(l):
            tree.move(k, '', index)
        tree.heading(col, command=lambda: sort_column(tree, col, not reverse))
    except Exception as e:
        print("Sort error:", e)

# =========================
# GOVERNMENT FUNCTIONS
# =========================
def enrich_sack(sack):
    sack.setdefault("grain_type", random.choice(["Wheat", "Rice", "Maize", "Barley"]))
    sack.setdefault("quantity", random.randint(50, 500))
    sack.setdefault("moisture", round(random.uniform(10.5, 25.8), 1))
    sack.setdefault("temperature", round(random.uniform(22, 30), 1))
    sack.setdefault("battery", random.randint(40, 100))
    sack.setdefault("pest", random.choice(["No Pest", "Pest Detected"]))
    sack.setdefault("condition", random.choice(["Good", "Edible", "Dispose"]))
    sack.setdefault("sack_id", sack.get("sack_id", f"{random.randint(1,999):03d}"))
    sack.setdefault("inspection_history", [])
    sack.setdefault("allocated", False)
    sack.setdefault("qr_passed", False)
    sack.setdefault("gps_location", "N/A")
    return sack

for sack in sacks:
    enrich_sack(sack)

# === Government Dashboard & Inspection ===
def sack_inspection_popup(parent, sack):
    enrich_sack(sack)
    speak(f"Opening inspection for sack {sack['sack_id']}.")
    pop = tk.Toplevel(parent)
    pop.title(f"Sack {sack['sack_id']} Inspection")
    pop.geometry("700x450")
    pop.configure(bg="#E8F0FE")

    header = tk.Frame(pop, bg="#1E4D8B", height=50)
    header.pack(fill="x")
    tk.Label(header, text=f"Sack {sack['sack_id']} Details",
             bg="#1E4D8B", fg="white", font=("Arial",16,"bold")).pack(pady=10)

    body = tk.Frame(pop, bg="#D0E4FF")
    body.pack(fill="both", expand=True, padx=20, pady=20)

    cards = [
        ("Grain Type", "grain_type"),
        ("Quantity (Kg)", "quantity"),
        ("Moisture (%)", "moisture"),
        ("Temperature (°C)", "temperature"),
        ("Battery (%)", "battery"),
        ("Pest Control", "pest"),
        ("Condition", "condition"),
        ("GPS Location", "gps_location")
    ]

    progress_widgets = {}

    for i, (label_text, key) in enumerate(cards):
        frame = tk.Frame(body, bg="#CCE0FF", bd=1, relief="solid", padx=10, pady=5)
        frame.grid(row=i//2, column=i%2, padx=10, pady=10, sticky="nsew")
        tk.Label(frame, text=label_text, font=("Arial",12,"bold"), bg="#CCE0FF").pack(anchor="w")

        if key in ["moisture", "temperature", "battery"]:
            pb = ttk.Progressbar(frame, length=180)
            pb.pack(pady=5)
            style_name = f"{key}.Horizontal.TProgressbar"
            style = ttk.Style()
            style.configure(style_name, troughcolor='#D0E4FF', background='green')
            pb.config(style=style_name)
            lbl = tk.Label(frame, font=("Arial",11), bg="#CCE0FF")
            lbl.pack()
            progress_widgets[key] = (pb, lbl, style_name, frame)
        else:
            lbl = tk.Label(frame, font=("Arial",12), bg="#CCE0FF")
            lbl.pack()
            progress_widgets[key] = lbl

    def refresh_values():
        sack["moisture"] = round(random.uniform(10, 28),1)
        sack["temperature"] = round(random.uniform(22, 32),1)
        sack["battery"] = max(0, sack["battery"] - random.randint(0,3))
        sack["gps_location"] = sack.get("gps_location","N/A")

        for key, widget in progress_widgets.items():
            if key=="moisture":
                val = sack["moisture"]
                pb, lbl, style_name, frame = widget
                pb['value'] = val
                pb['maximum'] = 100
                color = 'red' if val>20 else 'green'
                ttk.Style().configure(style_name, background=color)
                lbl.config(text=f"{val} {'🔴' if val>20 else '🟢'}")
            elif key=="battery":
                val = sack["battery"]
                pb, lbl, style_name, frame = widget
                pb['value'] = val
                pb['maximum'] = 100
                color = 'red' if val<50 else 'green'
                ttk.Style().configure(style_name, background=color)
                lbl.config(text=f"{val} {'🔴' if val<50 else '🟢'}")
            elif key=="temperature":
                val = sack["temperature"]
                pb, lbl, style_name, frame = widget
                pb['value'] = val
                pb['maximum'] = 50
                ttk.Style().configure(style_name, background='blue')
                lbl.config(text=f"{val} °C")
            else:
                widget.config(text=sack[key])

        sack['inspection_history'].append({
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "moisture": sack["moisture"],
            "temperature": sack["temperature"],
            "battery": sack["battery"]
        })

        pop.after(7000, refresh_values)

    refresh_values()

# =========================
# RETAILER FUNCTIONS
# =========================
def open_retailer_dashboard():
    speak("Opening Retailer Dashboard.")
    dash = tk.Toplevel()
    dash.title("Retailer Dashboard")
    dash.geometry("1200x700")
    dash.configure(bg="#CCE0FF")

    header = tk.Frame(dash, bg="#1E4D8B", height=70)
    header.pack(fill="x")
    tk.Label(header, text="Retailer Dashboard", bg="#1E4D8B",
             fg="white", font=("Arial", 16, "bold")).pack(padx=20, pady=20, anchor="w")

    columns = ["Shop ID", "Total Sacks"] + grain_types + ["Location"]
    tree = ttk.Treeview(dash, columns=columns, show="headings", height=20)
    tree.pack(padx=20, pady=10, fill="x")

    for col in columns:
        tree.heading(col, text=col, command=lambda c=col: sort_column(tree, c, False))
        tree.column(col, width=130, anchor="center")

    for shop in shops:
        ws = [s for s in sacks if s["shop_id"] == shop["shop_id"]]
        total = len(ws)
        grain_qty = {g:0 for g in grain_types}
        for s in ws:
            grain_qty[s["grain_type"]] += s["total_mass"]
        row = [shop["shop_id"], total] + [grain_qty[g] for g in grain_types] + [shop["location"]]
        tree.insert("", "end", values=row)

# =========================
# ROOT GUI
# =========================
root = tk.Tk()
root.title("Smart Sack Monitoring System")
root.geometry("520x320")
root.configure(bg="#CCE0FF")

header = tk.Frame(root, bg="#1E4D8B", height=80)
header.pack(fill="x")
tk.Label(header, text="SMART SACK MONITORING SYSTEM", bg="#1E4D8B", fg="white",
         font=("Arial",16,"bold")).pack(pady=(10,0))
tk.Label(header, text="Government & Retail Grain Safety Platform", bg="#1E4D8B",
         fg="#D9E6FF", font=("Arial",10)).pack()

tk.Label(root, text="Select Access Type", bg="#CCE0FF", font=("Arial",14,"bold")).pack(pady=10)

tk.Button(root, text="🏛  Government Employee", font=("Arial",12,"bold"),
          bg="#99CCFF", width=30, height=2, command=lambda: open_warehouse_dashboard()).pack(pady=5)
tk.Button(root, text="🛒  Retailer", font=("Arial",12,"bold"),
          bg="#66B2FF", width=30, height=2, command=open_retailer_dashboard).pack(pady=5)

tk.Label(root, text="Powered by Smart Sack Sensor Network", bg="#CCE0FF",
         fg="#666666", font=("Arial",9)).pack(side="bottom", pady=10)

speak("Welcome to the Smart Sack Monitoring System. Please select either Government Employee or Retailer access to continue.")

root.mainloop()
