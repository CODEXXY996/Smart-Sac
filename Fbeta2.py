import json
import tkinter as tk
from tkinter import ttk, messagebox
import random
import time
import threading
import pyttsx3

# =========================
# VOICE ENGINE
# =========================
engine = pyttsx3.init()
engine.setProperty('rate', 150)
engine.setProperty('volume', 1.0)
voice_lock = threading.Lock()

def speak(text):
    def run_speak():
        with voice_lock:
            engine.say(text)
            engine.runAndWait()
    threading.Thread(target=run_speak).start()

# =========================
# =========================
# RETAILER MODULE DATA
# =========================
shops = [{"shop_id": f"ARD {i+1}", "location": f"Location {i+1}"} for i in range(50)]
grain_names = ["Wheat", "Rice Basmati", "Rice Sona", "Maize"]
sacks = []

for shop in shops:
    for i in range(random.randint(5, 15)):
        sack = {
            "sack_id": f"{shop['shop_id']}-S{i+1:03d}",
            "grain_type": random.choice(grain_names),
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

grain_types = sorted({s["grain_type"] for s in sacks})

# =========================
# GOVERNMENT MODULE DATA
# =========================
with open("IP3.json", "r") as f:
    warehouse_data = json.load(f)
warehouses = warehouse_data.get("warehouses", [])

with open("Sack.json", "r") as f:
    sack_data = json.load(f)
govt_sacks = sack_data.get("sacks", [])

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

for sack in govt_sacks:
    enrich_sack(sack)

# =========================
# UTILITY FUNCTIONS
# =========================
def sort_column(tree, col, reverse):
    try:
        l = [(tree.set(k, col), k) for k in tree.get_children('')]
        l.sort(reverse=reverse, key=lambda t: int(t[0]) if str(t[0]).isdigit() else t[0])
        for index, (val, k) in enumerate(l):
            tree.move(k, '', index)
        tree.heading(col, command=lambda: sort_column(tree, col, not reverse))
    except Exception as e:
        print("Sort error:", e)

def safe_close(win):
    win.destroy()
    speak("Thank you.")

# =========================
# RETAILER FUNCTIONS
# =========================
def show_sacks(shop_tree, dash, received_only=False):
    sel = shop_tree.focus()
    if not sel:
        messagebox.showwarning("Warning","Select a shop first!")
        speak("Please select a shop first.")
        return
    shop_id = shop_tree.item(sel)['values'][0]
    relevant_sacks = [s for s in sacks if s["shop_id"]==shop_id and (s["received"] if received_only else True)]

    if not relevant_sacks:
        messagebox.showinfo("Info","No sacks found for this selection.")
        speak("No sacks found for this selection.")
        return

    sack_win = tk.Toplevel(dash)
    sack_win.title(f"Sacks for {shop_id}")
    sack_win.geometry("1200x600")
    sack_win.protocol("WM_DELETE_WINDOW", lambda: safe_close(sack_win))

    columns = ["Sack ID","Grain Type","Total Mass","Moisture","Pest Detected",
               "Quality","Temp","Humidity","Vehicle No","Dispatch WH","Dispatch Time","Received","Inspection"]

    tree = ttk.Treeview(sack_win, columns=columns, show="headings", height=20)
    tree.pack(padx=20, pady=10, fill="x")
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=120, anchor="center")

    for s in relevant_sacks:
        tree.insert("", "end", values=[
            s["sack_id"], s["grain_type"], s["total_mass"], s["moisture_level"],
            s["pest_detection"], s["quality_grade"], s["temperature"], s["humidity"],
            s["vehicle_no"], s["dispatch_warehouse"], s["dispatch_time"],
            "Yes" if s["received"] else "No",
            "Pending"
        ])

    def inspect_sack(event):
        sel_s = tree.focus()
        if not sel_s: return
        vals = tree.item(sel_s)['values']

        popup = tk.Toplevel(sack_win)
        popup.title(f"Inspect Sack {vals[0]}")
        popup.geometry("450x550")
        popup.resizable(False, False)
        popup.protocol("WM_DELETE_WINDOW", lambda: safe_close(popup))

        frame = tk.Frame(popup, bg="white", bd=2, relief="ridge")
        frame.place(relx=0.5, rely=0.5, anchor="center", width=400, height=500)

        lbl_font = ("Segoe UI", 12, "bold")
        val_font = ("Segoe UI", 11)

        tk.Label(frame, text=f"Sack ID: {vals[0]}", font=("Segoe UI",14,"bold"), bg="white").pack(pady=8)
        tk.Label(frame, text=f"Grain Type: {vals[1]}", font=val_font, bg="white").pack(pady=5)
        tk.Label(frame, text=f"Total Mass: {vals[2]} kg", font=val_font, bg="white").pack(pady=5)
        tk.Label(frame, text=f"Moisture Level: {vals[3]} %", font=val_font, bg="white").pack(pady=5)
        tk.Label(frame, text=f"Pest Detected: {vals[4]}", font=val_font, bg="white").pack(pady=5)
        tk.Label(frame, text=f"Quality Grade: {vals[5]}", font=val_font, bg="white").pack(pady=5)
        tk.Label(frame, text=f"Temperature: {vals[6]} °C", font=val_font, bg="white").pack(pady=5)
        tk.Label(frame, text=f"Humidity: {vals[7]} %", font=val_font, bg="white").pack(pady=5)
        tk.Label(frame, text=f"Vehicle No: {vals[8]}", font=val_font, bg="white").pack(pady=5)
        tk.Label(frame, text=f"Dispatch Warehouse: {vals[9]}", font=val_font, bg="white").pack(pady=5)
        tk.Label(frame, text=f"Dispatch Time: {vals[10]}", font=val_font, bg="white").pack(pady=5)
        tk.Label(frame, text=f"Received: {vals[11]}", font=val_font, bg="white").pack(pady=5)

        tk.Label(frame, text="Inspection Status:", font=lbl_font, bg="white").pack(pady=8)
        status_var = tk.StringVar(value=vals[12])
        status_menu = ttk.Combobox(frame, textvariable=status_var, values=["Pending","Pass","Flagged"], state="readonly",
                                   font=val_font, width=15)
        status_menu.pack(pady=5)

        def on_hover(e): save_btn['bg']="#1E90FF"
        def off_hover(e): save_btn['bg']="#4682B4"

        save_btn = tk.Button(frame, text="Save", font=lbl_font, bg="#4682B4", fg="white", width=15, height=2,
                             command=lambda: [tree.set(sel_s, column="Inspection", value=status_var.get()),
                                              popup.destroy(),
                                              speak(f"Sack {vals[0]} inspection marked as {status_var.get()}. Thank you.")])
        save_btn.pack(pady=15)
        save_btn.bind("<Enter>", on_hover)
        save_btn.bind("<Leave>", off_hover)

    tree.bind("<Double-1>", inspect_sack)

def open_retailer_dashboard():
    speak("Opening Retailer Dashboard.")
    dash = tk.Toplevel()
    dash.title("Retailer Dashboard")
    dash.geometry("1200x700")
    dash.protocol("WM_DELETE_WINDOW", lambda: safe_close(dash))

    header = tk.Frame(dash, bg="#264773", height=70)
    header.pack(fill="x")
    tk.Label(header, text="Retailer Dashboard", bg="#264773",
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

    btn_frame = tk.Frame(dash, bg="#F8F8F8")
    btn_frame.pack(pady=20)

    tk.Button(btn_frame, text="VIEW RECEIVED SACKS", font=("Arial",12,"bold"),
              bg="#D1F0D1", width=25, height=2,
              command=lambda: show_sacks(tree, dash, received_only=True)).pack(side="left", padx=20)

    tk.Button(btn_frame, text="INSPECT EXISTING SACKS", font=("Arial",12,"bold"),
              bg="#CCEBFF", width=25, height=2,
              command=lambda: show_sacks(tree, dash, received_only=False)).pack(side="left", padx=20)

# =========================
# GOVERNMENT DASHBOARD
# =========================
def open_warehouse_dashboard():
    root.withdraw()
    dash = tk.Toplevel(root)
    dash.title("Government Warehouse Overview")
    dash.geometry("1400x700")
    dash.configure(bg="#F8F8F8")
    dash.protocol("WM_DELETE_WINDOW", lambda: (dash.destroy(), root.deiconify()))
    speak("Opening Government Warehouse Dashboard.")

    header = tk.Frame(dash, bg="#264773", height=70)
    header.pack(fill="x")
    tk.Label(header, text="Warehouse Overview (Government)", bg="#264773",
             fg="white", font=("Arial", 16, "bold")).pack(padx=20, pady=20, anchor="w")

    all_grains = sorted({s.get("grain_type","Unknown") for s in govt_sacks})
    columns = ["Warehouse ID","Total Sacks"] + all_grains + ["Location"]
    tree = ttk.Treeview(dash, columns=columns, show="headings", height=20)
    tree.pack(padx=20, pady=10, fill="x")
    for col in columns:
        tree.heading(col, text=col, command=lambda c=col: sort_column(tree, c, False))
        tree.column(col, width=130, anchor="center")

    for wh in warehouses:
        ws = [s for s in govt_sacks if str(s.get("warehouse_id"))==str(wh.get("warehouse_id"))]
        total = len(ws) if ws else 50
        grain_qty = {g:0 for g in all_grains}
        for s in ws:
            grain_qty[s.get("grain_type")] += s.get("quantity", random.randint(50,500))
        row = [wh.get("warehouse_id"), total] + [grain_qty[g] for g in all_grains] + [wh.get("location","N/A")]
        tree.insert("", "end", values=row)

    # =========================
    # BUTTONS RESTORED
    # =========================
    btn_frame = tk.Frame(dash, bg="#F8F8F8")
    btn_frame.pack(pady=20)
    tk.Button(btn_frame, text="INSPECT WAREHOUSE", font=("Arial",12,"bold"),
              bg="#D1F0D1", width=25, height=2, command=lambda: inspect_selected(tree,dash)).pack(side="left", padx=20)
    tk.Button(btn_frame, text="VIEW REQUESTS", font=("Arial",12,"bold"),
              bg="#CCEBFF", width=25, height=2, command=lambda: open_requests_window(dash)).pack(side="left", padx=20)

def inspect_selected(tree,dash):
    sel = tree.focus()
    if not sel: 
        messagebox.showwarning("Warning","Select a warehouse first!")
        speak("Please select a warehouse first.")
        return
    wid = tree.item(sel,"values")[0]
    ws = [s for s in govt_sacks if str(s.get("warehouse_id"))==str(wid)]
    if not ws:
        messagebox.showinfo("Info", f"No sacks found in Warehouse {wid}")
        speak(f"No sacks found in Warehouse {wid}.")
        return
    for sack in ws:
        sack_inspection_popup(dash, sack)

# Placeholder for government inspection popup
def sack_inspection_popup(parent, sack):
    enrich_sack(sack)
    speak(f"Inspecting sack {sack['sack_id']} (government).")

# Placeholder for requests
def open_requests_window(parent):
    speak("Opening Retailer Requests (government).")

# =========================
# MAIN ACCESS GUI
# =========================
def create_access_gui():
    global root
    root = tk.Tk()
    root.title("Smart Sack Monitoring System")
    root.geometry("520x320")
    root.configure(bg="#F2F5F9")

    header = tk.Frame(root, bg="#1E4D8B", height=80)
    header.pack(fill="x")
    tk.Label(header, text="SMART SACK MONITORING SYSTEM", bg="#1E4D8B", fg="white",
             font=("Arial",16,"bold")).pack(pady=(10,0))
    tk.Label(header, text="Government & Retail Grain Safety Platform", bg="#1E4D8B",
             fg="#D9E6FF", font=("Arial",10)).pack()

    tk.Label(root, text="Select Access Type", bg="#F2F5F9", font=("Arial",14,"bold")).pack(pady=10)

    tk.Button(root, text="🏛  Government Employee", font=("Arial",12,"bold"),
              bg="#CCEBFF", width=30, height=2, command=open_warehouse_dashboard).pack(pady=5)
    tk.Button(root, text="🛒  Retailer", font=("Arial",12,"bold"),
              bg="#E0E0E0", width=30, height=2, command=open_retailer_dashboard).pack(pady=5)

    tk.Label(root, text="Powered by Smart Sack Sensor Network", bg="#F2F5F9",
             fg="#666666", font=("Arial",9)).pack(side="bottom", pady=10)

    speak("Welcome to the Smart Sack Monitoring System. Please select either Government Employee or Retailer access to continue.")
    root.mainloop()

if __name__ == "__main__":
    create_access_gui()
