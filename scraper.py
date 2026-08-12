"""
MNC job-opening scraper for Hari's job search.

Pulls live openings from big MNCs' public Greenhouse/Lever job-board APIs
(see companies.py for the verified company -> platform/slug list), filters
for entry-level/graduate-friendly roles, and buckets results by location
preference (Chennai/Remote vs other India cities vs everything else).

Run: python scraper.py
Output: mnc_openings_<date>.xlsx in this folder, plus seen_jobs.json (a
dedup cache so repeat runs can flag which listings are new since last time).
"""

import json
import re
from datetime import date
from pathlib import Path

import requests
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

from companies import COMPANIES

HERE = Path(__file__).parent
SEEN_FILE = HERE / "seen_jobs.json"

# Titles containing these are excluded even under the broad "any entry-level/
# graduate role" filter - these are clearly not entry-level.
SENIOR_EXCLUDE = re.compile(
    r"\b(senior|sr\.?|staff|principal|lead|director|vp|vice president|"
    r"head of|chief|manager|architect|distinguished)\b",
    re.IGNORECASE,
)

CHENNAI = re.compile(r"chennai", re.IGNORECASE)
INDIA_ANY = re.compile(r"india|bengaluru|bangalore|mumbai|hyderabad|pune|gurugram|gurgaon|delhi|noida", re.IGNORECASE)
REMOTE = re.compile(r"remote|anywhere|worldwide", re.IGNORECASE)
# Location strings mentioning any of these are geo-restricted to somewhere
# other than India, so a bare "remote" there is not actually open to Hari.
NON_INDIA_GEO = re.compile(
    r"\b(us|u\.s\.?|usa|united states|canada|uk|u\.k\.?|united kingdom|"
    r"emea|europe|ireland|germany|poland|spain|france|italy|netherlands|"
    r"brazil|mexico|colombia|argentina|japan|singapore|australia|"
    r"philippines|vietnam|indonesia|china|korea|taiwan|africa|"
    r"ontario|alberta|quebec|nova scotia)\b",
    re.IGNORECASE,
)


def fetch_greenhouse(slug: str) -> list[dict]:
    url = f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs?content=true"
    r = requests.get(url, timeout=20)
    r.raise_for_status()
    jobs = r.json().get("jobs", [])
    out = []
    for j in jobs:
        out.append(
            {
                "title": j.get("title", ""),
                "location": (j.get("location") or {}).get("name", ""),
                "url": j.get("absolute_url", ""),
                "updated_at": j.get("updated_at", ""),
            }
        )
    return out


def fetch_lever(slug: str) -> list[dict]:
    url = f"https://api.lever.co/v0/postings/{slug}?mode=json"
    r = requests.get(url, timeout=20)
    r.raise_for_status()
    postings = r.json()
    out = []
    for p in postings:
        cats = p.get("categories", {}) or {}
        out.append(
            {
                "title": p.get("text", ""),
                "location": cats.get("location", ""),
                "url": p.get("hostedUrl", ""),
                "updated_at": p.get("createdAt", ""),
            }
        )
    return out


def fetch_workday(spec: str) -> list[dict]:
    """spec is "host|tenant|site", e.g. "barclays.wd3|barclays|External_Career_Site_Barclays"."""
    host, tenant, site = spec.split("|")
    url = f"https://{host}.myworkdayjobs.com/wday/cxs/{tenant}/{site}/jobs"
    out = []
    limit = 20
    offset = 0
    total = None  # Workday's "total" is only reliable on the first page -
    # later pages sometimes report 0 even with real postings still coming, so
    # capture it once and loop against that, not against each page's total.
    while True:
        r = requests.post(
            url,
            json={"appliedFacets": {}, "limit": limit, "offset": offset, "searchText": ""},
            timeout=20,
        )
        r.raise_for_status()
        data = r.json()
        if total is None:
            total = data.get("total", 0)
        postings = data.get("jobPostings", [])
        for p in postings:
            out.append(
                {
                    "title": p.get("title", ""),
                    "location": p.get("locationsText", ""),
                    "url": f"https://{host}.myworkdayjobs.com/{site}{p.get('externalPath', '')}",
                    "updated_at": p.get("postedOn", ""),
                }
            )
        offset += limit
        if offset >= total or not postings or offset > 3000:
            break
    return out


FETCHERS = {"greenhouse": fetch_greenhouse, "lever": fetch_lever, "workday": fetch_workday}


def is_entry_level(title: str) -> bool:
    return not SENIOR_EXCLUDE.search(title)


def bucket_location(location: str) -> str | None:
    if CHENNAI.search(location):
        return "Chennai_or_Remote"
    if INDIA_ANY.search(location):
        if REMOTE.search(location):
            return "Chennai_or_Remote"
        return "Other_India"
    if REMOTE.search(location) and not NON_INDIA_GEO.search(location):
        return "Remote_Unspecified"  # ambiguous "Remote" with no country listed
    return None


def load_seen() -> set[str]:
    if SEEN_FILE.exists():
        return set(json.loads(SEEN_FILE.read_text()))
    return set()


def save_seen(urls: set[str]) -> None:
    SEEN_FILE.write_text(json.dumps(sorted(urls)))


def main() -> None:
    seen = load_seen()
    rows = {"Chennai_or_Remote": [], "Other_India": [], "Remote_Unspecified": []}
    errors = []

    for company, (platform, slug) in COMPANIES.items():
        try:
            jobs = FETCHERS[platform](slug)
        except Exception as e:  # noqa: BLE001 - log and keep going
            errors.append(f"{company} ({platform}/{slug}): {e}")
            continue

        for j in jobs:
            if not is_entry_level(j["title"]):
                continue
            bucket = bucket_location(j["location"])
            if bucket is None:
                continue
            is_new = j["url"] not in seen
            rows[bucket].append(
                {
                    "company": company,
                    "title": j["title"],
                    "location": j["location"],
                    "url": j["url"],
                    "new": "NEW" if is_new else "",
                }
            )
            seen.add(j["url"])

    wb = Workbook()
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill("solid", fgColor="1F4E79")
    new_fill = PatternFill("solid", fgColor="FFF2CC")

    first = True
    for sheet_name, data in rows.items():
        ws = wb.active if first else wb.create_sheet()
        first = False
        ws.title = sheet_name
        headers = ["Company", "Title", "Location", "URL", "New?"]
        ws.append(headers)
        for col in range(1, len(headers) + 1):
            c = ws.cell(row=1, column=col)
            c.font = header_font
            c.fill = header_fill
        for r in sorted(data, key=lambda x: (x["new"] != "NEW", x["company"])):
            ws.append([r["company"], r["title"], r["location"], r["url"], r["new"]])
            if r["new"] == "NEW":
                for col in range(1, 6):
                    ws.cell(row=ws.max_row, column=col).fill = new_fill
        widths = [22, 45, 22, 60, 6]
        for col, w in enumerate(widths, start=1):
            ws.column_dimensions[chr(64 + col)].width = w

    if errors:
        ws = wb.create_sheet("Errors")
        ws.append(["Company/slug", "Error"])
        for e in errors:
            ws.append(e.split(": ", 1))

    out_path = HERE / f"mnc_openings_{date.today().isoformat()}.xlsx"
    wb.save(out_path)
    save_seen(seen)

    total = sum(len(v) for v in rows.values())
    new_total = sum(1 for v in rows.values() for r in v if r["new"] == "NEW")
    print(f"Saved {out_path}")
    print(f"Chennai/Remote matches: {len(rows['Chennai_or_Remote'])}")
    print(f"Other India matches: {len(rows['Other_India'])}")
    print(f"Total: {total} ({new_total} new since last run)")
    if errors:
        print(f"{len(errors)} companies failed to fetch (see Errors sheet):")
        for e in errors:
            print(f"  - {e}")


if __name__ == "__main__":
    main()
