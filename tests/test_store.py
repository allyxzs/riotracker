import csv
import tempfile
import unittest
from pathlib import Path

from riotracker.data import BEACHES
from riotracker.store import Store, distance_km


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.store = Store(self.temp.name)

    def tearDown(self):
        self.store.close()
        self.temp.cleanup()

    def add(self, **kwargs):
        options = dict(beach="Copacabana", category="Plástico", action="Observação",
                       quantity=2, latitude=BEACHES["Copacabana"][0],
                       longitude=BEACHES["Copacabana"][1], notes="Garrafa")
        options.update(kwargs)
        return self.store.add(**options)

    def test_roundtrip_stats_filter_delete_and_persistence(self):
        first = self.add()
        self.add(beach="Ipanema", action="Recolhimento declarado",
                 latitude=BEACHES["Ipanema"][0], longitude=BEACHES["Ipanema"][1])
        self.assertEqual(self.store.summary()[0], dict(total=2, points=12, collected=1, beaches=2))
        self.assertEqual(len(self.store.list("Ipanema")), 1)
        self.store.close()
        self.store = Store(self.temp.name)
        self.assertEqual(len(self.store.list()), 2)
        self.assertTrue(self.store.delete(first))
        self.assertFalse(self.store.delete(first))
        self.assertEqual(self.store.summary()[0]["points"], 10)

    def test_validation(self):
        for override in (dict(quantity=0), dict(quantity=1001), dict(latitude=float("nan")),
                         dict(longitude=0), dict(beach="Inexistente"),
                         dict(notes="a" * 501)):
            with self.subTest(override=override), self.assertRaises(ValueError):
                self.add(**override)
        self.assertLess(distance_km(BEACHES["Ipanema"], BEACHES["Ipanema"]), 0.001)

    def test_photo_copy_duplicate_and_delete(self):
        source = Path(self.temp.name) / "test.png"
        source.write_bytes(b"\x89PNG\r\n\x1a\n" + b"image fixture")
        record_id = self.add(photo=source)
        saved = self.store.photos / (record_id + ".png")
        self.assertTrue(saved.exists())
        with self.assertRaisesRegex(ValueError, "já foi usada"):
            self.add(photo=source)
        self.store.delete(record_id)
        self.assertFalse(saved.exists())
        self.assertTrue(source.exists())

    def test_csv(self):
        self.add(notes="Observação, com vírgula")
        target = Path(self.temp.name) / "export.csv"
        self.store.export_csv(target)
        with target.open(encoding="utf-8-sig", newline="") as stream:
            records = list(csv.DictReader(stream))
        self.assertEqual(records[0]["notes"], "Observação, com vírgula")
        self.assertNotIn("photo_sha256", records[0])


if __name__ == "__main__":
    unittest.main()
