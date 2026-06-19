"""Bug Finder — review code for bugs, vulnerabilities, and logic errors."""

import threading
import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG3, TEXT, TEXT2, TEXT3, ACCENT, SUCCESS, FONT_SM


_SYSTEM = (
    "You are a senior code reviewer and security expert. Analyse the provided code for: "
    "1) logic errors and bugs, 2) security vulnerabilities, 3) performance issues, "
    "4) code quality issues. For each issue found, state: Location, Severity (Critical/High/Medium/Low), "
    "Description, and a Fix. Be thorough but concise."
)


class BugFinder(BaseTool):
    name = "Bug Finder"
    description = "Scan code for bugs, security vulnerabilities, and logic errors using AI."
    category = "ai_tools"
    icon = "🐛"
    tags = ["ai", "bugs", "security", "review", "code quality", "vulnerabilities"]

    def build(self, parent) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        scroll = ctk.CTkScrollableFrame(frame, fg_color="transparent", scrollbar_button_color=BG3)
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.columnconfigure(0, weight=1)
        pad = {"padx": 24, "sticky": "ew"}

        # Language
        lang_row = ctk.CTkFrame(scroll, fg_color="transparent")
        lang_row.grid(row=0, column=0, pady=(18, 6), **pad)
        ctk.CTkLabel(lang_row, text="Language:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 8))
        self.lang_combo = self.make_combo(lang_row, ["Auto-detect", "Python", "JavaScript", "TypeScript",
                                                      "Go", "Java", "C#", "SQL", "Shell"], width=180)
        self.lang_combo.set("Auto-detect")
        self.lang_combo.pack(side="left")

        ctk.CTkLabel(scroll, text="Paste code to review:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=1, column=0, **pad, pady=(0, 3))
        self.code_box = self.make_textbox(scroll, height=220)
        self.code_box.grid(row=2, column=0, **pad, pady=(0, 10))
        self.code_box.insert("end", "def get_user(db, user_id):\n    query = f\"SELECT * FROM users WHERE id = {user_id}\"\n    return db.execute(query).fetchone()\n")

        btn_row = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_row.grid(row=3, column=0, **pad, pady=(0, 10))
        self.scan_btn = self.make_button(btn_row, "Find Bugs  →", self._scan)
        self.scan_btn.pack(side="left", padx=(0, 10))
        self.status_lbl = ctk.CTkLabel(btn_row, text="", text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM))
        self.status_lbl.pack(side="left")

        ctk.CTkLabel(scroll, text="Results:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=4, column=0, **pad, pady=(4, 3))
        self.out_box = self.make_textbox(scroll, height=280, readonly=True)
        self.out_box.grid(row=5, column=0, **pad, pady=(0, 6))

        self.make_button(scroll, "Copy", self._copy, accent=False, width=100).grid(
            row=6, column=0, **pad, pady=(0, 24))

        return frame

    def _scan(self):
        code = self.get_textbox_text(self.code_box)
        if not code.strip():
            self.set_output(self.out_box, "⚠ Paste some code to review.")
            return
        api_key = self.settings.get_api_key("anthropic") if self.settings else ""
        provider = "anthropic"
        if not api_key:
            api_key = self.settings.get_api_key("openai") if self.settings else ""
            provider = "openai"
        if not api_key:
            # Offline static analysis
            self.set_output(self.out_box, self._offline_scan(code))
            return
        lang = self.lang_combo.get()
        prompt = f"Language: {lang}\n\nCode:\n```\n{code}\n```"
        self.scan_btn.configure(state="disabled", text="Scanning…")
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
        self.scan_btn.after(0, lambda: self._on_done(result))

    def _on_done(self, text):
        self.set_output(self.out_box, text)
        self.scan_btn.configure(state="normal", text="Find Bugs  →")
        self.status_lbl.configure(text="✓ Scan complete", text_color=SUCCESS)

    def _offline_scan(self, code: str) -> str:
        issues = []
        lines = code.splitlines()
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            if "f\"" in line and "SELECT" in line or "f'" in line and "SELECT" in line:
                issues.append(f"Line {i} [CRITICAL] SQL Injection — f-string used to build SQL query. Use parameterised queries.")
            if "eval(" in stripped:
                issues.append(f"Line {i} [CRITICAL] Code Injection — eval() is dangerous with untrusted input.")
            if "exec(" in stripped:
                issues.append(f"Line {i} [HIGH] Code Injection — exec() with untrusted input is dangerous.")
            if "password" in stripped.lower() and "=" in stripped and not stripped.startswith("#"):
                issues.append(f"Line {i} [HIGH] Hardcoded credential — avoid storing passwords in source code.")
            if "subprocess" in stripped and "shell=True" in stripped:
                issues.append(f"Line {i} [HIGH] Shell injection risk — shell=True with subprocess and user input.")
            if "except:" in stripped and "except Exception" not in stripped:
                issues.append(f"Line {i} [MEDIUM] Bare except — catches all exceptions including SystemExit. Specify exception types.")
            if "TODO" in stripped or "FIXME" in stripped or "HACK" in stripped:
                issues.append(f"Line {i} [LOW] Unfinished code — {stripped[:60]}")
        if not issues:
            return "✓ No obvious issues detected by static analysis.\n\nNote: Add an API key in Settings for a deep AI-powered review."
        header = f"⚠ Found {len(issues)} issue(s) (static analysis — add API key for AI review):\n\n"
        return header + "\n\n".join(issues)

    def _copy(self):
        self.copy_to_clipboard(self.out_box, self.out_box.get("1.0", "end").rstrip())
