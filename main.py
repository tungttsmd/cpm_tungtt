import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import time
import win32gui
import win32con
from app.LogService import LogService
from app.ConfigService import ConfigService
from app.TableService import TableService
from app.ProjectService import ProjectService
from app.LayoutService import LayoutService

# GLOBAL
TABLE_REFRESH_INTERVAL = 2000  # 2 giây (ms)
_drag_item = None
_last_status_cache = {}
process_registry = {}
APP_CONFIG_FILE = "app_config.json"

DEFAULT_ARRANGE = {
    "max_columns": 3,
    "max_rows": 2,
    "screen_percent": 80,
    "margin_percent": 5,
    "min_width": 400,
    "min_height": 300,
    "max_width": 1200,
    "max_height": 800,
    "h_align": "center",
    "v_align": "middle",
}
DEFAULT_PROJECTS_FILE = "projects.list.json"

DEFAULT_PROJECTS_DATA = {
    "meta": {
        "version": "1.0",
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S")
    },
    "projects": {
        "example_echo": {
            "name": "example_echo",
            "path": "C:/",
            "command": "echo Hello TPNet && pause"
        },
        "example_ping": {
            "name": "example_ping",
            "path": "C:/Windows/System32",
            "command": "ping 8.8.8.8 -t"
        }
    }
}


app_config = ConfigService.load_app_config(APP_CONFIG_FILE, DEFAULT_PROJECTS_FILE, DEFAULT_ARRANGE)
PROJECTS_FILE = app_config.get("projects_file", DEFAULT_PROJECTS_FILE)

# LOAD / SAVE PROJECTS (DICT)

projects = ProjectService.load(PROJECTS_FILE, DEFAULT_PROJECTS_DATA)
# CORE PROCESS

# WINDOW LAYOUT
# GUI ACTIONS


def on_start(process_registry):
    item = table.focus()
    if not item:
        return

    status = ProjectService.get_status(item, process_registry)
    if status in ("RUNNING", "STARTING"):
        messagebox.showinfo("Info", f"'{item}' is already {status}")
        return

    ProjectService.start_project(projects[item], process_registry)

def on_stop(process_registry):
    item = table.focus()
    if not item:
        return

    status = ProjectService.get_status(item, process_registry)
    if status not in ("RUNNING", "STARTING"):
        messagebox.showinfo("Info", f"'{item}' is not running")
        return

    ProjectService.stop_project(projects[item], process_registry)

def on_button_press(event):
    global _drag_item

    region = table.identify_region(event.x, event.y)
    if region != "cell":
        return

    _drag_item = table.identify_row(event.y)
    

def on_mouse_move(event):
    global _drag_item
    if not _drag_item:
        return

    # Chuyển tọa độ screen → widget
    y = event.y_root - table.winfo_rooty()
    target = table.identify_row(y)

    if not target or target == _drag_item:
        return

    src_index = table.index(_drag_item)
    dst_index = table.index(target)

    if src_index != dst_index:
        table.move(_drag_item, "", dst_index)

def on_table_click(event, table_service):
    region = table.identify_region(event.x, event.y)
    if region != "cell":
        return

    column = table.identify_column(event.x)
    row = table.identify_row(event.y)

    if not row or column != "#1":  # cột checkbox
        return

    p = projects.get(row)
    if not p:
        return

    p["_checked"] = not p.get("_checked", False)
    table_service.refresh_table()

def toggle_all(table_service):
    all_checked = all(p.get("_checked") for p in projects.values())
    for p in projects.values():
        p["_checked"] = not all_checked
    table_service.refresh_table()

def on_table_mouse_down(event, table_service):
    region = table.identify_region(event.x, event.y)
    row = table.identify_row(event.y)
    col = table.identify_column(event.x)

    if region == "cell" and col == "#1" and row:
        p = projects.get(row)
        if p:
            p["_checked"] = not p.get("_checked", False)
            table_service.refresh_table()
        return

def on_button_release(event):
    global _drag_item
    if _drag_item:
        sync_projects_from_table()
    _drag_item = None
    
def sync_projects_from_table():
    global projects
    new_projects = {}

    for iid in table.get_children():
        new_projects[iid] = projects[iid]

    projects = new_projects
    ProjectService.save_projects(projects)
    
def browse_dir():
    folder = filedialog.askdirectory()
    if folder:
        svc_path.set(folder)

root = tk.Tk()
root.title("cpm tungtt - Command Projects Manager by Tungtt")
root.geometry("900x600")




# Create main window with notebook
notebook = ttk.Notebook(root)
notebook.pack(fill=tk.BOTH, expand=True)

# Services tab
tab_projects = ttk.Frame(notebook)
notebook.add(tab_projects, text='Projects')
tab_projects_manage = ttk.Frame(notebook)
notebook.add(tab_projects_manage, text="Project Manage ")


# Configure tab to expand
tab_projects.grid_rowconfigure(1, weight=1)
tab_projects.grid_columnconfigure(0, weight=1)
tab_projects_manage.grid_rowconfigure(1, weight=1)
tab_projects_manage.grid_columnconfigure(0, weight=1)

# Create frame for table and scrollbar
form = ttk.LabelFrame(tab_projects, text="Control", padding=10)
table_frame = ttk.Frame(tab_projects)
table_frame.grid(row=1, column=0, sticky='nsew', padx=10, pady=(0, 10))
table_frame.grid_rowconfigure(0, weight=1)
table_frame.grid_columnconfigure(0, weight=1)

# Create vertical scrollbar
v_scrollbar = ttk.Scrollbar(table_frame)
v_scrollbar.grid(row=0, column=1, sticky='ns')

# Create the table with improved column sizing
table = ttk.Treeview(
    table_frame,
    columns=('check', 'name', 'path', 'command', 'status'),
    show='headings',
    yscrollcommand=v_scrollbar.set
)

# tab manage
form = ttk.LabelFrame(tab_projects_manage, text="Service Editor", padding=10)
form.grid(row=0, column=0, sticky="ew", padx=10, pady=10)

svc_name = tk.StringVar()
svc_path = tk.StringVar()
svc_cmd = tk.StringVar()

ttk.Label(form, text="Service Name").grid(row=0, column=0, sticky="w", pady=5)
ttk.Entry(form, textvariable=svc_name).grid(row=0, column=1, sticky="ew")

ttk.Label(form, text="Working Directory").grid(row=1, column=0, sticky="w", pady=5)
ttk.Entry(form, textvariable=svc_path).grid(row=1, column=1, sticky="ew")

ttk.Button(form, text="📂", command=browse_dir).grid(row=1, column=2, padx=5)

ttk.Label(form, text="Command").grid(row=2, column=0, sticky="w", pady=5)
ttk.Entry(form, textvariable=svc_cmd).grid(row=2, column=1, sticky="ew")

form.columnconfigure(1, weight=1)
editor_table = ttk.Treeview(
    tab_projects_manage,
    columns=("name", "path", "command"),
    show="headings"
)
editor_table.grid(row=1, column=0, sticky="nsew", padx=10)

editor_table.heading("name", text="Name")
editor_table.heading("path", text="Path")
editor_table.heading("command", text="Command")

table_service = TableService(root, table, editor_table, projects, TABLE_REFRESH_INTERVAL, process_registry)
table_service.refresh_table()
table_service.refresh_loop()
table.grid(row=0, column=0, sticky='nsew')

table.bind("<Button-1>", on_table_click)
table.bind("<ButtonPress-1>", 
    lambda e: on_table_mouse_down(e, table_service)
)
table.bind("<B1-Motion>", on_mouse_move)
table.bind("<ButtonRelease-1>", on_button_release)
notebook.bind("<<NotebookTabChanged>>", table_service.on_tab_changed)

# Configure the scrollbar
v_scrollbar.config(command=table.yview)

# Configure columns
table.heading('check', text='✔')
table.heading('name', text='Name', anchor='w')
table.heading('path', text='Path', anchor='w')
table.heading('command', text='Command', anchor='w')
table.heading('status', text='Status', anchor='center')

# Set column widths and behavior
table.column('check', width=40, minwidth=40, stretch=tk.NO, anchor='center')
table.column('name', width=150, minwidth=100, stretch=tk.YES, anchor='w')
table.column('path', width=250, minwidth=150, stretch=tk.YES, anchor='w')
table.column('command', width=300, minwidth=200, stretch=tk.YES, anchor='w')
table.column('status', width=80, minwidth=60, stretch=tk.NO, anchor='center')





        
def on_select_editor(event):
    item = editor_table.focus()
    if not item:
        return
    p = projects[item]
    svc_name.set(p["name"])
    svc_path.set(p["path"])
    svc_cmd.set(p["command"])

editor_table.bind("<<TreeviewSelect>>", on_select_editor)
table_service.refresh_editor_table()
actions = ttk.Frame(tab_projects_manage)
actions.grid(row=2, column=0, pady=10)

def add_or_update():
    name = svc_name.get().strip()
    if not name:
        messagebox.showwarning("Missing", "Service name required")
        return

    projects[name] = {
        "name": name,
        "path": svc_path.get().strip(),
        "command": svc_cmd.get().strip()
    }
    table_service.refresh_editor_table()

def delete_service():
    item = editor_table.focus()
    if not item:
        return
    if messagebox.askyesno("Confirm", f"Delete {item}?"):
        projects.pop(item, None)
        table_service.refresh_editor_table()

def save_all(projects, PROJECTS_FILE, table_service):
    ProjectService.save(PROJECTS_FILE, projects)
    table_service.refresh_table()
    messagebox.showinfo("Saved", "Projects saved successfully")
ttk.Button(
    actions,
    text="➕ Add / Update",
    command=lambda:add_or_update()
).pack(side="left", padx=5)
ttk.Button(
    actions,
    text="🗑 Delete",
    command=lambda:delete_service()
).pack(side="left", padx=5)
ttk.Button(
    actions,
    text="💾 Save All",
    command=lambda:save_all(projects, PROJECTS_FILE, table_service)
).pack(side="right", padx=5)

def on_resize(event):
    total_width = table.winfo_width()

    check_width = 40
    status_width = 80
    available_width = total_width - check_width - status_width - 20

    name_width = max(120, int(available_width * 0.25))
    path_width = max(200, int(available_width * 0.35))
    command_width = max(250, available_width - name_width - path_width)

    table.column('check', width=check_width)
    table.column('name', width=name_width)
    table.column('path', width=path_width)
    table.column('command', width=command_width)
    table.column('status', width=status_width)

table.bind('<Configure>', on_resize)

# Button frame at the bottom
btn = ttk.Frame(tab_projects)
btn.grid(row=0, column=0, sticky='ew', padx=10, pady=5)
btn.grid_columnconfigure(1, weight=1)  # Spacer
layout_service = LayoutService(tk, ttk, process_registry, root, app_config, APP_CONFIG_FILE)

tk.Button(btn, text="☑ Select All", command=toggle_all).pack(side=tk.LEFT, padx=4)

tk.Button(
    btn,
    text="▶ Start",
    command=lambda: on_start(process_registry)
).pack(side=tk.LEFT, padx=4)
tk.Button(
    btn, 
    text="■ Stop", 
    command=lambda: on_stop(process_registry)
).pack(side=tk.LEFT, padx=4)
tk.Button(
    btn, 
    text="▶ Run Selected", 
    command=lambda: ProjectService.run_selected(projects, process_registry)
).pack(side=tk.LEFT, padx=4)
tk.Button(
    btn, 
    text="■ Stop Selected", 
    command=lambda: ProjectService.stop_selected(projects, process_registry)
).pack(side=tk.LEFT, padx=4)
tk.Button(
    btn, 
    text="▶▶ Run ALL", 
    command=lambda: ProjectService.start_all(root, projects, process_registry, layout_service)
).pack(side=tk.LEFT, padx=4)
tk.Button(
    btn, 
    text="⛔ Stop ALL", 
    command=lambda: ProjectService.stop_all(process_registry)
).pack(side=tk.LEFT, padx=4)
tk.Button(
    btn, 
    text="🧩 Arrange", 
    command=layout_service.arrange_cmd_windows
).pack(side=tk.LEFT, padx=4)
tk.Button(
    btn, 
    text="🔄 Refresh", 
    command=table_service.refresh_table
).pack(side=tk.LEFT, padx=4)
tk.Button(
    btn, 
    text="⚙️ Settings", 
    command=layout_service.show_arrange_settings
).pack(side=tk.LEFT, padx=4)

# Remove settings tab - functionality moved to settings button

root.mainloop()
