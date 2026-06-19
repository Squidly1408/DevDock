"""Regex Generator — describe a pattern in plain English and get a working regex."""

import re
import threading
import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG3, TEXT, TEXT2, TEXT3, ACCENT, SUCCESS, ERROR, FONT_SM, FONT_BASE


# Common pre-built patterns the tool can suggest without AI
COMMON_PATTERNS = {
    "Email address":             r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}",
    "URL":                       r"https?://[^\s/$.?#].[^\s]*",
    "IPv4 address":              r"\b(?:\d{1,3}\.){3}\d{1,3}\b",
    "Phone (US)":                r"\+?1?\s*\(?\d{3}\)?[\s.\-]?\d{3}[\s.\-]?\d{4}",
    "Date (YYYY-MM-DD)":         r"\d{4}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])",
    "Date (DD/MM/YYYY)":         r"(?:0[1-9]|[12]\d|3[01])/(?:0[1-9]|1[0-2])/\d{4}",
    "Time (HH:MM)":              r"\b(?:[01]\d|2[0-3]):[0-5]\d\b",
    "Hex colour (#RRGGBB)":      r"#(?:[0-9a-fA-F]{3}){1,2}\b",
    "UUID v4":                   r"[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}",
    "Semantic version":          r"\bv?\d+\.\d+\.\d+(?:[-+][^\s]*)?\b",
    "Credit card (generic)":     r"\b\d{4}[\s\-]?\d{4}[\s\-]?\d{4}[\s\-]?\d{4}\b",
    "Postal code (UK)":          r"[A-Z]{1,2}\d[A-Z\d]? \d[A-Z]{2}",
    "HTML tag":                  r"</?[a-zA-Z][a-zA-Z0-9]*(?:\s[^>]*)?>",
    "Markdown heading":          r"^#{1,6}\s.+",
    "Python variable name":      r"\b[a-zA-Z_][a-zA-Z0-9_]*\b",
    "Whole number":              r"-?\d+",
    "Decimal number":            r"-?\d+(?:\.\d+)?",
    "Whitespace line (empty)":   r"^\s*$",
    "Duplicate words":           r"\b(\w+)\s+\1\b",
}


class RegexGenerator(BaseTool):
    name = "Regex Generator"
    description = "Pick a common pattern or describe one in plain English to get a working regex."
    category = "ai_tools"
    icon = ".*"
    tags = ["regex", "pattern", "match", "search", "ai", "regular expression"]

    def build(self, parent) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        scroll = ctk.CTkScrollableFrame(frame, fg_color="transparent", scrollbar_button_color=BG3)
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.columnconfigure(0, weight=1)
        pad = {"padx": 24, "sticky": "ew"}

        # Quick-pick
        ctk.CTkLabel(scroll, text="Quick-pick a common pattern:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=0, column=0, **pad, pady=(18, 3))
        self.quick_combo = self.make_combo(scroll, list(COMMON_PATTERNS.keys()), width=340)
        self.quick_combo.set(list(COMMON_PATTERNS.keys())[0])
        self.quick_combo.grid(row=1, column=0, **pad, pady=(0, 6))
        self.make_button(scroll, "Use This Pattern", self._use_quick, accent=False, width=180).grid(
            row=2, column=0, **pad, pady=(0, 12))

        ctk.CTkFrame(scroll, fg_color="#333333", height=1).grid(row=3, column=0, **pad, pady=(0, 12))

        # Describe in English
        ctk.CTkLabel(scroll, text="Or describe your pattern in plain English (AI):", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=4, column=0, **pad, pady=(0, 3))
        self.desc_entry = self.make_entry(scroll, placeholder="e.g. US phone number with dashes, 4-digit PIN, etc.")
        self.desc_entry.grid(row=5, column=0, **pad, pady=(0, 8))

        gen_row = ctk.CTkFrame(scroll, fg_color="transparent")
        gen_row.grid(row=6, column=0, **pad, pady=(0, 10))
        self.ai_btn = self.make_button(gen_row, "Generate with AI  →", self._generate_ai)
        self.ai_btn.pack(side="left", padx=(0, 10))
        self.status_lbl = ctk.CTkLabel(gen_row, text="", text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM))
        self.status_lbl.pack(side="left")

        ctk.CTkLabel(scroll, text="Regex pattern:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=7, column=0, **pad, pady=(0, 3))
        self.pattern_entry = self.make_entry(scroll, placeholder="pattern will appear here")
        self.pattern_entry.grid(row=8, column=0, **pad, pady=(0, 8))

        # Test input
        ctk.CTkLabel(scroll, text="Test string:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=9, column=0, **pad, pady=(0, 3))
        self.test_box = self.make_textbox(scroll, height=90)
        self.test_box.grid(row=10, column=0, **pad, pady=(0, 6))
        self.test_box.insert("end", "user@example.com\nnot-an-email\ntest.name@company.co.uk")

        self.make_button(scroll, "Test Pattern", self._test, accent=False, width=140).grid(
            row=11, column=0, **pad, pady=(0, 6))

        ctk.CTkLabel(scroll, text="Matches:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=12, column=0, **pad, pady=(0, 3))
        self.result_box = self.make_textbox(scroll, height=120, readonly=True)
        self.result_box.grid(row=13, column=0, **pad, pady=(0, 24))

        return frame

    def _use_quick(self):
        name = self.quick_combo.get()
        pattern = COMMON_PATTERNS.get(name, "")
        self.pattern_entry.delete(0, "end")
        self.pattern_entry.insert(0, pattern)

    def _generate_ai(self):
        desc = self.desc_entry.get().strip()
        if not desc:
            self.set_output(self.result_box, "⚠ Describe the pattern first.")
            return
        api_key = self.settings.get_api_key("anthropic") if self.settings else ""
        provider = "anthropic"
        if not api_key:
            api_key = self.settings.get_api_key("openai") if self.settings else ""
            provider = "openai"
        if not api_key:
            self.set_output(self.result_box, "⚠ No API key configured. Use quick-pick or go to Settings → API Keys.")
            return
        self.ai_btn.configure(state="disabled", text="Generating…")
        threading.Thread(target=self._call_ai, args=(provider, api_key, desc), daemon=True).start()

    def _call_ai(self, provider, key, desc):
        prompt = (
            f"Write a single-line regex pattern (no flags, no delimiters, no explanation) for: {desc}. "
            "Reply with ONLY the regex pattern, nothing else."
        )
        try:
            import urllib.request, json
            if provider == "anthropic":
                payload = {"model": "claude-sonnet-4-6", "max_tokens": 256,
                           "messages": [{"role": "user", "content": prompt}]}
                req = urllib.request.Request("https://api.anthropic.com/v1/messages",
                                             data=json.dumps(payload).encode(),
                                             headers={"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
                with urllib.request.urlopen(req, timeout=30) as r:
                    result = json.loads(r.read())["content"][0]["text"].strip()
            else:
                payload = {"model": "gpt-4o", "max_tokens": 256,
                           "messages": [{"role": "user", "content": prompt}]}
                req = urllib.request.Request("https://api.openai.com/v1/chat/completions",
                                             data=json.dumps(payload).encode(),
                                             headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=30) as r:
                    result = json.loads(r.read())["choices"][0]["message"]["content"].strip()
        except Exception as e:
            result = None
            err = str(e)
        if result:
            self.ai_btn.after(0, lambda: self._set_pattern(result))
        else:
            self.ai_btn.after(0, lambda: self.set_output(self.result_box, f"Error: {err}"))
        self.ai_btn.after(0, lambda: self.ai_btn.configure(state="normal", text="Generate with AI  →"))

    def _set_pattern(self, pattern: str):
        self.pattern_entry.delete(0, "end")
        self.pattern_entry.insert(0, pattern)
        self.status_lbl.configure(text="✓ Pattern generated", text_color=SUCCESS)

    def _test(self):
        pattern = self.pattern_entry.get().strip()
        test_text = self.get_textbox_text(self.test_box)
        if not pattern:
            self.set_output(self.result_box, "⚠ Enter a regex pattern first.")
            return
        try:
            compiled = re.compile(pattern)
        except re.error as e:
            self.set_output(self.result_box, f"⚠ Invalid regex: {e}")
            return
        lines = test_text.splitlines()
        lines_matched, all_matches = [], []
        for line in lines:
            matches = compiled.findall(line)
            if matches:
                lines_matched.append(f"✓ {line!r}  →  {matches}")
            else:
                all_matches.append(f"✗ {line!r}")
        out = "\n".join(lines_matched + all_matches) if (lines_matched or all_matches) else "No input provided."
        self.set_output(self.result_box, f"Pattern: {pattern}\n\n{out}")
