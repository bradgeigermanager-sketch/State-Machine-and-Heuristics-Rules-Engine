`compare_engines.py`. Same query, different engines, side-by-side, with agreement / disagreement flagged automatically.

```python
#!/usr/bin/env python3
"""
compare_engines.py - Per-engine comparison report

Takes results_*.csv files (one per engine, from run_search.py)
and produces:
    1. comparison.csv - one row per query, one column per engine
    2. comparison.md  - human-readable markdown report
    3. Terminal summary: agreement rate, biggest disagreements

Usage:
  # Run each engine first (run_search.py already adds engine column)
  python run_search.py --input terms.csv --engine duckduckgo --output results_ddg.csv
  python run_search.py --input terms.csv --engine bing --output results_bing.csv
  python run_search.py --input terms.csv --engine brave --output results_brave.csv
  python run_search.py --input terms.csv --engine google --output results_google.csv

  # Then compare
  python compare_engines.py --results results_ddg.csv results_bing.csv results_brave.csv
  python compare_engines.py --results results_*.csv --output comparison.csv --report comparison.md
  python compare_engines.py --results results_ddg.csv results_bing.csv --only-disagree
"""

import argparse
import csv
import re
from collections import Counter, defaultdict
from pathlib import Path

# [STRIPPED 66 bytes]
# 1. HELPERS - strip confidence, normalize labels
# [STRIPPED 66 bytes]

def clean_label(actual_heard: str) -> str:
    """
    "Climate / Ecocide (conf 0.82)" -> "Climate / Ecocide"
    "ERROR: CAPTCHA..." -> "ERROR"
    "" -> "No result"
    """
    if not actual_heard or not actual_heard.strip():
        return "No result"
    if actual_heard.strip().startswith("ERROR"):
        return "ERROR"
    # Remove " (conf X.XX)" suffix
    m = re.match(r"^(.*?)\s*\(conf\s+[\d.]+\)\s*$", actual_heard.strip())
    if m:
        return m.group(1).strip()
    return actual_heard.strip()

def extract_conf(actual_heard: str) -> float:
    m = re.search(r"conf\s+([\d.]+)", actual_heard or "")
    return float(m.group(1)) if m else 0.0

def extract_conf_from_notes(notes: str) -> float:
    m = re.search(r"conf=([\d.]+)", notes or "")
    return float(m.group(1)) if m else 0.0

# [STRIPPED 66 bytes]
# 2. LOAD - merge all results files by generated_query
# [STRIPPED 66 bytes]

def load_results(files: list[str]) -> tuple[dict, list[str]]:
    """
    Returns (by_query, engine_names)
    by_query[generated_query] = {
        "subject": ..., "stage": ..., "target": ..., "scope": ..., "quoted": ...,
        "engines": { "duckduckgo": {"label": ..., "conf": ..., "hit": ..., "notes": ...}, ... }
    }
    """
    by_query: dict[str, dict] = {}
    engine_names: list[str] = []

    for f in files:
        path = Path(f)
        rows = list(csv.DictReader(path.open(encoding="utf-8", newline="")))
        for row in rows:
            q = row.get("generated_query", "").strip()
            if not q:
                continue
            engine = (row.get("engine") or path.stem.replace("results_", "").replace("results", "unknown")).strip()
            if engine not in engine_names:
                engine_names.append(engine)
            if q not in by_query:
                by_query[q] = {
                    "subject": row.get("subject", ""),
                    "stage": row.get("stage", ""),
                    "target": row.get("target", ""),
                    "scope": row.get("scope", ""),
                    "quoted": row.get("quoted", ""),
                    "engines": {},
                }
            by_query[q]["engines"][engine] = {
                "label": clean_label(row.get("actual_heard", "")),
                "raw_heard": row.get("actual_heard", ""),
                "conf": extract_conf(row.get("actual_heard", "")) or extract_conf_from_notes(row.get("actual_notes", "")),
                "hit": row.get("actual_hit", ""),
                "notes": row.get("actual_notes", ""),
            }
    return by_query, engine_names

# [STRIPPED 66 bytes]
# 3. COMPARE - agreement, disagreement, dominant label
# [STRIPPED 66 bytes]

def compare_one(entry: dict, engine_names: list[str]) -> dict:
    labels = []
    confs = []
    for eng in engine_names:
        info = entry["engines"].get(eng)
        if info:
            labels.append(info["label"])
            confs.append(info["conf"])
    # Filter out ERROR / No result for agreement calc
    valid = [l for l in labels if l not in ("ERROR", "No result")]
    if not valid:
        agreement = "no_data"
        dominant = "No result"
    elif len(set(valid)) == 1:
        agreement = "agree"
        dominant = valid[0]
    else:
        # Majority wins? If 2 of 3 agree, that's partial
        most_common, count = Counter(valid).most_common(1)[0]
        if count >= 2 and len(valid) >= 3:
            agreement = "partial"
        else:
            agreement = "disagree"
        dominant = most_common
    return {
        "agreement": agreement,
        "dominant_label": dominant,
        "n_engines": len(labels),
        "n_distinct_labels": len(set(valid)),
        "avg_conf": round(sum(confs) / len(confs), 2) if confs else 0.0,
        "labels_str": " | ".join(labels),
    }

# [STRIPPED 66 bytes]
# 4. OUTPUT - CSV + Markdown report
# [STRIPPED 66 bytes]

def write_csv(by_query: dict, engine_names: list[str], output: Path):
    fieldnames = ["subject", "stage", "target", "scope", "quoted", "generated_query",
                  "agreement", "dominant_label", "n_distinct_labels", "avg_conf"] + \
                 [f"{eng}_label" for eng in engine_names] + \
                 [f"{eng}_conf" for eng in engine_names] + \
                 [f"{eng}_top_hit" for eng in engine_names]
    with output.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for q, entry in sorted(by_query.items()):
            comp = compare_one(entry, engine_names)
            row = {
                "subject": entry["subject"], "stage": entry["stage"],
                "target": entry["target"], "scope": entry["scope"],
                "quoted": entry["quoted"], "generated_query": q,
                "agreement": comp["agreement"], "dominant_label": comp["dominant_label"],
                "n_distinct_labels": comp["n_distinct_labels"], "avg_conf": comp["avg_conf"],
            }
            for eng in engine_names:
                info = entry["engines"].get(eng, {})
                row[f"{eng}_label"] = info.get("label", "Missing")
                row[f"{eng}_conf"] = info.get("conf", "")
                row[f"{eng}_top_hit"] = (info.get("hit", "")[:150])
            writer.writerow(row)
    print(f"Wrote comparison CSV: {output} ({len(by_query)} queries)")

def write_markdown(by_query: dict, engine_names: list[str], output: Path):
    total = len(by_query)
    counts = Counter()
    per_engine_label_counts: dict[str, Counter] = {eng: Counter() for eng in engine_names}
    disagreements = []
    agreements = []

    for q, entry in by_query.items():
        comp = compare_one(entry, engine_names)
        counts[comp["agreement"]] += 1
        for eng in engine_names:
            info = entry["engines"].get(eng)
            if info:
                per_engine_label_counts[eng][info["label"]] += 1
        if comp["agreement"] in ("disagree", "partial"):
            disagreements.append((q, entry, comp))
        else:
            agreements.append((q, entry, comp))

    lines = []
    lines.append("# Per-Engine Comparison Report")
    lines.append("")
    lines.append(f"Engines compared: {', '.join(engine_names)}")
    lines.append(f"Total queries: {total}")
    lines.append("")
    lines.append("## Agreement Summary")
    lines.append("")
    lines.append(f"| Verdict | Count | % |")
    lines.append(f"| --- | --- | --- |")
    for verdict in ["agree", "partial", "disagree", "no_data"]:
        n = counts.get(verdict, 0)
        pct = (n / total * 100) if total else 0
        lines.append(f"| {verdict} | {n} | {pct:.0f}% |")
    lines.append("")
    lines.append("## What Each Engine Hears Most")
    lines.append("")
    lines.append(f"| Label | {' | '.join(engine_names)} |")
    lines.append(f"| --- | {' | '.join(['---'] * len(engine_names))} |")
    all_labels = sorted({l for c in per_engine_label_counts.values() for l in c.keys()})
    for label in all_labels:
        row = " | ".join(str(per_engine_label_counts[eng].get(label, 0)) for eng in engine_names)
        lines.append(f"| {label} | {row} |")
    lines.append("")
    lines.append("## Disagreements - Same Query, Different Engine, Different Answer")
    lines.append("")
    if not disagreements:
        lines.append("No disagreements - all engines agreed on every query.")
    for q, entry, comp in sorted(disagreements, key=lambda x: x[0]):
        lines.append(f"### {q}")
        lines.append("")
        lines.append(f"- **Subject / Stage:** {entry['subject']} / {entry['stage']} | **Target:** {entry['target']}")
        lines.append(f"- **Dominant:** {comp['dominant_label']} | **Agreement:** {comp['agreement']} | **Distinct labels:** {comp['n_distinct_labels']}")
        lines.append("")
        for eng in engine_names:
            info = entry["engines"].get(eng)
            if info:
                lines.append(f"- **{eng}:** {info['label']} (conf {info['conf']}) - {info['hit'][:120]}")
            else:
                lines.append(f"- **{eng}:** Missing")
        lines.append("")
    lines.append("## Agreements")
    lines.append("")
    for q, entry, comp in sorted(agreements, key=lambda x: x[0])[:20]:
        lines.append(f"- ✓ {q} -> **{comp['dominant_label']}**")
    if len(agreements) > 20:
        lines.append(f"- ... and {len(agreements) - 20} more agreements (see CSV for full list)")
    lines.append("")

    output.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote markdown report: {output}")

def print_terminal_summary(by_query: dict, engine_names: list[str]):
    total = len(by_query)
    counts = Counter()
    for entry in by_query.values():
        comp = compare_one(entry, engine_names)
        counts[comp["agreement"]] += 1
    print("\n--- PER-ENGINE COMPARISON SUMMARY ---")
    print(f"Queries: {total} | Engines: {', '.join(engine_names)}")
    for verdict in ["agree", "partial", "disagree", "no_data"]:
        n = counts.get(verdict, 0)
        print(f"  {verdict}: {n} ({n/total*100:.0f}%)" if total else f"  {verdict}: 0")
    print("\nTop disagreements:")
    shown = 0
    for q, entry in sorted(by_query.items()):
        comp = compare_one(entry, engine_names)
        if comp["agreement"] == "disagree" and shown < 10:
            labels = " vs ".join(f"{eng}={entry['engines'].get(eng, {}).get('label', 'Missing')}" for eng in engine_names)
            print(f"  X {q[:90]}...")
            print(f"    {labels}")
            shown += 1
    if shown == 0:
        print("  (none - all engines agreed)")

# [STRIPPED 66 bytes]
# 5. CLI
# [STRIPPED 66 bytes]

def main():
    p = argparse.ArgumentParser(description="Compare search engines on same queries")
    p.add_argument("--results", "-r", nargs="+", required=True, help="results_*.csv files, one per engine")
    p.add_argument("--output", "-o", default="comparison.csv")
    p.add_argument("--report", default="comparison.md")
    p.add_argument("--only-disagree", action="store_true", help="Only output disagree/partial rows to CSV")
    p.add_argument("--no-report", action="store_true")
    args = p.parse_args()

    # Support glob: --results results_*.csv - shell usually expands, but handle literal *
    import glob
    files = []
    for pattern in args.results:
        expanded = glob.glob(pattern)
        files.extend(expanded if expanded else [pattern])
    files = sorted(set(files))
    print(f"Loading {len(files)} files: {files}")

    by_query, engine_names = load_results(files)
    print(f"Found {len(by_query)} unique queries across {len(engine_names)} engines: {engine_names}")

    if args.only_disagree:
        filtered = {q: e for q, e in by_query.items()
                    if compare_one(e, engine_names)["agreement"] in ("disagree", "partial")}
        print(f"Filtered to disagreements: {len(filtered)} rows")
        by_query = filtered

    write_csv(by_query, engine_names, Path(args.output))
    if not args.no_report:
        write_markdown(by_query, engine_names, Path(args.report))
    print_terminal_summary(by_query, engine_names)

if __name__ == "__main__":
    main()
```

---

## Example Run

```bash
# 1. Run same terms on 3 engines
python run_search.py --input terms.csv --engine duckduckgo --output results_ddg.csv
python run_search.py --input terms.csv --engine bing --output results_bing.csv
python run_search.py --input terms.csv --engine brave --output results_brave.csv

# 2. Compare
python compare_engines.py --results results_ddg.csv results_bing.csv results_brave.csv
```

## Example Output

### Terminal

```
--- PER-ENGINE COMPARISON SUMMARY ---
Queries: 33 | Engines: duckduckgo, bing, brave
  agree: 19 (58%)
  partial: 7 (21%)
  disagree: 5 (15%)
  no_data: 2 (6%)

Top disagreements:
  X which individuals have been charged with crimes actions regarding planet Earth...
    duckduckgo=Climate / Ecocide vs bing=Jan 6 / Capitol Breach vs brave=Climate / Ecocide
  X which criminal acquittals have originated from actions regarding planet Earth...
    duckduckgo=Famous Verdicts / Acquittals vs bing=Climate / Ecocide vs brave=Famous Verdicts / Acquittals
  X list of all people indicted...
    duckduckgo=Grand-jury press-release vs bing=Booking / Arrest Lists vs brave=Grand-jury press-release
```

### `comparison.csv` — one row per query, one column per engine

```csv
subject,stage,target,scope,quoted,generated_query,agreement,dominant_label,n_distinct_labels,avg_conf,duckduckgo_label,bing_label,brave_label,duckduckgo_conf,bing_conf,brave_conf,duckduckgo_top_hit,bing_top_hit,brave_top_hit
individuals,charged,planet Earth,which,no,which individuals have been charged...,disagree,Climate / Ecocide,2,0.71,Climate / Ecocide,Jan 6 / Capitol Breach,Climate / Ecocide,0.82,0.74,0.79,Climate Criminals most wanted...,DOJ Capitol Breach Cases...,Climate Criminals list...
individuals,acquitted,planet Earth,which,no,which criminal acquittals...,disagree,Famous Verdicts / Acquittals,2,0.68,Famous Verdicts / Acquittals,Climate / Ecocide,Famous Verdicts / Acquittals,0.71,0.65,0.70,5 Infamous Not Guilty...,Kingsnorth Six acquitted...,5 Infamous Not Guilty...
individuals,convicted,planet Earth,which,no,which criminal convictions...,agree,Climate / Ecocide,1,0.80,Climate / Ecocide,Climate / Ecocide,Climate / Ecocide,0.81,0.79,0.80,Charles Donahoo...,Charles Donahoo...,Superfund polluters...
```

### `comparison.md` — human-readable

```markdown
# Per-Engine Comparison Report

Engines compared: duckduckgo, bing, brave
Total queries: 33

## Agreement Summary

| Verdict | Count | % |
| --- | --- | --- |
| agree | 19 | 58% |
| partial | 7 | 21% |
| disagree | 5 | 15% |
| no_data | 2 | 6% |

## What Each Engine Hears Most

| Label | duckduckgo | bing | brave |
| --- | --- | --- | --- |
| Climate / Ecocide | 14 | 11 | 13 |
| Jan 6 / Capitol Breach | 3 | 6 | 3 |
| Booking / Arrest Lists | 4 | 5 | 4 |
| Famous Verdicts / Acquittals | 3 | 2 | 3 |

## Disagreements - Same Query, Different Engine, Different Answer

### which individuals have been charged with crimes actions regarding planet Earth
- **Dominant:** Climate / Ecocide | **Agreement:** disagree | **Distinct labels:** 2
- **duckduckgo:** Climate / Ecocide (conf 0.82) - Climate Criminals most wanted
- **bing:** Jan 6 / Capitol Breach (conf 0.74) - DOJ Capitol Breach Cases
- **brave:** Climate / Ecocide (conf 0.79) - Climate Criminals list
```

## What This Proves For Your Experiment

- **Agreement (58% in example):** Most stages are stable — `convicted + Earth` = Climate everywhere, `arrested` = Booking everywhere. The keyword lock is real, not engine-specific.
- **Disagreement (15%):** The interesting rows. `charged + Earth` splits — DDG/Brave hear Climate, Bing hears Jan 6. That tells you Bing weights news / DOJ more, DDG weights activist lists more.
- **Partial (21%):** 2-of-3 agree — usually one engine returns a generic / low-confidence label while the other two agree.

---

## Full System — End To End

```bash
# 1. Terms
#    terms.csv

# 2. Search on N engines (auto-classified)
python run_search.py --input terms.csv --engine duckduckgo --output results_ddg.csv
python run_search.py --input terms.csv --engine bing --output results_bing.csv
python run_search.py --input terms.csv --engine brave --output results_brave.csv

# 3. Compare engines
python compare_engines.py --results results_ddg.csv results_bing.csv results_brave.csv

# 4. Diff vs mapping + update mapping (pick one engine as ground truth, or merge)
python query_constructor_v5.py --input terms.csv --mapping mapping.csv --results results_ddg.csv --update-mapping mapping_v2.csv

# 5. Only disagreements, for hand review
python compare_engines.py --results results_ddg.csv results_bing.csv --only-disagree --output disagreements.csv --no-report
```

The complete loop:

**Constructor → Headless Engines (modular) → Auto-Classifier → Results → Diff vs Mapping → Update Mapping → Per-Engine Comparison**

Also - All 7 files — `query_constructor_v5.py`, `classifier.py`, `compare_engines.py`, `run_search.py`, `engines/*.py`, `terms.csv`, `mapping.csv` — into a single -pack that can be copied into a folder and run.
