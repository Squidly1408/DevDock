"""Abstract base class for every DevDock tool."""

from __future__ import annotations
import customtkinter as ctk
from app.ui.theme import (
    BG, BG2, BG3, BG4, BORDER, TEXT, TEXT2, TEXT3,
    ACCENT, ACCENT2, ACCENT_HV, SUCCESS, ERROR, WARNING,
    FONT_SM, FONT_BASE, FONT_MD,
)


class BaseTool:
    """All tools inherit from this class.

    Subclasses must set class-level attributes and override `build()`.
    """

    name: str = ""
    description: str = ""
    category: str = ""       # must match a key in CATEGORIES dict
    icon: str = "🔧"
    tags: list[str] = []

    @property
    def tool_id(self) -> str:
        """Stable identifier derived from the class name."""
        return type(self).__name__.lower()

    def __init__(self, db=None, settings=None):
        self.db = db
        self.settings = settings

    def build(self, parent) -> ctk.CTkFrame:
        """Return the main CTkFrame for this tool. Override in subclasses."""
        raise NotImplementedError

    # ── Shared UI helpers ─────────────────────────────────────────────────────

    @staticmethod
    def make_label(parent, text: str, **kw) -> ctk.CTkLabel:
        return ctk.CTkLabel(
            parent, text=text,
            text_color=kw.pop("text_color", TEXT2),
            font=ctk.CTkFont(size=kw.pop("size", FONT_SM)),
            **kw,
        )

    @staticmethod
    def make_textbox(parent, height: int = 160, readonly: bool = False, **kw) -> ctk.CTkTextbox:
        tb = ctk.CTkTextbox(
            parent,
            height=height,
            fg_color=BG4,
            border_color=BORDER,
            border_width=1,
            text_color=TEXT,
            font=ctk.CTkFont(family="Consolas", size=FONT_SM),
            wrap="none",
            **kw,
        )
        if readonly:
            tb.configure(state="disabled")
        return tb

    @staticmethod
    def make_button(parent, text: str, command, accent: bool = True, height: int = 36, **kw) -> ctk.CTkButton:
        return ctk.CTkButton(
            parent,
            text=text,
            command=command,
            fg_color=ACCENT if accent else BG3,
            hover_color=ACCENT_HV if accent else BG4,
            text_color=BG if accent else TEXT,
            font=ctk.CTkFont(size=FONT_BASE, weight="bold"),
            height=height,
            corner_radius=8,
            **kw,
        )

    @staticmethod
    def make_entry(parent, placeholder: str = "", **kw) -> ctk.CTkEntry:
        return ctk.CTkEntry(
            parent,
            placeholder_text=placeholder,
            fg_color=BG4,
            border_color=BORDER,
            border_width=1,
            text_color=TEXT,
            placeholder_text_color=TEXT3,
            font=ctk.CTkFont(size=FONT_BASE),
            height=36,
            **kw,
        )

    @staticmethod
    def make_combo(parent, values: list[str], **kw) -> ctk.CTkComboBox:
        return ctk.CTkComboBox(
            parent,
            values=values,
            fg_color=BG4,
            border_color=BORDER,
            border_width=1,
            text_color=TEXT,
            button_color=BG3,
            button_hover_color=ACCENT2,
            dropdown_fg_color=BG3,
            dropdown_text_color=TEXT,
            dropdown_hover_color=ACCENT2,
            font=ctk.CTkFont(size=FONT_BASE),
            height=36,
            **kw,
        )

    # ── Output helpers ────────────────────────────────────────────────────────

    @staticmethod
    def set_output(textbox: ctk.CTkTextbox, text: str):
        textbox.configure(state="normal")
        textbox.delete("1.0", "end")
        textbox.insert("end", text)
        textbox.configure(state="disabled")

    @staticmethod
    def copy_to_clipboard(widget, text: str):
        widget.clipboard_clear()
        widget.clipboard_append(text)

    @staticmethod
    def get_textbox_text(textbox: ctk.CTkTextbox) -> str:
        return textbox.get("1.0", "end").rstrip()

    # ── Standard two-panel layout ─────────────────────────────────────────────

    def make_io_layout(self, parent) -> tuple[ctk.CTkFrame, ctk.CTkFrame]:
        """Return (input_frame, output_frame) stacked vertically inside a scrollable frame."""
        scroll = ctk.CTkScrollableFrame(
            parent, fg_color=BG,
            scrollbar_button_color=BG3,
            scrollbar_button_hover_color=ACCENT2,
        )
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.columnconfigure(0, weight=1)
        parent.grid_rowconfigure(0, weight=1)
        parent.grid_columnconfigure(0, weight=1)

        input_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        input_frame.grid(row=0, column=0, sticky="ew", padx=24, pady=(18, 8))
        input_frame.columnconfigure(0, weight=1)

        output_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        output_frame.grid(row=1, column=0, sticky="ew", padx=24, pady=(0, 24))
        output_frame.columnconfigure(0, weight=1)

        return input_frame, output_frame
