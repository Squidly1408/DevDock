"""Metadata Reader — read Open Graph, Twitter Card, and meta tags from a URL."""

import threading
import urllib.request
import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG3, TEXT, TEXT2, TEXT3, ACCENT, SUCCESS, ERROR, FONT_SM


class MetadataReader(BaseTool):
    name = "Page Metadata Reader"
    description = "Extract Open Graph, Twitter Card, and meta tags from any webpage."
    category = "web_tools"
    icon = "🏷️"
    tags = ["metadata", "opengraph", "twitter", "seo", "meta tags", "web"]

    def build(self, parent) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        scroll = ctk.CTkScrollableFrame(frame, fg_color="transparent", scrollbar_button_color=BG3)
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.columnconfigure(0, weight=1)
        pad = {"padx": 24, "sticky": "ew"}

        row0 = ctk.CTkFrame(scroll, fg_color="transparent")
        row0.grid(row=0, column=0, pady=(18, 10), **pad)
        row0.columnconfigure(0, weight=1)
        self.url_entry = self.make_entry(row0, placeholder="https://example.com")
        self.url_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.url_entry.bind("<Return>", lambda _: self._read())
        self.read_btn = self.make_button(row0, "Read Metadata  →", self._read, width=180)
        self.read_btn.grid(row=0, column=1)

        self.status_lbl = ctk.CTkLabel(scroll, text="", text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM))
        self.status_lbl.grid(row=1, column=0, **pad, pady=(0, 6))

        ctk.CTkLabel(scroll, text="Metadata:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=2, column=0, **pad, pady=(0, 3))
        self.out_box = self.make_textbox(scroll, height=440, readonly=True)
        self.out_box.grid(row=3, column=0, **pad, pady=(0, 6))

        self.make_button(scroll, "Copy", self._copy, accent=False, width=100).grid(
            row=4, column=0, **pad, pady=(0, 24))

        return frame

    def _read(self):
        url = self.url_entry.get().strip()
        if not url:
            return
        if not url.startswith(("http://", "https://")):
            url = "https://" + url
        self.read_btn.configure(state="disabled", text="Reading…")
        self.status_lbl.configure(text=f"⟳ Fetching {url}…", text_color=ACCENT)
        threading.Thread(target=self._do_read, args=(url,), daemon=True).start()

    def _do_read(self, url: str):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "DevDock/1.0"})
            with urllib.request.urlopen(req, timeout=20) as r:
                html = r.read().decode("utf-8", errors="ignore")
            result = self._parse_meta(html, url)
        except Exception as e:
            result = f"Error fetching page: {e}"
        self.read_btn.after(0, lambda: self._on_done(result, url))

    def _parse_meta(self, html: str, url: str) -> str:
        import re
        sections: dict[str, list] = {
            "Basic": [],
            "Open Graph (og:)": [],
            "Twitter Card": [],
            "Other Meta Tags": [],
        }

        # Title
        t = re.search(r"<title[^>]*>([^<]+)</title>", html, re.IGNORECASE)
        if t:
            sections["Basic"].append(f"title          : {t.group(1).strip()}")

        # Meta tags
        for m in re.finditer(
            r'<meta\s+(?:name|property|http-equiv)=["\']([^"\']+)["\']\s+content=["\']([^"\']*)["\']|'
            r'<meta\s+content=["\']([^"\']*)["\']\s+(?:name|property)=["\']([^"\']+)["\']',
            html, re.IGNORECASE
        ):
            key = (m.group(1) or m.group(4) or "").strip()
            val = (m.group(2) or m.group(3) or "").strip()
            if not key:
                continue
            k_lower = key.lower()
            entry = f"{key:<24}: {val[:120]}"
            if k_lower.startswith("og:"):
                sections["Open Graph (og:)"].append(entry)
            elif k_lower.startswith("twitter:"):
                sections["Twitter Card"].append(entry)
            elif k_lower in ("description", "keywords", "author", "robots", "viewport", "charset"):
                sections["Basic"].append(entry)
            else:
                sections["Other Meta Tags"].append(entry)

        # Canonical
        canon = re.search(r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)["\']', html, re.IGNORECASE)
        if canon:
            sections["Basic"].append(f"canonical      : {canon.group(1)}")

        # Build output
        lines = [f"URL: {url}", ""]
        for section, items in sections.items():
            if items:
                lines.append(f"── {section} " + "─" * max(0, 50 - len(section)))
                lines.extend(items)
                lines.append("")
        return "\n".join(lines) if lines else "No metadata found."

    def _on_done(self, text: str, url: str):
        self.set_output(self.out_box, text)
        self.read_btn.configure(state="normal", text="Read Metadata  →")
        self.status_lbl.configure(text=f"✓ Done — {url}", text_color=SUCCESS)

    def _copy(self):
        self.copy_to_clipboard(self.out_box, self.out_box.get("1.0", "end").rstrip())
