"""UUID Generator — generate UUIDs v1, v3, v4, v5 in various formats."""

import uuid
import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG3, TEXT, TEXT2, TEXT3, ACCENT, SUCCESS, ERROR, FONT_SM


class UUIDGenerator(BaseTool):
    name = "UUID Generator"
    description = "Generate UUIDs (v1, v4, v5) in bulk with format options."
    category = "calculators"
    icon = "🆔"
    tags = ["uuid", "guid", "unique id", "generate", "random"]

    def build(self, parent) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        scroll = ctk.CTkScrollableFrame(frame, fg_color="transparent", scrollbar_button_color=BG3)
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.columnconfigure(0, weight=1)
        pad = {"padx": 24, "sticky": "ew"}

        # Version
        ver_row = ctk.CTkFrame(scroll, fg_color="transparent")
        ver_row.grid(row=0, column=0, pady=(18, 8), **pad)
        ctk.CTkLabel(ver_row, text="Version:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 10))
        self.ver_combo = self.make_combo(ver_row, ["v4 (random)", "v1 (time-based)", "v5 (name-based SHA-1)"], width=240)
        self.ver_combo.set("v4 (random)")
        self.ver_combo.pack(side="left")
        self.ver_combo.configure(command=self._on_version_change)

        # v5 namespace + name (hidden unless v5 selected)
        self.v5_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        self.v5_frame.grid(row=1, column=0, **pad, pady=(0, 8))
        self.v5_frame.columnconfigure(1, weight=1)
        ctk.CTkLabel(self.v5_frame, text="Namespace:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).grid(row=0, column=0, padx=(0, 10))
        self.ns_combo = self.make_combo(self.v5_frame,
                                        ["DNS", "URL", "OID", "X500", "Custom UUID"], width=160)
        self.ns_combo.set("DNS")
        self.ns_combo.grid(row=0, column=1, sticky="w", padx=(0, 16))
        ctk.CTkLabel(self.v5_frame, text="Name:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).grid(row=1, column=0, padx=(0, 10), pady=(6, 0))
        self.v5_name = self.make_entry(self.v5_frame, placeholder="e.g. example.com")
        self.v5_name.grid(row=1, column=1, sticky="ew", pady=(6, 0))
        self.v5_frame.grid_remove()

        # Count
        cnt_row = ctk.CTkFrame(scroll, fg_color="transparent")
        cnt_row.grid(row=2, column=0, **pad, pady=(0, 8))
        ctk.CTkLabel(cnt_row, text="Count:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 10))
        self.count_entry = self.make_entry(cnt_row, placeholder="10", width=90)
        self.count_entry.insert(0, "10")
        self.count_entry.pack(side="left", padx=(0, 20))

        # Format
        ctk.CTkLabel(cnt_row, text="Format:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 8))
        self.fmt_combo = self.make_combo(cnt_row, ["lowercase with dashes", "UPPERCASE with dashes",
                                                    "No dashes (hex)", "Braces {UUID}",
                                                    "URN (urn:uuid:…)"], width=220)
        self.fmt_combo.set("lowercase with dashes")
        self.fmt_combo.pack(side="left")

        self.make_button(scroll, "Generate UUIDs  →", self._generate).grid(row=3, column=0, **pad, pady=(0, 10))

        ctk.CTkLabel(scroll, text="Generated UUIDs:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=4, column=0, **pad, pady=(0, 3))
        self.out_box = self.make_textbox(scroll, height=280, readonly=True)
        self.out_box.grid(row=5, column=0, **pad, pady=(0, 6))

        btns = ctk.CTkFrame(scroll, fg_color="transparent")
        btns.grid(row=6, column=0, **pad, pady=(0, 24))
        self.make_button(btns, "Copy All", self._copy, accent=False, width=100).pack(side="left", padx=(0, 8))
        self.make_button(btns, "Copy First", self._copy_first, accent=False, width=110).pack(side="left")

        return frame

    def _on_version_change(self, val: str):
        if "v5" in val:
            self.v5_frame.grid()
        else:
            self.v5_frame.grid_remove()

    def _format_uuid(self, u: uuid.UUID) -> str:
        fmt = self.fmt_combo.get()
        if "UPPERCASE" in fmt:
            return str(u).upper()
        if "No dashes" in fmt:
            return u.hex
        if "Braces" in fmt:
            return "{" + str(u) + "}"
        if "URN" in fmt:
            return f"urn:uuid:{u}"
        return str(u)

    def _make_uuid(self) -> uuid.UUID:
        ver = self.ver_combo.get()
        if "v1" in ver:
            return uuid.uuid1()
        if "v5" in ver:
            ns_name = self.ns_combo.get()
            ns_map = {"DNS": uuid.NAMESPACE_DNS, "URL": uuid.NAMESPACE_URL,
                      "OID": uuid.NAMESPACE_OID, "X500": uuid.NAMESPACE_X500}
            ns = ns_map.get(ns_name, uuid.NAMESPACE_DNS)
            name = self.v5_name.get().strip() or "devdock"
            return uuid.uuid5(ns, name)
        return uuid.uuid4()

    def _generate(self):
        try:
            count = int(self.count_entry.get().strip() or "10")
            count = min(max(1, count), 10000)
        except ValueError:
            count = 10
        uuids = [self._format_uuid(self._make_uuid()) for _ in range(count)]
        self.set_output(self.out_box, "\n".join(uuids))

    def _copy(self):
        self.copy_to_clipboard(self.out_box, self.out_box.get("1.0", "end").rstrip())

    def _copy_first(self):
        lines = self.out_box.get("1.0", "end").strip().splitlines()
        if lines:
            self.copy_to_clipboard(self.out_box, lines[0])
