"""DevDock application controller — bootstraps all subsystems and launches the main window."""

import sys
import threading
from pathlib import Path

# Ensure project root is on sys.path so `tools` and `app` imports resolve
ROOT = Path(__file__).parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import customtkinter as ctk

from app.database import Database
from app.settings import Settings
from app.plugin_manager import PluginManager
from tools.registry import ToolRegistry
from app.ui.main_window import MainWindow


# Tool modules to register — listed explicitly so import errors surface clearly
TOOL_MODULES = [
    # AI Tools
    ("tools.ai_tools.api_playground",       "ApiPlayground"),
    ("tools.ai_tools.code_explainer",       "CodeExplainer"),
    ("tools.ai_tools.readme_generator",     "ReadmeGenerator"),
    ("tools.ai_tools.commit_message",       "CommitMessageGenerator"),
    ("tools.ai_tools.regex_generator",      "RegexGenerator"),
    ("tools.ai_tools.prompt_generator",     "PromptGenerator"),
    ("tools.ai_tools.test_generator",       "TestGenerator"),
    ("tools.ai_tools.bug_finder",           "BugFinder"),
    # Code Tools
    ("tools.code_tools.code_formatter",     "CodeFormatter"),
    ("tools.code_tools.data_converter",     "DataConverter"),
    ("tools.code_tools.gitignore_generator","GitignoreGenerator"),
    ("tools.code_tools.license_generator",  "LicenseGenerator"),
    ("tools.code_tools.line_counter",       "LineCounter"),
    ("tools.code_tools.find_replace",       "FindReplace"),
    ("tools.code_tools.folder_structure",   "FolderStructureGenerator"),
    # Calculators / Utilities
    ("tools.calculators.base64_tool",       "Base64Tool"),
    ("tools.calculators.hash_generator",    "HashGenerator"),
    ("tools.calculators.uuid_generator",    "UUIDGenerator"),
    ("tools.calculators.timestamp_converter","TimestampConverter"),
    ("tools.calculators.dev_calculators",   "DevCalculators"),
    # Package Tools
    ("tools.package_tools.requirements_generator", "RequirementsGenerator"),
    ("tools.package_tools.package_detector",       "PackageDetector"),
    ("tools.package_tools.venv_creator",           "VenvCreator"),
    ("tools.package_tools.package_search",         "PackageSearch"),
    # File Tools
    ("tools.file_tools.file_renamer",       "FileRenamer"),
    ("tools.file_tools.duplicate_finder",   "DuplicateFinder"),
    ("tools.file_tools.folder_tree",        "FolderTree"),
    ("tools.file_tools.zip_helper",         "ZipHelper"),
    # Git Tools
    ("tools.git_tools.repo_init",           "RepoInit"),
    ("tools.git_tools.commit_helper",       "CommitHelper"),
    ("tools.git_tools.changelog_generator", "ChangelogGenerator"),
    # Learning
    ("tools.learning.notes",                "Notes"),
    ("tools.learning.flashcards",           "Flashcards"),
    ("tools.learning.resource_tracker",     "ResourceTracker"),
    # Web Tools
    ("tools.web_tools.link_extractor",      "LinkExtractor"),
    ("tools.web_tools.metadata_reader",     "MetadataReader"),
    # Templates
    ("tools.templates.template_manager",    "TemplateManager"),
    # Settings
    ("tools.settings_tools.settings_panel", "SettingsPanel"),
]


def _ensure_data_dirs():
    for d in ("data", "assets", "templates"):
        (ROOT / d).mkdir(exist_ok=True)
    # Create starter template dirs so TemplateManager can find them
    for name in ("python_cli", "flask_app", "fastapi_app", "discord_bot", "automation_script"):
        (ROOT / "templates" / name).mkdir(exist_ok=True)


def _load_tools(registry: ToolRegistry, settings: Settings, db: Database):
    """Import each tool module and register the class with the registry."""
    import importlib
    failed = []
    for module_path, class_name in TOOL_MODULES:
        try:
            mod = importlib.import_module(module_path)
            cls = getattr(mod, class_name)
            registry.register(cls)
        except Exception as exc:
            failed.append((module_path, class_name, exc))

    if failed:
        print(f"[DevDock] WARNING — {len(failed)} tool(s) failed to load:")
        for mp, cn, exc in failed:
            print(f"  • {mp}.{cn}: {exc}")


def _apply_theme(settings: Settings):
    theme = settings.get("theme", "dark")
    ctk.set_appearance_mode(theme)
    ctk.set_default_color_theme("blue")


class DevDockApp:
    """Top-level application object.  Call `run()` to start the event loop."""

    def __init__(self):
        _ensure_data_dirs()

        self.settings = Settings()
        self.db = Database()
        self.registry = ToolRegistry()

        _apply_theme(self.settings)
        _load_tools(self.registry, self.settings, self.db)

        # Discover any third-party plugins in the tools directory
        try:
            pm = PluginManager()
            pm.load()
            for cls in pm.get_tool_classes():
                # Only register if not already registered (plugins may duplicate builtins)
                try:
                    self.registry.register(cls)
                except Exception:
                    pass
        except Exception as exc:
            print(f"[DevDock] Plugin discovery error: {exc}")

        self.window = MainWindow(self.db, self.settings, self.registry)

    def run(self):
        self.window.mainloop()
