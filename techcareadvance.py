
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import psutil
import socket
import platform
import shutil
import subprocess
import urllib.request
import datetime
import threading
import random
import os
from collections import deque

# ==========================================
# TECHCARE AI - THE COMPUTER HOSPITAL
# ==========================================

BG = "#0b1020"
PANEL = "#151f35"
CARD = "#202d49"
CYAN = "#38e8ff"
PURPLE = "#b58cff"
GREEN = "#43e99b"
RED = "#ff5577"
YELLOW = "#ffd166"
WHITE = "#f4f7ff"
MUTED = "#9baac4"

cpu_history = deque([0] * 50, maxlen=50)
ram_history = deque([0] * 50, maxlen=50)

report = []
monitoring = True
scanning = False

jokes = [
    "Your computer is having a coffee break ☕",
    "Doctor AI is checking your patient's pulse 🩺",
    "Don't panic! It's only a computer 😂",
    "Your RAM called. It needs more breathing space!",
    "CPU is working harder than a college student!",
    "Checking whether your laptop needs a vacation 🏖️",
    "The computer is alive! Probably. 🤖",
    "Searching for invisible computer ghosts 👻",
    "Please wait. The doctor is wearing gloves 🧤"
]

# ==========================================
# SYSTEM DIAGNOSTICS
# ==========================================

def check_internet():
    try:
        urllib.request.urlopen(
            "https://www.google.com",
            timeout=4
        )
        return True
    except Exception:
        return False

def check_dns():
    try:
        socket.gethostbyname("google.com")
        return True
    except Exception:
        return False

def get_local_ip():
    try:
        s = socket.socket(
            socket.AF_INET,
            socket.SOCK_DGRAM
        )
        s.settimeout(2)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "Unavailable"

def get_wifi():
    if platform.system() == "Windows":
        try:
            result = subprocess.run(
                ["netsh", "wlan", "show", "interfaces"],
                capture_output=True,
                text=True,
                timeout=5
            )

            for line in result.stdout.splitlines():
                if "State" in line and ":" in line:
                    state = line.split(":", 1)[1].strip().lower()

                    if state == "connected":
                        return "Connected"

                    if state == "disconnected":
                        return "Disconnected"

            return "Unavailable"

        except Exception:
            return "Unavailable"

    try:
        for name, stats in psutil.net_if_stats().items():
            if (
                stats.isup
                and any(word in name.lower()
                        for word in ["wlan", "wifi", "wi-fi"])
            ):
                return "Connected"

        return "Disconnected"

    except Exception:
        return "Unavailable"

def diagnose():
    results = []

    def add(name, value, status, solution):
        results.append({
            "name": name,
            "value": value,
            "status": status,
            "solution": solution
        })

    # CPU

    cpu = psutil.cpu_percent(interval=0.5)

    add(
        "CPU Health",
        f"{cpu}%",
        cpu < 90,
        "Your CPU needs a break. Close unnecessary programs."
        if cpu >= 90 else "CPU is doing fine. Keep it cool!"
    )

    # RAM

    memory = psutil.virtual_memory()

    add(
        "RAM Health",
        f"{memory.percent}%",
        memory.percent < 90,
        "RAM is sweating! Close unnecessary applications."
        if memory.percent >= 90 else "RAM has enough breathing space."
    )

    # DISK

    disk = shutil.disk_usage(os.path.abspath(os.sep))
    disk_percent = round(
        disk.used / disk.total * 100
    )

    add(
        "Storage Health",
        f"{disk_percent}%",
        disk_percent < 90,
        "Your storage is almost full. Clean unnecessary files!"
        if disk_percent >= 90 else "Storage has sufficient free space."
    )

    # INTERNET

    internet = check_internet()

    add(
        "Internet Connection",
        "Connected" if internet else "Disconnected",
        internet,
        "The internet has disappeared! Check your router and ISP."
        if not internet else "Internet is alive and kicking!"
    )

    # DNS

    dns = check_dns()

    add(
        "DNS Resolution",
        "Working" if dns else "Failed",
        dns,
        "DNS needs attention. Check your network DNS settings."
        if not dns else "Website name resolution is working."
    )

    # LOCAL IP

    ip = get_local_ip()

    add(
        "Local Network",
        ip,
        ip != "Unavailable",
        "No local IP detected. Check your network connection."
        if ip == "Unavailable" else "Your computer has a local IP address."
    )

    # WIFI

    wifi = get_wifi()

    add(
        "Wi-Fi Status",
        wifi,
        wifi == "Connected",
        "Wi-Fi is disconnected or unavailable. Check your adapter."
        if wifi != "Connected" else "Wi-Fi is connected successfully."
    )

    return results

# ==========================================
# GRAPH DRAWING
# ==========================================

def draw_graph(canvas, history, color, title, current):

    canvas.delete("all")

    width = canvas.winfo_width()
    height = canvas.winfo_height()

    if width < 50:
        return

    left = 35
    right = width - 15
    top = 38
    bottom = height - 25

    graph_height = bottom - top
    graph_width = right - left

    canvas.create_text(
        15, 15,
        text=title,
        fill=WHITE,
        anchor="w",
        font=("Arial", 10, "bold")
    )

    canvas.create_text(
        width - 15, 15,
        text=f"{current:.1f}%",
        fill=color,
        anchor="e",
        font=("Arial", 11, "bold")
    )

    # GRID

    for value in range(0, 101, 20):

        y = bottom - (value / 100) * graph_height

        canvas.create_line(
            left, y,
            right, y,
            fill="#33415c",
            dash=(3, 4)
        )

        canvas.create_text(
            17, y,
            text=str(value),
            fill=MUTED,
            font=("Arial", 7)
        )

    # GRAPH

    points = []

    for i, value in enumerate(history):

        x = left + (
            i / max(len(history) - 1, 1)
        ) * graph_width

        y = bottom - (
            value / 100
        ) * graph_height

        points.extend([x, y])

    if len(points) >= 4:

        canvas.create_line(
            *points,
            fill=color,
            width=2,
            smooth=True
        )

# ==========================================
# LIVE MONITORING
# ==========================================

def update_monitor():

    if not monitoring:
        return

    cpu = psutil.cpu_percent(interval=None)
    ram = psutil.virtual_memory().percent

    cpu_history.append(cpu)
    ram_history.append(ram)

    cpu_value.config(
        text=f"{cpu:.1f}%"
    )

    ram_value.config(
        text=f"{ram:.1f}%"
    )

    draw_graph(
        cpu_canvas,
        cpu_history,
        CYAN,
        "CPU UTILIZATION",
        cpu
    )

    draw_graph(
        ram_canvas,
        ram_history,
        PURPLE,
        "RAM UTILIZATION",
        ram
    )

    root.after(1000, update_monitor)

# ==========================================
# FUNNY STATUS MESSAGES
# ==========================================

def change_joke():

    if not monitoring:
        return

    joke_label.config(
        text=random.choice(jokes)
    )

    root.after(5000, change_joke)

# ==========================================
# DISPLAY DIAGNOSTIC RESULTS
# ==========================================

def show_results(results):

    global report
    report = results

    for item in tree.get_children():
        tree.delete(item)

    problems = 0

    for item in results:

        if item["status"] is True:
            status = "HEALTHY"

        elif item["status"] is False:
            status = "WARNING"
            problems += 1

        else:
            status = "CHECK"

        tree.insert(
            "",
            "end",
            values=(
                item["name"],
                item["value"],
                status
            ),
            tags=(status,)
        )

    tree.tag_configure(
        "HEALTHY",
        foreground=GREEN
    )

    tree.tag_configure(
        "WARNING",
        foreground=RED
    )

    tree.tag_configure(
        "CHECK",
        foreground=YELLOW
    )

    problem_label.config(
        text=f"Problems found: {problems} 🔎"
    )

    if problems:

        status_label.config(
            text="⚠ PATIENT NEEDS ATTENTION!",
            fg=RED
        )

        joke_label.config(
            text="Doctor says: We have some work to do! 🩺"
        )

    else:

        status_label.config(
            text="✓ PATIENT IS HEALTHY!",
            fg=GREEN
        )

        joke_label.config(
            text="Doctor says: Your computer deserves a medal! 🏆"
        )

    # RECOMMENDATIONS

    result_text.config(state="normal")
    result_text.delete("1.0", tk.END)

    for item in results:

        if item["status"] is False:
            icon = "⚠"
        elif item["status"] is True:
            icon = "✓"
        else:
            icon = "?"

        result_text.insert(
            tk.END,
            f"{icon} {item['name']}\n"
            f"   Result: {item['value']}\n"
            f"   Doctor's advice: {item['solution']}\n\n"
        )

    result_text.config(state="disabled")

# ==========================================
# RUN DIAGNOSIS
# ==========================================

def run_diagnosis():

    global scanning

    if scanning:
        return

    scanning = True

    scan_button.config(
        state="disabled",
        text="DOCTOR IS CHECKING..."
    )

    status_label.config(
        text="🩺 CHECKUP IN PROGRESS...",
        fg=YELLOW
    )

    joke_label.config(
        text="Please don't disturb the doctor! 😂"
    )

    def worker():

        try:
            results = diagnose()

            root.after(
                0,
                lambda: show_results(results)
            )

        except Exception as error:

            root.after(
                0,
                lambda: messagebox.showerror(
                    "Doctor Error",
                    str(error)
                )
            )

        finally:

            def finish():
                global scanning
                scanning = False

                scan_button.config(
                    state="normal",
                    text="🩺 RUN FULL CHECKUP"
                )

            root.after(0, finish)

    threading.Thread(
        target=worker,
        daemon=True
    ).start()

# ==========================================
# EXPORT REPORT
# ==========================================

def export_report():

    if not report:

        messagebox.showwarning(
            "No Checkup",
            "Doctor has not examined the patient yet!"
        )

        return

    path = filedialog.asksaveasfilename(
        defaultextension=".txt",
        filetypes=[("Text Files", "*.txt")],
        initialfile="TechCare_Health_Report.txt"
    )

    if not path:
        return

    with open(
        path,
        "w",
        encoding="utf-8"
    ) as file:

        file.write("TECHCARE AI - COMPUTER HEALTH REPORT\n")
        file.write("=" * 50 + "\n")

        file.write(
            f"Date: {datetime.datetime.now()}\n"
        )

        file.write(
            f"Computer: {platform.node()}\n"
        )

        file.write(
            f"Operating System: {platform.platform()}\n"
        )

        file.write(
            f"Processor: {platform.processor()}\n\n"
        )

        for item in report:

            file.write(
                f"Component: {item['name']}\n"
            )

            file.write(
                f"Result: {item['value']}\n"
            )

            file.write(
                f"Recommendation: {item['solution']}\n"
            )

            file.write("-" * 50 + "\n")

    messagebox.showinfo(
        "Report Saved",
        "Your computer's medical report is ready! 😂"
    )

# ==========================================
# MAIN APPLICATION
# ==========================================

root = tk.Tk()

root.title(
    "TechCare AI - Computer Hospital"
)

root.geometry("1100x760")
root.minsize(850, 650)

root.configure(bg=BG)

# HEADER

header = tk.Frame(
    root,
    bg=BG
)

header.pack(
    fill="x",
    padx=20,
    pady=(12, 2)
)

tk.Label(
    header,
    text="🏥 TECHCARE AI",
    font=("Arial", 25, "bold"),
    bg=BG,
    fg=CYAN
).pack(anchor="w")

tk.Label(
    header,
    text="THE COMPUTER HOSPITAL | WE FIX YOUR DIGITAL MOOD 😂",
    font=("Arial", 9, "bold"),
    bg=BG,
    fg=MUTED
).pack(anchor="w")

# STATUS

status_label = tk.Label(
    root,
    text="YOUR COMPUTER IS WAITING FOR A CHECKUP",
    font=("Arial", 12, "bold"),
    bg=BG,
    fg=GREEN
)

status_label.pack(pady=5)

# FUNNY MESSAGE

joke_label = tk.Label(
    root,
    text="Welcome! Is your computer feeling okay today? 🤔",
    font=("Arial", 10, "italic"),
    bg=BG,
    fg=YELLOW
)

joke_label.pack(pady=3)



def create_brain_lab(parent):

    lab = tk.Frame(parent, bg=BG)
    lab.pack(fill="x", padx=20, pady=4)

    canvas = tk.Canvas(
        lab,
        height=105,
        bg="#111a2e",
        highlightthickness=1,
        highlightbackground="#344563"
    )

    canvas.pack(fill="x")

    # BRAIN

    canvas.create_oval(
        25, 15, 105, 85,
        fill="#b58cff",
        outline="#e0caff",
        width=3
    )

    # Brain folds

    canvas.create_arc(
        35, 22, 72, 65,
        start=30, extent=260,
        outline="#7549b9",
        width=3,
        style="arc"
    )

    canvas.create_arc(
        57, 20, 96, 65,
        start=80, extent=250,
        outline="#7549b9",
        width=3,
        style="arc"
    )

    # Funny eyes

    canvas.create_oval(
        45, 43, 55, 54,
        fill="white",
        outline=""
    )

    canvas.create_oval(
        72, 43, 82, 54,
        fill="white",
        outline=""
    )

    canvas.create_oval(
        49, 46, 54, 52,
        fill="#111a2e",
        outline=""
    )

    canvas.create_oval(
        76, 46, 81, 52,
        fill="#111a2e",
        outline=""
    )

    # Smile

    canvas.create_arc(
        51, 51, 77, 72,
        start=200,
        extent=140,
        style="arc",
        outline="#42216e",
        width=2
    )

    canvas.create_text(
        65, 96,
        text="PATIENT BRAIN",
        fill="#b58cff",
        font=("Arial", 8, "bold")
    )

    # MRI SCANNER

    canvas.create_oval(
        145, 13, 225, 88,
        outline="#38e8ff",
        width=8
    )

    canvas.create_oval(
        162, 29, 208, 73,
        outline="#7194b9",
        width=2
    )

    canvas.create_rectangle(
        130, 76, 240, 86,
        fill="#344563",
        outline=""
    )

    canvas.create_text(
        185, 96,
        text="MRI SCANNER",
        fill="#38e8ff",
        font=("Arial", 8, "bold")
    )

    # EEG MONITOR

    canvas.create_rectangle(
        270, 17, 380, 77,
        fill="#202d49",
        outline="#43e99b",
        width=2
    )

    canvas.create_line(
        280, 48,
        295, 48,
        305, 30,
        315, 65,
        328, 39,
        340, 48,
        350, 48,
        360, 34,
        370, 48,
        fill="#43e99b",
        width=2,
        smooth=True
    )

    canvas.create_text(
        325, 96,
        text="EEG MONITOR",
        fill="#43e99b",
        font=("Arial", 8, "bold")
    )

    # FUNNY INJECTION

    canvas.create_line(
        420, 30,
        470, 70,
        fill="#ffd166",
        width=13
    )

    canvas.create_line(
        420, 30,
        470, 70,
        fill="#ff5577",
        width=6
    )

    # Syringe needle

    canvas.create_line(
        470, 70,
        486, 85,
        fill="#dce8ff",
        width=2
    )

    # Syringe plunger

    canvas.create_line(
        410, 22,
        425, 37,
        fill="#38e8ff",
        width=5
    )

    # Syringe marks

    for i in range(4):
        canvas.create_line(
            435 + i * 9,
            39 + i * 7,
            441 + i * 9,
            34 + i * 7,
            fill="white",
            width=1
        )

    canvas.create_text(
        450, 96,
        text="RAM VACCINE 💉",
        fill="#ffd166",
        font=("Arial", 8, "bold")
    )

    # Funny laboratory message

    canvas.create_text(
        555, 48,
        text="DR. TECHCARE SAYS:\n"
             "NO BUGS ALLOWED! 😂",
        fill="#38e8ff",
        font=("Arial", 10, "bold"),
        justify="center"
    )

    return lab
create_brain_lab(root)
# BUTTONS - ALWAYS NEAR TOP

button_frame = tk.Frame(
    root,
    bg=BG
)

button_frame.pack(pady=8)

scan_button = tk.Button(
    button_frame,
    text="🩺 RUN FULL CHECKUP",
    command=run_diagnosis,
    bg=CYAN,
    fg=BG,
    activebackground=WHITE,
    font=("Arial", 10, "bold"),
    padx=20,
    pady=10,
    relief="flat",
    cursor="hand2"
)

scan_button.pack(
    side="left",
    padx=8
)

export_button = tk.Button(
    button_frame,
    text="📄 EXPORT HEALTH REPORT",
    command=export_report,
    bg=GREEN,
    fg=BG,
    activebackground=WHITE,
    font=("Arial", 10, "bold"),
    padx=20,
    pady=10,
    relief="flat",
    cursor="hand2"
)

export_button.pack(
    side="left",
    padx=8
)

# METRIC CARDS

metric_frame = tk.Frame(
    root,
    bg=BG
)

metric_frame.pack(
    fill="x",
    padx=20,
    pady=5
)

cpu_card = tk.Frame(
    metric_frame,
    bg=CARD,
    padx=10,
    pady=8
)

cpu_card.pack(
    side="left",
    fill="both",
    expand=True,
    padx=5
)

tk.Label(
    cpu_card,
    text="🧠 CPU PULSE",
    font=("Arial", 10, "bold"),
    bg=CARD,
    fg=MUTED
).pack()

cpu_value = tk.Label(
    cpu_card,
    text="0%",
    font=("Arial", 24, "bold"),
    bg=CARD,
    fg=CYAN
)

cpu_value.pack(pady=3)

ram_card = tk.Frame(
    metric_frame,
    bg=CARD,
    padx=10,
    pady=8
)

ram_card.pack(
    side="left",
    fill="both",
    expand=True,
    padx=5
)

tk.Label(
    ram_card,
    text="💊 RAM VITALS",
    font=("Arial", 10, "bold"),
    bg=CARD,
    fg=MUTED
).pack()

ram_value = tk.Label(
    ram_card,
    text="0%",
    font=("Arial", 24, "bold"),
    bg=CARD,
    fg=PURPLE
)

ram_value.pack(pady=3)

# GRAPHS

graph_frame = tk.Frame(
    root,
    bg=BG
)

graph_frame.pack(
    fill="x",
    padx=20,
    pady=5
)

cpu_canvas = tk.Canvas(
    graph_frame,
    height=140,
    bg=PANEL,
    highlightthickness=0
)

cpu_canvas.pack(
    side="left",
    fill="both",
    expand=True,
    padx=5
)

ram_canvas = tk.Canvas(
    graph_frame,
    height=140,
    bg=PANEL,
    highlightthickness=0
)

ram_canvas.pack(
    side="left",
    fill="both",
    expand=True,
    padx=5
)

# DIAGNOSTIC TABLE

dashboard = tk.Frame(
    root,
    bg=PANEL,
    padx=12,
    pady=8
)

dashboard.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=5
)

tk.Label(
    dashboard,
    text="🔬 PATIENT DIAGNOSTIC RESULTS",
    font=("Arial", 11, "bold"),
    bg=PANEL,
    fg=CYAN
).pack(anchor="w", pady=5)

columns = (
    "Component",
    "Result",
    "Status"
)

tree = ttk.Treeview(
    dashboard,
    columns=columns,
    show="headings",
    height=5
)

tree.heading(
    "Component",
    text="SYSTEM COMPONENT"
)

tree.heading(
    "Result",
    text="DIAGNOSTIC RESULT"
)

tree.heading(
    "Status",
    text="DOCTOR'S VERDICT"
)

tree.column(
    "Component",
    width=220
)

tree.column(
    "Result",
    width=250
)

tree.column(
    "Status",
    width=160
)

style = ttk.Style()

style.theme_use("clam")

style.configure(
    "Treeview",
    background=CARD,
    foreground=WHITE,
    fieldbackground=CARD,
    rowheight=25,
    font=("Arial", 9)
)

style.configure(
    "Treeview.Heading",
    background="#344563",
    foreground=WHITE,
    font=("Arial", 9, "bold")
)

tree.pack(
    fill="x",
    pady=5
)

# PROBLEM COUNTER

problem_label = tk.Label(
    dashboard,
    text="Problems found: 0",
    bg=PANEL,
    fg=YELLOW,
    font=("Arial", 10, "bold")
)

problem_label.pack(
    anchor="w",
    pady=4
)

# RECOMMENDATIONS

tk.Label(
    dashboard,
    text="💡 DOCTOR'S PRESCRIPTION",
    font=("Arial", 10, "bold"),
    bg=PANEL,
    fg=PURPLE
).pack(anchor="w", pady=4)

result_text = tk.Text(
    dashboard,
    height=5,
    bg=BG,
    fg=WHITE,
    insertbackground=WHITE,
    font=("Consolas", 9),
    wrap="word",
    relief="flat"
)

result_text.pack(
    fill="both",
    expand=True,
    pady=4
)

result_text.insert(
    "1.0",
    "No checkup performed yet.\n"
    "Click RUN FULL CHECKUP to examine your computer!"
)

result_text.config(state="disabled")

# FOOTER

tk.Label(
    root,
    text="TECHCARE AI | COMPUTER HOSPITAL | MADE WITH PYTHON ❤️",
    font=("Arial", 8),
    bg=BG,
    fg=MUTED
).pack(pady=5)

# CLOSE APPLICATION

def close_application():

    global monitoring

    monitoring = False
    root.destroy()

root.protocol(
    "WM_DELETE_WINDOW",
    close_application
)

# START

psutil.cpu_percent(interval=None)

root.after(500, update_monitor)
root.after(3000, change_joke)

root.mainloop()