"""A minimal vector database: SQLite storage with exact cosine-similarity search."""
import json
import math
import sqlite3


def _unit(vector):
    norm = math.sqrt(sum(v * v for v in vector))
    if not vector or not math.isfinite(norm) or norm == 0:
        raise ValueError("vector must be non-empty, finite and non-zero")
    return [v / norm for v in vector]


class VectorDB:
    def __init__(self, path=":memory:"):
        self.db = sqlite3.connect(path)
        self.db.execute("CREATE TABLE IF NOT EXISTS items "
                        "(id TEXT PRIMARY KEY, vector TEXT NOT NULL, meta TEXT NOT NULL)")

    def _dimension(self):
        row = self.db.execute("SELECT vector FROM items LIMIT 1").fetchone()
        return len(json.loads(row[0])) if row else None

    def _check(self, vector):
        unit, dim = _unit(vector), self._dimension()
        if dim is not None and len(unit) != dim:
            raise ValueError(f"expected {dim} dimensions, got {len(unit)}")
        return unit

    def add(self, item_id, vector, meta=None):
        """Insert an item, replacing any item with the same id."""
        unit = self._check(vector)
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO items VALUES (?, ?, ?)",
                            (item_id, json.dumps(unit), json.dumps(meta or {})))

    def delete(self, item_id):
        with self.db:
            return self.db.execute("DELETE FROM items WHERE id = ?", (item_id,)).rowcount > 0

    def search(self, vector, k=5, where=None):
        """Return up to k (id, score, meta) tuples. `where` filters on exact metadata values."""
        query, hits = self._check(vector), []
        for item_id, stored, meta in self.db.execute("SELECT * FROM items"):
            meta = json.loads(meta)
            if where and any(meta.get(key) != value for key, value in where.items()):
                continue
            score = sum(a * b for a, b in zip(query, json.loads(stored)))
            hits.append((item_id, score, meta))
        return sorted(hits, key=lambda h: (-h[1], h[0]))[:k]

    def __len__(self):
        return self.db.execute("SELECT COUNT(*) FROM items").fetchone()[0]

    def close(self):
        self.db.close()
