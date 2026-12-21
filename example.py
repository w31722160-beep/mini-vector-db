from vectordb import VectorDB

db = VectorDB()
db.add("cat", [0.9, 0.8, 0.1], {"type": "animal"})
db.add("dog", [0.8, 0.9, 0.1], {"type": "animal"})
db.add("car", [0.1, 0.2, 0.9], {"type": "vehicle"})

for item_id, score, meta in db.search([0.85, 0.85, 0.1], k=2):
    print(f"{item_id}  {score:.3f}  {meta}")
