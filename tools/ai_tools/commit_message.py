"""Commit Message Generator — creates conventional commit messages with or without AI."""

import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG3, TEXT, TEXT2, TEXT3, ACCENT, SUCCESS, FONT_SM, FONT_BASE


COMMIT_TYPES = [
    "feat     — a new feature",
    "fix      — a bug fix",
    "docs     — documentation only changes",
    "style    — formatting, no logic change",
    "refactor — code change that's neither fix nor feature",
    "perf     — performance improvement",
    "test     — adding or fixing tests",
    "chore    — build process or tooling changes",
    "ci       — CI/CD configuration",
    "revert   — reverts a previous commit",
]

TYPE_KEYS = [t.split()[0] for t in COMMIT_TYPES]


class CommitMessageGenerator(BaseTool):
    name = "Commit Message Generator"
    description = "Generate conventional commit messages from a short description of your changes."
    category = "ai_tools"
    icon = "💬"
    tags = ["ai", "git", "commit", "conventional commits", "message"]

    def build(self, parent) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        scroll = ctk.CTkScrollableFrame(frame, fg_color="transparent", scrollbar_button_color=BG3)
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.columnconfigure(0, weight=1)
        pad = {"padx": 24, "sticky": "ew"}

        # Type selector
        type_row = ctk.CTkFrame(scroll, fg_color="transparent")
        type_row.grid(row=0, column=0, pady=(18, 6), **pad)
        type_row.columnconfigure(1, weight=1)
        ctk.CTkLabel(type_row, text="Type:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).grid(row=0, column=0, padx=(0, 10))
        self.type_combo = self.make_combo(type_row, COMMIT_TYPES, width=340)
        self.type_combo.set(COMMIT_TYPES[0])
        self.type_combo.grid(row=0, column=1, sticky="w")

        # Scope
        scope_row = ctk.CTkFrame(scroll, fg_color="transparent")
        scope_row.grid(row=1, column=0, pady=(0, 6), **pad)
        scope_row.columnconfigure(1, weight=1)
        ctk.CTkLabel(scope_row, text="Scope (optional):", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).grid(row=0, column=0, padx=(0, 10))
        self.scope_entry = self.make_entry(scope_row, placeholder="e.g. auth, api, ui")
        self.scope_entry.grid(row=0, column=1, sticky="ew")

        # Description
        ctk.CTkLabel(scroll, text="Short description (imperative):",
                     text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).grid(row=2, column=0, **pad, pady=(0, 3))
        self.desc_entry = self.make_entry(scroll, placeholder="e.g. add user login endpoint")
        self.desc_entry.grid(row=3, column=0, **pad, pady=(0, 6))

        # Body
        ctk.CTkLabel(scroll, text="Body (optional — what and why):",
                     text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).grid(row=4, column=0, **pad, pady=(0, 3))
        self.body_box = self.make_textbox(scroll, height=90)
        self.body_box.grid(row=5, column=0, **pad, pady=(0, 6))

        # Breaking change
        self.breaking_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            scroll, text="Breaking change  (BREAKING CHANGE footer will be added)",
            variable=self.breaking_var, text_color=TEXT2,
            fg_color=ACCENT, hover_color=ACCENT,
            checkmark_color=BG,
            font=ctk.CTkFont(size=FONT_SM),
        ).grid(row=6, column=0, **pad, pady=(0, 10))

        btn_row = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_row.grid(row=7, column=0, **pad, pady=(0, 10))
        self.make_button(btn_row, "Generate Message", self._generate).pack(side="left", padx=(0, 10))

        ctk.CTkLabel(scroll, text="Generated commit message:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=8, column=0, **pad, pady=(4, 3))
        self.out_box = self.make_textbox(scroll, height=140, readonly=True)
        self.out_box.grid(row=9, column=0, **pad, pady=(0, 6))

        copy_btn = self.make_button(scroll, "Copy", self._copy, accent=False, width=100)
        copy_btn.grid(row=10, column=0, **pad, pady=(0, 24))

        return frame

    def _generate(self):
        type_raw = self.type_combo.get().split()[0].rstrip()
        scope = self.scope_entry.get().strip()
        desc = self.desc_entry.get().strip()
        body = self.get_textbox_text(self.body_box)
        breaking = self.breaking_var.get()

        if not desc:
            self.set_output(self.out_box, "⚠ Enter a short description.")
            return

        # Subject line
        scope_part = f"({scope})" if scope else ""
        excl = "!" if breaking else ""
        subject = f"{type_raw}{scope_part}{excl}: {desc}"

        parts = [subject]
        if body:
            parts.append("")
            parts.append(body)
        if breaking:
            parts.append("")
            parts.append(f"BREAKING CHANGE: {body.splitlines()[0] if body else desc}")

        self.set_output(self.out_box, "\n".join(parts))

    def _copy(self):
        self.copy_to_clipboard(self.out_box, self.out_box.get("1.0", "end").rstrip())
