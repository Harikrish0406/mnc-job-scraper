# MNC Job Scraper

Pulls live job openings from big companies' public Greenhouse/Lever career-site
APIs (see `companies.py` for the verified list — 34 companies as of 2026-07-30:
global tech/fintech unicorns, Indian fintechs, and quant trading firms).

Traditional banks/consulting MNCs (Citi, JPMorgan, Deloitte, Accenture,
Cognizant, etc.) are **not** included — their career sites run on
Workday/SuccessFactors/custom platforms that don't expose a public JSON API
and are JS-rendered, so they can't be scraped this way without a headless
browser. If you want those added later, that's a separate, harder build.

## Run it

```
cd "D:\claude output\MNCJobScraper"
python scraper.py
```

Produces `mnc_openings_<date>.xlsx` with three sheets:
- **Chennai_or_Remote** — Chennai-based or explicitly India-remote roles (the ones that actually matter)
- **Other_India** — same companies, other India cities (Bengaluru/Mumbai/Pune/Hyderabad/etc.) in case you're open to relocating
- **Remote_Unspecified** — "Remote" with no country listed; ambiguous, worth a manual check before assuming it's open to India

Rows highlighted yellow are new since the last run (tracked via `seen_jobs.json`
in this folder — don't delete it if you want the "new since last time" diffing
to keep working across runs).

Entry-level filter: excludes titles containing senior/staff/principal/lead/
director/VP/manager/head-of/chief/architect — everything else passes (per your
"broader, any entry-level/graduate role" preference, not a strict analyst-only
filter).

## Adding more companies

Edit `companies.py`. Before adding a slug, verify it actually works:

```
curl https://boards-api.greenhouse.io/v1/boards/<slug>/jobs      # Greenhouse
curl https://api.lever.co/v0/postings/<slug>?mode=json           # Lever
```

Only add it if you get a 200 with real job data back — guessed slugs 404 silently otherwise.
