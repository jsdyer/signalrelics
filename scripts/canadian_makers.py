"""Publish a small, reviewed edition of Canadian technology catalogue records."""
import json
import re
from html import escape

PROFILES = "https://coolcode.ca/signalrelics/canadian-makers/objects/"
SOURCE = "https://collections.ingenium.ca/en/id/"
# Each saved view has its own selection and introduction.
VIEWS = [
    ("", "Canadian radios, computers and telephones by maker",
     "Follow Canadian communications hardware from Winnipeg radio sets to Waterloo handhelds. Search by maker, model, city or record number. Open a title to see the object and discover related records.", ()),
    ("ontario-computers", "Ontario computers from Dynalogic and Research in Motion",
     "Compare Ottawa’s 1977 Dynalogic computer and 1982 Hyperion prototype with Waterloo’s 1999 pager and 2011 tablet. Open each record for its catalogue description.", ("Ottawa", "Waterloo")),
    ("radio-receivers", "Canadian radio receivers in museum collections",
     "Trace radio receivers from makers in Kitchener, Montréal, Toronto and Winnipeg. Dates, models and accessions identify the individual sets in Ingenium’s catalogue.", ("Receiver, radio",)),
]


def object_label(record):
    return " · ".join(escape(value) for value in (record["title"], record["model"]) if value)


def object_card(record, level, reason=""):
    number = record["id"]
    why = f'<p class="match">{reason}</p>' if reason else ""
    return f"""<article class="maker-object" id="record-{number}"><p class="date">{escape(record["date"])}</p>
<h3><a href="{level}objects/{number}/">{object_label(record)}</a></h3><p>{escape(record["maker"])}</p>
<p>{escape(record["city"])} · {escape(record["province"])}</p>{why}
<p class="credit"><a href="{SOURCE}{number}/">Ingenium · {number}</a></p></article>"""


def related_objects(record, catalog):
    """Rank exact catalogue matches without inferring a shared manufacturer or set."""
    matches = []
    for other in catalog:
        if other["id"] == record["id"]:
            continue
        reasons = []
        if other["maker"] == record["maker"]:
            reasons.append("maker")
        elif (other["city"], other["province"]) == (record["city"], record["province"]):
            reasons.append("city")
        if other["title"] == record["title"]:
            reasons.append("object type")
        if other["date"] == record["date"]:
            reasons.append("catalogue date")
        if reasons:
            matches.append((other, reasons))
    matches.sort(key=lambda item: ("maker" not in item[1], -len(item[1]),
                                    "catalogue date" not in item[1], item[0]["date"], item[0]["id"]))
    cards = []
    for row, reasons in matches[:3]:
        label = " · ".join("Same " + reason if reason != "city" else "Makers in " + escape(row["city"])
                          for reason in reasons)
        cards.append(object_card(row, "../../", label))
    return "".join(cards)


def render_profile(base, record, catalog, reviewed):
    number = record["id"]
    label = object_label(record)
    date, maker, city, province = (escape(record[field]) for field in ("date", "maker", "city", "province"))
    related = related_objects(record, catalog)
    if related:
        related = f'<section><h2>Related objects</h2><div class="gallery related">{related}</div></section>'
    page = f"""<!doctype html>
<html lang="en-CA"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{label} ({date}) · {number} · Signal Relics</title>
<meta name="description" content="{label} ({date}) from {maker} in {city}, {province}. Explore Ingenium record {number} and related Canadian technology.">
<link rel="canonical" href="{PROFILES}{number}/">
<link rel="stylesheet" href="../../../style.css"><link rel="stylesheet" href="../../makers.css"></head>
<body><a class="skip" href="#object">Skip to object</a>
<header><a class="brand" href="../../../">Signal Relics</a><nav><a href="../../#record-{number}">Canadian makers</a><a href="https://coolcode.ca/">CoolCode.ca</a></nav></header>
<main id="object">
<section class="hero profile"><div><p class="eyebrow">INGENIUM / {escape(record["title"].upper())}</p>
<h1>{escape(record["model"] or record["title"])}</h1>
<p class="byline">{maker}</p>
<a class="button" href="{SOURCE}{number}/">View original record at Ingenium</a></div>
<aside><h2>Object details</h2><dl>
<dt>Maker</dt><dd>{maker}</dd>
<dt>Catalogue date</dt><dd>{date}</dd>
<dt>Maker location</dt><dd>{city}, {province}</dd>
<dt>Model</dt><dd>{escape(record["model"]) or "Not listed in this selection"}</dd>
<dt>Full record ID</dt><dd>{number}</dd></dl>
<p class="muted">The location refers to the maker. Assembly or use may have taken place elsewhere.</p></aside></section>
{related}
<section class="method"><h2>Source and credit</h2><div>
<p>Ingenium – Canada’s Museums of Science and Innovation. <a href="{SOURCE}{number}/">{label}, record {number}</a>.</p>
<p>Signal Relics reviewed this selection on <time datetime="{reviewed}">{reviewed}</time>. Check Ingenium for date qualifications, corrections and citation guidance.</p>
<p><a href="../../#objects">Search Canadian makers</a> · <a href="../../../ingenium/">Live Ingenium search</a></p></div></section>
</main></body></html>"""
    folder = base / "objects" / number
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "index.html").write_text(page, encoding="utf-8")


def index_profiles(stage, ids):
    # Embed just the reviewed record numbers. Live search needs no extra request.
    search = stage / "ingenium" / "index.html"
    page = search.read_text(encoding="utf-8")
    if page.count("{{REVIEWED_IDS}}") != 1:
        raise ValueError("Missing reviewed ID list in Ingenium search")
    search.write_text(page.replace("{{REVIEWED_IDS}}", " ".join(ids)), encoding="utf-8")
    sitemap = stage / "sitemap.xml"
    contents = sitemap.read_text(encoding="utf-8")
    if contents.count("</urlset>") != 1:
        raise ValueError("Missing sitemap closing tag")
    urls = "".join(f"<url><loc>{PROFILES}{number}/</loc></url>\n" for number in ids)
    sitemap.write_text(contents.replace("</urlset>", urls + "</urlset>"), encoding="utf-8")


def render_makers(stage):
    base = stage / "canadian-makers"
    data = json.loads((base / "records.json").read_text(encoding="utf-8"))
    catalog = data["objects"]
    ids = [row["id"] for row in catalog]
    if len(set(ids)) != len(ids) or not all(re.fullmatch(r"\d{4}\.\d{4}\.\d{3}", item) for item in ids):
        raise ValueError("Each Ingenium object needs a distinct catalogue accession")
    index_profiles(stage, ids)
    for row in catalog:
        render_profile(base, row, catalog, escape(data["reviewed"]))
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
<div class="maker-tools" hidden><label>Search this selection<input id="maker-search" type="search" placeholder="Try a model, date, city or full record ID" autocomplete="off"></label></div>
<p id="maker-count" role="status">{len(rows)} objects shown.</p><div class="gallery">{''.join(object_card(row, level) for row in rows)}</div></section>
<section class="method"><h2>About the records</h2><div><p>Records from Ingenium – Canada’s Museums of Science and Innovation. Open a title for related objects or follow the Ingenium number to the original entry. The city identifies the location Ingenium lists for the manufacturer. Final assembly or later use may have taken place elsewhere.</p>
<p>Dates and ranges follow the catalogue. The selection covers objects with a named maker and Canadian city. Collection photographs, historical specifications and rights information are available at the museum.</p>
<p><a href="https://collections.ingenium.ca/en/">Search the full Ingenium catalogue</a> · <a href="{root}">Browse the Science Museum Group collection</a> · <a href="https://coolcode.ca/freenet-echo/">Canadian community networks</a></p></div></section></main></body></html>"""
        folder = base / slug
        folder.mkdir(exist_ok=True)
        (folder / "index.html").write_text(page, encoding="utf-8")
