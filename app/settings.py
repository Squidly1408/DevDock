"""Settings manager — reads/writes a JSON file in the data directory."""

import json
from pathlib import Path
from typing import Any

SETTINGS_PATH = Path(__file__).parent.parent / "data" / "settings.json"

DEFAULTS: dict[str, Any] = {
    "theme": "dark",
    "accent_color": "#10CFD5",
    "api_keys": {
        "anthropic": "",
        "openai": "",
    },
    "default_folders": {
        "output": "",
        "templates": "",
        "projects": "",
    },
    "safe_mode": False,
    "recent_tools": [],
    "recent_max": 10,
    "font_size": 13,
}


class Settings:
    def __init__(self):
        SETTINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
        self._data: dict = {}
        self._load()

    def _load(self):
        if SETTINGS_PATH.exists():
            try:
                with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
                    self._data = json.load(f)
            except (json.JSONDecodeError, OSError):
                self._data = {}
        # Fill in any missing defaults
        for key, val in DEFAULTS.items():
            if key not in self._data:
                self._data[key] = val

    def _save(self):
        with open(SETTINGS_PATH, "w", encoding="utf-8") as f:
            json.dump(self._data, f, indent=2)

    def save(self):
        self._save()

    def all(self) -> dict:
        return dict(self._data)

    def get(self, key: str, default: Any = None) -> Any:
        return self._data.get(key, default)

    def set(self, key: str, value: Any):
        self._data[key] = value
        self._save()

    def get_all(self) -> dict:
        return dict(self._data)

    def update(self, updates: dict):
        self._data.update(updates)
        self._save()

    def get_api_key(self, provider: str) -> str:
        return self._data.get("api_keys", {}).get(provider, "")

    def set_api_key(self, provider: str, key: str):
        self._data.setdefault("api_keys", {})[provider] = key
        self._save()

    def add_recent_tool(self, tool_id: str):
        recent: list = self._data.get("recent_tools", [])
        if tool_id in recent:
            recent.remove(tool_id)
        recent.insert(0, tool_id)
        max_recent = self._data.get("recent_max", 10)
        self._data["recent_tools"] = recent[:max_recent]
        self._save()

    def get_recent_tools(self) -> list[str]:
        return self._data.get("recent_tools", [])

    def export_settings(self, path: str):
        import shutil
        shutil.copy2(str(SETTINGS_PATH), path)

    def import_settings(self, path: str):
        with open(path, "r", encoding="utf-8") as f:
            imported = json.load(f)
        self._data.update(imported)
        self._save()

    def reset_to_defaults(self):
        self._data = dict(DEFAULTS)
        self._save()
