"""Repo Init — initialise a new Git repository with optional extras."""

import subprocess
import sys
from pathlib import Path
import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG3, TEXT, TEXT2, TEXT3, ACCENT, SUCCESS, ERROR, FONT_SM


class RepoInit(BaseTool):
    name = "Repo Init"
    description = "Initialise a Git repository and optionally create a README, .gitignore, and first commit."
    category = "git_tools"
    icon = "🎯"
    tags = ["git", "init", "repository", "setup", "new project"]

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
        self.folder_entry = self.make_entry(row0, placeholder="Select or type the project folder path…")
        self.folder_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.make_button(row0, "Browse…", self._browse, accent=False, width=100).grid(row=0, column=1)

        # Optional extras
        ctk.CTkLabel(scroll, text="Also create:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=1, column=0, **pad, pady=(0, 4))
        opts = ctk.CTkFrame(scroll, fg_color="transparent")
        opts.grid(row=2, column=0, **pad, pady=(0, 10))
        self.readme_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(opts, text="README.md", variable=self.readme_var,
                        fg_color=ACCENT, hover_color=ACCENT, checkmark_color=BG,
                        text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 12))
        self.gitignore_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(opts, text=".gitignore (Python)", variable=self.gitignore_var,
                        fg_color=ACCENT, hover_color=ACCENT, checkmark_color=BG,
                        text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 12))
        self.commit_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(opts, text="Initial commit", variable=self.commit_var,
                        fg_color=ACCENT, hover_color=ACCENT, checkmark_color=BG,
                        text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left")

        # Branch name
        brow = ctk.CTkFrame(scroll, fg_color="transparent")
        brow.grid(row=3, column=0, **pad, pady=(0, 10))
        ctk.CTkLabel(brow, text="Default branch:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 8))
        self.branch_entry = self.make_entry(brow, placeholder="main", width=120)
        self.branch_entry.insert(0, "main")
        self.branch_entry.pack(side="left")

        btn_row = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_row.grid(row=4, column=0, **pad, pady=(0, 10))
        self.init_btn = self.make_button(btn_row, "Initialise Repo  →", self._init)
        self.init_btn.pack(side="left", padx=(0, 10))
        self.status_lbl = ctk.CTkLabel(btn_row, text="", text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM))
        self.status_lbl.pack(side="left")

        ctk.CTkLabel(scroll, text="Output:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=5, column=0, **pad, pady=(0, 3))
        self.out_box = self.make_textbox(scroll, height=280, readonly=True)
        self.out_box.grid(row=6, column=0, **pad, pady=(0, 24))

        return frame

    def _browse(self):
        from tkinter import filedialog
        folder = filedialog.askdirectory(title="Select project folder")
        if folder:
            self.folder_entry.delete(0, "end")
            self.folder_entry.insert(0, folder)

    def _run(self, cmd: list, cwd: str, log: list) -> bool:
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd, timeout=30)
            log.append(f"$ {' '.join(cmd)}")
            if r.stdout.strip():
                log.append(r.stdout.strip())
            if r.returncode != 0:
                log.append(f"Error: {r.stderr.strip()}")
                return False
            return True
        except Exception as e:
            log.append(f"Error running {cmd[0]}: {e}")
            return False

    def _init(self):
        folder = self.folder_entry.get().strip()
        if not folder:
            self.status_lbl.configure(text="⚠ Select a folder", text_color=ERROR)
            return
        path = Path(folder)
        if not path.exists():
            try:
                path.mkdir(parents=True)
            except Exception as e:
                self.status_lbl.configure(text=f"⚠ Could not create folder: {e}", text_color=ERROR)
                return

        log = []
        branch = self.branch_entry.get().strip() or "main"

        # git init
        if not self._run(["git", "init", "-b", branch], str(path), log):
            # Older git without -b
            self._run(["git", "init"], str(path), log)

        if self.readme_var.get():
            readme = path / "README.md"
            if not readme.exists():
                readme.write_text(f"# {path.name}\n\nA new project.\n")
                log.append("✓ Created README.md")

        if self.gitignore_var.get():
            gi = path / ".gitignore"
            if not gi.exists():
                gi.write_text("__pycache__/\n*.pyc\n.venv/\nvenv/\n.env\n*.log\n")
                log.append("✓ Created .gitignore")

        if self.commit_var.get():
            self._run(["git", "add", "."], str(path), log)
            self._run(["git", "commit", "-m", "Initial commit"], str(path), log)

        log.append("")
        log.append(f"✓ Repository ready at: {path}")
        self.set_output(self.out_box, "\n".join(log))
        self.status_lbl.configure(text="✓ Done!", text_color=SUCCESS)
