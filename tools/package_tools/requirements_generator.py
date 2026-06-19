"""Requirements.txt Generator — scan Python files and generate a requirements.txt."""

import os
import re
import sys
import subprocess
import threading
from pathlib import Path
import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG3, TEXT, TEXT2, TEXT3, ACCENT, SUCCESS, ERROR, FONT_SM

# Standard library module names (a representative subset — full list is large)
_STDLIB = set(sys.stdlib_module_names) if hasattr(sys, "stdlib_module_names") else {
    "os", "sys", "re", "io", "abc", "ast", "csv", "copy", "math", "json",
    "time", "uuid", "enum", "glob", "gzip", "hmac", "html", "http", "zlib",
    "stat", "site", "shlex", "shutil", "queue", "pprint", "pathlib", "operator",
    "logging", "pickle", "socket", "struct", "string", "signal", "select",
    "random", "functools", "hashlib", "argparse", "datetime", "calendar",
    "textwrap", "threading", "traceback", "tempfile", "subprocess", "sqlite3",
    "contextlib", "collections", "configparser", "dataclasses", "decimal",
    "difflib", "email", "fractions", "ftplib", "getopt", "getpass", "gettext",
    "imaplib", "inspect", "itertools", "keyword", "linecache", "locale",
    "mimetypes", "multiprocessing", "numbers", "platform", "poplib", "smtplib",
    "tokenize", "tomllib", "types", "typing", "unicodedata", "unittest", "urllib",
    "venv", "warnings", "weakref", "xml", "xmlrpc", "zipfile", "zipimport",
    "__future__",
}


def _scan_imports(folder: str) -> set[str]:
    """Return all third-party imports found in .py files under folder."""
    imports: set[str] = set()
    import_re = re.compile(r"^\s*(?:import|from)\s+([a-zA-Z0-9_]+)")
    for root, dirs, files in os.walk(folder):
        dirs[:] = [d for d in dirs if d not in {"__pycache__", ".venv", "venv", "env", ".tox"}]
        for fname in files:
            if not fname.endswith(".py"):
                continue
            try:
                with open(Path(root) / fname, "r", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        m = import_re.match(line)
                        if m:
                            name = m.group(1).lower()
                            if name not in _STDLIB:
                                imports.add(m.group(1))
            except Exception:
                pass
    return imports


class RequirementsGenerator(BaseTool):
    name = "Requirements Generator"
    description = "Scan a Python project and generate requirements.txt with installed versions."
    category = "package_tools"
    icon = "📋"
    tags = ["requirements", "pip", "dependencies", "python", "packages", "requirements.txt"]

    def build(self, parent) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        scroll = ctk.CTkScrollableFrame(frame, fg_color="transparent", scrollbar_button_color=BG3)
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.columnconfigure(0, weight=1)
        pad = {"padx": 24, "sticky": "ew"}

        # Folder picker
        row0 = ctk.CTkFrame(scroll, fg_color="transparent")
        row0.grid(row=0, column=0, pady=(18, 8), **pad)
        row0.columnconfigure(0, weight=1)
        self.folder_entry = self.make_entry(row0, placeholder="Select Python project folder…")
        self.folder_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.make_button(row0, "Browse…", self._browse, accent=False, width=100).grid(row=0, column=1)

        # Options
        opts = ctk.CTkFrame(scroll, fg_color="transparent")
        opts.grid(row=1, column=0, **pad, pady=(0, 10))
        self.pin_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(opts, text="Pin versions (==)", variable=self.pin_var,
                        fg_color=ACCENT, hover_color=ACCENT, checkmark_color=BG,
                        text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 16))
        self.gte_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(opts, text="Use >= (min version)", variable=self.gte_var,
                        fg_color=ACCENT, hover_color=ACCENT, checkmark_color=BG,
                        text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 16))
        self.noversion_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(opts, text="No versions", variable=self.noversion_var,
                        fg_color=ACCENT, hover_color=ACCENT, checkmark_color=BG,
                        text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left")

        btn_row = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_row.grid(row=2, column=0, **pad, pady=(0, 10))
        self.scan_btn = self.make_button(btn_row, "Scan & Generate  →", self._generate)
        self.scan_btn.pack(side="left", padx=(0, 10))
        self.status_lbl = ctk.CTkLabel(btn_row, text="", text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM))
        self.status_lbl.pack(side="left")

        ctk.CTkLabel(scroll, text="Generated requirements.txt:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=3, column=0, **pad, pady=(0, 3))
        self.out_box = self.make_textbox(scroll, height=280, readonly=True)
        self.out_box.grid(row=4, column=0, **pad, pady=(0, 6))

        btns = ctk.CTkFrame(scroll, fg_color="transparent")
        btns.grid(row=5, column=0, **pad, pady=(0, 24))
        self.make_button(btns, "Copy", self._copy, accent=False, width=100).pack(side="left", padx=(0, 8))
        self.make_button(btns, "Save as requirements.txt", self._save, accent=False, width=200).pack(side="left")

        return frame

    def _browse(self):
        from tkinter import filedialog
        folder = filedialog.askdirectory(title="Select Python project folder")
        if folder:
            self.folder_entry.delete(0, "end")
            self.folder_entry.insert(0, folder)

    def _generate(self):
        folder = self.folder_entry.get().strip()
        if not folder or not Path(folder).is_dir():
            self.status_lbl.configure(text="⚠ Select a valid folder", text_color=ERROR)
            return
        self.scan_btn.configure(state="disabled", text="Scanning…")
        self.status_lbl.configure(text="⟳ Scanning imports…", text_color=ACCENT)
        pin = self.pin_var.get()
        gte = self.gte_var.get()
        noversion = self.noversion_var.get()
        threading.Thread(target=self._do_generate, args=(folder, pin, gte, noversion), daemon=True).start()

    def _do_generate(self, folder: str, pin: bool, gte: bool, noversion: bool):
        imports = _scan_imports(folder)
        if not imports:
            self.scan_btn.after(0, lambda: self._on_done(
                "# No third-party imports found.", 0))
            return

        # Get installed versions via pip show
        versions: dict[str, str] = {}
        for pkg in imports:
            try:
                result = subprocess.run(
                    [sys.executable, "-m", "pip", "show", pkg],
                    capture_output=True, text=True, timeout=10
                )
                for line in result.stdout.splitlines():
                    if line.startswith("Version:"):
                        versions[pkg] = line.split(":", 1)[1].strip()
                        break
            except Exception:
                pass

        lines = ["# Generated by DevDock Requirements Generator", ""]
        for pkg in sorted(imports, key=str.lower):
            ver = versions.get(pkg, "")
            if noversion or not ver:
                lines.append(pkg)
            elif gte:
                lines.append(f"{pkg}>={ver}")
            else:
                lines.append(f"{pkg}=={ver}")

        not_found = sorted(p for p in imports if p not in versions)
        if not_found:
            lines += ["", "# Packages not found in current environment (may be optional or misdetected):"]
            lines += [f"# {p}" for p in not_found]

        self.scan_btn.after(0, lambda: self._on_done("\n".join(lines), len(imports)))

    def _on_done(self, text: str, count: int):
        self.set_output(self.out_box, text)
        self.scan_btn.configure(state="normal", text="Scan & Generate  →")
        self.status_lbl.configure(text=f"✓ Found {count} import(s)", text_color=SUCCESS)

    def _copy(self):
        self.copy_to_clipboard(self.out_box, self.out_box.get("1.0", "end").rstrip())

    def _save(self):
        from tkinter import filedialog
        text = self.out_box.get("1.0", "end").rstrip()
        if not text:
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text", "*.txt"), ("All", "*.*")],
            initialfile="requirements.txt",
        )
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
