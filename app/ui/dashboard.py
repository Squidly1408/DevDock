"""Home dashboard shown when no tool is active."""

import customtkinter as ctk
from app.ui.theme import (
    BG, BG2, BG3, BG4, BORDER, TEXT, TEXT2, TEXT3,
    ACCENT, ACCENT2, CATEGORIES, CATEGORY_COLORS,
    FONT_SM, FONT_BASE, FONT_MD, FONT_LG, FONT_XL, FONT_2XL,
)


class Dashboard(ctk.CTkScrollableFrame):
    def __init__(self, parent, on_tool_select, db, settings, registry, **kwargs):
        super().__init__(parent, fg_color=BG, scrollbar_button_color=BG3, **kwargs)
        self.on_tool_select = on_tool_select
        self.db = db
        self.settings = settings
        self.registry = registry
        self._build()

    def _build(self):
        self.columnconfigure(0, weight=1)

        # ── Hero ──────────────────────────────────────────────────────────────
        hero = ctk.CTkFrame(self, fg_color="transparent")
        hero.grid(row=0, column=0, sticky="ew", padx=30, pady=(28, 8))
        ctk.CTkLabel(
            hero,
            text="🐳  DevDock",
            font=ctk.CTkFont(size=FONT_2XL, weight="bold"),
            text_color=ACCENT,
        ).pack(anchor="w")
        ctk.CTkLabel(
            hero,
            text="Your all-in-one developer utility hub.",
            font=ctk.CTkFont(size=FONT_LG),
            text_color=TEXT2,
        ).pack(anchor="w", pady=(2, 0))

        # ── Stats row ─────────────────────────────────────────────────────────
        top_tools = self.db.get_top_tools(3)
        favs = self.db.get_favourites()
        history = self.db.get_history(5)
        total_tools = len(self.registry.get_all_tools()) if self.registry else 0

        stats_row = ctk.CTkFrame(self, fg_color="transparent")
        stats_row.grid(row=1, column=0, sticky="ew", padx=30, pady=(0, 16))
        for i, (label, value) in enumerate([
            ("Total Tools", str(total_tools)),
            ("Favourites", str(len(favs))),
            ("Times Used", str(sum(r["count"] for r in top_tools))),
        ]):
            card = ctk.CTkFrame(stats_row, fg_color=BG3, corner_radius=10)
            card.grid(row=0, column=i, padx=(0, 10), pady=0, sticky="ew")
            stats_row.columnconfigure(i, weight=1)
            ctk.CTkLabel(card, text=value, font=ctk.CTkFont(size=FONT_2XL, weight="bold"),
                         text_color=ACCENT).pack(padx=20, pady=(14, 2))
            ctk.CTkLabel(card, text=label, font=ctk.CTkFont(size=FONT_SM),
                         text_color=TEXT2).pack(padx=20, pady=(0, 14))

        # ── Categories grid ───────────────────────────────────────────────────
        self._section_label("TOOL CATEGORIES", 2)
        cat_grid = ctk.CTkFrame(self, fg_color="transparent")
        cat_grid.grid(row=3, column=0, sticky="ew", padx=30, pady=(0, 16))
        for i in range(4):
            cat_grid.columnconfigure(i, weight=1)

        cat_list = list(CATEGORIES.items())
        for i, (cat_id, (cat_name, cat_icon)) in enumerate(cat_list):
            col = i % 4
            row = i // 4 + 4
            color = CATEGORY_COLORS.get(cat_id, ACCENT)
            card = ctk.CTkFrame(cat_grid, fg_color=BG3, corner_radius=10, cursor="hand2")
            card.grid(row=row // 4, column=col, padx=5, pady=5, sticky="nsew")
            ctk.CTkLabel(
                card, text=cat_icon, font=ctk.CTkFont(size=28),
            ).pack(pady=(14, 4))
            ctk.CTkLabel(
                card, text=cat_name, font=ctk.CTkFont(size=FONT_SM, weight="bold"),
                text_color=TEXT,
            ).pack(pady=(0, 12))

        # ── Recent tools ──────────────────────────────────────────────────────
        self._section_label("RECENTLY USED", 8)
        recents_frame = ctk.CTkFrame(self, fg_color="transparent")
        recents_frame.grid(row=9, column=0, sticky="ew", padx=30, pady=(0, 16))
        recents_frame.columnconfigure(tuple(range(5)), weight=1)

        recent_ids = self.settings.get_recent_tools()[:5]
        if recent_ids and self.registry:
            for i, tid in enumerate(recent_ids):
                tool = self.registry.get_tool(tid)
                if not tool:
                    continue
                self._tool_pill(recents_frame, tool, col=i)
        else:
            ctk.CTkLabel(
                recents_frame, text="No tools used yet — pick one from the sidebar.",
                text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM),
            ).grid(row=0, column=0, columnspan=5, sticky="w", pady=4)

        # ── Favourites ────────────────────────────────────────────────────────
        fav_ids = self.db.get_favourites()
        if fav_ids:
            self._section_label("FAVOURITES ⭐", 10)
            favs_frame = ctk.CTkFrame(self, fg_color="transparent")
            favs_frame.grid(row=11, column=0, sticky="ew", padx=30, pady=(0, 16))
            for i in range(5):
                favs_frame.columnconfigure(i, weight=1)
            for i, tid in enumerate(fav_ids[:5]):
                tool = self.registry.get_tool(tid) if self.registry else None
                if tool:
                    self._tool_pill(favs_frame, tool, col=i)

        # ── Quick tips ────────────────────────────────────────────────────────
        self._section_label("QUICK TIPS", 12)
        tips_frame = ctk.CTkFrame(self, fg_color=BG3, corner_radius=12)
        tips_frame.grid(row=13, column=0, sticky="ew", padx=30, pady=(0, 30))
        tips = [
            "🔍  Use the search bar in the sidebar to find any tool instantly.",
            "⭐  Click the ☆ button in any tool header to add it to Favourites.",
            "🔑  Add your Anthropic or OpenAI API key in Settings to unlock all AI tools.",
            "🗂️  Templates section lets you download and customise starter project scaffolds.",
        ]
        for tip in tips:
            ctk.CTkLabel(
                tips_frame, text=tip, font=ctk.CTkFont(size=FONT_SM),
                text_color=TEXT2, wraplength=800, anchor="w", justify="left",
            ).pack(anchor="w", padx=20, pady=5)
        ctk.CTkFrame(tips_frame, fg_color="transparent", height=6).pack()

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _section_label(self, text: str, row: int):
        ctk.CTkLabel(
            self, text=text,
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color=TEXT3,
        ).grid(row=row, column=0, sticky="w", padx=30, pady=(8, 2))

    def _tool_pill(self, parent, tool, col: int):
        card = ctk.CTkFrame(parent, fg_color=BG3, corner_radius=8, cursor="hand2")
        card.grid(row=0, column=col, padx=4, sticky="ew")
        ctk.CTkLabel(card, text=tool.icon, font=ctk.CTkFont(size=20)).pack(pady=(10, 2))
        ctk.CTkLabel(
            card, text=tool.name,
            font=ctk.CTkFont(size=FONT_SM), text_color=TEXT,
            wraplength=100,
        ).pack(pady=(0, 10))
        tid = tool.__name__.lower()
        card.bind("<Button-1>", lambda e, t=tid: self.on_tool_select(t))
        for child in card.winfo_children():
            child.bind("<Button-1>", lambda e, t=tid: self.on_tool_select(t))
