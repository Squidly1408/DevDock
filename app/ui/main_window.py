"""Main application window — sidebar + swappable content area."""

import customtkinter as ctk
from app.ui.theme import BG, BG2, BG3, TEXT, TEXT2, ACCENT, FONT_SM, FONT_BASE, FONT_LG
from app.ui.sidebar import Sidebar
from app.ui.dashboard import Dashboard


def _make_app_icon():
    """Return a PIL Image for the window icon, or None if Pillow is unavailable."""
    try:
        from PIL import Image, ImageDraw
        size = 64
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        # Teal circle
        draw.ellipse((2, 2, size - 2, size - 2), fill=(16, 207, 213, 255))
        # White anchor / dock pin — two rectangles forming a simple 'D' shape
        draw.rectangle((20, 16, 28, 48), fill=(23, 23, 23, 255))  # vertical bar
        draw.arc((22, 16, 46, 48), start=-90, end=90, fill=(23, 23, 23, 255), width=6)  # arc
        return img
    except Exception:
        return None


class MainWindow(ctk.CTk):
    def __init__(self, db, settings, registry):
        super().__init__()
        self.db = db
        self.settings = settings
        self.registry = registry
        self._tool_frames: dict = {}
        self._current_tool_id: str | None = None

        ctk.set_appearance_mode("dark")
        self.configure(fg_color=BG)
        self.title("DevDock")
        self.geometry("1300x820")
        self.minsize(900, 600)

        self._set_icon()
        self._build()
        self._setup_mousewheel()
        self._show_dashboard()
        self._refresh_dynamic_sections()

    # ── Icon ──────────────────────────────────────────────────────────────────

    def _set_icon(self):
        img = _make_app_icon()
        if img is None:
            return
        try:
            from PIL import ImageTk
            photo = ImageTk.PhotoImage(img)
            self.iconphoto(True, photo)
            # Keep a reference so it isn't garbage-collected
            self._icon_photo = photo
        except Exception:
            pass

    # ── Layout ────────────────────────────────────────────────────────────────

    def _build(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = Sidebar(
            self,
            on_tool_select=self.show_tool,
            on_dashboard=self._show_dashboard,
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.set_registry(self.registry)

        self.content_wrapper = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        self.content_wrapper.grid(row=0, column=1, sticky="nsew")
        self.content_wrapper.grid_rowconfigure(1, weight=1)
        self.content_wrapper.grid_columnconfigure(0, weight=1)

        # Header bar (hidden on dashboard)
        self.header_bar = ctk.CTkFrame(self.content_wrapper, fg_color=BG2, height=52, corner_radius=0)
        self.header_bar.grid(row=0, column=0, sticky="ew")
        self.header_bar.grid_remove()
        self.header_bar.grid_propagate(False)
        self.header_bar.columnconfigure(1, weight=1)

        # Logo mark in header (always visible once a tool is open)
        logo_lbl = ctk.CTkLabel(
            self.header_bar,
            text="🐳",
            font=ctk.CTkFont(size=20),
            width=32,
        )
        logo_lbl.grid(row=0, column=0, padx=(10, 0), pady=8)

        self.hdr_icon = ctk.CTkLabel(self.header_bar, text="", font=ctk.CTkFont(size=20), width=28)
        self.hdr_icon.grid(row=0, column=1, sticky="w", padx=(6, 0))

        self.hdr_title = ctk.CTkLabel(
            self.header_bar, text="", font=ctk.CTkFont(size=FONT_LG, weight="bold"), text_color=TEXT,
        )
        self.hdr_title.grid(row=0, column=2, sticky="w", padx=(4, 0))

        self.hdr_desc = ctk.CTkLabel(
            self.header_bar, text="", font=ctk.CTkFont(size=FONT_SM), text_color=TEXT2,
        )
        self.hdr_desc.grid(row=0, column=3, sticky="w", padx=(10, 0))

        self.fav_btn = ctk.CTkButton(
            self.header_bar,
            text="☆",
            width=36, height=36,
            fg_color="transparent",
            hover_color=BG3,
            text_color=TEXT2,
            font=ctk.CTkFont(size=18),
            command=self._toggle_favourite,
        )
        self.fav_btn.grid(row=0, column=4, padx=(0, 12), sticky="e")
        self.header_bar.columnconfigure(3, weight=1)

        self.content_frame = ctk.CTkFrame(self.content_wrapper, fg_color=BG, corner_radius=0)
        self.content_frame.grid(row=1, column=0, sticky="nsew")
        self.content_frame.grid_rowconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(0, weight=1)

        self._current_widget = None

    # ── Mousewheel (Windows fix) ───────────────────────────────────────────────

    def _setup_mousewheel(self):
        """Global handler: scroll the nearest CTkScrollableFrame ancestor."""
        def _on_wheel(event):
            widget = event.widget
            while widget is not None:
                if isinstance(widget, ctk.CTkScrollableFrame):
                    widget._parent_canvas.yview_scroll(
                        int(-1 * (event.delta / 60)), "units"
                    )
                    return
                widget = getattr(widget, "master", None)

        self.bind_all("<MouseWheel>", _on_wheel)

    # ── Navigation ────────────────────────────────────────────────────────────

    def _show_dashboard(self):
        self._current_tool_id = None
        self.header_bar.grid_remove()
        self._swap_content(
            Dashboard(
                self.content_frame,
                on_tool_select=self.show_tool,
                db=self.db,
                settings=self.settings,
                registry=self.registry,
            )
        )

    def show_tool(self, tool_id: str):
        tool_cls = self.registry.get_tool(tool_id)
        if not tool_cls:
            return

        self._current_tool_id = tool_id
        self.settings.add_recent_tool(tool_id)
        self.db.add_history(tool_id, tool_cls.name)
        self._refresh_dynamic_sections()
        self.sidebar.set_active_tool(tool_id)

        self.header_bar.grid()
        self.hdr_icon.configure(text=tool_cls.icon)
        self.hdr_title.configure(text=tool_cls.name)
        self.hdr_desc.configure(text=tool_cls.description)
        self._update_fav_button()

        if tool_id not in self._tool_frames:
            instance = tool_cls(db=self.db, settings=self.settings)
            frame = instance.build(self.content_frame)
            self._tool_frames[tool_id] = frame

        self._swap_content(self._tool_frames[tool_id])

    def _swap_content(self, new_widget):
        if self._current_widget is not None:
            self._current_widget.grid_remove()
        new_widget.grid(row=0, column=0, sticky="nsew")
        self._current_widget = new_widget

    # ── Favourites ────────────────────────────────────────────────────────────

    def _toggle_favourite(self):
        if not self._current_tool_id:
            return
        if self.db.is_favourite(self._current_tool_id):
            self.db.remove_favourite(self._current_tool_id)
        else:
            self.db.add_favourite(self._current_tool_id)
        self._update_fav_button()
        self._refresh_dynamic_sections()

    def _update_fav_button(self):
        if not self._current_tool_id:
            return
        is_fav = self.db.is_favourite(self._current_tool_id)
        self.fav_btn.configure(text="★" if is_fav else "☆", text_color=ACCENT if is_fav else TEXT2)

    def _refresh_dynamic_sections(self):
        fav_ids = self.db.get_favourites()
        recent_ids = self.settings.get_recent_tools()
        self.sidebar.refresh_favourites(fav_ids)
        self.sidebar.refresh_recents(recent_ids)
