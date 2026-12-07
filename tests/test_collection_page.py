import unittest
from pathlib import Path

class CollectionTest(unittest.TestCase):
    def test_sources_and_entry(self):
        root = Path(__file__).resolve().parents[1] / 'web'
        self.assertIn('./smithsonian/', (root/'index.html').read_text())
        self.assertIn('/smithsonian/', (root/'sitemap.xml').read_text())
        page = (root/'smithsonian/index.html').read_text()
        self.assertEqual(page.count('<article'), 10)
        self.assertEqual(page.count('CC0 metadata file'), 10)
        self.assertIn('Image rights unspecified', page)

    def test_catalogue_extract(self):
        import json
        root = Path(__file__).resolve().parents[1]/'web/smithsonian'
        records = json.loads((root/'records.json').read_text())
        self.assertEqual(len(records), 10)
        html = (root/'index.html').read_text()
        for key,row in records.items():
            self.assertEqual(row['metadata'], 'CC0')
            for value in [key,row['record'],row['museumPage'],row['shard']]:
                self.assertIn(value,html)
