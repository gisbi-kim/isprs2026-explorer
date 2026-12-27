# ISPRS Congress 2026 Paper Explorer

[Open the explorer](https://gisbi-kim.github.io/isprs2026-explorer/) · [Conference Explorers](https://gisbi-kim.github.io/conference-explorers/) · [ISPRS Toronto proceedings](https://www.isprs.org/congresses/toronto2026/default.aspx) · [Congress program](https://www.isprs2026toronto.com/full-program)

This index covers the XXV ISPRS Congress in Toronto, Canada, July 4–11, 2026. It includes 921 papers in the ten proceedings volumes linked by ISPRS, with one preface removed from each volume. The December 27, 2026 snapshot counts published papers. Submission totals, acceptance rates and attendance are outside its scope.

## Published papers

| Technical commission | Annals | Archives | Total |
| --- | ---: | ---: | ---: |
| I · Sensor Systems | [57](https://isprs-annals.copernicus.org/articles/XI-1-2026/) | [83](https://isprs-archives.copernicus.org/articles/XLIX-B1-2026/) | 140 |
| II · Photogrammetry | [107](https://isprs-annals.copernicus.org/articles/XI-2-2026/) | [183](https://isprs-archives.copernicus.org/articles/XLIX-B2-2026/) | 290 |
| III · Remote Sensing | [124](https://isprs-annals.copernicus.org/articles/XI-3-2026/) | [194](https://isprs-archives.copernicus.org/articles/XLIX-B3-2026/) | 318 |
| IV · Spatial Information Science | [52](https://isprs-annals.copernicus.org/articles/XI-4-2026/) | [101](https://isprs-archives.copernicus.org/articles/XLIX-B4-2026/) | 153 |
| V · Education and Outreach | [5](https://isprs-annals.copernicus.org/articles/XI-5-2026/) | [15](https://isprs-archives.copernicus.org/articles/XLIX-B5-2026/) | 20 |
| **All volumes** | **345** | **576** | **921** |

Commission follows the publication volume. The ISPRS landing page labels the Archives link for Commission V as B6, but its link and Copernicus publication identifiers both point to B5. This index uses B5.

Each entry links to the article's public landing page. The build matches the DOI and author list there to the volume entry. Affiliation and keyword fields come from the publisher's citation metadata. Affiliations are deduplicated per paper. Labels can include departments or locations, with variant spellings for the same organization. The 3,048 distinct author names, 1,727 affiliation labels and 3,499 keyword labels are exact display strings. They do not represent disambiguated people or organizations.

## Schedule matching

[ConfTool's final program](https://www.conftool.com/isprs2026/index.php?page=browseSessions&print=embed&form_date=2026-07-07&mode=list) provides presentation dates, rooms and local times in Toronto. Its scope includes presentations beyond the proceedings. The explorer displays a session for 859 published papers across 130 sessions.

- 798 papers have unique normalized title matches. The comparison ignores capitalization, punctuation, spacing and accent differences.
- 61 title variants were reviewed against names and titles. Their publication and program identifiers are paired explicitly in `PROGRAM_VARIANTS` in [build.py](build.py).
- 62 papers remain searchable without schedule fields because they could not be linked confidently.
- 493 records include an individual time slot. For the 350 posters the time shown is the shared poster session window. Another 16 matched papers have no individual time in the program.

Only public metadata is included. The dataset excludes paper text, abstracts, email addresses and direct document links.

## Rebuild and preview

Use Python 3.10 or later. Run these commands from the repository root.

```sh
python -m pip install requests beautifulsoup4
python build.py --cache ../isprs2026-cache
python -m http.server 8000
```

Open [localhost on port 8000](http://localhost:8000/). The site uses the checked-in [data.json](data.json), so it can be served without running the builder. The optional cache lets an interrupted collection resume. Supply a new directory to check updated publisher and calendar records. Each build verifies the ten volume sizes, publication identifiers, author lists, schedule links and unique titles before writing output. Review any change in the public sources before revising the checks.

## Using the explorer

[Open the explorer](https://gisbi-kim.github.io/isprs2026-explorer/) · [All conferences](https://gisbi-kim.github.io/conference-explorers/) · [Trends](https://gisbi-kim.github.io/isprs2026-explorer/#trends)

Use the search box to match every entered word across the public metadata. Choose a filter or select a name, session or chart bar to narrow the list. Copy link preserves the view and filters. Bookmarks are kept in this browser only. CSV exports all matching rows across pages.

The charts count distinct records per exact label. Names can have variants or refer to different people. Title terms are lowercased words with a common-word exclusion list. Counts reflect the indexed snapshot. They do not estimate acceptance rates.

The static frontend uses `index.html`, `style.css`, `app.js`, the APRL theme and mascot, and `data.json`. GitHub Pages serves the root of `main`. To verify a refresh, compare the total and session filters with the source, test search and bookmarks, and check that the row count of a filtered CSV matches the displayed total.
