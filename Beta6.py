import json
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
import random

# =========================
# Load JSON Files
# =========================
with open('IP3.json', 'r') as f:
    warehouse_data = json.load(f)
warehouses = warehouse_data.get('warehouses', [])

with open('Sack.json', 'r') as f:
    sack_data = json.load(f)
sacks = sack_data.get('sacks', [])

# =========================
# MAIN DASHBOARD
# =========================
def open_warehouse_dashboard():
    dash = tk.Tk()
    dash.title("Government Warehouse Overview")
    dash.geometry("1400x700")
    dash.configure(bg="#F8F8F8")

    # Header
    header = tk.Frame(dash, bg="#264773", height=70)
    header.pack(fill='x')
    tk.Label(header, text="Warehouse Overview (Government)", 
             bg="#264773", fg="white", font=("Arial", 16, "bold")).pack(padx=20, pady=20, anchor='w')

    # Collect all unique grain names
    all_grains = set()
    for wh in warehouses:
        for s in sacks:
            if str(s['warehouse_id']) == str(wh['warehouse_id']):
                all_grains.add(s.get('grain_type', 'Unknown'))
    all_grains = sorted(list(all_grains))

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

    # Set headings and widths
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
            if qty_sum == 0:
                qty_sum = random.randint(50,500)
            grain_qty[grain] = qty_sum
        row = [str(wh.get('warehouse_id','N/A')), total_sacks] + [grain_qty[g] for g in all_grains] + [wh.get('location','N/A')]
        full_data.append(row)

    # Populate table
    def populate_table(data):
        for i in tree.get_children():
            tree.delete(i)
        for row in data:
            tree.insert("", "end", values=row)

    populate_table(full_data)

    # Filtering function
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
        warehouse_id = str(values[0])  # ensure string comparison

        wh = next((w for w in warehouses if str(w.get('warehouse_id')) == warehouse_id), None)
        if not wh:
            messagebox.showerror("Error", "Warehouse data not found.")
            return

        warehouse_sacks = [s for s in sacks if str(s['warehouse_id']) == warehouse_id]
        if not warehouse_sacks:
            messagebox.showinfo("Info", "No sacks found for this warehouse.")
            return

        # ------------------------------
        # Warehouse Summary Window
        # ------------------------------
        inspect_win = tk.Toplevel(dash)
        inspect_win.title(f"Warehouse {warehouse_id} Inspection")
        inspect_win.geometry("1200x600")
        inspect_win.configure(bg="#F8F8F8")

        tk.Label(inspect_win, text=f"Warehouse {warehouse_id} Summary", font=("Arial", 14, "bold"), bg="#F8F8F8").pack(pady=10)

        summary_columns = ["Warehouse ID", "Total Sacks"] + all_grains + ["Location", "Pest Control", "Tamper Control", "Condition", "Battery %"]
        summary_tree = ttk.Treeview(inspect_win, columns=summary_columns, show='headings', height=1)
        for col in summary_columns:
            summary_tree.heading(col, text=col)
            width = 100 if col not in all_grains else 120
            summary_tree.column(col, width=width, anchor='center')
        summary_tree.pack(pady=10, padx=20, fill='x')

        # Generate dummy values for warehouse-level details
        pest_status = random.choice(["No Pest", "Pest Detected"])
        tamper_status = random.choice(["No Tamper", "Tampered"])
        condition = random.choice(["Good", "Edible", "Dispose"])
        battery = random.randint(20,100)

        total_sacks = len(warehouse_sacks)
        grain_qty = {grain: 0 for grain in all_grains}
        for grain in all_grains:
            qty_sum = sum(s.get('quantity',0) for s in warehouse_sacks if s.get('grain_type')==grain)
            if qty_sum == 0:
                qty_sum = random.randint(50,500)
            grain_qty[grain] = qty_sum

        summary_row = [warehouse_id, total_sacks] + [grain_qty[g] for g in all_grains] + [wh.get('location','N/A'), pest_status, tamper_status, condition, battery]
        summary_tree.insert("", "end", values=summary_row)

        # ------------------------------
        # Sacks Table
        # ------------------------------
        tk.Label(inspect_win, text=f"Warehouse {warehouse_id} - All Sacks", font=("Arial", 14, "bold"), bg="#F8F8F8").pack(pady=10)

        sack_columns = ["Sack ID", "Grain Type", "Quantity (Kg)"]
        sack_tree = ttk.Treeview(inspect_win, columns=sack_columns, show='headings', height=15)
        for col in sack_columns:
            sack_tree.heading(col, text=col)
            sack_tree.column(col, width=200, anchor='center')
        sack_tree.pack(pady=10, padx=20, fill='x')

        for s in warehouse_sacks:
            sack_tree.insert("", "end", values=[s['sack_id'], s['grain_type'], s['quantity']])

        # ------------------------------
        # Sack Detail Window on Double Click
        # ------------------------------
        def inspect_sack(event):
            selected_sack = sack_tree.focus()
            if not selected_sack:
                return
            sack_values = sack_tree.item(selected_sack, 'values')
            sack_id = sack_values[0]
            sack_data_entry = next((s for s in warehouse_sacks if s['sack_id']==sack_id), None)
            if not sack_data_entry:
                return

            sack_detail_win = tk.Toplevel(inspect_win)
            sack_detail_win.title(f"Sack {sack_id} Details")
            sack_detail_win.geometry("700x400")
            sack_detail_win.configure(bg="#F8F8F8")

            tk.Label(sack_detail_win, text=f"Sack {sack_id} Details", font=("Arial", 14, "bold"), bg="#F8F8F8").pack(pady=10)

            moisture = round(random.uniform(10,16),1)
            temperature = round(random.uniform(20,30),1)
            pest_status = random.choice(["No Pest", "Pest Detected"])
            battery = random.randint(10,100)
            condition = random.choice(["Good", "Edible", "Dispose"])
            color_map = {"Good":"green","Edible":"orange","Dispose":"red"}

            info_frame = tk.Frame(sack_detail_win, bg="#F8F8F8")
            info_frame.pack(pady=10, padx=20, fill='x')
            tk.Label(info_frame, text=f"Sack ID: {sack_id}", bg="#F8F8F8", font=("Arial",12)).grid(row=0,column=0, sticky='w', pady=2)
            tk.Label(info_frame, text=f"QR ID: QR{sack_id:03d}", bg="#F8F8F8", font=("Arial",12)).grid(row=1,column=0, sticky='w', pady=2)
            tk.Label(info_frame, text=f"Grain: {sack_data_entry['grain_type']}", bg="#F8F8F8", font=("Arial",12)).grid(row=2,column=0, sticky='w', pady=2)
            tk.Label(info_frame, text=f"Quantity: {sack_data_entry['quantity']} Kg", bg="#F8F8F8", font=("Arial",12)).grid(row=3,column=0, sticky='w', pady=2)
            tk.Label(info_frame, text=f"Moisture: {moisture}%", bg="#F8F8F8", font=("Arial",12)).grid(row=4,column=0, sticky='w', pady=2)
            tk.Label(info_frame, text=f"Temperature: {temperature} °C", bg="#F8F8F8", font=("Arial",12)).grid(row=5,column=0, sticky='w', pady=2)
            tk.Label(info_frame, text=f"Pest Control: {pest_status}", bg="#F8F8F8", font=("Arial",12)).grid(row=6,column=0, sticky='w', pady=2)
            tk.Label(info_frame, text=f"Condition: {condition}", bg="#F8F8F8", font=("Arial",12), fg=color_map[condition]).grid(row=7,column=0, sticky='w', pady=2)

            tk.Label(info_frame, text="Battery Level:", bg="#F8F8F8", font=("Arial",12)).grid(row=8,column=0, sticky='w', pady=2)
            battery_bar = ttk.Progressbar(info_frame, orient='horizontal', length=200, mode='determinate', maximum=100)
            battery_bar['value'] = battery
            battery_bar.grid(row=9,column=0, sticky='w', pady=2)

        sack_tree.bind("<Double-1>", inspect_sack)

    inspect_btn = tk.Button(dash, text="INSPECT WAREHOUSE", font=("Arial", 12, "bold"),
                            bg="#D1F0D1", state='normal', width=25, height=2, command=inspect_selected_warehouse)
    inspect_btn.pack(pady=10)
    tk.Label(dash, text="Select a warehouse row and click INSPECT to view sacks.", 
             bg="#F8F8F8", fg="#666666", font=("Arial", 10)).pack()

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
         bg="#1E4D8B", fg="white", font=("Arial", 16, "bold")).pack(pady=(10,0))
tk.Label(header_frame, text="Government & Retail Grain Safety Platform", 
         bg="#1E4D8B", fg="#D9E6FF", font=("Arial", 10)).pack()

tk.Label(role_window, text="Select Access Type", 
         bg="#F2F5F9", font=("Arial", 14, "bold")).pack(pady=10)

tk.Button(role_window, text="🏛  Government Employee", font=("Arial", 12, "bold"),
          bg="#CCEBFF", command=govt_selected, width=30, height=2).pack(pady=5)
tk.Button(role_window, text="🛒  Retailer", font=("Arial", 12, "bold"),
          bg="#E0E0E0", command=retailer_selected, width=30, height=2).pack(pady=5)

tk.Label(role_window, text="Powered by Smart Sack Sensor Network", 
         bg="#F2F5F9", fg="#666666", font=("Arial", 9)).pack(side='bottom', pady=10)

role_window.mainloop()
