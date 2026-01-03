import os
from tkinter import messagebox
import win32gui
import win32con
from app.LogService import LogService
from app.ConfigService import ConfigService
from app.ProjectService import ProjectService

class LayoutService:
    def __init__(self, tk, ttk, process_registry, root, app_config, APP_CONFIG_FILE):
        self.tk = tk
        self.ttk = ttk
        self.process_registry = process_registry
        self.root = root
        self.app_config = app_config
        self.APP_CONFIG_FILE = APP_CONFIG_FILE
        
    
    
    def show_arrange_settings(self):
        settings_window = self.tk.Toplevel(self.root)
        settings_window.title("Application Settings")
        settings_window.geometry("500x600")
        
        # Create notebook for tabs
        notebook = self.ttk.Notebook(settings_window)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # ===== Window Arrangement Tab =====
        arrange_frame = self.ttk.Frame(notebook, padding=10)
        notebook.add(arrange_frame, text="Window Arrangement")
        
        # Load current config
        config = self.app_config.get("arrange", {})
        
        # Variables
        max_cols = self.tk.IntVar(value=config.get("max_columns", 3))
        max_rows = self.tk.IntVar(value=config.get("max_rows", 2))
        screen_percent = self.tk.IntVar(value=config.get("screen_percent", 80))
        margin_percent = self.tk.IntVar(value=config.get("margin_percent", 5))
        min_width = self.tk.IntVar(value=config.get("min_width", 400))
        min_height = self.tk.IntVar(value=config.get("min_height", 300))
        max_width = self.tk.IntVar(value=config.get("max_width", 1200))
        max_height = self.tk.IntVar(value=config.get("max_height", 800))
        
        # Position alignment variables
        h_align = self.tk.StringVar(value=config.get("h_align", "center"))  # left, center, right
        v_align = self.tk.StringVar(value=config.get("v_align", "middle"))  # top, middle, bottom
        
        # Layout for Window Arrangement
        self.ttk.Label(arrange_frame, text="Window Grid Layout", font=('Arial', 12, 'bold')).pack(pady=(0, 10))
        
        # Grid settings frame
        grid_frame = self.ttk.LabelFrame(arrange_frame, text="Grid Settings", padding=10)
        grid_frame.pack(fill='x', pady=5)
        
        # Max Columns
        self.ttk.Label(grid_frame, text="Max Columns:").grid(row=0, column=0, sticky='w', padx=5, pady=2)
        self.ttk.Spinbox(grid_frame, from_=1, to=10, textvariable=max_cols, width=5).grid(row=0, column=1, sticky='w', padx=5, pady=2)
        
        # Max Rows
        self.ttk.Label(grid_frame, text="Max Rows:").grid(row=1, column=0, sticky='w', padx=5, pady=2)
        self.ttk.Spinbox(grid_frame, from_=1, to=10, textvariable=max_rows, width=5).grid(row=1, column=1, sticky='w', padx=5, pady=2)
        
        # Screen Percentage
        self.ttk.Label(grid_frame, text="Screen Usage (%):").grid(row=2, column=0, sticky='w', padx=5, pady=2)
        self.ttk.Scale(grid_frame, from_=10, to=100, variable=screen_percent, orient=self.tk.HORIZONTAL, length=200).grid(row=2, column=1, columnspan=2, sticky='ew', padx=5, pady=2)
        self.ttk.Label(grid_frame, textvariable=screen_percent).grid(row=2, column=3, padx=5, pady=2)
        
        # Margin Percentage
        self.ttk.Label(grid_frame, text="Tab margin (%):").grid(row=3, column=0, sticky='w', padx=5, pady=2)
        self.ttk.Scale(grid_frame, from_=0, to=20, variable=margin_percent, orient=self.tk.HORIZONTAL, length=200).grid(row=3, column=1, columnspan=2, sticky='ew', padx=5, pady=2)
        self.ttk.Label(grid_frame, textvariable=margin_percent).grid(row=3, column=3, padx=5, pady=2)
        
        # Window Position Alignment
        pos_frame = self.ttk.LabelFrame(arrange_frame, text="Window Position Alignment", padding=10)
        pos_frame.pack(fill='x', pady=10)
        
        # Horizontal alignment
        self.ttk.Label(pos_frame, text="Horizontal:").grid(row=0, column=0, padx=5, pady=2, sticky='w')
        self.ttk.Radiobutton(pos_frame, text="Left", variable=h_align, value="left").grid(row=0, column=1, padx=5, pady=2)
        self.ttk.Radiobutton(pos_frame, text="Center", variable=h_align, value="center").grid(row=0, column=2, padx=5, pady=2)
        self.ttk.Radiobutton(pos_frame, text="Right", variable=h_align, value="right").grid(row=0, column=3, padx=5, pady=2)
        
        # Vertical alignment
        self.ttk.Label(pos_frame, text="Vertical:").grid(row=1, column=0, padx=5, pady=2, sticky='w')
        self.ttk.Radiobutton(pos_frame, text="Top", variable=v_align, value="top").grid(row=1, column=1, padx=5, pady=2)
        self.ttk.Radiobutton(pos_frame, text="Middle", variable=v_align, value="middle").grid(row=1, column=2, padx=5, pady=2)
        self.ttk.Radiobutton(pos_frame, text="Bottom", variable=v_align, value="bottom").grid(row=1, column=3, padx=5, pady=2)
        
        # Window Size Limits
        size_frame = self.ttk.LabelFrame(arrange_frame, text="CMD Window Size Limits", padding=10)
        size_frame.pack(fill='x', pady=10)
        
        # Min Width
        self.ttk.Label(size_frame, text="Min Width (px):").grid(row=0, column=0, sticky='w', padx=5, pady=2)
        self.ttk.Spinbox(size_frame, from_=200, to=2000, textvariable=min_width, width=8).grid(row=0, column=1, sticky='w', padx=5, pady=2)
        
        # Min Height
        self.ttk.Label(size_frame, text="Min Height (px):").grid(row=1, column=0, sticky='w', padx=5, pady=2)
        self.ttk.Spinbox(size_frame, from_=100, to=2000, textvariable=min_height, width=8).grid(row=1, column=1, sticky='w', padx=5, pady=2)
        
        # Max Width
        self.ttk.Label(size_frame, text="Max Width (px):").grid(row=2, column=0, sticky='w', padx=5, pady=2)
        self.ttk.Spinbox(size_frame, from_=400, to=4000, textvariable=max_width, width=8).grid(row=2, column=1, sticky='w', padx=5, pady=2)
        
        # Max Height
        self.ttk.Label(size_frame, text="Max Height (px):").grid(row=3, column=0, sticky='w', padx=5, pady=2)
        self.ttk.Spinbox(size_frame, from_=300, to=4000, textvariable=max_height, width=8).grid(row=3, column=1, sticky='w', padx=5, pady=2)
        
        # ===== Application Settings Tab =====
        app_frame = self.ttk.Frame(notebook, padding=10)
        notebook.add(app_frame, text="Application")
        
        # Projects File Path
        self.ttk.Label(app_frame, text="Projects File:", font=('Arial', 10, 'bold')).pack(anchor='w', pady=(5, 2))
        
        file_frame = self.ttk.Frame(app_frame)
        file_frame.pack(fill='x', pady=5)
        
        projects_file = self.tk.StringVar(value=self.app_config.get("projects_file", "projects.json"))
        self.ttk.Entry(file_frame, textvariable=projects_file, state='readonly').pack(side='left', fill='x', expand=True, padx=(0, 5))
        
        def browse_projects_file():
            filepath = filedialog.asksaveasfilename(
                defaultextension=".json",
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
                initialfile=os.path.basename(projects_file.get())
            )
            if filepath:
                projects_file.set(filepath)
        
        self.ttk.Button(file_frame, text="Browse...", command=browse_projects_file).pack(side='right')
        
        # Save button for the entire settings window
        def save_settings():
            # Save window arrangement settings with rounded percentages
            self.app_config["arrange"] = {
                "max_columns": max_cols.get(),
                "max_rows": max_rows.get(),
                "screen_percent": round(screen_percent.get()),
                "margin_percent": round(margin_percent.get()),
                "min_width": min_width.get(),
                "min_height": min_height.get(),
                "max_width": max_width.get(),
                "max_height": max_height.get(),
                "h_align": h_align.get(),
                "v_align": v_align.get()
            }
            
            # Save projects file path if changed
            if projects_file.get() != self.app_config.get("projects_file"):
                self.app_config["projects_file"] = projects_file.get()
                global PROJECTS_FILE
                PROJECTS_FILE = projects_file.get()
            
            ConfigService.save_app_config(self.app_config, messagebox, self.APP_CONFIG_FILE)
            
            settings_window.destroy()
            messagebox.showinfo("Success", "Settings saved!")
        
        # Add save button at the bottom
        btn_frame = self.ttk.Frame(settings_window)
        btn_frame.pack(fill='x', padx=10, pady=10)
        self.ttk.Button(btn_frame, text="Save All Settings", command=save_settings, style='Accent.TButton').pack(side='right')
        self.ttk.Button(btn_frame, text="Cancel", command=settings_window.destroy).pack(side='right', padx=5)
        
        # Configure grid weights
        for i in range(4):
            grid_frame.columnconfigure(i, weight=1)
            size_frame.columnconfigure(i, weight=1)

    def arrange_cmd_windows(self):
        hwnds = []
        
        # find window by pid
        for proc_info in self.process_registry.values():
            pid = proc_info.get("pid")
            if not pid:
                continue

            hwnd = ProjectService.find_window_by_pid(pid)
            if hwnd:
                hwnds.append(hwnd)

        if not hwnds:
            messagebox.showinfo("Info", "No CMD windows found to arrange")
            return

        # Get screen dimensions
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        
        # Get arrange settings with defaults and round percentages
        arrange_config = self.app_config.get("arrange", {})
        max_cols = min(arrange_config.get("max_columns", 3), len(hwnds))
        max_rows = arrange_config.get("max_rows", 2)
        screen_percent = round(max(10, min(100, arrange_config.get("screen_percent", 80)))) / 100.0
        margin_percent = round(max(0, min(20, arrange_config.get("margin_percent", 5)))) / 100.0
        
        # Get window size limits
        min_width = max(200, arrange_config.get("min_width", 400))
        min_height = max(100, arrange_config.get("min_height", 300))
        max_width = min(sw - 100, arrange_config.get("max_width", 1200))
        max_height = min(sh - 100, arrange_config.get("max_height", 800))
        
        # Calculate grid layout
        cols = min(max_cols, len(hwnds))
        rows = (len(hwnds) + cols - 1) // cols  # Calculate rows needed based on columns
        rows = min(rows, max_rows)  # But don't exceed max_rows
        
        # Calculate initial window dimensions with margins
        usable_w = int(sw * screen_percent)
        usable_h = int(sh * screen_percent)
        
        # Ensure usable area respects max dimensions
        usable_w = min(usable_w, max_width * cols)
        usable_h = min(usable_h, max_height * rows)
        
        # Calculate margins and window sizes
        margin_w = max(0, min(50, int(usable_w * margin_percent / max(1, cols - 1))))
        margin_h = max(0, min(50, int(usable_h * margin_percent / max(1, rows - 1))))
        
        # Calculate window size ensuring it respects min/max dimensions
        w = (usable_w - (margin_w * (cols - 1))) // cols
        h = (usable_h - (margin_h * (rows - 1))) // rows
        
        # Apply min/max size constraints
        w = max(min_width, min(max_width, w))
        h = max(min_height, min(max_height, h))
        
        # Recalculate usable area based on constrained window sizes
        usable_w = (w * cols) + (margin_w * (cols - 1))
        usable_h = (h * rows) + (margin_h * (rows - 1))
        
        # Calculate starting position based on alignment
        h_align = arrange_config.get("h_align", "center")
        v_align = arrange_config.get("v_align", "middle")
        
        # Calculate horizontal position
        if h_align == "left":
            start_x = 0
        elif h_align == "right":
            start_x = max(0, sw - usable_w)
        else:  # center
            start_x = max(0, (sw - usable_w) // 2)
        
        # Calculate vertical position
        if v_align == "top":
            start_y = 0
        elif v_align == "bottom":
            start_y = max(0, sh - usable_h)
        else:  # middle
            start_y = max(0, (sh - usable_h) // 2)
        
        if h_align != "left" and h_align != "right":
            start_x = max(10, min(start_x, sw - usable_w - 10))
        if v_align != "top" and v_align != "bottom":
            start_y = max(10, min(start_y, sh - usable_h - 10))
        
        # Position windows in a grid
        for i, hwnd in enumerate(hwnds):
            if i >= cols * rows:  # Don't exceed the grid capacity
                continue
                
            row = i // cols
            col = i % cols
            
            # Calculate window position
            x = start_x + (col * (w + margin_w))
            y = start_y + (row * (h + margin_h))
            
            # Ensure windows stay within screen bounds
            x = max(0, min(x, sw - w - 10))
            y = max(0, min(y, sh - h - 10))
            
            # Get window style to preserve it
            style = win32gui.GetWindowLong(hwnd, win32con.GWL_STYLE)
            
            # Show window (restore if minimized)
            if win32gui.IsIconic(hwnd):
                win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
            
            # Move and resize the window
            win32gui.SetWindowPos(hwnd, win32con.HWND_TOP, x, y, w, h, win32con.SWP_SHOWWINDOW)
            
            # Ensure window is visible and has focus
            win32gui.BringWindowToTop(hwnd)
            win32gui.SetForegroundWindow(hwnd)
            
            LogService.log_info(f"Window {i+1} positioned at ({x}, {y}), size {w}x{h}")
        
        LogService.log_info(f"Arranged {len(hwnds)} windows in {cols}x{rows} grid with size {w}x{h}")
        LogService.log_info(f"Using margins: {margin_w}x{margin_h}, Screen: {sw}x{sh}, Usable: {usable_w}x{usable_h}")
