"""Notes — create, edit, and search developer notes with tags."""

import json
import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG2, BG3, BG4, BORDER, TEXT, TEXT2, TEXT3, ACCENT, SUCCESS, ERROR, FONT_SM, FONT_BASE


class Notes(BaseTool):
    name = "Notes"
    description = "Create and manage developer notes with tags and full-text search."
    category = "learning"
    icon = "📓"
    tags = ["notes", "markdown", "write", "knowledge", "memo"]

    def build(self, parent) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        # Two-column layout: note list (left) + editor (right)
        main = ctk.CTkFrame(frame, fg_color="transparent")
        main.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        main.grid_rowconfigure(0, weight=1)
        main.grid_columnconfigure(1, weight=1)

        # ── Left: note list ────────────────────────────────────────────────────
        left = ctk.CTkFrame(main, fg_color=BG2, corner_radius=10, width=240)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        left.grid_propagate(False)
        left.grid_rowconfigure(2, weight=1)
        left.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(left, text="Notes", font=ctk.CTkFont(size=13, weight="bold"), text_color=ACCENT).grid(
            row=0, column=0, sticky="w", padx=14, pady=(12, 6))

        self.note_search = self.make_entry(left, placeholder="Search…")
        self.note_search.grid(row=1, column=0, padx=10, pady=(0, 6), sticky="ew")
        self.note_search.bind("<KeyRelease>", lambda e: self._refresh_list())

        self.note_list_scroll = ctk.CTkScrollableFrame(left, fg_color="transparent",
                                                        scrollbar_button_color=BG3, width=200)
        self.note_list_scroll.grid(row=2, column=0, sticky="nsew", padx=4, pady=(0, 4))
        self.note_list_scroll.grid_columnconfigure(0, weight=1)

        self.make_button(left, "+ New Note", self._new_note, width=200, height=32).grid(
            row=3, column=0, padx=10, pady=(4, 10))

        # ── Right: editor ──────────────────────────────────────────────────────
        right = ctk.CTkFrame(main, fg_color="transparent")
        right.grid(row=0, column=1, sticky="nsew")
        right.grid_rowconfigure(2, weight=1)
        right.grid_columnconfigure(0, weight=1)

        title_row = ctk.CTkFrame(right, fg_color="transparent")
        title_row.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        title_row.columnconfigure(0, weight=1)
        self.title_entry = self.make_entry(title_row, placeholder="Note title…")
        self.title_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.save_btn = self.make_button(title_row, "Save", self._save_note, width=80, height=36)
        self.save_btn.grid(row=0, column=1, padx=(0, 8))
        self.del_btn = self.make_button(title_row, "Delete", self._delete_note, accent=False, width=80, height=36)
        self.del_btn.grid(row=0, column=2)

        tags_row = ctk.CTkFrame(right, fg_color="transparent")
        tags_row.grid(row=1, column=0, sticky="ew", pady=(0, 6))
        ctk.CTkLabel(tags_row, text="Tags:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 6))
        self.tags_entry = self.make_entry(tags_row, placeholder="comma, separated, tags")
        self.tags_entry.pack(side="left", fill="x", expand=True)

        self.editor = self.make_textbox(right, height=400)
        self.editor.grid(row=2, column=0, sticky="nsew")

        self.status_lbl = ctk.CTkLabel(right, text="", text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM))
        self.status_lbl.grid(row=3, column=0, sticky="w", pady=(4, 0))

        self._current_note_id: int | None = None
        self._refresh_list()

        return frame

    def _refresh_list(self):
        for w in self.note_list_scroll.winfo_children():
            w.destroy()
        search = self.note_search.get().strip()
        notes = self.db.get_notes(search) if self.db else []
        for note in notes:
            btn = ctk.CTkButton(
                self.note_list_scroll,
                text=note["title"][:28] + ("…" if len(note["title"]) > 28 else ""),
                anchor="w",
                fg_color="transparent",
                hover_color=BG3,
                text_color=TEXT,
                font=ctk.CTkFont(size=FONT_SM),
                height=30,
                corner_radius=6,
                command=lambda nid=note["id"]: self._load_note(nid),
            )
            btn.pack(fill="x", padx=4, pady=1)
        if not notes:
            ctk.CTkLabel(self.note_list_scroll, text="No notes yet",
                         text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM)).pack(pady=12)

    def _new_note(self):
        self._current_note_id = None
        self.title_entry.delete(0, "end")
        self.tags_entry.delete(0, "end")
        self.editor.delete("1.0", "end")
        self.status_lbl.configure(text="New note — press Save")
        self.title_entry.focus()

    def _load_note(self, note_id: int):
        if not self.db:
            return
        note = self.db.get_note(note_id)
        if not note:
            return
        self._current_note_id = note_id
        self.title_entry.delete(0, "end")
        self.title_entry.insert(0, note["title"])
        self.tags_entry.delete(0, "end")
        tags = json.loads(note["tags"] or "[]")
        self.tags_entry.insert(0, ", ".join(tags))
        self.editor.delete("1.0", "end")
        self.editor.insert("end", note["content"] or "")
        self.status_lbl.configure(text=f"Loaded: {note['title']}", text_color=ACCENT)

    def _save_note(self):
        title = self.title_entry.get().strip()
        if not title:
            self.status_lbl.configure(text="⚠ Enter a title", text_color=ERROR)
            return
        content = self.get_textbox_text(self.editor)
        tags_raw = self.tags_entry.get().strip()
        tags = [t.strip() for t in tags_raw.split(",") if t.strip()] if tags_raw else []
        if not self.db:
            return
        if self._current_note_id is None:
            self._current_note_id = self.db.create_note(title, content, tags)
        else:
            self.db.update_note(self._current_note_id, title, content, tags)
        self.status_lbl.configure(text="✓ Saved", text_color=SUCCESS)
        self._refresh_list()

    def _delete_note(self):
        if self._current_note_id is None:
            return
        if self.db:
            self.db.delete_note(self._current_note_id)
        self._current_note_id = None
        self._new_note()
        self._refresh_list()
        self.status_lbl.configure(text="Deleted", text_color=SUCCESS)
