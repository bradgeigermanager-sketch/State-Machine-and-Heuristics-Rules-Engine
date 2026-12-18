---

## Design: Pattern + Verbose, Linked by ID

```
Precedent
├── pattern (small, indexed, searchable)
│   ├── fingerprint: jurisdiction + law_version + causation + actor + severity_band + modality + scope
│   ├── pattern_summary: 1-paragraph "what happened, what was decided, why"
│   ├── base_rate_contribution: outcome TRUE/FALSE + confidence
│   └── tags: keywords for discovery, NOT for matching (matching uses fingerprint only)
│
└── verbose (large, stored, not loaded by default)
    ├── records: documents, contracts, filings
    ├── analyses: prior grounding reports, rule results, adversarial CAs
    ├── recordings: transcripts, audio refs, interaction logs
    └── provenance: who stored it, when, hash, tamper check
```

**Rule:** Matching uses **pattern only**. Verification uses **verbose**. Never confuse them.

---

## File: `src/precedents/store.py` — Pattern + Verbose Store

```python
# src/precedents/store.py
# Precedent Store: Pattern (fast) + Verbose (auditable), linked by precedent_id.
# Pattern is always in memory / indexed. Verbose is lazy-loaded only on demand.

import hashlib
import json
from dataclasses import dataclass, field, asdict
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Literal

# --- Pattern: small, searchable ---

@dataclass
class PrecedentPattern:
    precedent_id: str  # e.g. "PREC-2026-001"
    # Fingerprint — THE matching key. All 7 dimensions from precedent_grounding.py
    jurisdiction: str = ""       # EU / RU / US / GLOBAL
    law_version_date: str = ""   # ISO date, e.g. "2025-12-01"
    actor_type: str = ""         # individual / org / state
    severity_band: str = ""      # LOW / MEDIUM / HIGH
    causation_pattern: str = ""  # direct_action / omission / third_party
    modality: str = ""           # ALLEGED / POSSIBLE / PROBABLE / CONFIRMED
    scope: str = ""              # ONE / SOME / MOST / ALL
    # Summary — 1 paragraph, human-readable, no verbose needed to understand
    pattern_summary: str = ""
    # Outcome — what was decided, with confidence
    outcome: str = ""            # TRUE / FALSE / REFERRED / STOPPED / etc.
    outcome_confidence: float = 0.0
    # Tags — for DISCOVERY only, never for matching
    tags: list[str] = field(default_factory=list)
    # Link to verbose
    verbose_ref: str = ""        # path / URI to verbose bundle, e.g. "verbose/PREC-2026-001/"
    verbose_hash: str = ""       # SHA256 of verbose bundle at store time — tamper check
    created_at: str = ""

    def fingerprint(self) -> str:
        """Stable fingerprint — same fingerprint = same pattern type."""
        parts = [
            self.jurisdiction.strip().upper(),
            self.law_version_date.strip(),
            self.actor_type.strip().lower(),
            self.severity_band.strip().upper(),
            self.causation_pattern.strip().lower(),
            self.modality.strip().upper(),
            self.scope.strip().upper(),
        ]
        return "|".join(parts)

    def fingerprint_hash(self) -> str:
        return hashlib.sha256(self.fingerprint().encode()).hexdigest()[:12]

# --- Verbose: large, lazy-loaded ---

@dataclass
class VerboseRecord:
    kind: str  # "document" / "analysis" / "recording" / "transcript" / "interaction_log"
    title: str
    ref: str  # path / URL / storage URI — content lives here, not in pattern
    summary: str = ""  # 1-2 lines, so you know what's in it without opening
    # For grounding: what this record proves
    proves: list[str] = field(default_factory=list)  # e.g. ["jurisdiction=EU", "outcome=TRUE"]
    observer: str = ""
    method: str = ""
    timestamp: str = ""
    content_hash: str = ""  # SHA256 of file at store time

@dataclass
class VerboseBundle:
    precedent_id: str
    records: list[VerboseRecord] = field(default_factory=list)
    # Prior analyses — grounding reports, rule results, adversarial results
    analyses: list[dict] = field(default_factory=list)  # e.g. {"type": "grounding", "score": 94, "report": "..."}
    # Full narrative — only opened when human needs to verify
    full_narrative: str = ""
    # Provenance
    stored_by: str = ""
    stored_at: str = ""

    def to_dict(self) -> dict:
        return asdict(self)

    def bundle_hash(self) -> str:
        payload = json.dumps(self.to_dict(), sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(payload.encode()).hexdigest()

# --- Store ---

class PrecedentStore:
    """
    Store patterns in memory + JSON index (fast).
    Store verbose bundles on disk (lazy). Never load verbose unless requested.
    """
    def __init__(self, base_dir: str = "data/precedents"):
        self.base = Path(base_dir)
        self.patterns_dir = self.base / "patterns"
        self.verbose_dir = self.base / "verbose"
        self.patterns_dir.mkdir(parents=True, exist_ok=True)
        self.verbose_dir.mkdir(parents=True, exist_ok=True)
        self._patterns: dict[str, PrecedentPattern] = {}
        self._load_patterns()

    def _load_patterns(self):
        for f in self.patterns_dir.glob("*.json"):
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
                self._patterns[data["precedent_id"]] = PrecedentPattern(**data)
            except Exception as e:
                print(f"Warning: failed to load pattern {f}: {e}")

    # --- Write ---

    def store(self, pattern: PrecedentPattern, verbose: VerboseBundle) -> str:
        """Store pattern + verbose. Returns precedent_id. Verbose hash is sealed into pattern."""
        if not pattern.precedent_id:
            raise ValueError("precedent_id required")
        if verbose.precedent_id != pattern.precedent_id:
            raise ValueError("Pattern and verbose precedent_id must match")

        # Seal verbose: hash it, store hash in pattern
        pattern.verbose_hash = verbose.bundle_hash()
        pattern.verbose_ref = f"verbose/{pattern.precedent_id}.json"
        if not pattern.created_at:
            pattern.created_at = datetime.now(timezone.utc).isoformat()

        # Write verbose first (large), then pattern (small index)
        verbose_path = self.verbose_dir / f"{pattern.precedent_id}.json"
        verbose_path.write_text(
            json.dumps(verbose.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")

        pattern_path = self.patterns_dir / f"{pattern.precedent_id}.json"
        pattern_path.write_text(
            json.dumps(asdict(pattern), ensure_ascii=False, indent=2), encoding="utf-8")

        self._patterns[pattern.precedent_id] = pattern
        return pattern.precedent_id

    # --- Read: Pattern only (fast, no verbose) ---

    def get_pattern(self, precedent_id: str) -> PrecedentPattern | None:
        return self._patterns.get(precedent_id)

    def list_patterns(self) -> list[PrecedentPattern]:
        return list(self._patterns.values())

    def search_by_fingerprint(self, fingerprint: str) -> list[PrecedentPattern]:
        """Exact fingerprint match — same pattern type."""
        return [p for p in self._patterns.values() if p.fingerprint() == fingerprint]

    def search_by_tags(self, tags: list[str]) -> list[PrecedentPattern]:
        """Discovery only — tags do NOT prove applicability. Use fingerprint match for that."""
        tags_norm = {t.strip().lower() for t in tags}
        return [p for p in self._patterns.values()
                if tags_norm & {t.strip().lower() for t in p.tags}]

    # --- Read: Verbose (lazy, only when verifying) ---

    def get_verbose(self, precedent_id: str, verify_hash: bool = True) -> VerboseBundle | None:
        """Load verbose bundle. Only call when human / audit needs to verify pattern."""
        pattern = self._patterns.get(precedent_id)
        if not pattern:
            return None
        verbose_path = self.verbose_dir / f"{precedent_id}.json"
        if not verbose_path.exists():
            return None
        data = json.loads(verbose_path.read_text(encoding="utf-8"))
        bundle = VerboseBundle(**data)
        if verify_hash:
            # Tamper check: verbose hash must match what was sealed in pattern
            if bundle.bundle_hash() != pattern.verbose_hash:
                raise ValueError(
                    f"TAMPER ALERT: Verbose for {precedent_id} has changed since stored. "
                    f"Pattern hash {pattern.verbose_hash[:12]} != current {bundle.bundle_hash()[:12]}. "
                    f"Do NOT trust this precedent until verified."
                )
        return bundle

    def verify_all(self) -> list[str]:
        """Audit: check all verbose bundles against sealed hashes. Returns list of tampered IDs."""
        tampered = []
        for pid in self._patterns:
            try:
                self.get_verbose(pid, verify_hash=True)
            except ValueError:
                tampered.append(pid)
        return tampered
```

---

## File: `src/precedents/matcher.py` — Match by Pattern, Verify by Verbose

```python
# src/precedents/matcher.py
# Matcher: 2-stage. Stage 1 = pattern (fast, no verbose). Stage 2 = verbose (only for top matches).

from src.precedents.store import PrecedentStore, PrecedentPattern
from src.rules.precedent_grounding import CaseProfile, match_precedent, PrecedentMatch

def _profile_from_pattern(p: PrecedentPattern) -> CaseProfile:
    # Convert pattern back to CaseProfile for matching — pattern IS the profile
    from datetime import date
    try:
        law_date = date.fromisoformat(p.law_version_date) if p.law_version_date else None
    except ValueError:
        law_date = None
    # Severity band -> representative severity for matching
    sev_map = {"LOW": 1, "MEDIUM": 3, "HIGH": 5}
    return CaseProfile(
        case_id=p.precedent_id,
        jurisdiction=p.jurisdiction,
        law_version_date=law_date,
        actor_type=p.actor_type,
        severity=sev_map.get(p.severity_band.upper(), 3),
        causation_pattern=p.causation_pattern,
        modality=p.modality,
        scope=p.scope,
        outcome=p.outcome,
        outcome_evidence=p.verbose_ref,
    )

def find_applicable_precedents(
    current: CaseProfile,
    store: PrecedentStore,
    top_n: int = 5,
    load_verbose: bool = False,  # default False — pattern only, fast
) -> list[dict]:
    """
    Stage 1: Match ALL patterns by fingerprint dimensions (fast, no verbose loaded).
    Stage 2: For top N applicable, optionally load verbose for verification.
    Returns list of {match, pattern, verbose?} — verbose only if requested.
    """
    results = []
    for pattern in store.list_patterns():
        prec_profile = _profile_from_pattern(pattern)
        m = match_precedent(current, prec_profile)
        if not m.applicable:
            continue
        entry: dict = {
            "match": m,
            "pattern": pattern,
            "pattern_summary": pattern.pattern_summary,
            "fingerprint": pattern.fingerprint(),
        }
        if load_verbose:
            # Only now — for top matches only — do we open verbose
            entry["verbose"] = store.get_verbose(pattern.precedent_id)
        results.append(entry)

    # Sort by score desc, take top N
    results.sort(key=lambda r: r["match"].score, reverse=True)
    return results[:top_n]

def explain_precedent_use(entry: dict) -> str:
    """Human-readable: why this precedent applies, without opening verbose."""
    m: PrecedentMatch = entry["match"]
    p: PrecedentPattern = entry["pattern"]
    lines = [
        f"Precedent {p.precedent_id} — Score {m.score}/100 — Usage: {m.usage}",
        f"Pattern: {p.fingerprint()}",
        f"Summary: {p.pattern_summary}",
        f"Outcome: {p.outcome} (confidence {p.outcome_confidence})",
        "Matched:",
    ]
    lines += [f"  + {r}" for r in m.match_reasons]
    if m.mismatch_reasons:
        lines.append("Mismatched (non-critical):")
        lines += [f"  - {r}" for r in m.mismatch_reasons]
    lines.append(f"Verbose: {p.verbose_ref} (hash {p.verbose_hash[:12]} — load only if verifying)")
    return "\n".join(lines)
```

---

## Usage — Store once, refer by pattern forever

```python
# example_precedent_store.py
from datetime import date
from src.precedents.store import PrecedentStore, PrecedentPattern, VerboseBundle, VerboseRecord
from src.precedents.matcher import find_applicable_precedents, explain_precedent_use
from src.rules.precedent_grounding import CaseProfile

store = PrecedentStore("data/precedents")

# --- 1. STORE: pattern (small) + verbose (large) together, linked ---
pattern = PrecedentPattern(
    precedent_id="PREC-2026-001",
    jurisdiction="EU", law_version_date="2025-12-01",
    actor_type="org", severity_band="HIGH",
    causation_pattern="direct_action", modality="CONFIRMED", scope="ONE",
    pattern_summary="Org failed to act despite duty + foreseeability. Court found liability. Human review required, not AUTO.",
    outcome="TRUE", outcome_confidence=0.95,
    tags=["contract", "duty", "omission", "liability"],
)
verbose = VerboseBundle(
    precedent_id="PREC-2026-001",
    records=[
        VerboseRecord(kind="document", title="Court ruling", ref="s3://precedents/PREC-2026-001/ruling.pdf",
                      summary="Court ruling, 12 pages, liability found p.8",
                      proves=["jurisdiction=EU", "outcome=TRUE"], observer="court", method="official_filing", timestamp="2025-12-15"),
        VerboseRecord(kind="recording", title="Hearing transcript", ref="s3://precedents/PREC-2026-001/hearing.mp3",
                      summary="2h hearing, duty discussed at 45:00",
                      proves=["duty_exists=true"], observer="court", method="recording", timestamp="2025-12-10"),
        VerboseRecord(kind="analysis", title="Grounding report", ref="s3://precedents/PREC-2026-001/grounding.json",
                      summary="Grounding score 94, 0 critical failures",
                      proves=["grounding_score=94"], observer="system", method="grounding_v1", timestamp="2025-12-16"),
    ],
    analyses=[
        {"type": "grounding", "score": 94, "critical_failures": 0},
        {"type": "rules", "action": "REFER", "blocked_by": "R2-MANDATORY"},
        {"type": "adversarial", "passed": True, "counter_arguments_refuted": 3},
    ],
    full_narrative="Full narrative: Org had duty to... [full text here, only opened on verification]",
    stored_by="human_reviewer_01",
)
store.store(pattern, verbose)
print(f"Stored {pattern.precedent_id} — fingerprint {pattern.fingerprint_hash()}")

# --- 2. REFER: match by pattern only — verbose NOT loaded ---
current = CaseProfile(case_id="CUR-1", jurisdiction="EU", law_version_date=date(2026,1,1),
    actor_type="org", severity=4, causation_pattern="direct_action", modality="CONFIRMED", scope="ONE")

matches = find_applicable_precedents(current, store, top_n=5, load_verbose=False)
for entry in matches:
    print("\n" + explain_precedent_use(entry))
    print("→ Verbose NOT loaded. Pattern alone was enough to decide applicability.")

# --- 3. VERIFY: only when human needs proof — load verbose, hash-checked ---
if matches:
    verbose_loaded = store.get_verbose(matches[0]["pattern"].precedent_id)
    print(f"\nVerified verbose: {len(verbose_loaded.records)} records, {len(verbose_loaded.analyses)} analyses")
    for r in verbose_loaded.records:
        print(f"  - [{r.kind}] {r.title}: {r.summary} → {r.ref}")

# --- 4. AUDIT: tamper check all verbose bundles ---
tampered = store.verify_all()
print(f"\nTampered precedents: {tampered if tampered else 'none'}")
```

---

## What this gives you

| Before | After |
| --- | --- |
| To use a precedent, read 12-page ruling + 2h hearing | Read **1-paragraph pattern summary** + fingerprint |
| Keyword search: "contract" → 50 results, 48 inapplicable | **Fingerprint match** → only applicable ones |
| No way to know if verbose was edited after storing | **SHA256 seal** — tamper = error on load |
| Base rate from "similar" cases | Base rate only from **applicable patterns** |
| Precedent = one big file | **Pattern (fast) + Verbose (auditable)** — separate, linked |

**The pattern is the precedent for operations.** The verbose is the precedent for audit. You refer to the pattern 99% of the time, and you open verbose 1% — when a human needs to verify, or when audit runs.

---
