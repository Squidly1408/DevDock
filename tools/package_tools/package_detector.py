"""Package Detector — list all installed Python packages with versions and metadata."""

import sys
import subprocess
import threading
import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG3, BG4, TEXT, TEXT2, TEXT3, ACCENT, SUCCESS, ERROR, FONT_SM


class PackageDetector(BaseTool):
    name = "Package Detector"
    description = "List all installed Python packages, search them, and view package details."
    category = "package_tools"
    icon = "🔍"
    tags = ["packages", "installed", "pip", "python", "dependencies", "list"]

    def build(self, parent) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        scroll = ctk.CTkScrollableFrame(frame, fg_color="transparent", scrollbar_button_color=BG3)
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.columnconfigure(0, weight=1)
        pad = {"padx": 24, "sticky": "ew"}

        # Python env info
        info_frame = ctk.CTkFrame(scroll, fg_color=BG3, corner_radius=10)
        info_frame.grid(row=0, column=0, **pad, pady=(18, 10))
        ctk.CTkLabel(info_frame, text=f"Python: {sys.version.split()[0]}  |  Executable: {sys.executable}",
                     text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(padx=16, pady=8)

        # Buttons
        btn_row = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_row.grid(row=1, column=0, **pad, pady=(0, 8))
        self.list_btn = self.make_button(btn_row, "List All Packages  →", self._list_packages)
        self.list_btn.pack(side="left", padx=(0, 10))
        self.status_lbl = ctk.CTkLabel(btn_row, text="", text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM))
        self.status_lbl.pack(side="left")

        # Search
        search_row = ctk.CTkFrame(scroll, fg_color="transparent")
        search_row.grid(row=2, column=0, **pad, pady=(0, 8))
        search_row.columnconfigure(0, weight=1)
        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", self._filter)
        search_entry = self.make_entry(search_row, placeholder="Filter packages…")
        search_entry.configure(textvariable=self.search_var)
        search_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.make_button(search_row, "Show Details", self._show_details, accent=False, width=120).grid(row=0, column=1)

        # Package list
        ctk.CTkLabel(scroll, text="Installed packages:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=3, column=0, **pad, pady=(0, 3))
        self.pkg_box = self.make_textbox(scroll, height=260, readonly=True)
        self.pkg_box.grid(row=4, column=0, **pad, pady=(0, 10))

        # Details
        ctk.CTkLabel(scroll, text="Package details:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=5, column=0, **pad, pady=(0, 3))
        self.detail_box = self.make_textbox(scroll, height=140, readonly=True)
        self.detail_box.grid(row=6, column=0, **pad, pady=(0, 6))

        btns = ctk.CTkFrame(scroll, fg_color="transparent")
        btns.grid(row=7, column=0, **pad, pady=(0, 24))
        self.make_button(btns, "Copy List", self._copy, accent=False, width=110).pack(side="left", padx=(0, 8))
        self.make_button(btns, "Export requirements.txt", self._export, accent=False, width=200).pack(side="left")

        self._all_packages: list[str] = []
        return frame

    def _list_packages(self):
        self.list_btn.configure(state="disabled", text="Loading…")
        self.status_lbl.configure(text="⟳ Running pip list…", text_color=ACCENT)
        threading.Thread(target=self._do_list, daemon=True).start()

    def _do_list(self):
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pip", "list", "--format=columns"],
                capture_output=True, text=True, timeout=30
            )
            lines = result.stdout.strip().splitlines()
        except Exception as e:
            lines = [f"Error: {e}"]
        self.list_btn.after(0, lambda: self._on_list(lines))

    def _on_list(self, lines: list[str]):
        self._all_packages = lines
        self.set_output(self.pkg_box, "\n".join(lines))
        count = max(0, len(lines) - 2)  # subtract header rows
        self.list_btn.configure(state="normal", text="List All Packages  →")
        self.status_lbl.configure(text=f"✓ {count} package(s)", text_color=SUCCESS)

    def _filter(self, *_):
        q = self.search_var.get().strip().lower()
        if not self._all_packages:
            return
        if not q:
            self.set_output(self.pkg_box, "\n".join(self._all_packages))
            return
        filtered = [l for l in self._all_packages if q in l.lower()]
        self.set_output(self.pkg_box, "\n".join(filtered))

    def _show_details(self):
        # Get the package name from search bar or prompt
        q = self.search_var.get().strip()
        if not q:
            self.set_output(self.detail_box, "⚠ Type a package name in the search box first.")
            return
        threading.Thread(target=self._do_details, args=(q,), daemon=True).start()

    def _do_details(self, pkg: str):
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pip", "show", pkg],
                capture_output=True, text=True, timeout=15
            )
            output = result.stdout.strip() or result.stderr.strip() or f"Package '{pkg}' not found."
        except Exception as e:
            output = f"Error: {e}"
        self.pkg_box.after(0, lambda: self.set_output(self.detail_box, output))

    def _copy(self):
        self.copy_to_clipboard(self.pkg_box, self.pkg_box.get("1.0", "end").rstrip())

    def _export(self):
        from tkinter import filedialog
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pip", "freeze"],
                capture_output=True, text=True, timeout=30
            )
            text = result.stdout
        except Exception as e:
            text = f"# Error generating freeze: {e}"
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text", "*.txt"), ("All", "*.*")],
            initialfile="requirements.txt",
        )
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
            self.status_lbl.configure(text=f"✓ Saved to {path}", text_color=SUCCESS)
