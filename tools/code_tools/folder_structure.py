"""Folder Structure Generator — create a project folder/file scaffold from a text blueprint."""

import os
from pathlib import Path
import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG3, TEXT, TEXT2, TEXT3, ACCENT, SUCCESS, ERROR, FONT_SM


_EXAMPLES = {
    "Python Package": """\
mypackage/
    __init__.py
    core.py
    utils.py
    tests/
        __init__.py
        test_core.py
    README.md
    requirements.txt
    setup.py
""",
    "Flask App": """\
myapp/
    app.py
    config.py
    requirements.txt
    static/
        css/
            style.css
        js/
            main.js
    templates/
        base.html
        index.html
    models/
        __init__.py
        user.py
    routes/
        __init__.py
        auth.py
        main.py
""",
    "React App": """\
my-react-app/
    public/
        index.html
        favicon.ico
    src/
        components/
            App.jsx
            Navbar.jsx
        pages/
            Home.jsx
            About.jsx
        styles/
            App.css
        index.js
    package.json
    README.md
""",
    "API Project": """\
myapi/
    main.py
    requirements.txt
    .env.example
    .gitignore
    app/
        __init__.py
        routes/
            __init__.py
            users.py
            items.py
        models/
            __init__.py
            user.py
        schemas/
            __init__.py
            user.py
        database.py
    tests/
        __init__.py
        test_routes.py
""",
}


class FolderStructureGenerator(BaseTool):
    name = "Folder Structure Generator"
    description = "Generate a project folder and file scaffold from an indented text blueprint."
    category = "code_tools"
    icon = "🗂️"
    tags = ["scaffold", "folder", "project", "template", "structure", "create"]

    def build(self, parent) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        scroll = ctk.CTkScrollableFrame(frame, fg_color="transparent", scrollbar_button_color=BG3)
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.columnconfigure(0, weight=1)
        pad = {"padx": 24, "sticky": "ew"}

        # Quick examples
        ex_row = ctk.CTkFrame(scroll, fg_color="transparent")
        ex_row.grid(row=0, column=0, pady=(18, 8), **pad)
        ctk.CTkLabel(ex_row, text="Load example:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 8))
        self.ex_combo = self.make_combo(ex_row, list(_EXAMPLES.keys()), width=200)
        self.ex_combo.set(list(_EXAMPLES.keys())[0])
        self.ex_combo.pack(side="left", padx=(0, 10))
        self.make_button(ex_row, "Load", self._load_example, accent=False, width=80).pack(side="left")

        ctk.CTkLabel(
            scroll,
            text="Structure blueprint  (indent with spaces/tabs, trailing / = folder, anything else = file):",
            text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM),
            wraplength=700, justify="left",
        ).grid(row=1, column=0, **pad, pady=(0, 3))
        self.struct_box = self.make_textbox(scroll, height=260)
        self.struct_box.grid(row=2, column=0, **pad, pady=(0, 10))
        self.struct_box.insert("end", _EXAMPLES["Python Package"])

        # Output folder
        row3 = ctk.CTkFrame(scroll, fg_color="transparent")
        row3.grid(row=3, column=0, pady=(0, 10), **pad)
        row3.columnconfigure(0, weight=1)
        self.out_folder = self.make_entry(row3, placeholder="Output folder (where to create the structure)…")
        self.out_folder.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.make_button(row3, "Browse…", self._browse, accent=False, width=100).grid(row=0, column=1)

        btn_row = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_row.grid(row=4, column=0, **pad, pady=(0, 10))
        self.make_button(btn_row, "Preview Tree", self._preview, accent=False, width=130).pack(side="left", padx=(0, 10))
        self.make_button(btn_row, "Create Files & Folders", self._create, width=200).pack(side="left", padx=(0, 10))
        self.status_lbl = ctk.CTkLabel(btn_row, text="", text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM))
        self.status_lbl.pack(side="left")

        ctk.CTkLabel(scroll, text="Preview:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=5, column=0, **pad, pady=(0, 3))
        self.preview_box = self.make_textbox(scroll, height=200, readonly=True)
        self.preview_box.grid(row=6, column=0, **pad, pady=(0, 24))

        return frame

    def _load_example(self):
        example = _EXAMPLES.get(self.ex_combo.get(), "")
        self.struct_box.delete("1.0", "end")
        self.struct_box.insert("end", example)

    def _browse(self):
        from tkinter import filedialog
        folder = filedialog.askdirectory(title="Choose output folder")
        if folder:
            self.out_folder.delete(0, "end")
            self.out_folder.insert(0, folder)

    def _parse_structure(self, text: str) -> list[tuple[int, str]]:
        """Return list of (depth, name) from indented text."""
        items = []
        for line in text.splitlines():
            if not line.strip():
                continue
            stripped = line.lstrip()
            depth = (len(line) - len(stripped)) // max(1, self._detect_indent(text))
            items.append((depth, stripped))
        return items

    @staticmethod
    def _detect_indent(text: str) -> int:
        for line in text.splitlines():
            if line and line[0] in (" ", "\t"):
                return len(line) - len(line.lstrip())
        return 4

    def _preview(self):
        text = self.get_textbox_text(self.struct_box)
        items = self._parse_structure(text)
        if not items:
            self.set_output(self.preview_box, "No structure to preview.")
            return
        lines = []
        for depth, name in items:
            prefix = "    " * depth + ("📁 " if name.endswith("/") else "📄 ")
            lines.append(prefix + name.rstrip("/"))
        self.set_output(self.preview_box, "\n".join(lines))

    def _create(self):
        out = self.out_folder.get().strip()
        if not out:
            self.status_lbl.configure(text="⚠ Select an output folder", text_color=ERROR)
            return
        text = self.get_textbox_text(self.struct_box)
        items = self._parse_structure(text)
        if not items:
            self.status_lbl.configure(text="⚠ No structure defined", text_color=ERROR)
            return

        base = Path(out)
        path_stack: list[Path] = [base]
        created_dirs, created_files = 0, 0
        indent_size = self._detect_indent(text)

        for depth, name in items:
            # Determine parent directory
            while len(path_stack) > depth + 1:
                path_stack.pop()
            parent = path_stack[-1] if path_stack else base
            target = parent / name.rstrip("/")

            try:
                if name.endswith("/"):
                    target.mkdir(parents=True, exist_ok=True)
                    path_stack.append(target)
                    created_dirs += 1
                else:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    if not target.exists():
                        target.touch()
                    created_files += 1
            except Exception as e:
                self.status_lbl.configure(text=f"⚠ Error: {e}", text_color=ERROR)
                return

        self.status_lbl.configure(
            text=f"✓ Created {created_dirs} dirs, {created_files} files in {out}", text_color=SUCCESS)
        self.set_output(self.preview_box, f"✓ Created structure in:\n{out}\n\n{created_dirs} folder(s), {created_files} file(s)")
