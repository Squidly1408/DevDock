"""Virtual Environment Creator — create and manage Python virtual environments."""

import sys
import subprocess
import threading
from pathlib import Path
import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG3, TEXT, TEXT2, TEXT3, ACCENT, SUCCESS, ERROR, FONT_SM


class VenvCreator(BaseTool):
    name = "Virtual Env Creator"
    description = "Create Python virtual environments and show activation commands."
    category = "package_tools"
    icon = "🐍"
    tags = ["venv", "virtualenv", "python", "environment", "conda", "create"]

    def build(self, parent) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        scroll = ctk.CTkScrollableFrame(frame, fg_color="transparent", scrollbar_button_color=BG3)
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.columnconfigure(0, weight=1)
        pad = {"padx": 24, "sticky": "ew"}

        # Folder
        row0 = ctk.CTkFrame(scroll, fg_color="transparent")
        row0.grid(row=0, column=0, pady=(18, 8), **pad)
        row0.columnconfigure(0, weight=1)
        ctk.CTkLabel(row0, text="Parent folder (where to create the venv):", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 3))
        self.folder_entry = self.make_entry(row0, placeholder="e.g. C:\\Projects\\MyApp")
        self.folder_entry.grid(row=1, column=0, sticky="ew", padx=(0, 10))
        self.make_button(row0, "Browse…", self._browse, accent=False, width=100).grid(row=1, column=1)

        # Venv name
        row1 = ctk.CTkFrame(scroll, fg_color="transparent")
        row1.grid(row=1, column=0, **pad, pady=(0, 8))
        row1.columnconfigure(1, weight=1)
        ctk.CTkLabel(row1, text="Venv name:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).grid(row=0, column=0, padx=(0, 10))
        self.name_entry = self.make_entry(row1, placeholder=".venv")
        self.name_entry.insert(0, ".venv")
        self.name_entry.grid(row=0, column=1, sticky="ew")

        # Python interpreter
        row2 = ctk.CTkFrame(scroll, fg_color="transparent")
        row2.grid(row=2, column=0, **pad, pady=(0, 10))
        row2.columnconfigure(1, weight=1)
        ctk.CTkLabel(row2, text="Python:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).grid(row=0, column=0, padx=(0, 10))
        self.python_entry = self.make_entry(row2, placeholder=sys.executable)
        self.python_entry.insert(0, sys.executable)
        self.python_entry.grid(row=0, column=1, sticky="ew")

        # Options
        opts = ctk.CTkFrame(scroll, fg_color="transparent")
        opts.grid(row=3, column=0, **pad, pady=(0, 10))
        self.system_site_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(opts, text="Include system site-packages", variable=self.system_site_var,
                        fg_color=ACCENT, hover_color=ACCENT, checkmark_color=BG,
                        text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 16))
        self.upgrade_pip_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(opts, text="Upgrade pip after creation", variable=self.upgrade_pip_var,
                        fg_color=ACCENT, hover_color=ACCENT, checkmark_color=BG,
                        text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left")

        btn_row = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_row.grid(row=4, column=0, **pad, pady=(0, 10))
        self.create_btn = self.make_button(btn_row, "Create Virtual Environment  →", self._create)
        self.create_btn.pack(side="left", padx=(0, 10))
        self.status_lbl = ctk.CTkLabel(btn_row, text="", text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM))
        self.status_lbl.pack(side="left")

        ctk.CTkLabel(scroll, text="Output:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=5, column=0, **pad, pady=(0, 3))
        self.out_box = self.make_textbox(scroll, height=280, readonly=True)
        self.out_box.grid(row=6, column=0, **pad, pady=(0, 24))

        return frame

    def _browse(self):
        from tkinter import filedialog
        folder = filedialog.askdirectory(title="Select parent folder")
        if folder:
            self.folder_entry.delete(0, "end")
            self.folder_entry.insert(0, folder)

    def _create(self):
        folder = self.folder_entry.get().strip()
        name = self.name_entry.get().strip() or ".venv"
        python = self.python_entry.get().strip() or sys.executable
        if not folder:
            self.status_lbl.configure(text="⚠ Select a parent folder", text_color=ERROR)
            return
        if not Path(folder).is_dir():
            self.status_lbl.configure(text="⚠ Folder does not exist", text_color=ERROR)
            return
        self.create_btn.configure(state="disabled", text="Creating…")
        self.status_lbl.configure(text="⟳ Working…", text_color=ACCENT)
        upgrade = self.upgrade_pip_var.get()
        system_site = self.system_site_var.get()
        threading.Thread(target=self._do_create, args=(folder, name, python, upgrade, system_site), daemon=True).start()

    def _do_create(self, folder: str, name: str, python: str, upgrade: bool, system_site: bool):
        venv_path = Path(folder) / name
        log_lines: list[str] = []
        try:
            cmd = [python, "-m", "venv", str(venv_path)]
            if system_site:
                cmd.append("--system-site-packages")
            log_lines.append(f"Running: {' '.join(cmd)}")
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            if result.returncode != 0:
                log_lines.append(f"Error: {result.stderr}")
                self.create_btn.after(0, lambda: self._on_done(log_lines, False))
                return
            log_lines.append(f"✓ Created: {venv_path}")

            if upgrade:
                pip = venv_path / ("Scripts" if sys.platform == "win32" else "bin") / "pip"
                log_lines.append("Upgrading pip…")
                r2 = subprocess.run([str(pip), "install", "--upgrade", "pip"],
                                    capture_output=True, text=True, timeout=60)
                log_lines.append(f"✓ pip upgraded" if r2.returncode == 0 else f"pip upgrade warning: {r2.stderr}")

            # Activation commands
            activate = venv_path / ("Scripts" if sys.platform == "win32" else "bin")
            log_lines += [
                "",
                "── Activation commands ──────────────────────────────────",
                f"Windows (CMD) : {activate}\\activate.bat",
                f"Windows (PS)  : {activate}\\Activate.ps1",
                f"Linux / macOS : source {activate}/activate",
                "",
                f"Deactivate    : deactivate",
                "",
                f"Install deps  : pip install -r requirements.txt",
            ]
        except Exception as e:
            log_lines.append(f"Fatal error: {e}")
            self.create_btn.after(0, lambda: self._on_done(log_lines, False))
            return
        self.create_btn.after(0, lambda: self._on_done(log_lines, True))

    def _on_done(self, lines: list, success: bool):
        self.set_output(self.out_box, "\n".join(lines))
        self.create_btn.configure(state="normal", text="Create Virtual Environment  →")
        if success:
            self.status_lbl.configure(text="✓ Done!", text_color=SUCCESS)
        else:
            self.status_lbl.configure(text="⚠ Failed — see output", text_color=ERROR)
