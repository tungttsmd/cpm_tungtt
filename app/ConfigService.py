import os
import json
from app.LogService import LogService
class ConfigService:

    @staticmethod
    def load_app_config(app_file, default_projects, default_arrange):
        default_config = {
            "projects_file": default_projects,
            "arrange": default_arrange.copy()
        }

        if not os.path.exists(app_file):
            with open(app_file, "w", encoding="utf-8") as f:
                json.dump(default_config, f, indent=2, ensure_ascii=False)
            return default_config

        with open(app_file, "r", encoding="utf-8") as f:
            config = json.load(f)

        config.setdefault("projects_file", default_projects)
        arrange = config.get("arrange", {})
        for k, v in default_arrange.items():
            arrange.setdefault(k, v)
        config["arrange"] = arrange

        return config

    @staticmethod
    def save_app_config(cfg, messagebox, APP_CONFIG_FILE):
        try:
            with open(APP_CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(cfg, f, indent=2, ensure_ascii=False)
        except Exception as e:
            LogService.log_error(f"Error saving config: {e}")
            messagebox.showerror("Error", f"Failed to save config: {e}")
