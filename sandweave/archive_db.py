import sqlite3
from contextlib import contextmanager
from pathlib import Path


class Database:
    def __init__(self, location):
        self.path = Path(location)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.session() as db:
            db.execute('PRAGMA journal_mode=WAL')
            db.executescript('''
                CREATE TABLE IF NOT EXISTS impression(
                    digest TEXT PRIMARY KEY, panel TEXT NOT NULL, revision INTEGER NOT NULL,
                    x INTEGER NOT NULL, y INTEGER NOT NULL, w INTEGER NOT NULL, h INTEGER NOT NULL,
                    wire BLOB NOT NULL, UNIQUE(panel, revision));
                CREATE TABLE IF NOT EXISTS handover(
                    panel TEXT PRIMARY KEY, digest TEXT NOT NULL REFERENCES impression(digest));
            ''')

    @contextmanager
    def session(self, write=False):
        connection = sqlite3.connect(self.path, timeout=3)
        connection.row_factory = sqlite3.Row
        connection.execute('PRAGMA foreign_keys=ON')
        try:
            if write:
                connection.execute('BEGIN IMMEDIATE')
            yield connection
            connection.commit()
        except BaseException:
            connection.rollback()
            raise
        finally:
            connection.close()
