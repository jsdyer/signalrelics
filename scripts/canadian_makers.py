"""Publish a small, reviewed edition of Canadian technology catalogue records."""
import json
import re
from html import escape

SOURCE = "https://collections.ingenium.ca/en/id/"
# Each saved view has its own selection and introduction.
VIEWS = [
    ("", "Canadian radios, computers and telephones by maker",
     "Follow Canadian communications hardware from Winnipeg radio sets to Waterloo handhelds. Search the museum records by maker, model or city.", ()),
    ("ontario-computers", "Ontario computers from Dynalogic and Research in Motion",
     "Compare Ottawa’s 1977 Dynalogic computer and 1982 Hyperion prototype with Waterloo’s 1999 pager and 2011 tablet. Open each record for its catalogue description.", ("Ottawa", "Waterloo")),
    ("radio-receivers", "Canadian radio receivers in museum collections",
     "Trace radio receivers from makers in Kitchener, Montréal, Toronto and Winnipeg. Dates, models and accessions identify the individual sets in Ingenium’s catalogue.", ("Receiver, radio",)),
]


def object_card(record):
    url = SOURCE + record["id"] + "/"
    title = escape(record["title"])
    model = escape(record["model"])
    if model:
        title += " · " + model
    return f"""<article class="maker-object"><p class="date">{escape(record["date"])}</p>
<h3><a href="{url}">{title}</a></h3><p>{escape(record["maker"])}</p>
<p>{escape(record["city"])} · {escape(record["province"])}</p>
<p class="credit">Ingenium · {record["id"]}</p></article>"""


def render_makers(stage):
    base = stage / "canadian-makers"
    data = json.loads((base / "records.json").read_text(encoding="utf-8"))
    catalog = data["objects"]
    ids = [row["id"] for row in catalog]
    if len(set(ids)) != len(ids) or not all(re.fullmatch(r"\d{4}\.\d{4}\.\d{3}", item) for item in ids):
        raise ValueError("Each Ingenium object needs a distinct catalogue accession")
    for slug, title, intro, criteria in VIEWS:
        rows = sorted((row for row in catalog if not criteria or
                       row["city"] in criteria or row["title"] in criteria),
                      key=lambda row: (row["date"], row["id"]))
        if not rows:
            raise ValueError(f"No Ingenium objects match {title}")
        level = "../" if slug else ""
        root = level + "../"
        nav = "".join(f'<a href="{level or "./"}{other + "/" if other else ""}">{label}</a>'
                      for other, label, _, _ in VIEWS if other != slug)
        page = f"""<!doctype html><html lang="en-CA"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} · Signal Relics</title>
<meta name="description" content="{escape(intro)}"><link rel="canonical" href="https://coolcode.ca/signalrelics/canadian-makers/{slug + '/' if slug else ''}">
<link rel="stylesheet" href="{root}style.css"><link rel="stylesheet" href="{level}makers.css"><script defer src="{level}filter.js"></script></head><body>
<a class="skip" href="#objects">Skip to objects</a><header><a class="brand" href="{root}">Signal Relics</a><a href="https://coolcode.ca/">CoolCode.ca</a></header>
<main><section class="hero"><div><p class="eyebrow">SIGNAL RELICS / INGENIUM</p><h1>{title}</h1><p>{intro}</p></div>
<aside><strong>{len(rows)}</strong><p>catalogue objects in this selection</p><p>Records reviewed <time>{escape(data['reviewed'])}</time></p></aside></section>
<section id="objects"><h2>Explore the objects</h2><nav aria-label="Other selections">{nav}<a href="{root}ingenium/">Live Ingenium search</a></nav>
<div class="maker-tools" hidden><label>Search this selection<input id="maker-search" type="search" placeholder="Try a model, date or city" autocomplete="off"></label></div>
<p id="maker-count" role="status">{len(rows)} objects shown.</p><div class="gallery">{''.join(object_card(row) for row in rows)}</div></section>
<section class="method"><h2>About the records</h2><div><p>Source: Ingenium – Canada’s Museums of Science and Innovation. Each link opens the original catalogue entry. The city identifies the location Ingenium lists for the manufacturer. Final assembly or later use may have taken place elsewhere.</p>
<p>Dates and ranges follow the catalogue. The selection covers objects with a named maker and Canadian city. Collection photographs, historical specifications and rights information are available at the museum.</p>
<p><a href="https://collections.ingenium.ca/en/">Search the full Ingenium catalogue</a> · <a href="{root}">Browse the Science Museum Group collection</a> · <a href="https://coolcode.ca/freenet-echo/">Canadian community networks</a></p></div></section></main></body></html>"""
        folder = base / slug
        folder.mkdir(exist_ok=True)
        (folder / "index.html").write_text(page, encoding="utf-8")
