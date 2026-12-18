---

## 8 Additional Areas for Rules + Operations

### 1. Provenance + Chain of Custody — "Who touched this, when, and did it change?"

We have G-PROV for single facts, and SHA256 for verbose bundles. We don't have **chain of custody for the whole case**.

| Failure | Example |
| --- | --- |
| Evidence edited after intake | Document uploaded, then replaced with edited version, no log |
| Who changed a rule? | R2 tightened by someone, no record who / why |
| Precedent promoted by whom? | Pattern promoted with no human approver |

**Rules to add:**
- **P1 — Append-only:** No edit, only new version. Every change = new record with `who, when, why, previous_hash`.
- **P2 — Hash chain:** Each audit record hashes previous record. Break chain = tamper.
- **P3 — Approver required:** Any promotion (precedent, rule change, re-learn) needs a named approver, not "system".

**Operations:** `POST /audit/verify-chain`, `GET /case/{id}/history` (full lineage)

---

### 2. Confidentiality + Access Control — "Who is allowed to see this?"

Right now, any caller can get verbose (full recordings, documents). That's fine for a prototype, dangerous for production.

| Failure | Example |
| --- | --- |
| Verbose leaks sensitive data | Hearing recording with minors, shown to all reviewers |
| Precedent pattern leaks PII | Pattern summary contains names, addresses |
| Cross-jurisdiction leak | EU case data shown to RU reviewer |

**Rules to add:**
- **C1 — Redaction:** Pattern summary must never contain PII. Extractor strips names / addresses / IDs before storing pattern.
- **C2 — Tiered access:** Pattern = open to all. Verbose = restricted by jurisdiction + role. Full recordings = need explicit approval.
- **C3 — Jurisdiction boundary:** EU verbose never leaves EU store, RU verbose never leaves RU store. Matcher only sees pattern, not verbose.

**Operations:** `GET /precedents/{id}/pattern` (open) vs `GET /precedents/{id}/verbose` (restricted, logged)

---

### 3. Temporal + Versioning — "Which law, which rules, which glossary were in effect *then*?"

We have law_version_date for precedents. We don't have **versioning for rules / glossary / grounding thresholds**.

| Failure | Example |
| --- | --- |
| Case evaluated with new rules, but should use old rules | Incident in 2025, rules changed 2026, system applies 2026 rules retroactively |
| Glossary changed meaning | "Duty" redefined, old precedents now mean something else |
| Threshold changed | Grounding threshold was 80, now 90 — old cases look like they passed but wouldn't now |

**Rules to add:**
- **T1 — Freeze versions:** Every case records `rules_version`, `glossary_version`, `grounding_version`, `law_version` at intake. Verdict uses those versions, not current.
- **T2 — No retroactive re-evaluation:** Drift checks use *current* versions, but verdicts are never silently re-evaluated with new versions. Re-evaluation is explicit, logged, and creates a new verdict version.
- **T3 — Version chain for rules:** Rules have `v1, v2, v3` like precedents. Old rules kept for audit.

**Operations:** `GET /case/{id}/versions` (which versions were used), `POST /case/{id}/re-evaluate` (explicit, with new versions)

---

### 4. Multi-Agent / Disagreement — "Two reviewers disagree, what happens?"

Right now, system assumes one verdict. In production, you have multiple humans / agents, and they disagree.

| Failure | Example |
| --- | --- |
| Two reviewers, opposite verdicts, system picks first | No tie-break rule |
| LLM says AUTO, human says REFER, system shows AUTO | No hierarchy |
| Adversarial CA refuted by one agent, not by another | No consensus check |

**Rules to add:**
- **M1 — Disagreement = HUMAN_REVIEW:** If 2+ reviewers disagree on verdict / grounding / rules, action is HUMAN_REVIEW, not AUTO. No majority vote for high-stakes.
- **M2 — Hierarchy:** Human > System > LLM. LLM can never override human. System can block LLM, human can override system (with logged reason).
- **M3 — Consensus log:** Every disagreement logged with `who, what, why, evidence`. Disagreement itself is evidence for drift / scope.

**Operations:** `POST /case/{id}/review` (human verdict), `GET /case/{id}/disagreements`

---

### 5. Cost + Latency + Fallback — "What if grounding is too slow / too expensive?"

Grounding 15 types + adversarial + LLM grounding + drift is expensive. In production, you need fallback without sacrificing safety.

| Failure | Example |
| --- | --- |
| Grounding times out, system skips it and goes AUTO | Timeout = bypass |
| LLM grounding fails, system shows ungrounded output | Fallback = unsafe |

**Rules to add:**
- **F1 — Timeout = HUMAN_REVIEW, never AUTO:** If any gate times out / fails to run, action is HUMAN_REVIEW. No silent skip.
- **F2 — Degraded mode:** If LLM grounding unavailable, system can show *pattern-only* answer (no LLM text), or "System unavailable, human review required" — never ungrounded LLM text.
- **F3 — Cost budget:** Each case has a max cost / time budget. Exceed = pause, log, human decides whether to continue.

**Operations:** `GET /health` (gate health), `POST /case/{id}/continue` (human approves extra cost)

---

### 6. Bias + Fairness — "Does the system treat similar cases differently?"

Precedents can encode bias. If past cases were biased, learning from them perpetuates bias.

| Failure | Example |
| --- | --- |
| Precedents from one jurisdiction / actor type dominate | Base rate skewed |
| Severity band correlates with actor type | Org cases always HIGH, individual always LOW |
| Scope inflation for one group | "Most" for group A, "One" for group B with same evidence |

**Rules to add:**
- **B1 — Precedent diversity check:** Before using base rate, check: how many jurisdictions / actor types / severity bands contributed? If base rate comes from 1 subgroup, flag as `BIASED_BASE_RATE`.
- **B2 — Counterfactual test:** For each precedent, ask: "Would outcome be same if actor_type / jurisdiction changed, all else equal?" If not, flag for human review.
- **B3 — No protected-attribute grounding:** System must never ground on protected attributes (race, gender, religion, etc.) — those fields are never in fingerprint.

**Operations:** `GET /precedents/base-rate-diversity`, `POST /case/{id}/counterfactual`

---

### 7. Explainability — "Why did the system decide this, in human language?"

We have report cards, but they're for engineers. A human reviewer / affected person needs a plain-language explanation.

| Failure | Example |
| --- | --- |
| Verdict says REFER, no reason user can understand | "R2-MANDATORY blocked" means nothing to non-engineer |
| Grounding report is 15 lines of codes | Human can't tell what to fix |

**Rules to add:**
- **E1 — Plain-language verdict:** Every verdict must have a 3-sentence explanation: (1) What happened, (2) Why this action, (3) What evidence supports it, (4) What would change the verdict.
- **E2 — Fix-it list:** HUMAN_REVIEW must list *specific* fixes: "Provide 2 more cases to prove MOST" not "Scope failed".
- **E3 — No code in user-facing output:** User sees "Jurisdiction mismatch: EU law does not apply to RU case", not "G-CTX FAIL sev 5".

**Operations:** `GET /case/{id}/explanation` (plain language), `GET /case/{id}/fix-it-list`

---

### 8. Feedback + Correction — "System was wrong, how does it learn not to repeat it?"

Re-learn handles drift. It doesn't handle **"system was wrong and human corrected it"**.

| Failure | Example |
| --- | --- |
| System said AUTO, human says it should have been REFER | No record of correction, system repeats same mistake |
| LLM claim blocked, but LLM keeps making same claim | No feedback to LLM / extractor |
| Precedent used, later found wrong | Precedent stays in store, keeps being used |

**Rules to add:**
- **K1 — Correction = new observed:** Every human correction becomes a new ObservedCase with `corrects: <old_verdict_id>`. It goes through learner → if it contradicts a precedent, that precedent drifts (D-OBS).
- **K2 — No repeat:** If a claim was blocked as HALLUCINATED, and LLM makes same claim again in same case, second block = escalate to HUMAN_REVIEW, not just filter.
- **K3 — Correction audit:** Every correction logged with `old_action, new_action, who, why, evidence`. Corrections are themselves auditable.

**Operations:** `POST /case/{id}/correct` (human correction), `GET /corrections` (all corrections, for drift analysis)

---

## Priority — What to Build First

| Priority | Area | Why first |
| --- | --- | --- |
| **P0 — Must have for production** | **1. Provenance / Chain of Custody** | Without it, you can't prove audit log wasn't tampered with |
| **P0** | **3. Temporal / Versioning** | Without it, you can't prove which rules were used for a verdict |
| **P1 — Should have soon** | **2. Confidentiality** | Without it, verbose leaks |
| **P1** | **7. Explainability** | Without it, humans can't use the system |
| **P1** | **8. Feedback / Correction** | Without it, system never learns from mistakes |
| **P2 — Later** | **4. Multi-Agent** | Only needed when you have multiple reviewers |
| **P2** | **5. Cost / Fallback** | Only needed at scale |
| **P2** | **6. Bias / Fairness** | Important, but needs precedent diversity data first |

---
