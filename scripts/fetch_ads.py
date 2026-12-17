"""Ask ADS for the papers linked to the ORCID iD and save them to data/publications_ads.json."""
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
# Conference abstracts and telescope proposals are left out on purpose.
KINDS = {"article", "eprint", "inproceedings", "inbook", "book"}
FIELDS = "bibcode,title,author,pub,year,entdate,entry_date,doi,identifier,doctype"


def tidy(docs):
    return sorted(({"bibcode": d["bibcode"], "title": d["title"][0], "author": d.get("author", []),
                    "pub": d.get("pub", ""), "year": d["year"], "entdate": d.get("entdate") or d.get("entry_date", ""),
                    "doi": d.get("doi", []), "identifier": d.get("identifier", [])}
                   for d in docs if d.get("doctype") in KINDS and d.get("title")),
                  key=lambda r: r["bibcode"], reverse=True)


def main():
    orcid = (yaml.safe_load((ROOT / "content/site.yml").read_text(encoding="utf-8"))["links"].get("orcid") or "").strip()
    token = os.environ.get("ADS_TOKEN", "").strip()
    if not orcid or not token:
        print("::warning::Publications not checked: add your ORCID iD to content/site.yml "
              "and an ADS_TOKEN secret (see README).")
        return
    if not re.fullmatch(r"\d{4}-\d{4}-\d{4}-\d{3}[\dX]", orcid):
        sys.exit(f"The ORCID iD in content/site.yml does not look right: {orcid}")
    query = urllib.parse.urlencode({"q": f"orcid:{orcid}", "fl": FIELDS, "rows": 500, "sort": "date desc"})
    request = urllib.request.Request("https://api.adsabs.harvard.edu/v1/search/query?" + query,
                                     headers={"Authorization": "Bearer " + token})
    with urllib.request.urlopen(request, timeout=60) as response:
        records = tidy(json.load(response)["response"]["docs"])
    if not records:
        print("::warning::ADS returned no papers for this ORCID iD; the saved list is unchanged.")
        return
    (ROOT / "data/publications_ads.json").write_text(
        json.dumps(records, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Saved {len(records)} papers from ADS.")


if __name__ == "__main__":
    main()
