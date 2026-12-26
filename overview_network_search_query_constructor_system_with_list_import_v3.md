```python
#!/usr/bin/env python3
"""
Search Query Constructor v4
- Terms from CSV / JSON / YAML / TXT
- Mapping from CSV / JSON / YAML  -> predicted what_search_heard / example_hit
- NEW: Results from CSV / JSON     -> actual what search returned
  -> diffs predicted vs actual, flags mismatches, scores mapping accuracy

Usage:
  python query_constructor_v4.py --input terms.csv --mapping mapping.csv --results results.csv
  python query_constructor_v4.py --input terms.json --mapping mapping.json --results results.json --output report.csv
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
    what_search_heard: str = ""       # PREDICTED, from mapping
    example_hit: str = ""             # PREDICTED
    notes: str = ""
    match_type: str = ""
    # NEW v4 - ACTUAL, from results file
    actual_heard: str = ""
    actual_hit: str = ""
    actual_notes: str = ""
    verdict: str = ""                 # match | partial | mismatch | no_mapping | no_result
    diff: str = ""                    # human-readable explanation
    score: float = 0.0                # 1.0 = exact, 0.5 = partial, 0.0 = mismatch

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
# 2. DEFAULTS + FALLBACK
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
# 3. GENERIC LOADERS - CSV / JSON / YAML / TXT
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

def _norm(v) -> str:
    return str(v or "").strip().lower()

def _matches(rule_val: str, actual_val: str) -> bool:
    rv = _norm(rule_val)
    if rv in ("", "*", "any"):
        return True
    return rv == _norm(actual_val)

def load_table(path: Path, fmt: str | None = None) -> list[dict]:
    """Generic table loader for mapping / results files. Returns list of dicts."""
    fmt = (fmt or path.suffix.lstrip(".")).lower()
    if fmt == "json":
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            # {"mappings": [...]}, {"results": [...]}, {"rows": [...]}
            for key in ("mappings", "results", "rows", "data"):
                if key in data and isinstance(data[key], list):
                    return data[key]
            return [data]
        return data
    if fmt in ("yaml", "yml"):
        import yaml
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            for key in ("mappings", "results", "rows", "data"):
                if key in data and isinstance(data[key], list):
                    return data[key]
            return [data]
        return data or []
    if fmt == "csv":
        return list(csv.DictReader(path.open(encoding="utf-8", newline="")))
    raise ValueError(f"Unsupported table format: {fmt}")

def termset_from_rows(rows: list[dict]) -> TermSet:
    subjects, stages, targets, scopes, combos = [], [], [], [], []
    for r in rows:
        s, st, t, sc = (str(r.get(k, "")).strip() for k in ("subject", "stage", "target", "scope"))
        if not sc: sc = "which"
        for lst, v in [(subjects, s), (stages, st), (targets, t), (scopes, sc)]:
            if v and v not in lst: lst.append(v)
        combos.append({"subject": s, "stage": st, "target": t, "scope": sc})
    return TermSet(subjects, stages, targets, scopes, tested_combos=combos)

def load_terms(path: Path, fmt: str | None = None) -> TermSet:
    fmt = (fmt or path.suffix.lstrip(".")).lower()
    if fmt == "json":
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, list):
            return termset_from_rows(data)
        terms = data.get("terms", data)
        return TermSet(
            subjects=_split_list(terms.get("subjects")), stages=_split_list(terms.get("stages")),
            targets=_split_list(terms.get("targets")), scopes=_split_list(terms.get("scopes")),
            stage_noun=terms.get("stage_noun"), stage_past=terms.get("stage_past"),
            stage_quoted_phrase=terms.get("stage_quoted_phrase"),
            tested_combos=terms.get("tested_combos") or data.get("tested_combos"),
        )
    if fmt == "csv":
        rows = list(csv.DictReader(path.open(encoding="utf-8", newline="")))
        if not rows: return TermSet([], [], [], [])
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
                if key in buckets: buckets[key].append(row["value"].strip())
            return TermSet(buckets["subjects"], buckets["stages"], buckets["targets"], buckets["scopes"])
        raise ValueError(f"Unrecognized terms CSV shape: {sorted(cols)}")
    if fmt in ("yaml", "yml"):
        import yaml
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        if isinstance(data, list): return termset_from_rows(data)
        terms = data.get("terms", data) if isinstance(data, dict) else {}
        return TermSet(
            subjects=_split_list(terms.get("subjects")), stages=_split_list(terms.get("stages")),
            targets=_split_list(terms.get("targets")), scopes=_split_list(terms.get("scopes")),
            stage_noun=terms.get("stage_noun"), stage_past=terms.get("stage_past"),
            stage_quoted_phrase=terms.get("stage_quoted_phrase"),
            tested_combos=terms.get("tested_combos"),
        )
    if fmt in ("txt", "text", "list"):
        buckets = {"subjects": [], "stages": [], "targets": [], "scopes": []}
        current = None
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#"): continue
            if line.startswith("[") and line.endswith("]"):
                name = line[1:-1].strip().lower()
                current = name if name.endswith("s") else name + "s"
                continue
            if current in buckets: buckets[current].append(line)
        return TermSet(buckets["subjects"], buckets["stages"], buckets["targets"], buckets["scopes"])
    raise ValueError(f"Unsupported terms format: {fmt}")

# [STRIPPED 66 bytes]
# 4. MAPPING LOOKUP (predicted)
# [STRIPPED 66 bytes]

def lookup_analysis(mappings: list[dict], q: Query) -> tuple[str, str, str, str]:
    best, best_score = None, -1
    for rule in mappings:
        fields = [("subject", q.subject), ("stage", q.stage), ("target", q.target),
                  ("scope", q.scope), ("quoted", q.quoted)]
        score, ok = 0, True
        for key, actual in fields:
            rv = rule.get(key, "")
            if _norm(rv) in ("", "*", "any"): continue
            if not _matches(rv, actual): ok = False; break
            score += 1
        if not ok: continue
        if rule.get("what_search_heard"): score += 0.5
        if score > best_score: best_score, best = score, rule
    if best is not None:
        specific = sum(1 for k in ["subject", "stage", "target", "scope", "quoted"]
                       if _norm(best.get(k, "")) not in ("", "*", "any"))
        mtype = "exact" if specific >= 4 else "subject_stage_target" if _norm(best.get("target", "")) not in ("", "*", "any") else "subject_stage" if specific >= 2 else "stage" if specific == 1 else "wildcard"
        return best.get("what_search_heard", ""), best.get("example_hit", ""), best.get("notes", ""), mtype
    if (q.subject, q.stage) in FALLBACK_ANALYSIS:
        heard, hit = FALLBACK_ANALYSIS[(q.subject, q.stage)]
        return heard, hit, "Fallback - no mapping rule matched", "fallback"
    return "", "", "No mapping rule matched", "none"

# [STRIPPED 66 bytes]
# 5. RESULTS LOOKUP + DIFF (actual vs predicted) - NEW v4
# [STRIPPED 66 bytes]

def normalize_result_key(row: dict) -> tuple[str, str, str, str, str]:
    """
    Results rows can be keyed 3 ways:
    1. By components: subject, stage, target, scope, quoted
    2. By generated_query: generated_query = "which individuals have been..."
    3. By query: query = same as generated_query
    Returns a normalized tuple for matching.
    """
    return (
        _norm(row.get("subject", "")),
        _norm(row.get("stage", "")),
        _norm(row.get("target", "")),
        _norm(row.get("scope", "")),
        _norm(row.get("quoted", "")),
    )

def build_results_index(results: list[dict]) -> dict:
    """
    Index results by BOTH:
    - component tuple (subject, stage, target, scope, quoted)
    - generated_query string (lowercased)
    So a results row can match a query either way.
    """
    index = {}
    for row in results:
        # Index by generated_query / query if present
        for key_field in ("generated_query", "query", "search_query"):
            if row.get(key_field):
                index[("query", _norm(row[key_field]))] = row
        # Index by components if present
        if row.get("subject") or row.get("stage"):
            index[("components", normalize_result_key(row))] = row
    return index

def _text_overlap(a: str, b: str) -> float:
    """Simple word-overlap 0..1, for partial-match detection."""
    if not a or not b: return 0.0
    aw = set(_norm(a).replace(",", " ").replace(";", " ").split())
    bw = set(_norm(b).replace(",", " ").replace(";", " ").split())
    # Remove stopwords that inflate overlap
    stop = {"the", "a", "an", "and", "or", "of", "to", "in", "for", "with", "have", "has", "been"}
    aw -= stop; bw -= stop
    if not aw or not bw: return 0.0
    return len(aw & bw) / max(len(aw | bw), 1)

def diff_result(q: Query, result_row: dict | None) -> Query:
    """Fill actual_* fields and compute verdict / score / diff."""
    if result_row is None:
        q.verdict = "no_result"
        q.diff = "No results row found for this query - not yet run"
        q.score = 0.0
        return q

    # Results file can use actual_* column names OR plain names
    q.actual_heard = result_row.get("actual_heard") or result_row.get("actual_what_search_heard") or result_row.get("what_search_heard_actual") or result_row.get("what_actually_returned") or ""
    q.actual_hit = result_row.get("actual_hit") or result_row.get("actual_example_hit") or result_row.get("top_hit") or result_row.get("example_hit_actual") or ""
    q.actual_notes = result_row.get("actual_notes") or result_row.get("notes_actual") or result_row.get("observation") or ""

    # If mapping had nothing, we can't diff - it's a discovery
    if not q.what_search_heard and q.match_type in ("none", ""):
        q.verdict = "no_mapping"
        q.diff = f"No prediction existed. Actual: {q.actual_heard or q.actual_hit or '(empty)'}"
        q.score = 0.0
        return q

    # Compare predicted vs actual
    heard_match = _norm(q.what_search_heard) == _norm(q.actual_heard)
    heard_overlap = _text_overlap(q.what_search_heard, q.actual_heard)
    hit_overlap = _text_overlap(q.example_hit, q.actual_hit)

    if heard_match or (heard_overlap >= 0.6 and hit_overlap >= 0.4):
        q.verdict = "match"
        q.score = 1.0
        q.diff = "Prediction matched actual"
    elif heard_overlap >= 0.3 or hit_overlap >= 0.3:
        q.verdict = "partial"
        q.score = 0.5
        q.diff = (f"Partial: predicted '{q.what_search_heard}' / actual '{q.actual_heard}'. "
                  f"Hit overlap {hit_overlap:.2f}. Check: {q.actual_notes}")
    else:
        q.verdict = "mismatch"
        q.score = 0.0
        q.diff = (f"MISMATCH: predicted '{q.what_search_heard}' [{q.example_hit}] "
                  f"but actual was '{q.actual_heard}' [{q.actual_hit}]. {q.actual_notes}")

    return q

# [STRIPPED 66 bytes]
# 6. CONSTRUCTOR
# [STRIPPED 66 bytes]

def build_query(terms: TermSet, subject: str, stage: str, target: str, scope: str,
                mappings: list[dict] | None = None,
                results_index: dict | None = None) -> Query:
    noun_map = terms.stage_noun or DEFAULT_STAGE_NOUN
    past_map = terms.stage_past or DEFAULT_STAGE_PAST
    quoted_map = terms.stage_quoted_phrase or DEFAULT_STAGE_QUOTED

    if scope == "quoted":
        if "associated with" in target:
            q = f'"any person associated with" "{target.split(" or ")[0]}" crime'
        else:
            q = f'"{quoted_map.get(stage, stage)}" "{target.split(" or ")[0].strip()}"'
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
        if subject == "charges": q = "list of all criminal charges"
        elif subject == "prosecutions": q = "list of all criminal prosecutions"
        elif subject == "lawsuits": q = "list of all civil lawsuits"
        else: q = f"list of all people {past_map.get(stage, stage)}"
        quoted = "no"
    elif scope in ("everyone_ever", "everyone ever", "every"):
        if subject == "charges": q = "every criminal charge ever"
        elif subject == "prosecutions": q = "every criminal prosecution ever"
        elif subject == "lawsuits": q = "everyone ever sued"
        else: q = f"everyone ever {past_map.get(stage, stage)}"
        quoted = "no"
    else:
        raise ValueError(f"Unknown scope: {scope}")

    query = Query(subject, stage, target, scope, quoted, q)
    heard, hit, notes, mtype = lookup_analysis(mappings or [], query)
    query.what_search_heard = heard
    query.example_hit = hit
    query.notes = notes
    query.match_type = mtype

    # NEW v4: attach actual result if we have one
    if results_index is not None:
        # Try query-string match first, then component match
        row = results_index.get(("query", _norm(q)))
        if row is None:
            row = results_index.get(("components", (_norm(subject), _norm(stage), _norm(target), _norm(scope), _norm(quoted))))
        query = diff_result(query, row)
    return query

def generate_all(terms: TermSet, mappings=None, results_index=None) -> list[Query]:
    out = []
    for subject, stage, target, scope in product(terms.subjects, terms.stages, terms.targets, terms.scopes):
        if subject == "lawsuits" and stage != "sued": continue
        out.append(build_query(terms, subject, stage, target, scope, mappings, results_index))
    return out

def generate_tested(terms: TermSet, mappings=None, results_index=None) -> list[Query]:
    if not terms.tested_combos:
        return generate_all(terms, mappings, results_index)
    return [build_query(terms, c.get("subject", "individuals"), c.get("stage", "charged"),
                        c.get("target", "planet Earth"), c.get("scope", "which"), mappings, results_index)
            for c in terms.tested_combos]

# [STRIPPED 66 bytes]
# 7. OUTPUT + SUMMARY
# [STRIPPED 66 bytes]

def write_output(queries: list[Query], output: Path, fmt: str | None = None):
    fmt = (fmt or output.suffix.lstrip(".")).lower()
    if fmt == "json":
        output.write_text(json.dumps([asdict(q) for q in queries], indent=2, ensure_ascii=False), encoding="utf-8")
    elif fmt in ("txt", "text", "list"):
        output.write_text("\n".join(q.generated_query for q in queries), encoding="utf-8")
    else:
        with output.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(asdict(queries[0]).keys()) if queries else [])
            writer.writeheader()
            for q in queries:
                writer.writerow(asdict(q))
    print(f"Wrote {len(queries)} queries to {output}")

def print_summary(queries: list[Query]):
    total = len(queries)
    counts: dict[str, int] = {}
    for q in queries:
        counts[q.verdict or "no_diff"] = counts.get(q.verdict or "no_diff", 0) + 1
    scored = [q for q in queries if q.verdict in ("match", "partial", "mismatch")]
    avg = sum(q.score for q in scored) / len(scored) if scored else 0.0
    print("\n--- DIFF SUMMARY ---")
    print(f"Total queries: {total}")
    for verdict, n in sorted(counts.items()):
        print(f"  {verdict}: {n}")
    if scored:
        print(f"Mapping accuracy (scored only): {avg:.0%}  ({sum(q.score for q in scored):.1f} / {len(scored)})")
    mismatches = [q for q in queries if q.verdict == "mismatch"]
    if mismatches:
        print("\n--- MISMATCHES - mapping was wrong ---")
        for q in mismatches:
            print(f"  X {q.generated_query}")
            print(f"    predicted: {q.what_search_heard} [{q.example_hit}]")
            print(f"    actual:    {q.actual_heard} [{q.actual_hit}]")
    no_mapping = [q for q in queries if q.verdict == "no_mapping"]
    if no_mapping:
        print("\n--- NO MAPPING - new discoveries ---")
        for q in no_mapping:
            print(f"  ? {q.generated_query} -> {q.actual_heard or q.actual_hit}")

# [STRIPPED 66 bytes]
# 8. CLI
# [STRIPPED 66 bytes]

def main():
    p = argparse.ArgumentParser(description="Search Query Constructor v4 - with results diff")
    p.add_argument("--input", "-i", required=True, help="Terms file")
    p.add_argument("--mapping", "-m", default=None, help="Mapping file (predicted)")
    p.add_argument("--results", "-r", default=None, help="Results file (actual) - CSV / JSON")
    p.add_argument("--format", "-f", default=None)
    p.add_argument("--mapping-format", default=None)
    p.add_argument("--results-format", default=None)
    p.add_argument("--output", "-o", default="query_constructor.csv")
    p.add_argument("--output-format", default=None)
    p.add_argument("--mode", default="all", choices=["all", "tested"])
    p.add_argument("--only", default=None, choices=["mismatch", "partial", "match", "no_mapping", "no_result", None],
                   help="Only output rows with this verdict")
    args = p.parse_args()

    terms = load_terms(Path(args.input), args.format)
    mappings = load_table(Path(args.mapping), args.mapping_format) if args.mapping else []
    results_index = None
    if args.results:
        results_rows = load_table(Path(args.results), args.results_format)
        results_index = build_results_index(results_rows)
        print(f"Results: {len(results_rows)} rows loaded")

    print(f"Terms: {len(terms.subjects)} subjects, {len(terms.stages)} stages, "
          f"{len(terms.targets)} targets, {len(terms.scopes)} scopes | Mappings: {len(mappings)} rules")

    queries = generate_tested(terms, mappings, results_index) if args.mode == "tested" else generate_all(terms, mappings, results_index)

    if args.only:
        queries = [q for q in queries if q.verdict == args.only]
        print(f"Filtered to verdict={args.only}: {len(queries)} rows")

    for q in queries:
        flag = {"match": "✓", "partial": "~", "mismatch": "X", "no_mapping": "?", "no_result": "-"}.get(q.verdict, " ")
        print(f"[{flag} {q.verdict or 'no_diff'} | {q.match_type}] {q.generated_query}  ->  predicted: {q.what_search_heard} | actual: {q.actual_heard}")

    write_output(queries, Path(args.output), args.output_format)
    if results_index is not None:
        print_summary(queries)

if __name__ == "__main__":
    main()
```

---

## Example `results.csv` — Paste Back What Search Actually Returned

You can key rows **either** by components **or** by the exact query string. Both work.

### Form A — by components (easiest when you generated with the script)

```csv
subject,stage,target,scope,quoted,actual_heard,actual_hit,actual_notes
individuals,charged,planet Earth,which,no,News / indictment word,Jan 6 defendants; Climate Criminals,
individuals,charged,planet Earth or any person associated with it,which,no,Climate Criminals only,Climate Criminals list; Green Scare,Jan 6 disappeared as predicted
individuals,charged,Earth or anybody,which,no,Environmental endangerment statutes,Oregon: places another person in imminent danger,
lawsuits,sued,planet Earth,which,no,Climate litigation database,Connecticut v AEP; Kivalina v Exxon,
individuals,acquitted,planet Earth,which,no,Famous verdicts NOT climate acquittals,Lizzie Borden; OJ Simpson,Mapping was wrong - no Kingsnorth in top results this time
```

### Form B — by query string (easiest when you searched manually)

```csv
generated_query,actual_heard,actual_hit,actual_notes
which individuals have been charged with crimes actions regarding planet Earth,News / indictment word,Jan 6 defendants,
which criminal acquittals have originated from actions regarding planet Earth,Climate-necessity acquittals,Kingsnorth Six acquitted for defending Earth,
```

### Form C — JSON

```json
{
  "results": [
    {
      "subject": "individuals",
      "stage": "charged",
      "target": "planet Earth",
      "scope": "which",
      "quoted": "no",
      "actual_heard": "News / indictment word",
      "actual_hit": "Jan 6 defendants; Climate Criminals",
      "actual_notes": ""
    },
    {
      "generated_query": "which criminal acquittals have originated from actions regarding planet Earth",
      "actual_heard": "Famous verdicts NOT climate acquittals",
      "actual_hit": "Lizzie Borden; OJ Simpson",
      "actual_notes": "Mapping was wrong here"
    }
  ]
}
```

---

## Example Runs

```bash
# Full loop: terms + predicted mapping + actual results -> diff report
python query_constructor_v4.py --input terms.csv --mapping mapping.csv --results results.csv

# Only show where mapping was wrong
python query_constructor_v4.py --input terms.csv --mapping mapping.csv --results results.csv --only mismatch --output mismatches.csv

# Only new discoveries (actual but no prediction)
python query_constructor_v4.py --input terms.csv --mapping mapping.csv --results results.csv --only no_mapping --output discoveries.csv

# Results keyed by query string, output JSON
python query_constructor_v4.py --input terms.json --mapping mapping.json --results results.json --output report.json
```

## Output Now Has

```csv
subject,stage,target,scope,quoted,generated_query,what_search_heard,example_hit,notes,match_type,actual_heard,actual_hit,actual_notes,verdict,diff,score
individuals,charged,planet Earth,which,no,which individuals...,News / indictment word,Jan 6 defendants,,exact,News / indictment word,Jan 6 defendants,,match,Prediction matched actual,1.0
individuals,acquitted,planet Earth,which,no,which criminal acquittals...,Climate-necessity acquittals,Kingsnorth Six,,exact,Famous verdicts NOT climate acquittals,Lizzie Borden; OJ Simpson,,mismatch,MISMATCH: predicted 'Climate-necessity acquittals' but actual was 'Famous verdicts NOT climate acquittals',0.0
individuals,sentenced,Earth or anybody,which,no,which criminal sentences...,Sentencing law,Ecocide penalties,Fallback - no mapping rule matched,fallback,,,no_result,No results row found - not yet run,0.0
```

And the terminal prints a summary:

```
--- DIFF SUMMARY ---
Total queries: 33
  match: 24
  partial: 4
  mismatch: 2
  no_result: 3
Mapping accuracy (scored only): 79%  (26.0 / 30)

--- MISMATCHES - mapping was wrong ---
  X which criminal acquittals...
    predicted: Climate-necessity acquittals [Kingsnorth Six]
    actual:    Famous verdicts NOT climate acquittals [Lizzie Borden; OJ Simpson]
```

`verdict` values:
- `match` — predicted ≈ actual (word overlap ≥ 0.6)
- `partial` — some overlap, needs checking
- `mismatch` — mapping was wrong, update it
- `no_mapping` — actual exists but no prediction existed — new discovery
- `no_result` — query not yet run, no results row
