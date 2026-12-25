# Signal Relics

[Explore the collection](https://coolcode.ca/signalrelics/): historical modems, computers, terminals, telephones, exchanges, telegraphs, radio equipment and storage hardware from Science Museum Group.

<!-- coolcode:guide -->
Guess which museum record comes first, Canada’s Dynalogic Hyperion or the Apple Macintosh. Reveal the two-year gap and open both records. Try a pair from the catalogue, compare objects across searches or follow the Hyperion prototype to Ingenium.
<!-- /coolcode:guide -->

## Which came first?

[Play the opening pair](https://coolcode.ca/signalrelics/#first=co8098279&second=co459306&view=play) · [Check the answer](https://coolcode.ca/signalrelics/#first=co8098279&second=co459306&view=answer)

The Science Museum Group dates the [Canadian Dynalogic Hyperion](https://collection.sciencemuseumgroup.org.uk/objects/co8098279) to 1982 and the [Apple Macintosh](https://collection.sciencemuseumgroup.org.uk/objects/co459306) to 1984. The two-year gap compares museum records. Product introductions and invention dates can differ. Ingenium’s [1982 Hyperion prototype](https://coolcode.ca/signalrelics/canadian-makers/objects/2001.0013.001/) is a related catalogue object with its own source.

The 2025-04-09 edition provides 706 records with the same numeric start and end year, excluding conflicting source dates. The remaining records stay in the full catalogue. Titles are shortened and years hidden in the question. Category illustrations are original symbols. Inspect both records shows the full titles, date fields, individual credits and available museum previews. A broken preview leaves the data and source links intact.

Next pair steps through the featured questions and then draws from the complete single-year selection. Shuffle skips straight to a random pair. Pick two searches within that selection by title, maker or museum ID. The first guess on each unordered pair in the current tab counts. Revealing the dates without a guess leaves the score unchanged. Reload to reset it. Shared fragments contain just the two public IDs and the view state.

## Live Ingenium catalogue

[Search the Ingenium collection](https://coolcode.ca/signalrelics/ingenium/). Ingenium confirmed that Signal Relics may retrieve and display basic object metadata with proper credit and original record links. The live search passes explicit terms through the shared CoolCode Worker; it retrieves 20 object records at a time (maximum ten pages per search). There is no automatic crawling, API-response persistence, image retrieval, or bulk redistribution. The Worker requires the encrypted `INGENIUM_API_TOKEN` secret; without it the page provides a direct catalogue link and the reviewed selection instead. The key must never be placed in the public site or repository. Use the full API `id` (including the part number) for museum record links, not the object-level `objCatalogueNumber`. To check a paced sample of real record pages after deployment, run `python scripts/check_ingenium_links.py`. The check verifies the HTML title and detects Ingenium’s HTTP-200 “Item not Found” pages.

## Canadian makers

[Browse Ingenium catalogue objects by maker and city](https://coolcode.ca/signalrelics/canadian-makers/). The Ontario computing and Canadian radio selections have permanent pages with results visible before JavaScript loads. The place belongs to the museum’s manufacturer field and may differ from the factory or the object’s later home. Each factual entry credits Ingenium – Canada’s Museums of Science and Innovation and links to its accession. Ingenium permits a limited local cache of basic metadata for these searchable pages. This selection is independent of the Science Museum Group bulk refresh.

Try the [Hyperion prototype](https://coolcode.ca/signalrelics/canadian-makers/objects/2001.0013.001/) and the [Hyperion keyboard](https://coolcode.ca/signalrelics/canadian-makers/objects/2001.0014.002/). The reviewed pages show up to three related objects based on shared catalogue fields. Matching a maker, city, date or object type does not establish a physical connection between objects. The Canadian makers filter runs locally. Entering an exact reviewed record ID in the live search also opens a local page without contacting Ingenium. Other live results link to reviewed pages only when the full ID matches, including its final part.

## Use it

Search any words within the captured collection, choose a category or maker, and refine years. The gallery loads 48 objects at a time; Show more expands it. Inspect shows the original catalogue description, makers, dates and source. Compare keeps two objects side by side. Saved object IDs remain in this browser; CSV exports contain the current filtered selection, including source URLs.

Try the rotary telephone on the cover to find records mentioning both “rotary” and “dial”. Search also accepts a museum ID such as `co8054968`. Inspect opens the selected record. Next and Previous or the left and right arrow keys move through all matching records in order, even beyond the objects loaded into the gallery. Clear an invalid year range before exporting.

Select Compare on a record, change the search and select another. Review comparison opens their museum details and individual image credits. Remove either object to keep the other for the next search. Selecting a third replaces the first. Back to gallery returns to the last choice if it still appears in the results.

No key or install is required. The shared CoolCode visit counter records visits; search terms, saved IDs and comparison choices are not sent to it. Previews load directly from the museum image host. Clearing browser storage clears saved IDs.

## Sources and coverage

The collector reads the museum's [official bulk exports](https://coimages.sciencemuseumgroup.org.uk/datasets/index.html), avoiding repeated API queries and all IIIF/zoom harvesting. The first source edition is **2025-04-09**. `checkedAt` records our successful retrieval/check, not an updated museum edition. Category membership is a documented title/object-type match, not a claim to be every historical example. Date labels are preserved; absent dates and makers stay unknown. Dated ranges use overlap when filtering.

For a date with reversed numeric bounds, Inspect and Compare explain how the filters handle it. The original label stays visible and the supplied years remain in `sourceYears`. A label in the form YYYY or YYYY-MM that agrees with the source start year supplies a single filter year. Otherwise year filtering skips the object while text searches still find it. For example, the [BBC Bijou receiver](https://collection.sciencemuseumgroup.org.uk/objects/co8094399) has the label `1923-07` and structured years 1923 and 1907 in the April 2025 archive. The filter uses 1923. The importer and offline build both reject inconsistent corrections, duplicate object IDs and count mismatches.

Title, maker and date metadata are CC0. Descriptions and other text are CC BY 4.0, attributed to **© The Board of Trustees of the Science Museum**, with original-record links. Media rights are evaluated independently for each image. Only recognized CC BY-NC-SA 4.0, CC BY-NC-ND 4.0 or Open Government Licence v3.0 media are displayed. The noncommercial image licences must be respected; do not add commercial reuse without reviewing/removing those images. A thumbnail is not a full-resolution download or permission for other images on the record. Unknown/mixed rights are excluded from previews.

## Expand or customize

Edit the `timelinePairs` list of ID pairs in [config.json](web/config.json) to change the opening rounds. Add optional short clues in `timelineNames`. Missing, repeated or ineligible IDs cannot form a featured game. New single-year records from a validated collection refresh automatically join the picker. Check featured object dates after any update. Preview and test both play and answer links before publishing.

**Ingenium selection.** Open a public object page at `https://collections.ingenium.ca/en/id/<full-record-id>/` and check its title, date, manufacturer, model, city and province against the record. Add those facts to `web/canadian-makers/records.json`, preserve date qualifiers, leave unknown models blank, and update the review date after checking the full selection. Run the checks below and `python3 scripts/build.py`. The build validates full record IDs and creates the profiles, links and sitemap offline. Inspect the new page under `dist/canadian-makers/objects/<full-record-id>/` and publish the reviewed source change through the normal main branch workflow. No image, catalogue description, API key or downloaded museum archive is needed for this selection.

**Science Museum Group.** Edit `web/config.json`: add any collection ID/label and case-insensitive regular-expression patterns to match object titles and catalogue terms. Update `sourceUrl` and `sourceEdition` together when the museum publishes a newer bulk edition; `minimumSourceRecords` is a safety threshold, not an expected exact count. Filter counts derive from the actual records and accept added groups. The source catalogue is deliberately not queried live by visitors.

Run **Actions → Signal Relics · Check and publish → Run workflow** with **Refresh museum collection** enabled. The workflow downloads one bulk archive, streams it with bounded buffering, validates structure and row coverage, tests/builds, then commits and deploys the small normalized collection. Existing snapshots are retained in Git history. If any validation fails, the previous publication remains available. The first push collects if no saved data exists; later normal pushes build offline. A monthly scheduled refresh checks the configured edition; changing the source edition is explicit so an unexpected upstream file cannot silently change coverage.

Local equivalent: `python3 scripts/collect.py` (or `--input /path/to/official.zip`), review `web/data/objects.json`, then run the checks below and commit the capture. The full museum archive is temporary and never published. The configured archive is about 145 MB; the normalized selection is much smaller.

## Checks and integration

```sh
node --test tests/*.test.mjs
python3 -m unittest discover -s tests -v
python3 scripts/build.py
```

CI also checks the built project subpath in Chromium. Source files live in `web/`; `dist/` is generated. The monthly collector is `.github/workflows/pages.yml` (`11 9 8 * *`, UTC), with `workflow_dispatch` available and a separate allowlisted schedule guard. The hub registers its catalogue entry, visit ID, repository audit, schedule and freshness probe `data/objects.json` → `checkedAt`; the pinned museum edition is not used as a freshness clock. No Worker API handler or secret is required.

The Smithsonian selection is editorial. For each linked NMAH bulk shard, match content.descriptiveNonRepeating.record_ID, check metadata_usage and media separately, then verify the Canadian connection in the notes. Keep approximate dates. No API key or image mirroring.
