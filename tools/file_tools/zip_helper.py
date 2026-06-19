"""ZIP Helper — compress folders/files and extract archives."""

import os
import zipfile
import threading
from pathlib import Path
import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG3, TEXT, TEXT2, TEXT3, ACCENT, SUCCESS, ERROR, FONT_SM


class ZipHelper(BaseTool):
    name = "ZIP Helper"
    description = "Compress files/folders into a ZIP archive or extract an existing one."
    category = "file_tools"
    icon = "🗜️"
    tags = ["zip", "compress", "extract", "archive", "unzip"]

    def build(self, parent) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        tabs = ctk.CTkTabview(frame, fg_color="transparent",
                              segmented_button_fg_color="#2A2A2A",
                              segmented_button_selected_color=ACCENT,
                              segmented_button_selected_hover_color=ACCENT,
                              segmented_button_unselected_color="#2A2A2A",
                              segmented_button_unselected_hover_color="#333",
                              text_color=TEXT, text_color_disabled=TEXT2)
        tabs.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        tabs.add("Compress")
        tabs.add("Extract")

        self._build_compress(tabs.tab("Compress"))
        self._build_extract(tabs.tab("Extract"))

        return frame

    def _build_compress(self, tab):
        tab.grid_columnconfigure(0, weight=1)
        pad = {"padx": 20, "sticky": "ew"}

        # Source
        row0 = ctk.CTkFrame(tab, fg_color="transparent")
        row0.grid(row=0, column=0, pady=(14, 8), **pad)
        row0.columnconfigure(0, weight=1)
        ctk.CTkLabel(row0, text="Source folder or files:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 3))
        self.src_entry = self.make_entry(row0, placeholder="Select folder to compress…")
        self.src_entry.grid(row=1, column=0, sticky="ew", padx=(0, 10))
        self.make_button(row0, "Browse…", self._browse_src, accent=False, width=100).grid(row=1, column=1)

        # Output ZIP
        row1 = ctk.CTkFrame(tab, fg_color="transparent")
        row1.grid(row=1, column=0, pady=(0, 8), **pad)
        row1.columnconfigure(0, weight=1)
        ctk.CTkLabel(row1, text="Output ZIP file:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 3))
        self.zip_out_entry = self.make_entry(row1, placeholder="archive.zip")
        self.zip_out_entry.grid(row=1, column=0, sticky="ew", padx=(0, 10))
        self.make_button(row1, "Browse…", self._browse_zip_out, accent=False, width=100).grid(row=1, column=1)

        # Compression level
        lvl_row = ctk.CTkFrame(tab, fg_color="transparent")
        lvl_row.grid(row=2, column=0, **pad, pady=(0, 10))
        ctk.CTkLabel(lvl_row, text="Compression:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 8))
        self.comp_combo = self.make_combo(lvl_row, ["Stored (no compression)", "Fast", "Default", "Best"], width=200)
        self.comp_combo.set("Default")
        self.comp_combo.pack(side="left")

        btn_row = ctk.CTkFrame(tab, fg_color="transparent")
        btn_row.grid(row=3, column=0, **pad, pady=(0, 8))
        self.compress_btn = self.make_button(btn_row, "Create ZIP  →", self._compress)
        self.compress_btn.pack(side="left", padx=(0, 10))
        self.compress_status = ctk.CTkLabel(btn_row, text="", text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM))
        self.compress_status.pack(side="left")

        self.compress_log = self.make_textbox(tab, height=160, readonly=True)
        self.compress_log.grid(row=4, column=0, **pad, pady=(0, 16))

    def _build_extract(self, tab):
        tab.grid_columnconfigure(0, weight=1)
        pad = {"padx": 20, "sticky": "ew"}

        # ZIP file
        row0 = ctk.CTkFrame(tab, fg_color="transparent")
        row0.grid(row=0, column=0, pady=(14, 8), **pad)
        row0.columnconfigure(0, weight=1)
        ctk.CTkLabel(row0, text="ZIP file to extract:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 3))
        self.zip_in_entry = self.make_entry(row0, placeholder="Select ZIP file…")
        self.zip_in_entry.grid(row=1, column=0, sticky="ew", padx=(0, 10))
        self.make_button(row0, "Browse…", self._browse_zip_in, accent=False, width=100).grid(row=1, column=1)

        # Output folder
        row1 = ctk.CTkFrame(tab, fg_color="transparent")
        row1.grid(row=1, column=0, pady=(0, 8), **pad)
        row1.columnconfigure(0, weight=1)
        ctk.CTkLabel(row1, text="Extract to folder:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 3))
        self.extract_dir_entry = self.make_entry(row1, placeholder="Select output folder…")
        self.extract_dir_entry.grid(row=1, column=0, sticky="ew", padx=(0, 10))
        self.make_button(row1, "Browse…", self._browse_extract_dir, accent=False, width=100).grid(row=1, column=1)

        btn_row = ctk.CTkFrame(tab, fg_color="transparent")
        btn_row.grid(row=2, column=0, **pad, pady=(0, 8))
        self.make_button(btn_row, "List Contents", self._list_zip, accent=False, width=130).pack(side="left", padx=(0, 10))
        self.extract_btn = self.make_button(btn_row, "Extract  →", self._extract)
        self.extract_btn.pack(side="left", padx=(0, 10))
        self.extract_status = ctk.CTkLabel(btn_row, text="", text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM))
        self.extract_status.pack(side="left")

        self.extract_log = self.make_textbox(tab, height=200, readonly=True)
        self.extract_log.grid(row=3, column=0, **pad, pady=(0, 16))

    # ── Compress ──────────────────────────────────────────────────────────────

    def _browse_src(self):
        from tkinter import filedialog
        folder = filedialog.askdirectory(title="Select folder to compress")
        if folder:
            self.src_entry.delete(0, "end")
            self.src_entry.insert(0, folder)
            if not self.zip_out_entry.get():
                self.zip_out_entry.insert(0, str(Path(folder).parent / (Path(folder).name + ".zip")))

    def _browse_zip_out(self):
        from tkinter import filedialog
        path = filedialog.asksaveasfilename(defaultextension=".zip",
                                            filetypes=[("ZIP", "*.zip"), ("All", "*.*")],
                                            initialfile="archive.zip")
        if path:
            self.zip_out_entry.delete(0, "end")
            self.zip_out_entry.insert(0, path)

    def _compress(self):
        src = Path(self.src_entry.get().strip())
        out = self.zip_out_entry.get().strip()
        if not src.exists():
            self.compress_status.configure(text="⚠ Source not found", text_color=ERROR)
            return
        if not out:
            self.compress_status.configure(text="⚠ Set output path", text_color=ERROR)
            return
        level_map = {"Stored (no compression)": zipfile.ZIP_STORED,
                     "Fast": zipfile.ZIP_DEFLATED,
                     "Default": zipfile.ZIP_DEFLATED,
                     "Best": zipfile.ZIP_DEFLATED}
        compress_type = level_map.get(self.comp_combo.get(), zipfile.ZIP_DEFLATED)
        self.compress_btn.configure(state="disabled", text="Compressing…")
        threading.Thread(target=self._do_compress, args=(src, out, compress_type), daemon=True).start()

    def _do_compress(self, src: Path, out: str, compress_type):
        count = 0
        try:
            with zipfile.ZipFile(out, "w", compression=compress_type) as zf:
                if src.is_dir():
                    for fp in src.rglob("*"):
                        if fp.is_file():
                            zf.write(fp, fp.relative_to(src.parent))
                            count += 1
                else:
                    zf.write(src, src.name)
                    count = 1
            size = Path(out).stat().st_size
            result = f"✓ Created {out}\n{count} file(s), {size / 1024:.1f} KB"
            ok = True
        except Exception as e:
            result = f"Error: {e}"
            ok = False
        self.compress_btn.after(0, lambda: self._on_compress_done(result, ok))

    def _on_compress_done(self, text: str, ok: bool):
        self.set_output(self.compress_log, text)
        self.compress_btn.configure(state="normal", text="Create ZIP  →")
        self.compress_status.configure(text="✓ Done" if ok else "⚠ Failed", text_color=SUCCESS if ok else ERROR)

    # ── Extract ───────────────────────────────────────────────────────────────

    def _browse_zip_in(self):
        from tkinter import filedialog
        path = filedialog.askopenfilename(filetypes=[("ZIP", "*.zip"), ("All", "*.*")])
        if path:
            self.zip_in_entry.delete(0, "end")
            self.zip_in_entry.insert(0, path)

    def _browse_extract_dir(self):
        from tkinter import filedialog
        folder = filedialog.askdirectory(title="Select output folder")
        if folder:
            self.extract_dir_entry.delete(0, "end")
            self.extract_dir_entry.insert(0, folder)

    def _list_zip(self):
        path = self.zip_in_entry.get().strip()
        if not path or not Path(path).is_file():
            self.extract_status.configure(text="⚠ Select a ZIP file first", text_color=ERROR)
            return
        try:
            with zipfile.ZipFile(path, "r") as zf:
                lines = [f"{zi.filename:<60}  {zi.file_size:>10,} B" for zi in zf.infolist()]
            total = sum(zi.file_size for zi in zipfile.ZipFile(path).infolist())
            header = [f"Contents of {path}:", f"{'File':<60}  {'Size':>10}", "─" * 74]
            self.set_output(self.extract_log, "\n".join(header + lines + [f"\nTotal: {total / 1024:.1f} KB"]))
        except Exception as e:
            self.set_output(self.extract_log, f"Error reading ZIP: {e}")

    def _extract(self):
        zip_path = self.zip_in_entry.get().strip()
        out_dir = self.extract_dir_entry.get().strip()
        if not zip_path or not Path(zip_path).is_file():
            self.extract_status.configure(text="⚠ Select a ZIP file", text_color=ERROR)
            return
        if not out_dir:
            self.extract_status.configure(text="⚠ Select output folder", text_color=ERROR)
            return
        self.extract_btn.configure(state="disabled", text="Extracting…")
        threading.Thread(target=self._do_extract, args=(zip_path, out_dir), daemon=True).start()

    def _do_extract(self, zip_path: str, out_dir: str):
        try:
            with zipfile.ZipFile(zip_path, "r") as zf:
                count = len(zf.infolist())
                zf.extractall(out_dir)
            result = f"✓ Extracted {count} file(s) to:\n{out_dir}"
            ok = True
        except Exception as e:
            result = f"Error: {e}"
            ok = False
        self.extract_btn.after(0, lambda: self._on_extract_done(result, ok))

    def _on_extract_done(self, text: str, ok: bool):
        self.set_output(self.extract_log, text)
        self.extract_btn.configure(state="normal", text="Extract  →")
        self.extract_status.configure(text="✓ Done" if ok else "⚠ Failed", text_color=SUCCESS if ok else ERROR)
