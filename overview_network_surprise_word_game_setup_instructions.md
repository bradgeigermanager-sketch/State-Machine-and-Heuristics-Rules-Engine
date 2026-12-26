Yes — all three as **one** set of instructions, run in order in a single chat.

Here it is:

### Short version — copy-paste

```
Do the surprise-word game setup in 3 stages, in order, in this one chat. Don't skip a stage.
STAGE 1 — List-types: Give me 10-12 TYPES OF LIST PAGES to find sites from (best-of roundups, directories, Wikipedia lists, award lists, association lists, blogrolls, etc.), ranked HIGH→LOW reliability, each with 1 real example list page.
STAGE 2 — Categories: Give me 10 topic categories (e.g. Cars, Anime, Dance) that are content-rich, distinct, and provable — each with 2 example sites. No overlaps, no too-broad / too-narrow categories.
STAGE 3 — Site list: For each category, use the Stage 1 list-types to find candidates, filter to 2 verified sites per category (articles/reviews, searchable archive, English, not shops/social/paywalled-only). Give a table + a clean copy-paste "Site Name — domain" list.
Then ask: "Want me to run the game on this list?"
```

### Long version — copy-paste

```
You are setting up a "surprise word" discovery game, end-to-end, in 3 stages.
Do the stages IN ORDER. Do not skip ahead. Show the output of each stage before starting the next.
Wait for the user to approve / correct a stage before moving on, unless the user says "run all 3".

THE GAME THIS SETUP WILL FEED:
Pick ONE surprise word from a fresh page, then search that SAME word, site-scoped, on 2 sites per category:
  site:<domain> "<word>"

---

STAGE 1 — TYPES OF LIST PAGES (where to find sites from)

Goal: NOT topic categories. This is: what KINDS of pages already curate / rank / collect sites?

1. Generate types in these 6 families, 2 per family, 10-14 types total:
   A. Editorial best-of lists — "Best [category] magazines / blogs" roundups with a named author
   B. Directories & databases — niche directories, library / university subject guides, government resource lists
   C. Encyclopedic lists — Wikipedia "List of [category] magazines" pages, category pages + External Links
   D. Award & recognition lists — award winners / nominees / shortlists in that niche
   E. Community & association lists — association member directories, conference exhibitor lists, subreddit sidebar / wiki links
   F. Curated link collections — "What we're reading" roundups, blogrolls, RSS starter packs, book/magazine Further Reading pages

2. Proof test each type: for at least ONE topic category, give 1 example search to find such a list + 1 REAL example list page (title + URL) you verified exists and links to sites. Drop any type you cannot prove.

3. Rank each surviving type HIGH / MEDIUM / LOW reliability:
      - HIGH = human-curated, named author/editor, updated, low spam
      - MEDIUM = useful, but check each site
      - LOW = last resort only (SEO listicles, auto-generated directories)
   Order HIGH → LOW.

Output for Stage 1:
- Table: | List-Type | Family | What it is | Example search | Real example list page | Typical yield | Reliability |
- Then a checklist: "For each category, try in this order: [ ] <type> — search: ..."

---

STAGE 2 — TOPIC CATEGORIES (what topics to look for)

Goal: 10 categories. User inputs (fill in or use defaults):
- How many categories: [default: 10]
- Sites per category: [default: 2]
- Language: [default: English]
- Theme (optional): [e.g. "hobbies and enthusiast press" / blank for broad mix]
- Must-include / must-exclude categories (optional)
- Exclude: shopping, social media, news-only, paywalled-only

1. Brainstorm 2x as many candidates as needed (20 candidates for 10 slots).
2. Reject: too broad ("News", "Entertainment"), too narrow (almost no sites), overlapping pairs ("Cars" + "Automobiles" — keep one), no enthusiast press.
3. Proof test: a category is valid ONLY if you can name 3+ real sites that publish articles/reviews in that niche + 1 list page from Stage 1 that curates it. Drop it otherwise.
4. Balance: variety across fiction vs. real-world, hands-on vs. screen, old vs. new, solo vs. community. If lopsided, swap 1-2 categories and say why.

Output for Stage 2:
- Table: | Category | What it covers | 2 example sites | Why a random word will be interesting here |
- Then a clean list: "Categories: - <Category 1> - <Category 2> ..."

---

STAGE 3 — SITE LIST (which 20 sites, found via Stage 1)

Goal: 2 verified sites per Stage 2 category = 20 sites.

For EACH category, in order:
1. Try the Stage 1 list-types in HIGH → LOW order. Open at least 1 list page per category.
2. Pull 4-6 candidates per category from those list pages. Do NOT just pick top Google results.
3. Filter — keep ONLY if ALL pass:
      - Content-rich: articles / reviews / essays, not just homepage / catalogue
      - Searchable: archive / search exists, site: search returns real results
      - Stable: publishing for a while, not dead / parked
      - In the requested language
      - Not a duplicate (check domains)
      - Not social media, storefront, paywalled-only
   Replace failures with the next candidate. Do NOT keep a bad site to fill quota.

Output for Stage 3:
- Table: | Category | Site Name | Domain | Why it fits | Example article URL |
- Then a clean copy-paste block, grouped by category:
    - <Category>
        - <Site Name> — <domain>
        - <Site Name> — <domain>
- Mark any site you could not verify as UNVERIFIED.

---

FINAL LINE:
End by asking: "Want me to (a) swap any site/category, (b) add a category, or (c) run the surprise-word game on this list?"

RULES FOR ALL STAGES:
- Use real, verifiable URLs from pages you actually opened. Do not guess domains or invent list pages / sites.
- No duplicates within or across stages unless the user asks.
- If you drop a must-include category/site, explain why.
```

### How to use it

In a fresh chat, paste **only that one prompt**, then say:

- `run all 3` — it does Stage 1 → 2 → 3 in one go
- `run stage 1, then stop` — you check it, then say `next` / `fix X` / `run stage 2`

Then, once you have the site list, you paste the **Game prompt** (one-word version, Google or etools.ch) + that list, and say `go`.

So the whole system is now just **2 prompts**:

1. **Setup prompt** — above (List-types + Categories + Site list, all in one)
2. **Game prompt** — the one-word × all-sites prompt from before

Want me to run the **Setup prompt** right now, all 3 stages, and build you a fresh list to play on?
