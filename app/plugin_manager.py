"""Plugin manager — discovers BaseTool subclasses across the tools package and any plugin directories."""

import importlib
import importlib.util
import inspect
import sys
from pathlib import Path


class PluginManager:
    """Walks tool directories, imports every .py module, and collects BaseTool subclasses."""

    def __init__(self):
        # Imported lazily to avoid circular imports at module load time
        self._tool_classes: list = []
        self._loaded = False

    def load(self):
        if self._loaded:
            return
        from tools.base_tool import BaseTool

        # Directories to scan for tool modules
        root = Path(__file__).parent.parent
        scan_dirs = [
            root / "tools" / "ai_tools",
            root / "tools" / "code_tools",
            root / "tools" / "package_tools",
            root / "tools" / "learning",
            root / "tools" / "templates",
            root / "tools" / "file_tools",
            root / "tools" / "git_tools",
            root / "tools" / "calculators",
            root / "tools" / "web_tools",
            root / "tools" / "settings_tools",
        ]

        # Also check for user plugins directory
        plugin_dir = root / "plugins"
        if plugin_dir.exists():
            scan_dirs.append(plugin_dir)

        collected = set()

        for directory in scan_dirs:
            if not directory.exists():
                continue
            for py_file in sorted(directory.glob("*.py")):
                if py_file.name.startswith("_"):
                    continue
                module_name = f"tools.{directory.name}.{py_file.stem}"
                try:
                    module = importlib.import_module(module_name)
                except Exception as e:
                    print(f"[PluginManager] Failed to import {module_name}: {e}")
                    continue

                for _, obj in inspect.getmembers(module, inspect.isclass):
                    if (
                        issubclass(obj, BaseTool)
                        and obj is not BaseTool
                        and obj not in collected
                        and getattr(obj, "name", "")
                    ):
                        collected.add(obj)
                        self._tool_classes.append(obj)

        self._loaded = True

    def get_tool_classes(self) -> list:
        if not self._loaded:
            self.load()
        return list(self._tool_classes)
