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


def check_game(page, records):
    years = {r["id"]: r["start"] for r in records if r.get("start") == r.get("end") and not r.get("sourceYears")}
    if years.get("co8098279") != 1982 or years.get("co459306") != 1984:
        return  # Allow the collection to change in a later edition.
    page.set_viewport_size({"width": 320, "height": 740})
    left = page.locator("#relic-left")
    assert left.is_visible() and page.locator("#solution").is_hidden()
    assert "Dynalogic" in left.inner_text() and "1982" not in left.inner_text()
    page.wait_for_function("document.querySelector('#relic-left use').getBBox().width > 0")
    left.press("Enter")
    assert page.locator("#score").inner_text() == "1 / 1 correct"
    assert page.locator("#apart").inner_text() == "2 years apart"
    assert "1982" in left.inner_text()
    assert page.url.endswith("#first=co8098279&second=co459306&view=answer")
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    page.locator("#inspect-pair").click()
    assert page.locator("#museum-files article").count() == 2
    assert page.locator("#prototype").is_visible()
    assert page.locator("#citations a").first.get_attribute("href").endswith("/objects/co8098279")
    page.locator("#back-to-game").click()
    page.locator("#replay-round").click()
    page.locator("#relic-right").click()
    assert page.locator("#score").inner_text() == "1 / 1 correct"
    page.reload()
    page.locator("#solution").wait_for()
    assert "correct" not in page.locator("#score").inner_text()
    page.locator("#new-round").click()
    assert page.url.endswith("view=play")
    page.locator("#customize").click()
    page.locator("#term-a").fill("no-such-record")
    assert page.locator("#start-custom").is_disabled()
    page.locator("#term-a").fill("co459306")
    page.locator("#term-b").fill("co459306")
    assert page.locator("#start-custom").is_disabled()
    if years.get("co8210533") == 1984:
        page.locator("#term-b").fill("co8210533")
        page.locator("#start-custom").click()
        page.locator("#same").click()
        assert page.locator("#apart").inner_text() == "Same year"
        assert page.locator("#score").inner_text() == "1 / 1 correct"
    page.locator("#surprise").click()
    page.locator("#reveal-dates").click()
    assert page.locator("#solution").is_visible()
    page.set_viewport_size({"width": 1280, "height": 1000})
    page.goto(page.url.split("#")[0])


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
                check_game(page, records)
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
                page.locator("#maker-search").fill("2001.0013.001")
                page.locator(".maker-object:visible h3 a").click()
                assert page.locator("h1").inner_text() == "HYPERION PROTOTYPE"
                assert page.locator("a.button").get_attribute("href") == "https://collections.ingenium.ca/en/id/2001.0013.001/"
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                page.locator(".related h3 a").filter(has_text="Keyboard").click()
                assert "/objects/2001.0014.002/" in page.url
                assert "Dynalogic Info-Tech Corp." in page.locator(".profile").inner_text()
                # Live source is mocked: test deliberate requests, metadata and attribution,
                # paging, mobile layout, the unconfigured state, and absence of image fetching.
                fixture = [{"number": "2001.0307.002", "accession": "2001.0307",
                            "url": "https://collections.ingenium.ca/en/id/2001.0307.002/", "title": "Receiver, radio",
                            "model": "BAYVIEW 5", "maker": "Example maker", "location": "Kitchener, Canada",
                            "from": 1925, "to": 1925, "qualifier": "circa"}]
                requests = []
                def mock_ingenium(route):
                    body = route.request.post_data_json
                    requests.append(body)
                    if body["query"] == "modem":
                        route.fulfill(status=503, json={"error":{"code":"not_configured"}})
                    else:
                        route.fulfill(status=200, json={"fetched_at": "2026-12-23T00:00:00Z",
                            "data": {"total": 21, "limit":20, "offset":(body["page"]-1)*20, "records":fixture}})
                page.route("https://coolcode-visitor-api.jeffdyer.workers.dev/api/signalrelics/ingenium", mock_ingenium)
                page.get_by_role("link", name="Live Ingenium search").click()
                assert not requests
                page.get_by_role("button", name="Radio receivers").click()
                page.locator(".ingenium-card").wait_for()
                assert requests[-1] == {"query":"radio receiver","page":1}
                assert page.locator(".ingenium-card a").get_attribute("href") == "https://collections.ingenium.ca/en/id/2001.0307.002/"
                assert "circa 1925" in page.locator(".ingenium-card").inner_text()
                assert "artifact 2001.0307 · record 2001.0307.002" in page.locator(".ingenium-card").inner_text()
                # The same artifact prefix with a different part has no reviewed link.
                assert page.locator(".ingenium-card a").count() == 1
                fixture[0].update(number="2001.0307.001", url="https://collections.ingenium.ca/en/id/2001.0307.001/")
                page.locator("#next").click()
                page.wait_for_function("document.querySelector('#page-label').textContent === 'Page 2 of 2'")
                assert requests[-1]["page"] == 2
                assert page.get_by_role("link", name="Explore related objects").get_attribute("href") == "../canadian-makers/objects/2001.0307.001/"
                assert page.locator("#next").is_disabled()
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                page.screenshot(path=str(screenshots / "ingenium-mobile.png"), full_page=True)
                page.set_viewport_size({"width":1280,"height":900})
                page.screenshot(path=str(screenshots / "ingenium-desktop.png"), full_page=True)
                page.get_by_role("button", name="Modems",exact=True).click()
                page.get_by_text("Live Ingenium search is not connected yet.",exact=False).wait_for()
                assert page.locator(".ingenium-card").count() == 0
                previous_queries = len(requests)
                page.locator("#query").fill("2001.0307.002")
                page.locator("#submit").click()
                page.get_by_text("outside the reviewed selection", exact=False).wait_for()
                page.locator("#query").fill("2001.0013.001")
                page.locator("#submit").click()
                page.wait_for_url("**/objects/2001.0013.001/")
                assert len(requests) == previous_queries
                assert not errors, errors
                browser.close()
            print("Browser checks passed: project subpath, timeline game, filters, details, saved persistence, safe text and mobile layout")
        finally:
            server.shutdown()


if __name__ == "__main__":
    main()
