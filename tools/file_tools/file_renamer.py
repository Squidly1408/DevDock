"""File Renamer — bulk-rename files with pattern substitution and preview."""

import os
import re
from pathlib import Path
import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG3, TEXT, TEXT2, TEXT3, ACCENT, SUCCESS, ERROR, WARNING, FONT_SM


class FileRenamer(BaseTool):
    name = "File Renamer"
    description = "Bulk rename files in a folder using patterns, numbering, or text replacement."
    category = "file_tools"
    icon = "✏️"
    tags = ["rename", "bulk", "files", "pattern", "batch", "name"]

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
        self.folder_entry = self.make_entry(row0, placeholder="Select folder containing files to rename…")
        self.folder_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.make_button(row0, "Browse…", self._browse, accent=False, width=100).grid(row=0, column=1)

        # Mode
        ctk.CTkLabel(scroll, text="Rename mode:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=1, column=0, **pad, pady=(0, 3))
        self.mode_var = ctk.StringVar(value="Find & Replace")
        modes = ctk.CTkFrame(scroll, fg_color="transparent")
        modes.grid(row=2, column=0, **pad, pady=(0, 8))
        for m in ["Find & Replace", "Add prefix", "Add suffix", "Number files", "Change case"]:
            ctk.CTkRadioButton(modes, text=m, variable=self.mode_var, value=m,
                               fg_color=ACCENT, hover_color=ACCENT,
                               text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM),
                               command=self._on_mode_change).pack(side="left", padx=(0, 12))

        # Options frame (changes per mode)
        self.opts_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        self.opts_frame.grid(row=3, column=0, **pad, pady=(0, 10))
        self.opts_frame.columnconfigure(1, weight=1)
        self._build_find_replace()

        # File type filter
        ftype_row = ctk.CTkFrame(scroll, fg_color="transparent")
        ftype_row.grid(row=4, column=0, **pad, pady=(0, 10))
        ctk.CTkLabel(ftype_row, text="File types:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 8))
        self.ftype_entry = self.make_entry(ftype_row, placeholder="e.g. .jpg .png  (blank = all)", width=220)
        self.ftype_entry.pack(side="left")

        btn_row = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_row.grid(row=5, column=0, **pad, pady=(0, 10))
        self.preview_btn = self.make_button(btn_row, "Preview", self._preview, accent=False, width=100)
        self.preview_btn.pack(side="left", padx=(0, 10))
        self.apply_btn = self.make_button(btn_row, "Apply Renames  ⚠", self._apply, width=160)
        self.apply_btn.pack(side="left", padx=(0, 10))
        self.status_lbl = ctk.CTkLabel(btn_row, text="", text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM))
        self.status_lbl.pack(side="left")

        ctk.CTkLabel(scroll, text="Preview  (old → new):", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=6, column=0, **pad, pady=(0, 3))
        self.out_box = self.make_textbox(scroll, height=280, readonly=True)
        self.out_box.grid(row=7, column=0, **pad, pady=(0, 24))

        self._pending: list[tuple[Path, Path]] = []
        return frame

    def _build_find_replace(self):
        for w in self.opts_frame.winfo_children():
            w.destroy()
        self.opts_frame.columnconfigure(1, weight=1)
        ctk.CTkLabel(self.opts_frame, text="Find:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM), width=80).grid(row=0, column=0, padx=(0, 8), pady=(0, 4))
        self.find_entry = self.make_entry(self.opts_frame, placeholder="Text or regex to find")
        self.find_entry.grid(row=0, column=1, sticky="ew", pady=(0, 4))
        ctk.CTkLabel(self.opts_frame, text="Replace:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM), width=80).grid(row=1, column=0, padx=(0, 8))
        self.replace_entry = self.make_entry(self.opts_frame, placeholder="Replacement (blank = delete)")
        self.replace_entry.grid(row=1, column=1, sticky="ew")
        self.regex_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(self.opts_frame, text="Use regex", variable=self.regex_var,
                        fg_color=ACCENT, hover_color=ACCENT, checkmark_color=BG,
                        text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).grid(row=2, column=1, sticky="w", pady=(4, 0))

    def _on_mode_change(self):
        mode = self.mode_var.get()
        for w in self.opts_frame.winfo_children():
            w.destroy()
        self.opts_frame.columnconfigure(1, weight=1)
        if mode == "Find & Replace":
            self._build_find_replace()
        elif mode == "Add prefix":
            ctk.CTkLabel(self.opts_frame, text="Prefix:", text_color=TEXT2,
                         font=ctk.CTkFont(size=FONT_SM), width=80).grid(row=0, column=0, padx=(0, 8))
            self.prefix_entry = self.make_entry(self.opts_frame, placeholder="e.g. 2024_")
            self.prefix_entry.grid(row=0, column=1, sticky="ew")
        elif mode == "Add suffix":
            ctk.CTkLabel(self.opts_frame, text="Suffix:", text_color=TEXT2,
                         font=ctk.CTkFont(size=FONT_SM), width=80).grid(row=0, column=0, padx=(0, 8))
            self.suffix_entry = self.make_entry(self.opts_frame, placeholder="e.g. _backup")
            self.suffix_entry.grid(row=0, column=1, sticky="ew")
        elif mode == "Number files":
            ctk.CTkLabel(self.opts_frame, text="Start number:", text_color=TEXT2,
                         font=ctk.CTkFont(size=FONT_SM), width=100).grid(row=0, column=0, padx=(0, 8))
            self.num_start = self.make_entry(self.opts_frame, placeholder="1", width=90)
            self.num_start.insert(0, "1")
            self.num_start.grid(row=0, column=1, sticky="w")
            ctk.CTkLabel(self.opts_frame, text="Pad zeros:", text_color=TEXT2,
                         font=ctk.CTkFont(size=FONT_SM), width=100).grid(row=1, column=0, padx=(0, 8), pady=(4, 0))
            self.num_pad = self.make_entry(self.opts_frame, placeholder="3", width=90)
            self.num_pad.insert(0, "3")
            self.num_pad.grid(row=1, column=1, sticky="w", pady=(4, 0))
        elif mode == "Change case":
            ctk.CTkLabel(self.opts_frame, text="Case:", text_color=TEXT2,
                         font=ctk.CTkFont(size=FONT_SM), width=80).grid(row=0, column=0, padx=(0, 8))
            self.case_combo = self.make_combo(self.opts_frame,
                                              ["lowercase", "UPPERCASE", "Title Case", "snake_case", "kebab-case"], width=180)
            self.case_combo.set("lowercase")
            self.case_combo.grid(row=0, column=1, sticky="w")

    def _browse(self):
        from tkinter import filedialog
        folder = filedialog.askdirectory(title="Select folder")
        if folder:
            self.folder_entry.delete(0, "end")
            self.folder_entry.insert(0, folder)

    def _get_files(self) -> list[Path]:
        folder = Path(self.folder_entry.get().strip())
        if not folder.is_dir():
            return []
        ftype_raw = self.ftype_entry.get().strip()
        ftypes = set(ftype_raw.split()) if ftype_raw else None
        files = sorted(p for p in folder.iterdir() if p.is_file())
        if ftypes:
            files = [f for f in files if f.suffix.lower() in ftypes]
        return files

    def _new_name(self, path: Path, idx: int) -> str:
        stem, ext = path.stem, path.suffix
        mode = self.mode_var.get()
        if mode == "Find & Replace":
            find = getattr(self, "find_entry", None) and self.find_entry.get()
            replace = getattr(self, "replace_entry", None) and self.replace_entry.get() or ""
            use_regex = getattr(self, "regex_var", None) and self.regex_var.get()
            if not find:
                return path.name
            if use_regex:
                new_stem = re.sub(find, replace, stem)
            else:
                new_stem = stem.replace(find, replace)
            return new_stem + ext
        if mode == "Add prefix":
            prefix = getattr(self, "prefix_entry", None) and self.prefix_entry.get() or ""
            return prefix + path.name
        if mode == "Add suffix":
            suffix = getattr(self, "suffix_entry", None) and self.suffix_entry.get() or ""
            return stem + suffix + ext
        if mode == "Number files":
            start = int(getattr(self, "num_start", None) and self.num_start.get() or 1)
            pad = int(getattr(self, "num_pad", None) and self.num_pad.get() or 3)
            n = str(start + idx).zfill(pad)
            return f"{n}_{path.name}"
        if mode == "Change case":
            case = getattr(self, "case_combo", None) and self.case_combo.get() or "lowercase"
            if case == "lowercase":
                return path.name.lower()
            if case == "UPPERCASE":
                return path.name.upper()
            if case == "Title Case":
                return stem.title() + ext
            if case == "snake_case":
                new = re.sub(r"[\s\-]+", "_", stem.lower()) + ext
                return new
            if case == "kebab-case":
                new = re.sub(r"[\s_]+", "-", stem.lower()) + ext
                return new
        return path.name

    def _preview(self):
        files = self._get_files()
        if not files:
            self.status_lbl.configure(text="⚠ No files found", text_color=ERROR)
            return
        self._pending = []
        lines = [f"{'Original':<50}  →  New name"]
        lines.append("─" * 80)
        for i, f in enumerate(files):
            new_name = self._new_name(f, i)
            new_path = f.parent / new_name
            if new_name != f.name:
                self._pending.append((f, new_path))
                lines.append(f"{f.name:<50}  →  {new_name}")
        if not self._pending:
            lines.append("No changes — all files already match the rename rule.")
        self.set_output(self.out_box, "\n".join(lines))
        self.status_lbl.configure(text=f"{len(self._pending)} file(s) will be renamed", text_color=WARNING)

    def _apply(self):
        if not self._pending:
            self._preview()
            if not self._pending:
                return
        count = 0
        for old, new in self._pending:
            try:
                old.rename(new)
                count += 1
            except Exception:
                pass
        self._pending = []
        self.status_lbl.configure(text=f"✓ Renamed {count} file(s)", text_color=SUCCESS)
        self.set_output(self.out_box, f"✓ Renamed {count} file(s).")
