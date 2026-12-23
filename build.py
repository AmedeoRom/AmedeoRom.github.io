"""Turn the files in content/, data/ and updates/ into the website in dist/."""
import datetime as dt
import difflib
import html
import json
import re
import shutil
from pathlib import Path
from urllib.parse import quote, unquote

import markdown
import yaml
from jinja2 import Environment, FileSystemLoader, ChainableUndefined
from markupsafe import Markup, escape

ROOT = Path(__file__).parent
PAGES = [("index.html", "Home"), ("research.html", "Research"), ("tools.html", "Computational laboratory"), ("publications.html", "Publications"), ("talks.html", "Talks & posters"),
         ("teaching.html", "Teaching & students"), ("outreach.html", "Outreach"), ("experience.html", "CV")]
# Pages reached from another page instead of the menu: file -> menu entry to highlight
SUBPAGES = {"updates.html": "index.html"}
JOURNALS = {"Astronomy and Astrophysics": "A&A", "Astronomy & Astrophysics": "A&A",
            "Monthly Notices of the Royal Astronomical Society": "MNRAS", "The Astrophysical Journal": "ApJ",
            "The Astrophysical Journal Letters": "ApJL", "The Open Journal of Astrophysics": "OJAp",
            "The Astrophysical Journal Supplement Series": "ApJS"}


def load(path):
    return yaml.safe_load((ROOT / path).read_text(encoding="utf-8"))


def norm(title):
    return re.sub(r"[^a-z0-9]", "", re.sub(r"<[^>]+>", "", html.unescape(title)).lower())


def keys(*texts):
    """Identifiers (arXiv number, DOI, ADS bibcode) found in links or ADS fields."""
    found = set()
    for text in map(unquote, filter(None, texts)):
        for a, b in re.findall(r"(?:arxiv\.org/(?:abs|pdf)/|arXiv:|10\.48550/arXiv\.)(\d{4})\.(\d{4,5})", text, re.I):
            found.add(f"arxiv:{a}.{b}")
        for a, b in re.findall(r"\d{4}arXiv(\d{4})(\d{5})", text):
            found.add(f"arxiv:{a}.{b}")
        found.update("doi:" + d.lower() for d in re.findall(r"10\.\d{4,9}/[^\s?#]+", text))
        found.update("bib:" + b for b in re.findall(r"/abs/(\d{4}[^/\s]{15})", text))
    return found


def short_authors(names):
    def short(name):
        last, _, first = name.partition(", ")
        initials = " ".join(part[0] + "." for part in first.split() if part)
        return f"{last}, {initials}" if initials else last
    shown = [short(n) for n in names[:3]]
    if len(names) > 3:
        shown[-1] += " et al."
    return "; ".join(shown)


def is_abstract(bibcode):
    """Conference abstracts (EAS, AAS, EGU, APS, AGU ...) and telescope proposals are not papers."""
    return bool(re.search(r"\.(conf|meet|prop)\.|^\d{4}(AAS|EGUGA|AGUFM|APS|DPS|AAS\.)", bibcode))


def is_public(entry, ids, title):
    """True when an ADS record is the "Coming soon" paper: same link or identifier, same or very similar
    title, or one of the phrases listed under "match"."""
    mine = norm(entry["title"])
    theirs = norm(title)
    return bool(keys(entry.get("url", "")) & ids
                or difflib.SequenceMatcher(None, mine, theirs, autojunk=False).ratio() > 0.85
                or any(norm(m) in theirs for m in entry.get("match", [])))


def publications(manual, fetched, excluded, announce_since, soon=()):
    """Merge the curated list with the ADS records. Returns (groups, announcements)."""
    papers = [dict(p, _keys=keys(p["url"]), _title=norm(p["title"]), _order=i) for i, p in enumerate(manual)]
    news = []
    soon = list(soon)
    for i, rec in enumerate(fetched):
        if rec["bibcode"] in excluded or is_abstract(rec["bibcode"]):
            continue
        ids = keys("/abs/" + rec["bibcode"], *rec.get("identifier", []),
                   *["https://doi.org/" + d for d in rec.get("doi", [])])
        title = re.sub(r"<[^>]+>", "", html.unescape(rec["title"]))
        # A paper that is now public leaves "Coming soon" and appears in its normal section.
        soon = [s for s in soon if not is_public(s, ids, title)]
        match = next((p for p in papers if p["_keys"] & ids), None) or next(
            (p for p in papers if difflib.SequenceMatcher(None, p["_title"], norm(title), autojunk=False).ratio() > 0.93
             and (re.findall(r"\d+|\b[IVX]+\b", p["title"]) == re.findall(r"\d+|\b[IVX]+\b", title))), None)
        journal = rec.get("pub", "")
        journal = "" if journal.lower().startswith("arxiv") else JOURNALS.get(journal, journal)
        if match:
            if journal and not match["venue"]:
                match["venue"] = journal
            continue
        authors = rec.get("author", [])
        position = next((n for n, a in enumerate(authors) if a.lower().startswith("romagnolo, a")), None)
        paper = {"group": {0: "first", 1: "second"}.get(position, "other"), "authors": short_authors(authors),
                 "title": title, "venue": journal or "arXiv preprint", "year": int(rec["year"]),
                 "url": f"https://ui.adsabs.harvard.edu/abs/{quote(rec['bibcode'], safe='.')}/abstract",
                 "_keys": ids, "_title": norm(title), "_order": i - len(fetched)}
        papers.append(paper)
        added = rec.get("entdate", "")[:10]
        if added >= announce_since:
            news.append({"date": added, "title": "New paper: " + title, "link": paper["url"], "html": ""})
    groups = {g: [] for g in ("first", "second", "other", "misc")}
    for p in sorted(papers, key=lambda p: (-p["year"], p["_order"])):
        groups[p["group"]].append(p)
    groups["soon"] = soon  # not counted with the others; kept in the order of the file
    return groups, news


def timeline(items):
    """Place each entry on a grid: newest at the top, simultaneous entries in separate columns."""
    def months(text):
        month, year = text.split("/")
        return int(year) * 12 + int(month) - 1

    def label(text):
        month, year = text.split("/")
        return f"{dt.date(int(year), int(month), 1):%b %Y}"

    nodes = [dict(i, a=months(i["start"]), b=months(i["end"]), from_=label(i["start"]), to=label(i["end"])) for i in items]
    for n in nodes:
        if n["b"] <= n["a"]:
            raise SystemExit(f"timeline.yml: {n['title']} must end after it starts")
    lanes = []
    for n in sorted(nodes, key=lambda n: n["a"] - n["b"]):  # longest first: they form the main line
        first = 1 if n.get("kind") == "event" and lanes else 0  # events are always drawn on the right
        free = next((i for i, lane in enumerate(lanes) if i >= first and all(n["b"] <= o["a"] or n["a"] >= o["b"] for o in lane)), None)
        if free is None:
            free = len(lanes)
            lanes.append([])
        lanes[free].append(n)
        n["lane"] = free
    marks = sorted({m for n in nodes for m in (n["a"], n["b"])}, reverse=True)
    for n in nodes:
        n["top"], n["bottom"] = marks.index(n["b"]) + 1, marks.index(n["a"]) + 1
        n["column"] = 1 if n["lane"] == 0 else n["lane"] + 2  # column 2 is the spine
    return {"nodes": sorted(nodes, key=lambda n: (-n["a"], n["lane"])), "rows": len(marks) - 1,
            "side": max(len(lanes) - 1, 1)}


def written_updates():
    out = []
    for path in sorted((ROOT / "updates").glob("*.md")):
        if path.name.startswith("_") or path.name == "README.md":
            continue
        match = re.match(r"\A---\s*\n(.*?)\n---\s*\n?(.*)\Z", path.read_text(encoding="utf-8"), re.S)
        if not match:
            raise SystemExit(f"{path.name}: needs a block between two --- lines with title and date")
        head = yaml.safe_load(match[1])
        if head.get("draft"):
            continue
        out.append({"date": str(head["date"]), "title": head["title"], "link": head.get("link", ""),
                    "html": markdown.markdown(match[2].strip())})
    return out


def build(out=ROOT / "dist"):
    site, research = load("content/site.yml"), load("content/research.yml")
    groups, news = publications(load("data/publications_manual.yml") or [],
                                json.loads((ROOT / "data/publications_ads.json").read_text(encoding="utf-8")),
                                set(load("data/publications_exclude.yml") or []), str(site["announce_papers_since"]),
                                load("data/publications_soon.yml") or [])
    updates = sorted(written_updates() + news, key=lambda u: u["date"], reverse=True)
    env = Environment(loader=FileSystemLoader(ROOT / "templates"), autoescape=True, undefined=ChainableUndefined)
    env.filters["me"] = lambda a: Markup(re.sub(r"(Romagnolo, A\.)", r"<strong>\1</strong>", str(escape(a))))
    env.filters["nice"] = lambda d: f"{dt.date.fromisoformat(d):%-d %B %Y}"
    shutil.rmtree(out, ignore_errors=True)
    shutil.copytree(ROOT / "static", out, ignore=shutil.ignore_patterns(".gitkeep"))
    portrait = next((p.name for p in sorted((ROOT / "static/images").glob("portrait.*"))), None)
    for file in [f for f, _ in PAGES] + list(SUBPAGES):
        page = env.get_template(file).render(
            site=site, research=research, talks=load("content/talks.yml"), outreach=load("content/outreach.yml"),
            groups=groups, updates=updates, pages=PAGES, current=SUBPAGES.get(file, file), subpage=file in SUBPAGES, portrait=portrait,
            teaching=load("content/teaching.yml"), line=timeline(load("content/timeline.yml")),
            cv=(ROOT / "static/cv.pdf").exists())
        (out / file).write_text(page, encoding="utf-8")
    print("Built", out, {g: len(v) for g, v in groups.items()}, "updates:", len(updates))


if __name__ == "__main__":
    build()
