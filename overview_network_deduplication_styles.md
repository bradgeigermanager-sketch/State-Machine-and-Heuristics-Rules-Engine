Let’s cross-compare four deduplication styles side-by-side. This is where the patterns pop.

**A = Library Catalog / WorldCat / Alma**
**B = Photo / DAM / Brand Library**
**C = Digital Archives / Manuscripts / AV** — from earlier, even though that turn got cut off, I’ll include it fully here so you have the complete set
**D = Personal / Research Paper Library**

### 1. Cross-comparison — at a glance

| Dimension | A: Catalog | B: DAM | C: Archives / AV | D: Personal / Research |
| --- | --- | --- | --- | --- |
| **What is the “thing” you dedup?** | Bib record | Asset / file | Fonds / series / item + version | Paper / DOI |
| **What is the master?** | Richest bib record | RAW / TIFF master | Preservation master + original order | Publisher PDF |
| **What do you keep?** | 1 bib, many holdings | 1 master, many derivatives | 1 fonds, many versions, with provenance | 1 PDF, many collections |
| **What do you delete?** | Duplicate bib, after holdings moved | Unapproved derivatives, after quarantine | *Almost nothing* — suppress, don’t delete | Duplicate PDFs, after annotation merge |
| **Primary key** | OCLC / ISBN | Content hash + Rights | Provenance + Original order | DOI |
| **Secondary key** | Title + Author + Year | pHash / Visual similarity | Title + Creator + Date + Format | Title + Authors + Journal |
| **False duplicate risk** | Merge different editions | Delete RAW to keep JPEG | Destroy provenance by merging fonds | Merge preprint + published, lose version |
| **Legal risk if you over-dedup** | Broken holds, wrong edition to patron | Lose rights / license / model release | Lose legal / evidentiary value | Cite wrong version, wrong pages |
| **Reversibility** | Medium — merge can be undone, but hard | High — quarantine 30 days | Very low — deletion = loss | High — quarantine + Zotero trash |
| **Who decides?** | Cataloger / PCC | DAM manager + creative + legal | Archivist + donor + appraisal | You |
| **Tool** | Alma + WorldCat | FotoWare / Mylio / Stockpress | ArchivesSpace / Preservica / OpenRefine | Zotero + Better BibTeX |

### 2. Cross-comparison — dedup logic

**A vs. B:**
- A: *Merge records, move holdings.* The record is the thing.
- B: *Merge metadata, keep file.* The file is the thing.
- **Correlation:** A’s “holdings” = B’s “derivatives.” Both are *attachments* to a master, not separate masters.
- **Mistake if you swap them:** If you treat a DAM like a catalog, you’ll merge RAW + JPEG into one asset and lose the RAW. If you treat a catalog like a DAM, you’ll keep 6 bibs for 6 holdings and break holds.

**A vs. C:**
- A: One bib per *manifestation* — edition matters.
- C: One fonds per *creator* — provenance matters, edition doesn’t.
- **Correlation:** A’s OCLC = C’s Provenance. Both are the *identity* that prevents false merges.
- **Mistake if you swap them:** If you dedup archives by OCLC / title, you’ll merge two different creators’ papers because they have the same title. If you dedup catalogs by provenance, you’ll keep 10 bibs for 10 copies of same book.

**A vs. D:**
- A: DOI / OCLC is *authoritative* — WorldCat decides.
- D: DOI is *authoritative* — publisher decides, but you decide which version to keep.
- **Correlation:** A + D share DOI / OCLC logic. D is A, but personal, with no PCC to check you.
- **Mistake if you swap them:** If you treat D like A, you’ll keep preprint + published as 2 separate entries and cite both. If you treat A like D, you’ll merge print + e-book because “same paper” and give patron wrong format.

**B vs. C:**
- B: Derivative = *intentional* — crop, web export, B&W — keep if approved.
- C: Version = *historical* — draft 1, draft 2, final — keep all, with provenance.
- **Correlation:** B’s derivative ↔ C’s version = +++. Both are “same content, different form, different value.”
- **Mistake if you swap them:** If you treat archives like DAM, you’ll keep only “best” version and delete drafts — destroying provenance. If you treat DAM like archives, you’ll keep every test crop forever and drown.

**B vs. D:**
- B: Hash is king — same pixels = same file.
- D: DOI is king — same DOI = same paper, even if PDF bytes differ (publisher vs. preprint PDF).
- **Correlation:** B’s hash ↔ D’s DOI = both are *fingerprints*, but hash = file, DOI = work.
- **Mistake if you swap them:** If you dedup D by hash, you’ll keep preprint + published as 2 papers because bytes differ. If you dedup B by DOI / title, you’ll merge two different photos with same caption.

**C vs. D:**
- C: *Never* delete — suppress, restrict, cross-ref.
- D: *Delete* after merge — quarantine 30 days, then delete duplicate PDFs.
- **Correlation:** C’s “suppress” ↔ D’s “quarantine” = same idea, different stakes. C = legal / historical, D = personal / reversible.
- **Mistake if you swap them:** If you treat D like C, you’ll keep 3,000 PDFs forever. If you treat C like D, you’ll delete the only copy of a manuscript.

### 3. Cross-comparison — what “duplicate” means in each style

| Style | “Duplicate” = | “Not duplicate” = |
| --- | --- | --- |
| **A** | Same OCLC, same manifestation, same edition | Print vs. e-book, 1st vs. 2nd ed., different ISBN |
| **B** | Same hash, same rights, same photographer | RAW vs. JPEG, color vs. B&W, same pixels different license |
| **C** | Same creator, same series, same item, exact copy | Draft vs. final, original vs. copy, same content different provenance |
| **D** | Same DOI, same paper, same version | Preprint vs. published, conference vs. journal, dataset vs. paper |

### 4. Cross-comparison — workflow steps, aligned

| Step | A: Catalog | B: DAM | C: Archives | D: Research |
| --- | --- | --- | --- | --- |
| **0. Freeze** | Freeze imports | Freeze uploads | Freeze accessions | Freeze downloads |
| **1. Inventory** | Export bibs + holdings | Export manifest + hash | Inventory fonds + series | Export Zotero + PDFs |
| **2. Exact dedup** | OCLC match | SHA-256 match | Hash + provenance match | DOI match |
| **3. Near dedup** | Fuzzy title + year | pHash / visual | Version comparison | Title + Authors + Journal |
| **4. Human review** | Cataloger compares 245 / 250 / 264 | Creative + DAM manager compares visual | Archivist compares provenance / draft | You compare version / pages |
| **5. Merge** | Merge bibs, move holdings | Merge metadata into master | Merge description, keep versions | Merge Zotero entries, merge annotations |
| **6. Cross-ref** | 035\$z + 500 note \| `Derivative Of` + `See Also` \| Finding aid + cross-ref + provenance note \| Related + Note: Version history |  |  |  |
| **7. Quarantine** | N/A — merge is reversible in Alma history | 30 days, `_QUARANTINE` | Suppress, never delete | 30 days, `_QUARANTINE` + Zotero trash |
| **8. Prevent** | Import Profile: OCLC match = merge | Upload dedup + search-before-upload | Accession dedup + donor agreement | Zotero Find Duplicates + DOI on import |

### 5. Cross-comparison — tools, with purchase links

| Tool | A | B | C | D | Link / Price |
| --- | --- | --- | --- | --- | --- |
| **OpenRefine** | ✓ Clean bib export | ✓ Clean DAM metadata | ✓ Clean collection data | ✓ Clean RIS / CSV | Free: https://openrefine.org/ — Guide: https://guides.library.illinois.edu/openrefine/duplicates |
| **Zotero** | — | — | — | ✓✓ Core | Free: https://www.zotero.org/download/ |
| **Better BibTeX** | — | — | — | ✓✓ Stable keys | Free: https://retorque.re/zotero-better-bibtex/ |
| **Alma + WorldCat** | ✓✓ Core | — | — | — | Subscription — OCLC: https://www.oclc.org/en/news/announcements/2025/ai-worldcat-deduplication.html — Alma: https://knowledge.exlibrisgroup.com/ |
| **FotoWare** | — | ✓✓ Core | ✓ Photo archives | — | From €10,000/yr: https://www.fotoware.com/blog/find-duplicate-and-similar-images-with-deduplication-and-similarity-search |
| **Mylio Photos** | — | ✓ Exact dedup | ✓ Photo archives | — | Search “Mylio Photos Photo DeDupe” at https://mylio.com/ |
| **ArchivesSpace** | — | — | ✓✓ Core | — | Free / open: https://archivesspace.org/ |
| **Preservica** | — | — | ✓ Preservation | — | Quote: https://preservica.com/ |
| **imagededup** | — | ✓ pHash | ✓ Photo dedup | — | Free: https://github.com/idealo/imagededup |

### 6. Cross-comparison — books, with purchase links

| Book | A | B | C | D | Link |
| --- | --- | --- | --- | --- | --- |
| *Records and Information Management* — Franks | ✓✓ | ✓ | ✓ | ✓ | Tertulia \$79.99: https://tertulia.com/book/records-and-information-management-third-edition-patricia-c-franks/9798892555883 |
| *DACS* — SAA | ✓✓ | ✓ | ✓✓ | — | AbeBooks \$33 used: https://www.abebooks.com/9781931666596/Describing-Archives-Content-Standard-SAA-1931666598/plp — Free PDF: https://Www2.Archivists.Org/dacs-second-edition-in-print-and-pdf |
| *Developing and Maintaining Practical Archives* — Hunter | ✓ | — | ✓✓ | — | AbeBooks \$8.83: https://www.abebooks.com/Developing-Maintaining-Practical-Archives-How-to-do-it-Manual/32536904074/bd |
| *No-Nonsense Guide to Archives* — Crockett | ✓ | — | ✓✓ | — | National Archives £65: https://shop.nationalarchives.gov.uk/collections/archives-libraries-books/products/no-nonsense-guide-to-archives |
| *Data Deduplication Approaches* — Thwel & Sinha | — | ✓✓ | ✓ | ✓ | B&N \$212.99 / \$190 eBook: https://www.barnesandnoble.com/w/data-deduplication-approaches-tin-thein-thwel/1137634239?ean=9780128236338 |
| *Best Practices for E-Discovery* — Gill | ✓ | ✓ | ✓ | ✓ | Target \$54: https://www.target.com/p/best-practices-for-e-discovery-by-nicole-marie-gill-paperback/-/A-1004681753 |
| *Cite Right* — Lipson | ✓ | — | — | ✓✓ | Amazon \$14.27: https://www.amazon.com/Cite-Right-Third-Styles-MLA-Professions/dp/022643110X |
| *Bluebook* 22nd | ✓✓ | — | — | ✓ | Lawbook Exchange \$49: https://www.lawbookexchange.com/pages/books/83328/harvard-law-review-association/the-bluebook-22nd-edition-a-uniform-system-of-citation-2025 |

### 7. The universal dedup rule — works for all four

If you remember one thing from A+B+C+D:

**1. Identify by identity, not by name.**
- A: OCLC, not title
- B: Hash + Rights, not filename
- C: Provenance, not title
- D: DOI, not filename

**2. Merge metadata, don’t erase it.**
- Keep source ID, source OCLC, source DOI, source path in a cross-ref field.
- The merge log *is* the dedup.

**3. Quarantine, don’t delete — except in A, where merge is the quarantine.**
- B: 30 days
- C: Suppress forever, never delete
- D: 30 days + Zotero trash
- A: Alma merge history + WorldCat log

**4. One master, many pointers.**
- A: One bib, many holdings
- B: One file, many collections
- C: One fonds, many versions
- D: One paper, many collections

### 8. Which style should you use when?

| Situation | Use style |
| --- | --- |
| You have 2 bibs for same book, patrons confused | **A** |
| You have 5 copies of same photo, storage exploding | **B** |
| You have draft + final + copy, donor says “keep all” | **C** |
| You have preprint + published, Zotero shows 2 entries | **D** |
| You have a photo *in* an archive *in* a catalog | **A + B + C** — catalog the photo (A), dedup the file (B), preserve provenance (C) |
| You have a PDF *of* an archive *for* a paper | **C + D** — archive the original (C), cite the published version (D) |
| You have everything | **A + B + C + D** — that’s the full content library |
