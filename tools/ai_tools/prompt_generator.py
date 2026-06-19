"""Prompt Generator — builds structured AI prompts from a goal description."""

import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG3, TEXT, TEXT2, TEXT3, ACCENT, SUCCESS, FONT_SM, FONT_BASE


ROLES = ["Software Engineer", "Data Scientist", "DevOps Engineer", "Technical Writer",
         "Product Manager", "Security Researcher", "UI/UX Designer", "Custom…"]

TONES = ["Precise and technical", "Friendly and clear", "Concise bullet points", "Step-by-step guide"]

FORMATS = ["Paragraph", "Numbered steps", "Bullet points", "Markdown with headers", "JSON", "Code only"]


class PromptGenerator(BaseTool):
    name = "Prompt Generator"
    description = "Build well-structured AI prompts from a goal description."
    category = "ai_tools"
    icon = "✨"
    tags = ["ai", "prompt", "gpt", "llm", "engineering", "template"]

    def build(self, parent) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        scroll = ctk.CTkScrollableFrame(frame, fg_color="transparent", scrollbar_button_color=BG3)
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.columnconfigure(0, weight=1)
        pad = {"padx": 24, "sticky": "ew"}

        ctk.CTkLabel(scroll, text="What do you want the AI to do?", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=0, column=0, **pad, pady=(18, 3))
        self.goal_box = self.make_textbox(scroll, height=90)
        self.goal_box.grid(row=1, column=0, **pad, pady=(0, 10))
        self.goal_box.insert("end", "Explain how async/await works in Python with examples")

        # Row: Role + Tone
        opts_row = ctk.CTkFrame(scroll, fg_color="transparent")
        opts_row.grid(row=2, column=0, **pad, pady=(0, 10))
        opts_row.columnconfigure((1, 3), weight=1)

        ctk.CTkLabel(opts_row, text="Act as:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).grid(row=0, column=0, padx=(0, 8))
        self.role_combo = self.make_combo(opts_row, ROLES, width=200)
        self.role_combo.set(ROLES[0])
        self.role_combo.grid(row=0, column=1, sticky="w", padx=(0, 20))

        ctk.CTkLabel(opts_row, text="Tone:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).grid(row=0, column=2, padx=(0, 8))
        self.tone_combo = self.make_combo(opts_row, TONES, width=200)
        self.tone_combo.set(TONES[0])
        self.tone_combo.grid(row=0, column=3, sticky="w")

        # Row: Format + Context
        fmt_row = ctk.CTkFrame(scroll, fg_color="transparent")
        fmt_row.grid(row=3, column=0, **pad, pady=(0, 10))
        fmt_row.columnconfigure(1, weight=1)

        ctk.CTkLabel(fmt_row, text="Output format:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).grid(row=0, column=0, padx=(0, 8))
        self.format_combo = self.make_combo(fmt_row, FORMATS, width=200)
        self.format_combo.set(FORMATS[0])
        self.format_combo.grid(row=0, column=1, sticky="w")

        ctk.CTkLabel(scroll, text="Extra context or constraints (optional):", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=4, column=0, **pad, pady=(0, 3))
        self.context_box = self.make_textbox(scroll, height=70)
        self.context_box.grid(row=5, column=0, **pad, pady=(0, 10))

        self.make_button(scroll, "Generate Prompt  →", self._generate).grid(row=6, column=0, **pad, pady=(0, 10))

        ctk.CTkLabel(scroll, text="Generated prompt:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=7, column=0, **pad, pady=(0, 3))
        self.out_box = self.make_textbox(scroll, height=200, readonly=True)
        self.out_box.grid(row=8, column=0, **pad, pady=(0, 6))

        self.make_button(scroll, "Copy Prompt", self._copy, accent=False, width=140).grid(
            row=9, column=0, **pad, pady=(0, 24))

        return frame

    def _generate(self):
        goal = self.get_textbox_text(self.goal_box)
        if not goal.strip():
            self.set_output(self.out_box, "⚠ Describe your goal first.")
            return

        role = self.role_combo.get()
        tone = self.tone_combo.get()
        fmt = self.format_combo.get()
        ctx = self.get_textbox_text(self.context_box)

        lines = [f"You are a {role}."]
        lines.append("")
        lines.append(f"Task: {goal.strip()}")
        if ctx.strip():
            lines.append("")
            lines.append(f"Context / constraints:\n{ctx.strip()}")
        lines.append("")
        lines.append(f"Respond in a {tone.lower()} style.")
        lines.append(f"Format your response as: {fmt}.")

        self.set_output(self.out_box, "\n".join(lines))

    def _copy(self):
        self.copy_to_clipboard(self.out_box, self.out_box.get("1.0", "end").rstrip())
