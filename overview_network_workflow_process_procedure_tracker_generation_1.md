A **generalized tracker generation logic** — give it any process, procedure, or workflow, and it will generate a tracker for it.

You can use this for dedup, for cataloging, for digitization, for onboarding, for grant reporting, for anything.

### The Core Idea

**Every workflow = Stages + Gates + Owners + Evidence + Time**

**Every tracker = One row per item, one column per stage, one status per item, one owner per stage.**

If you can write the workflow as stages, you can generate the tracker. If you can’t write it as stages, you don’t have a workflow yet — you have a wish.

---

## The 7-Step Generation Procedure

### Step 1 — Name the Item

**Question:** What is *one* thing moving through this workflow?

**Examples:**
- Dedup: One candidate duplicate set
- Cataloging: One bib record
- Digitization: One box / one item
- Onboarding: One new hire
- Grant: One application
- Cooking: One recipe batch

**Tracker rule:** One row = One item. Never put 2 items in 1 row. Never put 1 item in 2 rows.

**Fill in:**

```
Item = ________________
Item ID format = [PREFIX]-[YYYY-MM]-[BATCH]-[###]
Example: DEDUP-2026-12-B3-001
```

### Step 2 — List the Stages (in order)

**Question:** What are the stages, in order, from start to finish? No branches yet — just the happy path.

**Rule:** 5-9 stages. If you have <5, you’re missing checks. If you have >9, split the workflow.

**Template:**

```
0. INTAKE — Item enters system
1. IDENTIFY — Classify / assign
2. DECIDE — Run decision / diamond / gate
3. REVIEW — Human check
4. DO — Do the work / merge / create / process
5. RECORD — Cross-ref / log / document
6. HOLD — Quarantine / wait / approval / drying / review period
7. VERIFY — Check in real system
8. CLOSED — Done, logged, archived
```

**For any workflow, rename the stages but keep the *function*:**
- INTAKE = “It arrived”
- IDENTIFY = “We know what it is”
- DECIDE = “We know what to do”
- REVIEW = “Someone else checked”
- DO = “We did it”
- RECORD = “We wrote it down”
- HOLD = “We wait before it’s final”
- VERIFY = “We checked it worked”
- CLOSED = “It’s done”

**Fill in:**

```
Stage 0: ________________
Stage 1: ________________
Stage 2: ________________
Stage 3: ________________
Stage 4: ________________
Stage 5: ________________
Stage 6: ________________
Stage 7: ________________
Stage 8: ________________
```

### Step 3 — Add the Gates (Diamonds)

**Question:** At which stages can an item *stop* or *go back*? Those are gates.

**Every gate needs:**
- A question — Yes / No
- A PASS path — where it goes if Yes
- A STOP / BACK path — where it goes if No
- Evidence — what you check to answer

**Template for each gate:**

```
Gate at Stage [__]: [Question?]
  PASS → Go to Stage [__]
  STOP → Go to STOPPED + Log reason: [__________]
  BACK → Go to Stage [__] + Reason: [__________]
  Evidence needed: [__________]
```

**Dedup example:**

```
Gate at Stage 2 (DIAMOND): Same OCLC + Same manifestation?
  PASS → Review
  STOP → STOPPED — Different edition, FRBR-group only
  Evidence: 245 / 250 / 264 / 300
```

**General examples:**
- Cataloging: `Gate: Is it PCC / complete? PASS → Publish, STOP → Send back for enrichment`
- Digitization: `Gate: Is scan quality >= 300dpi + no skew? PASS → OCR, BACK → Rescan`
- Onboarding: `Gate: Background check passed? PASS → Start, STOP → On-hold / Escalate`
- Grant: `Gate: Meets eligibility? PASS → Review, STOP → Reject + Notify`

**Fill in — list all gates:**

```
Gate 1: ________________
Gate 2: ________________
Gate 3: ________________
```

### Step 4 — Add Branches (Routes)

**Question:** Does the workflow split by *type*? If yes, each type gets a route.

**Rule:** Branch = Different *decision logic*, not different *people*. If two types use the same diamonds, they’re one branch. If they use different diamonds, they’re different branches.

**Template:**

```
Branch A: [Name] — When to use: [__________] — Diamonds: [__________]
Branch B: [Name] — When to use: [__________] — Diamonds: [__________]
Branch C: [Name] — When to use: [__________] — Diamonds: [__________]
Branch D: [Name] — When to use: [__________] — Diamonds: [__________]
```

**Dedup example:**

```
Branch A: Catalog — When: Bib record — Diamonds: OCLC + Manifestation
Branch B: DAM — When: Photo / Asset — Diamonds: Hash + Rights
Branch C: Archives — When: Fonds item — Diamonds: Provenance + Version
Branch D: Research — When: Paper — Diamonds: DOI + Version
```

**General example — Digitization:**

```
Branch A: Books — Diamonds: Copyright + Condition
Branch B: Photos — Diamonds: Format + Rights
Branch C: AV — Diamonds: Format + Playback risk
```

### Step 5 — Assign Owners + SLAs per Stage

**Question:** Who owns *each stage*, and how long should it take?

**Rule:** One owner per stage per item. Not “team” — a name. If you can’t name a person, the stage will stall.

**Template:**

| Stage | Owner Role | SLA (days) | Evidence to move to next stage |
| --- | --- | --- | --- |
| 0 INTAKE |  | 1 | Item ID assigned, logged |
| 1 IDENTIFY |  | 1 | Branch assigned, Source + Target IDs |
| 2 DECIDE |  | 2 | Gate answer + evidence |
| 3 REVIEW |  | 2 | Reviewer initials + date |
| 4 DO |  | 3 | Work done, system updated |
| 5 RECORD |  | 1 | Cross-ref / log text written |
| 6 HOLD |  | 30 / 0 / 7 | Hold start + Delete-after / Release date |
| 7 VERIFY |  | 2 | Verified in real system, by different person if possible |
| 8 CLOSED |  | 1 | Log complete, batch summary updated |

**Fill in for your workflow.**

### Step 6 — Define Statuses (from Stages + Gates)

**Don’t invent statuses. Derive them from stages + gates.**

**General status set — works for *any* workflow:**

| Status | Meaning |
| --- | --- |
| **NEW** | In INTAKE, not yet classified |
| **[STAGE NAME]** | In that stage — e.g., IDENTIFY, DECIDE, REVIEW, DO, RECORD, HOLD, VERIFY |
| **CLOSED** | In CLOSED, verified |
| **STOPPED** | Gate = STOP, do not proceed, logged |
| **BACK** | Failed verification, sent back |
| **ON-HOLD** | Waiting on someone / something |
| **CANCELLED** | Item withdrawn, not a duplicate / not eligible / abandoned |

**Rule:** Status = Current Stage, except for STOPPED / BACK / ON-HOLD / CANCELLED, which are *exception* statuses.

### Step 7 — Build the Tracker Tables

Now you generate the tracker — same structure every time, just rename the columns.

#### 7A — Master Item Tracker (the core)

| Item ID | Item Name / Title | Branch / Type | Current Stage / Status | Stage Started | Owner | Next Action | Due | Blocker |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |  |  |  |

**Generation logic:**
- Item ID = from Step 1
- Branch = from Step 4
- Current Stage = from Step 2 + Step 6
- Stage Started = date entered stage
- Owner = from Step 5
- Next Action = verb + object for *this* stage
- Due = Stage Started + SLA from Step 5
- Blocker = what’s stopping it

#### 7B — Per-Item Stage Checklist (the route map)

For each item, generate a checklist from Stages + Gates + Branches.

```
Item: __________  Branch: ☐ A ☐ B ☐ C ☐ D
☐ 0 INTAKE — Date: ______ Found in: ______
☐ 1 IDENTIFY — Branch: ______ Source: ______ Target: ______
☐ 2 DECIDE — Gate 1: ______ ☐ PASS ☐ STOP  Gate 2: ______ ☐ PASS ☐ STOP
☐ 3 REVIEW — Reviewer: ______ Date: ______ ☐ Approve ☐ Reject
☐ 4 DO — Done: ______ System updated? ☐
☐ 5 RECORD — Cross-ref / Log: ________________________________
☐ 6 HOLD — Path: ______ Start: ______ Release / Delete-after: ______
☐ 7 VERIFY — System: ______ Verified by: ______ Date: ______
☐ 8 CLOSED — Date: ______ Log complete? ☐
If STOPPED: Reason: ________________  If BACK: Back to: ______ Reason: ______
```

#### 7C — Kanban / Board

Columns = Stages + STOPPED + BACK + ON-HOLD. Move card, don’t copy.

```
NEW | IDENTIFY | DECIDE | REVIEW | DO | RECORD | HOLD | VERIFY | CLOSED | STOPPED
```

#### 7D — Quarantine / Hold Tracker (if your workflow has a HOLD stage)

| Item ID | Hold Path / Location | Hold Started | Release / Delete-After | Days Left | Restore? | Released? |
| --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |  |

If your workflow has *no* HOLD stage, skip 7D — don’t add a table you won’t use.

#### 7E — Batch Tracker (20-item batch)

| # | Item ID | Branch | Stage Now | Owner | Next Action | Due | Days in Stage | Blocker |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1-20 |  |  |  |  |  |  |  |  |

#### 7F — Stage Timer (bottleneck finder)

| Stage | # In Stage | Oldest In Stage | Avg Days | Bottleneck? |
| --- | --- | --- | --- | --- |
|  |  |  |  |  |

---

## The Generation Algorithm — in pseudocode you can copy

Use this to generate a tracker for *any* new workflow in 10 minutes:

```
1. NAME item → 1 row per item
2. LIST stages in order → 5-9 stages, happy path
3. ADD gates → At each DECIDE / REVIEW stage, write:
     Question? → PASS → Next, STOP → Stopped, BACK → Earlier
4. ADD branches → If decision logic differs by type, split branch
5. ASSIGN owner + SLA per stage → 1 owner, 1 SLA, 1 evidence per stage
6. DERIVE statuses → Status = Stage, + STOPPED / BACK / ON-HOLD / CANCELLED
7. BUILD tables:
     - Master Tracker (all items)
     - Per-Item Checklist (1 per item)
     - Kanban (columns = stages)
     - Hold Tracker (if HOLD exists)
     - Batch Tracker (20 per batch)
     - Stage Timer (weekly)
8. TEST with 3 items → 1 happy path, 1 STOP, 1 BACK
     If you can't track those 3, your stages are wrong — go back to Step 2
9. RUN batch of 20 → After 20, review Stage Timer, fix bottleneck, repeat
```

---

## Worked Example — Generate a Tracker for a *Different* Workflow

**Workflow:** Digitization — Books

**Step 1 — Item:** One book / one volume. ID: `DIG-2026-12-B1-001`
**Step 2 — Stages:**
0 INTAKE — Book pulled from shelf
1 IDENTIFY — Branch: Book / Photo / AV
2 DECIDE — Copyright? Condition?
3 REVIEW — Supervisor check
4 DO — Scan
5 RECORD — Metadata + OCR + file naming
6 HOLD — QC hold 7 days
7 VERIFY — Check in digital library
8 CLOSED — Shelved / archived

**Step 3 — Gates:**
- Gate at DECIDE: Copyright cleared? PASS → Scan, STOP → Do not scan, log rights
- Gate at VERIFY: Scan quality >=300dpi + no skew? PASS → Close, BACK → Rescan

**Step 4 — Branches:**
- A: Books — Diamonds: Copyright + Condition
- B: Photos — Diamonds: Format + Rights
- C: AV — Diamonds: Format + Playback risk

**Step 5 — Owners + SLA:**
- INTAKE: Shelver, 1d
- IDENTIFY: Cataloger, 1d
- DECIDE: Rights, 2d
- REVIEW: Supervisor, 2d
- DO: Scanner, 3d
- RECORD: Metadata, 1d
- HOLD: QC, 7d
- VERIFY: Digital librarian, 2d

**Step 6-7 — Tracker:** Use Master Tracker + Per-Item Checklist + Kanban from above, rename stages to Digitization stages. Done — same tracker, different workflow.

---

## The 10 Rules for *Any* Tracker

1. **One row = One item.** Never 2 items in 1 row.
2. **One status = One stage.** If it’s in REVIEW, it’s not in DO.
3. **One owner per stage.** Not “team” — a name.
4. **One evidence per stage move.** To leave a stage, you must show evidence — a log, a cross-ref, a check, a file.
5. **Gates are explicit.** Write the question, PASS path, STOP path, BACK path. No hidden gates.
6. **STOP is a valid outcome.** STOPPED + logged is better than merged + wrong.
7. **BACK is not failure.** BACK means verification caught an error — that’s the system working.
8. **HOLD needs a date.** HOLD without a Release / Delete-After date = lost forever.
9. **VERIFY by a different person if possible.** Merger should not verify their own merge.
10. **CLOSED needs a log.** If it’s not logged, it didn’t happen.

---

## Fill-in Blank — Generate *Your* Next Tracker in 10 Minutes

Copy this, fill it, and you have a tracker for any workflow:

```
WORKFLOW NAME: ________________
ITEM = ________________
ITEM ID FORMAT = ________________

STAGES:
0. ________________
1. ________________
2. ________________
3. ________________
4. ________________
5. ________________
6. ________________
7. ________________
8. ________________

BRANCHES:
A: ________________ — Diamonds: ________________
B: ________________ — Diamonds: ________________
C: ________________ — Diamonds: ________________

GATES:
Gate 1 at Stage __: ________________ → PASS → __, STOP → __, BACK → __
Gate 2 at Stage __: ________________ → PASS → __, STOP → __, BACK → __

OWNERS + SLA:
Stage 0: _______, ___ days, Evidence: _______
Stage 1: _______, ___ days, Evidence: _______
Stage 2: _______, ___ days, Evidence: _______
Stage 3: _______, ___ days, Evidence: _______
Stage 4: _______, ___ days, Evidence: _______
Stage 5: _______, ___ days, Evidence: _______
Stage 6: _______, ___ days, Evidence: _______
Stage 7: _______, ___ days, Evidence: _______

TRACKER TABLES TO BUILD:
☐ Master Item Tracker
☐ Per-Item Checklist
☐ Kanban
☐ Hold Tracker (if HOLD exists)
☐ Batch Tracker (20 per batch)
☐ Stage Timer (weekly)

TEST: 1 Happy Path + 1 STOP + 1 BACK — Can you track all 3? ☐ Yes ☐ No → Fix stages
```
