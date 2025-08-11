import tkinter as tk
from tkinter import messagebox
import pyautogui
import schedule
import threading
import time
import logging

# ====== GHI LOG ======
logging.basicConfig(filename='auto_click_log.txt', level=logging.INFO, format='%(asctime)s - %(message)s')

def log_message(msg):
    log_box.insert(tk.END, msg + "\n")
    log_box.see(tk.END)
    logging.info(msg)

# ====== TỌA ĐỘ CÁC NÚT ======
buttons = {
    "task1_start": (168,161), "task1_stop": (315,161),
    "task2_start": (685,163), "task2_stop": (814,158),
    "task3_start": (186,341), "task3_stop": (301,340),
    "task4_start": (688,346), "task4_stop": (828,346),
    "task5_start": (173,531), "task5_stop": (173,531),
    "task6_start": (685,531), "task6_stop": (830,531),
}

# ====== CLICK ======
def click_at(name):
    try:
        x, y = buttons[name]
        pyautogui.click(x, y)
        log_message(f"✅ Click {name} tại ({x}, {y})")
    except Exception as e:
        log_message(f"❌ Lỗi khi click {name}: {e}")

# ====== START / STOP TẤT CẢ ======
def run_all(action):
    log_message(f"🔁 Chạy {action.upper()} tất cả")
    for i in range(1, 7):
        click_at(f"task{i}_{action}")

# ====== HẸN GIỜ TỪNG TASK ======
def set_task_schedule(task_num, start_time, stop_time):
    try:
        schedule.clear(f"task{task_num}")
        schedule.every().day.at(start_time).do(lambda t=task_num: click_at(f"task{t}_start")).tag(f"task{task_num}")
        schedule.every().day.at(stop_time).do(lambda t=task_num: click_at(f"task{t}_stop")).tag(f"task{task_num}")
        log_message(f"📅 Đã đặt lịch cho Task {task_num} — Start: {start_time}, Stop: {stop_time}")
    except Exception as e:
        messagebox.showerror("Lỗi", f"Task {task_num}: thời gian không hợp lệ ({e})")

# ====== VÒNG LẶP LỊCH ======
def schedule_loop():
    while True:
        schedule.run_pending()
        time.sleep(1)

# ====== GIAO DIỆN CHÍNH ======
root = tk.Tk()
root.title("Auto Click App 27 Inch")
root.geometry("900x700")

task_entries = {}

# ====== TẠO NHÓM TASK THEO DÒNG ======
def create_task_row(root, task_ids):
    row = tk.Frame(root)
    row.pack(pady=10)

    for i in task_ids:
        task_frame = tk.LabelFrame(row, text=f"Task {i}", padx=10, pady=5)
        task_frame.pack(side=tk.LEFT, padx=15)

        tk.Button(task_frame, text="Start", width=10, command=lambda i=i: click_at(f"task{i}_start")).grid(row=0, column=0, padx=5, pady=2)
        tk.Button(task_frame, text="Stop", width=10, command=lambda i=i: click_at(f"task{i}_stop")).grid(row=0, column=1, padx=5, pady=2)

        tk.Label(task_frame, text="Start Time:").grid(row=1, column=0, sticky="e", padx=2)
        start_entry = tk.Entry(task_frame, width=8)
        start_entry.insert(0, "06:00")
        start_entry.grid(row=1, column=1, padx=2)

        tk.Label(task_frame, text="Stop Time:").grid(row=2, column=0, sticky="e", padx=2)
        stop_entry = tk.Entry(task_frame, width=8)
        stop_entry.insert(0, "10:00")
        stop_entry.grid(row=2, column=1, padx=2)

        tk.Button(task_frame, text="Lưu lịch", width=20,
                  command=lambda i=i, se=start_entry, ste=stop_entry: set_task_schedule(i, se.get(), ste.get())
        ).grid(row=3, column=0, columnspan=2, pady=5)

        task_entries[i] = (start_entry, stop_entry)

# ====== GỘP TASK THEO DÒNG ======
create_task_row(root, [1, 2])
create_task_row(root, [3, 4])
create_task_row(root, [5, 6])

# ====== NÚT CHUNG ======
control_frame = tk.Frame(root)
control_frame.pack(pady=10)

tk.Button(control_frame, text="▶ Start All", width=20, command=lambda: run_all("start")).pack(side=tk.LEFT, padx=10)
tk.Button(control_frame, text="⏹ Stop All", width=20, command=lambda: run_all("stop")).pack(side=tk.LEFT, padx=10)

# ====== KHUNG LOG ======
log_box = tk.Text(root, height=15, width=100)
log_box.pack(pady=15)

log_message("🟢 Ứng dụng đã khởi động...")

# ====== CHẠY LỊCH TRONG LUỒNG PHỤ ======
threading.Thread(target=schedule_loop, daemon=True).start()

root.mainloop()
