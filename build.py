"""Build a public bibliography of the 2026 ISPRS Congress in Toronto."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import parse_qs, urlparse
from datetime import datetime
import argparse
import json
import re
import threading
import time
import unicodedata

import requests
from bs4 import BeautifulSoup

CONGRESS = "https://www.isprs.org/congresses/toronto2026/default.aspx"
AGENDA = "https://www.conftool.com/isprs2026/index.php?page=browseSessions&print=embed"
LOCAL = threading.local()
COMMISSIONS = (
    "I · Sensor Systems",
    "II · Photogrammetry",
    "III · Remote Sensing",
    "IV · Spatial Information Science",
    "V · Education and Outreach",
)
EXPECTED = {"Annals": (57, 107, 124, 52, 5), "Archives": (83, 183, 194, 101, 15)}


# Explicit title changes checked against the two public bylines.
PROGRAM_VARIANTS = {
    "XI-2-2026-207": "paperID1613",
    "XI-2-2026-37": "paperID605",
    "XI-3-2026-231": "paperID1888",
    "XI-3-2026-441": "paperID970",
    "XI-3-2026-515": "paperID206",
    "XI-3-2026-773": "paperID1663",
    "XI-3-2026-805": "paperID279",
    "XI-3-2026-81": "paperID995",
    "XI-3-2026-943": "paperID100",
    "XI-4-2026-21": "paperID287",
    "XI-4-2026-267": "paperID146",
    "XI-4-2026-331": "paperID502",
    "XI-4-2026-385": "paperID173",
    "XI-4-2026-427": "paperID249",
    "XI-4-2026-435": "paperID1218",
    "XI-4-2026-95": "paperID1967",
    "XLIX-B1-2026-121": "paperID339",
    "XLIX-B1-2026-353": "paperID1309",
    "XLIX-B1-2026-449": "paperID972",
    "XLIX-B1-2026-465": "paperID1093",
    "XLIX-B1-2026-615": "paperID1351",
    "XLIX-B2-2026-1005": "paperID781",
    "XLIX-B2-2026-117": "paperID645",
    "XLIX-B2-2026-1251": "paperID396",
    "XLIX-B2-2026-1319": "paperID1340",
    "XLIX-B2-2026-33": "paperID592",
    "XLIX-B2-2026-351": "paperID964",
    "XLIX-B2-2026-429": "paperID983",
    "XLIX-B2-2026-451": "paperID824",
    "XLIX-B2-2026-509": "paperID797",
    "XLIX-B2-2026-517": "paperID1406",
    "XLIX-B2-2026-651": "paperID590",
    "XLIX-B2-2026-683": "paperID1315",
    "XLIX-B2-2026-763": "paperID1258",
    "XLIX-B2-2026-825": "paperID422",
    "XLIX-B2-2026-869": "paperID1173",
    "XLIX-B3-2026-1023": "paperID1725",
    "XLIX-B3-2026-1163": "paperID1945",
    "XLIX-B3-2026-1179": "paperID1421",
    "XLIX-B3-2026-1249": "paperID933",
    "XLIX-B3-2026-1263": "paperID1430",
    "XLIX-B3-2026-1315": "paperID848",
    "XLIX-B3-2026-241": "paperID159",
    "XLIX-B3-2026-281": "paperID388",
    "XLIX-B3-2026-333": "paperID202",
    "XLIX-B3-2026-371": "paperID687",
    "XLIX-B3-2026-395": "paperID1001",
    "XLIX-B3-2026-475": "paperID1221",
    "XLIX-B3-2026-617": "paperID1551",
    "XLIX-B3-2026-633": "paperID683",
    "XLIX-B3-2026-65": "paperID1056",
    "XLIX-B3-2026-783": "paperID1924",
    "XLIX-B3-2026-853": "paperID1289",
    "XLIX-B3-2026-953": "paperID1083",
    "XLIX-B4-2026-281": "paperID845",
    "XLIX-B4-2026-377": "paperID1806",
    "XLIX-B4-2026-577": "paperID1920",
    "XLIX-B4-2026-597": "paperID521",
    "XLIX-B5-2026-57": "paperID1567",
    "XLIX-B5-2026-63": "paperID282",
    "XLIX-B5-2026-79": "paperID911",
}


def clean(text):
    return " ".join(unicodedata.normalize("NFC", text or "").split())


def key(text):
    text = unicodedata.normalize("NFKD", text).casefold()
    return "".join(c for c in text if c.isalnum())


def retrieve(url):
    if not hasattr(LOCAL, "client"):
        LOCAL.client = requests.Session()
        LOCAL.client.headers["User-Agent"] = "ISPRS2026-Explorer/1.0 (+https://github.com/gisbi-kim/isprs2026-explorer)"
    for delay in (0.45, 6, 20, 45, 90):
        time.sleep(delay)
        try:
            response = LOCAL.client.get(url, timeout=35)
            if response.status_code == 429 or response.status_code >= 500:
                retry = response.headers.get("Retry-After", "")
                if retry.isdigit():
                    time.sleep(int(retry))
                continue
            response.raise_for_status()
            return BeautifulSoup(response.content, "html.parser", from_encoding="utf-8")
        except (requests.Timeout, requests.ConnectionError):
            continue
    raise RuntimeError(f"Could not load {url}")


def citation(url, cache):
    filename = cache / ("-".join(url.rstrip("/").split("/")[-3:]) + ".json")
    if filename.exists():
        return json.loads(filename.read_text(encoding="utf-8"))
    head = retrieve(url).head

    def values(name):
        return [clean(tag.get("content", "")) for tag in head.find_all("meta", attrs={"name": "citation_" + name})]

    # Keep only the four public citation fields used by this index.
    result = {k: values(k) for k in ("doi", "author", "author_institution", "keywords")}
    if not result["doi"] or not result["author"]:
        raise ValueError(f"Missing publisher citation fields at {url}")
    filename.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
    return result


def cached(path, load):
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    value = load()
    path.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")
    return value


def extract_volume(doc, series, number):
    volume = f"XI-{number}-2026" if series == "Annals" else f"XLIX-B{number}-2026"
    base = f"https://isprs-{series.lower()}.copernicus.org/articles/{volume}/"
    entries = []
    prefaces = 0
    for node in doc.select(".paperlist-object"):
        link = node.select_one("a.article-title")
        title = clean(link.get_text())
        if title.startswith("Preface:"):
            prefaces += 1
            continue
        match = re.fullmatch(re.escape(base) + r"(\d+)/2026/", link["href"])
        if not match:
            raise ValueError(f"Unexpected article URL {link['href']}")
        page = match.group(1)
        entries.append({
            "id": f"{volume}-{page}",
            "type": series,
            "commission": COMMISSIONS[number - 1],
            "title": title,
            "url": link["href"],
            "byline": clean(node.select_one(".authors").get_text()),
        })
    assert prefaces == 1 and len(entries) == EXPECTED[series][number - 1]
    return entries


def volumes(cache):
    congress = retrieve(CONGRESS)
    links = {a["href"] for a in congress.select("a[href]")}
    papers = []
    for series in EXPECTED:
        for i in range(1, 6):
            volume = f"XI-{i}-2026" if series == "Annals" else f"XLIX-B{i}-2026"
            url = f"https://isprs-{series.lower()}.copernicus.org/articles/{volume}/"
            assert url in links
            path = cache / f"volume-{volume}.json"
            papers.extend(cached(path, lambda: extract_volume(retrieve(url), series, i)))
    return papers


def enrich(paper, cache):
    result = dict(paper)
    metadata = citation(paper["url"], cache)
    series = paper["type"].lower()
    assert metadata["doi"] == [f"10.5194/isprs-{series}-{paper['id']}-2026"]
    names = []
    for author in metadata["author"]:
        family, comma, given = author.partition(",")
        assert comma and family
        names.append(clean(given + " " + family))
    byline = result.pop("byline")
    assert key(" ".join(names)) == key(re.sub(r"\band\b", "", byline)), (paper["id"], byline, names)
    result["authors"] = names
    affs = metadata["author_institution"]
    result["affiliations"] = list(dict.fromkeys(s for s in affs if s))
    terms = [clean(t) for entry in metadata["keywords"] for t in entry.split(";")]
    result["keywords"] = list(dict.fromkeys(t for t in terms if t))
    return result


def slots(doc, date):
    sessions = {}
    for a in doc.select("a[href*=form_session]"):
        link = urlparse(a["href"])
        assert link.hostname == "www.conftool.com"
        sid = parse_qs(link.query)["form_session"][0]
        text = clean(a.get_text(" ", strip=True))
        code, sep, name = text.partition(":")
        if not sep or "cancelled" in text.lower():
            continue
        row = a.find_parent("tr")
        sessions[sid] = {
            "url": a["href"], "code": code.strip(), "session": name.strip(),
            "date": date, "room": clean(row.select_one("a[href*=form_room]").get_text()),
            "window": clean(row.th.get_text(" ", strip=True)),
        }
    return sessions


def presentations(doc):
    entries = []
    for paper in doc.select(".paper"):
        title = paper.select_one(".paper_title")
        if not title:
            continue
        byline = paper.select_one(".paper_author")
        span = paper.select_one(".paper_time_value")
        parent = paper.find_parent(id=re.compile(r"^paperID"))
        entries.append({
            "program_id": parent["id"] if parent else "",
            "title": clean(title.get_text(" ", strip=True)),
            "byline": clean(byline.get_text(" ", strip=True)) if byline else "",
            "time": clean(span.get_text(" ", strip=True)) if span else "",
        })
    return entries


def schedule(cache):
    sessions = {}
    for day in range(4, 12):
        date = f"2026-07-{day:02d}"
        url = f"{AGENDA}&form_date={date}&mode=list"
        rows = cached(cache / f"agenda-{day}.json", lambda: slots(retrieve(url), date))
        assert not set(rows).intersection(sessions)
        sessions.update(rows)

    def read_session(pair):
        sid, session = pair
        path = cache / f"session-{sid}.json"
        papers = cached(path, lambda: presentations(retrieve(session["url"])))
        return [session | {"sid": sid} | p for p in papers]

    with ThreadPoolExecutor(2) as pool:
        return [p for group in pool.map(read_session, sessions.items()) for p in group]


def hhmm(times):
    parsed = re.findall(r"\d{1,2}:\d\d[ap]m", times)
    assert len(parsed) == 2
    start, end = (datetime.strptime(t.upper(), "%I:%M%p").strftime("%H:%M") for t in parsed)
    assert start < end
    return f"{start}–{end}"


def attach_schedule(papers, events):
    titles = {key(row["title"]): row for row in events}
    by_id = {row["program_id"]: row for row in events}
    assert len(titles) == len(by_id) == len(events) == 1304
    seen = set()
    for paper in papers:
        pid = paper["id"]
        event = titles.get(key(paper["title"]))
        if pid in PROGRAM_VARIANTS:
            assert event is None
            event = by_id[PROGRAM_VARIANTS[pid]]
        if not event:
            continue
        assert event["program_id"] not in seen
        seen.add(event["program_id"])
        # Guard against change in the byline or reassignment of a calendar ID.
        names = {key(token) for author in paper["authors"] for token in author.split() if len(key(token)) > 2}
        assert names.intersection(key(token) for token in event["byline"].split())
        for field in ("session", "code", "date", "room"):
            paper[field] = event[field]
        if event["time"]:
            paper["time"] = hhmm(event["time"])
        elif re.fullmatch(r"P[1-5]", event["code"]):
            paper["time"] = hhmm(event["window"])
    assert len(seen) == 859
    assert len({p["code"] for p in papers if "code" in p}) == 130


def validate(papers):
    assert len(papers) == 921
    assert Counter(p["type"] for p in papers) == {"Annals": 345, "Archives": 576}
    for field in ("id", "title", "url"):
        assert len({key(p[field]) for p in papers}) == len(papers)
    assert all(p["authors"] and p["keywords"] and p["affiliations"] for p in papers)
    assert sum("time" in p for p in papers) == 843
    for paper in papers:
        assert re.fullmatch(r"https://isprs-(?:annals|archives)\.copernicus\.org/articles/[A-Z0-9-]+/\d+/2026/", paper["url"])
        if "date" in paper:
            assert "2026-07-04" <= paper["date"] <= "2026-07-11"
        # Sm@rts Laboratory is the publisher's spelling of a research lab.
        text = json.dumps(paper, ensure_ascii=False).replace("Sm@rts Laboratory", "")
        assert not re.search(r"@|\.pdf|<[^>]*>|[\x7f-\x9f\ufffd]", text, re.I)


def build(cache):
    cache.mkdir(parents=True, exist_ok=True)
    source = volumes(cache)
    with ThreadPoolExecutor(5) as pool:
        papers = list(pool.map(lambda p: enrich(p, cache), source))
    attach_schedule(papers, schedule(cache))
    validate(papers)
    return sorted(papers, key=lambda p: (
        p.get("date", "9999"), p.get("time", "99:99"), p.get("code", ""),
        p["title"].casefold(), p["id"],
    ))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, help="Reuse a local metadata cache outside the site")
    args = parser.parse_args()
    with TemporaryDirectory() as tmp:
        result = build(args.cache or Path(tmp))
    output = Path(__file__).with_name("data.json")
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Wrote {len(result)} records to {output}")
