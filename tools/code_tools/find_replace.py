"""Find & Replace — search and replace text across multiple files in a folder."""

import os
import re
import threading
from pathlib import Path
import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG3, TEXT, TEXT2, TEXT3, ACCENT, SUCCESS, ERROR, WARNING, FONT_SM


class FindReplace(BaseTool):
    name = "Find & Replace"
    description = "Search and replace text across files in a folder, with preview before applying."
    category = "code_tools"
    icon = "🔎"
    tags = ["find", "replace", "search", "bulk", "refactor", "files"]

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
        self.folder_entry = self.make_entry(row0, placeholder="Select a folder…")
        self.folder_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.make_button(row0, "Browse…", self._browse, accent=False, width=100).grid(row=0, column=1)

        # File pattern
        row1 = ctk.CTkFrame(scroll, fg_color="transparent")
        row1.grid(row=1, column=0, pady=(0, 8), **pad)
        row1.columnconfigure(1, weight=1)
        ctk.CTkLabel(row1, text="File pattern:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).grid(row=0, column=0, padx=(0, 10))
        self.pattern_entry = self.make_entry(row1, placeholder="e.g. *.py  *.txt  *  (leave blank for all text files)")
        self.pattern_entry.insert(0, "*.py")
        self.pattern_entry.grid(row=0, column=1, sticky="ew")

        # Find / Replace
        row2 = ctk.CTkFrame(scroll, fg_color="transparent")
        row2.grid(row=2, column=0, pady=(0, 8), **pad)
        row2.columnconfigure(1, weight=1)
        ctk.CTkLabel(row2, text="Find:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM), width=80).grid(row=0, column=0, padx=(0, 10))
        self.find_entry = self.make_entry(row2, placeholder="Text or regex pattern to search for")
        self.find_entry.grid(row=0, column=1, sticky="ew")

        row3 = ctk.CTkFrame(scroll, fg_color="transparent")
        row3.grid(row=3, column=0, pady=(0, 8), **pad)
        row3.columnconfigure(1, weight=1)
        ctk.CTkLabel(row3, text="Replace:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM), width=80).grid(row=0, column=0, padx=(0, 10))
        self.replace_entry = self.make_entry(row3, placeholder="Replacement text (leave blank to delete matches)")
        self.replace_entry.grid(row=0, column=1, sticky="ew")

        # Options
        opts = ctk.CTkFrame(scroll, fg_color="transparent")
        opts.grid(row=4, column=0, **pad, pady=(0, 10))
        self.regex_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(opts, text="Use regex", variable=self.regex_var,
                        fg_color=ACCENT, hover_color=ACCENT, checkmark_color=BG,
                        text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 16))
        self.case_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(opts, text="Case sensitive", variable=self.case_var,
                        fg_color=ACCENT, hover_color=ACCENT, checkmark_color=BG,
                        text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left")

        # Buttons
        btn_row = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_row.grid(row=5, column=0, **pad, pady=(0, 10))
        self.preview_btn = self.make_button(btn_row, "Preview Changes", self._preview, accent=False)
        self.preview_btn.pack(side="left", padx=(0, 10))
        self.apply_btn = self.make_button(btn_row, "Apply Changes  ⚠", self._apply)
        self.apply_btn.pack(side="left", padx=(0, 10))
        self.status_lbl = ctk.CTkLabel(btn_row, text="", text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM))
        self.status_lbl.pack(side="left")

        ctk.CTkLabel(scroll, text="Preview:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=6, column=0, **pad, pady=(0, 3))
        self.out_box = self.make_textbox(scroll, height=300, readonly=True)
        self.out_box.grid(row=7, column=0, **pad, pady=(0, 24))

        self._pending_changes: list[tuple] = []  # [(fpath, new_content)]

        return frame

    def _browse(self):
        from tkinter import filedialog
        folder = filedialog.askdirectory(title="Select folder")
        if folder:
            self.folder_entry.delete(0, "end")
            self.folder_entry.insert(0, folder)

    def _get_files(self) -> list[Path]:
        folder = Path(self.folder_entry.get().strip())
        pattern = self.pattern_entry.get().strip() or "*"
        if not folder.is_dir():
            return []
        return list(folder.rglob(pattern))

    def _make_regex(self):
        find = self.find_entry.get()
        flags = 0 if self.case_var.get() else re.IGNORECASE
        if self.regex_var.get():
            return re.compile(find, flags)
        return re.compile(re.escape(find), flags)

    def _preview(self):
        find_text = self.find_entry.get()
        if not find_text:
            self.status_lbl.configure(text="⚠ Enter a search term", text_color=ERROR)
            return
        folder = self.folder_entry.get().strip()
        if not folder or not Path(folder).is_dir():
            self.status_lbl.configure(text="⚠ Select a valid folder", text_color=ERROR)
            return
        try:
            compiled = self._make_regex()
        except re.error as e:
            self.status_lbl.configure(text=f"⚠ Regex error: {e}", text_color=ERROR)
            return
        replace = self.replace_entry.get()
        files = self._get_files()
        preview_lines = []
        self._pending_changes = []
        match_count = 0
        for fp in files:
            if fp.is_dir():
                continue
            try:
                content = fp.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                continue
            if not compiled.search(content):
                continue
            new_content = compiled.sub(replace, content)
            self._pending_changes.append((fp, new_content))
            lines = content.splitlines()
            for i, line in enumerate(lines, 1):
                if compiled.search(line):
                    preview_lines.append(f"─── {fp} : line {i}")
                    preview_lines.append(f"  - {line.rstrip()}")
                    preview_lines.append(f"  + {compiled.sub(replace, line).rstrip()}")
                    match_count += 1
                    if match_count >= 100:
                        break
            if match_count >= 100:
                preview_lines.append("…(limited to 100 matches in preview)")
                break
        if preview_lines:
            self.set_output(self.out_box, "\n".join(preview_lines))
            self.status_lbl.configure(text=f"{match_count} match(es) in {len(self._pending_changes)} file(s)", text_color=WARNING)
        else:
            self.set_output(self.out_box, "No matches found.")
            self.status_lbl.configure(text="No matches", text_color=TEXT3)

    def _apply(self):
        if not self._pending_changes:
            self._preview()
            if not self._pending_changes:
                return
        count = 0
        for fp, new_content in self._pending_changes:
            try:
                fp.write_text(new_content, encoding="utf-8")
                count += 1
            except Exception as e:
                pass
        self._pending_changes = []
        self.status_lbl.configure(text=f"✓ Applied changes to {count} file(s)", text_color=SUCCESS)
        self.set_output(self.out_box, f"✓ Changes applied to {count} file(s).")
