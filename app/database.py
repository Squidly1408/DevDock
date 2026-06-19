"""SQLite database manager for DevDock — history, favourites, notes, flashcards."""

import sqlite3
import json
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).parent.parent / "data" / "devdock.db"


class Database:
    def __init__(self):
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._create_tables()

    def _create_tables(self):
        c = self.conn.cursor()
        c.executescript("""
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tool_id TEXT NOT NULL,
                tool_name TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                summary TEXT
            );

            CREATE TABLE IF NOT EXISTS favourites (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tool_id TEXT NOT NULL UNIQUE
            );

            CREATE TABLE IF NOT EXISTS usage_stats (
                tool_id TEXT PRIMARY KEY,
                count INTEGER DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT,
                tags TEXT DEFAULT '[]',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS flashcard_decks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                description TEXT,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS flashcards (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                deck_id INTEGER NOT NULL,
                front TEXT NOT NULL,
                back TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(deck_id) REFERENCES flashcard_decks(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS resources (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                url TEXT,
                category TEXT DEFAULT 'General',
                notes TEXT,
                completed INTEGER DEFAULT 0,
                created_at TEXT NOT NULL
            );
        """)
        self.conn.commit()

    # ── History ──────────────────────────────────────────────────────────────

    def add_history(self, tool_id: str, tool_name: str, summary: str = ""):
        now = datetime.now().isoformat(timespec="seconds")
        self.conn.execute(
            "INSERT INTO history (tool_id, tool_name, timestamp, summary) VALUES (?,?,?,?)",
            (tool_id, tool_name, now, summary),
        )
        # Increment usage stats
        self.conn.execute(
            "INSERT INTO usage_stats (tool_id, count) VALUES (?,1) "
            "ON CONFLICT(tool_id) DO UPDATE SET count = count + 1",
            (tool_id,),
        )
        self.conn.commit()

    def get_history(self, limit: int = 50):
        return self.conn.execute(
            "SELECT * FROM history ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()

    def clear_history(self):
        self.conn.execute("DELETE FROM history")
        self.conn.commit()

    # ── Favourites ────────────────────────────────────────────────────────────

    def add_favourite(self, tool_id: str):
        self.conn.execute(
            "INSERT OR IGNORE INTO favourites (tool_id) VALUES (?)", (tool_id,)
        )
        self.conn.commit()

    def remove_favourite(self, tool_id: str):
        self.conn.execute("DELETE FROM favourites WHERE tool_id=?", (tool_id,))
        self.conn.commit()

    def is_favourite(self, tool_id: str) -> bool:
        row = self.conn.execute(
            "SELECT 1 FROM favourites WHERE tool_id=?", (tool_id,)
        ).fetchone()
        return row is not None

    def get_favourites(self):
        return [r["tool_id"] for r in self.conn.execute("SELECT tool_id FROM favourites").fetchall()]

    def clear_favourites(self):
        self.conn.execute("DELETE FROM favourites")
        self.conn.commit()

    # ── Usage stats ───────────────────────────────────────────────────────────

    def get_top_tools(self, limit: int = 10):
        return self.conn.execute(
            "SELECT tool_id, count FROM usage_stats ORDER BY count DESC LIMIT ?", (limit,)
        ).fetchall()

    # ── Notes ─────────────────────────────────────────────────────────────────

    def create_note(self, title: str, content: str = "", tags: list = None):
        now = datetime.now().isoformat(timespec="seconds")
        tags_json = json.dumps(tags or [])
        cur = self.conn.execute(
            "INSERT INTO notes (title, content, tags, created_at, updated_at) VALUES (?,?,?,?,?)",
            (title, content, tags_json, now, now),
        )
        self.conn.commit()
        return cur.lastrowid

    def update_note(self, note_id: int, title: str, content: str, tags: list = None):
        now = datetime.now().isoformat(timespec="seconds")
        self.conn.execute(
            "UPDATE notes SET title=?, content=?, tags=?, updated_at=? WHERE id=?",
            (title, content, json.dumps(tags or []), now, note_id),
        )
        self.conn.commit()

    def delete_note(self, note_id: int):
        self.conn.execute("DELETE FROM notes WHERE id=?", (note_id,))
        self.conn.commit()

    def get_notes(self, search: str = ""):
        if search:
            return self.conn.execute(
                "SELECT * FROM notes WHERE title LIKE ? OR content LIKE ? ORDER BY updated_at DESC",
                (f"%{search}%", f"%{search}%"),
            ).fetchall()
        return self.conn.execute("SELECT * FROM notes ORDER BY updated_at DESC").fetchall()

    def get_note(self, note_id: int):
        return self.conn.execute("SELECT * FROM notes WHERE id=?", (note_id,)).fetchone()

    # ── Flashcard decks ───────────────────────────────────────────────────────

    def create_deck(self, name: str, description: str = ""):
        now = datetime.now().isoformat(timespec="seconds")
        cur = self.conn.execute(
            "INSERT OR IGNORE INTO flashcard_decks (name, description, created_at) VALUES (?,?,?)",
            (name, description, now),
        )
        self.conn.commit()
        return cur.lastrowid

    def get_decks(self):
        return self.conn.execute("SELECT * FROM flashcard_decks ORDER BY name").fetchall()

    def delete_deck(self, deck_id: int):
        self.conn.execute("DELETE FROM flashcard_decks WHERE id=?", (deck_id,))
        self.conn.commit()

    # ── Flashcards ─────────────────────────────────────────────────────────────

    def add_card(self, deck_id: int, front: str, back: str):
        now = datetime.now().isoformat(timespec="seconds")
        cur = self.conn.execute(
            "INSERT INTO flashcards (deck_id, front, back, created_at) VALUES (?,?,?,?)",
            (deck_id, front, back, now),
        )
        self.conn.commit()
        return cur.lastrowid

    def get_cards(self, deck_id: int):
        return self.conn.execute(
            "SELECT * FROM flashcards WHERE deck_id=? ORDER BY id", (deck_id,)
        ).fetchall()

    def delete_card(self, card_id: int):
        self.conn.execute("DELETE FROM flashcards WHERE id=?", (card_id,))
        self.conn.commit()

    # ── Resources ─────────────────────────────────────────────────────────────

    def add_resource(self, title: str, url: str = "", category: str = "General", notes: str = ""):
        now = datetime.now().isoformat(timespec="seconds")
        cur = self.conn.execute(
            "INSERT INTO resources (title, url, category, notes, created_at) VALUES (?,?,?,?,?)",
            (title, url, category, notes, now),
        )
        self.conn.commit()
        return cur.lastrowid

    def update_resource(self, resource_id: int, **kwargs):
        fields = ", ".join(f"{k}=?" for k in kwargs)
        values = list(kwargs.values()) + [resource_id]
        self.conn.execute(f"UPDATE resources SET {fields} WHERE id=?", values)
        self.conn.commit()

    def delete_resource(self, resource_id: int):
        self.conn.execute("DELETE FROM resources WHERE id=?", (resource_id,))
        self.conn.commit()

    def get_resources(self, category: str = None):
        if category:
            return self.conn.execute(
                "SELECT * FROM resources WHERE category=? ORDER BY created_at DESC", (category,)
            ).fetchall()
        return self.conn.execute("SELECT * FROM resources ORDER BY created_at DESC").fetchall()

    def close(self):
        self.conn.close()
