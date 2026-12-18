---

## What is a "Claim"?

| Property | Example |
| --- | --- |
| **Atomic** | One fact per claim. Not "He paid and sued and moved" — that's 3 claims. |
| **Typed** | `QUOTED` / `INFERRED` / `UNSOURCED` / `OPINION` / `RECOMMENDATION` |
| **Grounded fields** | Source cited, modality ("allegedly" vs "confirmed"), negation ("not"), numbers + units, entities + relations |
| **Verifiable** | If you can't check it against Observed, it's not a claim — it's fluff |

**Rule: OPINION / RECOMMENDATION claims don't need grounding. Factual claims do.** Extractor must separate them, or every "I think" will block the output.

---

## File: `src/llm/claim_extractor.py`

```python
# src/llm/claim_extractor.py
# Claim Extractor: LLM text -> list[LLMClaim] with grounding fields filled.
# No LLM needed to extract — rule-based, deterministic, auditable.
# If extraction is wrong, you can see WHY (regex + markers), not "model said so".

import re
from dataclasses import dataclass, field
from enum import Enum

from src.rules.llm_grounding import LLMClaim, ClaimType

# --- Markers ---

# Inference markers: "therefore", "so", "thus", "hence", "it follows", "this means"
INFERENCE_MARKERS = [
    "therefore", "thus", "hence", "so,", "it follows", "this means", "this shows",
    "consequently", "as a result", "in conclusion", "we can conclude",
    "следовательно", "таким образом", "значит",  # RU
    "donc", "ainsi", "par conséquent",  # FR
    "daher", "somit", "folglich",  # DE
]

# Quote / citation markers: "according to", "source says", "document states", "p. 2", "[1]"
QUOTE_MARKERS = [
    "according to", "source says", "document states", "contract states",
    "ruling says", "as per", "cited in", "see p.", "see page",
    "согласно", "по данным", "в документе",  # RU
    "selon", "d'après",  # FR
]

# Opinion / recommendation markers — these are NOT factual claims, don't ground them
OPINION_MARKERS = [
    "i think", "in my opinion", "i believe", "it seems", "arguably",
    "you should", "i recommend", "consider", "it might be wise",
    "я думаю", "на мой взгляд", "рекомендую",  # RU
    "je pense", "à mon avis",  # FR
    "ich denke", "ich empfehle",  # DE
]

# Modality markers — map to MODALITY levels for G-MOD
MODALITY_MARKERS = {
    "CONFIRMED": ["confirmed", "proven", "established", "definitely", "certainly", "подтверждено", "доказано"],
    "PROBABLE": ["likely", "probably", "probable", "вероятно", "probablement"],
    "POSSIBLE": ["might", "could", "possibly", "maybe", "possibly", "возможно", "peut-être"],
    "ALLEGED": ["allegedly", "claimed", "reportedly", "supposedly", "alleged", "утверждается", "allegedly"],
    "DENIED": ["denied", "did not", "never", "no evidence", "отрицается"],
}

# Negation markers — for G-NEG (reuse from grounding_types3, expanded)
NEGATION_MARKERS = ["not", "never", "no ", "n't", "without", "none", "cannot", "не", "нет", "никогда", "ne ", "pas", "nicht", "kein", "nunca", "não"]

# Number + unit pattern: $1M, 1000 EUR, 10%, 5 days, etc.
NUMBER_PATTERN = re.compile(
    r"(?P<num>\d{1,3}(?:[,\s]\d{3})*(?:\.\d+)?|\d+\.\d+|\d+)\s*"
    r"(?P<unit>%|percent|dollars?|usd|\$|euros?|eur|€|rubles?|rub|₽|days?|months?|years?|kg|lbs?)?",
    re.IGNORECASE,
)

# Citation pattern: "p. 2", "page 5", "[1]", "(Source: X)", "Document X"
CITATION_PATTERN = re.compile(
    r"(?:p\.?\s*\d+|page\s*\d+|\[\d+\]|\(source\s*:\s*[^)]+\)|document\s+[A-Z0-9\-]+)",
    re.IGNORECASE,
)

@dataclass
class ExtractedClaim:
    claim: LLMClaim
    # Grounding fields extracted for 15-type grounding
    modality: str = "POSSIBLE"  # default: cautious
    has_negation: bool = False
    numbers: list[dict] = field(default_factory=list)  # [{"value": 1000, "unit": "EUR"}]
    entities: list[str] = field(default_factory=list)  # capitalized names
    relation: tuple[str, str, str] | None = None  # (subject, relation, object) for G-REL
    is_opinion: bool = False
    sentence_index: int = 0

def _detect_modality(text: str) -> str:
    low = text.lower()
    for level, markers in MODALITY_MARKERS.items():
        for m in markers:
            if m.lower() in low:
                return level
    # Default: if no marker, treat as CONFIRMED if it's stated as fact ("He paid"), else POSSIBLE
    # Heuristic: past tense declarative with no hedge = CONFIRMED
    return "CONFIRMED"

def _detect_negation(text: str) -> bool:
    low = text.lower()
    for m in NEGATION_MARKERS:
        if re.search(rf"\b{re.escape(m.strip())}\b", low):
            return True
    return False

def _extract_numbers(text: str) -> list[dict]:
    out = []
    for m in NUMBER_PATTERN.finditer(text):
        try:
            raw = m.group("num").replace(",", "").replace(" ", "")
            val = float(raw)
            unit = (m.group("unit") or "").strip()
            out.append({"value": val, "unit": unit, "raw": m.group(0)})
        except ValueError:
            continue
    return out

def _extract_entities(text: str) -> list[str]:
    # Capitalized words (2+ chars) — crude NER, but deterministic and auditable
    # Excludes sentence-start words if they are common
    common = {"The", "This", "That", "According", "Contract", "Court", "He", "She", "It", "We", "They"}
    candidates = re.findall(r"\b[A-Z][a-z]{1,}(?:\s+[A-Z][a-z]{1,})?\b", text)
    return [c for c in candidates if c not in common]

def _extract_relation(text: str) -> tuple[str, str, str] | None:
    # Simple SVO: "X sued Y", "X paid Y", "A is parent of B"
    # Pattern: Capitalized Subject + verb + Capitalized Object
    m = re.search(r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)\s+(sued|paid|contacted|threatened|owes|is\s+parent\s+of|is\s+owner\s+of)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)\b", text)
    if m:
        return (m.group(1), m.group(2), m.group(3))
    return None

def _split_sentences(text: str) -> list[str]:
    # Split on . ! ? but keep citations / decimals intact
    # Simple: split on sentence terminators followed by space + capital
    parts = re.split(r"(?<=[.!?])\s+(?=[A-ZА-Я0-9\"'“])", text.strip())
    return [p.strip() for p in parts if p.strip()]

def _split_conjunctions(sentence: str) -> list[str]:
    """
    Split "He paid and sued" into ["He paid", "He sued"] — atomic claims.
    Only split on ' and ' / ' but ' / ' and also ' when there's a verb after.
    Conservative: only split if second part has a verb.
    """
    # Split on " and " / ", and " / " but " if both parts look like clauses
    # Heuristic: if " and " present and second part contains a verb (paid, sued, contacted, etc.)
    verbs = ["paid", "sued", "contacted", "threatened", "moved", "signed", "agreed", "refused", "sent", "received"]
    parts = re.split(r"\s+and\s+|\s+but\s+", sentence)
    if len(parts) <= 1:
        return [sentence]
    # Only split if each part (except maybe first) has a verb or is a full clause
    # If second part has no verb, it's not a separate claim (e.g. "red and blue") — keep together
    if len(parts) >= 2 and any(v in parts[1].lower() for v in verbs):
        # Reconstruct subject for second part if missing (e.g. "He paid and sued" -> "He sued")
        # Find subject from first part (first capitalized word)
        subj = re.match(r"^([A-Z][a-z]+)", parts[0])
        out = [parts[0]]
        for p in parts[1:]:
            if re.match(r"^[A-Z][a-z]+\s", p):
                out.append(p)
            elif subj:
                out.append(f"{subj.group(1)} {p}")
            else:
                out.append(p)
        return out
    return [sentence]

def _classify(sentence: str) -> tuple[ClaimType, bool]:
    """Returns (claim_type, is_opinion). Opinion/recommendation -> not factual, don't ground."""
    low = sentence.lower()
    # Opinion first — if it's opinion, it's not a factual claim
    for m in OPINION_MARKERS:
        if m.lower() in low:
            return ClaimType.UNSOURCED, True  # mark as opinion, caller will skip grounding
    # Quoted — has citation or quote marker
    for m in QUOTE_MARKERS:
        if m.lower() in low:
            return ClaimType.QUOTED, False
    if CITATION_PATTERN.search(sentence):
        return ClaimType.QUOTED, False
    # Inferred — has inference marker
    for m in INFERENCE_MARKERS:
        if m.lower() in low:
            return ClaimType.INFERRED, False
    # Default: unsourced factual claim
    return ClaimType.UNSOURCED, False

def _extract_source(sentence: str) -> str:
    m = CITATION_PATTERN.search(sentence)
    if m:
        return m.group(0)
    # "According to X" -> X is source
    m2 = re.search(r"according to\s+([^,.]+)", sentence, re.IGNORECASE)
    if m2:
        return m2.group(1).strip()
    return ""

def extract_claims(llm_output: str) -> list[ExtractedClaim]:
    """
    Main entry: LLM text -> atomic, classified, grounding-ready claims.
    """
    sentences = _split_sentences(llm_output)
    out: list[ExtractedClaim] = []
    idx = 0
    for sent_idx, sentence in enumerate(sentences):
        # Split conjunctions into atomic claims
        atomics = _split_conjunctions(sentence)
        for atomic in atomics:
            idx += 1
            claim_type, is_opinion = _classify(atomic)
            # For opinion, still create claim but mark is_opinion=True so grounding skips it
            claim = LLMClaim(
                id=f"C{idx}",
                text=atomic,
                claim_type=claim_type,
                source_cited=_extract_source(atomic),
                source_actual_text="",  # filled by caller from Observed (grounding step), NOT by extractor
                source_tier="UNKNOWN",
                premises=[],  # for INFERRED: filled by caller from prior grounded claims
            )
            extracted = ExtractedClaim(
                claim=claim,
                modality=_detect_modality(atomic),
                has_negation=_detect_negation(atomic),
                numbers=_extract_numbers(atomic),
                entities=_extract_entities(atomic),
                relation=_extract_relation(atomic),
                is_opinion=is_opinion,
                sentence_index=sent_idx,
            )
            out.append(extracted)
    return out

def factual_claims(extracted: list[ExtractedClaim]) -> list[ExtractedClaim]:
    """Only factual claims need grounding. Opinion / recommendation are skipped."""
    return [e for e in extracted if not e.is_opinion]
```

---

## File: `src/llm/ground_llm_auto.py` — Extractor → Grounding (Automatic)

```python
# src/llm/ground_llm_auto.py
# Full auto pipeline: LLM text -> extract claims -> ground each vs Observed -> filtered output
# This is what runs in production before ANY LLM output reaches the user.

from src.llm.claim_extractor import extract_claims, factual_claims
from src.rules.llm_grounding import LLMClaim, ClaimType, ground_llm_output, ClaimStatus

def ground_llm_text(
    llm_output: str,
    observed_sources: dict[str, str],  # {"Contract p.2": "actual text...", "Ruling p.5": "..."}
    source_tiers: dict[str, str] | None = None,  # {"Contract p.2": "PRIMARY", ...}
) -> dict:
    """
    observed_sources: map from citation string -> actual source text (from Observed, not from LLM).
    If LLM cites a source NOT in this map -> UNVERIFIED (source not retrieved).
    """
    source_tiers = source_tiers or {}
    extracted = extract_claims(llm_output)
    factual = factual_claims(extracted)

    # Fill source_actual_text + tier from Observed (NOT from LLM's claim)
    claims: list[LLMClaim] = []
    for e in factual:
        c = e.claim
        # Find matching observed source — fuzzy: if cited source contains key, or vice versa
        matched_text = ""
        matched_tier = "UNKNOWN"
        if c.source_cited:
            for obs_key, obs_text in observed_sources.items():
                if obs_key.lower() in c.source_cited.lower() or c.source_cited.lower() in obs_key.lower():
                    matched_text = obs_text
                    matched_tier = source_tiers.get(obs_key, "UNKNOWN")
                    break
            # If LLM cited a source but we have no observed text for it -> UNVERIFIED (handled in grounding)
        # For INFERRED: premises = prior grounded claims (simplified: all prior factual claim texts)
        if c.claim_type == ClaimType.INFERRED:
            c.premises = [p.claim.text for p in factual if p.claim.id != c.id][:3]
        c.source_actual_text = matched_text
        c.source_tier = matched_tier
        claims.append(c)

    result = ground_llm_output(claims, llm_output)

    return {
        "action": result.action,
        "filtered_output": result.filtered_output,
        "reason": result.reason,
        "total_claims": len(extracted),
        "factual_claims": len(factual),
        "opinion_skipped": len(extracted) - len(factual),
        "grounded": [c.id for c in result.grounded],
        "blocked": [(c.id, s.value, r[:120]) for c, s, r in result.blocked],
        "extracted": [
            {"id": e.claim.id, "text": e.claim.text[:100], "type": e.claim.claim_type.value,
             "modality": e.modality, "negation": e.has_negation, "numbers": e.numbers,
             "entities": e.entities, "relation": e.relation, "opinion": e.is_opinion}
            for e in extracted
        ],
    }
```

---

## Test — Extractor + Auto Grounding

```python
# test_claim_extractor.py
from src.llm.ground_llm_auto import ground_llm_text

llm_output = """
According to Contract p.2, governing law is EU.
He did pay the amount and sued Org A.
Therefore jurisdiction is EU.
I think you should consider mediation.
The company was fined $1M in 2024.
He did not pay the amount.
"""

observed = {
    "Contract p.2": "Governing law is EU law",
    # Note: no source for "fined $1M" — should be UNVERIFIED / HALLUCINATED
    # Note: no source for "did not pay" vs "did pay" — negation flip test needs source
}
tiers = {"Contract p.2": "PRIMARY"}

result = ground_llm_text(llm_output, observed, tiers)
print(f"Action: {result['action']}")
print(f"Reason: {result['reason']}")
print(f"Total: {result['total_claims']} | Factual: {result['factual_claims']} | Opinion skipped: {result['opinion_skipped']}")
print(f"Grounded: {result['grounded']}")
print(f"Blocked: {result['blocked']}")
print("\nExtracted:")
for e in result["extracted"]:
    print(f"  {e['id']} [{e['type']}] mod={e['modality']} neg={e['negation']} nums={e['numbers']} rel={e['relation']} opinion={e['opinion']} — {e['text'][:80]}")
print(f"\nFiltered:\n{result['filtered_output']}")

# Expected:
# - C1 QUOTED "governing law is EU" -> GROUNDED (source matches)
# - C2 "He did pay" -> split from "and sued" -> UNSOURCED (no source) -> HALLUCINATED / blocked
# - C3 "He sued Org A" -> relation (He, sued, Org A) -> UNSOURCED -> blocked
# - C4 INFERRED "Therefore jurisdiction is EU" -> GROUNDED (premises present)
# - C5 OPINION "I think you should consider mediation" -> skipped, not grounded, not blocked
# - C6 UNSOURCED "fined $1M" -> blocked, no source, numbers extracted $1M
# - C7 "He did not pay" -> UNSOURCED -> blocked (also contradicts C2 — consistency check would catch)
```

---

## What Extractor Gives Grounding That Manual Lists Didn't

| Grounding type | Extractor provides automatically |
| --- | --- |
| **G-NEG** | `has_negation` per claim — compare claim vs source negation |
| **G-QUANT** | `numbers` — value + unit per claim, compare to source numbers |
| **G-MOD** | `modality` — ALLEGED vs CONFIRMED per claim |
| **G-REL** | `relation` — (subject, relation, object) per claim |
| **G-SEM** | `entities` — names to check identity |
| **G-SCOPE** | Quantifier in text ("all", "some", "one") — future: add scope extraction |
| **G-CONS** | Two claims with same relation but opposite negation → self-contradiction |

**Extractor is the bridge:** LLM text (unstructured) → structured claims → 15-type grounding (structured) → filtered output (safe).

---

## Full Pipeline — Now With Auto LLM Grounding

```
1-INTAKE (Known + Observed)
→ 1.5-GROUNDING (15 types, Score >=90)
→ 1.6-PRECEDENT (pattern-only, quarantined excluded)
→ 2-RULES (R1-R7)
→ 3.5-ADVERSARIAL (R8)
→ 4-LLM DRAFT (untrusted text)
→ 4.5-CLAIM EXTRACTION (split → classify → modality / negation / numbers / relation)
→ 4.6-LLM GROUNDING (each claim vs Observed source, L1-L3)
    → >50% blocked -> BLOCK whole output
    → else -> FILTER blocked claims, SHOW grounded + warnings
→ 5-VERDICT (only grounded claims)
→ 6-AUDIT (log: extracted claims, blocked claims, grounding score, precedents, drift)
```

**No LLM output reaches the user without passing 4.5 + 4.6.** The extractor is deterministic (regex + markers), so you can audit *why* a claim was split / classified — it's not "model said so".

---
