"""Manual production smoke check. Verify museum HTML, not just HTTP status.

This intentionally uses a small, paced sample of live records. It stores no
catalogue records, URLs from unknown hosts, or provider credentials.
"""
import argparse
import html
import json
import re
import time
from urllib.request import Request, urlopen

GATEWAY = "https://coolcode-visitor-api.jeffdyer.workers.dev/api/signalrelics/ingenium"
BASE = "https://collections.ingenium.ca/en/id/"
FULL_ID = re.compile(r"\d{4}\.\d{1,12}\.\d{1,12}(?:\.\d{1,12})*\Z")


def canonical(record):
    number = record.get("number", "")
    if not isinstance(number, str) or len(number) > 80 or not FULL_ID.fullmatch(number):
        raise ValueError("Missing full object-part ID")
    url = BASE + number + "/"
    if record.get("url") != url:
        raise ValueError("Record link does not match full ID")
    return url


def verify_page(content, number):
    title = re.search(r"<title[^>]*>(.*?)</title>", content, re.S | re.I)
    title = " ".join(html.unescape(title.group(1)).split()) if title else ""
    if re.search(r"item not found|catalogue number not found", content, re.I):
        raise ValueError("Museum returned a soft 404")
    if not title.endswith(" - " + number) or "Ingenium Collection" not in title:
        raise ValueError("Museum page is not the expected artifact part")
    return title


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample", type=int, default=4, choices=range(1, 21))
    parser.add_argument("--include-accession", default="1978.0163")
    args = parser.parse_args()
    checked = failures = 0
    seen = set()
    for term, page in [("telephone", 1), ("telephone", 2), ("radio receiver", 1), ("computer", 1), ("modem", 1)]:
        request = Request(GATEWAY, json.dumps({"query":term,"page":page}).encode(),
                          headers={"Origin":"https://coolcode.ca","Content-Type":"application/json","User-Agent":"Signal Relics manual link smoke check"})
        with urlopen(request, timeout=25) as response:
            result = json.load(response)["data"]
        records = result["records"]
        print(f"{term}, page {page}: {result['total']} matches, {len(records)} returned", flush=True)
        for record in records:
            canonical(record)  # all rows, not just HTML sample
        # Spread samples throughout the page, and always check the reported accession.
        picks = [records[round(i*(len(records)-1)/max(args.sample-1, 1))]
                 for i in range(min(args.sample,len(records)))] if records else []
        picks += [r for r in records if r.get("accession")==args.include_accession]
        for record in picks:
            number = record["number"]
            if number in seen:
                continue
            seen.add(number)
            time.sleep(0.55)
            try:
                with urlopen(Request(canonical(record),headers={"User-Agent":"Signal Relics manual link smoke check"}), timeout=20) as response:
                    if response.geturl()!=canonical(record):
                        raise ValueError("Unexpected record redirect")
                    verify_page(response.read(2_000_000).decode("utf-8", "replace"),number)
                print(f"  OK {number}", flush=True)
                checked += 1
            except Exception as error:
                failures += 1
                print(f"  FAILED {number}: {error}", flush=True)
        time.sleep(1.1)
    print(f"Verified {checked} distinct public record pages; {failures} failed.", flush=True)
    if failures or not checked:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
