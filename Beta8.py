import json
import tkinter as tk
from tkinter import ttk, messagebox
import random
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# =========================
# Load JSON Files
# =========================
try:
    with open('IP3.json', 'r') as f:
        warehouse_data = json.load(f)
except:
    # Dummy warehouses
    warehouse_data = {
        "warehouses": [{"warehouse_id": i, "location": f"Location {i}"} for i in range(1,6)]
    }

warehouses = warehouse_data.get('warehouses', [])

try:
    with open('Sack.json', 'r') as f:
        sack_data = json.load(f)
except:
    # Dummy sacks: 50 sacks per warehouse
    sack_data = {"sacks": []}
    grains = ["Rice","Wheat","Corn","Barley"]
    for wh in warehouses:
        for i in range(50):
            sack_data["sacks"].append({
                "sack_id": f"{wh['warehouse_id']}_{i+1}",
                "warehouse_id": wh['warehouse_id'],
                "grain_type": random.choice(grains),
                "quantity": random.randint(50, 500),
                "arrival_date": (datetime.now() - timedelta(days=random.randint(0,30))).strftime("%Y-%m-%d")
            })

sacks = sack_data.get('sacks', [])

# =========================
# MAIN DASHBOARD
# =========================
def open_warehouse_dashboard():
    dash = tk.Tk()
    dash.title("Government Warehouse Overview")
    dash.geometry("1400x700")
    dash.configure(bg="#F8F8F8")

    header = tk.Frame(dash, bg="#264773", height=70)
    header.pack(fill='x')
    tk.Label(header, text="Warehouse Overview (Government)", 
             bg="#264773", fg="white", font=("Arial", 16, "bold")).pack(padx=20, pady=20, anchor='w')

    # Collect all unique grain names
    all_grains = sorted(list({s.get('grain_type') for s in sacks}))

    # Table columns
    columns = ["Warehouse ID", "Total Sacks"] + all_grains + ["Location"]

    # Filter frame
    filter_frame = tk.Frame(dash, bg="#F8F8F8")
    filter_frame.pack(fill='x', padx=20)
    tk.Label(filter_frame, text="Filter by Warehouse ID or Location:", bg="#F8F8F8").pack(side='left')
    filter_entry = tk.Entry(filter_frame)
    filter_entry.pack(side='left', padx=10)

    # Treeview
    tree = ttk.Treeview(dash, columns=columns, show='headings', height=20)
    tree.pack(pady=10, padx=20, fill='x')

    for col in columns:
        width = 150 if col in all_grains else 120
        tree.heading(col, text=col, command=lambda c=col: sort_column(tree, c, False))
        tree.column(col, width=width, anchor='center')

    # Prepare full data
    full_data = []
    for wh in warehouses:
        warehouse_sacks = [s for s in sacks if str(s['warehouse_id']) == str(wh['warehouse_id'])]
        total_sacks = len(warehouse_sacks)
        grain_qty = {grain: 0 for grain in all_grains}
        for grain in all_grains:
            qty_sum = sum(s.get('quantity',0) for s in warehouse_sacks if s.get('grain_type')==grain)
            grain_qty[grain] = qty_sum
        row = [str(wh.get('warehouse_id','N/A')), total_sacks] + [grain_qty[g] for g in all_grains] + [wh.get('location','N/A')]
        full_data.append(row)

    def populate_table(data):
        for i in tree.get_children():
            tree.delete(i)
        for row in data:
            tree.insert("", "end", values=row)

    populate_table(full_data)

    def filter_table(*args):
        text = filter_entry.get().lower()
        filtered = [row for row in full_data if text in str(row[0]).lower() or text in str(row[-1]).lower()]
        populate_table(filtered)

    filter_entry.bind("<KeyRelease>", filter_table)

    # =========================
    # INSPECT WAREHOUSE
    # =========================
    def inspect_selected_warehouse():
        selected = tree.focus()
        if not selected:
            messagebox.showwarning("Warning", "Please select a warehouse to inspect!")
            return
        values = tree.item(selected, 'values')
        warehouse_id = str(values[0])
        wh = next((w for w in warehouses if str(w.get('warehouse_id')) == warehouse_id), None)
        if not wh:
            messagebox.showerror("Error", "Warehouse data not found.")
            return

        warehouse_sacks = [s for s in sacks if str(s['warehouse_id']) == warehouse_id]
        random.shuffle(warehouse_sacks)

        # ------------------------------
        # Warehouse Inspection Window
        # ------------------------------
        inspect_win = tk.Toplevel(dash)
        inspect_win.title(f"Warehouse {warehouse_id} Inspection")
        inspect_win.geometry("1300x700")
        inspect_win.configure(bg="#F8F8F8")

        tk.Label(inspect_win, text=f"Warehouse {warehouse_id} Summary", font=("Arial", 14, "bold"), bg="#F8F8F8").pack(pady=10)

        # Warehouse summary info frame
        summary_frame = tk.Frame(inspect_win, bg="#F8F8F8")
        summary_frame.pack(pady=5, padx=20, fill='x')

        pest_status = random.choice(["No Pest", "Pest Detected"])
        tamper_status = random.choice(["No Tamper", "Tampered"])
        condition = random.choice(["Good", "Edible", "Dispose"])
        battery = random.randint(20,100)
        moisture = round(random.uniform(10,16),1)
        temperature = round(random.uniform(20,30),1)

        # Dynamic updates every 7 sec
        def update_dynamic_values():
            nonlocal moisture, temperature, battery
            moisture = round(random.uniform(10,16),1)
            temperature = round(random.uniform(20,30),1)
            battery = random.randint(20,100)
            moisture_label.config(text=f"Moisture: {moisture} %")
            temp_label.config(text=f"Temperature: {temperature} °C")
            battery_bar['value'] = battery
            inspect_win.after(7000, update_dynamic_values)

        tk.Label(summary_frame, text=f"Warehouse ID: {warehouse_id}", bg="#F8F8F8", font=("Arial",12)).grid(row=0,column=0, sticky='w')
        tk.Label(summary_frame, text=f"Location: {wh.get('location','N/A')}", bg="#F8F8F8", font=("Arial",12)).grid(row=1,column=0, sticky='w')
        tk.Label(summary_frame, text=f"Total Sacks: {len(warehouse_sacks)}", bg="#F8F8F8", font=("Arial",12)).grid(row=2,column=0, sticky='w')
        moisture_label = tk.Label(summary_frame, text=f"Moisture: {moisture} %", bg="#F8F8F8", font=("Arial",12))
        moisture_label.grid(row=3,column=0, sticky='w')
        temp_label = tk.Label(summary_frame, text=f"Temperature: {temperature} °C", bg="#F8F8F8", font=("Arial",12))
        temp_label.grid(row=4,column=0, sticky='w')
        tk.Label(summary_frame, text=f"Pest Control: {pest_status}", bg="#F8F8F8", font=("Arial",12)).grid(row=5,column=0, sticky='w')
        tk.Label(summary_frame, text=f"Tamper Control: {tamper_status}", bg="#F8F8F8", font=("Arial",12)).grid(row=6,column=0, sticky='w')
        tk.Label(summary_frame, text=f"Condition: {condition}", bg="#F8F8F8", font=("Arial",12)).grid(row=7,column=0, sticky='w')
        tk.Label(summary_frame, text="Battery Level:", bg="#F8F8F8", font=("Arial",12)).grid(row=8,column=0, sticky='w')
        battery_bar = ttk.Progressbar(summary_frame, orient='horizontal', length=200, mode='determinate', maximum=100)
        battery_bar['value'] = battery
        battery_bar.grid(row=9,column=0, sticky='w')

        update_dynamic_values()

        # ------------------------------
        # All Sacks Table
        # ------------------------------
        tk.Label(inspect_win, text=f"Warehouse {warehouse_id} - All Sacks", font=("Arial", 14, "bold"), bg="#F8F8F8").pack(pady=10)
        sack_columns = ["Sack ID", "Grain Type", "Quantity (Kg)", "Arrival Date"]
        sack_tree = ttk.Treeview(inspect_win, columns=sack_columns, show='headings', height=15)
        for col in sack_columns:
            sack_tree.heading(col, text=col)
            sack_tree.column(col, width=150, anchor='center')
        sack_tree.pack(pady=10, padx=20, fill='x')

        for s in warehouse_sacks:
            sack_tree.insert("", "end", values=[s['sack_id'], s['grain_type'], s['quantity'], s.get('arrival_date','N/A')])

        # ------------------------------
        # Inspect Individual Sack
        # ------------------------------
        def inspect_sack(event):
            selected_sack = sack_tree.focus()
            if not selected_sack:
                return
            s = next((s for s in warehouse_sacks if s['sack_id']==sack_tree.item(selected_sack)['values'][0]), None)
            if not s:
                return

            sack_win = tk.Toplevel(inspect_win)
            sack_win.title(f"Sack {s['sack_id']} Details")
            sack_win.geometry("700x500")
            sack_win.configure(bg="#F8F8F8")

            tk.Label(sack_win, text=f"Sack {s['sack_id']} Details", font=("Arial",14,"bold"), bg="#F8F8F8").pack(pady=10)

            condition = random.choice(["Good", "Edible", "Dispose"])
            moisture = round(random.uniform(10,16),1)
            temperature = round(random.uniform(20,30),1)
            battery = random.randint(20,100)
            pest_status = random.choice(["No Pest","Pest Detected"])
            color_map = {"Good":"green","Edible":"orange","Dispose":"red"}

            info_frame = tk.Frame(sack_win, bg="#F8F8F8")
            info_frame.pack(pady=10, padx=20, fill='x')
            tk.Label(info_frame, text=f"Grain: {s['grain_type']}", bg="#F8F8F8", font=("Arial",12)).grid(row=0,column=0, sticky='w')
            tk.Label(info_frame, text=f"Quantity: {s['quantity']} Kg", bg="#F8F8F8", font=("Arial",12)).grid(row=1,column=0, sticky='w')
            tk.Label(info_frame, text=f"Arrival Date: {s.get('arrival_date','N/A')}", bg="#F8F8F8", font=("Arial",12)).grid(row=2,column=0, sticky='w')
            tk.Label(info_frame, text=f"Moisture: {moisture} %", bg="#F8F8F8", font=("Arial",12)).grid(row=3,column=0, sticky='w')
            tk.Label(info_frame, text=f"Temperature: {temperature} °C", bg="#F8F8F8", font=("Arial",12)).grid(row=4,column=0, sticky='w')
            tk.Label(info_frame, text=f"Pest Control: {pest_status}", bg="#F8F8F8", font=("Arial",12)).grid(row=5,column=0, sticky='w')
            tk.Label(info_frame, text=f"Condition: {condition}", bg="#F8F8F8", font=("Arial",12), fg=color_map[condition]).grid(row=6,column=0, sticky='w')
            tk.Label(info_frame, text=f"Battery: {battery} %", bg="#F8F8F8", font=("Arial",12)).grid(row=7,column=0, sticky='w')

            # ------------------------
            # Graphs (dummy trends)
            # ------------------------
            fig, ax = plt.subplots(figsize=(4,3))
            days = list(range(1,8))
            ax.plot(days, [random.uniform(10,16) for _ in days], label="Moisture %")
            ax.plot(days, [random.uniform(20,30) for _ in days], label="Temp °C")
            ax.set_xlabel("Day")
            ax.set_ylabel("Value")
            ax.set_title("Moisture & Temp Trend")
            ax.legend()
            canvas = FigureCanvasTkAgg(fig, master=sack_win)
            canvas.draw()
            canvas.get_tk_widget().pack(pady=10)

            # Suggestions
            sug = "Store normally"
            if condition=="Edible":
                sug = "Check pest and temp, possible treatment"
            elif condition=="Dispose":
                sug = "Dispose safely as per guidelines"
            tk.Label(sack_win, text=f"Suggestion: {sug}", bg="#F8F8F8", font=("Arial",12,"bold")).pack(pady=5)

        sack_tree.bind("<Double-1>", inspect_sack)

    inspect_btn = tk.Button(dash, text="INSPECT WAREHOUSE", font=("Arial",12,"bold"),
                            bg="#D1F0D1", width=25, height=2, command=inspect_selected_warehouse)
    inspect_btn.pack(pady=10)
    tk.Label(dash, text="Select a warehouse row and click INSPECT to view sacks.", 
             bg="#F8F8F8", fg="#666666", font=("Arial",10)).pack()

    dash.mainloop()

# =========================
# SORT FUNCTION
# =========================
def sort_column(tree, col, reverse):
    data_list = [(tree.set(k, col), k) for k in tree.get_children('')]
    try:
        data_list.sort(key=lambda t: int(t[0]), reverse=reverse)
    except ValueError:
        data_list.sort(reverse=reverse)
    for index, (val, k) in enumerate(data_list):
        tree.move(k, '', index)
    tree.heading(col, command=lambda: sort_column(tree, col, not reverse))

# =========================
# ROLE SELECTION SCREEN
# =========================
def govt_selected():
    role_window.destroy()
    open_warehouse_dashboard()

def retailer_selected():
    messagebox.showinfo("Info", "Retailer flow will be implemented later.")

role_window = tk.Tk()
role_window.title("Smart Sack Monitoring System")
role_window.geometry("520x320")
role_window.configure(bg="#F2F5F9")

header_frame = tk.Frame(role_window, bg="#1E4D8B", height=80)
header_frame.pack(fill='x')
tk.Label(header_frame, text="SMART SACK MONITORING SYSTEM", 
         bg="#1E4D8B", fg="white", font=("Arial",16,"bold")).pack(pady=(10,0))
tk.Label(header_frame, text="Government & Retail Grain Safety Platform", 
         bg="#1E4D8B", fg="#D9E6FF", font=("Arial",10)).pack()

tk.Label(role_window, text="Select Access Type", 
         bg="#F2F5F9", font=("Arial",14,"bold")).pack(pady=10)

tk.Button(role_window, text="🏛  Government Employee", font=("Arial",12,"bold"),
          bg="#CCEBFF", command=govt_selected, width=30, height=2).pack(pady=5)
tk.Button(role_window, text="🛒  Retailer", font=("Arial",12,"bold"),
          bg="#E0E0E0", command=retailer_selected, width=30, height=2).pack(pady=5)

tk.Label(role_window, text="Powered by Smart Sack Sensor Network", 
         bg="#F2F5F9", fg="#666666", font=("Arial",9)).pack(side='bottom', pady=10)

role_window.mainloop()
