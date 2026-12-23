"""Ask ADS for the papers in your libraries and under your ORCID iD; save them to data/publications_ads.json."""
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
# Conference abstracts and telescope proposals are left out on purpose (see is_abstract below).
KINDS = {"article", "eprint", "inproceedings", "inbook", "book"}
FIELDS = "bibcode,title,author,pub,year,entdate,entry_date,doi,identifier,doctype"


def is_abstract(bibcode):
    """Conference abstracts (EAS, AAS, EGU, APS, AGU ...) and telescope proposals are not papers.
    ADS often files them as "inproceedings", so the doctype alone is not enough (same rule as build.py)."""
    return bool(re.search(r"\.(conf|meet|prop)\.|^\d{4}(AAS|EGUGA|AGUFM|APS|DPS|AAS\.)", bibcode))


def tidy(docs):
    return sorted(({"bibcode": d["bibcode"], "title": d["title"][0], "author": d.get("author", []),
                    "pub": d.get("pub", ""), "year": d["year"], "entdate": d.get("entdate") or d.get("entry_date", ""),
                    "doi": d.get("doi", []), "identifier": d.get("identifier", [])}
                   for d in docs if d.get("doctype") in KINDS and d.get("title") and not is_abstract(d["bibcode"])),
                  key=lambda r: r["bibcode"], reverse=True)


def ask(path, token):
    request = urllib.request.Request("https://api.adsabs.harvard.edu/v1/" + path,
                                     headers={"Authorization": "Bearer " + token})
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def library_papers(links, token):
    """Bibcodes in the libraries listed in site.yml (the last part of each link is the library id)."""
    found = set()
    for key in ("ads_library", "ads_submitted"):
        link = (links.get(key) or "").strip().rstrip("/")
        if link:
            found.update(ask(f"biblib/libraries/{link.rsplit('/', 1)[1]}?rows=500", token)["documents"])
    return sorted(found)


def main():
    links = yaml.safe_load((ROOT / "content/site.yml").read_text(encoding="utf-8"))["links"]
    orcid = (links.get("orcid") or "").strip()
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not orcid or not token:
        print("::warning::Publications not checked: add your ORCID iD to content/site.yml "
              "and an ADS_TOKEN secret (see README).")
        return
    if not re.fullmatch(r"\d{4}-\d{4}-\d{4}-\d{3}[\dX]", orcid):
        sys.exit(f"The ORCID iD in content/site.yml does not look right: {orcid}")
    bibcodes = library_papers(links, token)
    search = f"orcid:{orcid}"
    if bibcodes:
        search += " OR identifier:(" + " OR ".join(f'"{b}"' for b in bibcodes) + ")"
    query = urllib.parse.urlencode({"q": search, "fl": FIELDS, "rows": 500, "sort": "date desc"})
    records = tidy(ask("search/query?" + query, token)["response"]["docs"])
    if not records:
        print("::warning::ADS returned no papers; the saved list is unchanged.")
        return
    print(f"{len(bibcodes)} papers in your libraries.")
    (ROOT / "data/publications_ads.json").write_text(
        json.dumps(records, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Saved {len(records)} papers from ADS.")


if __name__ == "__main__":
    main()
