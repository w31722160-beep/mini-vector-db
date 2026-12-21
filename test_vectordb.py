import os
import tempfile
import unittest

from vectordb import VectorDB


class VectorDBTest(unittest.TestCase):
    def setUp(self):
        self.db = VectorDB()
        self.db.add("a", [1, 0], {"t": "x"})
        self.db.add("b", [0, 1], {"t": "y"})

    def tearDown(self):
        self.db.close()

    def test_ranking_and_limit(self):
        self.assertEqual([h[0] for h in self.db.search([0.9, 0.1], k=1)], ["a"])

    def test_filter(self):
        self.assertEqual([h[0] for h in self.db.search([1, 0], where={"t": "y"})], ["b"])

    def test_replace_and_delete(self):
        self.db.add("a", [0, 1])
        self.assertEqual(len(self.db), 2)
        self.assertTrue(self.db.delete("a"))
        self.assertFalse(self.db.delete("a"))

    def test_rejects_bad_vectors(self):
        for bad in ([], [0, 0], [1, 2, 3], [float("nan"), 1]):
            with self.assertRaises(ValueError):
                self.db.add("z", bad)

    def test_persists_to_disk(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "v.db")
            first = VectorDB(path)
            first.add("k", [3, 4])
            first.close()
            second = VectorDB(path)
            self.assertAlmostEqual(second.search([3, 4])[0][1], 1.0)
            second.close()


if __name__ == "__main__":
    unittest.main()
