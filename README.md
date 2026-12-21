# mini-vector-db

By William Lovequist

A small vector database built on SQLite. Python 3.8+, no dependencies.

```bash
python3 example.py
python3 -m unittest
```

```python
from vectordb import VectorDB
db = VectorDB("data.db")
db.add("doc1", [0.1, 0.9], {"lang": "en"})
db.search([0.2, 0.8], k=3, where={"lang": "en"})
```

Vectors are normalised on insert, so search is a dot product. Search is exact and scans every row:
fine for thousands of items, not millions. You supply the embeddings.
