# ─────────────────────────────────────────────
#  Voice Agent — Persistent Memory System
#
#  Storage layout:
#    memory/conversations.db  — every turn ever spoken (SQLite)
#    memory/facts.db          — discrete remembered facts (SQLite, same file)
#    memory/user_profile.json — structured learned profile
#    memory/behavioral_stats.json — tool/app/hour counters
# ─────────────────────────────────────────────
import json
import sqlite3
import uuid
from datetime import datetime
from pathlib import Path

# ── Storage paths ─────────────────────────────────────────────────────── #

MEMORY_DIR   = Path(__file__).parent / "memory"
MEMORY_DIR.mkdir(exist_ok=True)

DB_PATH      = MEMORY_DIR / "conversations.db"
PROFILE_PATH = MEMORY_DIR / "user_profile.json"
STATS_PATH   = MEMORY_DIR / "behavioral_stats.json"


# ══════════════════════════════════════════════════════════════════════ #
#  MemoryManager                                                          #
# ══════════════════════════════════════════════════════════════════════ #

class MemoryManager:
    """
    Manages all persistent memory across sessions.

    Loaded once at import as a global singleton (``mem``).
    """

    def __init__(self):
        self._init_db()
        self.profile = self._load_json(PROFILE_PATH, self._default_profile())
        self.stats   = self._load_json(STATS_PATH,   self._default_stats())
        self.session_id: str = ""

    # ── Schema defaults ───────────────────────────────────────────────── #

    @staticmethod
    def _default_profile() -> dict:
        return {
            "name":          None,
            "style":         "neutral",   # casual | formal | neutral
            "facts":         [],          # free-text facts (kept for backwards compat)
            "preferences":   [],
            "corrections":   [],          # things to avoid repeating
            "total_sessions":     0,
            "total_interactions": 0,
            "first_seen": datetime.now().isoformat(),
            "last_seen":  datetime.now().isoformat(),
        }

    @staticmethod
    def _default_stats() -> dict:
        return {
            "tool_counts":   {},   # tool_name  → int
            "top_apps":      {},   # app_name   → int
            "hour_activity": {},   # "9"        → int
        }

    # ── SQLite ────────────────────────────────────────────────────────── #

    def _init_db(self):
        with self._conn() as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS conversations (
                    id         INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT    NOT NULL,
                    timestamp  TEXT    NOT NULL,
                    role       TEXT    NOT NULL,
                    content    TEXT    NOT NULL
                )""")
            db.execute("CREATE INDEX IF NOT EXISTS idx_session ON conversations(session_id)")
            db.execute("""
                CREATE TABLE IF NOT EXISTS facts (
                    id        INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    source    TEXT NOT NULL,
                    content   TEXT NOT NULL UNIQUE
                )""")

    def _conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        return conn

    # ── JSON helpers ──────────────────────────────────────────────────── #

    @staticmethod
    def _load_json(path: Path, default: dict) -> dict:
        if path.exists():
            try:
                return json.loads(path.read_text(encoding="utf-8"))
            except Exception:
                pass
        return default

    @staticmethod
    def _save_json(path: Path, data: dict):
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    # ── Session lifecycle ─────────────────────────────────────────────── #

    def start_session(self) -> str:
        """Call once at agent startup — assigns a new session ID."""
        self.session_id = (
            datetime.now().strftime("%Y%m%d_%H%M%S") + "_" + uuid.uuid4().hex[:6]
        )
        self.profile["total_sessions"] += 1
        self.profile["last_seen"] = datetime.now().isoformat()
        self._save_json(PROFILE_PATH, self.profile)
        print(f"[Memory] Session {self.session_id} started. "
              f"Total sessions: {self.profile['total_sessions']}")
        return self.session_id

    # ── Conversation logging ──────────────────────────────────────────── #

    def log_turn(self, role: str, content: str):
        """Persist a single conversation turn."""
        with self._conn() as db:
            db.execute(
                "INSERT INTO conversations (session_id, timestamp, role, content) "
                "VALUES (?, ?, ?, ?)",
                (self.session_id, datetime.now().isoformat(), role, content),
            )
        if role == "user":
            self.profile["total_interactions"] += 1
            h = str(datetime.now().hour)
            self.stats["hour_activity"][h] = self.stats["hour_activity"].get(h, 0) + 1
            self._save_json(STATS_PATH, self.stats)

    def log_tool(self, tool_name: str, app_hint: str = ""):
        """Track which tools / apps are used most."""
        self.stats["tool_counts"][tool_name] = (
            self.stats["tool_counts"].get(tool_name, 0) + 1
        )
        if app_hint:
            self.stats["top_apps"][app_hint] = (
                self.stats["top_apps"].get(app_hint, 0) + 1
            )
        self._save_json(STATS_PATH, self.stats)

    # ── Facts (explicit memories) ─────────────────────────────────────── #

    def add_fact(self, content: str, source: str = "user") -> str:
        """Store a discrete fact. Silently ignores duplicates."""
        content = content.strip()
        if not content:
            return "Nothing to remember."
        try:
            with self._conn() as db:
                db.execute(
                    "INSERT OR IGNORE INTO facts (timestamp, source, content) VALUES (?,?,?)",
                    (datetime.now().isoformat(), source, content),
                )
        except Exception as e:
            return f"Could not save memory: {e}"
        return f"Got it — I'll remember: {content}"

    def remove_fact(self, keyword: str) -> str:
        """Delete facts that contain keyword (case-insensitive)."""
        with self._conn() as db:
            c = db.execute(
                "DELETE FROM facts WHERE lower(content) LIKE ?",
                (f"%{keyword.lower()}%",),
            )
        removed = c.rowcount
        return f"Removed {removed} memor{'y' if removed==1 else 'ies'}." if removed else "No matching memory found."

    def list_facts(self) -> list[str]:
        with self._conn() as db:
            rows = db.execute(
                "SELECT content FROM facts ORDER BY id DESC LIMIT 50"
            ).fetchall()
        return [r["content"] for r in rows]

    # ── Profile updates ───────────────────────────────────────────────── #

    def update_name(self, name: str):
        name = name.strip().title()
        if name and name != self.profile.get("name"):
            self.profile["name"] = name
            self._save_json(PROFILE_PATH, self.profile)
            print(f"[Memory] Name updated: {name}")

    def update_style(self, style: str):
        if style in ("formal", "casual", "neutral"):
            if style != self.profile.get("style"):
                self.profile["style"] = style
                self._save_json(PROFILE_PATH, self.profile)
                print(f"[Memory] Style updated: {style}")

    def add_preference(self, pref: str):
        pref = pref.strip()
        if pref and pref not in self.profile["preferences"]:
            self.profile["preferences"].append(pref)
            self._save_json(PROFILE_PATH, self.profile)

    def add_correction(self, text: str):
        text = text.strip()
        if text:
            self.profile["corrections"].append(text)
            self.profile["corrections"] = self.profile["corrections"][-20:]
            self._save_json(PROFILE_PATH, self.profile)

    # ── Cross-session history ─────────────────────────────────────────── #

    def get_recent_turns(self, limit: int = 8) -> list[dict]:
        """Return the last `limit` turns from any prior session (not current)."""
        with self._conn() as db:
            rows = db.execute(
                "SELECT role, content FROM conversations "
                "WHERE session_id != ? ORDER BY id DESC LIMIT ?",
                (self.session_id, limit),
            ).fetchall()
        return [{"role": r["role"], "content": r["content"]} for r in reversed(rows)]

    # ── Context for system prompt ─────────────────────────────────────── #

    def build_context(self) -> str:
        """Return a plain-English paragraph injected into the system prompt."""
        lines: list[str] = []

        name = self.profile.get("name")
        if name:
            lines.append(f"The user's name is {name}.")

        style = self.profile.get("style", "neutral")
        if style == "casual":
            lines.append("Use casual, friendly language to match the user's relaxed tone.")
        elif style == "formal":
            lines.append("Use formal, professional language.")

        facts = self.list_facts()
        if facts:
            lines.append("Known facts: " + "; ".join(facts[:10]) + ".")

        prefs = self.profile.get("preferences", [])
        if prefs:
            lines.append("User preferences: " + "; ".join(prefs[:5]) + ".")

        corrections = self.profile.get("corrections", [])
        if corrections:
            lines.append("Avoid repeating these past mistakes: " + "; ".join(corrections[-3:]) + ".")

        top_tools = sorted(
            self.stats["tool_counts"].items(), key=lambda x: x[1], reverse=True
        )[:3]
        if top_tools:
            nice = [t.replace("_", " ") for t, _ in top_tools]
            lines.append(f"Most common tasks: {', '.join(nice)}.")

        if self.stats["hour_activity"]:
            peak_h = max(self.stats["hour_activity"].items(), key=lambda x: x[1])[0]
            h = int(peak_h)
            lines.append(f"Usually most active around {h%12 or 12} {'AM' if h<12 else 'PM'}.")

        n = self.profile.get("total_sessions", 0)
        if n > 1:
            lines.append(f"This is session {n} — you have spoken before.")

        return "\n".join(lines) if lines else ""

    # ── Human-readable summary ────────────────────────────────────────── #

    def profile_summary(self) -> str:
        facts = self.list_facts()
        p, s  = self.profile, self.stats

        top_tools = sorted(s["tool_counts"].items(), key=lambda x: x[1], reverse=True)[:5]
        top_apps  = sorted(s["top_apps"].items(),    key=lambda x: x[1], reverse=True)[:5]

        return "\n".join([
            f"Name:          {p.get('name') or 'not known'}",
            f"Style:         {p.get('style', 'neutral')}",
            f"Sessions:      {p.get('total_sessions', 0)}",
            f"Interactions:  {p.get('total_interactions', 0)}",
            f"First seen:    {p.get('first_seen', '')[:10]}",
            f"Last seen:     {p.get('last_seen', '')[:10]}",
            "",
            "Stored facts:  " + ("; ".join(facts) if facts else "none"),
            "Preferences:   " + ("; ".join(p.get("preferences", [])) or "none"),
            "Corrections:   " + ("; ".join(p.get("corrections", [])[-5:]) or "none"),
            "",
            "Top tools: " + (", ".join(f"{t}×{c}" for t, c in top_tools) or "none"),
            "Top apps:  " + (", ".join(f"{a}×{c}" for a, c in top_apps)  or "none"),
        ])


# ── Global singleton (imported everywhere as `from memory import mem`) ── #
mem = MemoryManager()
