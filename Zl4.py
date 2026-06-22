import tkinter as tk
from tkinter import ttk, messagebox
import threading

# Try importing speech recognition
try:
    import speech_recognition as sr
    speech_enabled = True
except ImportError:
    speech_enabled = False
    print("SpeechRecognition module not found. Voice commands disabled.")

# Dummy warehouse data
warehouse_data = [
    ["Organic Prawns", 200, 50, 100, 350],
    ["Organic Shrimp", 350, 80, 150, 580],
    ["Organic Apples", 500, 200, 300, 1000],
    ["Organic Bananas", 600, 100, 400, 1100],
    ["Organic Mangoes", 400, 50, 200, 650]
]

# Dummy retailer requests
retailer_requests = [
    ["Pune Port", "Organic Prawns", 50, "Pending"],
    ["Visakhapatnam Port", "Organic Mangoes", 100, "Pending"]
]

# Function to set up GUI
def setup_gui(root):
    root.title("Warehouse Manager Dashboard")
    root.geometry("800x500")

    # Title
    title_label = tk.Label(root, text="Warehouse Manager Dashboard", font=("Arial", 16, "bold"))
    title_label.pack(pady=10)

    # Warehouse Inventory Frame
    inv_frame = tk.LabelFrame(root, text="Warehouse Inventory", padx=10, pady=10)
    inv_frame.pack(padx=10, pady=5, fill="x")

    inv_table = ttk.Treeview(inv_frame, columns=("Product", "Cold Storage", "Processing", "Ready to Export", "Total Qty"), show="headings", height=5)
    for col in inv_table["columns"]:
        inv_table.heading(col, text=col)
        inv_table.column(col, width=120)
    for row in warehouse_data:
        inv_table.insert("", tk.END, values=row)
    inv_table.pack(fill="x")

    # Retailer Requests Frame
    req_frame = tk.LabelFrame(root, text="Retailer Requests", padx=10, pady=10)
    req_frame.pack(padx=10, pady=5, fill="x")

    req_table = ttk.Treeview(req_frame, columns=("Receiver", "Product", "Qty", "Status"), show="headings", height=5)
    for col in req_table["columns"]:
        req_table.heading(col, text=col)
        req_table.column(col, width=150)
    for row in retailer_requests:
        req_table.insert("", tk.END, values=row)
    req_table.pack(fill="x")

# Voice command function
def start_voice_command():
    if not speech_enabled:
        print("Voice commands are disabled.")
        return

    recognizer = sr.Recognizer()
    mic = sr.Microphone()

    while True:
        try:
            print("Listening for voice commands...")
            with mic as source:
                recognizer.adjust_for_ambient_noise(source)
                audio = recognizer.listen(source)
            command = recognizer.recognize_google(audio)
            command = command.lower()
            print("You said:", command)

            # Example commands
            if "show inventory" in command:
                messagebox.showinfo("Voice Command", "Showing Warehouse Inventory")
            elif "show requests" in command:
                messagebox.showinfo("Voice Command", "Showing Retailer Requests")
            elif "exit" in command:
                print("Exiting voice command...")
                break
        except Exception as e:
            print("Voice command error:", str(e))

# Main function
def main():
    root = tk.Tk()
    setup_gui(root)

    # Start voice command in a separate thread so GUI doesn't freeze
    if speech_enabled:
        threading.Thread(target=start_voice_command, daemon=True).start()

    root.mainloop()

if __name__ == "__main__":
    main()
