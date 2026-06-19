"""AI API Playground — send custom prompts to Anthropic or OpenAI."""

import threading
import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import (
    BG, BG2, BG3, BG4, BORDER, TEXT, TEXT2, TEXT3,
    ACCENT, ACCENT2, SUCCESS, ERROR, WARNING, FONT_SM, FONT_BASE,
)


class ApiPlayground(BaseTool):
    name = "AI API Playground"
    description = "Send prompts directly to Anthropic or OpenAI and see raw responses."
    category = "ai_tools"
    icon = "🧪"
    tags = ["ai", "api", "anthropic", "openai", "playground", "test"]

    def build(self, parent) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(parent, fg_color=BG, corner_radius=0)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        scroll = ctk.CTkScrollableFrame(frame, fg_color=BG, scrollbar_button_color=BG3)
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.columnconfigure(0, weight=1)

        pad = {"padx": 24, "sticky": "ew"}

        # Provider row
        provider_row = ctk.CTkFrame(scroll, fg_color="transparent")
        provider_row.grid(row=0, column=0, pady=(18, 6), **pad)
        provider_row.columnconfigure(1, weight=1)
        ctk.CTkLabel(provider_row, text="Provider:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).grid(row=0, column=0, padx=(0, 10))
        self.provider_var = ctk.StringVar(value="Anthropic")
        self.provider_combo = self.make_combo(provider_row, ["Anthropic", "OpenAI"], variable=self.provider_var, width=160)
        self.provider_combo.grid(row=0, column=1, sticky="w")

        # Model row
        model_row = ctk.CTkFrame(scroll, fg_color="transparent")
        model_row.grid(row=1, column=0, pady=(0, 6), **pad)
        model_row.columnconfigure(1, weight=1)
        ctk.CTkLabel(model_row, text="Model:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).grid(row=0, column=0, padx=(0, 10))
        self.model_entry = self.make_entry(model_row, placeholder="e.g. claude-sonnet-4-6 or gpt-4o")
        self.model_entry.grid(row=0, column=1, sticky="ew")

        # System prompt
        ctk.CTkLabel(scroll, text="System Prompt (optional):", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=2, column=0, **pad, pady=(0, 3))
        self.system_box = self.make_textbox(scroll, height=70)
        self.system_box.grid(row=3, column=0, **pad, pady=(0, 10))

        # User prompt
        ctk.CTkLabel(scroll, text="User Prompt:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=4, column=0, **pad, pady=(0, 3))
        self.prompt_box = self.make_textbox(scroll, height=120)
        self.prompt_box.grid(row=5, column=0, **pad, pady=(0, 10))

        # Params row
        params_row = ctk.CTkFrame(scroll, fg_color="transparent")
        params_row.grid(row=6, column=0, **pad, pady=(0, 10))
        ctk.CTkLabel(params_row, text="Max tokens:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 6))
        self.max_tokens_entry = self.make_entry(params_row, placeholder="1024", width=90)
        self.max_tokens_entry.pack(side="left", padx=(0, 16))
        ctk.CTkLabel(params_row, text="Temperature:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 6))
        self.temp_entry = self.make_entry(params_row, placeholder="0.7", width=80)
        self.temp_entry.pack(side="left")

        # Send button
        btn_row = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_row.grid(row=7, column=0, **pad, pady=(0, 10))
        self.send_btn = self.make_button(btn_row, "Send Request  →", self._send)
        self.send_btn.pack(side="left", padx=(0, 10))
        self.status_label = ctk.CTkLabel(btn_row, text="", text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM))
        self.status_label.pack(side="left")

        # Response
        ctk.CTkLabel(scroll, text="Response:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=8, column=0, **pad, pady=(4, 3))
        self.response_box = self.make_textbox(scroll, height=260, readonly=True)
        self.response_box.grid(row=9, column=0, **pad, pady=(0, 6))

        copy_btn = self.make_button(scroll, "Copy Response", self._copy, accent=False, width=140)
        copy_btn.grid(row=10, column=0, **pad, pady=(0, 24))

        return frame

    def _send(self):
        prompt = self.get_textbox_text(self.prompt_box)
        if not prompt:
            self.set_output(self.response_box, "⚠ Enter a prompt first.")
            return
        provider = self.provider_var.get()
        api_key = self.settings.get_api_key(provider.lower()) if self.settings else ""
        if not api_key:
            self.set_output(
                self.response_box,
                f"⚠ No {provider} API key configured.\n\nGo to Settings → API Keys to add your key."
            )
            return
        self.send_btn.configure(state="disabled", text="Sending…")
        self.status_label.configure(text="⟳ Calling API…", text_color=ACCENT)
        threading.Thread(target=self._call_api, args=(provider, api_key, prompt), daemon=True).start()

    def _call_api(self, provider: str, api_key: str, prompt: str):
        system = self.get_textbox_text(self.system_box)
        model_raw = self.model_entry.get().strip()
        max_tokens = int(self.max_tokens_entry.get().strip() or "1024")
        temperature = float(self.temp_entry.get().strip() or "0.7")
        try:
            if provider == "Anthropic":
                result = self._call_anthropic(api_key, prompt, system, model_raw or "claude-sonnet-4-6", max_tokens, temperature)
            else:
                result = self._call_openai(api_key, prompt, system, model_raw or "gpt-4o", max_tokens, temperature)
        except Exception as exc:
            result = f"Error: {exc}"
        self.send_btn.after(0, lambda: self._on_response(result))

    def _call_anthropic(self, key, prompt, system, model, max_tokens, temperature) -> str:
        import urllib.request, json
        payload = {
            "model": model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": [{"role": "user", "content": prompt}],
        }
        if system:
            payload["system"] = system
        data = json.dumps(payload).encode()
        req = urllib.request.Request(
            "https://api.anthropic.com/v1/messages",
            data=data,
            headers={
                "x-api-key": key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            body = json.loads(resp.read())
        return body["content"][0]["text"]

    def _call_openai(self, key, prompt, system, model, max_tokens, temperature) -> str:
        import urllib.request, json
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        payload = {"model": model, "messages": messages, "max_tokens": max_tokens, "temperature": temperature}
        data = json.dumps(payload).encode()
        req = urllib.request.Request(
            "https://api.openai.com/v1/chat/completions",
            data=data,
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            body = json.loads(resp.read())
        return body["choices"][0]["message"]["content"]

    def _on_response(self, text: str):
        self.set_output(self.response_box, text)
        self.send_btn.configure(state="normal", text="Send Request  →")
        self.status_label.configure(text="✓ Done", text_color=SUCCESS)

    def _copy(self):
        text = self.response_box.get("1.0", "end").rstrip()
        self.copy_to_clipboard(self.response_box, text)
