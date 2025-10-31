import cv2
import numpy as np
import os
import pandas as pd
from datetime import datetime
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

# ---------- FILE PATHS ----------
HOME_DIR = os.path.expanduser("~")
BASE_DIR = os.path.join(HOME_DIR, "SmartAttendance")
KNOWN_FACES_DIR = os.path.join(BASE_DIR, "known_faces")
ATTENDANCE_FILE = os.path.join(BASE_DIR, "attendance.csv")

os.makedirs(KNOWN_FACES_DIR, exist_ok=True)

if not os.path.exists(ATTENDANCE_FILE):
    df = pd.DataFrame(columns=["Name", "Date", "Time"])
    df.to_csv(ATTENDANCE_FILE, index=False)

# ---------- CORE FUNCTIONS ----------
def register_face():
    cap = cv2.VideoCapture(0)
    messagebox.showinfo("Instructions", "Press 's' to capture your face and 'q' to quit.")
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        cv2.imshow("Register Face", frame)
        key = cv2.waitKey(1) & 0xFF
        if key == ord('s'):
            name = simpledialog.askstring("Input", "Enter your name:")
            if name:
                path = os.path.join(KNOWN_FACES_DIR, f"{name}.jpg")
                cv2.imwrite(path, frame)
                messagebox.showinfo("Success", f"Saved {name}'s face successfully!")
            break
        elif key == ord('q'):
            break
    cap.release()
    cv2.destroyAllWindows()
    update_status("Face registered successfully!")

def mark_attendance():
    known = []
    names = []
    for file in os.listdir(KNOWN_FACES_DIR):
        img = cv2.imread(os.path.join(KNOWN_FACES_DIR, file))
        if img is not None:
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            known.append(cv2.resize(gray, (100, 100)))
            names.append(file.split('.')[0])

    if not known:
        messagebox.showerror("Error", "No registered faces found!")
        update_status("No registered faces found.")
        return

    cap = cv2.VideoCapture(0)
    messagebox.showinfo("Instructions", "Press 'q' to quit recognition.")

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        small = cv2.resize(gray, (100, 100))

        best_name = "Unknown"
        best_score = 1e9
        for i, kimg in enumerate(known):
            diff = cv2.absdiff(small, kimg)
            score = np.sum(diff)
            if score < best_score:
                best_score = score
                best_name = names[i]

        if best_score < 5000000:  # adjust if needed
            cv2.putText(frame, f"{best_name} (Present)", (50, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

            now = datetime.now()
            date_str = now.strftime("%Y-%m-%d")
            time_str = now.strftime("%H:%M:%S")
            df = pd.read_csv(ATTENDANCE_FILE)

            if not ((df["Name"] == best_name) & (df["Date"] == date_str)).any():
                new_entry = pd.DataFrame([[best_name, date_str, time_str]],
                                         columns=["Name", "Date", "Time"])
                df = pd.concat([df, new_entry], ignore_index=True)
                df.to_csv(ATTENDANCE_FILE, index=False)

        cv2.imshow("Attendance System", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    update_status("Attendance marked successfully!")
    messagebox.showinfo("Done", "Attendance recorded successfully!")

def show_attendance():
    if not os.path.exists(ATTENDANCE_FILE):
        messagebox.showerror("Error", "No attendance records found!")
        return
    df = pd.read_csv(ATTENDANCE_FILE)
    if df.empty:
        messagebox.showinfo("Info", "No attendance marked yet!")
    else:
        top = tk.Toplevel(root)
        top.title("Attendance Records")
        top.geometry("500x400")
        style = ttk.Style()
        style.configure("Treeview.Heading", font=("Arial", 12, "bold"))
        style.configure("Treeview", font=("Arial", 11))
        tree = ttk.Treeview(top, columns=("Name", "Date", "Time"), show="headings")
        tree.heading("Name", text="Name")
        tree.heading("Date", text="Date")
        tree.heading("Time", text="Time")
        tree.pack(fill="both", expand=True, padx=10, pady=10)
        for _, row in df.iterrows():
            tree.insert("", "end", values=list(row))
        update_status("Displayed attendance records.")

# ---------- UI FUNCTIONS ----------
def update_status(text):
    status_label.config(text=f"Status: {text}")

def on_enter(e):
    e.widget['background'] = '#333'
def on_leave(e):
    e.widget['background'] = e.widget.default_bg

# ---------- MAIN UI ----------
root = tk.Tk()
root.title("Smart Face Attendance System")
root.geometry("550x500")
root.configure(bg="#e6e6e6")

# Title
header = tk.Label(root, text="Smart Face Attendance System", 
                  font=("Arial Rounded MT Bold", 20, "bold"), 
                  fg="#ffffff", bg="#2196F3", pady=10)
header.pack(fill="x")

# Buttons Frame
btn_frame = tk.Frame(root, bg="#e6e6e6")
btn_frame.pack(pady=40)

def create_button(text, command, bg):
    btn = tk.Button(btn_frame, text=text, font=("Arial", 14, "bold"), fg="white", 
                    bg=bg, activebackground="#555", width=20, height=2, 
                    relief="flat", command=command, cursor="hand2")
    btn.default_bg = bg
    btn.bind("<Enter>", on_enter)
    btn.bind("<Leave>", on_leave)
    btn.pack(pady=10)
    return btn

create_button("🧍 Register Face", register_face, "#4CAF50")
create_button("📸 Mark Attendance", mark_attendance, "#2196F3")
create_button("📋 Show Attendance", show_attendance, "#FFC107")
create_button("❌ Exit", root.destroy, "#f44336")

# Status Bar
status_label = tk.Label(root, text="Status: Ready", bg="#ddd", anchor="w", font=("Arial", 11))
status_label.pack(fill="x", side="bottom")

root.mainloop()
