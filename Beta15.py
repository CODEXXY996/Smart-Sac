import json
import tkinter as tk
from tkinter import ttk, messagebox
import random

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
# ENRICH SACK WITH DUMMY DATA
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
    return sack

# =========================
# SORT FUNCTION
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
# SACK INSPECTION POPUP (WITH DYNAMIC UPDATES)
# =========================
def sack_inspection_popup(parent, sack):
    enrich_sack(sack)
    pop = tk.Toplevel(parent)
    pop.title(f"Sack {sack['sack_id']} Inspection")
    pop.geometry("650x400")
    pop.configure(bg="#F8F8F8")

    header = tk.Frame(pop, bg="#264773", height=50)
    header.pack(fill="x")
    tk.Label(header, text=f"Sack {sack['sack_id']} Details",
             bg="#264773", fg="white", font=("Arial",16,"bold")).pack(pady=10)

    body = tk.Frame(pop, bg="#E8F0FE")
    body.pack(fill="both", expand=True, padx=20, pady=20)

    cards = [
        ("Grain Type", "grain_type"),
        ("Quantity (Kg)", "quantity"),
        ("Moisture (%)", "moisture"),
        ("Temperature (°C)", "temperature"),
        ("Battery (%)", "battery"),
        ("Pest Control", "pest"),
        ("Condition", "condition")
    ]

    progress_widgets = {}  # to update dynamically

    for i, (label_text, key) in enumerate(cards):
        frame = tk.Frame(body, bg="#DDE8FF", bd=1, relief="solid", padx=10, pady=5)
        frame.grid(row=i//2, column=i%2, padx=10, pady=10, sticky="nsew")
        tk.Label(frame, text=label_text, font=("Arial",12,"bold"), bg="#DDE8FF").pack(anchor="w")

        if key in ["moisture", "temperature", "battery"]:
            pb = ttk.Progressbar(frame, length=180)
            pb.pack(pady=5)
            style_name = f"{key}.Horizontal.TProgressbar"
            style = ttk.Style()
            style.configure(style_name, troughcolor='#E8F0FE', background='green')
            pb.config(style=style_name)
            lbl = tk.Label(frame, font=("Arial",11), bg="#DDE8FF")
            lbl.pack()
            progress_widgets[key] = (pb, lbl, style_name, frame)
        else:
            lbl = tk.Label(frame, font=("Arial",12), bg="#DDE8FF")
            lbl.pack()
            progress_widgets[key] = lbl

    # =========================
    # DYNAMIC REFRESH FUNCTION
    # =========================
    def refresh_values():
        # Update dynamic metrics
        sack["moisture"] = round(random.uniform(10, 28),1)
        sack["temperature"] = round(random.uniform(22, 32),1)
        sack["battery"] = max(0, sack["battery"] - random.randint(0,3))  # simulate battery drain

        # Update widgets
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
        pop.after(7000, refresh_values)

    refresh_values()  # start auto-refresh

# =========================
# REQUESTS GUI
# =========================
def open_requests_window(parent):
    win = tk.Toplevel(parent)
    win.title("Retailer Requests")
    win.geometry("800x500")
    win.configure(bg="#F8F8F8")

    tk.Label(win, text="Retailer Requests", font=("Arial",14,"bold"), bg="#F8F8F8").pack(pady=10)

    # Random requests
    requests = []
    grains = ["Wheat","Rice","Maize","Barley"]
    for i in range(1, 11):
        requests.append({
            "shopkeeper": f"Shopkeeper {random.randint(1,100)}",
            "grain": random.choice(grains),
            "quantity": random.randint(10,50)
        })

    columns = ["Shopkeeper","Grain","Quantity","Action"]
    tree = ttk.Treeview(win, columns=columns, show="headings", height=15)
    tree.pack(fill="both", expand=True, padx=20, pady=10)
    for col in columns[:-1]:
        tree.heading(col, text=col)
        tree.column(col, width=150, anchor="center")
    tree.heading("Action", text="Action")
    tree.column("Action", width=200, anchor="center")

    for req in requests:
        tree.insert("", "end", values=(req["shopkeeper"], req["grain"], req["quantity"], ""))

    def accept_request():
        sel = tree.selection()
        if not sel: messagebox.showwarning("Warning","Select a request first!"); return
        idx = tree.index(sel[0]); req = requests[idx]
        messagebox.showinfo("Accepted", f"{req['shopkeeper']} request accepted!\nPreparing warehouse allocation...")
        tree.set(sel[0], "Action", "Accepted")  # Stage 2 logic later

    def reject_request():
        sel = tree.selection()
        if not sel: messagebox.showwarning("Warning","Select a request first!"); return
        idx = tree.index(sel[0]); req = requests[idx]
        messagebox.showinfo("Rejected", f"{req['shopkeeper']} request rejected!")
        tree.set(sel[0], "Action", "Rejected")

    btn_frame = tk.Frame(win, bg="#F8F8F8"); btn_frame.pack(pady=10)
    tk.Button(btn_frame, text="Accept", bg="#D1F0D1", font=("Arial",12,"bold"), command=accept_request).pack(side="left", padx=20)
    tk.Button(btn_frame, text="Reject", bg="#FFC0C0", font=("Arial",12,"bold"), command=reject_request).pack(side="left", padx=20)

# =========================
# WAREHOUSE DASHBOARD
# =========================
def open_warehouse_dashboard():
    root.withdraw()
    dash = tk.Toplevel(root)
    dash.title("Government Warehouse Overview")
    dash.geometry("1400x700")
    dash.configure(bg="#F8F8F8")
    dash.protocol("WM_DELETE_WINDOW", lambda: (dash.destroy(), root.deiconify()))

    header = tk.Frame(dash, bg="#264773", height=70)
    header.pack(fill="x")
    tk.Label(header, text="Warehouse Overview (Government)", bg="#264773",
             fg="white", font=("Arial", 16, "bold")).pack(padx=20, pady=20, anchor="w")

    all_grains = sorted({s.get("grain_type","Unknown") for s in sacks})
    columns = ["Warehouse ID","Total Sacks"] + all_grains + ["Location"]
    tree = ttk.Treeview(dash, columns=columns, show="headings", height=20)
    tree.pack(padx=20, pady=10, fill="x")
    for col in columns:
        tree.heading(col, text=col, command=lambda c=col: sort_column(tree, c, False))
        tree.column(col, width=130, anchor="center")

    # Populate warehouses
    for wh in warehouses:
        ws = [s for s in sacks if str(s.get("warehouse_id"))==str(wh.get("warehouse_id"))]
        total = len(ws) if ws else 50
        grain_qty = {g:0 for g in all_grains}
        for s in ws:
            grain_qty[s.get("grain_type")] += s.get("quantity", random.randint(50,500))
        row = [wh.get("warehouse_id"), total] + [grain_qty[g] for g in all_grains] + [wh.get("location","N/A")]
        tree.insert("", "end", values=row)

    # Buttons
    btn_frame = tk.Frame(dash, bg="#F8F8F8"); btn_frame.pack(pady=20)
    tk.Button(btn_frame, text="INSPECT WAREHOUSE", font=("Arial",12,"bold"),
              bg="#D1F0D1", width=25, height=2, command=lambda: inspect_selected(tree,dash)).pack(side="left", padx=20)
    tk.Button(btn_frame, text="VIEW REQUESTS", font=("Arial",12,"bold"),
              bg="#CCEBFF", width=25, height=2, command=lambda: open_requests_window(dash)).pack(side="left", padx=20)

def inspect_selected(tree,dash):
    sel = tree.focus()
    if not sel: messagebox.showwarning("Warning","Select a warehouse first!"); return
    wid = tree.item(sel,"values")[0]
    # Open all sacks for this warehouse
    ws = [s for s in sacks if str(s.get("warehouse_id"))==str(wid)]
    if not ws:
        messagebox.showinfo("Info", f"No sacks found in Warehouse {wid}")
        return
    for sack in ws:
        sack_inspection_popup(dash, sack)

# =========================
# ROOT ROLE SELECTION
# =========================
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
          bg="#E0E0E0", width=30, height=2,
          command=lambda: messagebox.showinfo("Info","Retailer flow later")).pack(pady=5)

tk.Label(root, text="Powered by Smart Sack Sensor Network", bg="#F2F5F9",
         fg="#666666", font=("Arial",9)).pack(side="bottom", pady=10)

root.mainloop()
