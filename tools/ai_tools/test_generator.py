"""Test Case Generator — generate unit tests for Python functions."""

import threading
import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG3, TEXT, TEXT2, TEXT3, ACCENT, SUCCESS, FONT_SM, FONT_BASE


_SYSTEM = (
    "You are an expert Python test engineer. Generate comprehensive pytest unit tests for the provided code. "
    "Use descriptive test names, cover happy paths, edge cases, and error cases. "
    "Use pytest fixtures where appropriate. Include only code, no explanation outside of comments."
)


class TestGenerator(BaseTool):
    name = "Test Case Generator"
    description = "Automatically generate pytest unit tests for your Python code."
    category = "ai_tools"
    icon = "🧪"
    tags = ["ai", "test", "pytest", "unit test", "coverage", "python"]

    def build(self, parent) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        scroll = ctk.CTkScrollableFrame(frame, fg_color="transparent", scrollbar_button_color=BG3)
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.columnconfigure(0, weight=1)
        pad = {"padx": 24, "sticky": "ew"}

        # Framework
        fw_row = ctk.CTkFrame(scroll, fg_color="transparent")
        fw_row.grid(row=0, column=0, pady=(18, 6), **pad)
        ctk.CTkLabel(fw_row, text="Framework:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 8))
        self.fw_combo = self.make_combo(fw_row, ["pytest", "unittest", "both"], width=160)
        self.fw_combo.set("pytest")
        self.fw_combo.pack(side="left")

        ctk.CTkLabel(scroll, text="Paste the Python function(s) to test:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=1, column=0, **pad, pady=(0, 3))
        self.code_box = self.make_textbox(scroll, height=200)
        self.code_box.grid(row=2, column=0, **pad, pady=(0, 10))
        self.code_box.insert("end", "def add(a, b):\n    return a + b\n\ndef divide(a, b):\n    if b == 0:\n        raise ValueError('Cannot divide by zero')\n    return a / b\n")

        btn_row = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_row.grid(row=3, column=0, **pad, pady=(0, 10))
        self.gen_btn = self.make_button(btn_row, "Generate Tests  →", self._generate)
        self.gen_btn.pack(side="left", padx=(0, 10))
        self.status_lbl = ctk.CTkLabel(btn_row, text="", text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM))
        self.status_lbl.pack(side="left")

        ctk.CTkLabel(scroll, text="Generated tests:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=4, column=0, **pad, pady=(4, 3))
        self.out_box = self.make_textbox(scroll, height=300, readonly=True)
        self.out_box.grid(row=5, column=0, **pad, pady=(0, 6))

        btns = ctk.CTkFrame(scroll, fg_color="transparent")
        btns.grid(row=6, column=0, **pad, pady=(0, 24))
        self.make_button(btns, "Copy", self._copy, accent=False, width=100).pack(side="left", padx=(0, 8))
        self.make_button(btns, "Save as test_file.py", self._save, accent=False, width=180).pack(side="left")

        return frame

    def _generate(self):
        code = self.get_textbox_text(self.code_box)
        if not code.strip():
            self.set_output(self.out_box, "⚠ Paste some Python code first.")
            return
        fw = self.fw_combo.get()
        api_key = self.settings.get_api_key("anthropic") if self.settings else ""
        provider = "anthropic"
        if not api_key:
            api_key = self.settings.get_api_key("openai") if self.settings else ""
            provider = "openai"
        if not api_key:
            self.set_output(self.out_box, self._fallback(code, fw))
            return
        prompt = f"Framework: {fw}\n\nCode to test:\n```python\n{code}\n```"
        self.gen_btn.configure(state="disabled", text="Generating…")
        self.status_lbl.configure(text="⟳ Calling AI…", text_color=ACCENT)
        threading.Thread(target=self._call_ai, args=(provider, api_key, prompt), daemon=True).start()

    def _call_ai(self, provider, key, prompt):
        try:
            import urllib.request, json
            if provider == "anthropic":
                payload = {"model": "claude-sonnet-4-6", "max_tokens": 2048, "system": _SYSTEM,
                           "messages": [{"role": "user", "content": prompt}]}
                req = urllib.request.Request("https://api.anthropic.com/v1/messages",
                                             data=json.dumps(payload).encode(),
                                             headers={"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
                with urllib.request.urlopen(req, timeout=60) as r:
                    result = json.loads(r.read())["content"][0]["text"]
            else:
                payload = {"model": "gpt-4o", "max_tokens": 2048,
                           "messages": [{"role": "system", "content": _SYSTEM}, {"role": "user", "content": prompt}]}
                req = urllib.request.Request("https://api.openai.com/v1/chat/completions",
                                             data=json.dumps(payload).encode(),
                                             headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=60) as r:
                    result = json.loads(r.read())["choices"][0]["message"]["content"]
        except Exception as e:
            result = f"Error: {e}"
        self.gen_btn.after(0, lambda: self._on_done(result))

    def _on_done(self, text):
        self.set_output(self.out_box, text)
        self.gen_btn.configure(state="normal", text="Generate Tests  →")
        self.status_lbl.configure(text="✓ Done", text_color=SUCCESS)

    def _fallback(self, code: str, fw: str) -> str:
        return f"""# ⚠ No API key configured — here's a template for your tests.
# Add an API key in Settings to auto-generate tests.

import pytest

# --- Functions under test (paste your module import here) ---
{code.strip()}

# --- Tests ---
class TestYourCode:
    def test_basic(self):
        # TODO: fill in expected values
        pass

    def test_edge_case(self):
        # TODO: test edge cases
        pass

    def test_error_case(self):
        # TODO: test exception handling
        with pytest.raises(Exception):
            pass
"""

    def _copy(self):
        self.copy_to_clipboard(self.out_box, self.out_box.get("1.0", "end").rstrip())

    def _save(self):
        from tkinter import filedialog
        text = self.out_box.get("1.0", "end").rstrip()
        if not text:
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".py",
            filetypes=[("Python", "*.py"), ("All files", "*.*")],
            initialfile="test_generated.py",
        )
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
