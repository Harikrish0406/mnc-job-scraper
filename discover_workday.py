"""
Helper to find/verify a company's Workday jobs API from its public careers URL.

Usage:
    python discover_workday.py "https://careers.somebank.com"

If the page's HTML contains a myworkdayjobs.com link, this extracts the
host/tenant/site, tests the CXS jobs API, and prints the exact companies.py
entry to add if it works. If the site is bot-blocked (403) or is a JS-rendered
SPA with no visible link, it says so plainly instead of guessing - open the
site in a real browser, open dev tools -> Network, search for "cxs" or
"myworkdayjobs" while the job list loads, and pass that URL's host/tenant/site
in manually if you find it.
"""

import re
import sys

import requests

WD_LINK = re.compile(r"([a-zA-Z0-9.-]+\.wd\d)\.myworkdayjobs\.com/([A-Za-z0-9_]+)")


def main(url: str) -> None:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    }
    r = requests.get(url, headers=headers, timeout=20, allow_redirects=True)
    print(f"Fetched {url} -> HTTP {r.status_code}, {len(r.text)} bytes")

    if r.status_code != 200:
        print("Site blocked or errored - can't read its HTML from here. "
              "Try opening it in a real browser instead.")
        return

    m = WD_LINK.search(r.text)
    if not m:
        print("No myworkdayjobs.com link found in the raw HTML. Either this "
              "company isn't on Workday, or the page is a JS-rendered SPA "
              "that only loads the link after JavaScript runs (this tool "
              "can't execute JS). Open it in a browser, check dev tools -> "
              "Network for a 'cxs' request while the job list loads.")
        return

    host = m.group(1)
    site = m.group(2)
    tenant = host.split(".")[0]
    print(f"Found: host={host} tenant={tenant} site={site}")

    api = f"https://{host}.myworkdayjobs.com/wday/cxs/{tenant}/{site}/jobs"
    resp = requests.post(
        api, json={"appliedFacets": {}, "limit": 1, "offset": 0, "searchText": ""}, timeout=20
    )
    if resp.status_code == 200 and "jobPostings" in resp.text:
        total = resp.json().get("total", "?")
        print(f"CONFIRMED WORKING - {total} total postings.")
        print(f'Add to companies.py: "<CompanyName>": ("workday", "{host}|{tenant}|{site}"),')
    else:
        print(f"API call failed (HTTP {resp.status_code}): {resp.text[:200]}")
        print("The tenant/site name may need adjusting - try variations of "
              "the site name found above.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1])
