from app.ProjectService import ProjectService
from app.LogService import LogService
class TableService:
    def __init__(self, root, table, editor_table, projects, interval, process_registry):
        self.root = root
        self.table = table
        self.editor_table = editor_table
        self.projects = projects
        self.interval = interval
        self.process_registry = process_registry
        self.last_status_cache = {}

    def refresh_table(self):
        self.table.delete(*self.table.get_children())

        for key, p in self.projects.items():
            checked = p.get("_checked", False)
            self.table.insert(
                "",
                "end",
                iid=key,
                values=(
                    "X" if checked else "",
                    p["name"],
                    p["path"],
                    p["command"],
                    ProjectService.get_status(p["name"], self.process_registry)
                )
            )

    def refresh_loop(self):
        changed = False

        for key, p in self.projects.items():
            status = ProjectService.get_status(p["name"], self.process_registry)
            if self.last_status_cache.get(key) != status:
                self.last_status_cache[key] = status
                changed = True

        if changed:
            self.refresh_table()

        if self.root.winfo_exists():
            self.root.after(self.interval, self.refresh_loop)

    def on_tab_changed(self, event):
        selected_tab = event.widget.tab(event.widget.select(), "text").strip()

        if selected_tab == "Projects":
            LogService.log_info("Switched to Projects → refresh main table")
            self.refresh_table()

        elif selected_tab == "Project Manage":
            LogService.log_info("Switched to Project Manage → refresh editor table")
            self.refresh_editor_table()
    
    def refresh_editor_table(self):
        self.editor_table.delete(*self.editor_table.get_children())
        for k, p in self.projects.items():
            self.editor_table.insert("", "end", iid=k,
                values=(p["name"], p["path"], p["command"]))

