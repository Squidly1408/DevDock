"""Package Search — search PyPI and npm for packages."""

import threading
import urllib.request
import json
import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG3, TEXT, TEXT2, TEXT3, ACCENT, SUCCESS, ERROR, FONT_SM


class PackageSearch(BaseTool):
    name = "Package Search"
    description = "Search PyPI or npm for packages without leaving the app."
    category = "package_tools"
    icon = "📦"
    tags = ["package", "search", "pypi", "npm", "find", "library"]

    def build(self, parent) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        scroll = ctk.CTkScrollableFrame(frame, fg_color="transparent", scrollbar_button_color=BG3)
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.columnconfigure(0, weight=1)
        pad = {"padx": 24, "sticky": "ew"}

        # Registry + search bar
        row0 = ctk.CTkFrame(scroll, fg_color="transparent")
        row0.grid(row=0, column=0, pady=(18, 8), **pad)
        row0.columnconfigure(1, weight=1)
        self.registry_combo = self.make_combo(row0, ["PyPI", "npm"], width=110)
        self.registry_combo.set("PyPI")
        self.registry_combo.grid(row=0, column=0, padx=(0, 10))
        self.search_entry = self.make_entry(row0, placeholder="Search for a package…")
        self.search_entry.grid(row=0, column=1, sticky="ew", padx=(0, 10))
        self.search_entry.bind("<Return>", lambda _: self._search())
        self.search_btn = self.make_button(row0, "Search  →", self._search, width=110)
        self.search_btn.grid(row=0, column=2)

        self.status_lbl = ctk.CTkLabel(scroll, text="", text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM))
        self.status_lbl.grid(row=1, column=0, **pad, pady=(0, 8))

        ctk.CTkLabel(scroll, text="Results:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=2, column=0, **pad, pady=(0, 3))
        self.out_box = self.make_textbox(scroll, height=380, readonly=True)
        self.out_box.grid(row=3, column=0, **pad, pady=(0, 24))

        return frame

    def _search(self):
        query = self.search_entry.get().strip()
        if not query:
            return
        registry = self.registry_combo.get()
        self.search_btn.configure(state="disabled", text="Searching…")
        self.status_lbl.configure(text=f"⟳ Querying {registry}…", text_color=ACCENT)
        threading.Thread(target=self._do_search, args=(query, registry), daemon=True).start()

    def _do_search(self, query: str, registry: str):
        try:
            if registry == "PyPI":
                result = self._search_pypi(query)
            else:
                result = self._search_npm(query)
        except Exception as e:
            result = f"Error: {e}"
        self.search_btn.after(0, lambda: self._on_done(result))

    def _search_pypi(self, query: str) -> str:
        url = f"https://pypi.org/pypi/{query}/json"
        try:
            with urllib.request.urlopen(url, timeout=15) as r:
                data = json.loads(r.read())
            info = data["info"]
            releases = sorted(data.get("releases", {}).keys(), reverse=True)[:5]
            return "\n".join([
                f"Name        : {info['name']}",
                f"Version     : {info['version']}",
                f"Summary     : {info.get('summary', '')}",
                f"Author      : {info.get('author', '')}",
                f"License     : {info.get('license', '')}",
                f"Homepage    : {info.get('home_page', '') or info.get('project_url', '')}",
                f"PyPI URL    : https://pypi.org/project/{info['name']}",
                "",
                f"Install     : pip install {info['name']}",
                "",
                f"Recent versions: {', '.join(releases)}",
                "",
                f"Description:\n{(info.get('description') or '')[:500]}",
            ])
        except Exception:
            # Fall back to search API
            url2 = f"https://pypi.org/search/?q={urllib.parse.quote(query)}&format=json"
            return f"Package '{query}' not found on PyPI. Try: https://pypi.org/search/?q={query}"

    def _search_npm(self, query: str) -> str:
        import urllib.parse
        url = f"https://registry.npmjs.org/{urllib.parse.quote(query)}"
        try:
            with urllib.request.urlopen(url, timeout=15) as r:
                data = json.loads(r.read())
            latest_ver = data.get("dist-tags", {}).get("latest", "")
            latest = data.get("versions", {}).get(latest_ver, {})
            return "\n".join([
                f"Name        : {data.get('name', '')}",
                f"Version     : {latest_ver}",
                f"Description : {data.get('description', '')}",
                f"License     : {latest.get('license', data.get('license', ''))}",
                f"Homepage    : {latest.get('homepage', '')}",
                f"npm URL     : https://www.npmjs.com/package/{data.get('name', '')}",
                "",
                f"Install     : npm install {data.get('name', '')}",
                "",
                f"Keywords    : {', '.join(data.get('keywords', [])[:10])}",
            ])
        except Exception as e:
            return f"Package '{query}' not found on npm.\nError: {e}"

    def _on_done(self, text: str):
        self.set_output(self.out_box, text)
        self.search_btn.configure(state="normal", text="Search  →")
        self.status_lbl.configure(text="✓ Done", text_color=SUCCESS)


import urllib.parse  # ensure available at module level
