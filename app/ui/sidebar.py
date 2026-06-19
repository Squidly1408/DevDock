"""Left navigation sidebar for DevDock."""

import customtkinter as ctk
from app.ui.theme import (
    BG, BG2, BG3, BG4, BORDER, TEXT, TEXT2, TEXT3,
    ACCENT, ACCENT2, ACCENT_HV, CATEGORIES, CATEGORY_COLORS,
    FONT_BASE, FONT_MD, FONT_LG, FONT_SM,
)


class Sidebar(ctk.CTkFrame):
    """Fixed-width left sidebar with search, category tree, favourites, and recents."""

    WIDTH = 240

    def __init__(self, parent, on_tool_select, on_dashboard, **kwargs):
        super().__init__(
            parent,
            width=self.WIDTH,
            fg_color=BG2,
            corner_radius=0,
            **kwargs,
        )
        self.on_tool_select = on_tool_select
        self.on_dashboard = on_dashboard
        self._category_frames: dict = {}   # category_id → CTkFrame
        self._category_expanded: dict = {} # category_id → bool
        self._tool_buttons: dict = {}      # tool_id → CTkButton
        self._tool_registry = None         # set later by main window

        self.grid_propagate(False)
        self._build()

    # ── Build ─────────────────────────────────────────────────────────────────

    def _build(self):
        self.grid_rowconfigure(3, weight=1)  # scrollable area expands

        # Logo / title
        logo_frame = ctk.CTkFrame(self, fg_color="transparent")
        logo_frame.grid(row=0, column=0, sticky="ew", padx=12, pady=(14, 6))
        ctk.CTkLabel(
            logo_frame,
            text="🐳 DevDock",
            font=ctk.CTkFont(size=FONT_LG, weight="bold"),
            text_color=ACCENT,
        ).pack(side="left")

        # Search bar
        search_frame = ctk.CTkFrame(self, fg_color=BG4, corner_radius=8)
        search_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 4))
        ctk.CTkLabel(search_frame, text="🔍", text_color=TEXT3, width=24).pack(side="left", padx=(8, 0))
        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", self._on_search_change)
        self.search_entry = ctk.CTkEntry(
            search_frame,
            textvariable=self.search_var,
            placeholder_text="Search tools…",
            border_width=0,
            fg_color="transparent",
            text_color=TEXT,
            placeholder_text_color=TEXT3,
            font=ctk.CTkFont(size=FONT_SM),
            height=32,
        )
        self.search_entry.pack(side="left", fill="x", expand=True, padx=4)

        # Dashboard button
        dash_btn = ctk.CTkButton(
            self,
            text="🏠  Dashboard",
            anchor="w",
            fg_color="transparent",
            hover_color=BG3,
            text_color=TEXT,
            font=ctk.CTkFont(size=FONT_BASE),
            height=34,
            corner_radius=6,
            command=self.on_dashboard,
        )
        dash_btn.grid(row=2, column=0, sticky="ew", padx=8, pady=(4, 0))

        # Scrollable nav area
        self.nav_scroll = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=BG3,
            scrollbar_button_hover_color=ACCENT2,
        )
        self.nav_scroll.grid(row=3, column=0, sticky="nsew", padx=0, pady=0)
        self.nav_scroll.grid_columnconfigure(0, weight=1)

        self._category_row = 0  # row counter for nav_scroll
        self._search_results_frame = None

        self.columnconfigure(0, weight=1)

    def set_registry(self, registry):
        """Called by MainWindow after tool registry is ready."""
        self._tool_registry = registry
        self._build_nav()

    # ── Navigation tree ───────────────────────────────────────────────────────

    def _build_nav(self):
        if not self._tool_registry:
            return
        for cat_id, (cat_name, cat_icon) in CATEGORIES.items():
            tools_in_cat = self._tool_registry.get_tools_by_category(cat_id)
            if not tools_in_cat:
                continue
            self._add_category(cat_id, cat_name, cat_icon, tools_in_cat)

        # Favourites and Recents sections added below categories
        self._add_section_divider("FAVOURITES")
        self.favs_container = ctk.CTkFrame(self.nav_scroll, fg_color="transparent")
        self.favs_container.grid(row=self._category_row, column=0, sticky="ew")
        self._category_row += 1

        self._add_section_divider("RECENT")
        self.recent_container = ctk.CTkFrame(self.nav_scroll, fg_color="transparent")
        self.recent_container.grid(row=self._category_row, column=0, sticky="ew")
        self._category_row += 1

    def _add_section_divider(self, label: str):
        frame = ctk.CTkFrame(self.nav_scroll, fg_color="transparent")
        frame.grid(row=self._category_row, column=0, sticky="ew", padx=10, pady=(10, 2))
        ctk.CTkLabel(
            frame, text=label,
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color=TEXT3,
        ).pack(side="left")
        self._category_row += 1

    def _add_category(self, cat_id: str, cat_name: str, cat_icon: str, tools: list):
        color = CATEGORY_COLORS.get(cat_id, ACCENT)

        # Category header button (toggles expand/collapse)
        header = ctk.CTkButton(
            self.nav_scroll,
            text=f"{cat_icon}  {cat_name}",
            anchor="w",
            fg_color="transparent",
            hover_color=BG3,
            text_color=TEXT,
            font=ctk.CTkFont(size=FONT_BASE, weight="bold"),
            height=34,
            corner_radius=6,
            command=lambda cid=cat_id: self._toggle_category(cid),
        )
        header.grid(row=self._category_row, column=0, sticky="ew", padx=6, pady=(2, 0))
        self._category_row += 1

        # Tools container (hidden by default)
        container = ctk.CTkFrame(self.nav_scroll, fg_color="transparent")
        container.grid_columnconfigure(0, weight=1)
        self._category_frames[cat_id] = container
        self._category_expanded[cat_id] = False

        for tool in tools:
            tid = tool.__name__.lower()
            btn = ctk.CTkButton(
                container,
                text=f"  {tool.icon}  {tool.name}",
                anchor="w",
                fg_color="transparent",
                hover_color=BG3,
                text_color=TEXT2,
                font=ctk.CTkFont(size=FONT_SM),
                height=30,
                corner_radius=5,
                command=lambda t=tid: self.on_tool_select(t),
            )
            btn.pack(fill="x", padx=(16, 6), pady=1)
            self._tool_buttons[tid] = btn

        # Hide the container but reserve the grid row for it
        cat_row = self._category_row
        container.grid(row=cat_row, column=0, sticky="ew", padx=0, pady=0)
        container.grid_remove()
        self._category_frames[cat_id] = (container, cat_row)
        self._category_row += 1

    def _toggle_category(self, cat_id: str):
        container, _ = self._category_frames[cat_id]
        if self._category_expanded[cat_id]:
            container.grid_remove()
            self._category_expanded[cat_id] = False
        else:
            container.grid()
            self._category_expanded[cat_id] = True

    # ── Search ─────────────────────────────────────────────────────────────────

    def _on_search_change(self, *_):
        query = self.search_var.get().strip().lower()
        if not self._tool_registry:
            return

        # Show/hide categories vs search results
        for cat_id, (container, row) in self._category_frames.items():
            if query:
                container.grid_remove()
            else:
                if self._category_expanded.get(cat_id):
                    container.grid()

        if self._search_results_frame:
            self._search_results_frame.destroy()
            self._search_results_frame = None

        if not query:
            return

        # Build search results
        results = self._tool_registry.search_tools(query)
        self._search_results_frame = ctk.CTkFrame(self.nav_scroll, fg_color="transparent")
        self._search_results_frame.grid(row=0, column=0, sticky="ew", columnspan=1)
        for tool in results[:20]:
            btn = ctk.CTkButton(
                self._search_results_frame,
                text=f"{tool.icon}  {tool.name}",
                anchor="w",
                fg_color="transparent",
                hover_color=BG3,
                text_color=TEXT,
                font=ctk.CTkFont(size=FONT_SM),
                height=30,
                corner_radius=5,
                command=lambda tid=tool.tool_id: (
                    self.on_tool_select(tid),
                    self.clear_search(),
                ),
            )
            btn.pack(fill="x", padx=8, pady=1)
        if not results:
            ctk.CTkLabel(
                self._search_results_frame,
                text="No tools found",
                text_color=TEXT3,
                font=ctk.CTkFont(size=FONT_SM),
            ).pack(padx=16, pady=8)

    def clear_search(self):
        self.search_var.set("")

    # ── Dynamic sections: Favourites & Recents ────────────────────────────────

    def refresh_favourites(self, favourite_ids: list[str]):
        try:
            children = self.favs_container.winfo_children()
        except Exception:
            return
        for w in children:
            try:
                w.destroy()
            except Exception:
                pass
        if not self._tool_registry:
            return
        for tool_id in favourite_ids[:8]:
            tool = self._tool_registry.get_tool(tool_id)
            if not tool:
                continue
            btn = ctk.CTkButton(
                self.favs_container,
                text=f"  {tool.icon}  {tool.name}",
                anchor="w",
                fg_color="transparent",
                hover_color=BG3,
                text_color=ACCENT,
                font=ctk.CTkFont(size=FONT_SM),
                height=28,
                corner_radius=5,
                command=lambda tid=tool_id: self.on_tool_select(tid),
            )
            btn.pack(fill="x", padx=(16, 6), pady=1)
        if not favourite_ids:
            ctk.CTkLabel(
                self.favs_container, text="  No favourites yet",
                text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM),
            ).pack(anchor="w", padx=16, pady=2)

    def refresh_recents(self, recent_ids: list[str]):
        try:
            children = self.recent_container.winfo_children()
        except Exception:
            return
        for w in children:
            try:
                w.destroy()
            except Exception:
                pass
        if not self._tool_registry:
            return
        for tool_id in recent_ids[:5]:
            tool = self._tool_registry.get_tool(tool_id)
            if not tool:
                continue
            btn = ctk.CTkButton(
                self.recent_container,
                text=f"  {tool.icon}  {tool.name}",
                anchor="w",
                fg_color="transparent",
                hover_color=BG3,
                text_color=TEXT2,
                font=ctk.CTkFont(size=FONT_SM),
                height=28,
                corner_radius=5,
                command=lambda tid=tool_id: self.on_tool_select(tid),
            )
            btn.pack(fill="x", padx=(16, 6), pady=1)
        if not recent_ids:
            ctk.CTkLabel(
                self.recent_container, text="  Nothing used yet",
                text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM),
            ).pack(anchor="w", padx=16, pady=2)

    # ── Active tool highlight ──────────────────────────────────────────────────

    def set_active_tool(self, tool_id: str):
        for tid, btn in self._tool_buttons.items():
            btn.configure(text_color=ACCENT if tid == tool_id else TEXT2)
