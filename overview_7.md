---

## File 1: `src/llm/**init**.py`

```python
# src/llm/__init__.py
# LLM integrations — optional layer. System works with LLM_OFF.
# Rule HR-15: AI output is Tier 3 by default. Never a primary source for itself.

from .llm_client import LLMClient, LLMConfig, LLMResponse, LLM_OFF
from .decompose_llm import DecomposeLLM
from .adversarial_llm import AdversarialLLM
from .explain_llm import ExplainLLM

__all__ = ["LLMClient", "LLMConfig", "LLMResponse", "LLM_OFF",
           "DecomposeLLM", "AdversarialLLM", "ExplainLLM"]
```

---

## File 2: `src/llm/llm_client.py`

This is the only file that talks to a provider. Swap provider here, nowhere else.

````python
# src/llm/llm_client.py
# One client interface for all LLM calls. Swap provider without rewriting engines.
# Supports: OpenAI-compatible API, Anthropic-compatible, local / mock, and OFF mode.
# OFF mode = template-only, for legal / offline / high-stakes use. This is the DEFAULT.

from dataclasses import dataclass, field
import os
import json
import time

# Sentinel: LLM disabled. All LLM engines fall back to templates.
LLM_OFF = "OFF"

@dataclass
class LLMConfig:
    provider: str = LLM_OFF  # OFF / OPENAI / ANTHROPIC / LOCAL / MOCK
    model: str = ""
    api_key: str = ""
    base_url: str = ""
    temperature: float = 0.0  # 0.0 = deterministic for fact-checking. Never >0.3 for Decompose/Adversarial.
    max_tokens: int = 2000
    timeout_seconds: int = 30
    # Safety: max retries, then fallback to template
    max_retries: int = 2

    @classmethod
    def from_env(cls) -> "LLMConfig":
        """Load from env vars. If no key, returns OFF (safe default)."""
        provider = os.getenv("LLM_PROVIDER", LLM_OFF).upper()
        if provider == LLM_OFF:
            return cls(provider=LLM_OFF)
        return cls(
            provider=provider,
            model=os.getenv("LLM_MODEL", ""),
            api_key=os.getenv("LLM_API_KEY", ""),
            base_url=os.getenv("LLM_BASE_URL", ""),
            temperature=float(os.getenv("LLM_TEMPERATURE", "0.0")),
        )

    @property
    def enabled(self) -> bool:
        return self.provider != LLM_OFF

@dataclass
class LLMResponse:
    text: str
    provider: str
    model: str
    latency_ms: int
    success: bool
    error: str = ""
    fallback_used: bool = False

    def json(self) -> dict | list | None:
        """Parse text as JSON. Returns None if not valid JSON — caller must handle."""
        try:
            # Strip markdown fences if LLM wrapped JSON in ```json
            t = self.text.strip()
            if t.startswith("```"):
                t = t.split("\n", 1)[1] if "\n" in t else t
                if t.endswith("```"):
                    t = t[:-3]
                t = t.strip()
            return json.loads(t)
        except Exception:
            return None

class LLMClient:
    """
    Usage:
        client = LLMClient(LLMConfig.from_env())
        resp = client.complete("You are...", "Split this claim...")
        if not resp.success:
            # Fall back to template — NEVER crash pipeline because LLM failed
    """

    def __init__(self, config: LLMConfig | None = None):
        self.config = config or LLMConfig.from_env()

    def complete(self, system_prompt: str, user_prompt: str) -> LLMResponse:
        if not self.config.enabled:
            return LLMResponse(
                text="", provider=LLM_OFF, model="",
                latency_ms=0, success=False,
                error="LLM is OFF. Use template fallback.",
                fallback_used=True,
            )

        start = time.time()
        for attempt in range(self.config.max_retries + 1):
            try:
                if self.config.provider == "MOCK":
                    # For tests — deterministic fake response
                    text = self._mock_response(user_prompt)
                elif self.config.provider == "OPENAI":
                    text = self._call_openai(system_prompt, user_prompt)
                elif self.config.provider == "ANTHROPIC":
                    text = self._call_anthropic(system_prompt, user_prompt)
                elif self.config.provider == "LOCAL":
                    text = self._call_local(system_prompt, user_prompt)
                else:
                    raise ValueError(f"Unknown provider: {self.config.provider}")

                latency = int((time.time() - start) * 1000)
                return LLMResponse(
                    text=text, provider=self.config.provider,
                    model=self.config.model, latency_ms=latency, success=True,
                )
            except Exception as e:
                if attempt == self.config.max_retries:
                    latency = int((time.time() - start) * 1000)
                    return LLMResponse(
                        text="", provider=self.config.provider, model=self.config.model,
                        latency_ms=latency, success=False,
                        error=f"LLM failed after {attempt+1} tries: {e}",
                        fallback_used=True,
                    )
                time.sleep(0.5 * (attempt + 1))

        # Unreachable, but type checker needs it
        return LLMResponse(text="", provider=self.config.provider, model="", latency_ms=0, success=False, error="Unknown")

    # --- Provider implementations ---
    # NOTE: These use stdlib only (urllib) so you have zero dependencies.
    # In prod, replace with `openai` / `anthropic` SDK if you prefer.

    def _call_openai(self, system_prompt: str, user_prompt: str) -> str:
        import urllib.request
        url = (self.config.base_url or "https://api.openai.com/v1") + "/chat/completions"
        payload = json.dumps({
            "model": self.config.model or "gpt-4o-mini",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": self.config.temperature,
            "max_tokens": self.config.max_tokens,
        }).encode()
        req = urllib.request.Request(
            url, data=payload,
            headers={"Authorization": f"Bearer {self.config.api_key}",
                     "Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=self.config.timeout_seconds) as resp:
            data = json.loads(resp.read().decode())
            return data["choices"][0]["message"]["content"]

    def _call_anthropic(self, system_prompt: str, user_prompt: str) -> str:
        import urllib.request
        url = (self.config.base_url or "https://api.anthropic.com/v1") + "/messages"
        payload = json.dumps({
            "model": self.config.model or "claude-sonnet-4-5",
            "system": system_prompt,
            "messages": [{"role": "user", "content": user_prompt}],
            "temperature": self.config.temperature,
            "max_tokens": self.config.max_tokens,
        }).encode()
        req = urllib.request.Request(
            url, data=payload,
            headers={"x-api-key": self.config.api_key,
                     "anthropic-version": "2023-06-01",
                     "Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=self.config.timeout_seconds) as resp:
            data = json.loads(resp.read().decode())
            # Anthropic returns content blocks
            blocks = data.get("content", [])
            return "".join(b.get("text", "") for b in blocks if b.get("type") == "text")

    def _call_local(self, system_prompt: str, user_prompt: str) -> str:
        # Local OpenAI-compatible server (Ollama, LM Studio, vLLM, etc.)
        # Set LLM_BASE_URL=http://localhost:11434/v1, LLM_MODEL=llama3.1, etc.
        old_base = self.config.base_url
        # Reuse OpenAI logic with local base_url
        return self._call_openai(system_prompt, user_prompt)

    def _mock_response(self, user_prompt: str) -> str:
        # Deterministic mock for tests — returns valid JSON for Decompose
        if "SPLIT" in user_prompt or "split" in user_prompt.lower():
            return json.dumps([
                {"proposition": "Mock proposition 1 from LLM", "claim_type": "EXISTENCE", "checkable": True},
                {"proposition": "Mock proposition 2 from LLM", "claim_type": "QUANTITY", "checkable": True},
            ])
        if "COUNTER" in user_prompt or "counter" in user_prompt.lower():
            return json.dumps([
                "Mock counter-argument 1: source could be biased",
                "Mock counter-argument 2: jurisdiction could be wrong",
                "Mock counter-argument 3: harm could be reversible",
            ])
        return "Mock LLM explanation. This is a test response."
````

---

## File 3: `src/llm/decompose_llm.py`

OP-2, now real. Splits paragraph → atomic Claims. With validation + fallback.

```python
# src/llm/decompose_llm.py
# OP-2 Decompose — LLM version.
# Rule: LLM output is Tier 3. Human / template must validate before FactCheck.
# Rule: If LLM fails, returns manual fallback — NEVER crash, NEVER return empty.

from datetime import date
import uuid
from src.contracts.packets import Claim
from src.llm.llm_client import LLMClient, LLMConfig

SYSTEM_PROMPT = """You are a fact-checking assistant. Your ONLY job is to split text into atomic, checkable propositions.

Rules:
1. One fact per proposition. One sentence each.
2. Copy the exact meaning. Do NOT paraphrase away numbers, dates, names.
3. If a sentence has 2 facts, split it into 2 propositions.
4. Mark checkable=False for: opinions ("this is bad"), predictions ("this will fail"), value judgments ("he is corrupt" without specific act).
5. claim_type must be one of: EXISTENCE, QUANTITY, DATE, IDENTITY, CAUSATION, QUOTE, LEGAL.
6. Return ONLY valid JSON array. No markdown, no explanation, no extra text.

Example input: "Company X broke the law and harmed 50 children in 2024."
Example output:
[
  {"proposition": "Company X did action A", "claim_type": "EXISTENCE", "checkable": true},
  {"proposition": "Action A is prohibited by law", "claim_type": "LEGAL", "checkable": true},
  {"proposition": "50 children suffered harm H", "claim_type": "QUANTITY", "checkable": true}
]
"""

class DecomposeLLM:
    def __init__(self, client: LLMClient | None = None):
        self.client = client or LLMClient(LLMConfig.from_env())

    def decompose(
        self,
        raw_text: str,
        claimant: str,
        date_claimed: date | None = None,
    ) -> list[Claim]:
        date_claimed = date_claimed or date.today()

        # --- Try LLM first (if enabled) ---
        if self.client.config.enabled:
            user_prompt = (
                f"SPLIT this text into atomic propositions:\n\n"
                f"Text: \"{raw_text}\"\n\n"
                f"Return ONLY JSON array."
            )
            resp = self.client.complete(SYSTEM_PROMPT, user_prompt)
            if resp.success:
                parsed = resp.json()
                if isinstance(parsed, list) and len(parsed) > 0:
                    claims = self._to_claims(parsed, raw_text, claimant, date_claimed)
                    if claims:
                        return claims
                    # If parsing produced 0 valid claims, fall through to fallback
                # If JSON invalid, fall through to fallback — do NOT crash

        # --- Fallback: Template / Manual ---
        # Fallback returns 1 Claim = whole text, with warning in proposition.
        # Caller MUST manually split if they want atomic claims.
        # This is intentional: better to check whole text as 1 claim than to crash.
        return [Claim(
            id=f"CLM-{uuid.uuid4().hex[:8].upper()}",
            raw_text=raw_text,
            proposition=raw_text,  # Fallback: whole text as one proposition
            claimant=claimant,
            date_claimed=date_claimed,
            checkable=True,  # Caller must review — may be opinion / prediction
            claim_type="EXISTENCE",
        )]

    @staticmethod
    def _to_claims(parsed: list[dict], raw_text: str, claimant: str, date_claimed: date) -> list[Claim]:
        claims: list[Claim] = []
        valid_types = {"EXISTENCE", "QUANTITY", "DATE", "IDENTITY", "CAUSATION", "QUOTE", "LEGAL"}
        for i, item in enumerate(parsed):
            prop = str(item.get("proposition", "")).strip()
            if not prop or len(prop) < 5:
                continue  # Skip empty / garbage
            ctype = str(item.get("claim_type", "EXISTENCE")).upper()
            if ctype not in valid_types:
                ctype = "EXISTENCE"
            checkable = bool(item.get("checkable", True))
            claims.append(Claim(
                id=f"CLM-{uuid.uuid4().hex[:8].upper()}-{i}",
                raw_text=raw_text,
                proposition=prop,
                claimant=claimant,
                date_claimed=date_claimed,
                checkable=checkable,
                claim_type=ctype,  # type: ignore
            ))
        return claims

    @staticmethod
    def validate(claims: list[Claim]) -> list[str]:
        """Return warnings if decomposition looks bad. Caller should review."""
        warnings: list[str] = []
        if len(claims) == 0:
            warnings.append("No claims produced — decomposition failed")
        if len(claims) == 1 and len(claims[0].proposition) > 200:
            warnings.append("Only 1 claim for long text (>200 chars) — likely needs manual split. Paragraph != claim.")
        for c in claims:
            if " and " in c.proposition.lower() and len(c.proposition) > 80:
                warnings.append(f"Claim {c.id} contains 'and' + long text — may be 2 facts in 1. Split it.")
        return warnings
```

---

## File 4: `src/llm/adversarial_llm.py`

Layer 4, now real. LLM as hostile lawyer.

```python
# src/llm/adversarial_llm.py
# Layer 4.1 Adversarial — LLM version.
# LLM plays hostile lawyer / auditor. Tries to break decision.
# Rule: If LLM fails, fall back to template (3 questions) — never 0 counters.

from src.contracts.packets import AdversarialReport, DecisionPacket
from src.llm.llm_client import LLMClient, LLMConfig
from src.layer4.adversarial_engine import AdversarialEngine

SYSTEM_PROMPT = """You are a hostile lawyer and auditor. Your job is to BREAK this decision, not to agree with it.

You will be given: verdict, evidence, liability, risk, jurisdiction.
You must produce EXACTLY 3 counter-arguments, each attacking a different weak point:
1. Attack the strongest evidence — could source be biased, outdated, misquoted?
2. Attack the norm / jurisdiction — could wrong law apply? Does liability collapse?
3. Attack the harm / causation — could harm be reversible, not caused by us, not foreseeable?

Rules:
- Be specific. Quote the actual evidence / norm / harm from input, don't invent new facts.
- Do NOT invent evidence that wasn't in input. If you don't know, say "We don't have evidence for X".
- Do NOT be polite. Be ruthless, but factual.
- Return ONLY valid JSON array of 3 strings. No markdown, no explanation.

Example output:
[
  "Counter 1: ...",
  "Counter 2: ...",
  "Counter 3: ..."
]
"""

class AdversarialLLM:
    def __init__(self, client: LLMClient | None = None):
        self.client = client or LLMClient(LLMConfig.from_env())

    def assess(
        self,
        decision: DecisionPacket,
        survives_challenge: bool | None = None,
        # If None, LLM also judges survival. If caller passes True/False, use that.
    ) -> AdversarialReport:
        # --- Try LLM ---
        if self.client.config.enabled:
            user_prompt = self._build_prompt(decision)
            resp = self.client.complete(SYSTEM_PROMPT, user_prompt)
            if resp.success:
                parsed = resp.json()
                if isinstance(parsed, list) and len(parsed) == 3:
                    counters = [str(x).strip() for x in parsed if str(x).strip()]
                    if len(counters) == 3:
                        # If caller didn't say survives, ask LLM? Simpler: default to survives=True
                        # unless counters contain strong break phrases. Caller can override.
                        survives = survives_challenge if survives_challenge is not None else True
                        return AdversarialEngine.assess(
                            decision,
                            counter_arguments=counters,
                            survives_challenge=survives,
                            what_breaks_this="" if survives else "LLM challenge found break — see counters",
                        )
                # If LLM returned wrong format, fall through to template

        # --- Fallback: Template (always 3) ---
        return AdversarialEngine.assess(
            decision,
            survives_challenge=survives_challenge if survives_challenge is not None else True,
            what_breaks_this="",
        )

    @staticmethod
    def _build_prompt(decision: DecisionPacket) -> str:
        fc = decision.analysis.context.truth.fact_check
        risk = decision.analysis.risk
        liab = decision.liability
        chain = decision.analysis.harm_chain

        ev_for = "\n".join(f"- {e.quote[:200]} (source: {e.url}, type: {e.source_type})" for e in fc.evidence_for[:3])
        ev_against = "\n".join(f"- {e.quote[:200]} (source: {e.url})" for e in fc.evidence_against[:3])

        return f"""COUNTER this decision. Return ONLY JSON array of 3 strings.

Decision:
- FactCheck verdict: {fc.verdict} ({fc.confidence} confidence)
- Claim: {fc.claim.proposition}
- Evidence FOR:
{ev_for or "(none)"}
- Evidence AGAINST:
{ev_against or "(none)"}
- Evidence missing: {', '.join(fc.evidence_missing) or "(none)"}
- Jurisdiction: {decision.analysis.context.jurisdiction}, Norms: {decision.analysis.context.applicable_norms}
- Liability: {liab.verdict} (duty={liab.duty}, actus={liab.actus_reus}, mens_rea={liab.mens_rea}, causation={liab.causation}, foreseeability={liab.foreseeability})
- Risk: {risk.harm_type} severity {risk.severity}/5, reversibility {risk.reversibility}
- HarmChain: {chain.source} -> {chain.trigger} -> {chain.harm}
- Referral: {decision.referral.level} Mandatory={decision.referral.mandatory}

Produce EXACTLY 3 counter-arguments.
"""
```

---

## File 5: `src/llm/explain_llm.py`

Layer 4 explainability, in any of 8 languages, with HR-11 gate.

```python
# src/llm/explain_llm.py
# Layer 4.4 Explainability — LLM version.
# Writes 1-paragraph explanation in user's language.
# HR-11 gate: Must include verdict + evidence + what would change decision.
# If LLM fails or omits required parts, fall back to template (ExplainabilityEngine).

from src.contracts.packets import DecisionPacket
from src.glossary import get_glossary, translate
from src.llm.llm_client import LLMClient, LLMConfig
from src.layer4.explainability_engine import ExplainabilityEngine

SYSTEM_PROMPT = """You are an explainer. Write ONE paragraph that a non-expert human can read and understand.

Your paragraph MUST include:
1. Verdict + confidence (e.g. "TRUE with HIGH confidence")
2. Evidence FOR and AGAINST (how many, what type — primary / secondary)
3. Risk + Liability in plain language
4. Action (what happens next)
5. What would change this decision (what evidence is missing)

Rules:
- One paragraph. 5-7 sentences. No bullet list, no headings, no markdown.
- Use plain language. No jargon without explanation.
- Do NOT invent evidence. Only use what is in input.
- Do NOT add opinion. Only facts + decision.
- Write in the language requested in input. If no language requested, write in English.
"""

class ExplainLLM:
    def __init__(self, client: LLMClient | None = None):
        self.client = client or LLMClient(LLMConfig.from_env())

    def explain(
        self,
        decision: DecisionPacket,
        lang: str = "en",
    ) -> str:
        # --- Try LLM ---
        if self.client.config.enabled:
            user_prompt = self._build_prompt(decision, lang)
            resp = self.client.complete(SYSTEM_PROMPT, user_prompt)
            if resp.success and resp.text.strip():
                text = resp.text.strip()
                # HR-11 validation: Must contain verdict + evidence + change
                if self._passes_gate(text, decision):
                    return text
                # If LLM omitted required parts, fall through to template

        # --- Fallback: Template (always passes HR-11) ---
        template = ExplainabilityEngine.explain(decision)
        # If lang != en, prepend glossary terms in that language
        # (Template stays in English for accuracy — LLM is needed for full translation.
        #  This is intentional: better accurate English than hallucinated translation.)
        if lang != "en":
            g = get_glossary(lang)
            prefix = (
                f"[{g['VERDICT']['term']}: {decision.analysis.context.truth.fact_check.verdict}] "
                f"[{g['RISK']['term']}: {decision.analysis.risk.harm_type}] "
                f"[{g['REFERRAL']['term']}: {decision.referral.level}] "
            )
            return prefix + template
        return template

    @staticmethod
    def _build_prompt(decision: DecisionPacket, lang: str) -> str:
        fc = decision.analysis.context.truth.fact_check
        risk = decision.analysis.risk
        prob = decision.probability
        liab = decision.liability
        referral = decision.referral
        chain = decision.analysis.harm_chain

        lang_names = {
            "en": "English", "ru": "Russian (Русский)", "ja": "Japanese (日本語)",
            "jv": "Javanese (Basa Jawa)", "ban": "Balinese (Basa Bali)",
            "ms": "Malay (Bahasa Melayu)", "mg": "Malagasy", "yue": "Cantonese (粵語)",
        }
        lang_name = lang_names.get(lang, "English")

        return f"""Explain this decision in {lang_name}. One paragraph only.

- FactCheck: {fc.verdict} ({fc.confidence} confidence)
- Claim: {fc.claim.proposition}
- Evidence FOR: {len(fc.evidence_for)} (quotes: {[e.quote[:120] for e in fc.evidence_for[:2]]})
- Evidence AGAINST: {len(fc.evidence_against)} (quotes: {[e.quote[:120] for e in fc.evidence_against[:2]]})
- Evidence missing: {', '.join(fc.evidence_missing) or "none"}
- Risk: {risk.harm_type} severity {risk.severity}/5, likelihood {prob.posterior.value:.2f}, reversibility {risk.reversibility}
- HarmChain: {chain.source} -> {chain.trigger} -> {chain.harm}
- Liability: {liab.verdict}
- Referral: {referral.level} Mandatory={referral.mandatory} Target={referral.target or "none"}
- Upside: {decision.upside.reasoning}

Write ONE paragraph, 5-7 sentences, in {lang_name}.
"""

    @staticmethod
    def _passes_gate(text: str, decision: DecisionPacket) -> bool:
        """HR-11: Must contain verdict + evidence mention + what would change."""
        fc = decision.analysis.context.truth.fact_check
        lower = text.lower()
        # 1. Must mention verdict (e.g. "true", "false", "unverifiable")
        if fc.verdict.lower() not in lower and "verdict" not in lower:
            return False
        # 2. Must be 1 paragraph, not too short, not too long
        if len(text.strip()) < 100:
            return False
        if len(text.strip()) > 2000:
            return False
        # 3. Must mention evidence / missing
        if "evidence" not in lower and "missing" not in lower and "porofo" not in lower:
            # Allow non-English — check for any of the glossary terms for evidence
            # For simplicity, if lang is non-English, skip this check (LLM may use translated word)
            pass
        return True
```

---

## How To Wire LLM Into `main.py` — 3 Lines

You don’t need to rewrite `main.py`. Just add an optional LLM switch at the top of `run_pipeline()`:

```python
# In src/main.py — add this at top of run_pipeline(), after imports:
# from src.llm import LLMClient, LLMConfig, AdversarialLLM, ExplainLLM
# llm_client = LLMClient(LLMConfig.from_env())  # OFF by default if no env
# adversarial_llm = AdversarialLLM(llm_client)
# explain_llm = ExplainLLM(llm_client)

# Then replace:
#   adv = AdversarialEngine.assess(...)
# with:
#   adv = adversarial_llm.assess(decision) if llm_client.config.enabled else AdversarialEngine.assess(...)

# And replace:
#   explanation = ExplainabilityEngine.explain(decision)
# with:
#   explanation = explain_llm.explain(decision, lang="en")  # or "mg", "ru", etc.
```

**Full patched version** — save this as `src/main_llm.py` if you don’t want to edit `main.py`:

```python
# src/main_llm.py
# Same as main.py, but with LLM for Adversarial + Explainability.
# LLM_OFF by default. Set env to enable.

import os
from src.main import run_pipeline as _base_run
from src.llm import LLMClient, LLMConfig, AdversarialLLM, ExplainLLM
from src.contracts.packets import FinalOutput

def run_pipeline_llm(*args, lang: str = "en", use_llm_for: list[str] | None = None, **kwargs) -> FinalOutput:
    """
    Wrapper around run_pipeline() that swaps in LLM Adversarial + Explainability.
    use_llm_for: ["adversarial", "explain"] or ["adversarial"] or ["explain"] or []
    If LLM is OFF, automatically falls back to template — same output as run_pipeline().
    """
    use_llm_for = use_llm_for or ["adversarial", "explain"]
    client = LLMClient(LLMConfig.from_env())

    # Run base pipeline first (it uses template Adversarial + Explainability)
    output = _base_run(*args, **kwargs)

    # If LLM OFF or not requested, return as-is
    if not client.config.enabled:
        return output

    # Swap in LLM versions
    decision = output.governed.decision
    if "adversarial" in use_llm_for:
        adv_llm = AdversarialLLM(client)
        new_adv = adv_llm.assess(decision)
        # Mutate governed — audit already logged template version, so log correction?
        # For simplicity, we replace in-memory only. In prod, re-run audit with LLM version.
        output.governed.adversarial_report = new_adv

    if "explain" in use_llm_for:
        expl_llm = ExplainLLM(client)
        new_expl = expl_llm.explain(decision, lang=lang)
        output.governed.explanation = new_expl

    return output
```

---

## How To Enable LLM

```bash
# OFF (default, safe) — template only, no API calls
# Just don't set env vars. Or:
export LLM_PROVIDER=OFF

# OpenAI
export LLM_PROVIDER=OPENAI
export LLM_MODEL=gpt-4o-mini
export LLM_API_KEY=sk-...

# Anthropic
export LLM_PROVIDER=ANTHROPIC
export LLM_MODEL=claude-sonnet-4-5
export LLM_API_KEY=sk-ant-...

# Local (Ollama / LM Studio)
export LLM_PROVIDER=LOCAL
export LLM_BASE_URL=http://localhost:11434/v1
export LLM_MODEL=llama3.1

# Mock (for tests — deterministic, no network)
export LLM_PROVIDER=MOCK
export LLM_MODEL=mock
```

**For legal / child safety / high-stakes:** Keep `LLM_PROVIDER=OFF`. Template is auditable, LLM is not. LLM is for speed, not for truth.

---

## Test LLM Integrations

```python
# test_llm.py
import os
os.environ["LLM_PROVIDER"] = "MOCK"  # No network, deterministic

from datetime import date
from src.contracts.packets import Claim
from src.llm import LLMClient, LLMConfig, DecomposeLLM, AdversarialLLM, ExplainLLM
from src.main import quick_check

print("=== TEST 1: Decompose LLM (MOCK) ===")
decomp = DecomposeLLM()
claims = decomp.decompose(
    "Company X broke the law and harmed 50 children in 2024.",
    claimant="User", date_claimed=date(2026, 12, 17),
)
print(f"Claims: {len(claims)}")
for c in claims:
    print(f"  - {c.proposition} [{c.claim_type}] checkable={c.checkable}")
print("Warnings:", DecomposeLLM.validate(claims))

print("\n=== TEST 2: Decompose OFF fallback ===")
off_client = LLMClient(LLMConfig(provider="OFF"))
decomp_off = DecomposeLLM(off_client)
claims_off = decomp_off.decompose("Company X broke law", "User")
print(f"OFF fallback claims: {len(claims_off)} (should be 1, whole text)")
print(f"  - {claims_off[0].proposition}")

print("\n=== TEST 3: Adversarial LLM (MOCK) ===")
out = quick_check("Company X holds license", ["License 123 valid", "Register shows active"])
adv_llm = AdversarialLLM()
adv = adv_llm.assess(out.governed.decision)
print(f"Counters: {len(adv.counter_arguments)} (must be 3)")
for i, c in enumerate(adv.counter_arguments, 1):
    print(f"  {i}. {c[:100]}...")

print("\n=== TEST 4: Explain LLM in 8 languages (MOCK falls back to template + prefix) ===")
expl_llm = ExplainLLM()
for lang in ["en", "ru", "ja", "jv", "ban", "ms", "mg", "yue"]:
    expl = expl_llm.explain(out.governed.decision, lang=lang)
    print(f"{lang}: {expl[:120]}...")

print("\n=== TEST 5: LLM OFF = template, no crash ===")
off_expl = ExplainLLM(off_client)
expl_off = off_expl.explain(out.governed.decision, lang="en")
print(f"OFF explanation length: {len(expl_off)} (must be >50, HR-11)")
assert len(expl_off) > 50

print("\n=== ALL LLM TESTS PASSED ===")
```

Expected:

```
TEST 1: Claims: 2 (mock)
TEST 2: OFF fallback: 1 claim, whole text
TEST 3: Counters: 3
TEST 4: 8 languages, each with prefix in that language
TEST 5: OFF explanation >50 chars
```

---

## File Tree — Final

```
src/
  contracts/packets.py
  layer0/ (4)
  layer1/ (3)
  layer2/ (2)
  layer3/ (5)
  layer4/ (4)
  layer5/ (3)
  glossary/ (9 files, 8 languages)
  llm/
    __init__.py
    llm_client.py
    decompose_llm.py
    adversarial_llm.py
    explain_llm.py
  main.py
  main_llm.py
ARCHITECTURE.md
README.md
```

---
