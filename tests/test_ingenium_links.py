import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_ingenium_links import canonical, verify_page


class IngeniumLinkTest(unittest.TestCase):
    def test_soft_404_has_success_status_but_is_not_a_record(self):
        with self.assertRaisesRegex(ValueError, "soft 404"):
            verify_page("<title>Item not Found</title><h1>Catalogue Number not found.</h1>", "1978.0163.001")

    def test_part_matches_exact_page(self):
        record = {"number":"1978.0163.001","accession":"1978.0163",
                  "url":"https://collections.ingenium.ca/en/id/1978.0163.001/"}
        self.assertEqual(canonical(record), record["url"])
        self.assertEqual(verify_page("<title>Ingenium Collection - Objects - 1978.0163.001</title>", record["number"]),
                         "Ingenium Collection - Objects - 1978.0163.001")
        with self.assertRaises(ValueError):
            canonical({"number":"1978.0163","url":"https://collections.ingenium.ca/en/id/1978.0163/"})
        with self.assertRaises(ValueError):
            verify_page("<title>Ingenium Collection - Objects - 1978.0163.002</title>", record["number"])


if __name__ == "__main__":
    unittest.main()
