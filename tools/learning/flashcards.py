"""Flashcards — create and study flashcard decks."""

import random
import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG2, BG3, BG4, TEXT, TEXT2, TEXT3, ACCENT, ACCENT2, SUCCESS, ERROR, FONT_SM, FONT_LG, FONT_XL


class Flashcards(BaseTool):
    name = "Flashcards"
    description = "Create decks of flashcards and use them to study concepts and terminology."
    category = "learning"
    icon = "🃏"
    tags = ["flashcards", "study", "memorise", "quiz", "learn"]

    def build(self, parent) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        tabs = ctk.CTkTabview(frame, fg_color="transparent",
                              segmented_button_fg_color=BG3,
                              segmented_button_selected_color=ACCENT,
                              segmented_button_selected_hover_color=ACCENT,
                              segmented_button_unselected_color=BG3,
                              segmented_button_unselected_hover_color="#333",
                              text_color=TEXT)
        tabs.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        tabs.add("Study")
        tabs.add("Manage")

        self._build_study(tabs.tab("Study"))
        self._build_manage(tabs.tab("Manage"))

        return frame

    # ── Study tab ─────────────────────────────────────────────────────────────

    def _build_study(self, tab):
        tab.grid_rowconfigure(2, weight=1)
        tab.grid_columnconfigure(0, weight=1)
        pad = {"padx": 24, "sticky": "ew"}

        # Deck selector
        deck_row = ctk.CTkFrame(tab, fg_color="transparent")
        deck_row.grid(row=0, column=0, pady=(14, 8), **pad)
        ctk.CTkLabel(deck_row, text="Deck:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 8))
        self.study_deck_combo = self.make_combo(deck_row, ["— select deck —"], width=240)
        self.study_deck_combo.pack(side="left", padx=(0, 10))
        self.make_button(deck_row, "Start", self._start_study, width=90).pack(side="left")

        self.study_status = ctk.CTkLabel(tab, text="Select a deck to begin studying.",
                                          text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM))
        self.study_status.grid(row=1, column=0, **pad, pady=(0, 8))

        # Card display
        self.card_frame = ctk.CTkFrame(tab, fg_color=BG3, corner_radius=16, cursor="hand2")
        self.card_frame.grid(row=2, column=0, sticky="nsew", padx=24, pady=(0, 10))
        self.card_frame.grid_rowconfigure(0, weight=1)
        self.card_frame.grid_columnconfigure(0, weight=1)
        self.card_label = ctk.CTkLabel(
            self.card_frame, text="No cards",
            font=ctk.CTkFont(size=FONT_LG), text_color=TEXT2,
            wraplength=600, justify="center",
        )
        self.card_label.grid(row=0, column=0, padx=30, pady=30)
        self.card_frame.bind("<Button-1>", self._flip_card)
        self.card_label.bind("<Button-1>", self._flip_card)
        self._showing_front = True

        # Navigation
        nav_row = ctk.CTkFrame(tab, fg_color="transparent")
        nav_row.grid(row=3, column=0, pady=(0, 12))
        self.make_button(nav_row, "◀ Prev", self._prev_card, accent=False, width=100).pack(side="left", padx=(0, 10))
        self.make_button(nav_row, "Flip Card", self._flip_card, width=120).pack(side="left", padx=(0, 10))
        self.make_button(nav_row, "Shuffle", self._shuffle, accent=False, width=100).pack(side="left", padx=(0, 10))
        self.make_button(nav_row, "Next ▶", self._next_card, accent=False, width=100).pack(side="left")

        self._study_cards: list = []
        self._card_index = 0

    def _build_manage(self, tab):
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(3, weight=1)
        pad = {"padx": 20, "sticky": "ew"}

        # New deck
        ctk.CTkLabel(tab, text="Create new deck:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=0, column=0, sticky="w", padx=20, pady=(14, 3))
        deck_row = ctk.CTkFrame(tab, fg_color="transparent")
        deck_row.grid(row=1, column=0, **pad, pady=(0, 8))
        deck_row.columnconfigure(0, weight=1)
        self.new_deck_entry = self.make_entry(deck_row, placeholder="Deck name")
        self.new_deck_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.make_button(deck_row, "Create Deck", self._create_deck, width=130).grid(row=0, column=1)

        # Add card
        ctk.CTkLabel(tab, text="Add card:", text_color=TEXT2,
                     font=ctk.CTkFont(size=FONT_SM)).grid(row=2, column=0, sticky="w", padx=20, pady=(4, 3))
        card_frame = ctk.CTkFrame(tab, fg_color="transparent")
        card_frame.grid(row=3, column=0, **pad, pady=(0, 8))
        card_frame.grid_columnconfigure((0, 2), weight=1)

        ctk.CTkLabel(card_frame, text="Deck:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).grid(row=0, column=0, sticky="w")
        self.card_deck_combo = self.make_combo(card_frame, ["— no decks yet —"], width=180)
        self.card_deck_combo.grid(row=1, column=0, sticky="ew", padx=(0, 10), pady=(2, 0))

        ctk.CTkLabel(card_frame, text="Front:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).grid(row=0, column=1, sticky="w")
        self.front_box = self.make_textbox(card_frame, height=80)
        self.front_box.grid(row=1, column=1, sticky="ew", padx=(0, 10), pady=(2, 0))

        ctk.CTkLabel(card_frame, text="Back:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).grid(row=0, column=2, sticky="w")
        self.back_box = self.make_textbox(card_frame, height=80)
        self.back_box.grid(row=1, column=2, sticky="ew", pady=(2, 0))

        self.make_button(tab, "Add Card", self._add_card, width=120).grid(row=4, column=0, sticky="w", padx=20, pady=(0, 10))
        self.manage_status = ctk.CTkLabel(tab, text="", text_color=TEXT3, font=ctk.CTkFont(size=FONT_SM))
        self.manage_status.grid(row=5, column=0, sticky="w", padx=20)

        self._refresh_decks()

    # ── Deck management ────────────────────────────────────────────────────────

    def _refresh_decks(self):
        decks = self.db.get_decks() if self.db else []
        names = [d["name"] for d in decks] if decks else ["— no decks yet —"]
        self.study_deck_combo.configure(values=names)
        self.card_deck_combo.configure(values=names)
        if names and names[0] != "— no decks yet —":
            self.study_deck_combo.set(names[0])
            self.card_deck_combo.set(names[0])

    def _create_deck(self):
        name = self.new_deck_entry.get().strip()
        if not name or not self.db:
            return
        self.db.create_deck(name)
        self.new_deck_entry.delete(0, "end")
        self._refresh_decks()
        self.manage_status.configure(text=f"✓ Created deck '{name}'", text_color=SUCCESS)

    def _add_card(self):
        deck_name = self.card_deck_combo.get()
        front = self.get_textbox_text(self.front_box)
        back = self.get_textbox_text(self.back_box)
        if not front or not back or not self.db:
            self.manage_status.configure(text="⚠ Fill in front and back", text_color=ERROR)
            return
        decks = self.db.get_decks()
        deck = next((d for d in decks if d["name"] == deck_name), None)
        if not deck:
            self.manage_status.configure(text="⚠ Select or create a deck first", text_color=ERROR)
            return
        self.db.add_card(deck["id"], front, back)
        self.front_box.delete("1.0", "end")
        self.back_box.delete("1.0", "end")
        self.manage_status.configure(text="✓ Card added", text_color=SUCCESS)

    # ── Study session ──────────────────────────────────────────────────────────

    def _start_study(self):
        deck_name = self.study_deck_combo.get()
        if not self.db:
            return
        decks = self.db.get_decks()
        deck = next((d for d in decks if d["name"] == deck_name), None)
        if not deck:
            return
        self._study_cards = list(self.db.get_cards(deck["id"]))
        if not self._study_cards:
            self.study_status.configure(text="No cards in this deck yet.")
            return
        self._card_index = 0
        self._showing_front = True
        self._show_card()
        self.study_status.configure(
            text=f"Studying '{deck_name}' — {len(self._study_cards)} cards  |  Click card to flip",
            text_color=ACCENT)

    def _show_card(self):
        if not self._study_cards:
            return
        card = self._study_cards[self._card_index]
        label = card["front"] if self._showing_front else card["back"]
        side = "FRONT" if self._showing_front else "BACK"
        idx = f"{self._card_index + 1}/{len(self._study_cards)}"
        self.card_label.configure(
            text=f"[{side}]  {idx}\n\n{label}",
            text_color=TEXT if not self._showing_front else ACCENT,
        )

    def _flip_card(self, *_):
        self._showing_front = not self._showing_front
        self._show_card()

    def _next_card(self):
        if self._study_cards:
            self._card_index = (self._card_index + 1) % len(self._study_cards)
            self._showing_front = True
            self._show_card()

    def _prev_card(self):
        if self._study_cards:
            self._card_index = (self._card_index - 1) % len(self._study_cards)
            self._showing_front = True
            self._show_card()

    def _shuffle(self):
        if self._study_cards:
            random.shuffle(self._study_cards)
            self._card_index = 0
            self._showing_front = True
            self._show_card()
