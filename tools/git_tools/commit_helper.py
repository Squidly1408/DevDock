"""Commit Helper — stage files and commit from within DevDock."""

import subprocess
import threading
from pathlib import Path
import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG3, TEXT, TEXT2, TEXT3, ACCENT, SUCCESS, ERROR, WARNING, FONT_SM


class CommitHelper(BaseTool):
    name = "Commit Helper"
    description = "View git status, stage files, and create commits from within DevDock."
    category = "git_tools"
    icon = "📤"
    tags = ["git", "commit", "stage", "status", "push"]

    def build(self, parent) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        scroll = ctk.CTkScrollableFrame(frame, fg_color="transparent", scrollbar_button_color=BG3)
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.columnconfigure(0, weight=1)
        pad = {"padx": 24, "sticky": "ew"}

        # Repo folder
        row0 = ctk.CTkFrame(scroll, fg_color="transparent")
        row0.grid(row=0, column=0, pady=(18, 8), **pad)
        row0.columnconfigure(0, weight=1)
        self.repo_entry = self.make_entry(row0, placeholder="Select git repository folder…")
        self.repo_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.make_button(row0, "Browse…", self._browse, accent=False, width=100).grid(row=0, column=1)

        btn_row = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_row.grid(row=1, column=0, **pad, pady=(0, 8))
        self.make_button(btn_row, "git status  →", self._status, accent=False, width=130).pack(side="left", padx=(0, 8))
        self.make_button(btn_row, "git log", self._log, accent=False, width=100).pack(side="left", padx=(0, 8))
        self.make_button(btn_row, "git diff", self._diff, accent=False, width=100).pack(side="left")

        ctk.CTkLabel(scroll, text="Status / Output:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=2, column=0, **pad, pady=(0, 3))
        self.status_box = self.make_textbox(scroll, height=180, readonly=True)
        self.status_box.grid(row=3, column=0, **pad, pady=(0, 10))

        ctk.CTkFrame(scroll, fg_color="#333333", height=1).grid(row=4, column=0, **pad, pady=(0, 10))

        ctk.CTkLabel(scroll, text="Commit message:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=5, column=0, **pad, pady=(0, 3))
        self.msg_entry = self.make_entry(scroll, placeholder="feat: add new feature")
        self.msg_entry.grid(row=6, column=0, **pad, pady=(0, 8))

        # Stage + commit
        act_row = ctk.CTkFrame(scroll, fg_color="transparent")
        act_row.grid(row=7, column=0, **pad, pady=(0, 10))
        self.make_button(act_row, "git add .", self._add_all, accent=False, width=120).pack(side="left", padx=(0, 8))
        self.commit_btn = self.make_button(act_row, "Commit  →", self._commit, width=120)
        self.commit_btn.pack(side="left", padx=(0, 8))
        self.push_btn = self.make_button(act_row, "Push  →", self._push, width=100)
        self.push_btn.pack(side="left", padx=(0, 8))
        self.action_lbl = ctk.CTkLabel(act_row, text="", text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM))
        self.action_lbl.pack(side="left")

        ctk.CTkLabel(scroll, text="Command output:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=8, column=0, **pad, pady=(0, 3))
        self.cmd_box = self.make_textbox(scroll, height=140, readonly=True)
        self.cmd_box.grid(row=9, column=0, **pad, pady=(0, 24))

        return frame

    def _browse(self):
        from tkinter import filedialog
        folder = filedialog.askdirectory(title="Select git repo folder")
        if folder:
            self.repo_entry.delete(0, "end")
            self.repo_entry.insert(0, folder)

    def _get_repo(self) -> str | None:
        repo = self.repo_entry.get().strip()
        if not repo or not Path(repo).is_dir():
            self.action_lbl.configure(text="⚠ Select a repo folder", text_color=ERROR)
            return None
        return repo

    def _run_git(self, *args, out_box=None):
        repo = self._get_repo()
        if not repo:
            return
        out_box = out_box or self.cmd_box
        self.action_lbl.configure(text="⟳ Running…", text_color=ACCENT)
        cmd = ["git"] + list(args)
        threading.Thread(target=self._do_run, args=(cmd, repo, out_box), daemon=True).start()

    def _do_run(self, cmd, cwd, out_box):
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd, timeout=30)
            output = r.stdout or r.stderr or "(no output)"
        except Exception as e:
            output = f"Error: {e}"
        out_box.after(0, lambda: self._show(out_box, output))

    def _show(self, box, text):
        self.set_output(box, text)
        self.action_lbl.configure(text="✓ Done", text_color=SUCCESS)

    def _status(self):
        self._run_git("status", out_box=self.status_box)

    def _log(self):
        self._run_git("log", "--oneline", "-20", out_box=self.status_box)

    def _diff(self):
        self._run_git("diff", "--stat", out_box=self.status_box)

    def _add_all(self):
        self._run_git("add", ".")

    def _commit(self):
        msg = self.msg_entry.get().strip()
        if not msg:
            self.action_lbl.configure(text="⚠ Enter a commit message", text_color=ERROR)
            return
        self._run_git("commit", "-m", msg)

    def _push(self):
        self._run_git("push")
