"""Data Converter — convert between JSON, YAML, XML, CSV, and TOML."""

import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG3, TEXT, TEXT2, TEXT3, ACCENT, SUCCESS, ERROR, FONT_SM


FORMATS = ["JSON", "YAML", "XML", "CSV", "TOML"]


class DataConverter(BaseTool):
    name = "Data Converter"
    description = "Convert data between JSON, YAML, XML, CSV and TOML formats."
    category = "code_tools"
    icon = "🔄"
    tags = ["json", "yaml", "xml", "csv", "toml", "convert", "transform", "data"]

    def build(self, parent) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        scroll = ctk.CTkScrollableFrame(frame, fg_color="transparent", scrollbar_button_color=BG3)
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.columnconfigure(0, weight=1)
        pad = {"padx": 24, "sticky": "ew"}

        # From / To row
        fmt_row = ctk.CTkFrame(scroll, fg_color="transparent")
        fmt_row.grid(row=0, column=0, pady=(18, 10), **pad)
        ctk.CTkLabel(fmt_row, text="From:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 8))
        self.from_combo = self.make_combo(fmt_row, FORMATS, width=130)
        self.from_combo.set("JSON")
        self.from_combo.pack(side="left", padx=(0, 16))
        ctk.CTkLabel(fmt_row, text="→  To:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 8))
        self.to_combo = self.make_combo(fmt_row, FORMATS, width=130)
        self.to_combo.set("YAML")
        self.to_combo.pack(side="left")

        ctk.CTkLabel(scroll, text="Input:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=1, column=0, **pad, pady=(0, 3))
        self.input_box = self.make_textbox(scroll, height=200)
        self.input_box.grid(row=2, column=0, **pad, pady=(0, 10))
        self.input_box.insert("end", '{\n  "name": "DevDock",\n  "version": "1.0.0",\n  "features": ["AI", "Code", "Files"]\n}')

        btn_row = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_row.grid(row=3, column=0, **pad, pady=(0, 10))
        self.conv_btn = self.make_button(btn_row, "Convert  →", self._convert)
        self.conv_btn.pack(side="left", padx=(0, 10))
        self.status_lbl = ctk.CTkLabel(btn_row, text="", text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM))
        self.status_lbl.pack(side="left")

        ctk.CTkLabel(scroll, text="Output:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=4, column=0, **pad, pady=(0, 3))
        self.out_box = self.make_textbox(scroll, height=200, readonly=True)
        self.out_box.grid(row=5, column=0, **pad, pady=(0, 6))

        btns = ctk.CTkFrame(scroll, fg_color="transparent")
        btns.grid(row=6, column=0, **pad, pady=(0, 24))
        self.make_button(btns, "Copy", self._copy, accent=False, width=100).pack(side="left", padx=(0, 8))
        self.make_button(btns, "Save output", self._save, accent=False, width=120).pack(side="left")

        return frame

    def _convert(self):
        text = self.get_textbox_text(self.input_box)
        from_fmt = self.from_combo.get()
        to_fmt = self.to_combo.get()
        if not text.strip():
            self.status_lbl.configure(text="⚠ No input", text_color=ERROR)
            return
        try:
            obj = self._parse(text, from_fmt)
            result = self._serialise(obj, to_fmt)
            self.set_output(self.out_box, result)
            self.status_lbl.configure(text=f"✓ {from_fmt} → {to_fmt}", text_color=SUCCESS)
        except Exception as e:
            self.set_output(self.out_box, f"Error: {e}")
            self.status_lbl.configure(text="⚠ Conversion failed", text_color=ERROR)

    # ── Parsing ───────────────────────────────────────────────────────────────

    def _parse(self, text: str, fmt: str):
        if fmt == "JSON":
            import json
            return json.loads(text)
        if fmt == "YAML":
            import yaml
            return yaml.safe_load(text)
        if fmt == "XML":
            return self._parse_xml(text)
        if fmt == "CSV":
            return self._parse_csv(text)
        if fmt == "TOML":
            try:
                import tomllib
                return tomllib.loads(text)
            except ImportError:
                import tomli
                return tomli.loads(text)
        raise ValueError(f"Unknown format: {fmt}")

    def _parse_xml(self, text: str):
        from xml.etree import ElementTree as ET
        def elem_to_dict(elem):
            d = {}
            if elem.attrib:
                d["@attributes"] = dict(elem.attrib)
            children = list(elem)
            if children:
                child_dict = {}
                for child in children:
                    child_data = elem_to_dict(child)
                    if child.tag in child_dict:
                        if not isinstance(child_dict[child.tag], list):
                            child_dict[child.tag] = [child_dict[child.tag]]
                        child_dict[child.tag].append(child_data)
                    else:
                        child_dict[child.tag] = child_data
                d.update(child_dict)
            elif elem.text and elem.text.strip():
                return elem.text.strip()
            return d or (elem.text or "")
        root = ET.fromstring(text)
        return {root.tag: elem_to_dict(root)}

    def _parse_csv(self, text: str):
        import csv, io
        reader = csv.DictReader(io.StringIO(text))
        return list(reader)

    # ── Serialisation ─────────────────────────────────────────────────────────

    def _serialise(self, obj, fmt: str) -> str:
        if fmt == "JSON":
            import json
            return json.dumps(obj, indent=2, ensure_ascii=False)
        if fmt == "YAML":
            import yaml
            return yaml.dump(obj, default_flow_style=False, allow_unicode=True)
        if fmt == "XML":
            return self._to_xml(obj)
        if fmt == "CSV":
            return self._to_csv(obj)
        if fmt == "TOML":
            return self._to_toml(obj)
        raise ValueError(f"Unknown format: {fmt}")

    def _to_xml(self, obj, root_tag: str = "root", indent: int = 0) -> str:
        prefix = "  " * indent
        if isinstance(obj, dict):
            lines = [f"{prefix}<{root_tag}>"]
            for k, v in obj.items():
                lines.append(self._to_xml(v, k, indent + 1))
            lines.append(f"{prefix}</{root_tag}>")
            return "\n".join(lines)
        if isinstance(obj, list):
            return "\n".join(self._to_xml(item, root_tag, indent) for item in obj)
        return f"{prefix}<{root_tag}>{obj}</{root_tag}>"

    def _to_csv(self, obj) -> str:
        import csv, io
        if isinstance(obj, list) and obj and isinstance(obj[0], dict):
            out = io.StringIO()
            writer = csv.DictWriter(out, fieldnames=list(obj[0].keys()))
            writer.writeheader()
            writer.writerows(obj)
            return out.getvalue()
        raise ValueError("CSV export requires a list of dicts (array of objects).")

    def _to_toml(self, obj) -> str:
        # Simple TOML serialisation for dicts with primitive values
        lines = []
        for k, v in obj.items():
            if isinstance(v, str):
                lines.append(f'{k} = "{v}"')
            elif isinstance(v, bool):
                lines.append(f"{k} = {str(v).lower()}")
            elif isinstance(v, (int, float)):
                lines.append(f"{k} = {v}")
            elif isinstance(v, list):
                parts = ", ".join(f'"{i}"' if isinstance(i, str) else str(i) for i in v)
                lines.append(f"{k} = [{parts}]")
            elif isinstance(v, dict):
                lines.append(f"\n[{k}]")
                for kk, vv in v.items():
                    lines.append(f'{kk} = "{vv}"' if isinstance(vv, str) else f"{kk} = {vv}")
        return "\n".join(lines)

    def _copy(self):
        self.copy_to_clipboard(self.out_box, self.out_box.get("1.0", "end").rstrip())

    def _save(self):
        from tkinter import filedialog
        text = self.out_box.get("1.0", "end").rstrip()
        if not text:
            return
        fmt = self.to_combo.get().lower()
        ext_map = {"json": ".json", "yaml": ".yaml", "xml": ".xml", "csv": ".csv", "toml": ".toml"}
        ext = ext_map.get(fmt, ".txt")
        path = filedialog.asksaveasfilename(defaultextension=ext,
                                            filetypes=[(fmt.upper(), f"*{ext}"), ("All", "*.*")])
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
