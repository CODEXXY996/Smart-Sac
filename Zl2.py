import tkinter as tk
from tkinter import ttk, messagebox

# ==============================
# SHARED DATA (dummy values like ration system)
# ==============================
# Receiver points instead of shop numbers
receiver_points = ["Pune Port", "Mumbai Port", "Visakhapatnam Port", "Chennai Port"]

inventory = {
    "Organic Prawns": 200,
    "Organic Shrimp": 350,
    "Organic Apples": 500,
    "Organic Bananas": 600,
    "Organic Mangoes": 400
}

# Each request keeps 3-system flow: Receiver -> Product -> Qty/Status
requests = []

# ==============================
# STYLE (modern look using ttk)
# ==============================
def apply_style():
    style = ttk.Style()
    style.theme_use('clam')

    style.configure("TFrame", background="#f5f7fa")
    style.configure("TLabel", background="#f5f7fa", font=("Segoe UI", 10))
    style.configure("Title.TLabel", font=("Segoe UI", 16, "bold"))
    style.configure("Header.TLabel", font=("Segoe UI", 12, "bold"))
    style.configure("TButton", font=("Segoe UI", 10), padding=6)
    style.configure("Treeview",
                    font=("Segoe UI", 10),
                    rowheight=28)
    style.configure("Treeview.Heading",
                    font=("Segoe UI", 10, "bold"))

# ==============================
# MAIN START SCREEN
# ==============================
def start_screen():
    root = tk.Tk()
    root.title("Organic Warehouse Export Prototype")
    root.geometry("420x280")
    root.configure(bg="#f5f7fa")

    apply_style()

    frame = ttk.Frame(root, padding=30)
    frame.pack(expand=True, fill="both")

    ttk.Label(frame, text="Select Role", style="Title.TLabel").pack(pady=20)

    ttk.Button(frame, text="Warehouse Manager",
               command=lambda: open_manager(root), width=30).pack(pady=10)
    ttk.Button(frame, text="Retailer",
               command=lambda: open_retailer(root), width=30).pack(pady=10)

    root.mainloop()

# ==============================
# WAREHOUSE MANAGER DASHBOARD
# ==============================
def open_manager(parent):
    parent.destroy()
    wm = tk.Tk()
    wm.title("Warehouse Manager Dashboard")
    wm.geometry("900x520")
    wm.configure(bg="#f5f7fa")

    apply_style()

    main = ttk.Frame(wm, padding=20)
    main.pack(expand=True, fill="both")

    ttk.Label(main, text="Warehouse Inventory", style="Header.TLabel").pack(anchor="w")

    inv_tree = ttk.Treeview(main, columns=("Product", "Quantity"), show="headings", height=6)
    inv_tree.heading("Product", text="Product")
    inv_tree.heading("Quantity", text="Available Quantity")
    inv_tree.column("Product", width=300)
    inv_tree.column("Quantity", width=150, anchor="center")
    inv_tree.pack(fill="x", pady=8)

    def refresh_inventory():
        inv_tree.delete(*inv_tree.get_children())
        for item, qty in inventory.items():
            inv_tree.insert("", tk.END, values=(item, qty))

    refresh_inventory()

    ttk.Separator(main).pack(fill="x", pady=15)

    ttk.Label(main, text="Retailer Requests", style="Header.TLabel").pack(anchor="w")

    # Three-system flow: Receiver | Product | Qty | Status
    req_tree = ttk.Treeview(
        main,
        columns=("Receiver", "Product", "Qty", "Status"),
        show="headings",
        height=6
    )
    for col in ("Receiver", "Product", "Qty", "Status"):
        req_tree.heading(col, text=col)

    req_tree.column("Receiver", width=200)
    req_tree.column("Product", width=250)
    req_tree.column("Qty", width=100, anchor="center")
    req_tree.column("Status", width=120, anchor="center")

    req_tree.pack(fill="x", pady=8)

    def refresh_requests():
        req_tree.delete(*req_tree.get_children())
        for r in requests:
            req_tree.insert("", tk.END,
                            values=(r["receiver"], r["item"], r["qty"], r["status"]))

    refresh_requests()

    def approve_reject():
        selected = req_tree.focus()
        if not selected:
            messagebox.showwarning("Select", "Select a request first")
            return

        receiver, item, qty, status = req_tree.item(selected, "values")
        qty = int(qty)

        for r in requests:
            if r["receiver"] == receiver and r["item"] == item and r["status"] == "Pending":
                if inventory[item] >= qty:
                    inventory[item] -= qty
                    r["status"] = "Approved"
                else:
                    r["status"] = "Rejected"

        refresh_inventory()
        refresh_requests()

    ttk.Button(main, text="Approve / Reject Request",
               command=approve_reject).pack(pady=10)

    wm.mainloop()

# ==============================
# RETAILER DASHBOARD
# ==============================
def open_retailer(parent):
    parent.destroy()
    rt = tk.Tk()
    rt.title("Retailer Dashboard")
    rt.geometry("900x520")
    rt.configure(bg="#f5f7fa")

    apply_style()

    main = ttk.Frame(rt, padding=20)
    main.pack(expand=True, fill="both")

    ttk.Label(main, text="Available Products", style="Header.TLabel").pack(anchor="w")

    inv_tree = ttk.Treeview(main, columns=("Product", "Quantity"), show="headings", height=6)
    inv_tree.heading("Product", text="Product")
    inv_tree.heading("Quantity", text="Available Quantity")
    inv_tree.column("Product", width=300)
    inv_tree.column("Quantity", width=150, anchor="center")
    inv_tree.pack(fill="x", pady=8)

    def refresh_inventory():
        inv_tree.delete(*inv_tree.get_children())
        for item, qty in inventory.items():
            inv_tree.insert("", tk.END, values=(item, qty))

    refresh_inventory()

    ttk.Separator(main).pack(fill="x", pady=15)

    form = ttk.Frame(main)
    form.pack(fill="x", pady=10)

    ttk.Label(form, text="Receiver Point:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
    receiver_var = tk.StringVar()
    ttk.Combobox(form, textvariable=receiver_var,
                 values=receiver_points, width=28).grid(row=0, column=1)

    ttk.Label(form, text="Product:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
    product_var = tk.StringVar()
    ttk.Combobox(form, textvariable=product_var,
                 values=list(inventory.keys()), width=28).grid(row=1, column=1)

    ttk.Label(form, text="Quantity:").grid(row=2, column=0, padx=5, pady=5, sticky="w")
    qty_var = tk.IntVar()
    ttk.Entry(form, textvariable=qty_var, width=30).grid(row=2, column=1)

    def submit_request():
        if not receiver_var.get() or not product_var.get() or qty_var.get() <= 0:
            messagebox.showwarning("Invalid", "Fill all fields correctly")
            return

        requests.append({
            "receiver": receiver_var.get(),
            "item": product_var.get(),
            "qty": qty_var.get(),
            "status": "Pending"
        })

        messagebox.showinfo("Submitted", "Request submitted successfully")
        qty_var.set(0)

    ttk.Button(main, text="Submit Request",
               command=submit_request).pack(pady=10)

    ttk.Label(main, text="Request Status", style="Header.TLabel").pack(anchor="w")

    status_tree = ttk.Treeview(
        main,
        columns=("Receiver", "Product", "Qty", "Status"),
        show="headings",
        height=6
    )

    for col in ("Receiver", "Product", "Qty", "Status"):
        status_tree.heading(col, text=col)

    status_tree.column("Receiver", width=200)
    status_tree.column("Product", width=250)
    status_tree.column("Qty", width=100, anchor="center")
    status_tree.column("Status", width=120, anchor="center")

    status_tree.pack(fill="x", pady=8)

    def refresh_status():
        status_tree.delete(*status_tree.get_children())
        for r in requests:
            status_tree.insert("", tk.END,
                               values=(r["receiver"], r["item"], r["qty"], r["status"]))
        rt.after(2000, refresh_status)

    refresh_status()

    rt.mainloop()

# ==============================
# RUN APP
# ==============================
start_screen()