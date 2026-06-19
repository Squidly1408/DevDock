"""Template Manager — browse and download starter project templates."""

import shutil
from pathlib import Path
import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG2, BG3, BG4, TEXT, TEXT2, TEXT3, ACCENT, ACCENT2, SUCCESS, ERROR, FONT_SM, FONT_BASE

# Path to built-in templates bundled with DevDock
TEMPLATES_ROOT = Path(__file__).parent.parent.parent / "templates"


TEMPLATE_META = {
    "python_cli": {
        "name": "Python CLI App",
        "icon": "🐍",
        "desc": "A command-line app with argparse, logging, and a clean entry point.",
        "stack": "Python, argparse, logging",
    },
    "flask_app": {
        "name": "Flask Web App",
        "icon": "🌶️",
        "desc": "A minimal Flask application with blueprints, templates, and static files.",
        "stack": "Python, Flask, Jinja2",
    },
    "fastapi_app": {
        "name": "FastAPI App",
        "icon": "⚡",
        "desc": "A REST API with FastAPI, Pydantic models, and async endpoints.",
        "stack": "Python, FastAPI, Pydantic, Uvicorn",
    },
    "discord_bot": {
        "name": "Discord Bot",
        "icon": "🤖",
        "desc": "A Discord bot with slash commands using discord.py.",
        "stack": "Python, discord.py",
    },
    "automation_script": {
        "name": "Automation Script",
        "icon": "⚙️",
        "desc": "A file automation script with scheduling and logging.",
        "stack": "Python, schedule, pathlib",
    },
}


class TemplateManager(BaseTool):
    name = "Template Manager"
    description = "Browse and copy starter project templates to your chosen output folder."
    category = "templates"
    icon = "🗂️"
    tags = ["template", "scaffold", "starter", "boilerplate", "project", "flask", "fastapi", "react"]

    def build(self, parent) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        scroll = ctk.CTkScrollableFrame(frame, fg_color="transparent", scrollbar_button_color=BG3)
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.columnconfigure(0, weight=1)
        pad = {"padx": 24, "sticky": "ew"}

        ctk.CTkLabel(scroll, text="Built-in starter templates:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=0, column=0, **pad, pady=(18, 8))

        # Template cards
        card_grid = ctk.CTkFrame(scroll, fg_color="transparent")
        card_grid.grid(row=1, column=0, **pad, pady=(0, 16))
        for i in range(3):
            card_grid.columnconfigure(i, weight=1)

        for idx, (key, meta) in enumerate(TEMPLATE_META.items()):
            col = idx % 3
            row = idx // 3
            self._make_template_card(card_grid, key, meta, row, col)

        ctk.CTkFrame(scroll, fg_color="#333", height=1).grid(row=2, column=0, **pad, pady=(0, 16))

        # Output folder
        ctk.CTkLabel(scroll, text="Copy selected template to:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=3, column=0, **pad, pady=(0, 4))
        row4 = ctk.CTkFrame(scroll, fg_color="transparent")
        row4.grid(row=4, column=0, **pad, pady=(0, 10))
        row4.columnconfigure(0, weight=1)
        self.out_folder = self.make_entry(row4, placeholder="Select destination folder…")
        self.out_folder.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.make_button(row4, "Browse…", self._browse, accent=False, width=100).grid(row=0, column=1)

        # Selected template display
        self.selected_label = ctk.CTkLabel(scroll, text="No template selected.",
                                            text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM))
        self.selected_label.grid(row=5, column=0, **pad, pady=(0, 8))

        btn_row = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_row.grid(row=6, column=0, **pad, pady=(0, 10))
        self.copy_btn = self.make_button(btn_row, "Copy Template to Folder  →", self._copy_template)
        self.copy_btn.pack(side="left", padx=(0, 10))
        self.status_lbl = ctk.CTkLabel(btn_row, text="", text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM))
        self.status_lbl.pack(side="left")

        ctk.CTkLabel(scroll, text="Template preview:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=7, column=0, **pad, pady=(0, 3))
        self.preview_box = self.make_textbox(scroll, height=280, readonly=True)
        self.preview_box.grid(row=8, column=0, **pad, pady=(0, 24))

        self._selected_key: str | None = None
        return frame

    def _make_template_card(self, parent, key: str, meta: dict, row: int, col: int):
        card = ctk.CTkFrame(parent, fg_color=BG3, corner_radius=10, cursor="hand2")
        card.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
        ctk.CTkLabel(card, text=meta["icon"], font=ctk.CTkFont(size=26)).pack(pady=(14, 4))
        ctk.CTkLabel(card, text=meta["name"], font=ctk.CTkFont(size=FONT_BASE, weight="bold"),
                     text_color=TEXT).pack()
        ctk.CTkLabel(card, text=meta["desc"], font=ctk.CTkFont(size=FONT_SM), text_color=TEXT2,
                     wraplength=180, justify="center").pack(padx=10, pady=(4, 2))
        ctk.CTkLabel(card, text=meta["stack"], font=ctk.CTkFont(size=10), text_color=ACCENT).pack(pady=(0, 10))
        select_btn = ctk.CTkButton(
            card, text="Select", height=28, font=ctk.CTkFont(size=FONT_SM),
            fg_color=ACCENT2, hover_color=ACCENT, text_color=BG, corner_radius=6,
            command=lambda k=key: self._select_template(k),
        )
        select_btn.pack(pady=(0, 10))

    def _select_template(self, key: str):
        self._selected_key = key
        meta = TEMPLATE_META[key]
        self.selected_label.configure(text=f"Selected: {meta['icon']} {meta['name']}", text_color=ACCENT)
        # Preview file list
        tdir = TEMPLATES_ROOT / key
        if tdir.exists():
            files = list(tdir.rglob("*"))
            lines = [f"Template: {meta['name']}", f"Stack: {meta['stack']}", ""]
            for f in sorted(files):
                if f.is_file():
                    rel = f.relative_to(tdir)
                    try:
                        content = f.read_text(encoding="utf-8", errors="ignore")
                        lines.append(f"── {rel}")
                        lines.append(content[:500] + ("…" if len(content) > 500 else ""))
                        lines.append("")
                    except Exception:
                        lines.append(f"── {rel}  [binary]")
            self.set_output(self.preview_box, "\n".join(lines))
        else:
            self.set_output(self.preview_box, f"Template folder not found: {tdir}\n\nThe template files may not be bundled in this build.")

    def _browse(self):
        from tkinter import filedialog
        folder = filedialog.askdirectory(title="Select destination folder")
        if folder:
            self.out_folder.delete(0, "end")
            self.out_folder.insert(0, folder)

    def _copy_template(self):
        if not self._selected_key:
            self.status_lbl.configure(text="⚠ Select a template first", text_color=ERROR)
            return
        out = self.out_folder.get().strip()
        if not out:
            self.status_lbl.configure(text="⚠ Select an output folder", text_color=ERROR)
            return
        src = TEMPLATES_ROOT / self._selected_key
        if not src.exists():
            self.status_lbl.configure(text="⚠ Template files not found", text_color=ERROR)
            return
        dest = Path(out) / src.name
        try:
            shutil.copytree(src, dest, dirs_exist_ok=True)
            self.status_lbl.configure(text=f"✓ Copied to {dest}", text_color=SUCCESS)
            self.set_output(self.preview_box, f"✓ Template copied to:\n{dest}")
        except Exception as e:
            self.status_lbl.configure(text=f"⚠ Error: {e}", text_color=ERROR)
