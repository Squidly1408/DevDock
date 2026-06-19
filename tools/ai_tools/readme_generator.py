"""README Generator — generates a professional README.md from a project description."""

import threading
import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG3, TEXT, TEXT2, TEXT3, ACCENT, SUCCESS, FONT_SM, FONT_BASE


_SYSTEM = (
    "You are a senior developer writing clear, professional README files. "
    "Generate a well-structured README.md in Markdown for the described project. "
    "Include: title with emoji, badges row, description, features, installation, usage, "
    "API reference if relevant, contributing, and license sections."
)

_EXAMPLE_OUTPUT = """\
# 🚀 MyApp

![Python](https://img.shields.io/badge/python-3.10+-blue)
![License](https://img.shields.io/badge/license-MIT-green)

A short, punchy description of what this project does and why it's awesome.

## ✨ Features

- Feature one — brief explanation
- Feature two — brief explanation
- Feature three — brief explanation

## 🛠 Installation

```bash
pip install myapp
```

Or from source:

```bash
git clone https://github.com/you/myapp
cd myapp
pip install -r requirements.txt
```

## 🚀 Usage

```python
from myapp import MyApp

app = MyApp()
app.run()
```

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.
"""


class ReadmeGenerator(BaseTool):
    name = "README Generator"
    description = "Generate a professional README.md from a short project description."
    category = "ai_tools"
    icon = "📝"
    tags = ["ai", "readme", "markdown", "documentation", "github"]

    def build(self, parent) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        scroll = ctk.CTkScrollableFrame(frame, fg_color="transparent", scrollbar_button_color=BG3)
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.columnconfigure(0, weight=1)
        pad = {"padx": 24, "sticky": "ew"}

        # Project name
        r0 = ctk.CTkFrame(scroll, fg_color="transparent")
        r0.grid(row=0, column=0, pady=(18, 6), **pad)
        r0.columnconfigure(1, weight=1)
        ctk.CTkLabel(r0, text="Project name:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).grid(row=0, column=0, padx=(0, 10))
        self.name_entry = self.make_entry(r0, placeholder="e.g. MyApp")
        self.name_entry.grid(row=0, column=1, sticky="ew")

        # Language/stack
        r1 = ctk.CTkFrame(scroll, fg_color="transparent")
        r1.grid(row=1, column=0, pady=(0, 6), **pad)
        r1.columnconfigure(1, weight=1)
        ctk.CTkLabel(r1, text="Stack / language:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).grid(row=0, column=0, padx=(0, 10))
        self.stack_entry = self.make_entry(r1, placeholder="e.g. Python, FastAPI, PostgreSQL")
        self.stack_entry.grid(row=0, column=1, sticky="ew")

        ctk.CTkLabel(scroll, text="Describe your project (features, purpose, audience):",
                     text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).grid(row=2, column=0, **pad, pady=(0, 3))
        self.desc_box = self.make_textbox(scroll, height=130)
        self.desc_box.grid(row=3, column=0, **pad, pady=(0, 10))
        self.desc_box.insert("end", "A CLI tool that helps developers scaffold new Python projects quickly.")

        btn_row = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_row.grid(row=4, column=0, **pad, pady=(0, 10))
        self.gen_btn = self.make_button(btn_row, "Generate README  →", self._generate)
        self.gen_btn.pack(side="left", padx=(0, 10))
        self.status_lbl = ctk.CTkLabel(btn_row, text="", text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM))
        self.status_lbl.pack(side="left")

        ctk.CTkLabel(scroll, text="Generated README.md:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=5, column=0, **pad, pady=(4, 3))
        self.out_box = self.make_textbox(scroll, height=320, readonly=True)
        self.out_box.grid(row=6, column=0, **pad, pady=(0, 6))

        btns = ctk.CTkFrame(scroll, fg_color="transparent")
        btns.grid(row=7, column=0, **pad, pady=(0, 24))
        self.make_button(btns, "Copy", self._copy, accent=False, width=100).pack(side="left", padx=(0, 8))
        self.make_button(btns, "Save as README.md", self._save, accent=False, width=180).pack(side="left")

        return frame

    def _generate(self):
        name = self.name_entry.get().strip()
        stack = self.stack_entry.get().strip()
        desc = self.get_textbox_text(self.desc_box)
        if not desc:
            self.set_output(self.out_box, "⚠ Enter a description first.")
            return

        prompt = f"Project name: {name or 'MyProject'}\nStack: {stack or 'Python'}\n\nDescription:\n{desc}"
        api_key = self.settings.get_api_key("anthropic") if self.settings else ""
        provider = "anthropic"
        if not api_key:
            api_key = self.settings.get_api_key("openai") if self.settings else ""
            provider = "openai"
        if not api_key:
            self.set_output(self.out_box, _EXAMPLE_OUTPUT)
            self.status_lbl.configure(text="⚠ No API key — showing example output", text_color="#F59E0B")
            return

        self.gen_btn.configure(state="disabled", text="Generating…")
        self.status_lbl.configure(text="⟳ Calling AI…", text_color=ACCENT)
        threading.Thread(target=self._call_ai, args=(provider, api_key, prompt), daemon=True).start()

    def _call_ai(self, provider, key, prompt):
        try:
            import urllib.request, json
            if provider == "anthropic":
                payload = {"model": "claude-sonnet-4-6", "max_tokens": 2048, "system": _SYSTEM,
                           "messages": [{"role": "user", "content": prompt}]}
                headers = {"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"}
                url = "https://api.anthropic.com/v1/messages"
                req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers=headers)
                with urllib.request.urlopen(req, timeout=60) as r:
                    result = json.loads(r.read())["content"][0]["text"]
            else:
                payload = {"model": "gpt-4o", "max_tokens": 2048,
                           "messages": [{"role": "system", "content": _SYSTEM}, {"role": "user", "content": prompt}]}
                headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
                req = urllib.request.Request("https://api.openai.com/v1/chat/completions",
                                             data=json.dumps(payload).encode(), headers=headers)
                with urllib.request.urlopen(req, timeout=60) as r:
                    result = json.loads(r.read())["choices"][0]["message"]["content"]
        except Exception as e:
            result = f"Error: {e}"
        self.gen_btn.after(0, lambda: self._on_done(result))

    def _on_done(self, text):
        self.set_output(self.out_box, text)
        self.gen_btn.configure(state="normal", text="Generate README  →")
        self.status_lbl.configure(text="✓ Done", text_color=SUCCESS)

    def _copy(self):
        self.copy_to_clipboard(self.out_box, self.out_box.get("1.0", "end").rstrip())

    def _save(self):
        from tkinter import filedialog
        text = self.out_box.get("1.0", "end").rstrip()
        if not text:
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".md",
            filetypes=[("Markdown", "*.md"), ("All files", "*.*")],
            initialfile="README.md",
        )
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
            self.status_lbl.configure(text=f"✓ Saved to {path}", text_color=SUCCESS)
