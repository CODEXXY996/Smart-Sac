import json
import tkinter as tk
from tkinter import ttk, messagebox

# =====================================================
# LOAD JSON (WAREHOUSE ONLY)
# =====================================================
with open("IP3.json", "r") as f:
    data = json.load(f)

warehouses = data["warehouses"]

# =====================================================
# ROLE SELECTION SCREEN
# =====================================================
def role_selection():

    root = tk.Tk()
    root.title("Smart Sack Monitoring System")
    root.geometry("520x320")
    root.configure(bg="#f2f4f8")
    root.resizable(False, False)

    # Header
    header = tk.Frame(root, bg="#1f4a8a", height=70)
    header.pack(fill="x")

    tk.Label(
        header,
        text="SMART SACK MONITORING SYSTEM",
        bg="#1f4a8a",
        fg="white",
        font=("Segoe UI", 14, "bold")
    ).pack(pady=(12, 2))

    tk.Label(
        header,
        text="Government & Retail Grain Safety Platform",
        bg="#1f4a8a",
        fg="#cfe0ff",
        font=("Segoe UI", 9)
    ).pack()

    # Body
    tk.Label(
        root,
        text="Select Access Type",
        bg="#f2f4f8",
        font=("Segoe UI", 13, "bold")
    ).pack(pady=20)

    tk.Button(
        root,
        text="🏛  Government Employee",
        font=("Segoe UI", 11, "bold"),
        bg="#cfe0ff",
        width=30,
        height=2,
        command=lambda: open_warehouse_dashboard(root)
    ).pack(pady=10)

    tk.Button(
        root,
        text="🛒  Retailer",
        font=("Segoe UI", 11, "bold"),
        bg="#dddddd",
        width=30,
        height=2,
        command=lambda: messagebox.showinfo(
            "Info", "Retailer flow will be implemented later."
        )
    ).pack()

    tk.Label(
        root,
        text="Powered by Smart Sack Sensor Network",
        bg="#f2f4f8",
        fg="#555555",
        font=("Segoe UI", 9)
    ).pack(side="bottom", pady=10)

    root.mainloop()

# =====================================================
# WAREHOUSE DASHBOARD (GOVT)
# =====================================================
def open_warehouse_dashboard(prev_window):
    prev_window.destroy()

    win = tk.Tk()
    win.title("Government Warehouse Overview")
    win.geometry("1150x550")
    win.configure(bg="#f7f7f7")
    win.resizable(False, False)

    # Header
    header = tk.Frame(win, bg="#243b64", height=70)
    header.pack(fill="x")

    tk.Label(
        header,
        text="Warehouse Overview (Government)",
        bg="#243b64",
        fg="white",
        font=("Segoe UI", 15, "bold")
    ).pack(anchor="w", padx=20, pady=18)

    # Table
    columns = ("Warehouse ID", "Grain Types", "No. of Grain Types", "Location")
    table = ttk.Treeview(win, columns=columns, show="headings", height=12)

    for col in columns:
        table.heading(col, text=col)
        table.column(col, anchor="center")

    table.column("Warehouse ID", width=130)
    table.column("Grain Types", width=520)
    table.column("No. of Grain Types", width=150)
    table.column("Location", width=260)

    # Insert data (JSON-CORRECT)
    for wh in warehouses:
        sacks = wh.get("sacks", [])
        grains = sorted(set(s.get("grain_type", "N/A") for s in sacks))
        grain_str = ", ".join(grains) if grains else "N/A"

        table.insert(
            "",
            "end",
            values=(
                wh.get("warehouse_id"),
                grain_str,
                len(grains),
                wh.get("location")
            )
        )

    table.pack(padx=40, pady=40)

    # Inspect button (disabled intentionally)
    tk.Button(
        win,
        text="INSPECT WAREHOUSE",
        font=("Segoe UI", 11, "bold"),
        bg="#cfe8cf",
        width=30,
        height=2,
        state="disabled"
    ).pack(pady=10)

    tk.Label(
        win,
        text="Inspection will load Smart Sack (SAC) sensor data next.",
        bg="#f7f7f7",
        fg="#555555",
        font=("Segoe UI", 9)
    ).pack(pady=5)

    win.mainloop()

# =====================================================
# START APP
# =====================================================
role_selection()
