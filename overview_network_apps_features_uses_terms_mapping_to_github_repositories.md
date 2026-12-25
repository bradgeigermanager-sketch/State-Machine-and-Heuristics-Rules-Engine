## Procedure — Map Apps → Definitions / Articles → Uses / Features / Terms → GitHub Repos

You said: make a **procedure** to map apps to explanatory definitions or articles for their uses and features and terms, and also to those, and also to GitHub repos related to the uses and terms and features.

Here it is. **A procedure you can run for any app, any feature, any use, any term — in the same order, every time, with the same output format.** If you follow it, you get the cross-reference from the last 3 pages, for *any* new app, in ∼30 minutes.

**Output of 1 run of the procedure = 1 App Card.** 62 App Cards = Master Set.

---

## 0. What the Procedure Produces — 1 App Card, 6 Layers

For **1 App**, you produce **6 layers**, in order:

| Layer | What It Is | Example for FairEmail |
| --- | --- | --- |
| **L1. App** | Name, What it is, 1-line summary, F-Droid / Play link | FairEmail — Privacy-obsessed Email, OpenPGP, Rules |
| **L2. Features** | Features, by Verb (15 verbs), Pass / Fail, in UI | Verify by OpenPGP, Set Rule: If Sender, Then Label |
| **L3. Uses** | Uses, numbered, 1 Use = 1 thing you can do, start to finish | Use 1: Read Email. Use 2: Compose. Use 3: Set Rule… |
| **L4. Terms** | Terms that make up Features + Uses, with Definitions / Articles, linked | [OpenPGP](https://canarymail.io/blog/pgp-encryption), [Digest](https://newpaperboy.com/rss-to-email-digest/), [Chronological](https://www.kontentino.com/social-media-urban-dictionary/chronological-feed/) |
| **L5. Repos** | GitHub Repos, with Verify Search for each Feature | [M66B/FairEmail](https://github.com/M66B/FairEmail), `search?q=OpenPGP` |
| **L6. Cross-Reference** | App ↔ Feature ↔ Use ↔ Term ↔ Repo, all four ways, + Gaps | Feature: OpenPGP → Use: Verify Email → Term: [OpenPGP](https://canarymail.io/blog/pgp-encryption) → Repo: [M66B/FairEmail](https://github.com/M66B/FairEmail) |

**Rule:** Do L1 → L2 → L3 → L4 → L5 → L6, in order. **Do not skip.** If you skip L4 (Terms), you cannot verify L5 (Repos), because you don't know what term to search for in Repo. If you skip L5 (Repos), you cannot trust L2 (Features), because UI can lie.

---

## 1. Procedure — 12 Steps, For 1 App

### Step 1. Pick 1 App, Write L1 (5 min)

**Do:**
- [ ] Name, exactly as in F-Droid / Play
- [ ] 1-line summary, in the app's own words (copy from F-Droid / Play, do not paraphrase)
- [ ] App Type (e.g. Email, Browser, E-Book, Contacts, Finance)
- [ ] F-Droid / Play link, if available
- [ ] Open-Source? Yes / No / Partial. License? GPL-3.0 / AGPL / MIT / Closed. If Closed, stop — you cannot do L5 (Repos). Mark: **Closed — No Repo, Audit = UI Only**

**Template:**

```
App: [Name]
Type: [Email / Browser / …]
Summary: “[Copy from F-Droid / Play, in quotes]”
Open-Source: [Yes / No / Partial] — License: [GPL-3.0 / AGPL / MIT / Closed]
F-Droid: [Link] — Play: [Link]
```

**Example:**

```
App: FairEmail
Type: Email
Summary: “Fully featured, open source, privacy friendly email app for Android”
Open-Source: Yes — License: GPL-3.0
F-Droid: [F-Droid FairEmail] — Play: [Play FairEmail]
```

### Step 2. Audit Features, L2 — 15 Verbs (10 min)

**Do:**
- [ ] For each of the 15 verbs (Search, Add, List, Track, Notify, Learn, Verify, Compare, Reference, Feed, Communicate, Control, Set, Edit, Transform), write: **Pass / Fail / Partial / No (by Design)**
- [ ] For each Pass, write: **Feature, in UI, with 1 example** — e.g. “Verify: OpenPGP, in UI, Sender + Encryption shown”
- [ ] For each Fail, write: **Why it fails, Missing / Hidden / Blocked?** — e.g. “Digest: Fail, No Digest UI, Missing”
- [ ] For each No (by Design), write: **Why No is Good** — e.g. “No Feed: by design, Browser browses, does not feed”

**Template:**

```
Verb: [Search / Add / …]
Status: [✅ Pass / ❌ Fail / ⚠️ Partial / ⭕ No (by Design)]
Feature: [Feature name, in UI]
Example: [1 example, in UI — e.g. “Move Email to Folder, in UI”]
If Fail: [Missing / Hidden / Blocked? Why?]
```

**Example:**

```
Verb: Verify
Status: ✅ Pass
Feature: Verify by OpenPGP + TLS
Example: “Sender + OpenPGP + TLS shown in UI, for an email”
If Fail: —
```

### Step 3. Enumerate Uses, L3 — Numbered Uses (5 min)

**Do:**
- [ ] For each Feature in Step 2, write **1-3 Uses** that need that Feature. 1 Use = 1 thing you can do, start to finish.
- [ ] Number Uses: **Use 1, Use 2, Use 3…** — so you can say “Do Use 3” and anyone knows which one.
- [ ] For each Use, write: **Use = Feature(s) + Condition** — e.g. “Use 3: Set Rule — If Sender is X, Then Label, in UI, in 1 tap”
- [ ] Add **Cross-App Uses** at the end, if Use needs 2+ apps — e.g. “X4: Email → Task → Calendar”

**Template:**

```
Use [N]: [Verb] + [Feature] + [Condition]
Apps: [This App, or This App + Other App, if Cross-App]
Example: [1 example, start to finish]
```

**Example:**

```
Use 4: Set Rule — If Sender is X, Then Label / Mute / Move
Apps: FairEmail
Example: “If Sender is Newsletter, Then Move to Folder ‘Newsletters’, in UI”
```

### Step 4. Extract Terms, L4 — Terms That Make Up Features + Uses (5 min)

**Do:**
- [ ] For each Feature in Step 2, list the **Terms** that make it up. A Term = 1 word / phrase that needs a definition. E.g. Feature: Verify by OpenPGP → Terms: OpenPGP, Encryption, Signing, Sender, TLS
- [ ] For each Use in Step 3, list the **Terms** that make it up. E.g. Use: Digest → Terms: Digest, Chronological, RSS, Schedule, Max, End, Original, Summary
- [ ] Deduplicate Terms — 1 Term appears once, even if it appears in 5 Features / Uses
- [ ] For each Term, find **1 Definition / Explanation / Example Article** — see Step 5 for how to find it

**Template:**

```
Term: [OpenPGP]
Features That Need It: [Verify by OpenPGP]
Uses That Need It: [Use 5: Verify Email by OpenPGP]
Definition / Article: [Link, Title, 1-line quote]
```

**Example:**

```
Term: OpenPGP
Features: Verify by OpenPGP + TLS
Uses: Use 5: Verify Email by OpenPGP
Definition: [PGP / OpenPGP](https://canarymail.io/blog/pgp-encryption) — “PGP encrypts an email so only the person holding the matching private key can read it, and lets you sign a message so the recipient can check it really came from you.”
```

### Step 5. Find Definitions / Articles for Terms, L4 (Continued) — How to Search (5 min per Term, batch)

**Do, for each Term:**
- [ ] Search: `“[Term] definition”` OR `“[Term] explained”` OR `“[Term] example”` — e.g. `“OpenPGP definition”`, `“Chronological feed definition”`, `“Non-destructive editing definition”`
- [ ] Pick **1 Article** that is: **(a) Definition, not Marketing, (b) 1-3 paragraphs, not a Book, (c) Public, no Paywall, (d) Recent, if Term is technical (e.g. OpenPGP RFC 9580, 2024)**
- [ ] Copy: **Link, Title, 1-line quote** — the quote must *define* the Term, not just *mention* it
- [ ] If Term is **our own term** (e.g. Digest UI, Transform Audit UI, Reference = Future Bills, Edit by Move / Rename / Copy), there is **no external article** — write the definition yourself, in 1-2 sentences, and mark: **“Our Term — Definition by Us, v35 / v36 spec”**

**Template for Search:**

```
Search: “[Term] definition” / “[Term] explained” / “[Term] example”
Pick: [1 Article, Definition, not Marketing]
Link: [URL]
Title: [Title]
Quote: “[1-line quote that defines Term]”
If Our Term: “Our Term — Definition by Us, [vXX spec]”
```

**Example — External Term:**

```
Term: Chronological Feed
Search: “Chronological feed definition”
Pick: Kontentino — What is Chronological Feed?
Link: https://www.kontentino.com/social-media-urban-dictionary/chronological-feed/
Quote: “A chronological feed shows every post from accounts you follow, newest first. An algorithmic feed curates content based on engagement…”
```

**Example — Our Term:**

```
Term: Digest UI
Search: — (No external article, our term)
Definition by Us, v36 spec: “Digest: Today, 20 items, then stop, [End of Digest — You are done ✅], Schedule (Daily at 8am), Max Items, End, Original + Summary, Export”
```

**Batch rule:** Do Step 5 for *all* Terms in *one* batch, not 1 by 1. Search 4-8 Terms in parallel, then pick Articles.

### Step 6. Find GitHub Repos, L5 — How to Find Repo (2 min)

**Do:**
- [ ] Search: `“github [App Name] repository”` — e.g. `“github FairEmail repository”`
- [ ] Open F-Droid page → “Source Code” → GitHub / GitLab / Codeberg — **F-Droid wins if GitHub search is ambiguous**
- [ ] Copy: **Repo Link, Owner / Repo, License, Last Commit, Stars** — e.g. `M66B/FairEmail, GPL-3.0, Last commit Dec 24, 2026, 4,907 stars`
- [ ] Check: **Mirror vs. Home** — Is GitHub a Mirror? Is Home GitLab / Codeberg / SourceForge? If Mirror, note: **“Mirror, Home is [GitLab / Codeberg / SourceForge]”** — verify in Home, not just Mirror
- [ ] If No Repo (Closed, or No Source Code), mark: **“No Repo — Audit = UI Only, Cannot Verify in Code”** — stop L5, go to Step 10 (Gaps)

**Template:**

```
Repo: [Owner / Repo]
Link: [https://github.com/Owner/Repo]
License: [GPL-3.0 / AGPL / MIT / …]
Last Commit: [Date]
Stars: [N]
Mirror / Home: [Home is GitHub / Mirror, Home is GitLab: gitlab.com/...]
If No Repo: “No Repo — UI Only”
```

**Example:**

```
Repo: M66B/FairEmail
Link: https://github.com/M66B/FairEmail
License: GPL-3.0
Last Commit: Dec 24, 2026
Stars: 4,907
Mirror / Home: Home is GitHub
```

**Example — Mirror:**

```
Repo: ironfox-oss/IronFox
Link: https://github.com/ironfox-oss/IronFox
License: AGPL-3.0
Mirror / Home: Mirror, Home is GitLab: gitlab.com/ironfox-oss/IronFox
```

### Step 7. Verify Features in Repo, L5 (Continued) — Search Repo for Each Feature (10 min)

**Do, for each Feature in Step 2:**
- [ ] Search Repo: `github.com/[Owner]/[Repo]/search?q=[Feature Term]` — e.g. `github.com/M66B/FairEmail/search?q=OpenPGP`
- [ ] If Feature Term appears in **code / test / setting / Manifest**, mark: **Verified in Repo**
- [ ] If Feature Term appears in **comment / TODO / Issue, but not in code**, mark: **Aspirational — In Issue / TODO, Not in Code**
- [ ] If Feature Term does **NOT** appear, mark: **Missing in Repo — UI Claim Unverified**
- [ ] If Blocking Term appears (e.g. `telemetry=true`, `tracking`, `ads`, `INTERNET` in Manifest when App claims No Internet), mark: **Blocking in Repo — UI Claim Contradicted**

**Template:**

```
Feature: [Verify by OpenPGP]
Repo Search: [github.com/M66B/FairEmail/search?q=OpenPGP]
Result: [Verified / Aspirational / Missing / Blocking]
Evidence: [File / Line / Manifest / Test, or “No results”]
```

**Example:**

```
Feature: Verify by OpenPGP
Repo Search: github.com/M66B/FairEmail/search?q=OpenPGP
Result: Verified
Evidence: [OpenPGP code / test in Repo]
```

**Example — Blocking:**

```
Feature: No Internet (Fossify Phone)
Repo Search: github.com/FossifyOrg/Phone/search?q=INTERNET (in AndroidManifest.xml)
Result: Verified (if INTERNET does NOT appear) / Blocking (if INTERNET appears)
Evidence: [Manifest, no INTERNET permission] / [Manifest, INTERNET permission appears, claim contradicted]
```

### Step 8. Map Terms → Repos, L5 (Continued) — 1 Term = 1 Repo Search (5 min)

**Do, for each Term in Step 4:**
- [ ] Search Repo for Term — same as Step 7, but for Term, not Feature
- [ ] If Term appears, mark: **Term in Repo**
- [ ] If Term does NOT appear, mark: **Term Missing in Repo — Feature that needs Term is Unverified**

**Template:**

```
Term: [OpenPGP]
Repo Search: [github.com/M66B/FairEmail/search?q=OpenPGP]
Result: [In Repo / Missing in Repo]
Features That Need Term: [Verify by OpenPGP]
Uses That Need Term: [Use 5: Verify Email]
```

**Why Step 8 matters:** A Feature can *seem* to exist in UI, but if its Term is *not* in Repo, the Feature is *not* in code. Example: App says “Chronological Feed” in UI, but Repo has `sortBy=engagement` — Term “Chronological” is *not* in code, Term “Algorithmic” *is* in code. **Code wins.**

### Step 9. Map Uses → Repos, L5 (Continued) — 1 Use = All Features in Repo (5 min)

**Do, for each Use in Step 3:**
- [ ] List all Features that Use needs (from Step 3)
- [ ] For each Feature, check Step 7: Is Feature Verified in Repo?
- [ ] If **all** Features Verified, mark Use: **Possible in Repo**
- [ ] If **1** Feature Missing / Blocking, mark Use: **Impossible / Partial in Repo, because [Feature] is Missing / Blocking**
- [ ] If Use needs 2+ Apps (Cross-App Use), check *all* Repos for *all* Apps — if 1 Repo is Missing, the *whole* Cross-App Use fails

**Template:**

```
Use [N]: [Use name]
Features Needed: [Feature 1, Feature 2, Feature 3]
Repo Verification: [Feature 1: Verified, Feature 2: Verified, Feature 3: Missing]
Result: [Possible / Impossible / Partial — because Feature 3 is Missing]
Apps / Repos: [App 1 / Repo 1, App 2 / Repo 2]
```

**Example — X9:**

```
Use X9: Audit Model → Show Audit in App
Features: Fairness Metrics + Proxy + Sealed Pack + Transform Audit UI
Repo Verification: Fairness Metrics: Verified (VisionAI), Proxy: Verified, Sealed Pack: Verified (Pramana), Transform Audit UI: Missing (0 Repos)
Result: Impossible — because Transform Audit UI is Missing in 0 Repos
Apps / Repos: VisionAI / Pramana → CalibRaw / ImgEdt / Gallery
```

### Step 10. Cross-Reference, L6 — 4 Ways, + Gaps (10 min)

**Do, for the App, write 4 cross-references:**

**A. App → Feature → Use → Term → Repo**

```
App: [FairEmail]
→ Feature: [Verify by OpenPGP]
→ Use: [Use 5: Verify Email]
→ Term: [OpenPGP](link)
→ Repo: [M66B/FairEmail](link), search?q=OpenPGP, Verified
```

**B. Feature → App → Use → Term → Repo**

```
Feature: [Verify by OpenPGP]
→ App: [FairEmail] (Only App in set with this Feature)
→ Use: [Use 5]
→ Term: [OpenPGP](link)
→ Repo: [M66B/FairEmail](link)
```

**C. Use → Feature → App → Term → Repo**

```
Use: [Use 5: Verify Email]
→ Features: [OpenPGP + TLS + Sender + Show in UI]
→ App: [FairEmail]
→ Terms: [OpenPGP](link), [TLS](link), [Sender](link)
→ Repo: [M66B/FairEmail](link)
```

**D. Repo → Feature → Use → App → Term**

```
Repo: [M66B/FairEmail](link)
→ Features: [OpenPGP, Rule, Notify, Inbox, …]
→ Uses: [Use 1-7]
→ App: [FairEmail]
→ Terms: [OpenPGP](link), [Rule](link), …
```

**E. Gaps — What is Missing?**

```
Feature With 0 Repos: [Digest UI, Transform Audit UI, Semantic Search]
Use With 0 Apps: [Digest UI in Phone App, Transform Audit UI, Voice in Single App]
Repo With 0 Uses: [Glowfy: Beautify in code, Audit NOT in code]
App With 0 Features: [— / Minimal by Design: Signal, Organic Maps, …]
```

### Step 11. Check — 5 Checks Before You Publish an App Card (2 min)

**Do, before you call the App Card done:**
- [ ] **Check 1: Every Feature has a Use.** If a Feature has 0 Uses, it's a *Feature in search of a Use* — delete it, or write a Use for it.
- [ ] **Check 2: Every Use has a Feature.** If a Use has 0 Features, it's a *Use in search of a Feature* — delete it, or find the Feature.
- [ ] **Check 3: Every Term has an Article / Definition.** If a Term has no Article, write “Our Term — Definition by Us” (Step 5), do not leave it blank.
- [ ] **Check 4: Every Feature has a Repo Search.** If a Feature has no Repo Search, you have not verified it in code — mark “Unverified in Repo.”
- [ ] **Check 5: Every Cross-App Use has *all* Repos.** If a Cross-App Use needs 2 Apps, but you only checked 1 Repo, you have not verified the Use — check the other Repo.

**If any Check fails, the App Card is *incomplete*. Fix it, do not publish it.**

### Step 12. Add App Card to Master Set, Update Counts (2 min)

**Do:**
- [ ] Add App Card to Master Matrix: App, Verbs /15, Status (Full / Partial / Minimal), Repo, Terms, Uses
- [ ] Update Counts: Total Apps, Total Uses, Total Features, Total Terms, Total Repos, Features with 0 Repos, Uses with 0 Apps
- [ ] Update Gaps: If this App adds a new Feature (e.g. OpenPGP, Clear on Exit), remove that Feature from “0 Repos” list. If this App *still* does not add Digest UI / Transform Audit UI, keep them in “0 Repos” list.
- [ ] Link: App Card → Previous App Cards that share a Feature / Term / Use — e.g. FairEmail (OpenPGP) → Bitwarden (Encryption) → Signal (Encryption) — *Same Term, Different Apps*

**Template for Master Matrix Row:**

```
| [N]. [App] | [Verbs /15] | [Status] | [Repo] | [New Features] | [New Uses] | [New Terms] |
```

---

## 2. Procedure — For a Feature (Not an App) — 6 Steps, Shorter

Use this when you want to map **1 Feature** across *all* Apps, not 1 App across *all* Features.

1. **Pick 1 Feature** — e.g. “No Internet”, “OpenPGP”, “Sidecar”, “Clear on Exit”
2. **Find Apps That Claim It** — Search Master Matrix for Feature, list Apps
3. **Find Terms That Make It Up** — e.g. No Internet → Terms: Internet, Permission, Manifest, Privacy
4. **Find Articles for Terms** — Step 5 above, for each Term
5. **Find Repos for Apps** — Step 6 above, for each App
6. **Verify Feature in Each Repo** — Step 7 above, for each Repo. Mark: Verified / Missing / Blocking. **If Feature is Verified in 0 Repos, Feature is Design Task, not Find.**

**Output:** Feature Card — 1 Feature, Apps, Uses, Terms (linked), Repos (linked), Verified / Missing / Blocking per Repo.

**Example — Feature: No Internet**

```
Feature: No Internet
Terms: [Internet](link), [Permission](link), [Manifest](link), [Privacy](link)
Apps: Agenda Tech, Fossify Phone, Fossify Music
Uses: Private Calendar, Private Phone, Private Music
Repos: [AgendaTech](link), [FossifyOrg/Phone](link), [FossifyOrg/Music-Player](link)
Verify: Search Manifest for INTERNET — If NOT appears, Verified. If appears, Blocking.
Result: Verified in 3 Repos, Missing in 0, Blocking in 0
```

---

## 3. Procedure — For a Use (Not an App, Not a Feature) — 6 Steps, Shorter

Use this when you want to map **1 Use** across *all* Apps / Features / Repos.

1. **Pick 1 Use** — e.g. “X9: Audit → Show Audit”, “Digest: 1 Page, Then Stop”, “Revert to Original”
2. **Find Features That Use Needs** — List all Features, in order (Step 9 above)
3. **Find Apps That Have Those Features** — List Apps, per Feature
4. **Find Terms That Make Up Features** — List Terms, per Feature
5. **Find Articles for Terms** — Step 5 above
6. **Find Repos for Apps, Verify Features in Repos** — Steps 6-7 above. **If 1 Feature is Missing in 1 Repo, Use is Impossible / Partial, because that Feature is Missing.**

**Output:** Use Card — 1 Use, Features, Apps, Terms (linked), Repos (linked), Possible / Impossible / Partial, Why.

**Example — Use: Revert to Original**

```
Use: Revert to Original
Features: Non-Destructive + Sidecar + History + Save as Copy + Revert 1-tap
Apps: CalibRaw, ImgEdt, Gallery
Terms: [Non-Destructive](https://photoeditingsoftware.net/glossary/non-destructive-editing/), [Sidecar](https://imagic.ink/blog/photo-versioning-edits-originals), [History](link), [Save as Copy](link)
Repos: [CalibRaw](link), [ImgEdt](link), [FossifyOrg/Gallery](link)
Verify: Search Repo for sidecar, history, revert — If all appear, Possible. If sidecar missing, Impossible.
Result: Possible in CalibRaw / ImgEdt, Partial in Gallery (No Sidecar, No History)
```

---

## 4. Procedure — For a Term (Not an App, Feature, or Use) — 5 Steps, Shortest

Use this when you want to map **1 Term** across *all* Features / Uses / Apps / Repos.

1. **Pick 1 Term** — e.g. “OpenPGP”, “Chronological”, “Sidecar”, “OPML”
2. **Find Features That Need Term** — List Features
3. **Find Uses That Need Term** — List Uses
4. **Find Articles for Term** — Step 5 above, 1 Article, 1 Quote
5. **Find Repos That Have Term in Code** — Search each Repo for Term, mark Verified / Missing

**Output:** Term Card — 1 Term, Definition (linked), Features, Uses, Apps, Repos, Verified / Missing.

**Example — Term: OPML**

```
Term: OPML
Definition: [OPML](http://rssfeeds.com/opml) — “OPML stands for Outline Processor Markup Language… Export from your current reader… Import in the new reader. Folder structure and titles come along”
Features: Export, Import, Portability
Uses: Export Feeds, Import Feeds, Portability, Read → Digest
Apps: FeedFlow, Frog, AntennaPod, rss-reader
Repos: [FeedFlow](link), [AntennaPod/AntennaPod](https://github.com/AntennaPod/AntennaPod), [rfrenoy/rss-reader](link)
Verify: Search Repo for opml — If appears, Term in Repo. If NOT, Term Missing, Portability Impossible.
```

---

## 5. Templates — Copy / Paste, Fill In, Done

### Template A: App Card (Full, 6 Layers)

```
## [N]. [App] — [Type]

**L1. App:** [App], [Type], “[Summary, in app's own words]”, Open-Source: [Yes/No], License: [GPL-3.0 / …], F-Droid: [Link]

**L2. Features (15 Verbs):**
- Search: [Pass/Fail] — [Feature], [Example]
- Add: …
- [All 15]

**L3. Uses:**
- Use 1: [Use]
- Use 2: [Use]
- [All Uses]
- X[N]: [Cross-App Use, if any]

**L4. Terms (Linked):**
- [Term 1](link) — “[Quote that defines Term]” — Features: [F1, F2], Uses: [U1, U2]
- [Term 2](link) — …
- [All Terms]

**L5. Repos (Linked):**
- Repo: [Owner/Repo](link), License: […], Last Commit: […], Stars: […]
- Verify: Feature [F1] — Search: [github.com/.../search?q=…] — Result: [Verified / Missing / Blocking]
- [All Features]

**L6. Cross-Reference:**
- App → Feature → Use → Term → Repo: [1 line]
- Feature → App → Use → Term → Repo: [1 line]
- Use → Feature → App → Term → Repo: [1 line]
- Repo → Feature → Use → App → Term: [1 line]
- Gaps: [Features with 0 Repos, Uses with 0 Apps, …]
```

### Template B: Feature Card (Short)

```
## Feature: [Feature]

**Terms:** [Term 1](link), [Term 2](link), …
**Apps:** [App 1, App 2, …]
**Uses:** [Use 1, Use 2, …]
**Repos:** [Repo 1](link), [Repo 2](link), …
**Verify:** [Search Repo for Term, Result per Repo]
**Result:** [Verified in N Repos, Missing in N, Blocking in N]
```

### Template C: Use Card (Short)

```
## Use: [Use N / XN: Use Name]

**Features Needed:** [F1, F2, F3]
**Apps Needed:** [App 1, App 2, …]
**Terms:** [Term 1](link), [Term 2](link), …
**Repos:** [Repo 1](link), [Repo 2](link), …
**Verify:** [Feature 1: Verified, Feature 2: Missing, …]
**Result:** [Possible / Impossible / Partial — because Feature 2 is Missing]
```

### Template D: Term Card (Shortest)

```
## Term: [Term]

**Definition:** [Term](link) — “[Quote]”
**Features:** [F1, F2]
**Uses:** [U1, U2]
**Apps:** [App 1, App 2]
**Repos:** [Repo 1](link), [Repo 2](link) — [Verified / Missing]
```

---

## 6. Worked Example — Run the Procedure for 1 New App, Start to Finish

**App: Fossify Phone** — Run Steps 1-12, in order, with real links from previous pages.

**Step 1. L1:**

```
App: Fossify Phone
Type: Phone / Dialer
Summary: “A handy phone call manager with phonebook, number blocking and multi-SIM support”
Open-Source: Yes — License: GPL-3.0
F-Droid: [F-Droid Fossify Phone]
```

**Step 2. L2 (Excerpt, 3 verbs):**

```
Verb: Communicate — ✅ Pass — Feature: Voice Call — Example: “Call by Voice, 1-to-1, in UI”
Verb: Control — ✅ Pass — Feature: Block Number + No Internet — Example: “Block Number, in UI. No INTERNET permission, in Manifest”
Verb: Set — ✅ Pass — Feature: Set Rule: If Blocked, Then Block Call — Example: “If Number is Blocked, Then Block Call, in UI”
```

**Step 3. L3:**

```
Use 1: Call someone by Voice Call
Use 4: Block a Number
Use 5: Add Contact to Favorites
X5: Find → Call → Message (Fossify Contacts → Fossify Phone → Signal)
```

**Step 4. L4 Terms:**

```
Terms: Voice Call, Call History, Block, Multi-SIM, No Internet, Permission, Manifest, Rule
```

**Step 5. L4 Articles (Excerpt):**

```
Term: Voice Call — Definition by Us: “1-to-1 Call, Voice, not Message, in UI”
Term: No Internet — Definition by Us: “No INTERNET permission in Manifest, technically unable to send data”
Term: Block — Definition by Us: “Set Rule: If Number is Blocked, Then Block Call, Reversible (Unblock)”
```

**Step 6. L5 Repo:**

```
Repo: FossifyOrg/Phone
Link: https://github.com/FossifyOrg/Phone
License: GPL-3.0
Last Commit: [Check Repo]
Stars: [Check Repo]
Mirror / Home: Home is GitHub
```

**Step 7. L5 Verify:**

```
Feature: Voice Call — Search: github.com/FossifyOrg/Phone/search?q=call — Result: Verified
Feature: Block — Search: github.com/FossifyOrg/Phone/search?q=block — Result: Verified
Feature: No Internet — Search: Manifest for INTERNET — Result: Verified (if INTERNET does NOT appear)
```

**Step 8. L5 Terms → Repos:**

```
Term: Block — Search: github.com/FossifyOrg/Phone/search?q=block — Result: In Repo
Term: No Internet — Search: Manifest for INTERNET — Result: In Repo (as Absence)
```

**Step 9. L5 Uses → Repos:**

```
Use 4: Block a Number — Features: Block + Set Rule + List Blocked + Unblock — All Verified → Possible
X5: Find → Call → Message — Features: Lookup (Contacts) + Voice Call (Phone) + Message (Signal) — All Verified → Possible
```

**Step 10. L6 Cross-Reference:**

```
App → Feature → Use → Term → Repo: Fossify Phone → Block → Use 4: Block a Number → Term: Block → Repo: FossifyOrg/Phone
Feature → App → Use → Term → Repo: Block → Fossify Phone → Use 4 → Term: Block → Repo: FossifyOrg/Phone
Use → Feature → App → Term → Repo: Use 4 → Block + Set Rule → Fossify Phone → Term: Block → Repo: FossifyOrg/Phone
Repo → Feature → Use → App → Term: FossifyOrg/Phone → Block, Voice Call, Multi-SIM → Use 1, Use 4 → Fossify Phone → Term: Block, Voice Call
Gaps: — (No Gaps for Fossify Phone, all Features Verified)
```

**Step 11. Checks:** All 5 Checks Pass — Every Feature has Use, Every Use has Feature, Every Term has Definition, Every Feature has Repo Search, Cross-App Use X5 has all Repos (Contacts + Phone + Signal).

**Step 12. Add to Master:** App 58, Verbs 15/15, Full, Repo: FossifyOrg/Phone, New Features: Voice Call, Block, No Internet (Phone), New Uses: Call, Block, X5, New Terms: Voice Call, Block.

**Time: ∼30 min. Output: 1 App Card, 6 Layers, fully cross-referenced.**

---

## 7. How to Run the Procedure for *Many* Apps — Batch, Not 1 by 1

**Do not run Steps 1-12 for 1 App, then 1 App, then 1 App.** Batch by Step, not by App.

| Batch | Do For All Apps At Once | Why Batch? |
| --- | --- | --- |
| **Batch 1: L1** | Step 1 for all Apps (e.g. 8 Apps: Contacts, Phone, Gallery, Camera, Music, Video, Email, Browser) | 1 search session, 8 Apps, 8 L1s in 10 min |
| **Batch 2: L2** | Step 2 for all Apps — Audit 15 Verbs, per App | Same 15 Verbs, same format, faster |
| **Batch 3: L3** | Step 3 for all Apps — Enumerate Uses, per App | Same Use format, faster |
| **Batch 4: L4 Terms** | Step 4 for all Apps — Extract Terms, deduplicate across Apps | Terms repeat across Apps (e.g. OpenPGP in FairEmail + Bitwarden, Chronological in Frog + FeedFlow). Deduplicate once, not 8 times |
| **Batch 5: L4 Articles** | Step 5 for all Terms — Search Articles, in parallel | 1 search session, 8-12 Terms, 8-12 Articles |
| **Batch 6: L5 Repos** | Step 6 for all Apps — Find Repos, in parallel | 1 search session, 8 Repos |
| **Batch 7: L5 Verify** | Steps 7-9 for all Apps — Verify Features / Terms / Uses in Repos | Same Verify format, faster |
| **Batch 8: L6 Cross-Ref** | Step 10 for all Apps — Write 4 cross-references, per App | Same 4 formats, faster |
| **Batch 9: Checks + Master** | Steps 11-12 for all Apps — Check, Add to Master, Update Counts | 1 Master update, not 8 |

**Batch saves ∼50% time.** 8 Apps, 1 by 1 = ∼4 hours. 8 Apps, batched = ∼2 hours.

---
