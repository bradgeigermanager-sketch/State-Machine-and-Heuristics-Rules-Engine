Here it is — **A master dedup decision tree** for A + B + C + D.

Print this. Tape it to the wall next to your monitor. Follow it top-to-bottom, never skip a diamond.

### How to use it

- **◇ = Decision** — answer Yes / No, follow the arrow
- **□ = Action** — do this, log it
- **→ = Next step**
- **STOP = Do not merge / do not delete**

Every merge ends with the same 3 lines in your log:
`Source → Target | Date | Who | Why | Cross-ref added`

---

## MASTER DEDUP DECISION TREE

### START

**□ Step 0 — FREEZE**
- Freeze imports / uploads / accessions / downloads for this batch
- Back up: `Library-Backup-2026-12-23-BEFORE-DEDUP`
- Open dedup log — 1 row per candidate

**→ Go to Diamond 1**

---

### ◇ Diamond 1 — What kind of thing is it?

**Q: Is it a bibliographic record / catalog entry?**
- **YES → Go to Branch A**
- **NO → Go to Diamond 2**

**Q: Is it a photo / video / brand asset / DAM file?**
- **YES → Go to Branch B**
- **NO → Go to Diamond 3**

**Q: Is it an archive / manuscript / AV / fonds item?**
- **YES → Go to Branch C**
- **NO → Go to Diamond 4**

**Q: Is it a research paper / PDF / citation?**
- **YES → Go to Branch D**
- **NO → STOP — It’s not A/B/C/D. It’s a file, a record, or a collection. Go back to Diamond 1 and re-classify.**

> **Cross-ref:** If it’s *more than one* — e.g., a photo *in* an archive *in* a catalog — run the tree *once per layer*: A for catalog, B for file, C for provenance. Do not try to do all three in one merge.

---

## BRANCH A — Library Catalog / WorldCat / Alma

**□ A1 — Identify by OCLC, not title**
- Export: MMS ID, OCLC (035$a), ISBN (020), Title (245), Author (100), Pub (264), Edition (250)
- Search Alma by **OCLC**, not title

**◇ A2 — Same OCLC?**
- **NO → STOP — Do not merge.** Different OCLC = different manifestation, unless OCLC itself is duplicate. Report to OCLC via Record Change Request.
- **YES → Go to A3**

**◇ A3 — Same manifestation?**
Check: 250 edition, 264 publication, 300 extent, 041 language, 856 format
- **NO → STOP — Do not merge.** Print vs. e-book, 1st vs. 2nd ed., hardcover vs. paperback, abridged vs. unabridged = *not* duplicates. They are FRBR-related, not deduped.
- **YES → Go to A4**

**□ A4 — Choose Target**
Target = richest record: most complete 245 / 264 / 300 / 5xx, PCC / DLC preferred, most holdings / holds
Source = thinner / brief / typo record

**□ A5 — Move holdings first**
Alma → Merge Records → Primary = Target, Secondary = Source → **Combine Inventory = Yes**
Verify: Holdings count = Source + Target, Items = Source + Target, Holds still attached

**□ A6 — Cross-ref — do NOT erase**
Add to Target:
- `035$z` = Source OCLC (if different)
- `500` = “Merged with [Source MMS ID] on [date] by [initials], per dedup project”
- Keep Source MMS ID in log

**□ A7 — Verify in Primo VE**
Search title → Should show **1** deduped record, all holdings / delivery options
Print + E-book should *not* be merged — they should be FRBR-grouped

**□ A8 — Prevent recurrence**
Import Profile → Match = OCLC + ISBN + Title
Import Profile → Merge / Overlay = Yes for exact OCLC
Import Profile → Do Not Create New Bib if OCLC matches

**□ A9 — Report to WorldCat**
- If PCC / Member Merge: Merge in WorldShare Record Manager side-by-side
- If not PCC: Send Record Change Request → **Remove Duplicate Record**
- Links:
    - OCLC dedup: https://www.oclc.org/en/news/announcements/2025/ai-worldcat-deduplication.html
    - Ex Libris Knowledge Center: https://knowledge.exlibrisgroup.com/

**→ Go to END**

**Books for A:**
- DACS: https://www.abebooks.[STRIPPED 74 bytes] Franks: https://tertulia.com/book/records-and-information-management-third-edition-patricia-c-franks/9798892555883

---

## BRANCH B — Photo / DAM / Brand Library

**□ B1 — Identify by Hash + Rights, not filename**
- Export manifest: Path, Filename, Size, Format, Dimensions, Hash (SHA-256), Rights, Photographer, Model Release, Caption, Keywords
- Hash by content — `IMG_1234.jpg` vs `Final_v3.jpg` can be identical

**◇ B2 — Same hash?**
- **YES → Exact duplicate → Go to B3**
- **NO → Go to B4**

**□ B3 — Exact duplicate**
- Keeper = Copy in canonical library, best metadata + sidecar (XMP / caption)
- Merge metadata into keeper: Keywords + Caption + Albums + Ratings + Collections
- Quarantine others → `/_QUARANTINE / dedup-2026-12-23 /`
- Log: Source path → Keeper path, Hash, Date, Who
- **→ Go to B7**

**◇ B4 — Near-duplicate?**
Check: pHash / dHash / visual similarity / CLIP embedding
Threshold: 0.95+ = re-export, 0.85-0.90 = derivative, <0.85 = different image
- **NO → STOP — Not a duplicate.** Different image, different pose, different shoot.
- **YES → Go to B5**

**◇ B5 — Same rights?**
Check: Photographer, License, Model Release, Expiry, Usage (Editorial vs. Commercial), Attribution
- **NO → STOP — Do not merge. Do not delete.** Different rights = different record, even if pixels identical.
    - Link as: `See also: Asset [ID] — visually identical, different license, do not merge.`
- **YES → Go to B6**

**□ B6 — Near-duplicate / Derivative**
- Human review side-by-side — pick Master + Approved Derivatives
- Master = Highest resolution, original format (RAW / TIFF / PSD), with rights
- Derivative = JPEG / PNG / Web / Social crop / B&W / Watermark — link as:
    - `Derivative Of: [Master ID]`
    - `Derivative Type: Web / Social / Crop / B&W`
- Merge best caption + best keywords + best rights → Master
- Suppress unapproved derivatives: `is_suppressed = true`, **not delete** — add `restore_all()`
- Keep RAW + TIFF + JPEG family together in **one** asset record, not 3

**◇ B7 — Collections check**
- Is asset in 2+ folders / campaigns?
- **YES →** Keep 1 file in canonical path: `/Masters / [Year] / [Shoot] / [Master]`
    - Replace other copies with **link / collection membership** — do NOT copy file
    - One file, many collections
- **NO →** Good

**□ B8 — Quarantine 30 days**
- Day 0: Suppress / Quarantine
- Day 1-30: Restore allowed, no questions
- Day 31: Verify no campaign / exhibit / website uses quarantined file
- Day 32: Delete only after backup + rights check + log

**Tools for B:**
- FotoWare — from €10,000/yr: https://www.fotoware.[STRIPPED 84 bytes] Mylio Photos Photo DeDupe: https://mylio.com/
- imagededup (free): https://github.com/idealo/imagededup
- OpenRefine (free): https://openrefine.org/

**→ Go to END**

---

## BRANCH C — Digital Archives / Manuscripts / AV

**□ C1 — Identify by Provenance, not title**
- Export: Fonds, Series, Creator, Date, Format, Provenance, Original order, Hash, Rights, Donor agreement
- **Provenance = identity.** Same title, different creator = different item.

**◇ C2 — Same creator + Same series + Same item?**
- **NO → STOP — Do not merge.** Different creator = different fonds, even if title identical.
- **YES → Go to C3**

**◇ C3 — Same content, different version?**
Check: Draft 1 vs. Draft 2 vs. Final, Original vs. Copy, Master vs. Access copy
- **YES → Version, not duplicate → Go to C4**
- **NO → Go to C5**

**□ C4 — Version — KEEP ALL, with provenance**
- Keep all versions, in original order
- Describe as: `Version 1: Draft, 2020-01-15 | Version 2: Draft with edits, 2020-02-01 | Version 3: Final, 2020-03-01`
- Cross-ref in finding aid: `See also: Version 2 in Series 3, Box 4`
- **Never** keep only “best” version — drafts *are* the provenance
- **→ Go to C7**

**◇ C5 — Exact copy?**
Check: Hash + Provenance + Format
- **NO → STOP — Not a duplicate.** Different format, different provenance, different rights = different item.
- **YES → Go to C6**

**□ C6 — Exact copy, same provenance**
- Keeper = Preservation master (TIFF / WAV / original)
- Keep access copy as derivative, link to master
- Suppress duplicate copy: `is_suppressed = true`, **never delete** unless donor agreement + appraisal says so
- Add note: `Duplicate copy suppressed 2026-12-23, see Master [ID]`

**□ C7 — MPLP check**
- Greene & Meissner: Get collections to users faster, arrange enough, preserve minimally, describe sufficiently
- If backlog > 6 months, use MPLP: Minimal processing, series-level description, not item-level
- **→ Go to C8**

**□ C8 — Cross-ref in finding aid**
- Collection → Series → File → Item
- Add: `See also: [Other fonds / series with same subject]`
- Add: `See also: Digitized version at [URL]`
- Keep donor / rights / restriction notes — never dedup away rights

**Tools for C:**
- ArchivesSpace (free): https://archivesspace.org/
- Preservica (quote): https://preservica.com/
- DACS: https://Www2.Archivists.Org/dacs-second-edition-in-print-and-pdf
- SAA Glossary: https://dictionary.archivists.org/

**→ Go to END**

---

## BRANCH D — Personal / Research Paper Library

**□ D1 — Identify by DOI, not filename**
- Export Zotero: DOI, Title, Authors, Year, Journal, Pages, BibTeX Key, PDF path, Annotations
- Filename lies. DOI doesn’t.

**◇ D2 — Same DOI?**
- **YES → Same paper → Go to D3**
- **NO → Go to D4**

**□ D3 — Same DOI, multiple entries / PDFs**
- Zotero → Tools → Find Duplicates → Merge
- Merge: Notes + Tags + Attachments + Collections + Related
- Keeper = Publisher PDF, most complete, with annotations
- Merge annotations from other PDFs into keeper
- Quarantine other PDFs → `/_QUARANTINE / dedup-2026-12-23 /`
- **→ Go to D6**

**◇ D4 — Same title + authors, different DOI?**
Check: Preprint DOI (arXiv / bioRxiv) vs. Publisher DOI, Conference vs. Journal, Dataset vs. Paper
- **Preprint vs. Published → Go to D5**
- **Conference vs. Journal → STOP — Keep both, cross-ref as Related.** Journal is expanded version.
- **Dataset vs. Paper → STOP — Keep both, cross-ref.** Dataset DOI (Zenodo) ≠ Paper DOI.
- **Different paper, same title → STOP — Keep both, use `Smith2020a` / `Smith2020b`**

**□ D5 — Version dedup — Preprint vs. Published**
- Priority: Publisher PDF (1) > Author Accepted Manuscript (2) > Preprint (3)
- Keeper = Publisher PDF
- Add note to keeper: `Version history: Preprint arXiv:2001.12345 (2020-01-15) → AAM (2020-06-01) → Published DOI 10.xxxx (2020-12-01). Preprint quarantined, not deleted.`
- Link: Zotero → Related → Add preprint as Related, then delete preprint entry *after* merging notes
- Keep BibTeX key stable — don’t change `smith2020` to `smith2020a` just because you merged

**□ D6 — BibTeX / Citation check**
- Better BibTeX key format: `[auth:lower][year]` → `smith2020`
- Export .bib → Search duplicate keys — each key should appear once
- Use Zotero plugin in Word / LaTeX — don’t type citations manually
- Add to .bib: `note = {Preprint: arXiv:2001.12345}`

**◇ D7 — Collections check**
- Is paper in 2+ collections?
- **YES →** Verify it’s **same entry** in 4 collections, not 4 entries. If 4 entries, merge (D3). If 1 entry in 4 collections, good — that’s correct.
- **NO →** Good

**□ D8 — Quarantine 30 days**
- Backup Zotero + PDFs before dedup
- Quarantine duplicate PDFs, keep Zotero trash 30 days
- Delete quarantine only after 30 days + backup check

**Tools for D:**
- Zotero (free): https://www.zotero.org/download/
- Better BibTeX (free): https://retorque.re/zotero-better-bibtex/
- Lean Library Workspace: https://www.leanlibrary.com/
- OpenRefine (free): https://openrefine.org/
- Cite Right — $14.27: https://www.amazon.com/Cite-Right-Third-Styles-MLA-Professions/dp/022643110X

**→ Go to END**

---

### END — Log + Prevent

**□ END-1 — Log every merge**

| Field | Example |
| --- | --- |
| Date | 2026-12-23 |
| Branch | A / B / C / D |
| Source ID | 991234 / IMG_1234 / Fonds 12 / DOI 10.xxxx |
| Target ID | 991235 / IMG_1234-master / Fonds 12 / DOI 10.xxxx |
| Reason | Same OCLC / Same hash / Same provenance / Same DOI |
| Cross-ref added | 035\$z / Derivative Of / Finding aid note / Version history |
| Quarantine | Path + Delete-after date |
| Verified | Primo / DAM / Finding aid / Zotero |

**□ END-2 — Prevent recurrence**
- **A:** Import Profile: OCLC match = merge
- **B:** Upload dedup + Search-before-upload
- **C:** Accession dedup + Donor agreement: “No duplicate accessions without appraisal”
- **D:** Zotero Find Duplicates on import + DOI required

**□ END-3 — The 4 STOP rules — never override**

1. **A STOP:** Different OCLC / different edition = do not merge
2. **B STOP:** Different rights / different photographer = do not merge
3. **C STOP:** Different provenance / different creator = do not merge
4. **D STOP:** Different version with different content = do not merge, cross-ref as Related

---

### Printable one-page version — copy this block

```
START → Freeze + Backup + Log
  ↓
What is it?
  A Bib? → OCLC same? → Manifestation same? → Merge bib, move holdings, 035$z, verify Primo
  B Photo? → Hash same? → Rights same? → Merge metadata, keep master, quarantine 30d
  C Archive? → Provenance same? → Version? → Keep all versions, suppress never delete
  D Paper? → DOI same? → Version? → Merge Zotero, keep Publisher PDF, stable BibTeX key
  ↓
END → Log Source → Target | Date | Who | Why | Cross-ref
```
