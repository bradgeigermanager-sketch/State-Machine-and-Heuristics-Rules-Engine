A **fully domain-agnostic**. No catalog, no photos, no archives, no papers. Just *Item*, *Process*, *Stage*, *Gate*, *Tracker*.

You can drop any process into this and get a tracker out.

---

## 1. The Core Definition

**A process = a sequence of stages that transforms an item from entry to completion.**

**A tracker = a system that shows, for every item, which stage it is in, who owns that stage, what evidence is needed to leave it, and what happens if it fails a gate.**

That’s it. Everything else is renaming.

### The 5 primitives

| Primitive | Definition | Example in abstract terms |
| --- | --- | --- |
| **Item** | One unit moving through the process | One unit — never two in one row |
| **Stage** | One step in the sequence | One step — in order, no skipping |
| **Gate** | A decision point with Yes / No outcomes | One question, two or more paths |
| **Branch** | A variant of the process with different logic | A split — same stages, different gates |
| **Evidence** | Proof that a stage is complete | What you must show to move on |

If you can name these five, you can generate a tracker. If you can’t, you don’t have a process yet.

---

## 2. The Generation Procedure — 7 Steps, No Domain

### Step 1 — Define the Item

**Ask:** What is *one* thing moving through this process?

**Rules:**
- One row = One item
- One item = One ID
- ID must be unique, stable, and never reused

**Fill in:**

```
Item = ________________________
Item ID format = [________] - [________] - [________]
Example format: PREFIX - DATE - SEQUENCE
```

**Test:** Can you point to one item and say “this is one, not two”? If not, split it.

---

### Step 2 — List the Stages

**Ask:** What are the stages, in order, from entry to completion, on the happy path?

**Rules:**
- 5 to 9 stages
- In order
- No branches yet — branches come in Step 4
- Each stage has *one* function, *one* verb

**The universal stage functions — use these as a starting point, rename the labels to fit your process:**

| # | Function | What it means | Verb to use |
| --- | --- | --- | --- |
| 0 | **Entry** | Item enters the system | Receive / Capture / Register |
| 1 | **Classify** | Know what kind of item it is | Classify / Assign / Triage |
| 2 | **Decide** | Know what to do with it | Decide / Evaluate / Assess |
| 3 | **Check** | A second look before action | Review / Approve / Verify (pre) |
| 4 | **Act** | Do the core work | Do / Process / Execute / Create |
| 5 | **Record** | Write down what was done | Record / Log / Document |
| 6 | **Hold** | Wait before it becomes final | Hold / Wait / Quarantine / Cure |
| 7 | **Confirm** | Check that it worked in the real system | Confirm / Verify (post) / Audit |
| 8 | **Close** | Done, archived, logged | Close / Complete / Archive |

**Fill in — rename the labels, keep the functions:**

```
Stage 0 — Entry:    ________________________
Stage 1 — Classify: ________________________
Stage 2 — Decide:   ________________________
Stage 3 — Check:    ________________________
Stage 4 — Act:      ________________________
Stage 5 — Record:   ________________________
Stage 6 — Hold:     ________________________  (delete if no hold needed)
Stage 7 — Confirm:  ________________________
Stage 8 — Close:    ________________________
```

**Test:** Can an item be in only *one* stage at a time? If yes, your stages are correct. If it can be in two, split or merge stages.

---

### Step 3 — Add Gates

**Ask:** At which stages can an item stop, go back, or split?

**A gate =**
- One question
- One PASS path
- One STOP / BACK / ALTERNATE path
- Evidence required to answer

**Template for every gate:**

```
Gate at Stage [__]: [Question?]
  Evidence to answer: [What do you check?]
  PASS → Go to Stage [__]
  FAIL → Go to [STOPPED / BACK to Stage __ / Branch __]
  Alternate → Go to [__________]
```

**Fill in — list every gate:**

```
Gate 1:
  At Stage: ___
  Question: ________________________ ?
  Evidence: ________________________
  PASS → Stage ___
  FAIL → ________________________

Gate 2:
  At Stage: ___
  Question: ________________________ ?
  Evidence: ________________________
  PASS → Stage ___
  FAIL → ________________________

Gate 3:
  At Stage: ___
  Question: ________________________ ?
  Evidence: ________________________
  PASS → Stage ___
  FAIL → ________________________
```

**Rules:**
- At least one gate at Decide (Stage 2) — otherwise you have no decision
- At least one gate at Confirm (Stage 7) — otherwise you have no verification
- A gate with no FAIL path is not a gate — it’s a step

---

### Step 4 — Add Branches

**Ask:** Does the process split by *type* of item?

**Branch rule:** Branch = Different *decision logic*, not different *people* or *speed*.
- If two types use the same gates, they are one branch.
- If they use different gates, they are different branches.

**Fill in:**

```
Branch A:
  Name: ________________________
  When to use: Item is / has ________________________
  Gates: ________________________

Branch B:
  Name: ________________________
  When to use: Item is / has ________________________
  Gates: ________________________

Branch C:
  Name: ________________________
  When to use: Item is / has ________________________
  Gates: ________________________

Branch D:
  Name: ________________________
  When to use: Item is / has ________________________
  Gates: ________________________
```

**Test:** If you delete Branch B, would Branch A still work for B-items? If yes, you don’t need Branch B.

---

### Step 5 — Assign Owner + Time + Evidence per Stage

**Ask:** For each stage, who owns it, how long should it take, and what evidence moves it forward?

**Rules:**
- One owner per stage per item — a role, not “team”
- One time limit per stage — in days / hours, not “ASAP”
- One evidence per stage — what you must show to leave

**Fill in:**

| Stage | Owner (Role) | Time Limit | Evidence to Leave Stage |
| --- | --- | --- | --- |
| 0 Entry |  |  | Item ID assigned + logged |
| 1 Classify |  |  | Branch assigned + Source / Target identified |
| 2 Decide |  |  | Gate answer + evidence recorded |
| 3 Check |  |  | Checker name + date + approve / reject |
| 4 Act |  |  | Work done + system updated |
| 5 Record |  |  | Record / log text written |
| 6 Hold |  |  | Hold start + release date set |
| 7 Confirm |  |  | Confirmation in real system + confirmer name |
| 8 Close |  |  | Log complete + batch summary updated |

**Test:** If Owner is blank, the stage will stall. If Time Limit is blank, it will stall forever. If Evidence is blank, people will skip the stage.

---

### Step 6 — Derive Statuses

**Do not invent statuses. Derive them from stages + gates.**

**Universal status set:**

| Status | Meaning | Derived from |
| --- | --- | --- |
| **NEW** | In Entry, not yet classified | Stage 0 |
| **[STAGE NAME]** | In that stage | Stages 1-7 — e.g., CLASSIFY, DECIDE, CHECK, ACT, RECORD, HOLD, CONFIRM |
| **CLOSED** | In Close, confirmed | Stage 8 |
| **STOPPED** | Gate = FAIL, do not proceed | Gate FAIL path |
| **BACK** | Failed Confirm, sent back | Gate at Confirm |
| **ON-HOLD** | Waiting on external input | Any stage + blocker |
| **CANCELLED** | Item withdrawn, abandoned | Any stage + cancellation |

**Rule:** Status = Current Stage, except STOPPED / BACK / ON-HOLD / CANCELLED, which are exception statuses.

---

### Step 7 — Build the Tracker Tables

Now generate the tables. Same structure every time — only labels change.

#### 7A — Master Item Tracker

**One row per item. This is the core tracker.**

| Item ID | Item Name | Branch | Current Stage / Status | Stage Started | Owner | Next Action | Due | Blocker |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |  |  |  |

**Column generation logic:**
- Item ID — from Step 1
- Branch — from Step 4
- Current Stage / Status — from Step 2 + Step 6 — *only one*
- Stage Started — date entered stage
- Owner — from Step 5 for *this* stage
- Next Action — verb + object for *this* stage
- Due — Stage Started + Time Limit from Step 5
- Blocker — what is stopping it, or blank

#### 7B — Per-Item Stage Checklist

**One checklist per item. This is the route map.**

```
Item ID: __________
Item Name: ________________________
Branch: ☐ A  ☐ B  ☐ C  ☐ D

☐ 0 ENTRY    Date: ______  Source: ________________
☐ 1 CLASSIFY Branch: ______  Source ID: ______  Target ID: ______
☐ 2 DECIDE   Gate 1: ______ ☐ PASS ☐ FAIL  Gate 2: ______ ☐ PASS ☐ FAIL
☐ 3 CHECK    Checker: ______  Date: ______  ☐ Approve ☐ Reject
☐ 4 ACT      Done: ______  System updated? ☐ Yes
☐ 5 RECORD   Record text: ________________________________
☐ 6 HOLD     Location: ______  Start: ______  Release: ______
☐ 7 CONFIRM  System: ______  Confirmer: ______  Date: ______
☐ 8 CLOSE    Date: ______  Log complete? ☐ Yes

If STOPPED: Reason: ________________________
If BACK: Back to Stage: ______  Reason: ________________________
If ON-HOLD: Waiting on: ________________________
```

#### 7C — Board / Kanban

**Columns = Stages + Exception statuses. Move the card, don’t copy it.**

```
NEW | ENTRY | CLASSIFY | DECIDE | CHECK | ACT | RECORD | HOLD | CONFIRM | CLOSED | STOPPED | BACK | ON-HOLD
```

#### 7D — Hold Tracker (only if you have a Hold stage)

| Item ID | Hold Location | Hold Started | Release Date | Days Left | Restore / Release? | Released? |
| --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |  |

**Rule:** Hold without a Release Date = lost. Never create a Hold without a Release Date.

#### 7E — Batch Tracker

**Batch = a fixed number of items worked together. Recommended: 20.**

| # | Item ID | Branch | Stage Now | Owner | Next Action | Due | Days in Stage | Blocker |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 |  |  |  |  |  |  |  |  |
| 2 |  |  |  |  |  |  |  |  |
| ... |  |  |  |  |  |  |  |  |
| 20 |  |  |  |  |  |  |  |  |

**Days in Stage =** Today − Stage Started. If > Time Limit and Status ≠ HOLD / CLOSED, it is stuck.

#### 7F — Stage Timer (weekly bottleneck check)

| Stage | # Items in Stage | Oldest Item in Stage | Avg Days in Stage | Bottleneck? |
| --- | --- | --- | --- | --- |
|  |  |  |  |  |

**Use:** If one stage always has the highest Avg Days, fix that stage, not the whole process.

---

## 3. The Generation Algorithm — Copy This

```
1. NAME Item → 1 row = 1 item, 1 ID, never reused
2. LIST Stages → 5-9 stages, in order, happy path, 1 verb per stage
3. ADD Gates → At Decide + Confirm at minimum
     For each gate: Question? Evidence? PASS → ? FAIL → ?
4. ADD Branches → If decision logic differs by type, split branch
5. ASSIGN Owner + Time + Evidence per stage → 1 owner, 1 limit, 1 evidence
6. DERIVE Statuses → Status = Stage, + STOPPED / BACK / ON-HOLD / CANCELLED
7. BUILD Tables → Master + Per-Item + Board + Hold (if needed) + Batch + Timer
8. TEST with 3 items → 1 PASS path, 1 STOP path, 1 BACK path
     If you cannot track all 3, your stages are wrong — return to Step 2
9. RUN batch of 20 → After 20, review Stage Timer, fix bottleneck, repeat
```

---

## 4. The 10 Universal Rules

1. **One row = One item.** Never two items in one row.
2. **One status = One stage.** If it is in CHECK, it is not in ACT.
3. **One owner per stage.** Not “team” — a role / name.
4. **One evidence per stage move.** To leave a stage, show evidence.
5. **Gates are explicit.** Write question, PASS, FAIL, evidence. No hidden gates.
6. **STOP is valid.** STOPPED + logged is better than wrong + unlogged.
7. **BACK is not failure.** BACK means Confirm caught an error — the system worked.
8. **HOLD needs a release date.** HOLD without a date = lost.
9. **CONFIRM by a different person if possible.** Doer should not confirm own work.
10. **CLOSED needs a log.** If it is not logged, it did not happen.

---

## 5. Fill-in Blank — Generate Any Tracker in 10 Minutes

Copy this, fill it, and you have a tracker for any process:

```
PROCESS NAME: ________________________
ITEM = ________________________
ITEM ID FORMAT = ________________________

STAGES:
0 Entry:    ________________________
1 Classify: ________________________
2 Decide:   ________________________
3 Check:    ________________________
4 Act:      ________________________
5 Record:   ________________________
6 Hold:     ________________________  (or N/A)
7 Confirm:  ________________________
8 Close:    ________________________

BRANCHES:
A: ________________ — Gates: ________________
B: ________________ — Gates: ________________
C: ________________ — Gates: ________________

GATES:
Gate 1 at Stage __: ________________ ? → PASS → __, FAIL → __, Evidence: __
Gate 2 at Stage __: ________________ ? → PASS → __, FAIL → __, Evidence: __

OWNERS + TIME + EVIDENCE:
Stage 0: _______, ___ days, Evidence: _______
Stage 1: _______, ___ days, Evidence: _______
Stage 2: _______, ___ days, Evidence: _______
Stage 3: _______, ___ days, Evidence: _______
Stage 4: _______, ___ days, Evidence: _______
Stage 5: _______, ___ days, Evidence: _______
Stage 6: _______, ___ days, Evidence: _______
Stage 7: _______, ___ days, Evidence: _______

TABLES TO BUILD:
☐ Master Item Tracker
☐ Per-Item Checklist
☐ Board / Kanban
☐ Hold Tracker (if Hold exists)
☐ Batch Tracker (20 per batch)
☐ Stage Timer (weekly)

TEST: 1 PASS + 1 STOP + 1 BACK — Can you track all 3? ☐ Yes ☐ No → Fix stages
```
