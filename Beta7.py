

import json
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from PIL import Image, ImageTk
import random
import os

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

    for col in columns:
        width = 150 if col in all_grains else 120
        tree.heading(col, text=col, command=lambda c=col: sort_column(tree, c, False))
        tree.column(col, width=width, anchor='center')

    # Prepare full data
    full_data = []
    for wh in warehouses:
        warehouse_sacks = [s for s in sacks if str(s['warehouse_id']) == str(wh['warehouse_id'])]
        total_sacks = len(warehouse_sacks) if warehouse_sacks else 50  # dummy min 50
        grain_qty = {grain: 0 for grain in all_grains}
        for grain in all_grains:
            qty_sum = sum(s.get('quantity', random.randint(50,500)) for s in warehouse_sacks if s.get('grain_type')==grain)
            if qty_sum == 0:
                qty_sum = random.randint(50,500)
            grain_qty[grain] = qty_sum
        row = [str(wh.get('warehouse_id','N/A')), total_sacks] + [grain_qty[g] for g in all_grains] + [wh.get('location','N/A')]
        full_data.append(row)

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
        warehouse_id = str(values[0])

        warehouse_sacks = [s for s in sacks if str(s.get('warehouse_id')) == warehouse_id]

        # If no sacks in JSON, generate dummy 50 sacks
        if not warehouse_sacks:
            warehouse_sacks = []
            for i in range(1, 51):
                warehouse_sacks.append({
                    'sack_id': f"{i:03d}",
                    'grain_type': random.choice(all_grains) if all_grains else "Grain",
                    'quantity': random.randint(50,500)
                })

        # -----------------------------
        # Pop-up to inspect a specific sack
        # -----------------------------
        def sack_inspection_popup(sack):
            pop = tk.Toplevel(dash)
            pop.title(f"Sack {sack['sack_id']} Inspection")
            pop.geometry("700x500")
            pop.configure(bg="#F8F8F8")

            tk.Label(pop, text=f"Sack ID: {sack['sack_id']}", font=("Arial", 12, "bold"), bg="#F8F8F8").pack(pady=5)
            tk.Label(pop, text=f"Grain Type: {sack.get('grain_type', 'Unknown')}", font=("Arial", 12), bg="#F8F8F8").pack(pady=5)
            tk.Label(pop, text=f"Quantity: {sack.get('quantity', random.randint(50,500))} Kg", font=("Arial", 12), bg="#F8F8F8").pack(pady=5)
            tk.Label(pop, text=f"Moisture: {round(random.uniform(10,16),1)} %", font=("Arial", 12), bg="#F8F8F8").pack(pady=5)
            tk.Label(pop, text=f"Temperature: {round(random.uniform(20,30),1)} °C", font=("Arial", 12), bg="#F8F8F8").pack(pady=5)
            tk.Label(pop, text=f"Pest Control: {random.choice(['No Pest','Pest Detected'])}", font=("Arial", 12), bg="#F8F8F8").pack(pady=5)
            tk.Label(pop, text=f"Condition: {random.choice(['Good','Edible','Dispose'])}", font=("Arial", 12), bg="#F8F8F8").pack(pady=5)
            tk.Label(pop, text=f"Battery: {random.randint(20,100)} %", font=("Arial", 12), bg="#F8F8F8").pack(pady=5)

            # Load grain image from folder (filename same as grain type)
            img_path = os.path.join(os.getcwd(), f"{sack.get('grain_type','Unknown')}.jpg")
            if os.path.exists(img_path):
                img = Image.open(img_path)
                img = img.resize((200,200))
                photo = ImageTk.PhotoImage(img)
                img_label = tk.Label(pop, image=photo)
                img_label.image = photo
                img_label.pack(pady=10)
            else:
                tk.Label(pop, text="Image not found", bg="#F8F8F8").pack(pady=10)

        # -----------------------------
        # GUI to select a sack from this warehouse
        # -----------------------------
        select_win = tk.Toplevel(dash)
        select_win.title(f"Warehouse {warehouse_id} Sacks")
        select_win.geometry("800x600")
        select_win.configure(bg="#F8F8F8")

        tk.Label(select_win, text=f"Select a Sack to Inspect in Warehouse {warehouse_id}", font=("Arial", 14, "bold"), bg="#F8F8F8").pack(pady=10)

        sack_listbox = tk.Listbox(select_win, font=("Arial",12))
        sack_listbox.pack(fill='both', expand=True, padx=20, pady=20)

        for s in warehouse_sacks:
            sack_listbox.insert(tk.END, f"Sack {s['sack_id']} - {s.get('grain_type','Unknown')}")

        def on_sack_select(event):
            selection = sack_listbox.curselection()
            if not selection:
                return
            idx = selection[0]
            sack = warehouse_sacks[idx]

            # Confirmation pop-up
            answer = messagebox.askyesno("Inspect Sack", f"Do you want to inspect Sack {sack['sack_id']}?")
            if answer:
                sack_inspection_popup(sack)

        sack_listbox.bind('<<ListboxSelect>>', on_sack_select)

    inspect_btn = tk.Button(dash, text="INSPECT WAREHOUSE", font=("Arial", 12, "bold"),
                            bg="#D1F0D1", state='normal', width=25, height=2, command=inspect_selected_warehouse)
    inspect_btn.pack(pady=10)
    tk.Label(dash, text="Select a warehouse row and click INSPECT to view all sacks.", 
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
