"""Turn the "New update" form (a GitHub issue) into a file in updates/."""
import datetime as dt
import json
import os
import re
import unicodedata
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml

ROOT = Path(__file__).resolve().parent.parent


def field(body, label):
    match = re.search(rf"^### {label}\s*\n(.*?)(?=^### |\Z)", body, re.S | re.M)
    value = match[1].strip() if match else ""
    return "" if value == "_No response_" else value


def main():
    issue = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))["issue"]
    body = (issue.get("body") or "").replace("\r\n", "\n")
    title = re.sub(r"^\[Update\]\s*", "", issue["title"]).strip() or "Update"
    link = field(body, "Link")
    if link and not re.match(r"https?://", link):
        link = "https://" + link
    date = dt.datetime.now(ZoneInfo("Europe/Rome")).date().isoformat()
    ascii_title = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_title.lower()).strip("-")[:50] or "update"
    head = yaml.safe_dump({"title": title, "date": date, "link": link}, allow_unicode=True, sort_keys=False)
    path = ROOT / "updates" / f"{date}-{issue['number']}-{slug}.md"
    path.write_text(f"---\n{head}---\n{field(body, 'Text')}\n", encoding="utf-8")
    print("Wrote", path.name)


if __name__ == "__main__":
    main()
