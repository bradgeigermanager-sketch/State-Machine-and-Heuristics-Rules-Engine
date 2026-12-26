```python
#!/usr/bin/env python3
"""
Search Query Constructor v3
- Terms from CSV / JSON / YAML / TXT (v2)
- NEW: Analysis mapping from a second CSV / JSON / YAML file
  -> auto-fills what_search_heard, example_hit, notes
  -> with fallback rules when no exact match exists

Usage:
  python query_constructor_v3.py --input terms.csv --mapping mapping.csv
  python query_constructor_v3.py --input terms.json --mapping mapping.json --output out.csv
  python query_constructor_v3.py --input terms.txt --mapping mapping.yaml --mode tested
"""

import argparse
import csv
import json
import sys
from dataclasses import dataclass, asdict, field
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
    # NEW in v3 - from mapping file, or fallback
    what_search_heard: str = ""
    example_hit: str = ""
    notes: str = ""
    match_type: str = ""  # exact | stage | subject_stage | fallback | none

@dataclass
class TermSet:
    subjects: list[str]
    stages: list[str]
    targets: list[str]
    scopes: list[str]
    stage_noun: dict | None = None
    stage_past: dict | None = None
    stage_quoted_phrase: dict | None = None
    tested_combos: list[dict] | None = None

# [STRIPPED 66 bytes]
# 2. DEFAULT MAPPINGS
# [STRIPPED 66 bytes]

DEFAULT_STAGE_NOUN = {
    "arrested": "arrests", "charged": "individuals have been charged",
    "indicted": "indictments", "prosecuted": "prosecutions",
    "convicted": "convictions", "sentenced": "sentences",
    "acquitted": "acquittals", "exonerated": "exonerations",
    "sued": "civil lawsuits",
}
DEFAULT_STAGE_PAST = {
    "arrested": "arrested", "charged": "charged with a crime",
    "indicted": "indicted", "prosecuted": "prosecuted for a crime",
    "convicted": "convicted of a crime", "sentenced": "sentenced",
    "acquitted": "acquitted of a crime", "exonerated": "exonerated",
    "sued": "sued",
}
DEFAULT_STAGE_QUOTED = {
    "arrested": "arrested", "charged": "charged with crimes",
    "indicted": "criminal indictments", "prosecuted": "criminal prosecutions",
    "convicted": "criminal convictions", "sentenced": "criminal sentences",
    "acquitted": "acquitted", "exonerated": "exonerations", "sued": "sued",
}

# Fallback analysis when mapping file has no entry.
# Keyed by (subject, stage) -> (what_search_heard, example_hit)
FALLBACK_ANALYSIS = {
    ("individuals", "arrested"): ("Booking / police word", "Booking lists; 1-in-3 arrested stats"),
    ("individuals", "charged"): ("News / indictment word", "Jan 6 defendants; today's indictments"),
    ("individuals", "indicted"): ("Grand-jury press-release word", "Today's grand juries - 21 indicted"),
    ("individuals", "prosecuted"): ("Institutional / government word", "DOJ Chronological Lists; EPA counts"),
    ("individuals", "convicted"): ("Curated lists by type", "List of cybercriminals; List of politicians"),
    ("individuals", "sentenced"): ("Sentencing law", "Ecocide penalties; Vietnam / EU sentencing"),
    ("individuals", "acquitted"): ("Famous-verdict word", "Famous not-guilty verdicts; climate-necessity acquittals"),
    ("individuals", "exonerated"): ("Collapses into acquittals", "Kingsnorth Six; Extinction Rebellion cleared"),
    ("individuals", "sued"): ("Civil trivia", "Jonathan Lee Riches 4000+ lawsuits"),
    ("charges", "charged"): ("Taxonomy of charges", "Wikipedia Environmental crime; FindLaw A-to-Z"),
    ("prosecutions", "prosecuted"): ("Institutional counts", "DOJ 751 indictments / 549 convictions since 1982"),
    ("lawsuits", "sued"): ("Climate litigation database", "Connecticut v AEP; Kivalina v Exxon; Urgenda"),
}

# [STRIPPED 66 bytes]
# 3. TERM LOADERS (same as v2 - CSV / JSON / YAML / TXT)
# [STRIPPED 66 bytes]

def _split_list(value) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(v).strip() for v in value if str(v).strip()]
    for sep in [";", "|"]:
        if sep in str(value):
            return [v.strip() for v in str(value).split(sep) if v.strip()]
    return [str(value).strip()] if str(value).strip() else []

def termset_from_rows(rows: list[dict]) -> TermSet:
    subjects, stages, targets, scopes, combos = [], [], [], [], []
    for r in rows:
        s = str(r.get("subject", "")).strip()
        st = str(r.get("stage", "")).strip()
        t = str(r.get("target", "")).strip()
        sc = str(r.get("scope", "which")).strip()
        for lst, v in [(subjects, s), (stages, st), (targets, t), (scopes, sc)]:
            if v and v not in lst:
                lst.append(v)
        combos.append({"subject": s, "stage": st, "target": t, "scope": sc})
    return TermSet(subjects, stages, targets, scopes, tested_combos=combos)

def load_json(path: Path) -> TermSet:
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, list):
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
    rows = list(csv.DictReader(path.open(encoding="utf-8", newline="")))
    if not rows:
        return TermSet([], [], [], [])
    cols = set(rows[0].keys())
    if {"subject", "stage", "target", "scope"} <= cols:
        return termset_from_rows(rows)
    if "subjects" in cols:
        r = rows[0]
        return TermSet(_split_list(r.get("subjects")), _split_list(r.get("stages")),
                        _split_list(r.get("targets")), _split_list(r.get("scopes")))
    if {"type", "value"} <= cols:
        buckets = {"subjects": [], "stages": [], "targets": [], "scopes": []}
        for row in rows:
            key = row["type"].strip().lower()
            key = key if key.endswith("s") else key + "s"
            if key in buckets:
                buckets[key].append(row["value"].strip())
        return TermSet(buckets["subjects"], buckets["stages"], buckets["targets"], buckets["scopes"])
    raise ValueError(f"Unrecognized CSV shape. Columns: {sorted(cols)}")

def load_yaml(path: Path) -> TermSet:
    try:
        import yaml
    except ImportError:
        print("pip install pyyaml", file=sys.stderr); sys.exit(1)
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if isinstance(data, list):
        return termset_from_rows(data)
    terms = data.get("terms", data) if isinstance(data, dict) else {}
    return TermSet(
        subjects=_split_list(terms.get("subjects")), stages=_split_list(terms.get("stages")),
        targets=_split_list(terms.get("targets")), scopes=_split_list(terms.get("scopes")),
        stage_noun=terms.get("stage_noun"), stage_past=terms.get("stage_past"),
        stage_quoted_phrase=terms.get("stage_quoted_phrase"),
        tested_combos=terms.get("tested_combos"),
    )

def load_txt(path: Path) -> TermSet:
    buckets = {"subjects": [], "stages": [], "targets": [], "scopes": []}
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
    return TermSet(buckets["subjects"], buckets["stages"], buckets["targets"], buckets["scopes"])

def load_terms(path: Path, fmt: str | None = None) -> TermSet:
    fmt = (fmt or path.suffix.lstrip(".")).lower()
    loaders = {"json": load_json, "csv": load_csv, "yaml": load_yaml, "yml": load_yaml,
               "txt": load_txt, "text": load_txt, "list": load_txt}
    if fmt not in loaders:
        raise ValueError(f"Unsupported format: {fmt}")
    terms = loaders[fmt](path)
    if not terms.subjects: terms.subjects = ["individuals"]
    if not terms.stages: terms.stages = ["charged"]
    if not terms.targets: terms.targets = ["planet Earth"]
    if not terms.scopes: terms.scopes = ["which"]
    return terms

# [STRIPPED 66 bytes]
# 4. MAPPING LOADER - the NEW part in v3
# [STRIPPED 66 bytes]
# Mapping file shape (CSV / JSON / YAML):
#   subject,stage,target,scope,quoted,what_search_heard,example_hit,notes
#   individuals,charged,planet Earth,which,no,News / indictment word,Jan 6 defendants,
# Wildcards: use * for any value. Use "" for "match any".
# Priority: exact match > subject+stage+target > subject+stage > stage > fallback

def _norm(v) -> str:
    return str(v or "").strip().lower()

def _matches(rule_val: str, actual_val: str) -> bool:
    rv = _norm(rule_val)
    if rv in ("", "*", "any"):
        return True
    return rv == _norm(actual_val)

def load_mapping(path: Path | None, fmt: str | None = None) -> list[dict]:
    if not path:
        return []
    fmt = (fmt or path.suffix.lstrip(".")).lower()
    if fmt == "json":
        data = json.loads(path.read_text(encoding="utf-8"))
        # Allow {"mappings": [...]} or plain list
        if isinstance(data, dict):
            data = data.get("mappings", data.get("rules", []))
        return data
    if fmt in ("yaml", "yml"):
        import yaml
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            data = data.get("mappings", data.get("rules", []))
        return data or []
    if fmt == "csv":
        return list(csv.DictReader(path.open(encoding="utf-8", newline="")))
    raise ValueError(f"Unsupported mapping format: {fmt}")

def lookup_analysis(mappings: list[dict], q: Query) -> tuple[str, str, str, str]:
    """
    Returns (what_search_heard, example_hit, notes, match_type)
    Tries in order: exact -> subject+stage+target -> subject+stage -> stage-only -> fallback
    """
    # Score each rule: more specific fields matched = higher score
    best = None
    best_score = -1
    for rule in mappings:
        # Only consider rules where every non-wildcard field matches
        fields = [
            ("subject", q.subject),
            ("stage", q.stage),
            ("target", q.target),
            ("scope", q.scope),
            ("quoted", q.quoted),
        ]
        score = 0
        ok = True
        for key, actual in fields:
            rv = rule.get(key, "")
            if _norm(rv) in ("", "*", "any"):
                continue  # wildcard, no points, still matches
            if not _matches(rv, actual):
                ok = False
                break
            score += 1
        if not ok:
            continue
        # Prefer rules that actually say something
        if rule.get("what_search_heard"):
            score += 0.5
        if score > best_score:
            best_score = score
            best = rule

    if best is not None:
        # Determine match_type from how many fields were specific
        specific = sum(1 for k in ["subject", "stage", "target", "scope", "quoted"]
                       if _norm(best.get(k, "")) not in ("", "*", "any"))
        if specific >= 4:
            mtype = "exact"
        elif specific >= 2:
            mtype = "subject_stage_target" if _norm(best.get("target", "")) not in ("", "*", "any") else "subject_stage"
        elif specific == 1:
            mtype = "stage"
        else:
            mtype = "wildcard"
        return (
            best.get("what_search_heard", ""),
            best.get("example_hit", ""),
            best.get("notes", ""),
            mtype,
        )

    # Fallback: built-in (subject, stage) table
    if (q.subject, q.stage) in FALLBACK_ANALYSIS:
        heard, hit = FALLBACK_ANALYSIS[(q.subject, q.stage)]
        return heard, hit, "Fallback - no mapping rule matched", "fallback"
    return "", "", "No mapping rule matched", "none"

# [STRIPPED 66 bytes]
# 5. CONSTRUCTOR
# [STRIPPED 66 bytes]

def build_query(terms: TermSet, subject: str, stage: str, target: str, scope: str,
                mappings: list[dict] | None = None) -> Query:
    noun_map = terms.stage_noun or DEFAULT_STAGE_NOUN
    past_map = terms.stage_past or DEFAULT_STAGE_PAST
    quoted_map = terms.stage_quoted_phrase or DEFAULT_STAGE_QUOTED

    if scope == "quoted":
        if "associated with" in target:
            q = f'"any person associated with" "{target.split(" or ")[0]}" crime'
        else:
            phrase = quoted_map.get(stage, stage)
            q = f'"{phrase}" "{target.split(" or ")[0].strip()}"'
        quoted = "yes"
    elif scope == "which":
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
                q = f"which criminal {noun_map.get(stage, stage)} have originated from actions regarding {target}"
        quoted = "no"
    elif scope == "list":
        if subject == "charges":
            q = "list of all criminal charges"
        elif subject == "prosecutions":
            q = "list of all criminal prosecutions"
        elif subject == "lawsuits":
            q = "list of all civil lawsuits"
        else:
            q = f"list of all people {past_map.get(stage, stage)}"
        quoted = "no"
    elif scope in ("everyone_ever", "everyone ever", "every"):
        if subject == "charges":
            q = "every criminal charge ever"
        elif subject == "prosecutions":
            q = "every criminal prosecution ever"
        elif subject == "lawsuits":
            q = "everyone ever sued"
        else:
            q = f"everyone ever {past_map.get(stage, stage)}"
        quoted = "no"
    else:
        raise ValueError(f"Unknown scope: {scope}")

    query = Query(subject, stage, target, scope, quoted, q)
    heard, hit, notes, mtype = lookup_analysis(mappings or [], query)
    query.what_search_heard = heard
    query.example_hit = hit
    query.notes = notes
    query.match_type = mtype
    return query

def generate_all(terms: TermSet, mappings: list[dict] | None = None) -> list[Query]:
    out = []
    for subject, stage, target, scope in product(terms.subjects, terms.stages, terms.targets, terms.scopes):
        if subject == "lawsuits" and stage != "sued":
            continue
        out.append(build_query(terms, subject, stage, target, scope, mappings))
    return out

def generate_tested(terms: TermSet, mappings: list[dict] | None = None) -> list[Query]:
    if not terms.tested_combos:
        return generate_all(terms, mappings)
    return [build_query(terms, c.get("subject", "individuals"), c.get("stage", "charged"),
                        c.get("target", "planet Earth"), c.get("scope", "which"), mappings)
            for c in terms.tested_combos]

# [STRIPPED 66 bytes]
# 6. OUTPUT
# [STRIPPED 66 bytes]

def write_output(queries: list[Query], output: Path, fmt: str | None = None):
    fmt = (fmt or output.suffix.lstrip(".")).lower()
    if fmt == "json":
        output.write_text(json.dumps([asdict(q) for q in queries], indent=2, ensure_ascii=False), encoding="utf-8")
    elif fmt in ("txt", "text", "list"):
        output.write_text("\n".join(q.generated_query for q in queries), encoding="utf-8")
    else:
        with output.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=[
                "subject", "stage", "target", "scope", "quoted", "generated_query",
                "what_search_heard", "example_hit", "notes", "match_type",
            ])
            writer.writeheader()
            for q in queries:
                writer.writerow(asdict(q))
    print(f"Wrote {len(queries)} queries to {output}")

# [STRIPPED 66 bytes]
# 7. CLI
# [STRIPPED 66 bytes]

def main():
    p = argparse.ArgumentParser(description="Search Query Constructor v3 - with analysis mapping")
    p.add_argument("--input", "-i", required=True, help="Terms file: .csv / .json / .yaml / .txt")
    p.add_argument("--mapping", "-m", default=None, help="Mapping file: .csv / .json / .yaml - what_search_heard etc.")
    p.add_argument("--mapping-format", default=None)
    p.add_argument("--format", "-f", default=None, help="Override terms format")
    p.add_argument("--output", "-o", default="query_constructor.csv")
    p.add_argument("--output-format", default=None)
    p.add_argument("--mode", default="all", choices=["all", "tested"])
    args = p.parse_args()

    terms = load_terms(Path(args.input), args.format)
    mappings = load_mapping(Path(args.mapping), args.mapping_format) if args.mapping else []
    print(f"Terms: {len(terms.subjects)} subjects, {len(terms.stages)} stages, "
          f"{len(terms.targets)} targets, {len(terms.scopes)} scopes | Mappings: {len(mappings)} rules")

    queries = generate_tested(terms, mappings) if args.mode == "tested" else generate_all(terms, mappings)
    for q in queries:
        print(f"[{q.subject} | {q.stage} | {q.scope} | {q.match_type}] {q.generated_query}  ->  {q.what_search_heard}")

    write_output(queries, Path(args.output), args.output_format)

if __name__ == "__main__":
    main()
```

---

## Example Mapping Files

### `mapping.csv` — the analysis you already discovered

```csv
subject,stage,target,scope,quoted,what_search_heard,example_hit,notes
individuals,arrested,planet Earth,*,no,Booking / police word,Booking lists; climate protesters arrested,
individuals,charged,planet Earth,which,no,News / indictment word,Jan 6 defendants; Climate Criminals,
individuals,charged,planet Earth or any person associated with it,which,no,Climate Criminals only - Jan 6 disappears,Climate Criminals list; Green Scare,Full qualifier narrows not broadens
individuals,charged,planet Earth or anyone on it,which,no,Climate Criminals + ecocide victims,Climate Criminals most wanted; natural persons whose ecosystems destroyed,
individuals,charged,Earth or any human,which,no,Crimes against humanity + environment,ICC prosecuting individuals for crimes against humanity via environment,
individuals,charged,Earth or anybody,which,no,Environmental endangerment statutes,Oregon: places another person in imminent danger of death,Closest to breaking lock - still environmental only
charges,charged,Earth or any person,which,no,Environmental injury statutes,Massachusetts: environmental violation causes serious bodily injury,
individuals,indicted,planet Earth,which,no,Ecocide theory - not indictment lists,ICC ecocide proposal; Polly Higgins,
individuals,prosecuted,planet Earth,which,no,Institutional counts,DOJ 751 indictments / 549 convictions since 1982,
individuals,convicted,planet Earth,which,no,Environmental crime + curated lists,Charles Donahoo - first Superfund felony,
individuals,sentenced,planet Earth,which,no,Sentencing law,Vietnam ecocide 10-20 years / life / death; EU sanctions,
individuals,acquitted,planet Earth,which,no,Climate-necessity acquittals,Kingsnorth Six acquitted for defending Earth,Moral polarity flips
individuals,exonerated,planet Earth,which,no,Collapses into acquittals,Kingsnorth Six; Extinction Rebellion cleared,
lawsuits,sued,planet Earth,which,no,Climate litigation database - only real list,Connecticut v AEP; Kivalina v Exxon; Urgenda; Klimaseniorinnen; 600+ cases,
*,charged,planet Earth,quoted,yes,Accidental collisions,Marvel TVA; Satan arrested; Planet Earth News Network,Quoted = literal string match not meaning
*,prosecuted,planet Earth,quoted,yes,Accidental collisions,Podcast: no prosecutions of senior executives + contained to planet Earth,
*,*,*,*,*,Fallback - no specific rule,,Use fallback table by subject+stage
```

Use `*` for wildcard. Last row is a catch-all — it will only win if nothing more specific matches.

### `mapping.json` — same thing, JSON form

```json
{
  "mappings": [
    {
      "subject": "individuals",
      "stage": "charged",
      "target": "planet Earth or any person associated with it",
      "scope": "which",
      "quoted": "no",
      "what_search_heard": "Climate Criminals only - Jan 6 disappears",
      "example_hit": "Climate Criminals list; Green Scare",
      "notes": "Full qualifier narrows not broadens"
    },
    {
      "subject": "lawsuits",
      "stage": "sued",
      "target": "planet Earth",
      "scope": "which",
      "quoted": "no",
      "what_search_heard": "Climate litigation database - only real list",
      "example_hit": "Connecticut v AEP; Kivalina v Exxon; Urgenda",
      "notes": ""
    },
    {
      "subject": "*",
      "stage": "charged",
      "target": "planet Earth",
      "scope": "quoted",
      "quoted": "yes",
      "what_search_heard": "Accidental collisions",
      "example_hit": "Marvel TVA; Satan; Planet Earth News Network",
      "notes": "Quoted = literal string match"
    }
  ]
}
```

---

## Example Runs

```bash
# Terms + mapping -> analysis-ready CSV
python query_constructor_v3.py --input terms.csv --mapping mapping.csv

# Terms from JSON, mapping from JSON, output JSON
python query_constructor_v3.py --input terms.json --mapping mapping.json --output queries.json

# Only tested combos, with mapping
python query_constructor_v3.py --input terms_combos.csv --mapping mapping.csv --mode tested --output tested_with_analysis.csv

# No mapping file -> uses built-in fallback table only
python query_constructor_v3.py --input terms.csv
```

## Output CSV Now Has

```csv
subject,stage,target,scope,quoted,generated_query,what_search_heard,example_hit,notes,match_type
individuals,charged,planet Earth or any person associated with it,which,no,which individuals have been charged...,Climate Criminals only - Jan 6 disappears,Climate Criminals list; Green Scare,Full qualifier narrows not broadens,exact
lawsuits,sued,planet Earth,which,no,which civil lawsuits...,Climate litigation database - only real list,Connecticut v AEP; Kivalina v Exxon; Urgenda,,exact
individuals,sentenced,Earth or anybody,which,no,which criminal sentences...,Sentencing law,Ecocide penalties; Vietnam / EU sentencing,Fallback - no mapping rule matched,fallback
```

`match_type` tells you how it was filled:
- `exact` — all 4-5 fields matched a rule
- `subject_stage_target` / `subject_stage` / `stage` — partial wildcard match
- `fallback` — no rule, used built-in table
- `none` — nothing matched at all
