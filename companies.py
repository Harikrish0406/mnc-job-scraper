# Verified company -> (platform, slug) as of 2026-07-30.
# platform: "greenhouse" or "lever". Verified by hitting each public API and
# confirming a 200 response before adding here (see chat history for the probe).
# Add more entries the same way: test the URL pattern below before trusting a slug.
#   Greenhouse: https://boards-api.greenhouse.io/v1/boards/<slug>/jobs
#   Lever:      https://api.lever.co/v0/postings/<slug>?mode=json
#
# Note: traditional banks/consulting MNCs (Citi, JPMorgan, Deloitte, Accenture,
# Cognizant, etc.) do NOT expose a public Greenhouse/Lever API - their career
# sites are Workday/SuccessFactors/custom and JS-rendered, so they aren't
# scrapable this way. This list is limited to companies confirmed to work.

COMPANIES = {
    # Global tech / fintech (Greenhouse)
    "Stripe": ("greenhouse", "stripe"),
    "Robinhood": ("greenhouse", "robinhood"),
    "Coinbase": ("greenhouse", "coinbase"),
    "Databricks": ("greenhouse", "databricks"),
    "Airbnb": ("greenhouse", "airbnb"),
    "Affirm": ("greenhouse", "affirm"),
    "Cloudflare": ("greenhouse", "cloudflare"),
    "Twilio": ("greenhouse", "twilio"),
    "Reddit": ("greenhouse", "reddit"),
    "Instacart": ("greenhouse", "instacart"),
    "Discord": ("greenhouse", "discord"),
    "Asana": ("greenhouse", "asana"),
    "Figma": ("greenhouse", "figma"),
    "GitLab": ("greenhouse", "gitlab"),
    "MongoDB": ("greenhouse", "mongodb"),
    "Elastic": ("greenhouse", "elastic"),
    "Datadog": ("greenhouse", "datadog"),
    "Gusto": ("greenhouse", "gusto"),
    "Brex": ("greenhouse", "brex"),
    "Chime": ("greenhouse", "chime"),
    "SoFi": ("greenhouse", "sofi"),
    "Upstart": ("greenhouse", "upstart"),
    "Nubank": ("greenhouse", "nubank"),
    "Lyft": ("greenhouse", "lyft"),

    # Indian fintech/tech (Greenhouse)
    "Groww": ("greenhouse", "groww"),
    "PhonePe": ("greenhouse", "phonepe"),

    # Indian fintech/tech (Lever)
    "CRED": ("lever", "cred"),
    "Meesho": ("lever", "meesho"),
    "Paytm": ("lever", "paytm"),

    # Fintech infra (Lever)
    "Plaid": ("lever", "plaid"),

    # Crypto (mixed)
    "Binance": ("lever", "binance"),
    "Kraken": ("lever", "kraken"),
    "Wealthfront": ("lever", "wealthfront"),

    # Quant trading firms (Greenhouse) - relevant given Hari's quant background
    "Jane Street": ("greenhouse", "janestreet"),
    "Akuna Capital": ("greenhouse", "akunacapital"),
    "Optiver": ("greenhouse", "optiver"),
    "IMC Trading": ("greenhouse", "imc"),
    "Block (Square)": ("greenhouse", "block"),
    "Ripple": ("greenhouse", "ripple"),
    "Gemini": ("greenhouse", "gemini"),
    "Betterment": ("greenhouse", "betterment"),

    # Big banks on Workday - verified 2026-07-30 by finding the real
    # myworkdayjobs.com link embedded in the bank's public careers page, then
    # confirming the CXS jobs API responds. spec format: "host|tenant|site"
    "Barclays": ("workday", "barclays.wd3|barclays|External_Career_Site_Barclays"),
    "State Street": ("workday", "statestreet.wd1|statestreet|Global"),
    "Northern Trust": ("workday", "ntrs.wd1|ntrs|northerntrust"),
    "Target (India GCC)": ("workday", "target.wd5|target|targetcareers"),
}

# Companies tried but NOT added - documented so nobody re-wastes time re-guessing:
#
#   Citi, Bank of America - ARE on Workday (tenant confirmed: citi.wd5/citi,
#       ghr.wd1/ghr) but the public HTML only exposes a numeric internal
#       CompanySiteID (e.g. Citi's is 64988), not the string site name the
#       CXS jobs API needs. ~10 guessed site-name variants for Citi all
#       404'd. Needs the real site name from a browser's Network tab (search
#       for a "cxs" request while the job list loads) - don't keep guessing
#       blind, it just wastes calls.
#   BNP Paribas, UBS - HTTP 403 (bot-blocked), can't even read the HTML.
#   NatWest/RBS, Fidelity, Publicis Sapient - URL guessed wrong (DNS
#       resolution failed), haven't found their real careers domain yet.
#   HSBC, Goldman Sachs, Morgan Stanley, JPMorgan, Deutsche Bank,
#   Standard Chartered, Wells Fargo, BNY Mellon, American Express,
#   Societe Generale, Verizon, Shell, Allstate India
#       - career sites are client-side-rendered (React/Angular SPA); the raw
#         HTML has no visible API link, so there's nothing to grep for.
#         Might still be Workday/SuccessFactors/Avature under the hood, but
#         finding the exact tenant/site needs a real browser + dev tools
#         Network tab (or a headless-browser tool), not available here.
#
#   If Hari (or anyone) finds the actual myworkdayjobs.com / successfactors /
#   avature URL for one of these by browsing the career site themselves and
#   opening dev tools, run discover_workday.py with that URL to verify and
#   add it properly - don't guess tenant/site names, they 404/422 silently.
