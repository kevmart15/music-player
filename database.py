import sqlite3
import os
from datetime import datetime


class Database:
    def __init__(self, db_path):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self._create_tables()

    def _create_tables(self):
        self.conn.executescript("""
            CREATE TABLE IF NOT EXISTS tracks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filepath TEXT UNIQUE NOT NULL,
                title TEXT,
                artist TEXT,
                album TEXT,
                genre TEXT,
                duration_ms INTEGER DEFAULT 0,
                cover_art BLOB,
                date_added TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS playlists (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS playlist_tracks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                playlist_id INTEGER NOT NULL,
                track_id INTEGER NOT NULL,
                position INTEGER NOT NULL,
                FOREIGN KEY (playlist_id) REFERENCES playlists(id) ON DELETE CASCADE,
                FOREIGN KEY (track_id) REFERENCES tracks(id) ON DELETE CASCADE,
                UNIQUE(playlist_id, track_id)
            );
        """)
        self.conn.commit()

    # --- Tracks ---

    def add_track(self, filepath, title, artist, album, genre, duration_ms, cover_art=None):
        now = datetime.now().isoformat()
        try:
            cur = self.conn.execute(
                "INSERT INTO tracks (filepath, title, artist, album, genre, duration_ms, cover_art, date_added) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (filepath, title, artist, album, genre, duration_ms, cover_art, now)
            )
            self.conn.commit()
            return cur.lastrowid
        except sqlite3.IntegrityError:
            # Track already exists
            return self.get_track_by_path(filepath)["id"]

    def get_all_tracks(self):
        return self.conn.execute(
            "SELECT id, filepath, title, artist, album, genre, duration_ms, date_added "
            "FROM tracks ORDER BY artist, album, title"
        ).fetchall()

    def get_track(self, track_id):
        return self.conn.execute(
            "SELECT * FROM tracks WHERE id = ?", (track_id,)
        ).fetchone()

    def get_track_by_path(self, filepath):
        return self.conn.execute(
            "SELECT * FROM tracks WHERE filepath = ?", (filepath,)
        ).fetchone()

    def get_track_cover(self, track_id):
        row = self.conn.execute(
            "SELECT cover_art FROM tracks WHERE id = ?", (track_id,)
        ).fetchone()
        return row["cover_art"] if row else None

    def remove_track(self, track_id):
        self.conn.execute("DELETE FROM tracks WHERE id = ?", (track_id,))
        self.conn.commit()

    def search_tracks(self, query):
        like = f"%{query}%"
        return self.conn.execute(
            "SELECT id, filepath, title, artist, album, genre, duration_ms, date_added "
            "FROM tracks WHERE title LIKE ? OR artist LIKE ? OR album LIKE ? "
            "ORDER BY artist, album, title",
            (like, like, like)
        ).fetchall()

    def get_tracks_by_album(self):
        return self.conn.execute(
            "SELECT DISTINCT album, artist FROM tracks WHERE album IS NOT NULL AND album != '' "
            "ORDER BY album"
        ).fetchall()

    def get_tracks_for_album(self, album):
        return self.conn.execute(
            "SELECT id, filepath, title, artist, album, genre, duration_ms, date_added "
            "FROM tracks WHERE album = ? ORDER BY title",
            (album,)
        ).fetchall()

    def get_tracks_by_artist(self):
        return self.conn.execute(
            "SELECT DISTINCT artist FROM tracks WHERE artist IS NOT NULL AND artist != '' "
            "ORDER BY artist"
        ).fetchall()

    def get_tracks_for_artist(self, artist):
        return self.conn.execute(
            "SELECT id, filepath, title, artist, album, genre, duration_ms, date_added "
            "FROM tracks WHERE artist = ? ORDER BY album, title",
            (artist,)
        ).fetchall()

    # --- Playlists ---

    def create_playlist(self, name):
        now = datetime.now().isoformat()
        cur = self.conn.execute(
            "INSERT INTO playlists (name, created_at) VALUES (?, ?)", (name, now)
        )
        self.conn.commit()
        return cur.lastrowid

    def get_all_playlists(self):
        return self.conn.execute(
            "SELECT * FROM playlists ORDER BY name"
        ).fetchall()

    def rename_playlist(self, playlist_id, new_name):
        self.conn.execute(
            "UPDATE playlists SET name = ? WHERE id = ?", (new_name, playlist_id)
        )
        self.conn.commit()

    def delete_playlist(self, playlist_id):
        self.conn.execute("DELETE FROM playlists WHERE id = ?", (playlist_id,))
        self.conn.commit()

    def add_track_to_playlist(self, playlist_id, track_id):
        pos = self.conn.execute(
            "SELECT COALESCE(MAX(position), 0) + 1 FROM playlist_tracks WHERE playlist_id = ?",
            (playlist_id,)
        ).fetchone()[0]
        try:
            self.conn.execute(
                "INSERT INTO playlist_tracks (playlist_id, track_id, position) VALUES (?, ?, ?)",
                (playlist_id, track_id, pos)
            )
            self.conn.commit()
        except sqlite3.IntegrityError:
            pass  # Already in playlist

    def remove_track_from_playlist(self, playlist_id, track_id):
        self.conn.execute(
            "DELETE FROM playlist_tracks WHERE playlist_id = ? AND track_id = ?",
            (playlist_id, track_id)
        )
        self.conn.commit()

    def get_playlist_tracks(self, playlist_id):
        return self.conn.execute(
            "SELECT t.id, t.filepath, t.title, t.artist, t.album, t.genre, t.duration_ms, t.date_added "
            "FROM tracks t "
            "JOIN playlist_tracks pt ON t.id = pt.track_id "
            "WHERE pt.playlist_id = ? "
            "ORDER BY pt.position",
            (playlist_id,)
        ).fetchall()

    def close(self):
        self.conn.close()
