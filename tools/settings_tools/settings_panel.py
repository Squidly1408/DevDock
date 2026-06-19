"""Settings Panel — configure API keys, theme, defaults, and export settings."""

import json
from pathlib import Path
import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import (
    BG, BG2, BG3, BG4, TEXT, TEXT2, TEXT3,
    ACCENT, ACCENT2, SUCCESS, WARNING, ERROR,
    FONT_SM, FONT_BASE,
)


class SettingsPanel(BaseTool):
    name = "Settings"
    description = "Configure API keys, theme, default folders, and app preferences."
    category = "settings"
    icon = "⚙️"
    tags = ["settings", "config", "api key", "theme", "preferences", "openai", "anthropic"]

    def build(self, parent) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        scroll = ctk.CTkScrollableFrame(frame, fg_color="transparent", scrollbar_button_color=BG3)
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.columnconfigure(0, weight=1)

        r = [0]  # mutable row counter

        def section(title: str):
            ctk.CTkLabel(scroll, text=title,
                         font=ctk.CTkFont(size=FONT_BASE, weight="bold"),
                         text_color=ACCENT).grid(
                row=r[0], column=0, sticky="w", padx=28, pady=(24, 4))
            r[0] += 1
            ctk.CTkFrame(scroll, fg_color="#333", height=1).grid(
                row=r[0], column=0, sticky="ew", padx=24, pady=(0, 12))
            r[0] += 1

        def lbl(text: str):
            ctk.CTkLabel(scroll, text=text, text_color=TEXT2,
                         font=ctk.CTkFont(size=FONT_SM)).grid(
                row=r[0], column=0, sticky="w", padx=28, pady=(0, 3))
            r[0] += 1

        def field(placeholder: str = "", password: bool = False) -> ctk.CTkEntry:
            e = ctk.CTkEntry(
                scroll,
                placeholder_text=placeholder,
                fg_color=BG4, border_color="#333", border_width=1,
                text_color=TEXT, placeholder_text_color=TEXT3,
                font=ctk.CTkFont(size=FONT_BASE),
                height=36,
                show="*" if password else "",
            )
            e.grid(row=r[0], column=0, sticky="ew", padx=28, pady=(0, 10))
            r[0] += 1
            return e

        def status_lbl() -> ctk.CTkLabel:
            lbl_w = ctk.CTkLabel(scroll, text="", text_color=TEXT3,
                                 font=ctk.CTkFont(size=FONT_SM))
            lbl_w.grid(row=r[0], column=0, sticky="w", padx=28, pady=(0, 4))
            r[0] += 1
            return lbl_w

        def save_btn(text: str, cmd, width: int = 160) -> ctk.CTkButton:
            b = self.make_button(scroll, text, cmd, width=width, height=34)
            b.grid(row=r[0], column=0, sticky="w", padx=28, pady=(0, 6))
            r[0] += 1
            return b

        # ── API Keys ──────────────────────────────────────────────────────────
        section("AI API Keys")
        lbl("Anthropic API Key  (Claude-powered tools)")
        self.anthropic_entry = field("sk-ant-…", password=True)
        lbl("OpenAI API Key  (GPT-powered tools)")
        self.openai_entry = field("sk-…", password=True)

        reveal_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        reveal_frame.grid(row=r[0], column=0, sticky="w", padx=28, pady=(0, 12))
        r[0] += 1
        self.reveal_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(reveal_frame, text="Show keys", variable=self.reveal_var,
                        fg_color=ACCENT, hover_color=ACCENT, checkmark_color=BG,
                        text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM),
                        command=self._toggle_reveal).pack(side="left")

        save_btn("Save API Keys", self._save_api_keys)
        self.keys_status = status_lbl()

        # ── Appearance ────────────────────────────────────────────────────────
        section("Appearance")
        lbl("Theme")
        self.theme_combo = self.make_combo(scroll, ["dark", "light", "system"], width=200)
        self.theme_combo.grid(row=r[0], column=0, sticky="w", padx=28, pady=(0, 10))
        r[0] += 1

        lbl("Accent Color  (restart to apply fully)")
        accent_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        accent_frame.grid(row=r[0], column=0, sticky="w", padx=28, pady=(0, 10))
        r[0] += 1
        for color in ["#10CFD5", "#6366F1", "#F59E0B", "#22C55E", "#EF4444", "#8B5CF6"]:
            ctk.CTkButton(
                accent_frame, text="", width=28, height=28, corner_radius=14,
                fg_color=color, hover_color=color,
                command=lambda c=color: self._pick_accent(c),
            ).pack(side="left", padx=3)
        self.accent_entry = ctk.CTkEntry(
            accent_frame, width=120, placeholder_text="#10CFD5",
            fg_color=BG4, border_color="#333", border_width=1,
            text_color=TEXT, placeholder_text_color=TEXT3,
            font=ctk.CTkFont(size=FONT_SM), height=28,
        )
        self.accent_entry.pack(side="left", padx=(12, 0))

        save_btn("Apply Appearance", self._save_appearance, width=180)
        self.theme_status = status_lbl()

        # ── Default Folders ───────────────────────────────────────────────────
        section("Default Folders")
        lbl("Default project folder")
        proj_row = ctk.CTkFrame(scroll, fg_color="transparent")
        proj_row.grid(row=r[0], column=0, sticky="ew", padx=28, pady=(0, 10))
        r[0] += 1
        proj_row.columnconfigure(0, weight=1)
        self.proj_entry = ctk.CTkEntry(
            proj_row, placeholder_text="C:\\Users\\you\\Projects",
            fg_color=BG4, border_color="#333", border_width=1,
            text_color=TEXT, placeholder_text_color=TEXT3,
            font=ctk.CTkFont(size=FONT_BASE), height=36,
        )
        self.proj_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.make_button(proj_row, "Browse…",
                         lambda: self._browse(self.proj_entry),
                         accent=False, width=90).grid(row=0, column=1)

        lbl("Default output folder")
        out_row = ctk.CTkFrame(scroll, fg_color="transparent")
        out_row.grid(row=r[0], column=0, sticky="ew", padx=28, pady=(0, 10))
        r[0] += 1
        out_row.columnconfigure(0, weight=1)
        self.out_entry = ctk.CTkEntry(
            out_row, placeholder_text="C:\\Users\\you\\Downloads",
            fg_color=BG4, border_color="#333", border_width=1,
            text_color=TEXT, placeholder_text_color=TEXT3,
            font=ctk.CTkFont(size=FONT_BASE), height=36,
        )
        self.out_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.make_button(out_row, "Browse…",
                         lambda: self._browse(self.out_entry),
                         accent=False, width=90).grid(row=0, column=1)

        save_btn("Save Folders", self._save_folders, width=140)
        self.folders_status = status_lbl()

        # ── Behaviour ─────────────────────────────────────────────────────────
        section("Behaviour")
        self.safe_mode_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            scroll, text="Safe mode  (confirm before writing or deleting files)",
            variable=self.safe_mode_var, fg_color=ACCENT, hover_color=ACCENT,
            checkmark_color=BG, text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM),
        ).grid(row=r[0], column=0, sticky="w", padx=28, pady=(0, 8))
        r[0] += 1

        self.history_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            scroll, text="Track recent tools history",
            variable=self.history_var, fg_color=ACCENT, hover_color=ACCENT,
            checkmark_color=BG, text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM),
        ).grid(row=r[0], column=0, sticky="w", padx=28, pady=(0, 8))
        r[0] += 1

        save_btn("Save Behaviour", self._save_behaviour, width=160)
        self.beh_status = status_lbl()

        # ── Data Management ───────────────────────────────────────────────────
        section("Data Management")
        dm_row = ctk.CTkFrame(scroll, fg_color="transparent")
        dm_row.grid(row=r[0], column=0, sticky="w", padx=28, pady=(0, 8))
        r[0] += 1
        self.make_button(dm_row, "Export Settings", self._export, accent=False, width=170).pack(side="left", padx=(0, 10))
        self.make_button(dm_row, "Import Settings", self._import, accent=False, width=170).pack(side="left", padx=(0, 10))

        dm_row2 = ctk.CTkFrame(scroll, fg_color="transparent")
        dm_row2.grid(row=r[0], column=0, sticky="w", padx=28, pady=(0, 8))
        r[0] += 1
        self.make_button(dm_row2, "Clear History", self._clear_history, accent=False, width=150).pack(side="left", padx=(0, 10))
        self.make_button(dm_row2, "Clear Favourites", self._clear_favs, accent=False, width=150).pack(side="left")

        self.data_status = status_lbl()

        # ── About ─────────────────────────────────────────────────────────────
        section("About")
        ctk.CTkLabel(scroll, text="DevDock  v1.0.0",
                     font=ctk.CTkFont(size=FONT_BASE, weight="bold"),
                     text_color=TEXT).grid(row=r[0], column=0, sticky="w", padx=28, pady=(0, 4))
        r[0] += 1
        ctk.CTkLabel(scroll, text="An all-in-one developer utility hub — Python + CustomTkinter.",
                     text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).grid(
            row=r[0], column=0, sticky="w", padx=28, pady=(0, 30))
        r[0] += 1

        self._load_settings()
        return frame

    # ── Load ──────────────────────────────────────────────────────────────────

    def _load_settings(self):
        if not self.settings:
            return
        # API keys
        ak = self.settings.get_api_key("anthropic")
        if ak:
            self.anthropic_entry.delete(0, "end")
            self.anthropic_entry.insert(0, ak)
        ok = self.settings.get_api_key("openai")
        if ok:
            self.openai_entry.delete(0, "end")
            self.openai_entry.insert(0, ok)
        # Theme
        theme = self.settings.get("theme", "dark")
        self.theme_combo.set(theme if theme in ("dark", "light", "system") else "dark")
        # Accent
        accent = self.settings.get("accent_color", "")
        if accent:
            self.accent_entry.delete(0, "end")
            self.accent_entry.insert(0, accent)
        # Folders
        folders = self.settings.get("default_folders") or {}
        pf = folders.get("projects", "")
        if pf:
            self.proj_entry.delete(0, "end")
            self.proj_entry.insert(0, pf)
        of = folders.get("output", "")
        if of:
            self.out_entry.delete(0, "end")
            self.out_entry.insert(0, of)
        # Behaviour
        self.safe_mode_var.set(bool(self.settings.get("safe_mode", False)))
        self.history_var.set(bool(self.settings.get("track_history", True)))

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _set_status(self, lbl: ctk.CTkLabel, msg: str, ok: bool = True):
        lbl.configure(text=msg, text_color=SUCCESS if ok else ERROR)

    def _toggle_reveal(self):
        show = "" if self.reveal_var.get() else "*"
        self.anthropic_entry.configure(show=show)
        self.openai_entry.configure(show=show)

    def _pick_accent(self, color: str):
        self.accent_entry.delete(0, "end")
        self.accent_entry.insert(0, color)

    def _browse(self, entry: ctk.CTkEntry):
        from tkinter import filedialog
        folder = filedialog.askdirectory(title="Select folder")
        if folder:
            entry.delete(0, "end")
            entry.insert(0, folder)

    # ── Save actions ──────────────────────────────────────────────────────────

    def _save_api_keys(self):
        if not self.settings:
            self._set_status(self.keys_status, "⚠ Settings not available", ok=False)
            return
        ak = self.anthropic_entry.get().strip()
        ok = self.openai_entry.get().strip()
        # Always save both (including empty — allows clearing a key)
        self.settings._data.setdefault("api_keys", {})["anthropic"] = ak
        self.settings._data.setdefault("api_keys", {})["openai"] = ok
        self.settings.save()
        self._set_status(self.keys_status, "✓ API keys saved")

    def _save_appearance(self):
        if not self.settings:
            self._set_status(self.theme_status, "⚠ Settings not available", ok=False)
            return
        theme = self.theme_combo.get()
        accent = self.accent_entry.get().strip() or "#10CFD5"
        self.settings._data["theme"] = theme
        self.settings._data["accent_color"] = accent
        self.settings.save()
        ctk.set_appearance_mode(theme)
        self._set_status(self.theme_status, f"✓ Theme set to '{theme}' — accent applies on restart")

    def _save_folders(self):
        if not self.settings:
            self._set_status(self.folders_status, "⚠ Settings not available", ok=False)
            return
        self.settings._data["default_folders"] = {
            "projects": self.proj_entry.get().strip(),
            "output": self.out_entry.get().strip(),
        }
        self.settings.save()
        self._set_status(self.folders_status, "✓ Default folders saved")

    def _save_behaviour(self):
        if not self.settings:
            self._set_status(self.beh_status, "⚠ Settings not available", ok=False)
            return
        self.settings._data["safe_mode"] = self.safe_mode_var.get()
        self.settings._data["track_history"] = self.history_var.get()
        self.settings.save()
        self._set_status(self.beh_status, "✓ Behaviour saved")

    def _export(self):
        if not self.settings:
            return
        from tkinter import filedialog
        path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON", "*.json"), ("All", "*.*")],
            initialfile="devdock_settings.json",
        )
        if not path:
            return
        try:
            Path(path).write_text(
                json.dumps(self.settings.all(), indent=2), encoding="utf-8"
            )
            self._set_status(self.data_status, f"✓ Exported to {Path(path).name}")
        except Exception as exc:
            self._set_status(self.data_status, f"⚠ Export failed: {exc}", ok=False)

    def _import(self):
        if not self.settings:
            return
        from tkinter import filedialog
        path = filedialog.askopenfilename(
            filetypes=[("JSON", "*.json"), ("All", "*.*")]
        )
        if not path:
            return
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
            self.settings._data.update(data)
            self.settings.save()
            self._load_settings()
            self._set_status(self.data_status, "✓ Imported — fields refreshed")
        except Exception as exc:
            self._set_status(self.data_status, f"⚠ Import failed: {exc}", ok=False)

    def _clear_history(self):
        if self.db:
            self.db.clear_history()
        self._set_status(self.data_status, "✓ History cleared")

    def _clear_favs(self):
        if self.db:
            self.db.clear_favourites()
        self._set_status(self.data_status, "✓ Favourites cleared")
