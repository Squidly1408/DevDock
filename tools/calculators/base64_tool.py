"""Base64 Encoder / Decoder."""

import base64
import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG3, TEXT, TEXT2, TEXT3, ACCENT, SUCCESS, ERROR, FONT_SM


class Base64Tool(BaseTool):
    name = "Base64 Encoder/Decoder"
    description = "Encode or decode text and files with Base64."
    category = "calculators"
    icon = "🔐"
    tags = ["base64", "encode", "decode", "binary", "text", "utility"]

    def build(self, parent) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        scroll = ctk.CTkScrollableFrame(frame, fg_color="transparent", scrollbar_button_color=BG3)
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.columnconfigure(0, weight=1)
        pad = {"padx": 24, "sticky": "ew"}

        # Mode
        mode_row = ctk.CTkFrame(scroll, fg_color="transparent")
        mode_row.grid(row=0, column=0, pady=(18, 8), **pad)
        ctk.CTkLabel(mode_row, text="Mode:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 10))
        self.mode_var = ctk.StringVar(value="Encode")
        for opt in ["Encode", "Decode"]:
            ctk.CTkRadioButton(mode_row, text=opt, variable=self.mode_var, value=opt,
                               fg_color=ACCENT, hover_color=ACCENT,
                               text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 16))

        # Variant
        var_row = ctk.CTkFrame(scroll, fg_color="transparent")
        var_row.grid(row=1, column=0, pady=(0, 8), **pad)
        ctk.CTkLabel(var_row, text="Variant:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 10))
        self.variant_combo = self.make_combo(var_row, ["Standard (RFC 4648)", "URL-safe", "No padding"], width=220)
        self.variant_combo.set("Standard (RFC 4648)")
        self.variant_combo.pack(side="left")

        ctk.CTkLabel(scroll, text="Input:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=2, column=0, **pad, pady=(0, 3))
        self.input_box = self.make_textbox(scroll, height=140)
        self.input_box.grid(row=3, column=0, **pad, pady=(0, 10))
        self.input_box.insert("end", "Hello, DevDock!")

        btn_row = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_row.grid(row=4, column=0, **pad, pady=(0, 10))
        self.make_button(btn_row, "Encode / Decode  →", self._run).pack(side="left", padx=(0, 10))
        self.status_lbl = ctk.CTkLabel(btn_row, text="", text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM))
        self.status_lbl.pack(side="left")

        ctk.CTkLabel(scroll, text="Output:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=5, column=0, **pad, pady=(0, 3))
        self.out_box = self.make_textbox(scroll, height=140, readonly=True)
        self.out_box.grid(row=6, column=0, **pad, pady=(0, 6))

        btns = ctk.CTkFrame(scroll, fg_color="transparent")
        btns.grid(row=7, column=0, **pad, pady=(0, 10))
        self.make_button(btns, "Copy", self._copy, accent=False, width=100).pack(side="left", padx=(0, 8))
        self.make_button(btns, "Encode File…", self._encode_file, accent=False, width=140).pack(side="left")

        return frame

    def _run(self):
        text = self.get_textbox_text(self.input_box)
        if not text.strip():
            self.status_lbl.configure(text="⚠ No input", text_color=ERROR)
            return
        mode = self.mode_var.get()
        variant = self.variant_combo.get()
        try:
            if mode == "Encode":
                raw = text.encode("utf-8")
                if "URL-safe" in variant:
                    result = base64.urlsafe_b64encode(raw).decode()
                elif "No padding" in variant:
                    result = base64.b64encode(raw).decode().rstrip("=")
                else:
                    result = base64.b64encode(raw).decode()
            else:
                # Add padding if missing
                padded = text.strip() + "=" * (4 - len(text.strip()) % 4) if len(text.strip()) % 4 else text.strip()
                if "URL-safe" in variant:
                    result = base64.urlsafe_b64decode(padded).decode("utf-8", errors="replace")
                else:
                    result = base64.b64decode(padded).decode("utf-8", errors="replace")
            self.set_output(self.out_box, result)
            self.status_lbl.configure(text=f"✓ {mode}d", text_color=SUCCESS)
        except Exception as e:
            self.set_output(self.out_box, f"Error: {e}")
            self.status_lbl.configure(text="⚠ Failed", text_color=ERROR)

    def _encode_file(self):
        from tkinter import filedialog
        path = filedialog.askopenfilename(title="Select file to Base64 encode")
        if not path:
            return
        try:
            with open(path, "rb") as f:
                data = f.read()
            result = base64.b64encode(data).decode()
            self.set_output(self.out_box, result)
            self.status_lbl.configure(text=f"✓ Encoded {len(data)} bytes", text_color=SUCCESS)
        except Exception as e:
            self.status_lbl.configure(text=f"⚠ Error: {e}", text_color=ERROR)

    def _copy(self):
        self.copy_to_clipboard(self.out_box, self.out_box.get("1.0", "end").rstrip())
