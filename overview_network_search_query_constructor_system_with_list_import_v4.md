```python
#!/usr/bin/env python3
"""
Search Query Constructor v5
- Terms from CSV / JSON / YAML / TXT
- Mapping from CSV / JSON / YAML  -> predicted
- Results from CSV / JSON          -> actual
- Diff predicted vs actual
- NEW: --update-mapping writes a corrected mapping file
    - mismatch  -> replace predicted with actual
    - no_mapping -> add a new rule from actual
    - match / partial -> keep original (partial keeps original + note)
    - no_result -> keep original untouched

Usage:
  python query_constructor_v5.py --input terms.csv --mapping mapping.csv --results results.csv --update-mapping mapping_v2.csv
  python query_constructor_v5.py --input terms.csv --mapping mapping.csv --results results.csv --update-mapping mapping_v2.csv --update-mode conservative
  python query_constructor_v5.py --input terms.csv --mapping mapping.csv --results results.csv --update-mapping mapping_v2.csv --dry-run
"""

import argparse
import csv
import json
import sys
from dataclasses import dataclass, asdict
from itertools import product
from pathlib import Path
from datetime import datetime, timezone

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
    what_search_heard: str = ""
    example_hit: str = ""
    notes: str = ""
    match_type: str = ""
    actual_heard: str = ""
    actual_hit: str = ""
    actual_notes: str = ""
    verdict: str = ""
    diff: str = ""
    score: float = 0.0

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
# 3. LOADERS
# [STRIPPED 66 bytes]

def _split_list(value) -> list[str]:
    if value is None: return []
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
    if rv in ("", "*", "any"): return True
    return rv == _norm(actual_val)

def load_table(path: Path, fmt: str | None = None) -> list[dict]:
    fmt = (fmt or path.suffix.lstrip(".")).lower()
    if fmt == "json":
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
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
        if isinstance(data, list): return termset_from_rows(data)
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
# 4. MAPPING LOOKUP + RESULTS DIFF
# [STRIPPED 66 bytes]

def lookup_analysis(mappings: list[dict], q: Query) -> tuple[str, str, str, str, int | None]:
    """Returns (heard, hit, notes, match_type, rule_index_or_None)"""
    best, best_score, best_idx = None, -1, None
    for idx, rule in enumerate(mappings):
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
        if score > best_score: best_score, best, best_idx = score, rule, idx
    if best is not None:
        specific = sum(1 for k in ["subject", "stage", "target", "scope", "quoted"]
                       if _norm(best.get(k, "")) not in ("", "*", "any"))
        mtype = "exact" if specific >= 4 else "subject_stage_target" if _norm(best.get("target", "")) not in ("", "*", "any") else "subject_stage" if specific >= 2 else "stage" if specific == 1 else "wildcard"
        return best.get("what_search_heard", ""), best.get("example_hit", ""), best.get("notes", ""), mtype, best_idx
    if (q.subject, q.stage) in FALLBACK_ANALYSIS:
        heard, hit = FALLBACK_ANALYSIS[(q.subject, q.stage)]
        return heard, hit, "Fallback - no mapping rule matched", "fallback", None
    return "", "", "No mapping rule matched", "none", None

def normalize_result_key(row: dict) -> tuple[str, str, str, str, str]:
    return tuple(_norm(row.get(k, "")) for k in ("subject", "stage", "target", "scope", "quoted"))

def build_results_index(results: list[dict]) -> dict:
    index = {}
    for row in results:
        for key_field in ("generated_query", "query", "search_query"):
            if row.get(key_field):
                index[("query", _norm(row[key_field]))] = row
        if row.get("subject") or row.get("stage"):
            index[("components", normalize_result_key(row))] = row
    return index

def _text_overlap(a: str, b: str) -> float:
    if not a or not b: return 0.0
    stop = {"the", "a", "an", "and", "or", "of", "to", "in", "for", "with", "have", "has", "been"}
    aw = set(_norm(a).replace(",", " ").replace(";", " ").split()) - stop
    bw = set(_norm(b).replace(",", " ").replace(";", " ").split()) - stop
    if not aw or not bw: return 0.0
    return len(aw & bw) / max(len(aw | bw), 1)

def diff_result(q: Query, result_row: dict | None) -> Query:
    if result_row is None:
        q.verdict = "no_result"
        q.diff = "No results row found - not yet run"
        q.score = 0.0
        return q
    q.actual_heard = result_row.get("actual_heard") or result_row.get("actual_what_search_heard") or result_row.get("what_search_heard_actual") or result_row.get("what_actually_returned") or ""
    q.actual_hit = result_row.get("actual_hit") or result_row.get("actual_example_hit") or result_row.get("top_hit") or result_row.get("example_hit_actual") or ""
    q.actual_notes = result_row.get("actual_notes") or result_row.get("notes_actual") or result_row.get("observation") or ""
    if not q.what_search_heard and q.match_type in ("none", ""):
        q.verdict = "no_mapping"
        q.diff = f"No prediction existed. Actual: {q.actual_heard or q.actual_hit or '(empty)'}"
        q.score = 0.0
        return q
    heard_match = _norm(q.what_search_heard) == _norm(q.actual_heard)
    heard_overlap = _text_overlap(q.what_search_heard, q.actual_heard)
    hit_overlap = _text_overlap(q.example_hit, q.actual_hit)
    if heard_match or (heard_overlap >= 0.6 and hit_overlap >= 0.4):
        q.verdict = "match"; q.score = 1.0; q.diff = "Prediction matched actual"
    elif heard_overlap >= 0.3 or hit_overlap >= 0.3:
        q.verdict = "partial"; q.score = 0.5
        q.diff = f"Partial: predicted '{q.what_search_heard}' / actual '{q.actual_heard}'. Hit overlap {hit_overlap:.2f}. {q.actual_notes}"
    else:
        q.verdict = "mismatch"; q.score = 0.0
        q.diff = f"MISMATCH: predicted '{q.what_search_heard}' [{q.example_hit}] but actual '{q.actual_heard}' [{q.actual_hit}]. {q.actual_notes}"
    return q

# [STRIPPED 66 bytes]
# 5. CONSTRUCTOR
# [STRIPPED 66 bytes]

def build_query(terms: TermSet, subject: str, stage: str, target: str, scope: str,
                mappings: list[dict] | None = None,
                results_index: dict | None = None) -> tuple[Query, int | None]:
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
        if subject == "charges": q = f"which criminal charges have originated from actions regarding {target}"
        elif subject == "prosecutions": q = f"which criminal prosecutions have originated from actions regarding {target}"
        elif subject == "lawsuits": q = f"which civil lawsuits have originated from actions regarding {target}"
        else:
            if stage == "charged": q = f"which individuals have been charged with crimes actions regarding {target}"
            elif stage == "sued": q = f"which civil lawsuits have originated from actions regarding {target}"
            else: q = f"which criminal {noun_map.get(stage, stage)} have originated from actions regarding {target}"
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
    heard, hit, notes, mtype, rule_idx = lookup_analysis(mappings or [], query)
    query.what_search_heard = heard
    query.example_hit = hit
    query.notes = notes
    query.match_type = mtype

    # Attach the rule index so update-mapping knows which rule to fix
    query._rule_idx = rule_idx  # type: ignore[attr-defined]

    if results_index is not None:
        row = results_index.get(("query", _norm(q)))
        if row is None:
            row = results_index.get(("components", (_norm(subject), _norm(stage), _norm(target), _norm(scope), _norm(quoted))))
        query = diff_result(query, row)
    return query, rule_idx

def generate_all(terms: TermSet, mappings=None, results_index=None) -> list[Query]:
    out = []
    for subject, stage, target, scope in product(terms.subjects, terms.stages, terms.targets, terms.scopes):
        if subject == "lawsuits" and stage != "sued": continue
        q, _ = build_query(terms, subject, stage, target, scope, mappings, results_index)
        out.append(q)
    return out

def generate_tested(terms: TermSet, mappings=None, results_index=None) -> list[Query]:
    if not terms.tested_combos:
        return generate_all(terms, mappings, results_index)
    out = []
    for c in terms.tested_combos:
        q, _ = build_query(terms, c.get("subject", "individuals"), c.get("stage", "charged"),
                           c.get("target", "planet Earth"), c.get("scope", "which"), mappings, results_index)
        out.append(q)
    return out

# [STRIPPED 66 bytes]
# 6. UPDATE-MAPPING - NEW v5
# [STRIPPED 66 bytes]
# Modes:
#   auto (default):  mismatch -> replace, no_mapping -> append new rule, partial -> keep + append note
#   conservative:    mismatch -> keep old, but add a "suggested_" column + note, no_mapping -> append
#   aggressive:      mismatch + partial -> replace, no_mapping -> append

def build_updated_mapping(
    original_mappings: list[dict],
    queries: list[Query],
    mode: str = "auto",
    timestamp: str | None = None,
) -> tuple[list[dict], dict]:
    """
    Returns (new_mappings, stats)
        - Never mutates original list in place (copies rows)
        - Keeps original rule order, appends new rules at end
        - Dedupes: if two queries would create the same new rule, keep first
    """
    ts = timestamp or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    new_mappings = [dict(r) for r in original_mappings]
    stats = {"kept": 0, "replaced": 0, "appended": 0, "partial_kept": 0, "conservative_suggested": 0}
    replaced_indices: set[int] = set()
    seen_new_keys: set[tuple] = set()

    # Index existing rules by exact key so we don't duplicate them
    for r in new_mappings:
        seen_new_keys.add((_norm(r.get("subject")), _norm(r.get("stage")), _norm(r.get("target")),
                           _norm(r.get("scope")), _norm(r.get("quoted"))))

    for q in queries:
        if q.verdict == "mismatch":
            rule_idx = getattr(q, "_rule_idx", None)
            # If it matched via fallback (no real rule), treat as append
            if rule_idx is None or q.match_type == "fallback":
                key = (_norm(q.subject), _norm(q.stage), _norm(q.target), _norm(q.scope), _norm(q.quoted))
                if key in seen_new_keys:
                    continue
                seen_new_keys.add(key)
                new_mappings.append({
                    "subject": q.subject, "stage": q.stage, "target": q.target,
                    "scope": q.scope, "quoted": q.quoted,
                    "what_search_heard": q.actual_heard, "example_hit": q.actual_hit,
                    "notes": f"Added from results {ts} - was fallback, actual differed. {q.actual_notes}".strip(),
                })
                stats["appended"] += 1
                continue

            if rule_idx in replaced_indices:
                continue  # one rule already fixed by an earlier query
            replaced_indices.add(rule_idx)

            if mode == "conservative":
                # Keep old, add suggestion columns
                new_mappings[rule_idx]["suggested_what_search_heard"] = q.actual_heard
                new_mappings[rule_idx]["suggested_example_hit"] = q.actual_hit
                new_mappings[rule_idx]["notes"] = (
                    f"{new_mappings[rule_idx].get('notes', '')} | "
                    f"SUGGESTED {ts}: actual was '{q.actual_heard}' [{q.actual_hit}]. {q.actual_notes}"
                ).strip(" |")
                stats["conservative_suggested"] += 1
            else:  # auto / aggressive
                old_heard = new_mappings[rule_idx].get("what_search_heard", "")
                new_mappings[rule_idx]["what_search_heard"] = q.actual_heard
                new_mappings[rule_idx]["example_hit"] = q.actual_hit
                new_mappings[rule_idx]["notes"] = (
                    f"{new_mappings[rule_idx].get('notes', '')} | "
                    f"CORRECTED {ts}: was '{old_heard}', actual '{q.actual_heard}'. {q.actual_notes}"
                ).strip(" |")
                stats["replaced"] += 1

        elif q.verdict == "no_mapping":
            key = (_norm(q.subject), _norm(q.stage), _norm(q.target), _norm(q.scope), _norm(q.quoted))
            if key in seen_new_keys:
                continue
            seen_new_keys.add(key)
            new_mappings.append({
                "subject": q.subject, "stage": q.stage, "target": q.target,
                "scope": q.scope, "quoted": q.quoted,
                "what_search_heard": q.actual_heard, "example_hit": q.actual_hit,
                "notes": f"Added from results {ts} - no prediction existed. {q.actual_notes}".strip(),
            })
            stats["appended"] += 1

        elif q.verdict == "partial":
            if mode == "aggressive":
                rule_idx = getattr(q, "_rule_idx", None)
                if rule_idx is not None and rule_idx not in replaced_indices:
                    replaced_indices.add(rule_idx)
                    old_heard = new_mappings[rule_idx].get("what_search_heard", "")
                    new_mappings[rule_idx]["what_search_heard"] = q.actual_heard
                    new_mappings[rule_idx]["example_hit"] = q.actual_hit
                    new_mappings[rule_idx]["notes"] = (
                        f"{new_mappings[rule_idx].get('notes', '')} | "
                        f"CORRECTED (partial) {ts}: was '{old_heard}'. {q.actual_notes}"
                    ).strip(" |")
                    stats["replaced"] += 1
                    continue
            # auto / conservative: keep original, just annotate
            rule_idx = getattr(q, "_rule_idx", None)
            if rule_idx is not None and rule_idx not in replaced_indices:
                # Don't double-annotate same rule twice
                replaced_indices.add(rule_idx)
                new_mappings[rule_idx]["notes"] = (
                    f"{new_mappings[rule_idx].get('notes', '')} | "
                    f"PARTIAL {ts}: actual '{q.actual_heard}' [{q.actual_hit}]. {q.actual_notes}"
                ).strip(" |")
                stats["partial_kept"] += 1
            else:
                stats["kept"] += 1

        else:  # match / no_result
            stats["kept"] += 1

    return new_mappings, stats

def write_mapping(mappings: list[dict], output: Path, fmt: str | None = None, dry_run: bool = False):
    fmt = (fmt or output.suffix.lstrip(".")).lower()
    if dry_run:
        print(f"\n[DRY RUN] Would write {len(mappings)} rules to {output} - not writing")
        return
    if fmt == "json":
        output.write_text(json.dumps({"mappings": mappings}, indent=2, ensure_ascii=False), encoding="utf-8")
    elif fmt in ("yaml", "yml"):
        import yaml
        output.write_text(yaml.safe_dump({"mappings": mappings}, sort_keys=False, allow_unicode=True), encoding="utf-8")
    else:
        # CSV: union of all keys, in a sensible order
        fieldnames = ["subject", "stage", "target", "scope", "quoted",
                      "what_search_heard", "example_hit", "notes",
                      "suggested_what_search_heard", "suggested_example_hit"]
        extra = sorted({k for r in mappings for k in r.keys() if k not in fieldnames})
        fieldnames += extra
        with output.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for r in mappings:
                writer.writerow({k: r.get(k, "") for k in fieldnames})
    print(f"Wrote updated mapping: {len(mappings)} rules -> {output}")

# [STRIPPED 66 bytes]
# 7. OUTPUT + SUMMARY
# [STRIPPED 66 bytes]

def write_output(queries: list[Query], output: Path, fmt: str | None = None):
    fmt = (fmt or output.suffix.lstrip(".")).lower()
    if fmt == "json":
        # Strip private _rule_idx before serializing
        rows = []
        for q in queries:
            d = asdict(q)
            d.pop("_rule_idx", None)
            rows.append(d)
        output.write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
    elif fmt in ("txt", "text", "list"):
        output.write_text("\n".join(q.generated_query for q in queries), encoding="utf-8")
    else:
        with output.open("w", newline="", encoding="utf-8") as f:
            # Build fieldnames from dataclass, excluding private attr
            fieldnames = [k for k in asdict(queries[0]).keys() if not k.startswith("_")] if queries else []
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for q in queries:
                d = asdict(q)
                d.pop("_rule_idx", None)
                writer.writerow(d)
    print(f"Wrote {len(queries)} queries to {output}")

def print_summary(queries: list[Query]):
    counts: dict[str, int] = {}
    for q in queries:
        counts[q.verdict or "no_diff"] = counts.get(q.verdict or "no_diff", 0) + 1
    scored = [q for q in queries if q.verdict in ("match", "partial", "mismatch")]
    avg = sum(q.score for q in scored) / len(scored) if scored else 0.0
    print("\n--- DIFF SUMMARY ---")
    print(f"Total queries: {len(queries)}")
    for verdict, n in sorted(counts.items()):
        print(f"  {verdict}: {n}")
    if scored:
        print(f"Mapping accuracy (scored only): {avg:.0%}  ({sum(q.score for q in scored):.1f} / {len(scored)})")
    for q in queries:
        if q.verdict == "mismatch":
            print(f"\n  X {q.generated_query}\n    predicted: {q.what_search_heard} [{q.example_hit}]\n    actual:    {q.actual_heard} [{q.actual_hit}]")
    for q in queries:
        if q.verdict == "no_mapping":
            print(f"\n  ? {q.generated_query} -> {q.actual_heard or q.actual_hit}")

# [STRIPPED 66 bytes]
# 8. CLI
# [STRIPPED 66 bytes]

def main():
    p = argparse.ArgumentParser(description="Search Query Constructor v5 - with update-mapping")
    p.add_argument("--input", "-i", required=True)
    p.add_argument("--mapping", "-m", default=None)
    p.add_argument("--results", "-r", default=None)
    p.add_argument("--format", "-f", default=None)
    p.add_argument("--mapping-format", default=None)
    p.add_argument("--results-format", default=None)
    p.add_argument("--output", "-o", default="query_constructor.csv")
    p.add_argument("--output-format", default=None)
    p.add_argument("--mode", default="all", choices=["all", "tested"])
    p.add_argument("--only", default=None, choices=["mismatch", "partial", "match", "no_mapping", "no_result"])
    # NEW v5
    p.add_argument("--update-mapping", default=None, help="Write corrected mapping to this file (e.g. mapping_v2.csv)")
    p.add_argument("--update-mapping-format", default=None, help="csv / json / yaml")
    p.add_argument("--update-mode", default="auto", choices=["auto", "conservative", "aggressive"],
                   help="auto: mismatch->replace, no_mapping->append, partial->keep+note | conservative: mismatch->suggest only | aggressive: partial also replaces")
    p.add_argument("--dry-run", action="store_true", help="Show what update-mapping would do, don't write it")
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

    # Build updated mapping BEFORE filtering by --only, so it sees all verdicts
    if args.update_mapping:
        if not args.results:
            print("WARNING: --update-mapping needs --results to have anything to learn from", file=sys.stderr)
        else:
            new_mappings, stats = build_updated_mapping(mappings, queries, mode=args.update_mode)
            print(f"\n--- UPDATE-MAPPING ({args.update_mode}) ---")
            print(f"  kept: {stats['kept']} | replaced: {stats['replaced']} | appended: {stats['appended']} | "
                  f"partial_kept: {stats['partial_kept']} | conservative_suggested: {stats['conservative_suggested']}")
            print(f"  {len(mappings)} -> {len(new_mappings)} rules")
            write_mapping(new_mappings, Path(args.update_mapping), args.update_mapping_format, dry_run=args.dry_run)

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

## Example Round-Trip

### 1. Start

```csv
# mapping.csv
subject,stage,target,scope,quoted,what_search_heard,example_hit,notes
individuals,acquitted,planet Earth,which,no,Climate-necessity acquittals,Kingsnorth Six acquitted for defending Earth,
```

### 2. Run a search, paste back actual

```csv
# results.csv
subject,stage,target,scope,quoted,actual_heard,actual_hit,actual_notes
individuals,acquitted,planet Earth,which,no,Famous verdicts NOT climate acquittals,Lizzie Borden; OJ Simpson,No Kingsnorth in top results this time
individuals,charged,Earth or anybody,which,no,Environmental endangerment statutes,Oregon: places another person in imminent danger,
```

Second row has **no mapping rule** — that’s a `no_mapping` discovery.

### 3. Update the mapping

```bash
python query_constructor_v5.py \
  --input terms.csv \
  --mapping mapping.csv \
  --results results.csv \
  --update-mapping mapping_v2.csv
```

### 4. `mapping_v2.csv` — corrected

```csv
subject,stage,target,scope,quoted,what_search_heard,example_hit,notes
individuals,acquitted,planet Earth,which,no,Famous verdicts NOT climate acquittals,Lizzie Borden; OJ Simpson,CORRECTED 2026-12-25T...: was 'Climate-necessity acquittals' - actual 'Famous verdicts NOT climate acquittals'. No Kingsnorth in top results this time
individuals,charged,Earth or anybody,which,no,Environmental endangerment statutes,Oregon: places another person in imminent danger,Added from results 2026-12-25T... - no prediction existed.
```

### 5. Next round, use the corrected file

```bash
python query_constructor_v5.py --input terms.csv --mapping mapping_v2.csv --results results_round2.csv --update-mapping mapping_v3.csv
```

---

## `--update-mode` Options

| Mode | `mismatch` | `partial` | `no_mapping` |
| --- | --- | --- | --- |
| `auto` *(default)* | **Replace** predicted with actual | Keep original + append `PARTIAL ...` note | **Append** new rule |
| `conservative` | Keep original, add `suggested_what_search_heard` / `suggested_example_hit` columns + note | Keep + note | Append new rule |
| `aggressive` | Replace | **Replace** too | Append new rule |

## Safety

- **Never overwrites your original** — `--update-mapping` writes to a *new* file (`mapping_v2.csv`), your `mapping.csv` stays untouched
- **Dedupes** — two queries that would create the same new rule only create one
- **One rule, one fix** — if two queries match the same wildcard rule, only the first fixes it
- **`--dry-run`** — shows counts, doesn’t write:

```bash
python query_constructor_v5.py --input terms.csv --mapping mapping.csv --results results.csv --update-mapping mapping_v2.csv --dry-run
```
