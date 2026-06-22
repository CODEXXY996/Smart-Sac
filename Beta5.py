import json
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
import random

# Load warehouse data
with open('IP3.json', 'r') as f:
    data = json.load(f)
warehouses = data.get('warehouses', [])

# =========================
# WAREHOUSE DASHBOARD FUNCTION
# =========================
def open_warehouse_dashboard():
    dash = tk.Tk()
    dash.title("Government Warehouse Overview")
    dash.geometry("1400x650")
    dash.configure(bg="#F8F8F8")

    # Header
    header = tk.Frame(dash, bg="#264773", height=70)
    header.pack(fill='x')
    tk.Label(header, text="Warehouse Overview (Government)", 
             bg="#264773", fg="white", font=("Arial", 16, "bold")).pack(padx=20, pady=20, anchor='w')

    # Collect all unique grain names
    all_grains = set()
    for wh in warehouses:
        for sack in wh.get('sacks', []):
            all_grains.add(sack.get('grain_type', 'Unknown'))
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

    # Prepare full data with dummy quantities
    full_data = []
    for wh in warehouses:
        sacks = wh.get('sacks', [])
        total_sacks = len(sacks)
        grain_qty = {grain: 0 for grain in all_grains}
        for grain in all_grains:
            qty_sum = sum(s.get('quantity', 0) for s in sacks if s.get('grain_type') == grain)
            if qty_sum == 0:
                qty_sum = random.randint(50, 500)
            grain_qty[grain] = qty_sum
        row = [wh.get('warehouse_id', 'N/A'), total_sacks] + [grain_qty[g] for g in all_grains] + [wh.get('location', 'N/A')]
        full_data.append(row)

    # Function to populate table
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

    # Inspect Button
    inspect_btn = tk.Button(dash, text="INSPECT WAREHOUSE", font=("Arial", 12, "bold"),
                            bg="#D1F0D1", state='disabled', width=25, height=2)
    inspect_btn.pack(pady=10)
    tk.Label(dash, text="Inspection will load Smart Sack (SAC) sensor data next.", 
             bg="#F8F8F8", fg="#666666", font=("Arial", 10)).pack()

    dash.mainloop()

# Function to sort columns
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
