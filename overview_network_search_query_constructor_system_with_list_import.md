```python
#!/usr/bin/env python3
"""
Search Query Constructor v2
- Loads terms/components from CSV / JSON / YAML / TXT
- Builds queries from those terms
- Writes CSV output

Usage:
  python query_constructor_v2.py --input terms.csv
  python query_constructor_v2.py --input terms.json
  python query_constructor_v2.py --input terms.yaml
  python query_constructor_v2.py --input terms.txt --format txt
  python query_constructor_v2.py --input terms.csv --output out.csv --mode all
  python query_constructor_v2.py --input terms.json --mode tested
"""

import argparse
import csv
import json
import sys
from dataclasses import dataclass, asdict
from itertools import product
from pathlib import Path

# [STRIPPED 66 bytes]
# 1. DATA MODEL
# [STRIPPED 66 bytes]

@dataclass
class Query:
    subject: str
    stage: str
    target: str
    scope: str
    quoted: str
    generated_query: str

@dataclass
class TermSet:
    """Everything the constructor needs, loaded from a file."""
    subjects: list[str]
    stages: list[str]
    targets: list[str]
    scopes: list[str]
    # Optional: custom mappings, so you can override wording per file
    stage_noun: dict[str, str] | None = None
    stage_past: dict[str, str] | None = None
    stage_quoted_phrase: dict[str, str] | None = None
    # Optional: only build these combos (for 'tested' mode)
    tested_combos: list[dict] | None = None

# [STRIPPED 66 bytes]
# 2. DEFAULT MAPPINGS (used if file doesn't provide them)
# [STRIPPED 66 bytes]

DEFAULT_STAGE_NOUN = {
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

DEFAULT_STAGE_PAST = {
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

DEFAULT_STAGE_QUOTED = {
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
# 3. LOADERS - CSV / JSON / YAML / TXT
# [STRIPPED 66 bytes]

def _split_list(value) -> list[str]:
    """Accept: list, or ';' / '|' / ',' separated string."""
    if value is None:
        return []
    if isinstance(value, list):
        return [str(v).strip() for v in value if str(v).strip()]
    # string: try ; first (safest, because targets contain commas), then |
    for sep in [";", "|"]:
        if sep in str(value):
            return [v.strip() for v in str(value).split(sep) if v.strip()]
    # single value
    return [str(value).strip()] if str(value).strip() else []

def load_json(path: Path) -> TermSet:
    data = json.loads(path.read_text(encoding="utf-8"))
    # Allow either {"subjects": [...]} or {"terms": {"subjects": [...]}} or a list of rows
    if isinstance(data, list):
        # List of component rows: [{"subject": ..., "stage": ..., ...}]
        return termset_from_rows(data)
    terms = data.get("terms", data)
    return TermSet(
        subjects=_split_list(terms.get("subjects")),
        stages=_split_list(terms.get("stages")),
        targets=_split_list(terms.get("targets")),
        scopes=_split_list(terms.get("scopes")),
        stage_noun=terms.get("stage_noun"),
        stage_past=terms.get("stage_past"),
        stage_quoted_phrase=terms.get("stage_quoted_phrase"),
        tested_combos=terms.get("tested_combos") or data.get("tested_combos"),
    )

def load_csv(path: Path) -> TermSet:
    """
    Two CSV shapes supported:
    A) Wide: one row, columns subjects,stages,targets,scopes with ';' lists
       subjects,stages,targets,scopes
       "individuals;charges","arrested;charged","planet Earth;Earth","which;list"
    B) Long: one component per row
       type,value
       subject,individuals
       stage,charged
       target,planet Earth
    C) Combos: one query combo per row
       subject,stage,target,scope
       individuals,charged,planet Earth,which
    """
    rows = list(csv.DictReader(path.open(encoding="utf-8", newline="")))
    if not rows:
        return TermSet([], [], [], [])

    cols = set(rows[0].keys())

    # Shape C: combo rows
    if {"subject", "stage", "target", "scope"} <= cols:
        return termset_from_rows(rows)

    # Shape A: wide
    if "subjects" in cols:
        r = rows[0]
        return TermSet(
            subjects=_split_list(r.get("subjects")),
            stages=_split_list(r.get("stages")),
            targets=_split_list(r.get("targets")),
            scopes=_split_list(r.get("scopes")),
        )

    # Shape B: long type/value
    if {"type", "value"} <= cols:
        buckets: dict[str, list[str]] = {"subjects": [], "stages": [], "targets": [], "scopes": []}
        for row in rows:
            t = row["type"].strip().lower()
            # allow singular/plural: subject/subjects, stage/stages, etc.
            key = t if t.endswith("s") else t + "s"
            if key in buckets:
                buckets[key].append(row["value"].strip())
        return TermSet(
            subjects=buckets["subjects"],
            stages=buckets["stages"],
            targets=buckets["targets"],
            scopes=buckets["scopes"],
        )

    raise ValueError(f"Unrecognized CSV shape. Columns: {sorted(cols)}")

def load_yaml(path: Path) -> TermSet:
    try:
        import yaml  # PyYAML - pip install pyyaml
    except ImportError:
        print("PyYAML not installed. Run: pip install pyyaml", file=sys.stderr)
        sys.exit(1)
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    # YAML can be same shape as JSON
    if isinstance(data, list):
        return termset_from_rows(data)
    terms = data.get("terms", data) if isinstance(data, dict) else {}
    return TermSet(
        subjects=_split_list(terms.get("subjects")),
        stages=_split_list(terms.get("stages")),
        targets=_split_list(terms.get("targets")),
        scopes=_split_list(terms.get("scopes")),
        stage_noun=terms.get("stage_noun"),
        stage_past=terms.get("stage_past"),
        stage_quoted_phrase=terms.get("stage_quoted_phrase"),
        tested_combos=terms.get("tested_combos"),
    )

def load_txt(path: Path) -> TermSet:
    """
    Plain text format:
      # comment lines start with #
      [subjects]
      individuals
      charges

      [stages]
      charged
      convicted

      [targets]
      planet Earth
      Earth or anybody

      [scopes]
      which
      list

    Or simple: one term per line, with headers as above.
    """
    buckets: dict[str, list[str]] = {"subjects": [], "stages": [], "targets": [], "scopes": []}
    current = None
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("[") and line.endswith("]"):
            name = line[1:-1].strip().lower()
            current = name if name.endswith("s") else name + "s"
            continue
        if current in buckets:
            buckets[current].append(line)
    return TermSet(
        subjects=buckets["subjects"],
        stages=buckets["stages"],
        targets=buckets["targets"],
        scopes=buckets["scopes"],
    )

def termset_from_rows(rows: list[dict]) -> TermSet:
    """Convert a list of combo rows into a TermSet + tested_combos."""
    subjects, stages, targets, scopes = [], [], [], []
    combos = []
    for r in rows:
        s = str(r.get("subject", "")).strip()
        st = str(r.get("stage", "")).strip()
        t = str(r.get("target", "")).strip()
        sc = str(r.get("scope", "which")).strip()
        if s and s not in subjects:
            subjects.append(s)
        if st and st not in stages:
            stages.append(st)
        if t and t not in targets:
            targets.append(t)
        if sc and sc not in scopes:
            scopes.append(sc)
        combos.append({"subject": s, "stage": st, "target": t, "scope": sc})
    return TermSet(subjects, stages, targets, scopes, tested_combos=combos)

def load_terms(path: Path, fmt: str | None = None) -> TermSet:
    fmt = (fmt or path.suffix.lstrip(".")).lower()
    loaders = {
        "json": load_json,
        "csv": load_csv,
        "yaml": load_yaml,
        "yml": load_yaml,
        "txt": load_txt,
        "text": load_txt,
        "list": load_txt,
    }
    if fmt not in loaders:
        raise ValueError(f"Unsupported format: {fmt}. Use csv, json, yaml, or txt.")
    terms = loaders[fmt](path)
    # Fill defaults for any missing lists
    if not terms.subjects:
        terms.subjects = ["individuals"]
    if not terms.stages:
        terms.stages = ["charged"]
    if not terms.targets:
        terms.targets = ["planet Earth"]
    if not terms.scopes:
        terms.scopes = ["which"]
    return terms

# [STRIPPED 66 bytes]
# 4. CONSTRUCTOR - same rules as v1, but mappings come from TermSet
# [STRIPPED 66 bytes]

def build_query(terms: TermSet, subject: str, stage: str, target: str, scope: str) -> Query:
    noun_map = terms.stage_noun or DEFAULT_STAGE_NOUN
    past_map = terms.stage_past or DEFAULT_STAGE_PAST
    quoted_map = terms.stage_quoted_phrase or DEFAULT_STAGE_QUOTED

    if scope == "quoted":
        if "associated with" in target:
            q = f'"any person associated with" "{target.split(" or ")[0]}" crime'
        else:
            phrase = quoted_map.get(stage, stage)
            short_target = target.split(" or ")[0].strip()
            q = f'"{phrase}" "{short_target}"'
        return Query(subject, stage, target, scope, "yes", q)

    if scope == "which":
        if subject == "charges":
            q = f"which criminal charges have originated from actions regarding {target}"
        elif subject == "prosecutions":
            q = f"which criminal prosecutions have originated from actions regarding {target}"
        elif subject == "lawsuits":
            q = f"which civil lawsuits have originated from actions regarding {target}"
        else:
            if stage == "charged":
                q = f"which individuals have been charged with crimes actions regarding {target}"
            elif stage == "sued":
                q = f"which civil lawsuits have originated from actions regarding {target}"
            else:
                noun = noun_map.get(stage, stage)
                q = f"which criminal {noun} have originated from actions regarding {target}"
        return Query(subject, stage, target, scope, "no", q)

    if scope == "list":
        if subject == "charges":
            q = "list of all criminal charges"
        elif subject == "prosecutions":
            q = "list of all criminal prosecutions"
        elif subject == "lawsuits":
            q = "list of all civil lawsuits"
        else:
            past = past_map.get(stage, stage)
            q = f"list of all people {past}"
        return Query(subject, stage, target, scope, "no", q)

    if scope in ("everyone_ever", "everyone ever", "every"):
        if subject == "charges":
            q = "every criminal charge ever"
        elif subject == "prosecutions":
            q = "every criminal prosecution ever"
        elif subject == "lawsuits":
            q = "everyone ever sued"
        else:
            past = past_map.get(stage, stage)
            q = f"everyone ever {past}"
        return Query(subject, stage, target, scope, "no", q)

    raise ValueError(f"Unknown scope: {scope}")

def generate_all(terms: TermSet) -> list[Query]:
    out = []
    for subject, stage, target, scope in product(
        terms.subjects, terms.stages, terms.targets, terms.scopes
    ):
        if subject == "lawsuits" and stage != "sued":
            continue
        out.append(build_query(terms, subject, stage, target, scope))
    return out

def generate_tested(terms: TermSet) -> list[Query]:
    if not terms.tested_combos:
        # No explicit list in file -> fall back to all
        return generate_all(terms)
    out = []
    for c in terms.tested_combos:
        out.append(build_query(
            terms,
            c.get("subject", "individuals"),
            c.get("stage", "charged"),
            c.get("target", "planet Earth"),
            c.get("scope", "which"),
        ))
    return out

# [STRIPPED 66 bytes]
# 5. OUTPUT - CSV / JSON / TXT
# [STRIPPED 66 bytes]

def write_output(queries: list[Query], output: Path, fmt: str | None = None):
    fmt = (fmt or output.suffix.lstrip(".")).lower()
    if fmt == "json":
        output.write_text(
            json.dumps([asdict(q) for q in queries], indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
    elif fmt in ("txt", "text", "list"):
        output.write_text(
            "\n".join(q.generated_query for q in queries),
            encoding="utf-8",
        )
    else:  # default CSV
        with output.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["subject", "stage", "target", "scope", "quoted", "generated_query"])
            writer.writeheader()
            for q in queries:
                writer.writerow(asdict(q))
    print(f"Wrote {len(queries)} queries to {output}")

# [STRIPPED 66 bytes]
# 6. CLI
# [STRIPPED 66 bytes]

def main():
    p = argparse.ArgumentParser(description="Search Query Constructor v2")
    p.add_argument("--input", "-i", required=True, help="Input terms file: .csv / .json / .yaml / .txt")
    p.add_argument("--format", "-f", default=None, help="Override input format: csv, json, yaml, txt")
    p.add_argument("--output", "-o", default="query_constructor.csv", help="Output file")
    p.add_argument("--output-format", default=None, help="Override output format: csv, json, txt")
    p.add_argument("--mode", default="all", choices=["all", "tested"], help="'all' = full matrix, 'tested' = only combos listed in file")
    args = p.parse_args()

    terms = load_terms(Path(args.input), args.format)
    print(f"Loaded: {len(terms.subjects)} subjects, {len(terms.stages)} stages, "
          f"{len(terms.targets)} targets, {len(terms.scopes)} scopes")

    queries = generate_tested(terms) if args.mode == "tested" else generate_all(terms)
    for q in queries:
        print(f"[{q.subject} | {q.stage} | {q.scope} | quoted={q.quoted}] {q.generated_query}")

    write_output(queries, Path(args.output), args.output_format)

if __name__ == "__main__":
    main()
```

---

## Example Input Files — All 4 Formats, Same Terms

### 1. `terms.csv` — wide form (easiest to edit in a spreadsheet)

```csv
subjects,stages,targets,scopes
individuals;charges;prosecutions;lawsuits,arrested;charged;indicted;prosecuted;convicted;sentenced;acquitted;exonerated;sued,planet Earth;Earth;planet Earth or any person associated with it;planet Earth or anyone on it;Earth or any human;Earth or anybody;Earth or any person,which;list;everyone_ever;quoted
```

Note: uses `;` inside cells because targets contain commas.

### 2. `terms.csv` — combo form (only the combos you want)

```csv
subject,stage,target,scope
individuals,charged,planet Earth,which
individuals,convicted,planet Earth,which
charges,charged,planet Earth,which
individuals,charged,planet Earth or any person associated with it,which
individuals,charged,Earth or anybody,which
```

Run with `--mode tested` to build *only* these rows.

### 3. `terms.json`

```json
{
  "terms": {
    "subjects": ["individuals", "charges", "prosecutions", "lawsuits"],
    "stages": ["arrested", "charged", "indicted", "prosecuted", "convicted", "sentenced", "acquitted", "exonerated", "sued"],
    "targets": [
      "planet Earth",
      "Earth",
      "planet Earth or any person associated with it",
      "planet Earth or anyone on it",
      "Earth or any human",
      "Earth or anybody",
      "Earth or any person"
    ],
    "scopes": ["which", "list", "everyone_ever", "quoted"]
  }
}
```

### 4. `terms.yaml`

```yaml
terms:
  subjects: [individuals, charges, prosecutions, lawsuits]
  stages: [arrested, charged, indicted, prosecuted, convicted, sentenced, acquitted, exonerated, sued]
  targets:
    - planet Earth
    - Earth
    - planet Earth or any person associated with it
    - planet Earth or anyone on it
    - Earth or any human
    - Earth or anybody
    - Earth or any person
  scopes: [which, list, everyone_ever, quoted]
```

### 5. `terms.txt` — plain list

```text
[subjects]
individuals
charges
prosecutions
lawsuits

[stages]
[STRIPPED 74 bytes]

[targets]
planet Earth
Earth
planet Earth or any person associated with it
planet Earth or anyone on it
Earth or any human
Earth or anybody
Earth or any person

[scopes]
which
list
everyone_ever
quoted
```

---

## Example Runs

```bash
# Full matrix from CSV, output CSV (default)
python query_constructor_v2.py --input terms.csv

# Only the combos listed in a combo-CSV
python query_constructor_v2.py --input terms_combos.csv --mode tested --output tested.csv

# From JSON, output JSON instead of CSV
python query_constructor_v2.py --input terms.json --output queries.json

# From TXT, output just a plain list of queries (one per line)
python query_constructor_v2.py --input terms.txt --output queries.txt
```

### What changed from v1

- **No hard-coded terms** — subjects / stages / targets / scopes all come from the file
- **4 input formats:** CSV (wide, long, or combo), JSON, YAML, TXT
- **3 output formats:** CSV, JSON, TXT
- **2 modes:** `all` = full cross-product, `tested` = only the combos listed in the file
- **Custom mappings:** you can also put `stage_noun`, `stage_past`, `stage_quoted_phrase` in JSON/YAML to override wording without touching code
