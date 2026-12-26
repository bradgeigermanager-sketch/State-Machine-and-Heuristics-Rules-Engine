
### 1. Short version — copy-paste

```
Build me a site list for the surprise-word game.
Categories: [paste your categories, e.g. Science Fiction, Cars, Aviation, Trains, Boats, Board Games, Video Games, Anime, Dance, History of Technology]
For each category, find 2 sites using list pages / directories / "best of" roundups — NOT just the first Google results.
For each site, give: Category — Site Name — domain — 1-sentence why it fits — [example article URL]
Rules: sites must be content-rich (articles/reviews, not just shops/homepages), have searchable archives, be in English, no duplicates, no social media, no paywalled-only sites.
End with a clean copy-paste list: "Site Name — domain" per line, grouped by category.
```

### 2. Long version — copy-paste

```
You are building the SITE LIST for a "surprise word" discovery game.

THE GAME IT WILL FEED:
Pick ONE surprise word, then search that SAME word, site-scoped, on EVERY site in the list:
  site:<domain> "<word>"
So the list needs sites where a random word will sometimes hit, sometimes miss — that's the fun.

STEP 1 — INPUTS (user fills these in)
- Categories: [e.g. Science Fiction, History of Technology, Cars, Aviation, Trains, Boats, Board Games, Video Games, Anime, Dance]
- Sites per category: [default: 2, so 10 categories = 20 sites]
- Language: [default: English]
- Exclude: [default: social media, shops/storefronts with no articles, paywalled-only sites, forums with no public archive]

STEP 2 — FIND CANDIDATES FROM LIST PAGES
Do NOT just pick the top 2 Google results for each category.
Instead, for each category:
1. Find 2-3 LIST PAGES that already curate sites in that niche. Good list-page types:
      - "Best [category] magazines / blogs / websites" roundups
      - "Top [category] publications" directories
      - Wikipedia "List of [category] magazines" / external links sections
      - Industry association member / publication directories
      - Award lists, e.g. "Best [category] blog" winners
2. Open at least 1 list page per category.
3. From those list pages, pull candidate sites — aim for 4-6 candidates per category, so you can filter down.

STEP 3 — FILTER CANDIDATES
Keep a site ONLY if it passes ALL of these:
- Content-rich: publishes articles, reviews, essays, or news — not just a homepage / product catalogue
- Searchable: has an archive / search, and its pages are indexed (a site: search returns real results)
- Stable: has been publishing for a while, not a dead / parked domain
- In the requested language
- Not a duplicate of a site already in the list (check domains, not just names)
- Not social media, not a storefront, not paywalled-only

If a candidate fails, replace it with the next candidate from the list page. Do NOT keep a bad site just to fill the quota.

STEP 4 — OUTPUT FORMAT
First, a table with one row per site:

| Category | Site Name | Domain | Why it fits (1 sentence) | Example article URL |
|---|---|---|---|---|

Then, at the very end, a clean copy-paste block, grouped by category, in this exact format — this is what the game prompt will use:

- <Category>
    - <Site Name> — <domain>
    - <Site Name> — <domain>

Rules for output:
- Use real, verifiable URLs from pages you actually opened. Do not guess domains or article URLs.
- If you could not verify a site, mark it "UNVERIFIED" — do not present it as verified.
- Do NOT repeat a site from an earlier list in this conversation unless the user asks for it.
- End by asking: "Want me to (a) swap any site, (b) add a category, or (c) run the surprise-word game on this list?"
```

### 3. How the three prompts fit together

1. **Build the list** — prompt above → gives you 20 sites
2. **Run the game** — one-word prompt → searches that word on all 20 sites
3. **Run it on etools.ch** — same game prompt, but with etools.ch search URLs

So your full workflow in a new chat is:

```
[Paste List-Builder prompt] → get list
[Paste Game prompt + paste the list it just gave you] → get a round
[Say "one more word"] → next round
```
