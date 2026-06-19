"""Hash Generator — compute cryptographic hashes for text or files."""

import hashlib
import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG3, TEXT, TEXT2, TEXT3, ACCENT, SUCCESS, ERROR, FONT_SM


ALGORITHMS = ["MD5", "SHA-1", "SHA-224", "SHA-256", "SHA-384", "SHA-512",
              "SHA3-256", "SHA3-512", "BLAKE2b", "BLAKE2s"]

ALG_MAP = {
    "MD5": "md5", "SHA-1": "sha1", "SHA-224": "sha224", "SHA-256": "sha256",
    "SHA-384": "sha384", "SHA-512": "sha512", "SHA3-256": "sha3_256",
    "SHA3-512": "sha3_512", "BLAKE2b": "blake2b", "BLAKE2s": "blake2s",
}


class HashGenerator(BaseTool):
    name = "Hash Generator"
    description = "Generate MD5, SHA-256, SHA-512 and other hashes for text or files."
    category = "calculators"
    icon = "#️⃣"
    tags = ["hash", "md5", "sha256", "sha512", "checksum", "crypto", "security"]

    def build(self, parent) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        scroll = ctk.CTkScrollableFrame(frame, fg_color="transparent", scrollbar_button_color=BG3)
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.columnconfigure(0, weight=1)
        pad = {"padx": 24, "sticky": "ew"}

        ctk.CTkLabel(scroll, text="Input text:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=0, column=0, **pad, pady=(18, 3))
        self.input_box = self.make_textbox(scroll, height=120)
        self.input_box.grid(row=1, column=0, **pad, pady=(0, 10))
        self.input_box.insert("end", "Hello, DevDock!")

        # Algorithm grid
        ctk.CTkLabel(scroll, text="Select algorithms:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=2, column=0, **pad, pady=(0, 4))
        alg_grid = ctk.CTkFrame(scroll, fg_color="transparent")
        alg_grid.grid(row=3, column=0, **pad, pady=(0, 10))
        self.alg_vars: dict[str, ctk.BooleanVar] = {}
        cols = 5
        for i, alg in enumerate(ALGORITHMS):
            var = ctk.BooleanVar(value=(alg in ("MD5", "SHA-256", "SHA-512")))
            self.alg_vars[alg] = var
            ctk.CTkCheckBox(alg_grid, text=alg, variable=var,
                            fg_color=ACCENT, hover_color=ACCENT, checkmark_color=BG,
                            text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).grid(
                row=i // cols, column=i % cols, sticky="w", padx=6, pady=2)

        # Encoding
        enc_row = ctk.CTkFrame(scroll, fg_color="transparent")
        enc_row.grid(row=4, column=0, **pad, pady=(0, 10))
        ctk.CTkLabel(enc_row, text="Input encoding:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 8))
        self.enc_combo = self.make_combo(enc_row, ["UTF-8", "ASCII", "Latin-1"], width=120)
        self.enc_combo.set("UTF-8")
        self.enc_combo.pack(side="left", padx=(0, 20))
        ctk.CTkLabel(enc_row, text="Output format:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 8))
        self.out_fmt = self.make_combo(enc_row, ["Lowercase hex", "Uppercase hex", "Base64"], width=160)
        self.out_fmt.set("Lowercase hex")
        self.out_fmt.pack(side="left")

        btn_row = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_row.grid(row=5, column=0, **pad, pady=(0, 10))
        self.make_button(btn_row, "Generate Hashes  →", self._hash_text).pack(side="left", padx=(0, 10))
        self.make_button(btn_row, "Hash File…", self._hash_file, accent=False, width=120).pack(side="left")

        ctk.CTkLabel(scroll, text="Output:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=6, column=0, **pad, pady=(4, 3))
        self.out_box = self.make_textbox(scroll, height=220, readonly=True)
        self.out_box.grid(row=7, column=0, **pad, pady=(0, 6))

        self.make_button(scroll, "Copy All", self._copy, accent=False, width=100).grid(
            row=8, column=0, **pad, pady=(0, 24))

        return frame

    def _compute_hash(self, data: bytes, alg: str) -> str:
        key = ALG_MAP[alg]
        h = hashlib.new(key)
        h.update(data)
        fmt = self.out_fmt.get()
        if "Uppercase" in fmt:
            return h.hexdigest().upper()
        if "Base64" in fmt:
            import base64
            return base64.b64encode(h.digest()).decode()
        return h.hexdigest()

    def _format_output(self, data: bytes) -> str:
        selected = [a for a, v in self.alg_vars.items() if v.get()]
        if not selected:
            return "⚠ Select at least one algorithm."
        lines = [f"{'Algorithm':<12}  {'Hash'}"]
        lines.append("─" * 74)
        for alg in selected:
            try:
                lines.append(f"{alg:<12}  {self._compute_hash(data, alg)}")
            except Exception as e:
                lines.append(f"{alg:<12}  ERROR: {e}")
        return "\n".join(lines)

    def _hash_text(self):
        text = self.get_textbox_text(self.input_box)
        enc = self.enc_combo.get().lower().replace("-", "")
        try:
            data = text.encode(enc, errors="replace")
        except Exception:
            data = text.encode("utf-8", errors="replace")
        self.set_output(self.out_box, self._format_output(data))

    def _hash_file(self):
        from tkinter import filedialog
        path = filedialog.askopenfilename(title="Select file to hash")
        if not path:
            return
        try:
            with open(path, "rb") as f:
                data = f.read()
            self.set_output(self.out_box, f"File: {path}\nSize: {len(data):,} bytes\n\n" + self._format_output(data))
        except Exception as e:
            self.set_output(self.out_box, f"Error reading file: {e}")

    def _copy(self):
        self.copy_to_clipboard(self.out_box, self.out_box.get("1.0", "end").rstrip())
