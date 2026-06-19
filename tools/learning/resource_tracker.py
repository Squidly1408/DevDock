"""Resource Tracker — track learning resources (courses, articles, videos, docs)."""

import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG2, BG3, BG4, TEXT, TEXT2, TEXT3, ACCENT, SUCCESS, ERROR, FONT_SM, FONT_BASE


CATEGORIES = ["Course", "Article", "Video", "Book", "Documentation", "Tutorial", "Podcast", "Other"]


class ResourceTracker(BaseTool):
    name = "Resource Tracker"
    description = "Track learning resources — courses, articles, docs — with status and notes."
    category = "learning"
    icon = "📚"
    tags = ["resources", "learning", "courses", "track", "progress", "bookmark"]

    def build(self, parent) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        main = ctk.CTkFrame(frame, fg_color="transparent")
        main.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        main.grid_rowconfigure(0, weight=1)
        main.grid_columnconfigure(1, weight=1)

        # ── Left panel: add + list ─────────────────────────────────────────────
        left = ctk.CTkFrame(main, fg_color=BG2, corner_radius=10, width=280)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        left.grid_propagate(False)
        left.grid_rowconfigure(5, weight=1)
        left.grid_columnconfigure(0, weight=1)
        pad = {"padx": 12, "sticky": "ew"}

        ctk.CTkLabel(left, text="Add Resource", font=ctk.CTkFont(size=12, weight="bold"),
                     text_color=ACCENT).grid(row=0, column=0, sticky="w", padx=14, pady=(12, 6))

        self.title_entry = self.make_entry(left, placeholder="Resource title *")
        self.title_entry.grid(row=1, column=0, **pad, pady=(0, 6))

        self.url_entry = self.make_entry(left, placeholder="URL (optional)")
        self.url_entry.grid(row=2, column=0, **pad, pady=(0, 6))

        self.cat_combo = self.make_combo(left, CATEGORIES, width=250)
        self.cat_combo.set("Article")
        self.cat_combo.grid(row=3, column=0, **pad, pady=(0, 6))

        self.notes_entry = self.make_entry(left, placeholder="Notes (optional)")
        self.notes_entry.grid(row=4, column=0, **pad, pady=(0, 8))

        self.make_button(left, "+ Add Resource", self._add, width=250, height=34).grid(
            row=5, column=0, **pad, pady=(0, 12))

        ctk.CTkFrame(left, fg_color="#333", height=1).grid(row=6, column=0, sticky="ew", padx=12, pady=(0, 8))

        ctk.CTkLabel(left, text="Filter:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).grid(
            row=7, column=0, sticky="w", padx=14, pady=(0, 3))
        self.filter_combo = self.make_combo(left, ["All"] + CATEGORIES, width=250)
        self.filter_combo.set("All")
        self.filter_combo.grid(row=8, column=0, **pad, pady=(0, 12))
        self.filter_combo.configure(command=lambda v: self._refresh_list())

        # ── Right panel: resource list ─────────────────────────────────────────
        right = ctk.CTkScrollableFrame(main, fg_color="transparent", scrollbar_button_color=BG3)
        right.grid(row=0, column=1, sticky="nsew")
        right.grid_columnconfigure(0, weight=1)
        self._list_container = right

        self.status_lbl = ctk.CTkLabel(frame, text="", text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM))
        self.status_lbl.grid(row=1, column=0, sticky="w", padx=14, pady=(4, 6))

        self._refresh_list()
        return frame

    def _add(self):
        title = self.title_entry.get().strip()
        if not title or not self.db:
            self.status_lbl.configure(text="⚠ Enter a title", text_color=ERROR)
            return
        self.db.add_resource(
            title=title,
            url=self.url_entry.get().strip(),
            category=self.cat_combo.get(),
            notes=self.notes_entry.get().strip(),
        )
        self.title_entry.delete(0, "end")
        self.url_entry.delete(0, "end")
        self.notes_entry.delete(0, "end")
        self.status_lbl.configure(text="✓ Added", text_color=SUCCESS)
        self._refresh_list()

    def _refresh_list(self):
        for w in self._list_container.winfo_children():
            w.destroy()
        cat = self.filter_combo.get()
        resources = self.db.get_resources(None if cat == "All" else cat) if self.db else []
        if not resources:
            ctk.CTkLabel(self._list_container, text="No resources yet — add one on the left.",
                         text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM)).pack(pady=20)
            return
        for res in resources:
            self._resource_card(self._list_container, res)

    def _resource_card(self, parent, res):
        card = ctk.CTkFrame(parent, fg_color=BG3, corner_radius=10)
        card.pack(fill="x", padx=6, pady=4)
        card.grid_columnconfigure(0, weight=1)

        # Title row
        title_row = ctk.CTkFrame(card, fg_color="transparent")
        title_row.grid(row=0, column=0, sticky="ew", padx=14, pady=(10, 2))
        title_row.grid_columnconfigure(0, weight=1)

        completed = bool(res["completed"])
        color = SUCCESS if completed else TEXT
        ctk.CTkLabel(title_row, text=res["title"], font=ctk.CTkFont(size=FONT_BASE, weight="bold"),
                     text_color=color).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(title_row, text=res["category"], font=ctk.CTkFont(size=10),
                     text_color=ACCENT).grid(row=0, column=1, sticky="e")

        if res["url"]:
            ctk.CTkLabel(card, text=res["url"][:60] + ("…" if len(res["url"]) > 60 else ""),
                         text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM)).grid(
                row=1, column=0, sticky="w", padx=14, pady=(0, 2))

        if res["notes"]:
            ctk.CTkLabel(card, text=res["notes"], text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM),
                         wraplength=500, justify="left").grid(row=2, column=0, sticky="w", padx=14, pady=(0, 2))

        # Action row
        act_row = ctk.CTkFrame(card, fg_color="transparent")
        act_row.grid(row=3, column=0, sticky="w", padx=14, pady=(4, 10))
        tick_text = "✓ Completed" if completed else "Mark complete"
        ctk.CTkButton(act_row, text=tick_text, fg_color=SUCCESS if completed else "transparent",
                      hover_color="#1a9e3a", text_color=BG if completed else TEXT2,
                      font=ctk.CTkFont(size=FONT_SM), width=120, height=26, corner_radius=6,
                      command=lambda rid=res["id"], c=not completed: self._toggle(rid, c)).pack(side="left", padx=(0, 8))
        ctk.CTkButton(act_row, text="Delete", fg_color="transparent", hover_color=BG,
                      text_color=ERROR, font=ctk.CTkFont(size=FONT_SM), width=70, height=26, corner_radius=6,
                      command=lambda rid=res["id"]: self._delete(rid)).pack(side="left")

    def _toggle(self, resource_id: int, completed: bool):
        if self.db:
            self.db.update_resource(resource_id, completed=int(completed))
        self._refresh_list()

    def _delete(self, resource_id: int):
        if self.db:
            self.db.delete_resource(resource_id)
        self._refresh_list()
