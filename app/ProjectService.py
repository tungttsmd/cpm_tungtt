import os
import json
from tkinter import messagebox
import time
import subprocess
import win32gui
import win32con
import psutil
import win32process
from app.LogService import LogService

class ProjectService:

    @staticmethod
    def load(file, default):
        if not os.path.exists(file):
            with open(file, "w", encoding="utf-8") as f:
                json.dump(default, f, indent=2, ensure_ascii=False)
            return default["projects"]

        with open(file, "r", encoding="utf-8") as f:
            return json.load(f).get("projects", {})

    @staticmethod
    def save(file, projects):
        with open(file, "w", encoding="utf-8") as f:
            json.dump(
                {"meta": {"version": "1.0"}, "projects": projects},
                f,
                indent=2,
                ensure_ascii=False
            )

    @staticmethod
    def find_window_by_title(title):
        """Find a window by its title and return its handle"""
        def callback(hwnd, result):
            if title in win32gui.GetWindowText(hwnd):
                result.append(hwnd)
            return True
        
        result = []
        win32gui.EnumWindows(callback, result)
        return result[0] if result else None

    @staticmethod
    def close_window_by_title(title):
        """Close a window by its title"""
        hwnd = ProjectService.find_window_by_title(title)
        if hwnd:
            win32gui.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)
            return True
        return False

    @staticmethod
    def is_window_running(title):
        """Check if a window with the given title exists"""
        return ProjectService.find_window_by_title(title) is not None

    @staticmethod
    def start_project(project, process_registry):
        try:
            name = project["name"]
            # ===== BLOCK DUPLICATE START =====
            current_status = ProjectService.get_status(name, process_registry)
            if current_status in ("RUNNING", "STARTING"):
                LogService.log_info(f"Skip start '{name}' – already {current_status}")
                return False

            # Nếu registry có nhưng window vẫn còn → không start
            proc_info = process_registry.get(name)
            if proc_info:
                title = proc_info.get("window_title")
                if title and ProjectService.is_window_running(title):
                    LogService.log_info(f"Skip start '{name}' – window already exists")
                    return False
            # ===== END BLOCK =====
            path = os.path.abspath(project["path"])
            command = project["command"]
            
            if not os.path.exists(path):
                LogService.log_error(f"Path does not exist: {path}")
                messagebox.showerror("Error", f"Path does not exist: {path}")
                return False

            # Create a unique title for the window
            window_title = f"CPM_tungtt-{name}-{int(time.time())}"
            
            # Create the process with a unique title
            process = subprocess.Popen(
                ["cmd.exe", "/k", command],
                cwd=path,
                creationflags=subprocess.CREATE_NEW_CONSOLE
            )
            
            # Store the window title to find it later
            process_registry[name] = {
                "pid": process.pid,
                "window_title": window_title,
                "start_time": time.time()
            }
            
            LogService.log_info(f"Started project ({process.pid}) {name}")
            return True
                
        except Exception as e:
            error_msg = f"Error starting project {name}: {str(e)}"
            LogService.log_error(error_msg)
            messagebox.showerror("Error", error_msg)
            return False

    @staticmethod
    def stop_by_window_title(window_title):
        if ProjectService.close_window_by_title(window_title):
            return True

        os.system(f'taskkill /FI "WINDOWTITLE eq {window_title}*" /F')
        return not ProjectService.is_window_running(window_title)
    
    @staticmethod
    def start_all(root,projects, process_registry, layout_service):
        LogService.log_info("Starting all projects...")
        for name, p in projects.items():
            LogService.log_info(f"Attempting to start project: {name}")
            ProjectService.start_project(p, process_registry)
        LogService.log_info("Finished starting all projects")
        # Auto-arrange windows after starting all
        root.after(1000, layout_service.arrange_cmd_windows)  # Small delay to ensure windows are ready

    @staticmethod
    def stop_project(project, process_registry):
        name = project["name"]
        info = process_registry.get(name)
        if not info:
            return

        pid = info["pid"]

        try:
            parent = psutil.Process(pid)

            # Kill children trước
            for child in parent.children(recursive=True):
                try:
                    child.terminate()
                except psutil.NoSuchProcess:
                    pass

            parent.terminate()
            LogService.log_info(f"Killing project ({pid}) {name}")
            

        except psutil.NoSuchProcess:
            pass

        process_registry.pop(name, None)


    
    @staticmethod
    def stop_all(process_registry):
        LogService.log_info("Stopping all running projects...")
        for name in list(process_registry.keys()):
            LogService.log_info(f"Stopping project: {name}")
            ProjectService.stop_project({"name": name}, process_registry)       
            LogService.log_info("All projects stopped")

    @staticmethod
    def run_selected(projects, process_registry):
        for name, project in projects.items():
            if project.get("_checked"):
                ProjectService.start_project(project, process_registry)
                
    @staticmethod
    def stop_selected(projects, process_registry):
        for name, project in projects.items():
            if project.get("_checked"):
                ProjectService.stop_project(project, process_registry)
                
    @staticmethod
    def get_status(name, process_registry):
        proc_info = process_registry.get(name)
        if not proc_info:
            return "IDLE"

        pid = proc_info.get("pid")
        if not pid:
            return "ERROR"

        # ƯU TIÊN PID
        if ProjectService.is_process_running(pid):
            return "RUNNING"

        # PID chết → cleanup
        process_registry.pop(name, None)
        return "DEAD"
    
    @staticmethod
    def is_process_running(pid):
        try:
            p = psutil.Process(pid)
            return p.is_running() and p.status() != psutil.STATUS_ZOMBIE
        except psutil.NoSuchProcess:
            return False
        
    @staticmethod
    def find_window_by_pid(pid):
        result = []

        def callback(hwnd, _):
            try:
                _, window_pid = win32process.GetWindowThreadProcessId(hwnd)
                if window_pid == pid and win32gui.IsWindowVisible(hwnd):
                    result.append(hwnd)
            except:
                pass
            return True

        win32gui.EnumWindows(callback, None)
        return result[0] if result else None

