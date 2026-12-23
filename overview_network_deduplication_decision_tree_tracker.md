The decision tree tells you *what* to decide. The worksheet tells you *what* you decided. The **tracker** tells you *where every item is right now* — so nothing gets stuck halfway.

This is not processing. This is **status tracking** — one row per item, one column per stage, move it across until it’s Closed.

### The Tracker Model

**One item = One row, from Intake to Closed. Never delete a row. Never skip a stage.**

```
INTAKE → IDENTIFY → DIAMOND → REVIEW → MERGE → CROSS-REF → QUARANTINE → VERIFY → CLOSED
   0         1          2         3         4         5            6           7         8
```

**Status codes — use these exactly, so you can filter:**

| Code | Meaning | Can move to |
| --- | --- | --- |
| **NEW** | Just found, not yet classified | IDENTIFY |
| **IDENTIFY** | Branch assigned: A / B / C / D | DIAMOND |
| **DIAMOND** | Running decision tree diamonds | REVIEW or STOPPED |
| **REVIEW** | Human review, 2nd pair of eyes if needed | MERGE or STOPPED |
| **MERGE** | Merging / moving holdings / merging metadata | CROSS-REF |
| **XREF** | Cross-ref added, log written | QUARANTINE or VERIFY |
| **QUAR** | In quarantine, waiting 30 days (B / D) / Suppress (C) / N/A (A) | VERIFY |
| **VERIFY** | Checking in Primo / DAM / Finding Aid / Zotero | CLOSED or BACK |
| **CLOSED** | Done, verified, logged | — |
| **STOPPED** | STOP — Not a duplicate, do not merge | CLOSED-STOPPED |
| **BACK** | Failed verification, sent back to earlier stage | Any earlier stage |
| **ON-HOLD** | Waiting on someone / something | Any stage |

**Rule:** An item can only be in **one** stage at a time. If it’s in REVIEW, it’s not in MERGE. That’s how you know what’s stuck.

---

## TRACKER 1 — Master Item Tracker (use this for every item)

Copy this table into Sheets / Excel / Notion / Airtable. One row per item.

| Item ID | Title / Filename / DOI / OCLC | Branch | Current Stage | Stage Started | Owner | Next Action | Due | Blocker |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EX-001 |  | A / B / C / D | NEW / IDENTIFY / DIAMOND / REVIEW / MERGE / XREF / QUAR / VERIFY / CLOSED / STOPPED / BACK / ON-HOLD | 2026-12-23 | J.S. |  |  |  |
| EX-002 |  |  |  |  |  |  |  |  |
| EX-003 |  |  |  |  |  |  |  |  |

**Columns explained:**

- **Item ID:** Your tracker ID, not the system ID. Format: `DEDUP-2026-12-B3-001` = Dedup, Date, Batch 3, Row 001. Never reuse.
- **Branch:** A / B / C / D / Mixed
- **Current Stage:** One code from above — only one
- **Stage Started:** Date you entered this stage — this is how you find stuck items
- **Owner:** Who owns this stage — not who found it
- **Next Action:** Verb + object — “Compare 245 / 250 in Alma” / “Human review pHash cluster” / “Verify in Primo”
- **Due:** Date for this stage, not for the whole item
- **Blocker:** What’s stopping it — “Waiting on PCC” / “Waiting on rights” / “Need donor agreement” / “Need 2nd reviewer”

### Tracker 2 — Stage Tracker (the route map per item)

This is the tracker you asked for — **go through each tree route and stage for any given item.**

For each item, check off stages as you pass them. An item that goes A-route will have different stages checked than a B-route item.

| Item ID: **______** | Branch: ☐ A ☐ B ☐ C ☐ D |
| --- | --- |
| **Stage** | **Status / Date / Initials** |
| **0. INTAKE** | ☐ NEW — Found in: ☐ Alma report ☐ DAM scan ☐ Archives inventory ☐ Zotero Find Duplicates ☐ Drive scan |
| **1. IDENTIFY** | ☐ Branch assigned: A / B / C / D ☐ Source ID: **______** ☐ Target ID: **______** ☐ Owner: **______** |
| **2. DIAMOND** | ☐ A: OCLC same? ☐ Manifestation same? ☐ B: Hash same? ☐ Rights same? ☐ C: Provenance same? ☐ Version or duplicate? ☐ D: DOI same? ☐ Version? — **Result:** ☐ PASS → Review ☐ STOP → Stopped |
| **3. REVIEW** | ☐ Self-review ☐ 2nd reviewer (required for: ☐ C / ☐ Rights / ☐ High-value) ☐ Reviewer: **______** Date: **______** ☐ Approve → Merge ☐ Reject → Stopped |
| **4. MERGE** | ☐ A: Merge bib + Move holdings ☐ B: Merge metadata into master ☐ C: Merge description, keep versions ☐ D: Merge Zotero entries + annotations — **Done:** **______** |
| **5. CROSS-REF** | ☐ A: 035\$z + 500 note ☐ B: Derivative Of + See Also ☐ C: Finding aid note ☐ D: Version history + Related — **Text:** **____________** |
| **6. QUARANTINE** | ☐ A: N/A — Alma merge history is quarantine ☐ B: Quarantine path: **______** Delete-after: **______** ☐ C: Suppress, never delete ☐ D: Quarantine path: **______** Delete-after: **______** |
| **7. VERIFY** | ☐ A: Primo VE — 1 record, all holdings ☐ B: DAM — 1 master, derivatives linked ☐ C: Finding aid — versions listed ☐ D: Zotero — 1 entry, 1 PDF, 1 BibTeX key — **Verified by:** **______** Date: **______** |
| **8. CLOSED** | ☐ Log complete ☐ Batch Summary updated ☐ Quarantine timer set ☐ Prevention check done — **Closed Date:** **______** |

**If STOPPED:**
- [ ] STOP reason: ☐ Different OCLC / Edition ☐ Different Rights ☐ Different Provenance ☐ Different Version / Content
- [ ] STOP log filled — Worksheet 5
- [ ] Cross-ref as “See Also / Related” instead of merge? ☐ Yes ☐ No
- [ ] Moved to CLOSED-STOPPED — Date: **______**

**If BACK (failed verification):**
- [ ] Back to stage: **______**
- [ ] Reason: **____________**
- [ ] New owner: **______**
- [ ] New due: **______**

---

## TRACKER 3 — Kanban View (for daily standup)

If you use Notion / Trello / Sheets filter, use these columns. Move the card, don’t copy it.

| NEW | IDENTIFY | DIAMOND | REVIEW | MERGE | XREF | QUAR | VERIFY | CLOSED | STOPPED |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Item IDs here |  |  |  |  |  |  |  |  |  |
|  |  |  |  |  |  |  |  |  |  |

**Daily check — 2 minutes:**
1. Filter: `Stage Started < 7 days ago AND Stage != CLOSED` — these are stuck
2. Filter: `Stage = VERIFY AND Stage Started < 2 days ago` — verify these today, they’re almost done
3. Filter: `Stage = QUAR AND Delete-After = Today` — delete or extend quarantine today
4. Filter: `Blocker != blank` — unblock these first

---

## TRACKER 4 — Route Tracker (per branch)

This shows you *which route* each item took, so you can see if A is faster than B, or C is getting stuck at REVIEW.

| Item ID | Branch | Route Taken | Stages Completed | Time in REVIEW | Time in QUAR | Total Days | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DEDUP-001 | A | A2 → A3 → A4 → A5 → A6 → A7 | 0-7 | 0d | N/A | 2d | Merged |
| DEDUP-002 | B | B2 → B4 → B5 → STOP | 0-2 + STOP | 1d | N/A | 1d | Stopped — Different Rights |
| DEDUP-003 | C | C2 → C3 → C4 → C7 → C8 | 0-7 | 3d | Suppress | 5d | Merged / Versions Kept |
| DEDUP-004 | D | D2 → D3 → D6 → D8 | 0-7 | 0d | 30d | 31d | Merged |

**Route codes to use:**
- **A:** A1 → A2 → A3 → A4 → A5 → A6 → A7 → A8 → A9
- **B:** B1 → B2/B4 → B5 → B6 → B7 → B8
- **C:** C1 → C2 → C3/C5 → C4/C6 → C7 → C8
- **D:** D1 → D2/D4 → D3/D5 → D6 → D7 → D8

---

## TRACKER 5 — Stage Timer (find bottlenecks)

Fill this weekly. If one stage is always slow, fix that stage, not the whole workflow.

| Stage | # Items Currently In Stage | Oldest Item In Stage | Avg Days In Stage | Bottleneck? |
| --- | --- | --- | --- | --- |
| NEW |  |  |  |  |
| IDENTIFY |  |  |  |  |
| DIAMOND |  |  |  |  |
| REVIEW |  |  |  |  |
| MERGE |  |  |  |  |
| XREF |  |  |  |  |
| QUAR |  |  |  |  |
| VERIFY |  |  |  |  |
| CLOSED |  |  |  |  |
| STOPPED |  |  |  |  |
| BACK |  |  |  |  |

**Typical bottlenecks:**
- **REVIEW stuck:** Need 2nd reviewer, or need rights check — assign a reviewer, set 2-day SLA
- **QUAR stuck:** Forgot to set Delete-After date — add calendar reminder for Delete-After
- **VERIFY stuck:** No one checks Primo / DAM after merge — make VERIFY a separate owner, not the merger
- **BACK loop:** Merge → Verify fails → Back to Merge → Verify fails — means Diamond was wrong, go back to DIAMOND, not MERGE

---

## TRACKER 6 — Per-Item Mini Tracker (printable, one per item)

Print 20 of these, staple one to each item’s printout, or copy into a doc.

```
┌─────────────────────────────────────────────────────────┐
│ ITEM TRACKER — DEDUP-______                              │
│ Title / Filename: ______________________________________ │
│ Branch: ☐ A  ☐ B  ☐ C  ☐ D    Owner: _________________  │
├─────────────────────────────────────────────────────────┤
│ ☐ 0 INTAKE    Date: ______  Found in: ________________ │
│ ☐ 1 IDENTIFY  Source: ________  Target: ________       │
│ ☐ 2 DIAMOND   Result: ☐ PASS  ☐ STOP — Why: __________ │
│ ☐ 3 REVIEW    Reviewer: ______  Date: ______  ☐ Approve │
│ ☐ 4 MERGE     Done: ______  Holdings / Metadata moved? ☐ │
│ ☐ 5 XREF      Text: ____________________________________ │
│ ☐ 6 QUAR      Path: ________  Delete-after: __________  │
│ ☐ 7 VERIFY    System: ☐ Primo ☐ DAM ☐ Finding Aid ☐ Zotero │
│               Verified by: ______  Date: ______          │
│ ☐ 8 CLOSED    Date: ______  Log updated? ☐ Yes           │
├─────────────────────────────────────────────────────────┤
│ BLOCKER: ______________________________________________  │
│ NEXT ACTION: ___________________________________________ │
│ DUE: __________                                          │
└─────────────────────────────────────────────────────────┘
```

---

## TRACKER 7 — 20-Item Batch Tracker (copy this for Batch 3, etc.)

| # | Item ID | Branch | Stage Now | Owner | Next Action | Due | Days in Stage | Blocker |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 |  |  |  |  |  |  |  |  |
| 2 |  |  |  |  |  |  |  |  |
| 3 |  |  |  |  |  |  |  |  |
| 4 |  |  |  |  |  |  |  |  |
| 5 |  |  |  |  |  |  |  |  |
| 6 |  |  |  |  |  |  |  |  |
| 7 |  |  |  |  |  |  |  |  |
| 8 |  |  |  |  |  |  |  |  |
| 9 |  |  |  |  |  |  |  |  |
| 10 |  |  |  |  |  |  |  |  |
| 11 |  |  |  |  |  |  |  |  |
| 12 |  |  |  |  |  |  |  |  |
| 13 |  |  |  |  |  |  |  |  |
| 14 |  |  |  |  |  |  |  |  |
| 15 |  |  |  |  |  |  |  |  |
| 16 |  |  |  |  |  |  |  |  |
| 17 |  |  |  |  |  |  |  |  |
| 18 |  |  |  |  |  |  |  |  |
| 19 |  |  |  |  |  |  |  |  |
| 20 |  |  |  |  |  |  |  |  |

**How to calculate Days in Stage:** `Today - Stage Started`. If >7 days and not QUAR / CLOSED, it’s stuck — move it or unblock it.

---

## TRACKER 8 — Quarantine Tracker (separate, because it has dates)

This is the only tracker with a *future* date that matters. Check it weekly.

| Item ID | Branch | Quarantine Path | Quarantine Started | Delete-After | Days Left | Restore? | Deleted? |
| --- | --- | --- | --- | --- | --- | --- | --- |
|  | B / C / D | /_QUARANTINE/dedup-.../ | 2026-12-23 | 2027-01-22 |  | ☐ Yes ☐ No | ☐ Yes ☐ No |

**Rule:** Never delete from Quarantine Tracker without updating Master Tracker to CLOSED and adding “Deleted on [date] by [initials]” to the log.

---

## What to do with this tracker

**If you’re solo:**
- Use Tracker 1 + Tracker 2 only. One row per item, one checklist per item. Ignore Kanban.

**If you’re a team of 2-3:**
- Use Tracker 1 + Tracker 3 + Tracker 5. Daily standup = “What’s in REVIEW? What’s in VERIFY? What’s BLOCKED?”

**If you’re doing a full project (200 items):**
- Use all 8. Tracker 4 (Route) + Tracker 5 (Stage Timer) will tell you where to fix the workflow after Week 1.
