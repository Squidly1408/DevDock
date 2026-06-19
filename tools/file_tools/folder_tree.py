"""Folder Tree Visualiser — display a tree view of any directory."""

import os
from pathlib import Path
import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG3, TEXT, TEXT2, TEXT3, ACCENT, SUCCESS, ERROR, FONT_SM

IGNORE_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv", "env",
               ".tox", ".pytest_cache", "dist", "build", ".idea", ".vscode"}


def _build_tree(path: Path, prefix: str = "", max_depth: int = 3, depth: int = 0,
                show_hidden: bool = False, stats: list = None) -> list[str]:
    if stats is None:
        stats = [0, 0]  # [dirs, files]
    if depth > max_depth:
        return ["    " * (depth) + "…"]

    lines = []
    try:
        entries = sorted(path.iterdir(), key=lambda p: (p.is_file(), p.name.lower()))
    except PermissionError:
        return [prefix + "  [Permission denied]"]

    entries = [e for e in entries if show_hidden or not e.name.startswith(".")]
    entries = [e for e in entries if not (e.is_dir() and e.name in IGNORE_DIRS)]

    for i, entry in enumerate(entries):
        is_last = i == len(entries) - 1
        connector = "└── " if is_last else "├── "
        ext_prefix = "    " if is_last else "│   "

        if entry.is_dir():
            stats[0] += 1
            lines.append(prefix + connector + f"📁 {entry.name}/")
            lines.extend(_build_tree(entry, prefix + ext_prefix, max_depth, depth + 1, show_hidden, stats))
        else:
            stats[1] += 1
            size = entry.stat().st_size
            size_str = _format_size(size)
            lines.append(prefix + connector + f"📄 {entry.name}  ({size_str})")
    return lines


def _format_size(size: int) -> str:
    if size < 1024:
        return f"{size} B"
    if size < 1024 * 1024:
        return f"{size / 1024:.1f} KB"
    if size < 1024 ** 3:
        return f"{size / 1024 / 1024:.1f} MB"
    return f"{size / 1024 / 1024 / 1024:.1f} GB"


class FolderTree(BaseTool):
    name = "Folder Tree"
    description = "Visualise a directory tree with file sizes. Export as text."
    category = "file_tools"
    icon = "🌲"
    tags = ["folder", "tree", "directory", "structure", "visualise", "explore"]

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
        self.folder_entry = self.make_entry(row0, placeholder="Select folder to visualise…")
        self.folder_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.make_button(row0, "Browse…", self._browse, accent=False, width=100).grid(row=0, column=1)

        # Options
        opts = ctk.CTkFrame(scroll, fg_color="transparent")
        opts.grid(row=1, column=0, **pad, pady=(0, 10))
        ctk.CTkLabel(opts, text="Max depth:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 8))
        self.depth_combo = self.make_combo(opts, ["1", "2", "3", "4", "5", "unlimited"], width=120)
        self.depth_combo.set("3")
        self.depth_combo.pack(side="left", padx=(0, 16))
        self.hidden_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(opts, text="Show hidden files", variable=self.hidden_var,
                        fg_color=ACCENT, hover_color=ACCENT, checkmark_color=BG,
                        text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left")

        btn_row = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_row.grid(row=2, column=0, **pad, pady=(0, 10))
        self.make_button(btn_row, "Generate Tree  →", self._generate).pack(side="left", padx=(0, 10))
        self.status_lbl = ctk.CTkLabel(btn_row, text="", text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM))
        self.status_lbl.pack(side="left")

        ctk.CTkLabel(scroll, text="Tree:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=3, column=0, **pad, pady=(0, 3))
        self.out_box = self.make_textbox(scroll, height=380, readonly=True)
        self.out_box.grid(row=4, column=0, **pad, pady=(0, 6))

        btns = ctk.CTkFrame(scroll, fg_color="transparent")
        btns.grid(row=5, column=0, **pad, pady=(0, 24))
        self.make_button(btns, "Copy", self._copy, accent=False, width=100).pack(side="left", padx=(0, 8))
        self.make_button(btns, "Save as tree.txt", self._save, accent=False, width=160).pack(side="left")

        return frame

    def _browse(self):
        from tkinter import filedialog
        folder = filedialog.askdirectory(title="Select folder to visualise")
        if folder:
            self.folder_entry.delete(0, "end")
            self.folder_entry.insert(0, folder)

    def _generate(self):
        folder = self.folder_entry.get().strip()
        if not folder or not Path(folder).is_dir():
            self.status_lbl.configure(text="⚠ Select a valid folder", text_color=ERROR)
            return
        depth_raw = self.depth_combo.get()
        max_depth = 999 if depth_raw == "unlimited" else int(depth_raw)
        show_hidden = self.hidden_var.get()
        path = Path(folder)
        stats = [0, 0]
        lines = [f"📁 {path.name}/"]
        lines.extend(_build_tree(path, "", max_depth, 0, show_hidden, stats))
        lines.append("")
        lines.append(f"{stats[0]} director{'ies' if stats[0] != 1 else 'y'},  {stats[1]} file(s)")
        self.set_output(self.out_box, "\n".join(lines))
        self.status_lbl.configure(text=f"✓ {stats[0]} dirs, {stats[1]} files", text_color=SUCCESS)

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
            initialfile="tree.txt",
        )
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
