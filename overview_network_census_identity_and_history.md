This is the crucial twist: **the census is very good at recording *claimed* identity, and very bad — by design — at *verifying* it.**

That creates three different meanings of “identity” that get confused all the time:

1. **Statistical identity** — what the census counts
2. **Legal identity** — what the state will accept as proof
3. **Genealogical / provenance identity** — can you prove this record is the *same person* as that record?

The census was built for #1. People try to use it for #2 and #3, and that is where the problems start.

## 1. Census identity = self-identification, not verification

For race, Hispanic origin, and ancestry, the modern rule is self-report.

The U.S. Census Bureau asks about race and ethnicity “relying on respondents to self-report their identity.” For American Indian / Alaska Native specifically:

> An individual’s response to the 2020 Census race question is based upon self-identification.

> Checking the box to indicate that you are American Indian or Alaska Native is a matter of self-identification. No proof is required, and you don’t have to be enrolled to count.

> No one will ask you to show a tribal enrollment card or a Certificate of Degree of Indian Blood (CDIB).

The same principle applies to ancestry:

- No documents are requested
- No DNA test is requested
- No proof of birthplace, citizenship, or parentage is requested
- A household member can answer for everyone else — **proxy reporting**

Under OMB Statistical Policy Directive No. 15, agencies “must collect race and ethnicity through self-report whenever possible,” with proxy reporting and record matching allowed only as fallbacks.

**Translation:** A census answer is evidence of *how someone identified at that moment, to that enumerator / form*, not proof that the identity is legally true.

That is intentional. If the census required proof, response rates would collapse, especially for immigrants, mixed families, and people with precarious status.

### Historical shift

- **Before 1960:** Often the *enumerator* assigned race by observation.
- **1960 onward:** Respondent self-identification became the norm. “Starting in 1960, respondents could choose the racial categories that describe them.”
- **1980 onward:** Race *and* ancestry both self-identified.

So a family can legitimately change race / ancestry answers across censuses — not because they lied, but because categories changed, the respondent changed, or their own identification changed.

## 2. Identity verification: what the census does NOT do

The decennial census does **not**:

- Check a passport, birth certificate, tribal enrollment, or naturalization paper
- Verify place of birth against another database at the door
- Verify citizenship status at the door
- Check DNA
- Assign a permanent personal ID number to the public record

That is why census ancestry ≠ legal ancestry. It cannot be used alone to prove:

- Tribal enrollment
- Citizenship / naturalization
- Right to inherit
- Eligibility for benefits
- Country of birth for a passport

For those, you need **vital / legal records**: birth certificate, naturalization certificate, court order, tribal enrollment record, etc.

### What *has* changed behind the scenes: statistical linkage

Modern Census Bureau research does link census / survey records to administrative records, but for statistics, not for public verification.

Its Person Identification Validation System (PVS):

> Assigns unique person identifiers to federal, commercial, census, and survey data to facilitate linkages across and within files.

> The PVS matches incoming files to reference files created with data from the Social Security Administration (SSA) Numerical Identification file...

And:

> A data linkage team replaces sensitive PII with a unique key that can be used to link the records to other databases held at Census. The probabilistic linkage process relies on variables such as name, address, date of birth, and Social Security Number.

That key is called a Protected Identification Key (PIK). It lets researchers study return migration, earnings, mortality, etc. across datasets — but it is **not printed on your census form, not given to you, and not a public identity credential.**

In other words: the Census Bureau can *probabilistically* link you across files for research. It does not *verify* your census identity to you or to anyone else.

## 3. Identity provenance: proving “same person across time”

This is the genealogist / historian’s version of provenance: **Can I prove Record A (1880) = Record B (1900) = Record C (naturalization) = the same human?**

That is a chain-of-evidence problem, not a single-record problem.

### Why census identity drifts

**a) Name drift**
The National Archives warns:

> Names may be spelled differently than you expect. The enumerator may have written the name down according to his or her idea of how the name was spelled. The enumerator may not have asked how the name was spelled, and the family member answering the questions may not have been able to spell their own name.

Plus:

- Müller → Muller / Mueller / Miller
- Hoffmann → Hofman / Hoffman
- Giovanni → John, Giuseppe → Joseph
- Anglicization: Padrig → Patrick, etc.
- Abbreviations: Thos. for Thomas, Wm. for William, initials only
- **Soundex** was invented precisely because census names were sound-based, not spelling-based.

A surname “can appear with 5 or 6 different spellings across 2 or 3 generations of records, and usually nobody set out to change it.”

Formal legal name changes *did* happen, but usually later: “starting in 1906, naturalization courts recorded name changes made at the time of citizenship.” Before that, most “changes” were just drift.

**b) Age / birthplace drift**
- Age may shift ±3-5 years between censuses
- Birthplace may change from “Germany” to “Prussia” to “Bavaria” to “Poland” — same village, different empire / border
- Mother tongue may be reported differently
- Year of immigration may shift

**c) Household / proxy drift**
A census was often answered by “a neighbor, landlord, employer, adult child, or whoever happened to answer the door.” That person may misremember a spouse’s birthplace, age, or ancestry.

**d) Category drift**
Race categories, Hispanic-origin categories, and ancestry coding change every decade. A person counted as “Mulatto” in 1910, “Negro” in 1920, “Black” in 1970, and “Black + White” in 2020 may be the same person.

### How to build identity provenance

Don’t rely on one field. Build a **fingerprint** from stable + semi-stable fields:

| Strong identifiers | Weaker / supporting |
| --- | --- |
| Full name + variants (Soundex) | Ancestry answer alone |
| Date / approximate year of birth | Age alone |
| Place of birth + parents’ place of birth | Race alone |
| Spouse + children’s names / birthplaces | Occupation alone |
| Address / enumeration district + neighbors | Language alone |
| Year of entry + naturalization year | Citizenship alone |

Rule of thumb used by genealogists and record-linkage researchers:

**2 strong matches + 1 contextual match (neighbors, spouse, children) = probable same person**
**1 field alone = not enough**

Example:
- 1900: Johan Müller, b. ∼1865 Bavaria, wife Anna, children born NY 1892, PA 1895
- 1910: John Miller, b. ∼1866 Germany, wife Annie, children born NY, PA, same ages
- Same street, same neighbors → **same person**, despite name, birthplace label, and age all shifting slightly.

## 4. Putting it all together: census → immigration → identity

| Layer | Census question | Identity type | Verified? |
| --- | --- | --- | --- |
| **Ancestry** | Ethnic origin | Self-identified heritage | No |
| **Race / Hispanic origin** | Race / origin | Self-identified social identity | No |
| **Place of birth** | State / country born | Claimed provenance | No at collection |
| **Citizenship** | Citizen / naturalized / alien | Claimed legal status | No at collection |
| **Year of entry** | When came to stay | Claimed migration history | No |
| **Name / age / household** | Who lives here | Record-linkage identity | Probabilistic, behind the scenes via PIK |
| **Naturalization record** | Court record | Legal identity change | **Yes — court document** |
| **Birth / death certificate** | Vital record | Legal identity | **Yes — state document** |
| **Tribal enrollment** | Tribal record | Legal / political identity | **Yes — tribal record** |

That table is the whole story:

- **Census = identity as claimed**
- **Legal records = identity as adjudicated**
- **Provenance = the chain linking claimed identity across records over time**

## 5. Modern implication: identity provenance is now a data problem

Today, identity provenance also means: **Where did this identity claim come from, and what was it linked to?**

- A census answer → linked via PIK to SSA, IRS, etc. for research
- A DNA test → linked to reference populations, not to census categories
- A self-reported ancestry on a form → copied into genealogical trees, then copied again, becoming “fact” without provenance

That last one is the biggest trap in modern genealogy: **a census ancestry answer with no source chain gets treated as verified provenance after two generations of copying.**

Good practice: always keep the provenance with the claim:

> “German ancestry — claimed by John Miller himself in 1910 ACS / census, age 44, living in Sheridan County, WY. Birthplace listed as Germany, parents’ birthplace Germany. Corroborated by 1906 naturalization: Johann Müller, born Bavaria, arrived 1892.”

Now you have identity, verification status, *and* provenance.
