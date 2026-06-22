import json
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
import random  # for generating dummy quantities

# =========================
# Load Warehouse Data
# =========================
with open('IP3.json', 'r') as f:
    data = json.load(f)
warehouses = data.get('warehouses', [])

# =========================
# WAREHOUSE DASHBOARD FUNCTION
# =========================
def open_warehouse_dashboard():
    dash = tk.Tk()
    dash.title("Government Warehouse Overview")
    dash.geometry("1300x550")
    dash.configure(bg="#F8F8F8")

    # Header
    header = tk.Frame(dash, bg="#264773", height=70)
    header.pack(fill='x')
    tk.Label(header, text="Warehouse Overview (Government)", 
             bg="#264773", fg="white", font=("Arial", 16, "bold")).pack(padx=20, pady=20, anchor='w')

    # Collect all unique grain names across all warehouses
    all_grains = set()
    for wh in warehouses:
        for sack in wh.get('sacks', []):
            all_grains.add(sack.get('grain_type', 'Unknown'))
    all_grains = sorted(list(all_grains))

    # Table columns
    columns = ["Warehouse ID", "Total Sacks"] + all_grains + ["Location"]
    tree = ttk.Treeview(dash, columns=columns, show='headings', height=15)

    # Set column headings and widths
    for col in columns:
        width = 150 if col in all_grains else 120
        tree.heading(col, text=col)
        tree.column(col, width=width, anchor='center')
    tree.pack(pady=20, padx=20, fill='x')

    # Insert data with dummy/sample quantities
    for wh in warehouses:
        sacks = wh.get('sacks', [])
        total_sacks = len(sacks)
        grain_qty = {grain: 0 for grain in all_grains}

        for grain in all_grains:
            # Sum actual quantities if present
            qty_sum = sum(s.get('quantity', 0) for s in sacks if s.get('grain_type') == grain)
            # If no quantity, generate a dummy random value for testing
            if qty_sum == 0:
                qty_sum = random.randint(50, 500)  # dummy quantity range
            grain_qty[grain] = qty_sum

        row = [wh.get('warehouse_id', 'N/A'), total_sacks] + [grain_qty[g] for g in all_grains] + [wh.get('location', 'N/A')]
        tree.insert("", "end", values=row)

    # Inspect Button (currently inactive)
    inspect_btn = tk.Button(dash, text="INSPECT WAREHOUSE", font=("Arial", 12, "bold"),
                            bg="#D1F0D1", state='disabled', width=25, height=2)
    inspect_btn.pack(pady=10)

    tk.Label(dash, text="Inspection will load Smart Sack (SAC) sensor data next.", 
             bg="#F8F8F8", fg="#666666", font=("Arial", 10)).pack()

# =========================
# Role Selection Screen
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

# Header
header_frame = tk.Frame(role_window, bg="#1E4D8B", height=80)
header_frame.pack(fill='x')
tk.Label(header_frame, text="SMART SACK MONITORING SYSTEM", 
         bg="#1E4D8B", fg="white", font=("Arial", 16, "bold")).pack(pady=(10,0))
tk.Label(header_frame, text="Government & Retail Grain Safety Platform", 
         bg="#1E4D8B", fg="#D9E6FF", font=("Arial", 10)).pack()

# Instruction
tk.Label(role_window, text="Select Access Type", 
         bg="#F2F5F9", font=("Arial", 14, "bold")).pack(pady=10)

# Buttons
tk.Button(role_window, text="🏛  Government Employee", font=("Arial", 12, "bold"),
          bg="#CCEBFF", command=govt_selected, width=30, height=2).pack(pady=5)
tk.Button(role_window, text="🛒  Retailer", font=("Arial", 12, "bold"),
          bg="#E0E0E0", command=retailer_selected, width=30, height=2).pack(pady=5)

# Footer
tk.Label(role_window, text="Powered by Smart Sack Sensor Network", 
         bg="#F2F5F9", fg="#666666", font=("Arial", 9)).pack(side='bottom', pady=10)

role_window.mainloop()
