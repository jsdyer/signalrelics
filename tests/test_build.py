import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from xml.etree import ElementTree
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from build import ROOT, build, metadata


class BuildTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        shutil.copytree(ROOT / "web", self.root / "web")
        shutil.copyfile(ROOT / "tool.json", self.root / "tool.json")
        shutil.copyfile(ROOT / "README.md", self.root / "README.md")

    def test_invalid_year_pair_rejected_offline(self):
        path = self.root / "web/data/objects.json"
        edition = json.loads(path.read_bytes())
        row = edition["records"][0]
        row.update(start=1923, end=1907)
        path.write_text(json.dumps(edition))
        with self.assertRaisesRegex(ValueError, "museum year"):
            build(self.root)

    def edit(self, **changes):
        tool = json.loads((self.root / "tool.json").read_text())
        tool.update(changes)
        (self.root / "tool.json").write_text(json.dumps(tool))

    def test_build_is_scoped_to_web_and_escapes_metadata(self):
        (self.root / "private.txt").write_text("must not publish")
        self.edit(title='<img src=x onerror="bad()">')
        build(self.root)
        page = (self.root / "dist/index.html").read_text()
        self.assertIn('&lt;img', page)
        self.assertNotIn('<img', page)
        self.assertNotIn('{{', page)
        self.assertIn('href="./style.css"', page)
        self.assertFalse((self.root / "dist/private.txt").exists())
        self.assertTrue((self.root / "dist/.nojekyll").exists())

    def test_reporting_is_scoped_to_initialized_coolcode_tools(self):
        for owner, slug, enabled in [
            ("jsdyer", "coolcode-tool-template", False),
            ("another-owner", "my-tool", False),
            ("jsdyer", "my-tool", True),
        ]:
            with self.subTest(owner=owner, slug=slug):
                self.edit(id=slug, url=f"/{slug}/", source=f"https://github.com/{owner}/{slug}")
                build(self.root)
                page = (self.root / "dist/index.html").read_text()
                self.assertEqual('/assets/tool-metrics.js' in page, enabled)
                self.assertEqual(f'https://coolcode.ca/report/?tool={slug}' in page, enabled)
                self.assertNotIn("{{", page)

    def test_canadian_views_include_static_results_and_new_reviewed_objects(self):
        source = self.root / "web/canadian-makers/records.json"
        data = json.loads(source.read_text())
        data["objects"].append(dict(data["objects"][0], id="2000.9999.001", city="Ottawa", model="<test>"))
        source.write_text(json.dumps(data))
        build(self.root)
        pages = self.root / "dist/canadian-makers"
        general = (pages / "index.html").read_text()
        computers = (pages / "ontario-computers/index.html").read_text()
        self.assertIn("2000.9999.001", general)
        self.assertIn("&lt;test&gt;", computers)
        self.assertIn("HYPERION PROTOTYPE", computers)
        radios = (pages / "radio-receivers/index.html").read_text()
        self.assertIn("Radio Systems of Winnipeg", radios)
        self.assertNotIn("Blackberry Playbook", radios)

        profile = (pages / "objects/2000.9999.001/index.html").read_text()
        self.assertIn("&lt;test&gt;", profile)
        self.assertNotIn("<test>", profile)
        self.assertIn('href="../objects/2000.9999.001/"', computers)
        self.assertIn('href="../objects/2000.9999.001/"', radios)

    def test_reviewed_profiles_keep_full_ids_and_current_source_links(self):
        build(self.root)
        site = self.root / "dist"
        base = site / "canadian-makers"
        data = json.loads((base / "records.json").read_text())
        index = (base / "index.html").read_text()
        live = (site / "ingenium/index.html").read_text()
        ids = [obj["id"] for obj in data["objects"]]
        self.assertIn('data-reviewed="' + " ".join(ids) + '"', live)
        urls = [loc.text for loc in ElementTree.parse(site / "sitemap.xml").iterfind(".//{*}loc")]
        self.assertEqual(len(set(urls)), len(urls))
        for number in ids:
            path = f"objects/{number}/"
            url = "https://coolcode.ca/signalrelics/canadian-makers/" + path
            original = f'https://collections.ingenium.ca/en/id/{number}/'
            self.assertIn(url, urls)
            self.assertIn(f'href="{path}"', index)
            self.assertIn(f'href="{original}"', index)
            profile = (base / path / "index.html").read_text()
            self.assertIn(f'rel="canonical" href="{url}"', profile)
            self.assertIn(f'href="{original}"', profile)
            self.assertIn("Ingenium – Canada’s Museums of Science and Innovation", profile)
            self.assertIn(data["reviewed"], profile)
            self.assertNotIn(f'href="../../{path}"', profile)
            self.assertNotIn("<img", profile)
        hyperion = (base / "objects/2001.0013.001/index.html").read_text()
        self.assertIn('href="../../objects/2001.0014.002/"', hyperion)
        self.assertIn("Dynalogic Info-Tech Corp.", hyperion)
        self.assertIn("1937–1957", (base / "objects/1970.1527.001/index.html").read_text())

    def test_url_matches_tool_id(self):
        self.edit(url="/different/")
        with self.assertRaises(ValueError): metadata(self.root)

    def test_requires_a_source_sentence_and_a_guide_note(self):
        (self.root / "README.md").write_text("# A tool")
        with self.assertRaisesRegex(ValueError, "README note"):
            metadata(self.root)
        self.edit(data_info={"mode": "local", "detail": ""})
        with self.assertRaisesRegex(ValueError, "homepage card"):
            metadata(self.root)

    def test_browser_access_is_explicit(self):
        self.edit(access="install")
        with self.assertRaisesRegex(ValueError, "immediately usable"):
            metadata(self.root)

    def test_failed_build_keeps_existing_output(self):
        build(self.root)
        existing = (self.root / "dist/index.html").read_bytes()
        self.edit(source="javascript:bad()")
        with self.assertRaises(ValueError): build(self.root)
        self.assertEqual((self.root / "dist/index.html").read_bytes(), existing)


if __name__ == "__main__": unittest.main()
