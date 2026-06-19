"""Duplicate File Finder — find duplicate files by MD5 hash."""

import os
import hashlib
import threading
from pathlib import Path
import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG3, TEXT, TEXT2, TEXT3, ACCENT, SUCCESS, ERROR, WARNING, FONT_SM


def _file_hash(path: Path, chunk_size: int = 65536) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        while chunk := f.read(chunk_size):
            h.update(chunk)
    return h.hexdigest()


class DuplicateFinder(BaseTool):
    name = "Duplicate Finder"
    description = "Find duplicate files in a folder by content hash."
    category = "file_tools"
    icon = "🔁"
    tags = ["duplicate", "files", "hash", "md5", "clean", "storage"]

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
        self.folder_entry = self.make_entry(row0, placeholder="Select folder to scan for duplicates…")
        self.folder_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.make_button(row0, "Browse…", self._browse, accent=False, width=100).grid(row=0, column=1)

        # Options
        opts = ctk.CTkFrame(scroll, fg_color="transparent")
        opts.grid(row=1, column=0, **pad, pady=(0, 10))
        self.recursive_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(opts, text="Recursive (include subdirectories)", variable=self.recursive_var,
                        fg_color=ACCENT, hover_color=ACCENT, checkmark_color=BG,
                        text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 16))

        ctk.CTkLabel(opts, text="Min file size (KB):", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 8))
        self.min_size_entry = self.make_entry(opts, placeholder="0", width=80)
        self.min_size_entry.insert(0, "1")
        self.min_size_entry.pack(side="left")

        btn_row = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_row.grid(row=2, column=0, **pad, pady=(0, 10))
        self.scan_btn = self.make_button(btn_row, "Find Duplicates  →", self._scan)
        self.scan_btn.pack(side="left", padx=(0, 10))
        self.status_lbl = ctk.CTkLabel(btn_row, text="", text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM))
        self.status_lbl.pack(side="left")

        ctk.CTkLabel(scroll, text="Results:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=3, column=0, **pad, pady=(0, 3))
        self.out_box = self.make_textbox(scroll, height=360, readonly=True)
        self.out_box.grid(row=4, column=0, **pad, pady=(0, 6))

        self.make_button(scroll, "Copy Results", self._copy, accent=False, width=130).grid(
            row=5, column=0, **pad, pady=(0, 24))

        return frame

    def _browse(self):
        from tkinter import filedialog
        folder = filedialog.askdirectory(title="Select folder to scan")
        if folder:
            self.folder_entry.delete(0, "end")
            self.folder_entry.insert(0, folder)

    def _scan(self):
        folder = self.folder_entry.get().strip()
        if not folder or not Path(folder).is_dir():
            self.status_lbl.configure(text="⚠ Select a valid folder", text_color=ERROR)
            return
        self.scan_btn.configure(state="disabled", text="Scanning…")
        self.status_lbl.configure(text="⟳ Hashing files…", text_color=ACCENT)
        recursive = self.recursive_var.get()
        try:
            min_kb = float(self.min_size_entry.get() or 1)
        except ValueError:
            min_kb = 1
        threading.Thread(target=self._do_scan, args=(folder, recursive, min_kb), daemon=True).start()

    def _do_scan(self, folder: str, recursive: bool, min_kb: float):
        base = Path(folder)
        all_files = list(base.rglob("*") if recursive else base.iterdir())
        all_files = [f for f in all_files if f.is_file() and f.stat().st_size >= min_kb * 1024]

        hash_map: dict[str, list[Path]] = {}
        for fp in all_files:
            try:
                h = _file_hash(fp)
                hash_map.setdefault(h, []).append(fp)
            except Exception:
                pass

        duplicates = {h: paths for h, paths in hash_map.items() if len(paths) > 1}
        self.scan_btn.after(0, lambda: self._show_results(duplicates, len(all_files)))

    def _show_results(self, duplicates: dict, total: int):
        if not duplicates:
            self.set_output(self.out_box, f"✓ No duplicates found among {total:,} file(s).")
            self.scan_btn.configure(state="normal", text="Find Duplicates  →")
            self.status_lbl.configure(text="No duplicates", text_color=SUCCESS)
            return

        lines = []
        wasted = 0
        for h, paths in sorted(duplicates.items()):
            size = paths[0].stat().st_size
            wasted += size * (len(paths) - 1)
            lines.append(f"── {len(paths)} copies  ({size:,} bytes each)  [hash: {h[:12]}…]")
            for p in paths:
                lines.append(f"   {p}")
            lines.append("")

        summary = [
            f"Found {len(duplicates)} duplicate group(s) across {total:,} file(s).",
            f"Wasted space: {wasted / 1024 / 1024:.1f} MB  ({wasted:,} bytes)",
            "─" * 60,
            "",
        ]
        self.set_output(self.out_box, "\n".join(summary + lines))
        self.scan_btn.configure(state="normal", text="Find Duplicates  →")
        self.status_lbl.configure(
            text=f"⚠ {len(duplicates)} duplicate group(s) — {wasted / 1024 / 1024:.1f} MB wasted", text_color=WARNING)

    def _copy(self):
        self.copy_to_clipboard(self.out_box, self.out_box.get("1.0", "end").rstrip())
