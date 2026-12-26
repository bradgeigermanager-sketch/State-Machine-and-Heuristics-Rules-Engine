```python
# classifier.py
"""
Auto-classifier: titles + snippets -> actual_heard label

Usage:
  from classifier import classify, classify_response

  label, confidence, evidence = classify(title, snippet)
  # -> ("Climate / Ecocide", 0.92, ["climate", "ecocide", "earth"])

Rules are data, not code - edit CLASSIFIER_RULES to add a new label
without touching the scoring logic.
"""

import re
from dataclasses import dataclass

@dataclass
class LabelRule:
    label: str
    # (keyword/phrase, weight) - higher = stronger signal
    keywords: list[tuple[str, float]]
    # If ANY of these appear, boost heavily - they are near-unique
    strong_markers: list[str] | None = None
    # If ANY appear, this label is excluded even if keywords match
    exclude_if: list[str] | None = None

# [STRIPPED 66 bytes]
# RULES - edit this table to teach it new labels
# Order matters only for tie-breaking. Higher total score wins.
# [STRIPPED 66 bytes]

CLASSIFIER_RULES: list[LabelRule] = [
    LabelRule(
        label="Climate / Ecocide",
        keywords=[
            ("climate", 2.0), ("ecocide", 4.0), ("global warming", 3.0),
            ("fossil fuel", 2.5), ("greenhouse", 2.0), ("carbon", 1.5),
            ("planet earth", 2.0), ("mother earth", 3.0),
            ("environmental crime", 3.0), ("environmental violation", 3.0),
            ("pollution", 2.0), ("polluter", 2.5),
            ("future generations", 2.5), ("extinction rebellion", 3.0),
            ("kingsnorth", 4.0), ("climate criminal", 4.0),
        ],
        strong_markers=["ecocide", "climate criminal", "kingsnorth"],
    ),
    LabelRule(
        label="Climate Litigation",
        keywords=[
            ("v. exxon", 4.0), ("v. american electric", 4.0),
            ("kivalina", 4.0), ("urgenda", 4.0), ("klimaseniorinnen", 4.0),
            ("comer v.", 3.5), ("connecticut v.", 3.5),
            ("climate lawsuit", 3.0), ("climate litigation", 3.5),
            ("sued over climate", 3.0), ("climate case", 2.0),
        ],
        strong_markers=["kivalina", "urgenda", "klimaseniorinnen", "climate litigation"],
    ),
    LabelRule(
        label="Jan 6 / Capitol Breach",
        keywords=[
            ("jan 6", 4.0), ("january 6", 4.0), ("capitol breach", 4.0),
            ("capitol riot", 3.5), ("insurrection", 2.5),
            ("doj capitol", 3.0), ("capitol defendant", 3.0),
        ],
        strong_markers=["jan 6", "january 6", "capitol breach"],
    ),
    LabelRule(
        label="Booking / Arrest Lists",
        keywords=[
            ("booking", 3.0), ("mugshot", 3.5), ("arrest log", 3.0),
            ("arrested in", 2.0), ("recently arrested", 2.5),
            ("inmate", 2.0), ("jail roster", 3.0),
            ("location of arrest", 4.0),
        ],
        strong_markers=["mugshot", "booking", "location of arrest"],
    ),
    LabelRule(
        label="A-to-Z / Lawyer Lists",
        keywords=[
            ("list of criminal charges", 4.0), ("types of criminal charges", 3.5),
            ("findlaw", 2.5), ("criminal charges a to z", 4.0),
            ("most common criminal charges", 3.0),
            ("assault", 1.0), ("burglary", 1.0), ("arson", 1.0),
        ],
        strong_markers=["findlaw", "list of criminal charges"],
        exclude_if=["climate", "ecocide", "environmental"],
    ),
    LabelRule(
        label="DOJ / Institutional Counts",
        keywords=[
            ("department of justice", 3.0), ("doj", 2.0),
            ("environmental crimes section", 4.0),
            ("chronological list", 3.0), ("indictments since", 2.5),
            ("epa criminal", 3.0), ("epa enforcement", 2.5),
            ("fiscal year 2025", 2.0),
        ],
        strong_markers=["environmental crimes section", "chronological list"],
    ),
    LabelRule(
        label="ICC / International Criminal Court",
        keywords=[
            ("international criminal court", 4.0), ("icc", 2.0),
            ("rome statute", 3.0), ("crimes against humanity", 3.5),
            ("fatou bensouda", 3.5), ("the hague", 2.0),
            ("prosecutor", 1.0),
        ],
        strong_markers=["international criminal court", "rome statute"],
    ),
    LabelRule(
        label="Famous Verdicts / Acquittals",
        keywords=[
            ("not guilty", 2.5), ("acquitted", 2.5),
            ("famous", 1.5), ("infamous", 1.5),
            ("lizzie borden", 4.0), ("o.j. simpson", 4.0), ("oj simpson", 4.0),
            ("wrongful conviction", 3.0), ("exonerated", 3.0),
            ("not guilty verdict", 3.5),
        ],
        strong_markers=["lizzie borden", "o.j. simpson", "wrongful conviction"],
    ),
    LabelRule(
        label="Curated Lists by Type",
        keywords=[
            ("list of cybercriminals", 4.0), ("list of politicians convicted", 4.0),
            ("list of", 1.0), ("infamous americans", 3.0),
            ("cybercriminal", 2.5),
        ],
        strong_markers=["list of cybercriminals", "list of politicians"],
    ),
    LabelRule(
        label="Sentencing Law",
        keywords=[
            ("sentencing", 2.5), ("sentenced to", 2.0),
            ("10-20 years", 2.0), ("life imprisonment", 2.0),
            ("eu sanctions", 2.5), ("penalty", 1.0),
        ],
        strong_markers=["sentencing"],
    ),
    LabelRule(
        label="Accidental Collision / Spam",
        keywords=[
            ("marvel", 3.0), ("satan", 3.0), ("tva", 2.0),
            ("space-time continuum", 4.0), ("streaming", 1.5),
            ("planet earth news network", 4.0),
            ("not a robot", 3.0),
        ],
        strong_markers=["space-time continuum", "planet earth news network", "satan was arrested"],
    ),
    LabelRule(
        label="Ecoterrorism / Green Scare",
        keywords=[
            ("ecoterrorism", 4.0), ("green scare", 3.5),
            ("earth liberation front", 4.0), ("elf", 1.0),
            ("animal liberation", 2.5), ("sabotage", 1.5),
        ],
        strong_markers=["ecoterrorism", "green scare", "earth liberation front"],
    ),
]

# [STRIPPED 66 bytes]
# SCORING
# [STRIPPED 66 bytes]

def _normalize(text: str) -> str:
    return re.sub(r"[^a-z0-9 ]", " ", text.lower())

def score_one(text: str, rule: LabelRule) -> tuple[float, list[str]]:
    """Score one rule against text. Returns (score, matched_keywords)."""
    norm = _normalize(text)
    if rule.exclude_if and any(_normalize(e) in norm for e in rule.exclude_if):
        return 0.0, []
    score = 0.0
    matched = []
    for kw, weight in rule.keywords:
        if _normalize(kw) in norm:
            score += weight
            matched.append(kw)
    if rule.strong_markers and any(_normalize(m) in norm for m in rule.strong_markers):
        score += 5.0
        matched.append("[strong_marker]")
    return score, matched

def classify(title: str, snippet: str = "") -> tuple[str, float, list[str]]:
    """
    Classify a SINGLE result.
    Returns (label, confidence 0..1, evidence_keywords)
    Confidence = score / (score + 4) - so 4 points = 0.5, 12 points = 0.75
    """
    text = f"{title} {snippet}"
    best_label = "Unclassified"
    best_score = 0.0
    best_evidence: list[str] = []
    for rule in CLASSIFIER_RULES:
        score, matched = score_one(text, rule)
        if score > best_score:
            best_score, best_label, best_evidence = score, rule.label, matched
    if best_score < 1.5:
        return "Unclassified", 0.0, []
    confidence = best_score / (best_score + 4.0)
    return best_label, round(confidence, 2), best_evidence

def classify_response(results: list, top_n: int = 5) -> tuple[str, float, str]:
    """
    Classify a WHOLE search response (top N results).
    Returns (dominant_label, avg_confidence, evidence_summary)
    - Counts votes per label, weighted by position (result #1 counts more)
    - Dominant label = highest weighted vote
    """
    if not results:
        return "No results returned", 0.0, ""
    votes: dict[str, float] = {}
    conf_sum: dict[str, float] = {}
    evidence: dict[str, list[str]] = {}
    for i, r in enumerate(results[:top_n]):
        # Position weight: 1.0, 0.8, 0.6, 0.4, 0.2...
        pos_weight = max(1.0 - (i * 0.2), 0.2)
        title = getattr(r, "title", "")
        snippet = getattr(r, "snippet", "")
        label, conf, ev = classify(title, snippet)
        if label == "Unclassified":
            continue
        votes[label] = votes.get(label, 0) + pos_weight
        conf_sum[label] = conf_sum.get(label, 0) + conf * pos_weight
        evidence.setdefault(label, []).extend(ev)
    if not votes:
        return "Unclassified", 0.0, ""
    dominant = max(votes, key=votes.get)
    total_votes = sum(votes.values())
    avg_conf = conf_sum[dominant] / votes[dominant] if votes[dominant] else 0.0
    # Share = how dominant is it? 1.0 = all results same label
    share = votes[dominant] / total_votes if total_votes else 0.0
    # Final confidence = avg_conf * share
    final_conf = round(avg_conf * (0.5 + 0.5 * share), 2)
    ev_unique = sorted(set(evidence.get(dominant, [])))[:6]
    return dominant, final_conf, "; ".join(ev_unique)

# [STRIPPED 66 bytes]
# CLI test: python classifier.py "Climate Criminals list" "crimes against Earth"
# [STRIPPED 66 bytes]
if __name__ == "__main__":
    import sys
    title = sys.argv[1] if len(sys.argv) > 1 else "Climate Criminals most wanted list"
    snippet = sys.argv[2] if len(sys.argv) > 2 else "crimes against future generations and the Earth"
    print(classify(title, snippet))
```

---

## Updated `run_search.py` — Now Auto-Labels

Only 3 lines change — replace the manual `summarize_response` with the classifier:

```python
# run_search.py - v2 (classifier integration)
# ... same imports as before, plus:
from classifier import classify_response

def summarize_response(resp) -> tuple[str, str, str]:
    """
    Returns (actual_heard, actual_hit, actual_notes)
    actual_heard is now the AUTO label, not raw titles.
    """
    if resp.error:
        return f"ERROR: {resp.error}", "", f"error={resp.error}"
    if not resp.results:
        return "No results returned", "", "n_results=0"

    # NEW: auto-classify the whole response
    label, confidence, evidence = classify_response(resp.results, top_n=5)

    # actual_heard = label + confidence - this is what v5 diffs against mapping
    actual_heard = f"{label} (conf {confidence})"
    # actual_hit = top titles, for human verification
    actual_hit = " | ".join(r.title for r in resp.results[:3])
    actual_notes = f"n_results={len(resp.results)} | evidence=[{evidence}] | conf={confidence}"
    return actual_heard, actual_hit, actual_notes
```

And in the loop, unpack 3 values instead of 2:

```python
# Before:
#   heard, hit = summarize_response(resp)
# After:
heard, hit, notes = summarize_response(resp)
rows.append({
    # ... same fields ...
    "actual_heard": heard,
    "actual_hit": hit,
    "actual_notes": notes,  # was: f"error=... / n_results=..."
})
```

---

## Example Output — Before vs After

### Before (manual)

```csv
generated_query,actual_heard,actual_hit
which individuals have been charged...,Climate Criminals list; Jan 6 defendants; DOJ...,
```

You had to read that and label it yourself.

### After (auto)

```csv
generated_query,actual_heard,actual_hit,actual_notes
which individuals have been charged with crimes actions regarding planet Earth,Climate / Ecocide (conf 0.82),Climate Criminals most wanted list | ... ,n_results=10 | evidence=[climate; climate criminal; earth] | conf=0.82
which criminal acquittals have originated from actions regarding planet Earth,Famous Verdicts / Acquittals (conf 0.71),5 Infamous Not Guilty Verdicts | Lizzie Borden...,n_results=10 | evidence=[not guilty; famous; lizzie borden] | conf=0.71
list of all people arrested,Booking / Arrest Lists (conf 0.88),Ohio offenders arrested | Booking...,n_results=10 | evidence=[booking; arrested in] | conf=0.88
"charged with crimes" "planet Earth",Accidental Collision / Spam (conf 0.79),Marvel TVA Charged... | Satan was arrested...,n_results=10 | evidence=[marvel; satan] | conf=0.79
```

Now `actual_heard` is a clean label that v5 can diff directly against `what_search_heard` in your mapping.

---

## Full Loop — Now Zero Hand-Labeling

```bash
# 1. Run search on an engine - classifier auto-labels every row
python run_search.py --input terms.csv --engine duckduckgo --output results_ddg.csv

# 2. Diff: predicted mapping vs auto-classified actual
python query_constructor_v5.py \
  --input terms.csv \
  --mapping mapping.csv \
  --results results_ddg.csv \
  --update-mapping mapping_v2.csv \
  --output report_ddg.csv

# 3. Check accuracy - classifier confidence is in actual_notes
#    Low conf (<0.5) = classifier unsure, check that row by hand
python -c "
import csv
rows = list(csv.DictReader(open('results_ddg.csv')))
low = [r for r in rows if 'conf=0' in r['actual_notes'] or 'conf=0.3' in r['actual_notes'] or 'conf=0.4' in r['actual_notes']]
print(f'{len(low)} low-confidence rows to check by hand')
for r in low: print(r['generated_query'], '->', r['actual_heard'])
"
```

## How To Teach It A New Label

Add one block to `CLASSIFIER_RULES` — no code change:

```python
LabelRule(
    label="My New Label",
    keywords=[
        ("my keyword", 3.0),
        ("another phrase", 2.0),
    ],
    strong_markers=["unique phrase that proves it"],
    exclude_if=["word that rules it out"],
),
```

Then re-run `run_search.py` — all old results get re-labeled with the new rule.

---

## What The Classifier *Can’t* Do Yet

- **Nuance:** “Climate Criminals” vs “Climate Litigation” are close — if a page has both words, it picks the higher score. That’s why `confidence` and `evidence` are saved — check any row with `conf < 0.5` by hand.
- **Sarcasm / negation:** “Not climate criminals” still scores as climate. That’s fine for this experiment — we care what the *topic* is, not the stance.
