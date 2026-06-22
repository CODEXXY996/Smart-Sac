import tkinter as tk
from tkinter import ttk, messagebox
import random
import threading
import pyttsx3

# ======================================================
# VOICE ENGINE
# ======================================================
engine = pyttsx3.init()
engine.setProperty("rate", 150)

def speak(text):
    def run():
        engine.say(text)
        engine.runAndWait()
    threading.Thread(target=run, daemon=True).start()

# ======================================================
# SAMPLE DATA (SIMULATED BACKEND)
# ======================================================
WAREHOUSES = [
    {"id": "WH-101", "location": "Trivandrum"},
    {"id": "WH-102", "location": "Kochi"},
]

SACKS = [
    {"sack_id": "S-001", "warehouse": "WH-101"},
    {"sack_id": "S-002", "warehouse": "WH-101"},
    {"sack_id": "S-003", "warehouse": "WH-102"},
]

def enrich_sack(s):
    s["grain"] = random.choice(["Rice", "Wheat"])
    s["weight"] = random.randint(45, 55)
    s["moisture"] = round(random.uniform(10, 25), 1)
    s["temperature"] = round(random.uniform(20, 35), 1)
    s["pest"] = random.choice(["No Pest", "Pest Detected"])
    s["condition"] = random.choice(["Good", "Edible", "Dispose"])
    return s

for s in SACKS:
    enrich_sack(s)

# ======================================================
# GOVERNMENT MODULE
# ======================================================
def government_dashboard():
    win = tk.Toplevel(root)
    win.title("Government Employee Dashboard")
    win.geometry("900x500")

    speak("Government dashboard opened")

    tk.Label(
        win,
        text="Government Warehouse Overview",
        font=("Arial", 16, "bold")
    ).pack(pady=10)

    cols = ("Warehouse ID", "Location", "Total Sacks")
    tree = ttk.Treeview(win, columns=cols, show="headings", height=10)
    for c in cols:
        tree.heading(c, text=c)
        tree.column(c, width=200, anchor="center")
    tree.pack(pady=10)

    for w in WAREHOUSES:
        total = len([s for s in SACKS if s["warehouse"] == w["id"]])
        tree.insert("", "end", values=(w["id"], w["location"], total))

    def inspect_warehouse():
        sel = tree.focus()
        if not sel:
            messagebox.showwarning("Select", "Select a warehouse")
            return

        wid = tree.item(sel)["values"][0]
        inspect_window(wid)

    tk.Button(
        win,
        text="INSPECT WAREHOUSE",
        font=("Arial", 12, "bold"),
        width=25,
        command=inspect_warehouse
    ).pack(pady=10)

# ======================================================
# SACK INSPECTION (COMMON)
# ======================================================
def inspect_window(warehouse_id):
    win = tk.Toplevel(root)
    win.title(f"Warehouse {warehouse_id} Inspection")
    win.geometry("1000x500")

    speak(f"Inspecting warehouse {warehouse_id}")

    cols = (
        "Sack ID", "Grain", "Weight (kg)",
        "Moisture %", "Temp °C", "Pest", "Condition"
    )
    tree = ttk.Treeview(win, columns=cols, show="headings")
    for c in cols:
        tree.heading(c, text=c)
        tree.column(c, width=120, anchor="center")
    tree.pack(fill="both", expand=True, pady=10)

    for s in SACKS:
        if s["warehouse"] == warehouse_id:
            tree.insert("", "end", values=(
                s["sack_id"], s["grain"], s["weight"],
                s["moisture"], s["temperature"],
                s["pest"], s["condition"]
            ))

# ======================================================
# RETAILER MODULE
# ======================================================
def retailer_dashboard():
    win = tk.Toplevel(root)
    win.title("Retailer Dashboard")
    win.geometry("900x500")

    speak("Retailer dashboard opened")

    tk.Label(
        win,
        text="Retailer Sack Management",
        font=("Arial", 16, "bold")
    ).pack(pady=10)

    cols = (
        "Sack ID", "Warehouse",
        "Grain", "Weight", "Condition"
    )
    tree = ttk.Treeview(win, columns=cols, show="headings")
    for c in cols:
        tree.heading(c, text=c)
        tree.column(c, width=160, anchor="center")
    tree.pack(fill="both", expand=True, pady=10)

    for s in SACKS:
        tree.insert("", "end", values=(
            s["sack_id"], s["warehouse"],
            s["grain"], s["weight"],
            s["condition"]
        ))

    def inspect_sack():
        sel = tree.focus()
        if not sel:
            messagebox.showwarning("Select", "Select a sack")
            return
        values = tree.item(sel)["values"]
        messagebox.showinfo(
            "Sack Inspection",
            f"Sack ID: {values[0]}\n"
            f"Grain: {values[2]}\n"
            f"Weight: {values[3]} kg\n"
            f"Condition: {values[4]}"
        )

    tk.Button(
        win,
        text="INSPECT SELECTED SACK",
        font=("Arial", 12, "bold"),
        width=30,
        command=inspect_sack
    ).pack(pady=10)

# ======================================================
# MAIN LAUNCHER
# ======================================================
root = tk.Tk()
root.title("Smart Sack Monitoring System")
root.geometry("420x300")

tk.Label(
    root,
    text="SMART SACK MONITORING SYSTEM",
    font=("Arial", 16, "bold")
).pack(pady=25)

tk.Button(
    root,
    text="🏛 Government Employee",
    font=("Arial", 12, "bold"),
    width=30,
    height=2,
    command=government_dashboard
).pack(pady=10)

tk.Button(
    root,
    text="🏪 Retailer",
    font=("Arial", 12, "bold"),
    width=30,
    height=2,
    command=retailer_dashboard
).pack(pady=10)

speak("Welcome to Smart Sack Monitoring System")
root.mainloop()
