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
# SACK INSPECTION POPUP
# =========================
def sack_inspection_popup(parent, sack):
    enrich_sack(sack)
    pop = tk.Toplevel(parent)
    pop.title(f"Sack {sack['sack_id']} Inspection")
    pop.geometry("650x400")
    pop.configure(bg="#F8F8F8")

    # Header
    header = tk.Frame(pop, bg="#264773", height=50)
    header.pack(fill="x")
    tk.Label(
        header,
        text=f"Sack {sack['sack_id']} Details",
        bg="#264773", fg="white",
        font=("Arial", 16, "bold")
    ).pack(pady=10)

    # Body frame
    body = tk.Frame(pop, bg="#E8F0FE")
    body.pack(fill="both", expand=True, padx=20, pady=20)

    # Card-style layout with progress bars
    cards = [
        ("Grain Type", sack["grain_type"], ""),
        ("Quantity (Kg)", sack["quantity"], ""),
        ("Moisture (%)", sack["moisture"], "🔴" if sack["moisture"]>20 else "🟢"),
        ("Temperature (°C)", sack["temperature"], ""),
        ("Battery (%)", sack["battery"], "🔴" if sack["battery"]<50 else "🟢"),
        ("Pest Control", sack["pest"], "🐛" if sack["pest"]=="Pest Detected" else "✅"),
        ("Condition", sack["condition"], "⚠️" if sack["condition"]=="Dispose" else "✅")
    ]

    for i, (label_text, value, icon) in enumerate(cards):
        frame = tk.Frame(body, bg="#DDE8FF", bd=1, relief="solid", padx=10, pady=5)
        frame.grid(row=i//2, column=i%2, padx=10, pady=10, sticky="nsew")

        tk.Label(frame, text=label_text, font=("Arial", 12, "bold"), bg="#DDE8FF").pack(anchor="w")

        # Progress bar for numeric values
        if label_text in ["Moisture (%)", "Battery (%)", "Temperature (°C)"]:
            pb = ttk.Progressbar(frame, length=180)
            pb.pack(pady=5)
            pb['value'] = value
            pb['maximum'] = 100 if label_text!="Temperature (°C)" else 50
            style_name = f"{label_text.replace(' ','')}.Horizontal.TProgressbar"
            style = ttk.Style()
            if label_text=="Moisture (%)":
                style.configure(style_name, troughcolor='#E8F0FE', background='red' if value>20 else 'green')
            elif label_text=="Battery (%)":
                style.configure(style_name, troughcolor='#E8F0FE', background='red' if value<50 else 'green')
            else:
                style.configure(style_name, troughcolor='#E8F0FE', background='blue')
            pb.config(style=style_name)
            tk.Label(frame, text=f"{value} {icon}", font=("Arial", 11), bg="#DDE8FF").pack()
        else:
            tk.Label(frame, text=f"{value} {icon}", font=("Arial", 12), bg="#DDE8FF").pack()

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

    # Columns
    all_grains = sorted({s.get("grain_type","Unknown") for s in sacks})
    columns = ["Warehouse ID", "Total Sacks"] + all_grains + ["Location"]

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

    # Inspect warehouse - open Sacks Table
    def inspect_selected():
        sel = tree.focus()
        if not sel:
            messagebox.showwarning("Warning", "Select a warehouse first!")
            return
        wid = tree.item(sel, "values")[0]
        ws = [enrich_sack(s.copy()) for s in sacks if str(s.get("warehouse_id"))==str(wid)]
        if not ws:
            for i in range(1,51):
                ws.append(enrich_sack({
                    "sack_id": f"{i:03d}",
                    "grain_type": random.choice(all_grains),
                    "quantity": random.randint(50,500)
                }))
        # -------------------- SACK TABLE --------------------
        win = tk.Toplevel(dash)
        win.title(f"Warehouse {wid} Sacks")
        win.geometry("900x600")
        win.configure(bg="#F8F8F8")
        tk.Label(win, text=f"Sacks in Warehouse {wid}", font=("Arial",14,"bold"), bg="#F8F8F8").pack(pady=10)

        columns2 = ["Sack ID","Grain","Quantity","Moisture","Temperature","Battery","Pest","Condition"]
        sack_table = ttk.Treeview(win, columns=columns2, show="headings", height=20)
        sack_table.pack(fill="both", expand=True, padx=20, pady=10)
        for col in columns2:
            sack_table.heading(col, text=col)
            sack_table.column(col, width=100, anchor="center")

        for s in ws:
            sack_table.insert("", "end", values=(
                s.get("sack_id"), s.get("grain_type"), s.get("quantity"),
                f"{s.get('moisture')}%", f"{s.get('temperature')}°C",
                f"{s.get('battery')}%", "🐛" if s.get("pest")=="Pest Detected" else "✅",
                "⚠️" if s.get("condition")=="Dispose" else "✅"
            ))

        # Alternating row colors and alerts
        def style_rows():
            for i, item in enumerate(sack_table.get_children()):
                s = ws[i]
                bg = "#f0f0f0" if i%2==0 else "#ffffff"
                sack_table.item(item, tags=('row',))
                sack_table.tag_configure('row', background=bg)
                # Color alerts
                tags = []
                if s['moisture']>20:
                    tags.append('moisture_alert')
                if s['battery']<50:
                    tags.append('battery_alert')
                sack_table.item(item, tags=tags)
                sack_table.tag_configure('moisture_alert', foreground='red')
                sack_table.tag_configure('battery_alert', foreground='red')

        style_rows()

        # Double-click for inspection
        def on_double_click(event):
            selected = sack_table.selection()
            if not selected: return
            idx = sack_table.index(selected[0])
            sack_inspection_popup(win, ws[idx])
        sack_table.bind("<Double-1>", on_double_click)

        # Auto-refresh values
        def auto_refresh():
            for s in ws:
                s['moisture'] = max(5,min(30,s['moisture']+random.randint(-2,2)))
                s['battery'] = max(10,min(100,s['battery']-random.randint(0,2)))
                s['temperature'] = max(20,min(35,s['temperature']+random.uniform(-0.5,0.5)))
            for i,item in enumerate(sack_table.get_children()):
                s = ws[i]
                sack_table.item(item, values=(
                    s.get("sack_id"), s.get("grain_type"), s.get("quantity"),
                    f"{s.get('moisture')}%", f"{s.get('temperature')}°C",
                    f"{s.get('battery')}%", "🐛" if s.get("pest")=="Pest Detected" else "✅",
                    "⚠️" if s.get("condition")=="Dispose" else "✅"
                ))
            style_rows()
            win.after(7000, auto_refresh)
        auto_refresh()

    tk.Button(dash, text="INSPECT WAREHOUSE", font=("Arial",12,"bold"),
              bg="#D1F0D1", width=25, height=2, command=inspect_selected).pack(pady=10)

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
