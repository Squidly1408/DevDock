"""Line Counter — count lines of code across a folder, broken down by file type."""

import os
from pathlib import Path
import threading
import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG3, TEXT, TEXT2, TEXT3, ACCENT, SUCCESS, ERROR, FONT_SM


EXT_TO_LANG = {
    ".py": "Python", ".pyw": "Python",
    ".js": "JavaScript", ".mjs": "JavaScript", ".cjs": "JavaScript",
    ".ts": "TypeScript", ".tsx": "TypeScript",
    ".jsx": "React JSX",
    ".html": "HTML", ".htm": "HTML",
    ".css": "CSS", ".scss": "SCSS", ".sass": "SASS", ".less": "LESS",
    ".java": "Java",
    ".kt": "Kotlin", ".kts": "Kotlin",
    ".cs": "C#",
    ".c": "C", ".h": "C Header",
    ".cpp": "C++", ".cxx": "C++", ".cc": "C++", ".hpp": "C++ Header",
    ".go": "Go",
    ".rs": "Rust",
    ".rb": "Ruby",
    ".php": "PHP",
    ".swift": "Swift",
    ".dart": "Dart",
    ".r": "R", ".R": "R",
    ".sql": "SQL",
    ".sh": "Shell", ".bash": "Shell", ".zsh": "Shell",
    ".ps1": "PowerShell",
    ".yaml": "YAML", ".yml": "YAML",
    ".json": "JSON",
    ".xml": "XML",
    ".md": "Markdown",
    ".toml": "TOML",
    ".tf": "Terraform",
    ".dockerfile": "Dockerfile",
}

IGNORE_DIRS = {".git", ".hg", ".svn", "node_modules", "__pycache__", ".venv", "venv",
               "env", ".tox", ".pytest_cache", "dist", "build", ".idea", ".vscode"}


class LineCounter(BaseTool):
    name = "Line Counter"
    description = "Count lines of code across a project folder, broken down by language."
    category = "code_tools"
    icon = "📊"
    tags = ["lines", "count", "stats", "loc", "cloc", "code metrics"]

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
        self.folder_entry = self.make_entry(row0, placeholder="Select a folder…")
        self.folder_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.make_button(row0, "Browse…", self._browse, accent=False, width=100).grid(row=0, column=1)

        # Options
        opts = ctk.CTkFrame(scroll, fg_color="transparent")
        opts.grid(row=1, column=0, **pad, pady=(0, 10))
        self.skip_blanks_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(opts, text="Skip blank lines", variable=self.skip_blanks_var,
                        fg_color=ACCENT, hover_color=ACCENT, checkmark_color=BG,
                        text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 16))
        self.skip_comments_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(opts, text="Skip comment lines", variable=self.skip_comments_var,
                        fg_color=ACCENT, hover_color=ACCENT, checkmark_color=BG,
                        text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left")

        btn_row = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_row.grid(row=2, column=0, **pad, pady=(0, 10))
        self.count_btn = self.make_button(btn_row, "Count Lines  →", self._count)
        self.count_btn.pack(side="left", padx=(0, 10))
        self.status_lbl = ctk.CTkLabel(btn_row, text="", text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM))
        self.status_lbl.pack(side="left")

        ctk.CTkLabel(scroll, text="Results:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=3, column=0, **pad, pady=(0, 3))
        self.out_box = self.make_textbox(scroll, height=340, readonly=True)
        self.out_box.grid(row=4, column=0, **pad, pady=(0, 6))

        self.make_button(scroll, "Copy", self._copy, accent=False, width=100).grid(
            row=5, column=0, **pad, pady=(0, 24))

        return frame

    def _browse(self):
        from tkinter import filedialog
        folder = filedialog.askdirectory(title="Select project folder")
        if folder:
            self.folder_entry.delete(0, "end")
            self.folder_entry.insert(0, folder)

    def _count(self):
        folder = self.folder_entry.get().strip()
        if not folder or not Path(folder).is_dir():
            self.status_lbl.configure(text="⚠ Select a valid folder", text_color=ERROR)
            return
        self.count_btn.configure(state="disabled", text="Counting…")
        self.status_lbl.configure(text="⟳ Scanning…", text_color=ACCENT)
        skip_blank = self.skip_blanks_var.get()
        skip_comment = self.skip_comments_var.get()
        threading.Thread(target=self._do_count, args=(folder, skip_blank, skip_comment), daemon=True).start()

    def _do_count(self, folder: str, skip_blank: bool, skip_comment: bool):
        lang_stats: dict[str, dict] = {}  # lang → {files, lines}
        total_files = 0
        errors = []

        for root, dirs, files in os.walk(folder):
            dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
            for fname in files:
                ext = Path(fname).suffix.lower()
                lang = EXT_TO_LANG.get(ext)
                if not lang:
                    continue
                fpath = Path(root) / fname
                try:
                    with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
                        raw_lines = f.readlines()
                    counted = 0
                    for line in raw_lines:
                        stripped = line.strip()
                        if skip_blank and not stripped:
                            continue
                        if skip_comment and (stripped.startswith("#") or stripped.startswith("//")
                                             or stripped.startswith("*") or stripped.startswith("/*")):
                            continue
                        counted += 1
                    if lang not in lang_stats:
                        lang_stats[lang] = {"files": 0, "lines": 0}
                    lang_stats[lang]["files"] += 1
                    lang_stats[lang]["lines"] += counted
                    total_files += 1
                except Exception as e:
                    errors.append(f"{fpath.name}: {e}")

        self.count_btn.after(0, lambda: self._show_results(lang_stats, total_files, errors))

    def _show_results(self, stats: dict, total_files: int, errors: list):
        if not stats:
            self.set_output(self.out_box, "No recognised source files found in that folder.")
            self.count_btn.configure(state="normal", text="Count Lines  →")
            self.status_lbl.configure(text="Done", text_color=SUCCESS)
            return

        total_lines = sum(v["lines"] for v in stats.values())
        sorted_langs = sorted(stats.items(), key=lambda x: x[1]["lines"], reverse=True)

        bar_width = 30
        lines = [
            f"{'Language':<20} {'Files':>6}  {'Lines':>8}  {'%':>6}  {'Bar'}",
            "─" * 72,
        ]
        for lang, data in sorted_langs:
            pct = (data["lines"] / total_lines * 100) if total_lines else 0
            bar = "█" * int(pct / 100 * bar_width)
            lines.append(f"{lang:<20} {data['files']:>6}  {data['lines']:>8}  {pct:>5.1f}%  {bar}")

        lines += [
            "─" * 72,
            f"{'TOTAL':<20} {total_files:>6}  {total_lines:>8}",
        ]
        if errors:
            lines += ["", f"⚠ {len(errors)} file(s) skipped due to read errors:"]
            lines += [f"  {e}" for e in errors[:10]]

        self.set_output(self.out_box, "\n".join(lines))
        self.count_btn.configure(state="normal", text="Count Lines  →")
        self.status_lbl.configure(text=f"✓ {total_files} files scanned", text_color=SUCCESS)

    def _copy(self):
        self.copy_to_clipboard(self.out_box, self.out_box.get("1.0", "end").rstrip())
