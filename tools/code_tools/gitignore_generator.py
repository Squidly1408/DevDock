"""Gitignore Generator — pick languages/frameworks and get a .gitignore."""

import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG3, TEXT, TEXT2, TEXT3, ACCENT, SUCCESS, FONT_SM


# Gitignore snippets per technology
SNIPPETS: dict[str, str] = {
    "Python": """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
share/python-wheels/
*.egg-info/
.installed.cfg
*.egg
MANIFEST
pip-log.txt
pip-delete-this-directory.txt
.tox/
.nox/
.coverage
.coverage.*
.cache
nosetests.xml
coverage.xml
*.cover
*.py,cover
.hypothesis/
.pytest_cache/
cover/
.venv
venv/
ENV/
env.bak/
venv.bak/
""",
    "Node.js": """# Node.js
node_modules/
npm-debug.log*
yarn-debug.log*
yarn-error.log*
.pnpm-debug.log*
.npm
.yarn-integrity
.node_repl_history
*.tgz
.yarn-cache
dist/
""",
    "React": """# React
/build
.DS_Store
.env.local
.env.development.local
.env.test.local
.env.production.local
npm-debug.log*
yarn-debug.log*
yarn-error.log*
""",
    "Flutter / Dart": """# Flutter
.dart_tool/
.flutter-plugins
.flutter-plugins-dependencies
.pub-cache/
.pub/
build/
*.iml
*.ipr
*.iws
""",
    "Django": """# Django
*.log
local_settings.py
db.sqlite3
db.sqlite3-journal
media/
staticfiles/
""",
    "Flask": """# Flask
instance/
.webassets-cache
""",
    "Java": """# Java
*.class
*.log
*.ctxt
.mtj.tmp/
*.jar
*.war
*.nar
*.ear
*.zip
*.tar.gz
*.rar
hs_err_pid*
replay_pid*
""",
    "Kotlin": """# Kotlin / Android
*.iml
.gradle
/local.properties
/.idea
.DS_Store
/build
/captures
.externalNativeBuild
.cxx
local.properties
""",
    "Go": """# Go
*.exe
*.exe~
*.dll
*.so
*.dylib
*.test
*.out
go.work
""",
    "Rust": """# Rust
debug/
target/
Cargo.lock
""",
    "C / C++": """# C/C++
*.d
*.slo
*.lo
*.o
*.obj
*.gch
*.pch
*.so
*.dylib
*.dll
*.mod
*.smod
*.lai
*.la
*.a
*.lib
*.exe
*.out
*.app
""",
    "macOS": """# macOS
.DS_Store
.AppleDouble
.LSOverride
._*
.DocumentRevisions-V100
.fseventsd
.Spotlight-V100
.TemporaryItems
.Trashes
.VolumeIcon.icns
.com.apple.timemachine.donotpresent
""",
    "Windows": """# Windows
Thumbs.db
Thumbs.db:encryptable
ehthumbs.db
ehthumbs_vista.db
Desktop.ini
$RECYCLE.BIN/
*.cab
*.msi
*.msix
*.msm
*.msp
*.lnk
""",
    "Linux": """# Linux
*~
.fuse_hidden*
.directory
.Trash-*
.nfs*
""",
    "VS Code": """# VS Code
.vscode/*
!.vscode/settings.json
!.vscode/tasks.json
!.vscode/launch.json
!.vscode/extensions.json
!.vscode/*.code-snippets
.history/
*.vsix
""",
    "JetBrains / IntelliJ": """# JetBrains
.idea/
*.iws
out/
.idea_modules/
atlassian-ide-plugin.xml
com_crashlytics_export_strings.xml
crashlytics.properties
crashlytics-build.properties
fabric.properties
""",
    "Docker": """# Docker
.docker/
""",
    "Environment / Secrets": """# Environment files
.env
.env.*
!.env.example
*.env
""",
    "Terraform": """# Terraform
.terraform/
*.tfstate
*.tfstate.*
crash.log
crash.*.log
*.tfvars
*.tfvars.json
override.tf
override.tf.json
*_override.tf
*_override.tf.json
.terraformrc
terraform.rc
""",
}


class GitignoreGenerator(BaseTool):
    name = "Gitignore Generator"
    description = "Select languages and frameworks to generate a complete .gitignore file."
    category = "code_tools"
    icon = "🚫"
    tags = [".gitignore", "git", "ignore", "python", "node", "react", "flutter"]

    def build(self, parent) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        scroll = ctk.CTkScrollableFrame(frame, fg_color="transparent", scrollbar_button_color=BG3)
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.columnconfigure(0, weight=1)
        pad = {"padx": 24, "sticky": "ew"}

        ctk.CTkLabel(scroll, text="Select everything that applies to your project:",
                     text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).grid(row=0, column=0, **pad, pady=(18, 8))

        # Checkbox grid
        grid_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        grid_frame.grid(row=1, column=0, **pad, pady=(0, 12))
        cols = 4
        for i in range(cols):
            grid_frame.columnconfigure(i, weight=1)

        self.checks: dict[str, ctk.BooleanVar] = {}
        for idx, name in enumerate(sorted(SNIPPETS.keys())):
            var = ctk.BooleanVar(value=False)
            self.checks[name] = var
            ctk.CTkCheckBox(
                grid_frame, text=name, variable=var,
                fg_color=ACCENT, hover_color=ACCENT,
                checkmark_color=BG,
                text_color=TEXT2,
                font=ctk.CTkFont(size=FONT_SM),
            ).grid(row=idx // cols, column=idx % cols, sticky="w", padx=6, pady=3)

        # Quick select buttons
        sel_row = ctk.CTkFrame(scroll, fg_color="transparent")
        sel_row.grid(row=2, column=0, **pad, pady=(0, 12))
        self.make_button(sel_row, "Select All", lambda: self._select_all(True), accent=False, width=100).pack(side="left", padx=(0, 8))
        self.make_button(sel_row, "Clear All", lambda: self._select_all(False), accent=False, width=100).pack(side="left", padx=(0, 8))

        presets = {"Python Dev": ["Python", "VS Code", "macOS", "Windows", "Environment / Secrets"],
                   "Web Dev": ["Node.js", "React", "VS Code", "macOS", "Windows", "Environment / Secrets"],
                   "Flutter": ["Flutter / Dart", "Android", "VS Code", "macOS", "Windows"]}
        for label, preset_items in presets.items():
            self.make_button(sel_row, label, lambda items=preset_items: self._apply_preset(items),
                             accent=False, width=120).pack(side="left", padx=(0, 8))

        self.make_button(scroll, "Generate .gitignore  →", self._generate).grid(row=3, column=0, **pad, pady=(0, 10))

        ctk.CTkLabel(scroll, text="Generated .gitignore:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=4, column=0, **pad, pady=(0, 3))
        self.out_box = self.make_textbox(scroll, height=300, readonly=True)
        self.out_box.grid(row=5, column=0, **pad, pady=(0, 6))

        btns = ctk.CTkFrame(scroll, fg_color="transparent")
        btns.grid(row=6, column=0, **pad, pady=(0, 24))
        self.make_button(btns, "Copy", self._copy, accent=False, width=100).pack(side="left", padx=(0, 8))
        self.make_button(btns, "Save as .gitignore", self._save, accent=False, width=180).pack(side="left")

        return frame

    def _select_all(self, state: bool):
        for var in self.checks.values():
            var.set(state)

    def _apply_preset(self, items: list):
        self._select_all(False)
        for name in items:
            if name in self.checks:
                self.checks[name].set(True)

    def _generate(self):
        selected = [name for name, var in self.checks.items() if var.get()]
        if not selected:
            self.set_output(self.out_box, "⚠ Select at least one technology.")
            return
        parts = ["# Generated by DevDock Gitignore Generator", ""]
        for name in selected:
            parts.append(f"# ── {name} " + "─" * max(0, 50 - len(name)))
            parts.append(SNIPPETS[name].strip())
            parts.append("")
        self.set_output(self.out_box, "\n".join(parts))

    def _copy(self):
        self.copy_to_clipboard(self.out_box, self.out_box.get("1.0", "end").rstrip())

    def _save(self):
        from tkinter import filedialog
        text = self.out_box.get("1.0", "end").rstrip()
        if not text:
            return
        path = filedialog.asksaveasfilename(
            defaultextension="",
            filetypes=[("Gitignore", ".gitignore"), ("All files", "*.*")],
            initialfile=".gitignore",
        )
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
