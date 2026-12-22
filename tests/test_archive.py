import csv
from collections import Counter

from django.test import SimpleTestCase

from app.views import load
from scripts.import_results import category


class ArchiveTests(SimpleTestCase):
    def test_evidence(self):
        seasons = load("summary")["seasons"]
        self.assertEqual([s["year"] for s in seasons], list(range(1950, 2027)))
        totals = Counter()
        for s in seasons:
            records = load("details")[str(s["year"])]
            self.assertEqual(len(records), s["dnf"])
            counts = Counter()
            for rnd, race, driver, reason, group in records:
                self.assertTrue(1 <= rnd <= s["races"] and race and driver)
                self.assertEqual(group, category(reason))
                counts[group] += 1
            for key in ("crashes", "spins", "other"):
                self.assertEqual(counts[key], s[key])
            totals.update(s)
        self.assertEqual((totals["races"], totals["dnf"], totals["crashes"], totals["spins"]),
                         (1172, 8800, 1868, 663))
        fields = ("classified", "dnf", "nc", "dsq", "dns", "dnq", "dnpq", "dnp", "ex")
        self.assertEqual(sum(totals[k] for k in fields), 27797)

    def test_categories(self):
        for reason in ("Collision damage", "Fatal accident", "Accident on formation lap"):
            self.assertEqual(category(reason), "crashes")
        self.assertEqual(category("Spun Off"), "spins")
        self.assertEqual(category("Spin"), "spins")
        self.assertEqual(category("Suspension"), "other")
        self.assertEqual(category(""), "other")

    def test_explorer(self):
        page = self.client.get("/")
        self.assertContains(page, "1,868")
        self.assertContains(page, "<tr>", count=78)
        self.assertContains(page, "F1DB v2026.23.0")
        self.assertNotContains(page, "Bortoleto")
        self.assertEqual(self.client.get("/help").url, "/#methodology")
        self.assertEqual(self.client.post("/").status_code, 405)

    def test_detail(self):
        records = self.client.get("/api/seasons/2026/").json()["records"]
        self.assertEqual(len(records), 79)
        self.assertIn([23, "Abu Dhabi", "Arvid Lindblad", "Collision", "crashes"], records)
        self.assertEqual(self.client.get("/api/seasons/1949/").status_code, 404)

    def test_csv(self):
        response = self.client.get("/seasons.csv?from=1984&to=1986")
        rows = list(csv.DictReader(response.content.decode().splitlines()))
        self.assertEqual([r["dnf"] for r in rows], ["218", "199", "218"])
        self.assertIn("1984-1986.csv", response["Content-Disposition"])
        for query in ("from=2", "to=2027", "from=x", "from=1991&to=1990"):
            self.assertEqual(self.client.get(f"/seasons.csv?{query}").status_code, 400)
