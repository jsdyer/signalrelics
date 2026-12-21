"""Exercise the built starter at a project subpath in Chromium."""
from functools import partial
import os
import json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import shutil
import tempfile
import threading
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    screenshots = ROOT / "browser-checks"
    screenshots.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as temporary:
        shutil.copytree(ROOT / "dist", Path(temporary) / "example-tool")
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=temporary))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
                page = browser.new_page(viewport={"width": 1280, "height": 1000})
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.goto(f"http://127.0.0.1:{server.server_port}/example-tool/")
                page.locator(".card").first.wait_for()
                records = json.loads((ROOT / "dist/data/objects.json").read_bytes())["records"]
                # Navigation stays in the same sorted result set, including beyond the first page.
                cards = page.locator(".card")
                initial = cards.first.locator(".comparison-trigger").get_attribute("data-id")
                first_title = cards.first.locator("h3").inner_text()
                second_title = cards.nth(1).locator("h3").inner_text()
                cards.first.get_by_role("button", name="Inspect", exact=True).click()
                assert page.locator("#previous").is_disabled()
                page.locator("#next").click()
                assert page.locator("#object-title").inner_text() == second_title
                page.keyboard.press("ArrowLeft")
                assert page.locator("#object-title").inner_text() == first_title
                page.keyboard.press("Escape")
                cards.nth(1).locator(".comparison-trigger").click()
                page.locator("#query").fill(initial)
                cards.first.locator(".comparison-trigger").click()
                page.locator("#review").click()
                assert page.locator("#comparison article").count() == 2
                assert first_title in page.locator("#comparison").inner_text()
                assert second_title in page.locator("#comparison").inner_text()
                page.locator("#comparison button").first.click()
                assert page.locator("#comparison article").count() == 1
                page.locator("#clear-compare").click()
                assert page.locator("#selection").is_hidden()
                page.locator("#from").fill("1998")
                page.locator("#to").fill("1968")
                assert page.locator("#export").is_disabled()
                assert cards.count() == 0
                page.locator("#reset").click()
                if len(records) > 48:
                    cards.nth(47).get_by_role("button",name="Inspect",exact=True).click()
                    page.locator("#next").click()
                    assert page.locator("#position").inner_text().startswith("49 of")
                    page.locator("#close").click()
                    page.locator("#more").click()
                    assert page.locator("#object-title").inner_text() == cards.nth(48).locator("h3").inner_text()
                if page.locator("#rotary").is_visible():
                    page.locator("#rotary").click()
                    assert page.locator("#query").input_value() == "rotary dial"
                    assert cards.count()
                page.locator("#reset").click()
                # Remain compatible with future editions that omit or repair this object.
                if any(r["id"] == "co8094399" and r.get("sourceYears") == {"from": 1923, "to": 1907}
                       and r["date"] == "1923-07" for r in records):
                    page.locator("#query").fill("Bijou")
                    page.locator("#from").fill("1923")
                    page.locator("#to").fill("1923")
                    card = page.locator(".card").filter(has_text="1923-07").first
                    card.get_by_role("button", name="Inspect", exact=True).click()
                    assert "Year filters use 1923" in page.locator("#detail").inner_text()
                    page.locator("#close").click()
                    page.locator("#from").fill("1907")
                    page.locator("#to").fill("1907")
                    assert card.count() == 0
                    page.locator("#reset").click()
                page.locator("#query").fill("modem")
                assert page.locator(".card").count() > 0
                page.locator(".card").first.get_by_role("button",name="Inspect",exact=True).click()
                assert page.locator("#detail").is_visible()
                page.locator("#close").click()
                page.locator(".card").first.locator('button[aria-label^="Save "]').click()
                page.reload()
                assert page.locator("#saved-count").inner_text() == "1"
                page.locator("#saved-toggle").click()
                assert page.locator(".card").count() == 1
                page.locator("#query").fill('<img src=x onerror="alert(1)">')
                assert page.locator(".card").count() == 0
                page.locator("#reset").click()
                page.screenshot(path=str(screenshots / "desktop.png"), full_page=True)
                page.set_viewport_size({"width": 390, "height": 844})
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                page.screenshot(path=str(screenshots / "mobile.png"), full_page=True)
                page.get_by_role("link", name="Search Canadian makers and objects").click()
                page.locator("#maker-search").fill("montreal 265")
                assert page.locator(".maker-object:visible").count() == 1
                assert "Marconi" in page.locator(".maker-object:visible").inner_text()
                page.get_by_role("link", name="Ontario computers from Dynalogic and Research in Motion").click()
                assert "HYPERION PROTOTYPE" in page.locator(".gallery").inner_text()
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                assert not errors, errors
                browser.close()
            print("Browser checks passed: project subpath, filters, details, saved persistence, safe text and mobile layout")
        finally:
            server.shutdown()


if __name__ == "__main__":
    main()
