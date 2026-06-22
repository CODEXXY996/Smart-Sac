import tkinter as tk
from tkinter import ttk, messagebox
import pyttsx3
import threading
import random

# =========================
# VOICE ENGINE SETUP
# =========================
engine = pyttsx3.init()
engine.setProperty('rate', 150)
engine.setProperty('volume', 1.0)
voice_lock = threading.Lock()

def speak(text):
    def run():
        with voice_lock:
            engine.say(text)
            engine.runAndWait()
    threading.Thread(target=run).start()

# =========================
# SAMPLE DATA WITH STATUS
# =========================
warehouse_data = [
    {"ID": 1, "Total":4, "Boiled":339, "Maize":125, "Matta":105, "Wheat":479, "Location":"Kowdiar"},
    {"ID": 2, "Total":4, "Boiled":312, "Maize":92, "Matta":234, "Wheat":64, "Location":"Pettah"},
    {"ID": 3, "Total":4, "Boiled":449, "Maize":311, "Matta":427, "Wheat":237, "Location":"Vazhuthacaud"},
    {"ID": 4, "Total":4, "Boiled":309, "Maize":151, "Matta":301, "Wheat":163, "Location":"Palkulangara"},
    {"ID": 5, "Total":4, "Boiled":423, "Maize":51, "Matta":96, "Wheat":416, "Location":"Thampanoor"},
    {"ID": 6, "Total":4, "Boiled":368, "Maize":394, "Matta":472, "Wheat":453, "Location":"Karamana"},
    {"ID": 7, "Total":4, "Boiled":395, "Maize":439, "Matta":316, "Wheat":478, "Location":"Manacaud"},
    {"ID": 8, "Total":4, "Boiled":494, "Maize":167, "Matta":273, "Wheat":377, "Location":"Pattom"},
    {"ID": 9, "Total":4, "Boiled":63,  "Maize":76,  "Matta":141, "Wheat":375, "Location":"Vellayambalam"},
    {"ID":10, "Total":4, "Boiled":141, "Maize":165, "Matta":473, "Wheat":428, "Location":"Thycadu"}
]

# Randomly assign inspection status for demonstration
status_colors = {"Normal":"#2ecc71", "Issues":"#e74c3c", "Pending":"#f1c40f"}
for w in warehouse_data:
    w["Status"] = random.choice(["Normal","Issues","Pending"])

# =========================
# INSPECT AND REQUEST FUNCTIONS
# =========================
def inspect_sack():
    selected = tree.focus()
    if not selected:
        messagebox.showwarning("Inspect", "Please select a warehouse to inspect!")
        return
    values = tree.item(selected, "values")
    status = tree.item(selected, "tags")[0]
    info = (
        f"Warehouse ID: {values[0]}\n"
        f"Total Sacks: {values[1]}\n"
        f"Boiled Rice: {values[2]}\n"
        f"Maize: {values[3]}\n"
        f"Matta Rice: {values[4]}\n"
        f"Wheat: {values[5]}\n"
        f"Location: {values[6]}\n"
        f"Inspection Status: {status}"
    )
    messagebox.showinfo("Inspect Warehouse", info)
    speak("Inspection details displayed.")

def request_sack():
    selected = tree.focus()
    if not selected:
        messagebox.showwarning("Request", "Please select a warehouse to request sacks from!")
        return
    values = tree.item(selected, "values")
    messagebox.showinfo("Request Sent", f"Request for additional sacks sent to Warehouse ID {values[0]}")
    speak("Request sent successfully.")

# =========================
# MAIN WINDOW
# =========================
root = tk.Tk()
root.title("Government Dashboard")
root.geometry("950x550")
root.configure(bg="#f5f5f5")

# Header
header = tk.Frame(root, bg="#2c3e50", height=50)
header.pack(fill="x")
header_label = tk.Label(header, text="Government Dashboard", bg="#2c3e50", fg="white",
                        font=("Arial", 16, "bold"))
header_label.pack(pady=10)

# Treeview (Table)
columns = ("ID","Total","Boiled","Maize","Matta","Wheat","Location")
tree = ttk.Treeview(root, columns=columns, show="headings", height=15)
for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=100, anchor="center")

# Insert data with tags for color
for w in warehouse_data:
    tree.insert("", "end", values=(w["ID"], w["Total"], w["Boiled"], w["Maize"], w["Matta"], w["Wheat"], w["Location"]),
                tags=(w["Status"],))

# Define tag colors
for status, color in status_colors.items():
    tree.tag_configure(status, background=color, foreground="white")

tree.pack(pady=20, fill="x", padx=20)

# Buttons
btn_frame = tk.Frame(root, bg="#f5f5f5")
btn_frame.pack(pady=10)

inspect_btn = tk.Button(btn_frame, text="Inspect", command=inspect_sack, bg="#3498db", fg="white", width=15, height=2)
inspect_btn.grid(row=0, column=0, padx=10)

request_btn = tk.Button(btn_frame, text="Request", command=request_sack, bg="#2ecc71", fg="white", width=15, height=2)
request_btn.grid(row=0, column=1, padx=10)

# Speak at startup
speak("Welcome to the Government Dashboard")

root.mainloop()
