"""Code Formatter — format Python with autopep8, JS/CSS with basic indent normalisation."""

import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG3, TEXT, TEXT2, TEXT3, ACCENT, SUCCESS, ERROR, FONT_SM


class CodeFormatter(BaseTool):
    name = "Code Formatter"
    description = "Format Python code with autopep8 or normalise indentation for other languages."
    category = "code_tools"
    icon = "✨"
    tags = ["format", "beautify", "autopep8", "python", "indent", "style"]

    def build(self, parent) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        scroll = ctk.CTkScrollableFrame(frame, fg_color="transparent", scrollbar_button_color=BG3)
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.columnconfigure(0, weight=1)
        pad = {"padx": 24, "sticky": "ew"}

        # Options row
        opts = ctk.CTkFrame(scroll, fg_color="transparent")
        opts.grid(row=0, column=0, pady=(18, 8), **pad)

        ctk.CTkLabel(opts, text="Language:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 8))
        self.lang_combo = self.make_combo(opts, ["Python (autopep8)", "JavaScript", "HTML", "CSS", "JSON", "SQL"], width=200)
        self.lang_combo.set("Python (autopep8)")
        self.lang_combo.pack(side="left", padx=(0, 20))

        ctk.CTkLabel(opts, text="Indent size:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 8))
        self.indent_combo = self.make_combo(opts, ["2", "4", "8"], width=80)
        self.indent_combo.set("4")
        self.indent_combo.pack(side="left")

        # Input
        ctk.CTkLabel(scroll, text="Input code:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=1, column=0, **pad, pady=(0, 3))
        self.input_box = self.make_textbox(scroll, height=220)
        self.input_box.grid(row=2, column=0, **pad, pady=(0, 10))
        self.input_box.insert("end", "def hello(name):\n  x = {'a':1,'b':2}\n  print(f'Hello {name}')\n  return x\n")

        btn_row = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_row.grid(row=3, column=0, **pad, pady=(0, 10))
        self.fmt_btn = self.make_button(btn_row, "Format Code  →", self._format)
        self.fmt_btn.pack(side="left", padx=(0, 10))
        self.status_lbl = ctk.CTkLabel(btn_row, text="", text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM))
        self.status_lbl.pack(side="left")

        ctk.CTkLabel(scroll, text="Formatted output:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=4, column=0, **pad, pady=(0, 3))
        self.out_box = self.make_textbox(scroll, height=220, readonly=True)
        self.out_box.grid(row=5, column=0, **pad, pady=(0, 6))

        btns = ctk.CTkFrame(scroll, fg_color="transparent")
        btns.grid(row=6, column=0, **pad, pady=(0, 24))
        self.make_button(btns, "Copy", self._copy, accent=False, width=100).pack(side="left", padx=(0, 8))
        self.make_button(btns, "Replace Input", self._replace, accent=False, width=140).pack(side="left")

        return frame

    def _format(self):
        code = self.get_textbox_text(self.input_box)
        if not code.strip():
            self.status_lbl.configure(text="⚠ No code entered", text_color=ERROR)
            return
        lang = self.lang_combo.get()
        indent = int(self.indent_combo.get())

        if "Python" in lang:
            result, ok = self._format_python(code, indent)
        elif lang == "JSON":
            result, ok = self._format_json(code, indent)
        else:
            result, ok = self._format_generic(code, indent), True

        if ok:
            self.set_output(self.out_box, result)
            self.status_lbl.configure(text="✓ Formatted", text_color=SUCCESS)
        else:
            self.set_output(self.out_box, result)
            self.status_lbl.configure(text="⚠ Error during formatting", text_color=ERROR)

    def _format_python(self, code: str, indent: int):
        try:
            import autopep8
            opts = {"max_line_length": 100, "indent_size": indent}
            result = autopep8.fix_code(code, options=opts)
            return result, True
        except ImportError:
            # Fall back to basic normalisation
            return self._normalise_indent(code, indent), True
        except Exception as e:
            return f"Formatting error: {e}", False

    def _format_json(self, code: str, indent: int):
        import json
        try:
            obj = json.loads(code)
            return json.dumps(obj, indent=indent, ensure_ascii=False), True
        except json.JSONDecodeError as e:
            return f"Invalid JSON: {e}", False

    def _format_generic(self, code: str, indent: int) -> str:
        return self._normalise_indent(code, indent)

    @staticmethod
    def _normalise_indent(code: str, indent_size: int) -> str:
        lines, result = code.splitlines(), []
        indent_char = " " * indent_size
        for line in lines:
            stripped = line.lstrip()
            original_indent = len(line) - len(stripped)
            # Estimate depth by dividing original spaces by most common indent size (guess 2 or 4)
            depth = original_indent // max(1, min(original_indent, 2) or 4)
            result.append(indent_char * depth + stripped)
        return "\n".join(result)

    def _copy(self):
        self.copy_to_clipboard(self.out_box, self.out_box.get("1.0", "end").rstrip())

    def _replace(self):
        text = self.out_box.get("1.0", "end").rstrip()
        if text:
            self.input_box.delete("1.0", "end")
            self.input_box.insert("end", text)
