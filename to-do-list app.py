import json
import csv
import tkinter as tk
from tkinter import messagebox, simpledialog
from datetime import datetime, timedelta

TASKS_FILE = "tasks.json"
CSV_FILE = "tasks.csv"

# --- Data Handling ---
def load_tasks():
    try:
        with open(TASKS_FILE, "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_tasks(tasks):
    with open(TASKS_FILE, "w") as f:
        json.dump(tasks, f)

def export_to_csv():
    with open(CSV_FILE, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Title", "Due Date", "Priority", "Status", "Recurring"])
        for task in tasks:
            status = "Done" if task["done"] else "Pending"
            writer.writerow([task["title"], task["due_date"], task["priority"], status, task.get("recurring", "None")])
    messagebox.showinfo("Export", f"Tasks exported to {CSV_FILE}")

tasks = load_tasks()

# --- Core Functions ---
def add_task():
    title = simpledialog.askstring("Add Task", "Enter task title:")
    if not title:
        return
    due_date = simpledialog.askstring("Add Task", "Enter due date (YYYY-MM-DD):")
    priority = simpledialog.askstring("Add Task", "Enter priority (High/Medium/Low):")
    recurring = simpledialog.askstring("Add Task", "Recurring? (daily/weekly/monthly/none):")
    tasks.append({"title": title, "due_date": due_date, "priority": priority, "done": False, "recurring": recurring})
    save_tasks(tasks)
    refresh_list()

def remove_task():
    try:
        index = task_listbox.curselection()[0]
        tasks.pop(index)
        save_tasks(tasks)
        refresh_list()
    except IndexError:
        messagebox.showwarning("Warning", "Select a task to remove.")

def mark_done():
    try:
        index = task_listbox.curselection()[0]
        task = tasks[index]
        task["done"] = True

        # Handle recurring tasks
        if task.get("recurring") and task["recurring"].lower() != "none":
            try:
                due = datetime.strptime(task["due_date"], "%Y-%m-%d")
                if task["recurring"].lower() == "daily":
                    new_due = due + timedelta(days=1)
                elif task["recurring"].lower() == "weekly":
                    new_due = due + timedelta(weeks=1)
                elif task["recurring"].lower() == "monthly":
                    new_due = due + timedelta(days=30)  # simple monthly approximation
                else:
                    new_due = None

                if new_due:
                    tasks.append({
                        "title": task["title"],
                        "due_date": new_due.strftime("%Y-%m-%d"),
                        "priority": task["priority"],
                        "done": False,
                        "recurring": task["recurring"]
                    })
            except ValueError:
                pass

        save_tasks(tasks)
        refresh_list()
    except IndexError:
        messagebox.showwarning("Warning", "Select a task to mark as done.")

def search_task():
    query = simpledialog.askstring("Search Task", "Enter keyword:")
    if not query:
        return
    results = [t for t in tasks if query.lower() in t["title"].lower()]
    if results:
        result_text = "\n".join([f"{t['title']} | Due: {t['due_date']} | Priority: {t['priority']} | {'✓' if t['done'] else '✗'} | Recurring: {t.get('recurring','None')}" for t in results])
        messagebox.showinfo("Search Results", result_text)
    else:
        messagebox.showinfo("Search Results", "No matching tasks found.")

# --- Sorting Functions ---
def sort_by_due_date():
    try:
        tasks.sort(key=lambda t: datetime.strptime(t["due_date"], "%Y-%m-%d") if t["due_date"] else datetime.max)
        refresh_list()
    except ValueError:
        messagebox.showwarning("Warning", "Some tasks have invalid dates.")

def sort_by_priority():
    priority_order = {"high": 1, "medium": 2, "low": 3}
    tasks.sort(key=lambda t: priority_order.get(t["priority"].lower(), 4))
    refresh_list()

# --- Dashboard Summary ---
def update_summary():
    total = len(tasks)
    completed = sum(1 for t in tasks if t["done"])
    overdue = 0
    for t in tasks:
        try:
            if t["due_date"]:
                due = datetime.strptime(t["due_date"], "%Y-%m-%d")
                if due < datetime.now() and not t["done"]:
                    overdue += 1
        except ValueError:
            pass
    summary_label.config(text=f"Total: {total} | Completed: {completed} | Overdue: {overdue}")

# --- Notifications ---
def check_due_today():
    today = datetime.now().date()
    due_today = [t for t in tasks if t["due_date"] and not t["done"]]
    due_today = [t for t in due_today if datetime.strptime(t["due_date"], "%Y-%m-%d").date() == today]
    if due_today:
        msg = "\n".join([f"{t['title']} | Priority: {t['priority']} | Recurring: {t.get('recurring','None')}" for t in due_today])
        messagebox.showinfo("Reminder", f"Tasks due today:\n{msg}")

# --- UI Refresh ---
def refresh_list():
    task_listbox.delete(0, tk.END)
    for task in tasks:
        status = "✓" if task["done"] else "✗"
        display_text = f"{task['title']} | Due: {task['due_date']} | Priority: {task['priority']} | {status} | Recurring: {task.get('recurring','None')}"
        
        # Color coding based on priority
        if task["priority"].lower() == "high":
            color = "red"
        elif task["priority"].lower() == "medium":
            color = "orange"
        else:
            color = "green"
        
        # Overdue check
        try:
            if task["due_date"]:
                due = datetime.strptime(task["due_date"], "%Y-%m-%d")
                if due < datetime.now() and not task["done"]:
                    color = "purple"  # overdue tasks
        except ValueError:
            pass
        
        task_listbox.insert(tk.END, display_text)
        task_listbox.itemconfig(tk.END, fg=color)
    
    update_summary()

# --- GUI Setup ---
root = tk.Tk()
root.title("To-Do List App")

# Dashboard summary
summary_label = tk.Label(root, text="", font=("Arial", 12, "bold"))
summary_label.pack(pady=5)

frame = tk.Frame(root)
frame.pack(pady=10)

task_listbox = tk.Listbox(frame, width=80, height=15)
task_listbox.pack(side=tk.LEFT)

scrollbar = tk.Scrollbar(frame)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

task_listbox.config(yscrollcommand=scrollbar.set)
scrollbar.config(command=task_listbox.yview)

# Buttons
btn_frame = tk.Frame(root)
btn_frame.pack(pady=10)

tk.Button(btn_frame, text="Add Task", command=add_task).grid(row=0, column=0, padx=5)
tk.Button(btn_frame, text="Remove Task", command=remove_task).grid(row=0, column=1, padx=5)
tk.Button(btn_frame, text="Mark Done", command=mark_done).grid(row=0, column=2, padx=5)
tk.Button(btn_frame, text="Search Task", command=search_task).grid(row=0, column=3, padx=5)
tk.Button(btn_frame, text="Export to CSV", command=export_to_csv).grid(row=0, column=4, padx=5)
tk.Button(btn_frame, text="Sort by Due Date", command=sort_by_due_date).grid(row=1, column=0, padx=5, pady=5)
tk.Button(btn_frame, text="Sort by Priority", command=sort_by_priority).grid(row=1, column=1, padx=5, pady=5)

refresh_list()
check_due_today()  # show reminders at startup

root.mainloop()