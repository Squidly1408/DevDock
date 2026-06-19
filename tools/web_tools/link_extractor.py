"""Link Extractor — extract all hyperlinks from a webpage URL."""

import threading
import urllib.request
import urllib.parse
import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG3, TEXT, TEXT2, TEXT3, ACCENT, SUCCESS, ERROR, FONT_SM


class LinkExtractor(BaseTool):
    name = "Link Extractor"
    description = "Extract all hyperlinks from a webpage URL."
    category = "web_tools"
    icon = "🔗"
    tags = ["web", "links", "url", "scrape", "extract", "href"]

    def build(self, parent) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        scroll = ctk.CTkScrollableFrame(frame, fg_color="transparent", scrollbar_button_color=BG3)
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.columnconfigure(0, weight=1)
        pad = {"padx": 24, "sticky": "ew"}

        row0 = ctk.CTkFrame(scroll, fg_color="transparent")
        row0.grid(row=0, column=0, pady=(18, 8), **pad)
        row0.columnconfigure(0, weight=1)
        self.url_entry = self.make_entry(row0, placeholder="https://example.com")
        self.url_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.url_entry.bind("<Return>", lambda _: self._extract())
        self.extract_btn = self.make_button(row0, "Extract Links  →", self._extract, width=160)
        self.extract_btn.grid(row=0, column=1)

        # Filters
        opts = ctk.CTkFrame(scroll, fg_color="transparent")
        opts.grid(row=1, column=0, **pad, pady=(0, 8))
        self.internal_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(opts, text="Internal links", variable=self.internal_var,
                        fg_color=ACCENT, hover_color=ACCENT, checkmark_color=BG,
                        text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 16))
        self.external_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(opts, text="External links", variable=self.external_var,
                        fg_color=ACCENT, hover_color=ACCENT, checkmark_color=BG,
                        text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 16))
        self.unique_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(opts, text="Unique only", variable=self.unique_var,
                        fg_color=ACCENT, hover_color=ACCENT, checkmark_color=BG,
                        text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left")

        self.status_lbl = ctk.CTkLabel(scroll, text="", text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM))
        self.status_lbl.grid(row=2, column=0, **pad, pady=(0, 4))

        ctk.CTkLabel(scroll, text="Links found:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=3, column=0, **pad, pady=(0, 3))
        self.out_box = self.make_textbox(scroll, height=380, readonly=True)
        self.out_box.grid(row=4, column=0, **pad, pady=(0, 6))

        btns = ctk.CTkFrame(scroll, fg_color="transparent")
        btns.grid(row=5, column=0, **pad, pady=(0, 24))
        self.make_button(btns, "Copy All", self._copy, accent=False, width=110).pack(side="left", padx=(0, 8))
        self.make_button(btns, "Save as txt", self._save, accent=False, width=120).pack(side="left")

        return frame

    def _extract(self):
        url = self.url_entry.get().strip()
        if not url.startswith(("http://", "https://")):
            url = "https://" + url
        self.extract_btn.configure(state="disabled", text="Extracting…")
        self.status_lbl.configure(text=f"⟳ Fetching {url}…", text_color=ACCENT)
        threading.Thread(target=self._do_extract, args=(url,), daemon=True).start()

    def _do_extract(self, url: str):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "DevDock/1.0"})
            with urllib.request.urlopen(req, timeout=20) as r:
                html = r.read().decode("utf-8", errors="ignore")
            base = "{scheme}://{netloc}".format(**urllib.parse.urlparse(url)._asdict())
            links = self._parse_links(html, base, url)
        except Exception as e:
            links = None
            error = str(e)
        if links is not None:
            self.extract_btn.after(0, lambda: self._on_done(links, url))
        else:
            self.extract_btn.after(0, lambda: self._on_error(error))

    def _parse_links(self, html: str, base: str, page_url: str) -> list[str]:
        import re
        all_links = re.findall(r'href=["\']([^"\']+)["\']', html, re.IGNORECASE)
        parsed_base = urllib.parse.urlparse(base)
        result = set()
        for link in all_links:
            if link.startswith("#") or link.startswith("javascript:") or link.startswith("mailto:"):
                continue
            if link.startswith("//"):
                link = "https:" + link
            elif link.startswith("/"):
                link = base + link
            elif not link.startswith("http"):
                link = urllib.parse.urljoin(page_url, link)
            parsed_link = urllib.parse.urlparse(link)
            is_internal = parsed_link.netloc == parsed_base.netloc
            if is_internal and not self.internal_var.get():
                continue
            if not is_internal and not self.external_var.get():
                continue
            if self.unique_var.get():
                result.add(link)
            else:
                result.add(link)
        return sorted(result)

    def _on_done(self, links: list[str], url: str):
        self.set_output(self.out_box, "\n".join(links) if links else "No links found.")
        self.extract_btn.configure(state="normal", text="Extract Links  →")
        self.status_lbl.configure(text=f"✓ {len(links)} link(s) found from {url}", text_color=SUCCESS)

    def _on_error(self, error: str):
        self.set_output(self.out_box, f"Error: {error}")
        self.extract_btn.configure(state="normal", text="Extract Links  →")
        self.status_lbl.configure(text="⚠ Failed to fetch page", text_color=ERROR)

    def _copy(self):
        self.copy_to_clipboard(self.out_box, self.out_box.get("1.0", "end").rstrip())

    def _save(self):
        from tkinter import filedialog
        text = self.out_box.get("1.0", "end").rstrip()
        if not text:
            return
        path = filedialog.asksaveasfilename(defaultextension=".txt",
                                            filetypes=[("Text", "*.txt"), ("All", "*.*")],
                                            initialfile="links.txt")
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
