import sqlite3
from datetime import datetime
from typing import List, Optional


class Database:
    def __init__(self, db_path: str = "bot_data.db"):
        self.db_path = db_path
        self.init_db()

    def init_db(self):
        """Initialize database tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Table for notified titles
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS notified_titles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                notified_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(title)
            )
        """)

        # Table for watchlist cache
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS watchlist_cache (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                year INTEGER,
                media_type TEXT,
                cached_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(title, year)
            )
        """)

        # Table for statistics
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                matches_found INTEGER DEFAULT 0,
                messages_processed INTEGER DEFAULT 0,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Initialize stats if empty
        cursor.execute("SELECT COUNT(*) FROM stats")
        if cursor.fetchone()[0] == 0:
            cursor.execute("INSERT INTO stats (matches_found, messages_processed) VALUES (0, 0)")

        conn.commit()
        conn.close()

    def is_title_notified(self, title: str) -> bool:
        """Check if a title has already been notified"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM notified_titles WHERE title = ?", (title,))
        count = cursor.fetchone()[0]
        conn.close()
        return count > 0

    def add_notified_title(self, title: str):
        """Add a title to the notified list"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO notified_titles (title) VALUES (?)", (title,))
            conn.commit()
        except sqlite3.IntegrityError:
            pass  # Already exists
        conn.close()

    def update_watchlist_cache(self, titles: List[dict]):
        """Update the watchlist cache"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Clear old cache
        cursor.execute("DELETE FROM watchlist_cache")

        # Insert new cache
        for item in titles:
            cursor.execute("""
                INSERT INTO watchlist_cache (title, year, media_type)
                VALUES (?, ?, ?)
            """, (item['title'], item.get('year'), item.get('type')))

        conn.commit()
        conn.close()

    def get_watchlist_cache(self) -> List[dict]:
        """Get cached watchlist"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT title, year, media_type FROM watchlist_cache")
        rows = cursor.fetchall()
        conn.close()

        return [{'title': row[0], 'year': row[1], 'type': row[2]} for row in rows]

    def increment_stat(self, stat_name: str):
        """Increment a statistic counter"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(f"""
            UPDATE stats 
            SET {stat_name} = {stat_name} + 1, 
                last_updated = CURRENT_TIMESTAMP
        """)
        conn.commit()
        conn.close()

    def get_stats(self) -> dict:
        """Get statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT matches_found, messages_processed, last_updated FROM stats")
        row = cursor.fetchone()
        conn.close()

        return {
            'matches_found': row[0],
            'messages_processed': row[1],
            'last_updated': row[2]
        }

    def get_notified_titles(self) -> List[str]:
        """Get all notified titles"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT title, notified_at FROM notified_titles ORDER BY notified_at DESC LIMIT 20")
        rows = cursor.fetchall()
        conn.close()
        return rows
