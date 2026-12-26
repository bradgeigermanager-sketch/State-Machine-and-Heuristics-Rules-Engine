```python
#!/usr/bin/env python3
"""
Search Query Constructor
Builds every version of:
  "Which [stage] have originated from actions regarding planet Earth
   or any person associated with it?"

Usage:
  python query_constructor.py
  -> writes query_constructor.csv in the same folder
  -> prints all queries to terminal
"""

import csv
from dataclasses import dataclass
from itertools import product

# [STRIPPED 66 bytes]
# 1. INPUTS - edit these to change what gets generated
# [STRIPPED 66 bytes]

SUBJECTS = ["individuals", "charges", "prosecutions", "lawsuits"]

STAGES = [
    "arrested",
    "charged",
    "indicted",
    "prosecuted",
    "convicted",
    "sentenced",
    "acquitted",
    "exonerated",
    "sued",
]

TARGETS = [
    "planet Earth",
    "Earth",
    "planet Earth or any person associated with it",
    "planet Earth or anyone on it",
    "Earth or any human",
    "Earth or anybody",
    "Earth or any person",
]

SCOPES = ["which", "list", "everyone_ever", "quoted"]

# [STRIPPED 66 bytes]
# 2. MAPPINGS - how each stage turns into words
# [STRIPPED 66 bytes]

# stage -> noun form used in "which ... have originated"
STAGE_NOUN = {
    "arrested": "arrests",
    "charged": "individuals have been charged",
    "indicted": "indictments",
    "prosecuted": "prosecutions",
    "convicted": "convictions",
    "sentenced": "sentences",
    "acquitted": "acquittals",
    "exonerated": "exonerations",
    "sued": "civil lawsuits",
}

# stage -> past-tense form used in "list of all people X" / "everyone ever X"
STAGE_PAST = {
    "arrested": "arrested",
    "charged": "charged with a crime",
    "indicted": "indicted",
    "prosecuted": "prosecuted for a crime",
    "convicted": "convicted of a crime",
    "sentenced": "sentenced",
    "acquitted": "acquitted of a crime",
    "exonerated": "exonerated",
    "sued": "sued",
}

# stage -> phrase used inside quotes
STAGE_QUOTED_PHRASE = {
    "arrested": "arrested",
    "charged": "charged with crimes",
    "indicted": "criminal indictments",
    "prosecuted": "criminal prosecutions",
    "convicted": "criminal convictions",
    "sentenced": "criminal sentences",
    "acquitted": "acquitted",
    "exonerated": "exonerations",
    "sued": "sued",
}

# [STRIPPED 66 bytes]
# 3. CONSTRUCTOR - one function, all rules in one place
# [STRIPPED 66 bytes]

@dataclass
class Query:
    subject: str
    stage: str
    target: str
    scope: str
    quoted: str
    generated_query: str

def build_query(subject: str, stage: str, target: str, scope: str) -> Query:
    """
    Build a single query from inputs.
    Returns a Query with quoted = yes/no and the final string.
    """

    # --- QUOTED: force exact-phrase matching ---
    if scope == "quoted":
        if "associated with" in target:
            # Special case: quote the qualifier itself
            q = f'"any person associated with" "{target.split(" or ")[0]}" crime'
        else:
            phrase = STAGE_QUOTED_PHRASE[stage]
            # Use the short target for quoted searches, e.g. "planet Earth"
            short_target = target.split(" or ")[0].strip()
            q = f'"{phrase}" "{short_target}"'
        return Query(subject, stage, target, scope, "yes", q)

    # --- WHICH: the main philosophical form ---
    if scope == "which":
        if subject == "charges":
            q = f"which criminal charges have originated from actions regarding {target}"
        elif subject == "prosecutions":
            q = f"which criminal prosecutions have originated from actions regarding {target}"
        elif subject == "lawsuits":
            q = f"which civil lawsuits have originated from actions regarding {target}"
        else:  # individuals
            if stage == "charged":
                q = f"which individuals have been charged with crimes actions regarding {target}"
            elif stage == "sued":
                q = f"which civil lawsuits have originated from actions regarding {target}"
            else:
                noun = STAGE_NOUN[stage]
                q = f"which criminal {noun} have originated from actions regarding {target}"
        return Query(subject, stage, target, scope, "no", q)

    # --- LIST: "list of all ..." ---
    if scope == "list":
        if subject == "charges":
            q = "list of all criminal charges"
        elif subject == "prosecutions":
            q = "list of all criminal prosecutions"
        elif subject == "lawsuits":
            q = "list of all civil lawsuits"
        else:  # individuals
            past = STAGE_PAST[stage]
            q = f"list of all people {past}"
        return Query(subject, stage, target, scope, "no", q)

    # --- EVERYONE EVER ---
    if scope == "everyone_ever":
        if subject == "charges":
            q = "every criminal charge ever"
        elif subject == "prosecutions":
            q = "every criminal prosecution ever"
        elif subject == "lawsuits":
            q = "everyone ever sued"
        else:
            past = STAGE_PAST[stage]
            q = f"everyone ever {past}"
        return Query(subject, stage, target, scope, "no", q)

    raise ValueError(f"Unknown scope: {scope}")

# [STRIPPED 66 bytes]
# 4. GENERATORS
# [STRIPPED 66 bytes]

def generate_all() -> list[Query]:
    """Full combinatorial matrix: subject x stage x target x scope."""
    out = []
    for subject, stage, target, scope in product(SUBJECTS, STAGES, TARGETS, SCOPES):
        # Skip nonsense combos: lawsuits only make sense with sued
        if subject == "lawsuits" and stage != "sued":
            continue
        # Skip charges/prosecutions with list/everyone_ever duplicates - keep them, they are valid
        out.append(build_query(subject, stage, target, scope))
    return out

def generate_tested_set() -> list[Query]:
    """
    Just the versions we actually ran in the experiment.
    This is the curated set from the conversation.
    """
    combos = [
        ("individuals", "arrested", "planet Earth", "list"),
        ("individuals", "arrested", "planet Earth", "everyone_ever"),
        ("individuals", "charged", "planet Earth", "which"),
        ("individuals", "charged", "planet Earth", "list"),
        ("individuals", "charged", "planet Earth", "everyone_ever"),
        ("individuals", "indicted", "planet Earth", "which"),
        ("individuals", "indicted", "planet Earth", "list"),
        ("individuals", "prosecuted", "planet Earth", "which"),
        ("individuals", "prosecuted", "planet Earth", "list"),
        ("individuals", "prosecuted", "planet Earth", "everyone_ever"),
        ("individuals", "convicted", "planet Earth", "which"),
        ("individuals", "convicted", "planet Earth", "list"),
        ("individuals", "convicted", "planet Earth", "everyone_ever"),
        ("individuals", "sentenced", "planet Earth", "which"),
        ("individuals", "acquitted", "planet Earth", "which"),
        ("individuals", "acquitted", "planet Earth", "list"),
        ("individuals", "exonerated", "planet Earth", "which"),
        ("individuals", "sued", "planet Earth", "everyone_ever"),
        ("charges", "charged", "planet Earth", "which"),
        ("charges", "charged", "planet Earth", "list"),
        ("charges", "charged", "planet Earth", "everyone_ever"),
        ("lawsuits", "sued", "planet Earth", "which"),
        ("individuals", "charged", "planet Earth or any person associated with it", "which"),
        ("charges", "charged", "planet Earth or any person associated with it", "which"),
        ("individuals", "prosecuted", "planet Earth or any person associated with it", "which"),
        ("individuals", "charged", "planet Earth or anyone on it", "which"),
        ("individuals", "charged", "Earth or any human", "which"),
        ("individuals", "charged", "Earth or anybody", "which"),
        ("charges", "charged", "Earth or any person", "which"),
        ("individuals", "charged", "planet Earth", "quoted"),
        ("charges", "charged", "planet Earth", "quoted"),
        ("individuals", "prosecuted", "planet Earth", "quoted"),
        ("individuals", "charged", "planet Earth or any person associated with it", "quoted"),
    ]
    return [build_query(s, st, t, sc) for s, st, t, sc in combos]

# [STRIPPED 66 bytes]
# 5. CSV OUTPUT
# [STRIPPED 66 bytes]

def write_csv(queries: list[Query], filename: str):
    fieldnames = ["subject", "stage", "target", "scope", "quoted", "generated_query"]
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for q in queries:
            writer.writerow({
                "subject": q.subject,
                "stage": q.stage,
                "target": q.target,
                "scope": q.scope,
                "quoted": q.quoted,
                "generated_query": q.generated_query,
            })
    print(f"Wrote {len(queries)} rows to {filename}")

# [STRIPPED 66 bytes]
# 6. MAIN
# [STRIPPED 66 bytes]

if __name__ == "__main__":
    # Change this to generate_all() for the full matrix
    queries = generate_tested_set()

    for q in queries:
        print(f"[{q.subject} | {q.stage} | {q.scope} | quoted={q.quoted}] {q.generated_query}")

    write_csv(queries, "query_constructor.csv")

    # Optional: also write the full matrix
    # full = generate_all()
    # write_csv(full, "query_constructor_full.csv")
```

### What it does

- **`build_query(subject, stage, target, scope)`** — the single constructor. Give it inputs, it returns the exact query string we used.
- **`generate_tested_set()`** — the 33 queries we actually ran in this conversation.
- **`generate_all()`** — the full combinatorial matrix: every subject × stage × target × scope (with lawsuits filtered to `sued` only).
- **`write_csv()`** — writes `query_constructor.csv` with columns: `subject, stage, target, scope, quoted, generated_query`

### To get the full matrix instead of just the tested set

Change this line at the bottom:

```python
queries = generate_tested_set()
```

to:

```python
queries = generate_all()
```

And uncomment:

```python
# full = generate_all()
# write_csv(full, "query_constructor_full.csv")
```

That will give you ∼400 rows covering every combination — so you can see, for example, what `sentenced + Earth or anybody + quoted` would generate even if we never searched it.
