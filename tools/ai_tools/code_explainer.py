"""Code Explainer — explain what a piece of code does using an AI model."""

import threading
import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG3, TEXT, TEXT2, TEXT3, ACCENT, SUCCESS, ERROR, FONT_SM, FONT_BASE


_SYSTEM = (
    "You are an expert developer. Explain the following code clearly and concisely. "
    "Describe what it does, how it works, any important patterns or caveats. "
    "Use plain English suitable for a developer audience. Format your answer with headings."
)

_EXAMPLE = """\
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)
"""


class CodeExplainer(BaseTool):
    name = "Code Explainer"
    description = "Paste any code and get a clear explanation of what it does."
    category = "ai_tools"
    icon = "🔍"
    tags = ["ai", "explain", "understand", "code", "documentation"]

    def build(self, parent) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        scroll = ctk.CTkScrollableFrame(frame, fg_color="transparent", scrollbar_button_color=BG3)
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.columnconfigure(0, weight=1)
        pad = {"padx": 24, "sticky": "ew"}

        # Language selector
        row0 = ctk.CTkFrame(scroll, fg_color="transparent")
        row0.grid(row=0, column=0, pady=(18, 6), **pad)
        ctk.CTkLabel(row0, text="Language:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 8))
        self.lang_combo = self.make_combo(row0, ["Auto-detect", "Python", "JavaScript", "TypeScript",
                                                  "Go", "Rust", "Java", "C#", "C/C++", "SQL", "Shell"], width=180)
        self.lang_combo.set("Auto-detect")
        self.lang_combo.pack(side="left")

        ctk.CTkLabel(scroll, text="Paste your code:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=1, column=0, **pad, pady=(0, 3))
        self.code_box = self.make_textbox(scroll, height=200)
        self.code_box.grid(row=2, column=0, **pad, pady=(0, 10))
        self.code_box.insert("end", _EXAMPLE)

        btn_row = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_row.grid(row=3, column=0, **pad, pady=(0, 10))
        self.run_btn = self.make_button(btn_row, "Explain Code  →", self._explain)
        self.run_btn.pack(side="left", padx=(0, 10))
        self.status_lbl = ctk.CTkLabel(btn_row, text="", text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM))
        self.status_lbl.pack(side="left")

        ctk.CTkLabel(scroll, text="Explanation:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=4, column=0, **pad, pady=(4, 3))
        self.out_box = self.make_textbox(scroll, height=280, readonly=True)
        self.out_box.grid(row=5, column=0, **pad, pady=(0, 6))

        copy_btn = self.make_button(scroll, "Copy", self._copy, accent=False, width=100)
        copy_btn.grid(row=6, column=0, **pad, pady=(0, 24))

        return frame

    def _explain(self):
        code = self.get_textbox_text(self.code_box)
        if not code.strip():
            self.set_output(self.out_box, "⚠ Please paste some code first.")
            return
        lang = self.lang_combo.get()
        lang_hint = f" The language is {lang}." if lang != "Auto-detect" else ""
        prompt = f"Explain the following code:{lang_hint}\n\n```\n{code}\n```"

        api_key = self.settings.get_api_key("anthropic") if self.settings else ""
        if not api_key:
            api_key = self.settings.get_api_key("openai") if self.settings else ""
            provider = "openai"
        else:
            provider = "anthropic"

        if not api_key:
            # Provide a template-based explanation
            self.set_output(self.out_box, self._offline_explain(code, lang))
            return

        self.run_btn.configure(state="disabled", text="Explaining…")
        self.status_lbl.configure(text="⟳ Calling AI…", text_color=ACCENT)
        threading.Thread(target=self._call_ai, args=(provider, api_key, prompt), daemon=True).start()

    def _call_ai(self, provider, api_key, prompt):
        try:
            if provider == "anthropic":
                import urllib.request, json as _json
                payload = {
                    "model": "claude-sonnet-4-6",
                    "max_tokens": 1024,
                    "system": _SYSTEM,
                    "messages": [{"role": "user", "content": prompt}],
                }
                data = _json.dumps(payload).encode()
                req = urllib.request.Request(
                    "https://api.anthropic.com/v1/messages",
                    data=data,
                    headers={"x-api-key": api_key, "anthropic-version": "2023-06-01", "content-type": "application/json"},
                )
                with urllib.request.urlopen(req, timeout=60) as r:
                    body = _json.loads(r.read())
                result = body["content"][0]["text"]
            else:
                import urllib.request, json as _json
                payload = {
                    "model": "gpt-4o",
                    "messages": [{"role": "system", "content": _SYSTEM}, {"role": "user", "content": prompt}],
                    "max_tokens": 1024,
                }
                data = _json.dumps(payload).encode()
                req = urllib.request.Request(
                    "https://api.openai.com/v1/chat/completions",
                    data=data,
                    headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                )
                with urllib.request.urlopen(req, timeout=60) as r:
                    body = _json.loads(r.read())
                result = body["choices"][0]["message"]["content"]
        except Exception as e:
            result = f"Error calling AI API: {e}"
        self.run_btn.after(0, lambda: self._on_done(result))

    def _on_done(self, text):
        self.set_output(self.out_box, text)
        self.run_btn.configure(state="normal", text="Explain Code  →")
        self.status_lbl.configure(text="✓ Done", text_color=SUCCESS)

    def _offline_explain(self, code: str, lang: str) -> str:
        lines = code.strip().splitlines()
        line_count = len(lines)
        imports = [l.strip() for l in lines if l.strip().startswith(("import ", "from ", "require(", "#include"))]
        funcs = [l.strip() for l in lines if l.strip().startswith(("def ", "function ", "func ", "public ", "private "))]
        out = [
            "⚠  No API key configured — showing a structural analysis instead.",
            "",
            "── Code Summary ──────────────────────────────────────────────",
            f"  Lines of code : {line_count}",
            f"  Language hint : {lang}",
        ]
        if imports:
            out.append(f"  Imports / deps: {', '.join(i.split()[-1].rstrip(';') for i in imports[:6])}")
        if funcs:
            out.append(f"  Functions     : {', '.join(f.split('(')[0].split()[-1] for f in funcs[:6])}")
        out += [
            "",
            "── To get a full AI explanation ──────────────────────────────",
            "  1. Go to Settings → API Keys",
            "  2. Add an Anthropic or OpenAI API key",
            "  3. Run this tool again",
        ]
        return "\n".join(out)

    def _copy(self):
        self.copy_to_clipboard(self.out_box, self.out_box.get("1.0", "end").rstrip())
