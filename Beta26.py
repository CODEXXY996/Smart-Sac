import json
import tkinter as tk
from tkinter import ttk, messagebox
import random
import time
import pyttsx3
import threading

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
# LOAD JSON FILES
# =========================
with open("IP3.json", "r") as f:
    warehouse_data = json.load(f)
warehouses = warehouse_data.get("warehouses", [])

with open("Sack.json", "r") as f:
    sack_data = json.load(f)
sacks = sack_data.get("sacks", [])

# =========================
# SACK ENRICHMENT
# =========================
def enrich_sack(sack):
    sack.setdefault("grain_type", random.choice(["Wheat", "Rice", "Maize", "Barley"]))
    sack.setdefault("quantity", random.randint(50, 500))
    sack.setdefault("moisture", round(random.uniform(10, 25), 1))
    sack.setdefault("temperature", round(random.uniform(22, 30), 1))
    sack.setdefault("battery", random.randint(40, 100))
    sack.setdefault("pest", random.choice(["No Pest", "Pest Detected"]))
    sack.setdefault("condition", random.choice(["Good", "Edible", "Dispose"]))
    sack.setdefault("sack_id", f"{random.randint(100,999)}")
    sack.setdefault("allocated", False)
    sack.setdefault("gps_location", "N/A")
    return sack

for s in sacks:
    enrich_sack(s)

# =========================
# SORTING
# =========================
def sort_column(tree, col, reverse):
    data = [(tree.set(k, col), k) for k in tree.get_children("")]
    try:
        data.sort(key=lambda x: float(x[0]), reverse=reverse)
    except:
        data.sort(reverse=reverse)
    for i, (_, k) in enumerate(data):
        tree.move(k, "", i)
    tree.heading(col, command=lambda: sort_column(tree, col, not reverse))

# =========================
# SACK INSPECTION
# =========================
def sack_inspection_popup(parent, sack):
    speak(f"Opening inspection for sack {sack['sack_id']}")
    pop = tk.Toplevel(parent)
    pop.title("Sack Inspection")
    pop.geometry("600x400")

    info = tk.Label(pop, text="", font=("Arial",12))
    info.pack(pady=20)

    def refresh():
        sack["moisture"] = round(random.uniform(10, 28),1)
        sack["temperature"] = round(random.uniform(22, 32),1)
        sack["battery"] -= random.randint(0,2)
        info.config(text=
            f"Sack ID: {sack['sack_id']}\n"
            f"Grain: {sack['grain_type']}\n"
            f"Moisture: {sack['moisture']}%\n"
            f"Temperature: {sack['temperature']}°C\n"
            f"Battery: {sack['battery']}%\n"
            f"Pest: {sack['pest']}\n"
            f"Condition: {sack['condition']}"
        )
        speak(f"Sack {sack['sack_id']} inspection updated")
        pop.after(6000, refresh)

    refresh()

# =========================
# FINAL QR TEST
# =========================
def final_qr_test(parent, sack):
    speak(f"Final QR test for sack {sack['sack_id']}")
    qr = tk.Toplevel(parent)
    qr.title("Final QR Test")
    qr.geometry("400x300")

    tk.Label(qr, text=f"Sack {sack['sack_id']} QR Verification",
             font=("Arial",14,"bold")).pack(pady=10)

    def pass_test():
        sack["gps_location"] = "Activated"
        speak(f"Sack {sack['sack_id']} passed QR test")
        qr.destroy()
        track_transport(sack)

    tk.Button(qr, text="PASS QR TEST", command=pass_test,
              bg="lightgreen", font=("Arial",12,"bold")).pack(pady=30)

# =========================
# GPS MAP TRACKER
# =========================
def track_transport(sack):
    speak(f"Live GPS tracking started for sack {sack['sack_id']}")
    t = tk.Toplevel(root)
    t.title("Transport Tracking")
    t.geometry("500x350")

    canvas = tk.Canvas(t, width=450, height=250, bg="white")
    canvas.pack(pady=20)

    start = (50,200)
    end = (400,50)

    canvas.create_text(50,220,text="Warehouse")
    canvas.create_text(400,30,text="Retailer")
    canvas.create_line(*start, *end, arrow="last", width=2)

    dot = canvas.create_oval(45,195,55,205, fill="red")
    dx = (end[0]-start[0])/40
    dy = (end[1]-start[1])/40
    step = 0

    def move():
        nonlocal step
        if step < 40:
            canvas.move(dot, dx, dy)
            step += 1
            t.after(300, move)
        else:
            speak("Sack delivered successfully")

    move()

# =========================
# ALLOCATION DETAILS
# =========================
def show_allocation_details(req, wh, alloc):
    speak(f"Showing allocation details for {req['shopkeeper']}")
    win = tk.Toplevel(root)
    win.title("Allocation Details")
    win.geometry("800x400")

    cols = ["Sack ID","Grain","Qty"]
    tree = ttk.Treeview(win, columns=cols, show="headings")
    tree.pack(fill="both", expand=True)

    for c in cols:
        tree.heading(c,text=c)

    for s in alloc:
        tree.insert("", "end", values=(s["sack_id"], s["grain_type"], s["quantity"]))
        final_qr_test(win, s)

# =========================
# REQUESTS WINDOW
# =========================
def open_requests_window(parent):
    speak("Opening retailer requests window")
    win = tk.Toplevel(parent)
    win.title("Retailer Requests")
    win.geometry("700x400")

    requests = [{"shopkeeper":f"Shop {i}", "quantity":random.randint(50,150)} for i in range(1,6)]

    tree = ttk.Treeview(win, columns=("Shop","Qty"), show="headings")
    tree.pack(fill="both", expand=True)
    tree.heading("Shop", text="Shop")
    tree.heading("Qty", text="Quantity")

    for r in requests:
        tree.insert("", "end", values=(r["shopkeeper"], r["quantity"]))

    def accept():
        sel = tree.selection()
        if not sel: return
        req = requests[tree.index(sel[0])]
        available = [s for s in sacks if not s["allocated"]][:2]
        for s in available:
            s["allocated"] = True
        show_allocation_details(req, warehouses[0], available)

    tk.Button(win, text="ACCEPT", command=accept,
              bg="lightgreen", font=("Arial",12,"bold")).pack(pady=10)

# =========================
# WAREHOUSE DASHBOARD
# =========================
def open_warehouse_dashboard():
    speak("Opening government warehouse dashboard")
    root.withdraw()
    dash = tk.Toplevel(root)
    dash.title("Warehouse Dashboard")
    dash.geometry("900x500")

    tree = ttk.Treeview(dash, columns=("ID","Location"), show="headings")
    tree.pack(fill="both", expand=True)
    tree.heading("ID", text="Warehouse ID")
    tree.heading("Location", text="Location")

    for w in warehouses:
        tree.insert("", "end", values=(w["warehouse_id"], w.get("location","N/A")))

    def inspect():
        sel = tree.selection()
        if not sel: return
        wid = tree.item(sel,"values")[0]
        for s in sacks:
            sack_inspection_popup(dash, s)

    tk.Button(dash, text="INSPECT", command=inspect,
              bg="lightgreen", font=("Arial",12,"bold")).pack(pady=10)

    tk.Button(dash, text="VIEW REQUESTS",
              command=lambda: open_requests_window(dash),
              bg="#CCEBFF", font=("Arial",12,"bold")).pack(pady=10)

# =========================
# ROOT GUI
# =========================
root = tk.Tk()
root.title("Smart Sack Monitoring System")
root.geometry("520x320")

tk.Label(root, text="SMART SACK MONITORING SYSTEM",
         font=("Arial",16,"bold")).pack(pady=20)

tk.Button(root, text="Government Employee",
          command=open_warehouse_dashboard,
          width=30, height=2).pack(pady=5)

tk.Button(root, text="Retailer",
          command=lambda: open_requests_window(root),
          width=30, height=2).pack(pady=5)

speak("Welcome to the Smart Sack Monitoring System. Please select access type.")
root.mainloop()
