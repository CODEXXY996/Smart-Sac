import tkinter as tk
from tkinter import ttk, messagebox
import pyttsx3
import speech_recognition as sr

# ---------- Voice Engine Setup ----------
engine = pyttsx3.init()
def speak(text):
    engine.say(text)
    engine.runAndWait()

def listen_command():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        speak("Listening for command...")
        print("Listening...")
        audio = r.listen(source)
    try:
        command = r.recognize_google(audio).lower()
        print("Command:", command)
        return command
    except sr.UnknownValueError:
        speak("Sorry, I did not catch that.")
        return ""
    except sr.RequestError:
        speak("Speech recognition service is unavailable.")
        return ""

# ---------- Dummy Inventory Data ----------
inventory = {
    "Organic Prawns": {"cold": 200, "processing": 50, "ready": 100},
    "Organic Shrimp": {"cold": 350, "processing": 80, "ready": 150},
    "Organic Apples": {"cold": 500, "processing": 200, "ready": 300},
    "Organic Bananas": {"cold": 600, "processing": 100, "ready": 400},
    "Organic Mangoes": {"cold": 400, "processing": 50, "ready": 200}
}

# ---------- Dummy Retailer Requests ----------
retailer_requests = [
    {"receiver": "Pune Port", "product": "Organic Prawns", "qty": 50, "status": "Pending"},
    {"receiver": "Visakhapatnam Port", "product": "Organic Mangoes", "qty": 100, "status": "Pending"}
]

# ---------- GUI Setup ----------
root = tk.Tk()
root.title("Warehouse Manager Dashboard")
root.geometry("900x600")
root.configure(bg="#f5f5f5")

title = tk.Label(root, text="Warehouse Manager Dashboard", font=("Arial", 18, "bold"), bg="#f5f5f5")
title.pack(pady=10)

# ----------- Warehouse Inventory Table -----------
inventory_frame = tk.LabelFrame(root, text="Warehouse Inventory", font=("Arial", 12, "bold"), bg="#f5f5f5")
inventory_frame.pack(fill="x", padx=20, pady=10)

columns = ("Product", "Cold Storage", "Processing", "Ready to Export", "Total Qty")
tree_inventory = ttk.Treeview(inventory_frame, columns=columns, show="headings", height=8)
for col in columns:
    tree_inventory.heading(col, text=col)
    tree_inventory.column(col, width=150, anchor='center')
tree_inventory.pack(fill="x", padx=10, pady=10)

# Insert inventory data
for product, data in inventory.items():
    cold = data.get('cold', 0)
    processing = data.get('processing', 0)
    ready = data.get('ready', 0)
    total = cold + processing + ready
    tree_inventory.insert("", "end", values=(product, cold, processing, ready, total))

# ----------- Retailer Requests Table -----------
requests_frame = tk.LabelFrame(root, text="Retailer Requests", font=("Arial", 12, "bold"), bg="#f5f5f5")
requests_frame.pack(fill="x", padx=20, pady=10)

req_columns = ("Receiver", "Product", "Qty", "Status")
tree_requests = ttk.Treeview(requests_frame, columns=req_columns, show="headings", height=6)
for col in req_columns:
    tree_requests.heading(col, text=col)
    tree_requests.column(col, width=200, anchor='center')
tree_requests.pack(fill="x", padx=10, pady=10)

# Insert retailer requests
for req in retailer_requests:
    tree_requests.insert("", "end", values=(req["receiver"], req["product"], req["qty"], req["status"]))

# ----------- Voice Commands Handling -----------
def process_voice_command():
    command = listen_command()
    if "show inventory" in command:
        speak("Displaying warehouse inventory")
        messagebox.showinfo("Voice Command", "Displaying warehouse inventory")
    elif "show requests" in command:
        speak("Displaying retailer requests")
        messagebox.showinfo("Voice Command", "Displaying retailer requests")
    elif "exit" in command or "close" in command:
        speak("Closing the dashboard. Goodbye!")
        root.destroy()
    else:
        speak("Command not recognized. Try again.")

voice_button = tk.Button(root, text="Voice Command", font=("Arial", 12, "bold"), bg="#4CAF50", fg="white",
                         command=process_voice_command)
voice_button.pack(pady=20)

root.mainloop()
