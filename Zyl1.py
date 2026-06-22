import tkinter as tk
from tkinter import ttk, messagebox

# ==============================
# SHARED DATA (same logic as ration system)
# ==============================
inventory = {
    "Organic Prawns": 200,
    "Organic Shrimp": 350,
    "Organic Apples": 500,
    "Organic Bananas": 600,
    "Organic Mangoes": 400
}

requests = []  # stores retailer requests

# ==============================
# MAIN START SCREEN
# ==============================
def start_screen():
    root = tk.Tk()
    root.title("Organic Warehouse Prototype")
    root.geometry("400x250")

    tk.Label(root, text="Select Role", font=("Arial", 16, "bold")).pack(pady=30)

    tk.Button(root, text="Warehouse Manager", width=25, command=lambda: open_manager(root)).pack(pady=10)
    tk.Button(root, text="Retailer", width=25, command=lambda: open_retailer(root)).pack(pady=10)

    root.mainloop()

# ==============================
# WAREHOUSE MANAGER DASHBOARD
# ==============================
def open_manager(parent):
    parent.destroy()
    wm = tk.Tk()
    wm.title("Warehouse Manager Dashboard")
    wm.geometry("700x450")

    tk.Label(wm, text="Warehouse Inventory", font=("Arial", 14, "bold")).pack(pady=5)

    tree = ttk.Treeview(wm, columns=("Item", "Quantity"), show="headings")
    tree.heading("Item", text="Product")
    tree.heading("Quantity", text="Available Quantity")
    tree.pack(pady=10, fill=tk.X)

    def refresh_inventory():
        tree.delete(*tree.get_children())
        for item, qty in inventory.items():
            tree.insert("", tk.END, values=(item, qty))

    refresh_inventory()

    tk.Label(wm, text="Retailer Requests", font=("Arial", 14, "bold")).pack(pady=5)

    req_tree = ttk.Treeview(wm, columns=("Item", "Qty", "Status"), show="headings")
    req_tree.heading("Item", text="Product")
    req_tree.heading("Qty", text="Requested Qty")
    req_tree.heading("Status", text="Status")
    req_tree.pack(pady=10, fill=tk.X)

    def refresh_requests():
        req_tree.delete(*req_tree.get_children())
        for r in requests:
            req_tree.insert("", tk.END, values=(r["item"], r["qty"], r["status"]))

    refresh_requests()

    def approve():
        selected = req_tree.focus()
        if not selected:
            return
        values = req_tree.item(selected, "values")
        for r in requests:
            if r["item"] == values[0] and r["status"] == "Pending":
                if inventory[r["item"]] >= r["qty"]:
                    inventory[r["item"]] -= r["qty"]
                    r["status"] = "Approved"
                else:
                    r["status"] = "Rejected"
        refresh_inventory()
        refresh_requests()

    tk.Button(wm, text="Approve / Reject", command=approve).pack(pady=10)

    wm.mainloop()

# ==============================
# RETAILER DASHBOARD
# ==============================
def open_retailer(parent):
    parent.destroy()
    rt = tk.Tk()
    rt.title("Retailer Dashboard")
    rt.geometry("700x450")

    tk.Label(rt, text="Available Products", font=("Arial", 14, "bold")).pack(pady=5)

    tree = ttk.Treeview(rt, columns=("Item", "Quantity"), show="headings")
    tree.heading("Item", text="Product")
    tree.heading("Quantity", text="Available Qty")
    tree.pack(pady=10, fill=tk.X)

    def refresh_inventory():
        tree.delete(*tree.get_children())
        for item, qty in inventory.items():
            tree.insert("", tk.END, values=(item, qty))

    refresh_inventory()

    form = tk.Frame(rt)
    form.pack(pady=10)

    tk.Label(form, text="Product:").grid(row=0, column=0)
    product_var = tk.StringVar()
    ttk.Combobox(form, textvariable=product_var, values=list(inventory.keys()), width=25).grid(row=0, column=1)

    tk.Label(form, text="Quantity:").grid(row=1, column=0)
    qty_var = tk.IntVar()
    tk.Entry(form, textvariable=qty_var).grid(row=1, column=1)

    def submit_request():
        if not product_var.get() or qty_var.get() <= 0:
            return
        requests.append({
            "item": product_var.get(),
            "qty": qty_var.get(),
            "status": "Pending"
        })
        messagebox.showinfo("Request Sent", "Request submitted successfully")

    tk.Button(rt, text="Request Stock", command=submit_request).pack(pady=10)

    tk.Label(rt, text="Request Status", font=("Arial", 14, "bold")).pack(pady=5)

    status_tree = ttk.Treeview(rt, columns=("Item", "Qty", "Status"), show="headings")
    status_tree.heading("Item", text="Product")
    status_tree.heading("Qty", text="Quantity")
    status_tree.heading("Status", text="Status")
    status_tree.pack(pady=10, fill=tk.X)

    def refresh_status():
        status_tree.delete(*status_tree.get_children())
        for r in requests:
            status_tree.insert("", tk.END, values=(r["item"], r["qty"], r["status"]))
        rt.after(2000, refresh_status)

    refresh_status()

    rt.mainloop()

# ==============================
# RUN APP
# ==============================
start_screen()
