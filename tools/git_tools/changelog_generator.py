"""Changelog Generator — generate a CHANGELOG.md from git log."""

import subprocess
import re
from pathlib import Path
from datetime import date
import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG3, TEXT, TEXT2, TEXT3, ACCENT, SUCCESS, ERROR, FONT_SM


class ChangelogGenerator(BaseTool):
    name = "Changelog Generator"
    description = "Generate a CHANGELOG.md from your git commit history."
    category = "git_tools"
    icon = "📜"
    tags = ["git", "changelog", "history", "release", "commits", "markdown"]

    def build(self, parent) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        scroll = ctk.CTkScrollableFrame(frame, fg_color="transparent", scrollbar_button_color=BG3)
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.columnconfigure(0, weight=1)
        pad = {"padx": 24, "sticky": "ew"}

        # Repo
        row0 = ctk.CTkFrame(scroll, fg_color="transparent")
        row0.grid(row=0, column=0, pady=(18, 8), **pad)
        row0.columnconfigure(0, weight=1)
        self.repo_entry = self.make_entry(row0, placeholder="Select git repository folder…")
        self.repo_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.make_button(row0, "Browse…", self._browse, accent=False, width=100).grid(row=0, column=1)

        # Options
        opts_row = ctk.CTkFrame(scroll, fg_color="transparent")
        opts_row.grid(row=1, column=0, **pad, pady=(0, 8))
        ctk.CTkLabel(opts_row, text="Commits:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 8))
        self.commits_combo = self.make_combo(opts_row, ["50", "100", "200", "500", "All"], width=100)
        self.commits_combo.set("100")
        self.commits_combo.pack(side="left", padx=(0, 16))
        ctk.CTkLabel(opts_row, text="Version tag:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 8))
        self.version_entry = self.make_entry(opts_row, placeholder="e.g. 1.0.0", width=120)
        self.version_entry.pack(side="left")

        btn_row = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_row.grid(row=2, column=0, **pad, pady=(0, 10))
        self.gen_btn = self.make_button(btn_row, "Generate Changelog  →", self._generate)
        self.gen_btn.pack(side="left", padx=(0, 10))
        self.status_lbl = ctk.CTkLabel(btn_row, text="", text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM))
        self.status_lbl.pack(side="left")

        ctk.CTkLabel(scroll, text="CHANGELOG.md:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=3, column=0, **pad, pady=(0, 3))
        self.out_box = self.make_textbox(scroll, height=340, readonly=True)
        self.out_box.grid(row=4, column=0, **pad, pady=(0, 6))

        btns = ctk.CTkFrame(scroll, fg_color="transparent")
        btns.grid(row=5, column=0, **pad, pady=(0, 24))
        self.make_button(btns, "Copy", self._copy, accent=False, width=100).pack(side="left", padx=(0, 8))
        self.make_button(btns, "Save as CHANGELOG.md", self._save, accent=False, width=200).pack(side="left")

        return frame

    def _browse(self):
        from tkinter import filedialog
        folder = filedialog.askdirectory(title="Select git repo folder")
        if folder:
            self.repo_entry.delete(0, "end")
            self.repo_entry.insert(0, folder)

    def _generate(self):
        repo = self.repo_entry.get().strip()
        if not repo or not Path(repo).is_dir():
            self.status_lbl.configure(text="⚠ Select a valid repo folder", text_color=ERROR)
            return
        limit = self.commits_combo.get()
        cmd = ["git", "log", f"--max-count={limit}" if limit != "All" else "--all",
               "--pretty=format:%H|%s|%an|%ad", "--date=short"]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, cwd=repo, timeout=30)
            if r.returncode != 0:
                self.set_output(self.out_box, f"Git error: {r.stderr}")
                return
            lines = r.stdout.strip().splitlines()
        except Exception as e:
            self.set_output(self.out_box, f"Error: {e}")
            return
        self._build_changelog(lines)

    def _build_changelog(self, raw_lines: list[str]):
        categories = {
            "feat": "✨ New Features",
            "fix": "🐛 Bug Fixes",
            "perf": "⚡ Performance",
            "refactor": "♻️ Refactoring",
            "docs": "📚 Documentation",
            "test": "🧪 Tests",
            "chore": "🔧 Chores",
            "ci": "👷 CI/CD",
            "style": "💅 Style",
            "revert": "⏪ Reverts",
            "other": "📌 Other",
        }
        grouped: dict[str, list[str]] = {k: [] for k in categories}

        for line in raw_lines:
            parts = line.split("|", 3)
            if len(parts) < 4:
                continue
            sha, subject, author, commit_date = parts
            sha_short = sha[:7]
            m = re.match(r"^(feat|fix|perf|refactor|docs|test|chore|ci|style|revert)(?:\([^)]*\))?!?:\s*(.+)", subject)
            if m:
                key = m.group(1)
                desc = m.group(2)
            else:
                key = "other"
                desc = subject

            grouped[key].append(f"- {desc}  (`{sha_short}` by {author}, {commit_date})")

        version = self.version_entry.get().strip() or "Unreleased"
        today = date.today().isoformat()
        lines = [f"# Changelog", "", f"## [{version}] — {today}", ""]
        for key, cat_name in categories.items():
            entries = grouped[key]
            if entries:
                lines.append(f"### {cat_name}")
                lines.extend(entries)
                lines.append("")

        self.set_output(self.out_box, "\n".join(lines))
        total = sum(len(v) for v in grouped.values())
        self.status_lbl.configure(text=f"✓ {total} commit(s)", text_color=SUCCESS)

    def _copy(self):
        self.copy_to_clipboard(self.out_box, self.out_box.get("1.0", "end").rstrip())

    def _save(self):
        from tkinter import filedialog
        text = self.out_box.get("1.0", "end").rstrip()
        if not text:
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".md",
            filetypes=[("Markdown", "*.md"), ("All", "*.*")],
            initialfile="CHANGELOG.md",
        )
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
