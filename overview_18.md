---

## Batch E — Part 1 / 3

### File 1: `src/glossary/glossary_pa.py`

```python
# src/glossary/glossary_pa.py
# ਪੰਜਾਬੀ — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "ਪਾਲਣਾ", "definition": "ਲਾਗੂ ਕਾਨੂੰਨ, ਨਿਯਮ, ਨੀਤੀ ਦੀ ਪਾਲਣਾ ਕਰਨਾ।", "source": "ਸਾਡੀ ਪਰਿਭਾਸ਼ਾ"},
    "NORM": {"term": "ਮਾਪਦੰਡ", "definition": "ਕਾਨੂੰਨ, ਨਿਯਮ, ਨੀਤੀ, ਮਾਪਦੰਡ, ਇਕਰਾਰਨਾਮਾ — ਪਾਲਣਾ ਕਰਨ ਵਾਲੀ ਇਕਾਈ।", "source": "ਸਾਡੀ ਪਰਿਭਾਸ਼ਾ"},
    "JURISDICTION": {"term": "ਅਧਿਕਾਰ ਖੇਤਰ", "definition": "ਕਿਸ ਦੇਸ਼ / ਖੇਤਰ ਦਾ ਕਾਨੂੰਨ ਲਾਗੂ ਹੁੰਦਾ ਹੈ। RU / EU / US / GLOBAL।", "source": "ਸਾਡੀ ਪਰਿਭਾਸ਼ਾ"},
    "ANALYSIS_DEPTH": {"term": "ਵਿਸ਼ਲੇਸ਼ਣ ਦੀ ਗਹਿਰਾਈ", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT। ਵੱਧ ਅਨਿਸ਼ਚਿਤਤਾ = ਡੂੰਘਾ ਵਿਸ਼ਲੇਸ਼ਣ।", "source": "ਸਾਡਾ ਸਿਸਟਮ"},
    "INFO_STATUS": {"term": "ਜਾਣਕਾਰੀ ਦੀ ਸਥਿਤੀ", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED। ਫੈਸਲੇ ਲਈ ਕਾਫ਼ੀ ਹੈ?", "source": "ਸਾਡਾ ਸਿਸਟਮ"},
    "FACT_CHECK": {"term": "ਤੱਥ ਜਾਂਚ", "definition": "ਦੁਹਰਾਉਣਯੋਗ ਸਬੂਤ ਨਾਲ ਜਾਂਚਯੋਗ ਦਾਅਵੇ ਨੂੰ ਰੇਟ ਕਰੋ। ਕਦੇ ਪੈਰਾ ਰੇਟ ਨਾ ਕਰੋ।", "source": "IFCN"},
    "VERDICT": {"term": "ਫੈਸਲਾ", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED। ClaimReview 1-5।", "source": "ClaimReview"},
    "EVIDENCE": {"term": "ਸਬੂਤ", "definition": "ਪ੍ਰਾਇਮਰੀ > ਸੈਕੰਡਰੀ > ਟਰਸ਼ਰੀ। ਸਹੀ ਹਵਾਲਾ, ਸਾਰ ਨਹੀਂ।", "source": "IFCN"},
    "TRIANGULATION": {"term": "ਤਿਕੋਣੀਕਰਨ", "definition": "ਘੱਟੋ-ਘੱਟ 2 ਸੁਤੰਤਰ ਸਰੋਤ, ਵੱਖਰੇ ਤਰੀਕੇ, ਪ੍ਰੇਰਣਾ, ਦ੍ਰਿਸ਼ਟੀਕੋਣ ਤੋਂ।", "source": "OSINT"},
    "UNCERTAINTY": {"term": "ਅਨਿਸ਼ਚਿਤਤਾ", "definition": "ਹਰ ਅੰਦਾਜ਼ਾ = ਮੁੱਲ + ਸੀਮਾ + ਭਰੋਸਾ + ਕਿਉਂ ਨਹੀਂ ਜਾਣਦੇ।", "source": "ਸਾਡਾ ਸਿਸਟਮ"},
    "SOURCE_CREDIBILITY": {"term": "ਸਰੋਤ ਭਰੋਸੇਯੋਗਤਾ", "definition": "ਪ੍ਰਤੀ ਸਰੋਤ ਸਕੋਰ: ਟਰੈਕ ਰਿਕਾਰਡ, ਪ੍ਰੇਰਣਾ, ਵਿਧੀ, ਸੁਤੰਤਰਤਾ।", "source": "ਸਾਡਾ ਸਿਸਟਮ"},
    "KNOWN_KNOWN": {"term": "ਜਾਣਿਆ ਜਾਣਿਆ", "definition": "ਅਸੀਂ ਜਾਣਦੇ ਹਾਂ ਕਿ ਅਸੀਂ ਜਾਣਦੇ ਹਾਂ। ਪ੍ਰਭਾਵ ਪੁਸ਼ਟੀ।", "source": "ਰਮਸਫੈਲਡ ਮੈਟ੍ਰਿਕਸ"},
    "KNOWN_UNKNOWN": {"term": "ਜਾਣਿਆ ਅਣਜਾਣਿਆ", "definition": "ਅਸੀਂ ਜਾਣਦੇ ਹਾਂ ਕਿ ਅਸੀਂ ਨਹੀਂ ਜਾਣਦੇ। ਠੋਸ ਸਵਾਲ, ਕੋਈ ਜਵਾਬ ਨਹੀਂ।", "source": "ਰਮਸਫੈਲਡ ਮੈਟ੍ਰਿਕਸ"},
    "UNKNOWN_KNOWN": {"term": "ਅਣਜਾਣਿਆ ਜਾਣਿਆ", "definition": "ਅਸੀਂ ਨਹੀਂ ਜਾਣਦੇ ਕਿ ਅਸੀਂ ਜਾਣਦੇ ਹਾਂ। ਗਿਆਨ ਸੰਸਥਾ ਵਿੱਚ ਹੈ, ਅਜੇ ਸਾਡੇ ਕੋਲ ਨਹੀਂ ਆਇਆ।", "source": "ਰਮਸਫੈਲਡ ਮੈਟ੍ਰਿਕਸ"},
    "UNKNOWN_UNKNOWN": {"term": "ਅਣਜਾਣਿਆ ਅਣਜਾਣਿਆ", "definition": "ਅਸੀਂ ਨਹੀਂ ਜਾਣਦੇ ਕਿ ਅਸੀਂ ਨਹੀਂ ਜਾਣਦੇ। ਅੰਨ੍ਹਾ ਧੱਬਾ।", "source": "ਰਮਸਫੈਲਡ ਮੈਟ੍ਰਿਕਸ"},
    "EMERGENT": {"term": "ਉੱਭਰਦਾ", "definition": "ਹਿੱਸਿਆਂ ਦੇ ਆਪਸੀ ਪ੍ਰਭਾਵ ਦਾ ਨਤੀਜਾ, ਇੱਕ ਹਿੱਸੇ ਤੋਂ ਅੰਦਾਜ਼ਾ ਨਹੀਂ ਲਗਾਇਆ ਜਾ ਸਕਦਾ।", "source": "ਸਾਡਾ ਸਿਸਟਮ"},
    "RISK": {"term": "ਜੋਖਮ", "definition": "ਟੀਚਿਆਂ 'ਤੇ ਅਨਿਸ਼ਚਿਤਤਾ ਦਾ ਪ੍ਰਭਾਵ। ਜੋਖਮ = ਸੰਭਾਵਨਾ × ਗੰਭੀਰਤਾ।", "source": "ISO 31000"},
    "HARM": {"term": "ਨੁਕਸਾਨ", "definition": "ਠੋਸ ਨੁਕਸਾਨ: ਵਿੱਤੀ, ਗੋਪਨੀਯਤਾ, ਸੁਰੱਖਿਆ, ਕਾਨੂੰਨੀ, ਸਾਖ।", "source": "ਸਾਡਾ ਸਿਸਟਮ"},
    "SEVERITY": {"term": "ਗੰਭੀਰਤਾ", "definition": "ਨੁਕਸਾਨ ਹੋਵੇ ਤਾਂ ਕਿੰਨਾ ਮਾੜਾ: 1-5।", "source": "ਸਾਡਾ ਸਿਸਟਮ"},
    "LIKELIHOOD": {"term": "ਸੰਭਾਵਨਾ", "definition": "ਹੋਣ ਦੀ ਸੰਭਾਵਨਾ।", "source": "ISO 31000"},
    "MITIGATION": {"term": "ਘਟਾਉਣਾ", "definition": "ਜੋਖਮ ਘਟਾਓ / ਖਤਮ ਕਰੋ / ਟ੍ਰਾਂਸਫਰ ਕਰੋ / ਪਤਾ ਲਗਾਓ।", "source": "ਸਾਡਾ ਸਿਸਟਮ"},
    "REVERSIBILITY": {"term": "ਵਾਪਸੀਯੋਗਤਾ", "definition": "ਨੁਕਸਾਨ ਵਾਪਸ ਲਿਆ ਜਾ ਸਕਦਾ ਹੈ? ਪੂਰੀ ਤਰ੍ਹਾਂ / ਅੰਸ਼ਕ / ਵਾਪਸ ਨਾ ਹੋਣ ਵਾਲਾ।", "source": "ਸਾਡਾ ਸਿਸਟਮ"},
    "HAZARD_SOURCE": {"term": "ਖਤਰਾ ਸਰੋਤ", "definition": "ਜੋ ਨੁਕਸਾਨ ਪਹੁੰਚਾ ਸਕਦਾ ਹੈ: ਮਨੁੱਖ, ਤਕਨਾਲੋਜੀ, ਡਾਟਾ, ਪ੍ਰਕਿਰਿਆ, ਬਾਹਰੀ, ਢਾਂਚਾ, ਜਾਣਕਾਰੀ।", "source": "ਸਾਡਾ ਸਿਸਟਮ"},
    "HARM_CHAIN": {"term": "ਨੁਕਸਾਨ ਲੜੀ", "definition": "ਸਰੋਤ → ਟ੍ਰਿਗਰ → ਰਸਤਾ → ਕਮਜ਼ੋਰੀ → ਨੁਕਸਾਨ।", "source": "ਸਾਡਾ ਸਿਸਟਮ"},
    "BREAKPOINT": {"term": "ਬ੍ਰੇਕਪੁਆਇੰਟ", "definition": "ਲੜੀ ਕਿੱਥੇ ਸਭ ਤੋਂ ਸਸਤੀ ਤੋੜੀਏ: ਸਰੋਤ / ਟ੍ਰਿਗਰ / ਰਸਤਾ / ਕਮਜ਼ੋਰੀ।", "source": "ਸਾਡਾ ਸਿਸਟਮ"},
    "CASCADE": {"term": "ਕੈਸਕੇਡ", "definition": "ਇੱਕ ਨੁਕਸਾਨ ਦੂਜੇ ਨੂੰ ਖਿੱਚਦਾ ਹੈ। ਐਕਸਪੋਜ਼ਰ: ਸਿੱਧਾ / ਅਸਿੱਧਾ / ਸੰਚਿਤ / ਕੈਸਕੇਡ।", "source": "ਸਾਡਾ ਸਿਸਟਮ"},
    "BASE_RATE": {"term": "ਬੇਸ ਰੇਟ", "definition": "ਸਬੂਤ ਤੋਂ ਪਹਿਲਾਂ ਸੰਭਾਵਨਾ। ਆਮ ਤੌਰ 'ਤੇ ਇਹ ਕਿੰਨੀ ਵਾਰ ਹੁੰਦਾ ਹੈ?", "source": "ਬੇਜ਼"},
    "BAYES_THEOREM": {"term": "ਬੇਜ਼ ਥਿਊਰਮ", "definition": "ਪਹਿਲਾਂ → ਸਬੂਤ → ਬਾਅਦ। P(A|B) = P(B|A) × P(A) / P(B)।", "source": "ਬੇਜ਼"},
    "EXPECTED_VALUE": {"term": "ਉਮੀਦ ਕੀਤਾ ਮੁੱਲ", "definition": "P × ਮੁੱਲ। ਫੈਸਲਾ «P ਵੱਡਾ» ਨਹੀਂ, «ਲਾਭ > ਨੁਕਸਾਨ?»", "source": "ਸਾਡਾ ਸਿਸਟਮ"},
    "EXPECTED_LOSS": {"term": "ਉਮੀਦ ਕੀਤਾ ਨੁਕਸਾਨ", "definition": "P × ਪ੍ਰਭਾਵ।", "source": "ਸਾਡਾ ਸਿਸਟਮ"},
    "OPTIMISM_BIAS": {"term": "ਆਸ਼ਾਵਾਦ ਪੱਖਪਾਤ", "definition": "ਵਿਚਾਰ ਮਾਲਕ P(ਸਫਲਤਾ) ਨੂੰ ਅਸਲੀਅਤ ਤੋਂ ਵੱਧ ਆਂਕਦਾ ਹੈ। LR=0.7 ਨਾਲ ਕੈਲੀਬ੍ਰੇਟ ਕਰੋ।", "source": "ਸਾਡਾ ਸਿਸਟਮ, N7"},
    "CRIMINAL_LIABILITY": {"term": "ਅਪਰਾਧਿਕ ਦੇਣਦਾਰੀ", "definition": "ਰਾਜ ਬਨਾਮ ਵਿਅਕਤੀ, ਸਜ਼ਾ, ਅਪਰਾਧ ਤੱਤ ਲੋੜੀਂਦੇ।", "source": "ਸਾਡੀ ਪਰਿਭਾਸ਼ਾ"},
    "CIVIL_LIABILITY": {"term": "ਸਿਵਲ ਦੇਣਦਾਰੀ", "definition": "ਪੀੜਤ ਬਨਾਮ ਵਿਅਕਤੀ, ਮੁਆਵਜ਼ਾ / ਨੁਕਸਾਨ।", "source": "ਸਾਡੀ ਪਰਿਭਾਸ਼ਾ"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "ਵਰਜਿਤ ਕਾਰਵਾਈ / ਅਕਰਮ। ਤੱਤ C1-act।", "source": "ਅਪਰਾਧਿਕ ਕਾਨੂੰਨ"},
    "MENS_REA": {"term": "Mens Rea", "definition": "ਮਾਨਸਿਕ ਸਥਿਤੀ: ਜਾਣਬੁੱਝ ਕੇ / ਲਾਪਰਵਾਹੀ / ਬੇਪਰਵਾਹ।", "source": "ਅਪਰਾਧਿਕ ਕਾਨੂੰਨ"},
    "CAUSATION": {"term": "ਕਾਰਨਤਾ", "definition": "ਮੇਰੀ ਕਾਰਵਾਈ ਨੇ ਨੁਕਸਾਨ ਲਿਆਂਦਾ। ਸਿੱਧਾ ਕਾਰਨ ਸਬੰਧ।", "source": "ਸਾਡੀ ਪਰਿਭਾਸ਼ਾ"},
    "FORESEEABILITY": {"term": "ਪੂਰਵ-ਅਨੁਮੇਯਤਾ", "definition": "ਇੱਕ ਸਮਝਦਾਰ ਵਿਅਕਤੀ ਲਈ ਨੁਕਸਾਨ ਪੂਰਵ-ਅਨੁਮੇਯ ਸੀ?", "source": "ਸਾਡੀ ਪਰਿਭਾਸ਼ਾ, V5"},
    "DUTY": {"term": "ਫਰਜ਼", "definition": "ਕਾਨੂੰਨ, ਇਕਰਾਰਨਾਮਾ, ਭੂਮਿਕਾ ਤੋਂ ਪੀੜਤ ਪ੍ਰਤੀ ਫਰਜ਼ ਸੀ?", "source": "ਸਾਡੀ ਪਰਿਭਾਸ਼ਾ, V1"},
    "CONTACT_PLAN": {"term": "ਸੰਪਰਕ ਯੋਜਨਾ", "definition": "ਕਿਸ ਨਾਲ, ਕਿਸ ਕ੍ਰਮ ਵਿੱਚ ਸੰਪਰਕ ਕਰੀਏ। MUST / SHOULD / OPTIONAL / DEFER / DO_NOT।", "source": "ਸਾਡਾ ਸਿਸਟਮ"},
    "DECISION_MAKER": {"term": "ਫੈਸਲਾ ਲੈਣ ਵਾਲਾ", "definition": "ਉਨ੍ਹਾਂ ਤੋਂ ਬਿਨਾਂ ਅਸੀਂ ਕੰਮ ਨਹੀਂ ਕਰ ਸਕਦੇ।", "source": "ਸਾਡਾ ਸਿਸਟਮ"},
    "MEDIATOR": {"term": "ਵਿਚੋਲਾ", "definition": "ਵਿਵਾਦ ਵਿੱਚ ਨਿਰਪੱਖ ਵਿਚੋਲਾ। ਵਿਵਾਦ ਵਿੱਚ ਸਿੱਧੀ ਗੱਲ ਖਤਰਨਾਕ ਹੈ।", "source": "ਸਾਡਾ ਸਿਸਟਮ"},
    "REFERRAL": {"term": "ਰੈਫਰਲ", "definition": "ਮਾਮਲਾ ਏਜੰਸੀ ਨੂੰ ਭੇਜਿਆ, ਤਤਕਾਲਤਾ, ਕੀ ਟ੍ਰਾਂਸਫਰ ਕਰੀਏ। EMERGENCY / URGENT / SOON / ROUTINE।", "source": "ਸਾਡਾ ਸਿਸਟਮ"},
    "MANDATORY": {"term": "ਲਾਜ਼ਮੀ", "definition": "ਜ਼ਰੂਰ ਭੇਜੋ, ਇਕੱਲੇ ਹੱਲ ਨਹੀਂ ਕਰ ਸਕਦੇ। ਮਨੁੱਖ ਨੂੰ ਪੁਸ਼ਟੀ ਕਰਨੀ ਚਾਹੀਦੀ ਹੈ।", "source": "ਸਾਡਾ ਸਿਸਟਮ"},
    "ADVERSARIAL": {"term": "ਵਿਰੋਧੀ", "definition": "ਆਪਣੇ ਸਿੱਟੇ ਨੂੰ ਤੋੜਨ ਦੀ ਕੋਸ਼ਿਸ਼ ਕਰੋ। ਬਿਲਕੁਲ 3 ਵਿਰੋਧੀ ਦਲੀਲਾਂ।", "source": "ਸਾਡਾ ਸਿਸਟਮ"},
    "BIAS": {"term": "ਪੱਖਪਾਤ", "definition": "ਜਾਂਚਕਰਤਾ ਦੀ ਜਾਂਚ ਕਰੋ। ਚੋਣ / ਸਰੋਤ / ਅਧਿਕਾਰ ਖੇਤਰ / ਪੁਸ਼ਟੀ / ਆਸ਼ਾਵਾਦ।", "source": "ਸਾਡਾ ਸਿਸਟਮ"},
    "HUMAN_IN_LOOP": {"term": "ਲੂਪ ਵਿੱਚ ਮਨੁੱਖ", "definition": "ਕੀ ਮਨੁੱਖ ਨੂੰ ਸੰਭਾਲਣਾ ਚਾਹੀਦਾ ਹੈ? AUTO / HUMAN_REVIEW / STOP।", "source": "ਸਾਡਾ ਸਿਸਟਮ"},
    "EXPLAINABILITY": {"term": "ਵਿਆਖਿਆਯੋਗਤਾ", "definition": "ਕੀ ਮਨੁੱਖ ਇਸਨੂੰ 1 ਪੈਰੇ ਵਿੱਚ ਸਮਝ ਸਕਦਾ ਹੈ? ਨਹੀਂ ਤਾਂ — ਲੜੀ ਟੁੱਟੀ ਹੈ।", "source": "ਸਾਡਾ ਸਿਸਟਮ"},
    "AUDIT": {"term": "ਆਡਿਟ", "definition": "ਅਪਰਿਵਰਤਨਸ਼ੀਲ ਲੌਗ। ਕਦੇ ਓਵਰਰਾਈਟ ਨਾ ਕਰੋ।", "source": "ਸਾਡਾ ਸਿਸਟਮ"},
    "PRECEDENT": {"term": "ਮਿਸਾਲ", "definition": "ਪਿਛਲੇ ਮਾਮਲਿਆਂ ਤੋਂ ਅਸੀਂ ਕੀ ਸਿੱਖਿਆ? ਇਤਿਹਾਸ ਤੋਂ ਅਸਲੀ ਬੇਸ ਰੇਟ।", "source": "ਸਾਡਾ ਸਿਸਟਮ"},
    "SCENARIO": {"term": "ਦ੍ਰਿਸ਼", "definition": "ਜੇ ਅਸੀਂ ਗਲਤ ਹਾਂ ਤਾਂ? ਕਾਰਵਾਈ+ਸਹੀ / ਕਾਰਵਾਈ+ਗਲਤ / ਕਾਰਵਾਈ ਨਹੀਂ+ਗਲਤ।", "source": "ਸਾਡਾ ਸਿਸਟਮ"},
    "FALSE_POSITIVE": {"term": "ਝੂਠਾ ਸਕਾਰਾਤਮਕ", "definition": "ਅਸੀਂ ਕਾਰਵਾਈ ਕੀਤੀ, ਪਰ ਫੈਸਲਾ FALSE ਸੀ। ਸਾਖ ਨੁਕਸਾਨ, ਕਾਨੂੰਨੀ ਜੋਖਮ।", "source": "ਸਾਡਾ ਸਿਸਟਮ"},
    "FALSE_NEGATIVE": {"term": "ਝੂਠਾ ਨਕਾਰਾਤਮਕ", "definition": "ਅਸੀਂ ਕਾਰਵਾਈ ਨਹੀਂ ਕੀਤੀ, ਪਰ ਫੈਸਲਾ TRUE ਸੀ। ਨੁਕਸਾਨ ਹੋਇਆ।", "source": "ਸਾਡਾ ਸਿਸਟਮ"},
}
```

### File 2: `src/glossary/glossary_ps.py`

```python
# src/glossary/glossary_ps.py
# پښتو — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "اطاعت", "definition": "د پلي کېدونکي قانون، قواعدو، پالیسۍ تعقیب.", "source": "زموږ تعریف"},
    "NORM": {"term": "نورم", "definition": "قانون، قاعده، پالیسي، معیار، تړون — هغه واحد چې باید تعقیب شي.", "source": "زموږ تعریف"},
    "JURISDICTION": {"term": "قضايي صلاحیت", "definition": "د کوم هېواد / سیمې قانون پلي کېږي. RU / EU / US / GLOBAL.", "source": "زموږ تعریف"},
    "ANALYSIS_DEPTH": {"term": "د تحلیل ژوروالی", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT. ډېر ناڅرګندتیا = ژور تحلیل.", "source": "زموږ سیسټم"},
    "INFO_STATUS": {"term": "د معلوماتو حالت", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED. د پرېکړې لپاره کافي دي?", "source": "زموږ سیسټم"},
    "FACT_CHECK": {"term": "د حقیقت کتنه", "definition": "د بیا تولیدېدونکي ثبوت سره د چکېدونکي ادعا درجه ورکړئ. هېڅکله یوه پاراګراف درجه مه ورکوئ.", "source": "IFCN"},
    "VERDICT": {"term": "پرېکړه", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED. ClaimReview 1-5.", "source": "ClaimReview"},
    "EVIDENCE": {"term": "ثبوت", "definition": "لومړی > دوهم > درېیم. کره اقتباس، لنډیز نه.", "source": "IFCN"},
    "TRIANGULATION": {"term": "درې اړخیزه تایید", "definition": "لږ تر لږه 2 خپلواکې سرچینې، بېلابېلو میتودونو، هڅونو، لیدلورو سره.", "source": "OSINT"},
    "UNCERTAINTY": {"term": "ناڅرګندتیا", "definition": "هر اټکل = ارزښت + لړۍ + باور + ولې نه پوهېږو.", "source": "زموږ سیسټم"},
    "SOURCE_CREDIBILITY": {"term": "د سرچینې باوريتوب", "definition": "په هره سرچینه کې نمرې: ریکارډ، هڅونه، میتود، خپلواکي.", "source": "زموږ سیسټم"},
    "KNOWN_KNOWN": {"term": "پېژندل شوی پېژندل شوی", "definition": "موږ پوهېږو چې موږ پوهېږو. اغېز تایید شوی.", "source": "د رمزفیلډ ماټریکس"},
    "KNOWN_UNKNOWN": {"term": "پېژندل شوی نا پېژندل شوی", "definition": "موږ پوهېږو چې موږ نه پوهېږو. یوه مشخصه پوښتنه، هېڅ ځواب نشته.", "source": "د رمزفیلډ ماټریکس"},
    "UNKNOWN_KNOWN": {"term": "نا پېژندل شوی پېژندل شوی", "definition": "موږ نه پوهېږو چې موږ پوهېږو. پوهه په سازمان کې ده، لا تر موږه نه ده رسېدلې.", "source": "د رمزفیلډ ماټریکس"},
    "UNKNOWN_UNKNOWN": {"term": "نا پېژندل شوی نا پېژندل شوی", "definition": "موږ نه پوهېږو چې موږ نه پوهېږو. ړوند ځای.", "source": "د رمزفیلډ ماټریکس"},
    "EMERGENT": {"term": "راڅرګندېدونکی", "definition": "د برخو د متقابل عمل پایله، له یوې برخې څخه وړاندوینه نشي کېدای.", "source": "زموږ سیسټم"},
    "RISK": {"term": "خطر", "definition": "په موخو باندې د ناڅرګندتیا اغېز. خطر = احتمال × شدت.", "source": "ISO 31000"},
    "HARM": {"term": "زیان", "definition": "مشخص زیان: مالي، محرمیت، خوندیتوب، حقوقي، شهرت.", "source": "زموږ سیسټم"},
    "SEVERITY": {"term": "شدت", "definition": "که زیان وشي، څومره بد دی: 1-5.", "source": "زموږ سیسټم"},
    "LIKELIHOOD": {"term": "احتمال", "definition": "د پېښېدو چانس.", "source": "ISO 31000"},
    "MITIGATION": {"term": "کمول", "definition": "خطر کم کړه / له منځه یوسه / ولېږدوه / ومومه.", "source": "زموږ سیسټم"},
    "REVERSIBILITY": {"term": "بیرته راګرځېدل", "definition": "زیان بېرته اخیستل کېدای شي؟ په بشپړ ډول / په جزوي ډول / نه بیرته راګرځېدونکی.", "source": "زموږ سیسټم"},
    "HAZARD_SOURCE": {"term": "د خطر سرچینه", "definition": "هغه څه چې زیان رسولای شي: انسان، ټکنالوژي، ډاټا، پروسه، بهرنی، جوړښت، معلومات.", "source": "زموږ سیسټم"},
    "HARM_CHAIN": {"term": "د زیان زنځیر", "definition": "سرچینه → محرک → لاره → کمزوري → زیان.", "source": "زموږ سیسټم"},
    "BREAKPOINT": {"term": "د ماتېدو ټکی", "definition": "زنځیر چیرته تر ټولو ارزانه ماتوو: سرچینه / محرک / لاره / کمزوري.", "source": "زموږ سیسټم"},
    "CASCADE": {"term": "کاسکیډ", "definition": "یو زیان بل راوباسي. مخامخ کېدل: مستقیم / غیر مستقیم / راټولېدونکی / کاسکیډ.", "source": "زموږ سیسټم"},
    "BASE_RATE": {"term": "بنسټیزه کچه", "definition": "د ثبوت دمخه احتمال. په عمومي ډول دا څومره ځله پېښېږي?", "source": "بیز"},
    "BAYES_THEOREM": {"term": "د بیز تیوري", "definition": "مخکې → ثبوت → وروسته. P(A|B) = P(B|A) × P(A) / P(B).", "source": "بیز"},
    "EXPECTED_VALUE": {"term": "تمه شوې ارزښت", "definition": "P × ارزښت. پرېکړه «P لوی دی» نه ده، «ګټه > زیان؟»", "source": "زموږ سیسټم"},
    "EXPECTED_LOSS": {"term": "تمه شوې زیان", "definition": "P × اغېز.", "source": "زموږ سیسټم"},
    "OPTIMISM_BIAS": {"term": "د خوشبینۍ تعصب", "definition": "د نظر خاوند P(بریالیتوب) له واقعیت څخه لوړ ارزوي. LR=0.7 سره کالیبریټ کړه.", "source": "زموږ سیسټم, N7"},
    "CRIMINAL_LIABILITY": {"term": "جنایي مسؤلیت", "definition": "دولت vs کس، سزا، د جرم عناصرو ته اړتیا.", "source": "زموږ تعریف"},
    "CIVIL_LIABILITY": {"term": "مدني مسؤلیت", "definition": "قرباني vs کس، جبران / زیان.", "source": "زموږ تعریف"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "منع شوی عمل / نه کول. عنصر C1-act.", "source": "جنایي قانون"},
    "MENS_REA": {"term": "Mens Rea", "definition": "ذهني حالت: قصدي / غفلت / بې احتیاطي.", "source": "جنایي قانون"},
    "CAUSATION": {"term": "علتیت", "definition": "زما عمل زیان راوړ. مستقیم علت اړیکه.", "source": "زموږ تعریف"},
    "FORESEEABILITY": {"term": "وړاندوینه", "definition": "ایا د یوه معقول کس لپاره زیان وړاندوینه کېدای شو؟", "source": "زموږ تعریف, V5"},
    "DUTY": {"term": "دنده", "definition": "د قانون، تړون، رول له مخې قرباني ته دنده وه؟", "source": "زموږ تعریف, V1"},
    "CONTACT_PLAN": {"term": "د اړیکې پلان", "definition": "له چا سره، په کوم ترتیب کې اړیکه ونیسئ. MUST / SHOULD / OPTIONAL / DEFER / DO_NOT.", "source": "زموږ سیسټم"},
    "DECISION_MAKER": {"term": "پرېکړه کوونکی", "definition": "له هغوی پرته موږ عمل نشو کولای.", "source": "زموږ سیسټم"},
    "MEDIATOR": {"term": "منځګړی", "definition": "په شخړه کې بې طرفه منځګړی. په شخړه کې مستقیمې خبرې خطرناکې دي.", "source": "زموږ سیسټم"},
    "REFERRAL": {"term": "راجع کول", "definition": "دوسیه ادارې ته استول شوې، بیړنیتوب، څه ولېږدول شي. EMERGENCY / URGENT / SOON / ROUTINE.", "source": "زموږ سیسټم"},
    "MANDATORY": {"term": "جبري", "definition": "باید راجع شي، یوازې نشو حل کولای. انسان باید تایید کړي.", "source": "زموږ سیسټم"},
    "ADVERSARIAL": {"term": "مخالف", "definition": "هڅه وکړه خپله پایله ماته کړې. دقیق 3 مخالف دلیلونه.", "source": "زموږ سیسټم"},
    "BIAS": {"term": "تعصب", "definition": "ک
```
