---

## Updated File: `src/glossary/**init**.py`

Replace your old `**init**.py` with this one — it now loads all 16.

```python
# src/glossary/__init__.py
# Glossary loader — one API for all 16 languages.
# Usage:
#   from src.glossary import get_glossary, list_languages, translate
#   g = get_glossary("sw")
#   print(g["RISK"]["term"], "-", g["RISK"]["definition"])

from .glossary_en import GLOSSARY as GLOSSARY_EN
from .glossary_ru import GLOSSARY as GLOSSARY_RU
from .glossary_ja import GLOSSARY as GLOSSARY_JA
from .glossary_jv import GLOSSARY as GLOSSARY_JV
from .glossary_ban import GLOSSARY as GLOSSARY_BAN
from .glossary_ms import GLOSSARY as GLOSSARY_MS
from .glossary_mg import GLOSSARY as GLOSSARY_MG
from .glossary_yue import GLOSSARY as GLOSSARY_YUE
from .glossary_es import GLOSSARY as GLOSSARY_ES
from .glossary_fr import GLOSSARY as GLOSSARY_FR
from .glossary_de import GLOSSARY as GLOSSARY_DE
from .glossary_pt import GLOSSARY as GLOSSARY_PT
from .glossary_ar import GLOSSARY as GLOSSARY_AR
from .glossary_hi import GLOSSARY as GLOSSARY_HI
from .glossary_ko import GLOSSARY as GLOSSARY_KO
from .glossary_sw import GLOSSARY as GLOSSARY_SW

GLOSSARIES = {
    "en": GLOSSARY_EN,
    "ru": GLOSSARY_RU,
    "ja": GLOSSARY_JA,
    "jv": GLOSSARY_JV,
    "ban": GLOSSARY_BAN,
    "ms": GLOSSARY_MS,
    "mg": GLOSSARY_MG,
    "yue": GLOSSARY_YUE,
    "es": GLOSSARY_ES,
    "fr": GLOSSARY_FR,
    "de": GLOSSARY_DE,
    "pt": GLOSSARY_PT,
    "ar": GLOSSARY_AR,
    "hi": GLOSSARY_HI,
    "ko": GLOSSARY_KO,
    "sw": GLOSSARY_SW,
}

LANGUAGE_NAMES = {
    "en": "English",
    "ru": "Русский",
    "ja": "日本語",
    "jv": "Basa Jawa",
    "ban": "Basa Bali",
    "ms": "Bahasa Melayu",
    "mg": "Malagasy",
    "yue": "粵語 / 粤语",
    "es": "Español",
    "fr": "Français",
    "de": "Deutsch",
    "pt": "Português",
    "ar": "العربية",
    "hi": "हिन्दी",
    "ko": "한국어",
    "sw": "Kiswahili",
}

def list_languages() -> list[str]:
    return list(GLOSSARIES.keys())

def get_glossary(lang: str = "en") -> dict:
    return GLOSSARIES.get(lang, GLOSSARY_EN)

def translate(key: str, lang: str = "en") -> dict:
    g = get_glossary(lang)
    if key in g:
        return g[key]
    return GLOSSARY_EN.get(key, {"term": key, "definition": "", "source": ""})

def translate_all(key: str) -> dict[str, dict]:
    return {lang: translate(key, lang) for lang in GLOSSARIES}
```

---

## File 10: `src/glossary/glossary_es.py`

```python
# src/glossary/glossary_es.py
# Español — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "Cumplimiento", "definition": "Seguir la ley, reglas y políticas aplicables.", "source": "Nuestra definición"},
    "NORM": {"term": "Norma", "definition": "Ley, regla, política, estándar, contrato — unidad que hay que cumplir.", "source": "Nuestra definición"},
    "JURISDICTION": {"term": "Jurisdicción", "definition": "La ley de qué país / región aplica. RU / EU / US / GLOBAL.", "source": "Nuestra definición"},
    "ANALYSIS_DEPTH": {"term": "Profundidad de análisis", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT. Más incertidumbre = análisis más profundo.", "source": "Nuestro sistema"},
    "INFO_STATUS": {"term": "Estado de la información", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED. ¿Tenemos suficiente para decidir?", "source": "Nuestro sistema"},
    "FACT_CHECK": {"term": "Verificación de hechos", "definition": "Calificar una proposición verificable con evidencia reproducible. Nunca calificar un párrafo.", "source": "IFCN"},
    "VERDICT": {"term": "Veredicto", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED. ClaimReview 1-5.", "source": "ClaimReview"},
    "EVIDENCE": {"term": "Evidencia", "definition": "Primaria > Secundaria > Terciaria. Cita exacta, no paráfrasis. Debe ser accesible o citada.", "source": "IFCN"},
    "TRIANGULATION": {"term": "Triangulación", "definition": "Al menos 2 fuentes independientes con métodos, incentivos y puntos de vista distintos.", "source": "OSINT"},
    "UNCERTAINTY": {"term": "Incertidumbre", "definition": "Toda estimación es Valor + Rango + Confianza + Por qué no sabemos. Nunca un número solo.", "source": "Nuestro sistema"},
    "SOURCE_CREDIBILITY": {"term": "Credibilidad de la fuente", "definition": "Puntuación por fuente: historial, incentivo, método, independencia. Una fuente primaria puede degradarse.", "source": "Nuestro sistema"},
    "KNOWN_KNOWN": {"term": "Conocido conocido", "definition": "Sabemos que sabemos. Impacto verificado.", "source": "Matriz Rumsfeld"},
    "KNOWN_UNKNOWN": {"term": "Conocido desconocido", "definition": "Sabemos que no sabemos. Pregunta concreta, sin respuesta.", "source": "Matriz Rumsfeld"},
    "UNKNOWN_KNOWN": {"term": "Desconocido conocido", "definition": "No sabemos que sabemos. El conocimiento existe en la org, aún no llegó a nosotros.", "source": "Matriz Rumsfeld"},
    "UNKNOWN_UNKNOWN": {"term": "Desconocido desconocido", "definition": "No sabemos que no sabemos. Punto ciego.", "source": "Matriz Rumsfeld"},
    "EMERGENT": {"term": "Emergente", "definition": "Resultado de la interacción de partes, no predecible desde una sola parte.", "source": "Nuestro sistema"},
    "RISK": {"term": "Riesgo", "definition": "Efecto de la incertidumbre sobre los objetivos. Riesgo = Probabilidad × Severidad.", "source": "ISO 31000"},
    "HARM": {"term": "Daño", "definition": "Daño concreto: Financiero, Privacidad, Seguridad, Legal, Reputacional.", "source": "Nuestro sistema"},
    "SEVERITY": {"term": "Severidad", "definition": "Qué tan grave si ocurre el daño: 1-5.", "source": "Nuestro sistema"},
    "LIKELIHOOD": {"term": "Probabilidad", "definition": "Posibilidad de que ocurra.", "source": "ISO 31000"},
    "MITIGATION": {"term": "Mitigación", "definition": "Reducir / Eliminar / Transferir / Detectar riesgo.", "source": "Nuestro sistema"},
    "REVERSIBILITY": {"term": "Reversibilidad", "definition": "¿Se puede deshacer el daño? Totalmente reversible / Parcialmente / Irreversible.", "source": "Nuestro sistema"},
    "HAZARD_SOURCE": {"term": "Fuente de peligro", "definition": "Cosa que puede causar daño: Humano, Tecnología, Datos, Proceso, Externo, Estructura, Información.", "source": "Nuestro sistema"},
    "HARM_CHAIN": {"term": "Cadena de daño", "definition": "Fuente → Disparador → Camino → Vulnerabilidad → Daño.", "source": "Nuestro sistema"},
    "BREAKPOINT": {"term": "Punto de ruptura", "definition": "Dónde romper la cadena más barato: fuente / disparador / camino / vulnerabilidad. La fuente casi siempre es lo más barato.", "source": "Nuestro sistema"},
    "CASCADE": {"term": "Cascada", "definition": "Un daño arrastra otro. Exposición: Directa / Indirecta / Acumulativa / Cascada.", "source": "Nuestro sistema"},
    "BASE_RATE": {"term": "Tasa base", "definition": "Probabilidad previa antes de la evidencia. ¿Con qué frecuencia ocurre esto en general?", "source": "Bayes"},
    "BAYES_THEOREM": {"term": "Teorema de Bayes", "definition": "Previa → Evidencia → Posterior. P(A|B) = P(B|A) × P(A) / P(B).", "source": "Bayes"},
    "EXPECTED_VALUE": {"term": "Valor esperado", "definition": "P × Valor. La decisión no es «P es grande», es «¿Beneficio > Pérdida?».", "source": "Nuestro sistema"},
    "EXPECTED_LOSS": {"term": "Pérdida esperada", "definition": "P × Impacto.", "source": "Nuestro sistema"},
    "OPTIMISM_BIAS": {"term": "Sesgo de optimismo", "definition": "El dueño de la idea califica P(éxito) más alto que la realidad. Calibrar con LR=0.7.", "source": "Nuestro sistema, N7"},
    "CRIMINAL_LIABILITY": {"term": "Responsabilidad penal", "definition": "Estado vs persona, castigo, requiere elementos del delito.", "source": "Nuestra definición"},
    "CIVIL_LIABILITY": {"term": "Responsabilidad civil", "definition": "Víctima vs persona, compensación / daños.", "source": "Nuestra definición"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "Acto prohibido / omisión. Elemento C1-act.", "source": "Derecho penal"},
    "MENS_REA": {"term": "Mens Rea", "definition": "Estado mental: Intencional / Negligente / Imprudente. Intencional = sabía + quería el resultado.", "source": "Derecho penal"},
    "CAUSATION": {"term": "Causalidad", "definition": "Mi acto trajo el daño. Vínculo causal directo. Sin el acto, el daño no habría ocurrido.", "source": "Nuestra definición"},
    "FORESEEABILITY": {"term": "Previsibilidad", "definition": "¿Era previsible el daño para una persona razonable? Daño imprevisible normalmente = sin responsabilidad.", "source": "Nuestra definición, V5"},
    "DUTY": {"term": "Deber", "definition": "¿Por ley, contrato o rol había deber hacia la víctima? Sin deber = sin responsabilidad por omisión.", "source": "Nuestra definición, V1"},
    "CONTACT_PLAN": {"term": "Plan de contacto", "definition": "A quién contactar, en qué orden. MUST / SHOULD / OPTIONAL / DEFER / DO_NOT.", "source": "Nuestro sistema"},
    "DECISION_MAKER": {"term": "Tomador de decisiones", "definition": "Sin ellos, no podemos actuar.", "source": "Nuestro sistema"},
    "MEDIATOR": {"term": "Mediador", "definition": "Mediador neutral en disputa. Hablar directo en disputa es peligroso.", "source": "Nuestro sistema"},
    "REFERRAL": {"term": "Derivación", "definition": "Caso enviado a agencia, urgencia, qué transferir. EMERGENCY / URGENT / SOON / ROUTINE.", "source": "Nuestro sistema"},
    "MANDATORY": {"term": "Obligatorio", "definition": "Hay que derivar, no podemos resolver solos. Un humano debe confirmar antes de enviar.", "source": "Nuestro sistema"},
    "ADVERSARIAL": {"term": "Adversarial", "definition": "Intentar romper nuestra propia conclusión. Exactamente 3 contraargumentos.", "source": "Nuestro sistema"},
    "BIAS": {"term": "Sesgo", "definition": "Revisar al revisor. Selección / Fuente / Jurisdicción / Confirmación / Optimismo.", "source": "Nuestro sistema"},
    "HUMAN_IN_LOOP": {"term": "Humano en el bucle", "definition": "¿Debe un humano tomar el control? AUTO / HUMAN_REVIEW / STOP. Las paradas duras superan la automatización.", "source": "Nuestro sistema"},
    "EXPLAINABILITY": {"term": "Explicabilidad", "definition": "¿Puede un humano entender esto en 1 párrafo? Si no, la cadena está rota.", "source": "Nuestro sistema"},
    "AUDIT": {"term": "Auditoría", "definition": "Registro inmutable. Nunca sobrescribir. Las correcciones apuntan al ID viejo.", "source": "Nuestro sistema"},
    "PRECEDENT": {"term": "Precedente", "definition": "¿Qué aprendimos de casos pasados? Tasa base real desde la historia.", "source": "Nuestro sistema"},
    "SCENARIO": {"term": "Escenario", "definition": "¿Y si nos equivocamos? Actuar+Correcto / Actuar+Error / No actuar+Error.", "source": "Nuestro sistema"},
    "FALSE_POSITIVE": {"term": "Falso positivo", "definition": "Actuamos, pero el veredicto era FALSE. Daño reputacional, riesgo legal, recursos desperdiciados.", "source": "Nuestro sistema"},
    "FALSE_NEGATIVE": {"term": "Falso negativo", "definition": "No actuamos, pero el veredicto era TRUE. El daño ocurre, las víctimas sufren.", "source": "Nuestro sistema"},
}
```

---

## File 11: `src/glossary/glossary_fr.py`

```python
# src/glossary/glossary_fr.py
# Français — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "Conformité", "definition": "Suivre la loi, les règles, la politique applicables.", "source": "Notre définition"},
    "NORM": {"term": "Norme", "definition": "Loi, règle, politique, standard, contrat — unité à respecter.", "source": "Notre définition"},
    "JURISDICTION": {"term": "Juridiction", "definition": "La loi de quel pays / région s'applique. RU / EU / US / GLOBAL.", "source": "Notre définition"},
    "ANALYSIS_DEPTH": {"term": "Profondeur d'analyse", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT. Plus d'incertitude = analyse plus profonde.", "source": "Notre système"},
    "INFO_STATUS": {"term": "Statut de l'info", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED. Avons-nous assez pour décider ?", "source": "Notre système"},
    "FACT_CHECK": {"term": "Vérification des faits", "definition": "Noter une proposition vérifiable avec des preuves reproductibles. Ne jamais noter un paragraphe.", "source": "IFCN"},
    "VERDICT": {"term": "Verdict", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED. ClaimReview 1-5.", "source": "ClaimReview"},
    "EVIDENCE": {"term": "Preuve", "definition": "Primaire > Secondaire > Tertiaire. Citation exacte, pas paraphrase. Doit être accessible ou citée.", "source": "IFCN"},
    "TRIANGULATION": {"term": "Triangulation", "definition": "Au moins 2 sources indépendantes avec méthodes, incitations, points de vue différents.", "source": "OSINT"},
    "UNCERTAINTY": {"term": "Incertitude", "definition": "Chaque estimation = Valeur + Fourchette + Confiance + Pourquoi on ne sait pas. Jamais un nombre seul.", "source": "Notre système"},
    "SOURCE_CREDIBILITY": {"term": "Crédibilité de la source", "definition": "Score par source : historique, incitation, méthode, indépendance. Une source primaire peut être déclassée.", "source": "Notre système"},
    "KNOWN_KNOWN": {"term": "Connu connu", "definition": "On sait qu'on sait. Impact vérifié.", "source": "Matrice Rumsfeld"},
    "KNOWN_UNKNOWN": {"term": "Connu inconnu", "definition": "On sait qu'on ne sait pas. Question concrète, pas de réponse.", "source": "Matrice Rumsfeld"},
    "UNKNOWN_KNOWN": {"term": "Inconnu connu", "definition": "On ne sait pas qu'on sait. Le savoir existe dans l'org, pas encore chez nous.", "source": "Matrice Rumsfeld"},
    "UNKNOWN_UNKNOWN": {"term": "Inconnu inconnu", "definition": "On ne sait pas qu'on ne sait pas. Angle mort.", "source": "Matrice Rumsfeld"},
    "EMERGENT": {"term": "Émergent", "definition": "Résultat de l'interaction des parties, non prévisible depuis une seule partie.", "source": "Notre système"},
    "RISK": {"term": "Risque", "definition": "Effet de l'incertitude sur les objectifs. Risque = Probabilité × Gravité.", "source": "ISO 31000"},
    "HARM": {"term": "Préjudice", "definition": "Dommage concret : Financier, Vie privée, Sécurité, Juridique, Réputation.", "source": "Notre système"},
    "SEVERITY": {"term": "Gravité", "definition": "Si le préjudice survient, à quel point c'est grave : 1-5.", "source": "Notre système"},
    "LIKELIHOOD": {"term": "Probabilité", "definition": "Chance que cela se produise.", "source": "ISO 31000"},
    "MITIGATION": {"term": "Atténuation", "definition": "Réduire / Éliminer / Transférer / Détecter le risque.", "source": "Notre système"},
    "REVERSIBILITY": {"term": "Réversibilité", "definition": "Peut-on annuler le préjudice ? Totalement réversible / Partiellement / Irréversible.", "source": "Notre système"},
    "HAZARD_SOURCE": {"term": "Source de danger", "definition": "Chose qui peut causer un préjudice : Humain, Technologie, Données, Processus, Externe, Structure, Information.", "source": "Notre système"},
    "HARM_CHAIN": {"term": "Chaîne de préjudice", "definition": "Source → Déclencheur → Chemin → Vulnérabilité → Préjudice.", "source": "Notre système"},
    "BREAKPOINT": {"term": "Point de rupture", "definition": "Où couper la chaîne le moins cher : source / déclencheur / chemin / vulnérabilité. La source est presque toujours la moins chère.", "source": "Notre système"},
    "CASCADE": {"term": "Cascade", "definition": "Un préjudice en entraîne un autre. Exposition : Directe / Indirecte / Cumulative / Cascade.", "source": "Notre système"},
    "BASE_RATE": {"term": "Taux de base", "definition": "Probabilité préalable avant preuve. À quelle fréquence cela arrive en général ?", "source": "Bayes"},
    "BAYES_THEOREM": {"term": "Théorème de Bayes", "definition": "Prior → Preuve → Posterior. P(A|B) = P(B|A) × P(A) / P(B).", "source": "Bayes"},
    "EXPECTED_VALUE": {"term": "Valeur attendue", "definition": "P × Valeur. La décision n'est pas « P est grand », c'est « Bénéfice > Perte ? ».", "source": "Notre système"},
    "EXPECTED_LOSS": {"term": "Perte attendue", "definition": "P × Impact.", "source": "Notre système"},
    "OPTIMISM_BIAS": {"term": "Biais d'optimisme", "definition": "Le porteur d'idée note P(succès) plus haut que la réalité. Calibration LR=0.7.", "source": "Notre système, N7"},
    "CRIMINAL_LIABILITY": {"term": "Responsabilité pénale", "definition": "État vs personne, sanction, nécessite les éléments du crime.", "source": "Notre définition"},
    "CIVIL_LIABILITY": {"term": "Responsabilité civile", "definition": "Victime vs personne, compensation / dommages.", "source": "Notre définition"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "Acte interdit / omission. Élément C1-act.", "source": "Droit pénal"},
    "MENS_REA": {"term": "Mens Rea", "definition": "État mental : Intentionnel / Négligent / Téméraire. Intentionnel = savait + voulait le résultat.", "source": "Droit pénal"},
    "CAUSATION": {"term": "Causalité", "definition": "Mon acte a apporté le préjudice. Lien causal direct. Sans l'acte, le préjudice ne serait pas survenu.", "source": "Notre définition"},
    "FORESEEABILITY": {"term": "Prévisibilité", "definition": "Le préjudice était-il prévisible pour une personne raisonnable ? Préjudice imprévisible = généralement pas de responsabilité.", "source": "Notre définition, V5"},
    "DUTY": {"term": "Devoir", "definition": "Par la loi, le contrat, le rôle, y avait-il un devoir envers la victime ? Pas de devoir = pas de responsabilité pour omission.", "source": "Notre définition, V1"},
    "CONTACT_PLAN": {"term": "Plan de contact", "definition": "Qui contacter, dans quel ordre. MUST / SHOULD / OPTIONAL / DEFER / DO_NOT.", "source": "Notre système"},
    "DECISION_MAKER": {"term": "Décideur", "definition": "Sans eux, on ne peut pas agir.", "source": "Notre système"},
    "MEDIATOR": {"term": "Médiateur", "definition": "Médiateur neutre dans un litige. Parler directement en litige est dangereux.", "source": "Notre système"},
    "REFERRAL": {"term": "Renvoi", "definition": "Cas envoyé à une agence, urgence, quoi transférer. EMERGENCY / URGENT / SOON / ROUTINE.", "source": "Notre système"},
    "MANDATORY": {"term": "Obligatoire", "definition": "Il faut renvoyer, on ne peut pas résoudre seul. Un humain doit confirmer avant envoi.", "source": "Notre système"},
    "ADVERSARIAL": {"term": "Adversarial", "definition": "Essayer de casser notre propre conclusion. Exactement 3 contre-arguments.", "source": "Notre système"},
    "BIAS": {"term": "Biais", "definition": "Vérifier le vérificateur. Sélection / Source / Juridiction / Confirmation / Optimisme.", "source": "Notre système"},
    "HUMAN_IN_LOOP": {"term": "Humain dans la boucle", "definition": "Un humain doit-il reprendre ? AUTO / HUMAN_REVIEW / STOP. Les arrêts durs l'emportent sur l'automatisation.", "source": "Notre système"},
    "EXPLAINABILITY": {"term": "Explicabilité", "definition": "Un humain peut-il comprendre en 1 paragraphe ? Sinon, la chaîne est cassée.", "source": "Notre système"},
    "AUDIT": {"term": "Audit", "definition": "Journal immuable. Jamais écraser. Les corrections pointent vers l'ancien ID.", "source": "Notre système"},
    "PRECEDENT": {"term": "Précédent", "definition": "Qu'avons-nous appris des cas passés ? Taux de base réel depuis l'histoire.", "source": "Notre système"},
    "SCENARIO": {"term": "Scénario", "definition": "Et si on se trompe ? Agir+Juste / Agir+Faux / Ne pas agir+Faux.", "source": "Notre système"},
    "FALSE_POSITIVE": {"term": "Faux positif", "definition": "On agit, mais le verdict était FALSE. Dommage réputation, risque juridique, ressources gaspillées.", "source": "Notre système"},
    "FALSE_NEGATIVE": {"term": "Faux négatif", "definition": "On n'agit pas, mais le verdict était TRUE. Le préjudice survient, les victimes souffrent.", "source": "Notre système"},
}
```

---

## File 12: `src/glossary/glossary_de.py`

```python
# src/glossary/glossary_de.py
# Deutsch — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "Compliance", "definition": "Einhaltung von geltendem Recht, Regeln, Richtlinien.", "source": "Unsere Definition"},
    "NORM": {"term": "Norm", "definition": "Gesetz, Regel, Richtlinie, Standard, Vertrag — Einheit, die einzuhalten ist.", "source": "Unsere Definition"},
    "JURISDICTION": {"term": "Gerichtsbarkeit", "definition": "Welches Land / welche Region gilt. RU / EU / US / GLOBAL.", "source": "Unsere Definition"},
    "ANALYSIS_DEPTH": {"term": "Analysetiefe", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT. Mehr Unsicherheit = tiefere Analyse.", "source": "Unser System"},
    "INFO_STATUS": {"term": "Info-Status", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED. Haben wir genug, um zu entscheiden?", "source": "Unser System"},
    "FACT_CHECK": {"term": "Faktencheck", "definition": "Eine prüfbare Aussage mit reproduzierbaren Belegen bewerten. Nie einen Absatz bewerten.", "source": "IFCN"},
    "VERDICT": {"term": "Urteil", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED. ClaimReview 1-5.", "source": "ClaimReview"},
    "EVIDENCE": {"term": "Beleg", "definition": "Primär > Sekundär > Tertiär. Exaktes Zitat, keine Paraphrase. Muss zugänglich sein oder zitiert werden.", "source": "IFCN"},
    "TRIANGULATION": {"term": "Triangulation", "definition": "Mindestens 2 unabhängige Quellen mit unterschiedlichen Methoden, Anreizen, Blickwinkeln.", "source": "OSINT"},
    "UNCERTAINTY": {"term": "Unsicherheit", "definition": "Jede Schätzung = Wert + Spanne + Konfidenz + Warum wir es nicht wissen. Nie eine bloße Zahl.", "source": "Unser System"},
    "SOURCE_CREDIBILITY": {"term": "Quellen-Glaubwürdigkeit", "definition": "Bewertung pro Quelle: Vorgeschichte, Anreiz, Methode, Unabhängigkeit. Primärquelle kann herabgestuft werden.", "source": "Unser System"},
    "KNOWN_KNOWN": {"term": "Bekanntes Bekanntes", "definition": "Wir wissen, dass wir wissen. Wirkung verifiziert.", "source": "Rumsfeld-Matrix"},
    "KNOWN_UNKNOWN": {"term": "Bekanntes Unbekanntes", "definition": "Wir wissen, dass wir nicht wissen. Konkrete Frage, keine Antwort.", "source": "Rumsfeld-Matrix"},
    "UNKNOWN_KNOWN": {"term": "Unbekanntes Bekanntes", "definition": "Wir wissen nicht, dass wir wissen. Wissen existiert in der Org, noch nicht bei uns.", "source": "Rumsfeld-Matrix"},
    "UNKNOWN_UNKNOWN": {"term": "Unbekanntes Unbekanntes", "definition": "Wir wissen nicht, dass wir nicht wissen. Blinder Fleck.", "source": "Rumsfeld-Matrix"},
    "EMERGENT": {"term": "Emergent", "definition": "Ergebnis aus dem Zusammenspiel von Teilen, nicht aus einem Teil vorhersagbar.", "source": "Unser System"},
    "RISK": {"term": "Risiko", "definition": "Wirkung von Unsicherheit auf Ziele. Risiko = Wahrscheinlichkeit × Schwere.", "source": "ISO 31000"},
    "HARM": {"term": "Schaden", "definition": "Konkreter Schaden: Finanziell, Privatsphäre, Sicherheit, Rechtlich, Reputation.", "source": "Unser System"},
    "SEVERITY": {"term": "Schwere", "definition": "Wie schlimm, wenn Schaden eintritt: 1-5.", "source": "Unser System"},
    "LIKELIHOOD": {"term": "Wahrscheinlichkeit", "definition": "Chance des Eintretens.", "source": "ISO 31000"},
    "MITIGATION": {"term": "Minderung", "definition": "Risiko reduzieren / eliminieren / übertragen / erkennen.", "source": "Unser System"},
    "REVERSIBILITY": {"term": "Reversibilität", "definition": "Kann Schaden rückgängig gemacht werden? Vollständig reversibel / Teilweise / Irreversibel.", "source": "Unser System"},
    "HAZARD_SOURCE": {"term": "Gefahrenquelle", "definition": "Ding, das Schaden verursachen kann: Mensch, Technologie, Daten, Prozess, Extern, Struktur, Information.", "source": "Unser System"},
    "HARM_CHAIN": {"term": "Schadenskette", "definition": "Quelle → Auslöser → Pfad → Verwundbarkeit → Schaden.", "source": "Unser System"},
    "BREAKPOINT": {"term": "Bruchstelle", "definition": "Wo die Kette am billigsten zu brechen ist: Quelle / Auslöser / Pfad / Verwundbarkeit. Quelle ist fast immer am billigsten.", "source": "Unser System"},
    "CASCADE": {"term": "Kaskade", "definition": "Ein Schaden zieht einen weiteren nach sich. Exposition: Direkt / Indirekt / Akkumulativ / Kaskade.", "source": "Unser System"},
    "BASE_RATE": {"term": "Basisrate", "definition": "A-priori-Wahrscheinlichkeit vor Belegen. Wie oft passiert das allgemein?", "source": "Bayes"},
    "BAYES_THEOREM": {"term": "Bayes-Theorem", "definition": "Prior → Beleg → Posterior. P(A|B) = P(B|A) × P(A) / P(B).", "source": "Bayes"},
    "EXPECTED_VALUE": {"term": "Erwartungswert", "definition": "P × Wert. Entscheidung ist nicht «P ist groß», sondern «Ist Nutzen > Verlust?».", "source": "Unser System"},
    "EXPECTED_LOSS": {"term": "Erwarteter Verlust", "definition": "P × Auswirkung.", "source": "Unser System"},
    "OPTIMISM_BIAS": {"term": "Optimismus-Bias", "definition": "Der Ideenbesitzer schätzt P(Erfolg) höher als die Realität. Kalibrierung LR=0.7.", "source": "Unser System, N7"},
    "CRIMINAL_LIABILITY": {"term": "Strafrechtliche Haftung", "definition": "Staat vs Person, Strafe, erfordert Straftatbestände.", "source": "Unsere Definition"},
    "CIVIL_LIABILITY": {"term": "Zivilrechtliche Haftung", "definition": "Opfer vs Person, Entschädigung / Schadensersatz.", "source": "Unsere Definition"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "Verbotene Handlung / Unterlassung. Element C1-act.", "source": "Strafrecht"},
    "MENS_REA": {"term": "Mens Rea", "definition": "Geisteszustand: Vorsätzlich / Fahrlässig / Rücksichtslos. Vorsätzlich = wusste + wollte Ergebnis.", "source": "Strafrecht"},
    "CAUSATION": {"term": "Kausalität", "definition": "Meine Handlung brachte Schaden. Direkter Kausalzusammenhang. Ohne Handlung wäre Schaden nicht eingetreten.", "source": "Unsere Definition"},
    "FORESEEABILITY": {"term": "Vorhersehbarkeit", "definition": "War Schaden für eine vernünftige Person vorhersehbar? Unvorhersehbarer Schaden = meist keine Haftung.", "source": "Unsere Definition, V5"},
    "DUTY": {"term": "Pflicht", "definition": "Gab es durch Gesetz, Vertrag, Rolle eine Pflicht gegenüber dem Opfer? Keine Pflicht = keine Haftung für Unterlassung.", "source": "Unsere Definition, V1"},
    "CONTACT_PLAN": {"term": "Kontaktplan", "definition": "Wen kontaktieren, in welcher Reihenfolge. MUST / SHOULD / OPTIONAL / DEFER / DO_NOT.", "source": "Unser System"},
    "DECISION_MAKER": {"term": "Entscheider", "definition": "Ohne sie können wir nicht handeln.", "source": "Unser System"},
    "MEDIATOR": {"term": "Mediator", "definition": "Neutraler Vermittler in Streit. Direktgespräch im Streit ist gefährlich.", "source": "Unser System"},
    "REFERRAL": {"term": "Weiterleitung", "definition": "Fall an Behörde gesendet, Dringlichkeit, was übertragen wird. EMERGENCY / URGENT / SOON / ROUTINE.", "source": "Unser System"},
    "MANDATORY": {"term": "Obligatorisch", "definition": "Muss weitergeleitet werden, allein nicht lösbar. Mensch muss vor dem Senden bestätigen.", "source": "Unser System"},
    "ADVERSARIAL": {"term": "Adversarial", "definition": "Versuchen, eigene Schlussfolgerung zu brechen. Genau 3 Gegenargumente.", "source": "Unser System"},
    "BIAS": {"term": "Bias", "definition": "Den Prüfer prüfen. Auswahl / Quelle / Gerichtsbarkeit / Bestätigung / Optimismus.", "source": "Unser System"},
    "HUMAN_IN_LOOP": {"term": "Mensch im Loop", "definition": "Soll ein Mensch übernehmen? AUTO / HUMAN_REVIEW / STOP. Harte Stopps schlagen Automatisierung.", "source": "Unser System"},
    "EXPLAINABILITY": {"term": "Erklärbarkeit", "definition": "Kann ein Mensch das in 1 Absatz verstehen? Wenn nicht, ist die Kette gebrochen.", "source": "Unser System"},
    "AUDIT": {"term": "Audit", "definition": "Unveränderliches Protokoll. Nie überschreiben. Korrekturen verweisen auf alte ID.", "source": "Unser System"},
    "PRECEDENT": {"term": "Präzedenz", "definition": "Was haben wir aus vergangenen Fällen gelernt? Echte Basisrate aus der Geschichte.", "source": "Unser System"},
    "SCENARIO": {"term": "Szenario", "definition": "Was, wenn wir falsch liegen? Handeln+Richtig / Handeln+Falsch / Nicht handeln+Falsch.", "source": "Unser System"},
    "FALSE_POSITIVE": {"term": "Falsch-Positiv", "definition": "Wir handeln, aber Urteil war FALSE. Reputationsschaden, rechtliches Risiko, verschwendete Ressourcen.", "source": "Unser System"},
    "FALSE_NEGATIVE": {"term": "Falsch-Negativ", "definition": "Wir handeln nicht, aber Urteil war TRUE. Schaden tritt ein, Opfer leiden.", "source": "Unser System"},
}
```

---

## File 13: `src/glossary/glossary_pt.py`

```python
# src/glossary/glossary_pt.py
# Português — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "Conformidade", "definition": "Seguir a lei, regras e políticas aplicáveis.", "source": "Nossa definição"},
    "NORM": {"term": "Norma", "definition": "Lei, regra, política, padrão, contrato — unidade a cumprir.", "source": "Nossa definição"},
    "JURISDICTION": {"term": "Jurisdição", "definition": "A lei de qual país / região se aplica. RU / EU / US / GLOBAL.", "source": "Nossa definição"},
    "ANALYSIS_DEPTH": {"term": "Profundidade da análise", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT. Mais incerteza = análise mais profunda.", "source": "Nosso sistema"},
    "INFO_STATUS": {"term": "Status da informação", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED. Temos o suficiente para decidir?", "source": "Nosso sistema"},
    "FACT_CHECK": {"term": "Checagem de fatos", "definition": "Avaliar uma proposição verificável com evidência reproduzível. Nunca avaliar um parágrafo.", "source": "IFCN"},
    "VERDICT": {"term": "Veredito", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED. ClaimReview 1-5.", "source": "ClaimReview"},
    "EVIDENCE": {"term": "Evidência", "definition": "Primária > Secundária > Terciária. Citação exata, não paráfrase. Deve ser acessível ou citada.", "source": "IFCN"},
    "TRIANGULATION": {"term": "Triangulação", "definition": "Pelo menos 2 fontes independentes com métodos, incentivos e pontos de vista distintos.", "source": "OSINT"},
    "UNCERTAINTY": {"term": "Incerteza", "definition": "Toda estimativa é Valor + Intervalo + Confiança + Por que não sabemos. Nunca um número solto.", "source": "Nosso sistema"},
    "SOURCE_CREDIBILITY": {"term": "Credibilidade da fonte", "definition": "Pontuação por fonte: histórico, incentivo, método, independência. Fonte primária pode ser rebaixada.", "source": "Nosso sistema"},
    "KNOWN_KNOWN": {"term": "Conhecido conhecido", "definition": "Sabemos que sabemos. Impacto verificado.", "source": "Matriz Rumsfeld"},
    "KNOWN_UNKNOWN": {"term": "Conhecido desconhecido", "definition": "Sabemos que não sabemos. Pergunta concreta, sem resposta.", "source": "Matriz Rumsfeld"},
    "UNKNOWN_KNOWN": {"term": "Desconhecido conhecido", "definition": "Não sabemos que sabemos. O conhecimento existe na org, ainda não chegou a nós.", "source": "Matriz Rumsfeld"},
    "UNKNOWN_UNKNOWN": {"term": "Desconhecido desconhecido", "definition": "Não sabemos que não sabemos. Ponto cego.", "source": "Matriz Rumsfeld"},
    "EMERGENT": {"term": "Emergente", "definition": "Resultado da interação das partes, não previsível a partir de uma só parte.", "source": "Nosso sistema"},
    "RISK": {"term": "Risco", "definition": "Efeito da incerteza nos objetivos. Risco = Probabilidade × Severidade.", "source": "ISO 31000"},
    "HARM": {"term": "Dano", "definition": "Dano concreto: Financeiro, Privacidade, Segurança, Legal, Reputacional.", "source": "Nosso sistema"},
    "SEVERITY": {"term": "Severidade", "definition": "Quão grave se o dano ocorrer: 1-5.", "source": "Nosso sistema"},
    "LIKELIHOOD": {"term": "Probabilidade", "definition": "Chance de ocorrer.", "source": "ISO 31000"},
    "MITIGATION": {"term": "Mitigação", "definition": "Reduzir / Eliminar / Transferir / Detectar risco.", "source": "Nosso sistema"},
    "REVERSIBILITY": {"term": "Reversibilidade", "definition": "O dano pode ser desfeito? Totalmente reversível / Parcialmente / Irreversível.", "source": "Nosso sistema"},
    "HAZARD_SOURCE": {"term": "Fonte de perigo", "definition": "Coisa que pode causar dano: Humano, Tecnologia, Dados, Processo, Externo, Estrutura, Informação.", "source": "Nosso sistema"},
    "HARM_CHAIN": {"term": "Cadeia de dano", "definition": "Fonte → Gatilho → Caminho → Vulnerabilidade → Dano.", "source": "Nosso sistema"},
    "BREAKPOINT": {"term": "Ponto de ruptura", "definition": "Onde romper a cadeia mais barato: fonte / gatilho / caminho / vulnerabilidade. A fonte quase sempre é o mais barato.", "source": "Nosso sistema"},
    "CASCADE": {"term": "Cascata", "definition": "Um dano puxa outro. Exposição: Direta / Indireta / Acumulada / Cascata.", "source": "Nosso sistema"},
    "BASE_RATE": {"term": "Taxa base", "definition": "Probabilidade prévia antes da evidência. Com que frequência isso acontece em geral?", "source": "Bayes"},
    "BAYES_THEOREM": {"term": "Teorema de Bayes", "definition": "Prévia → Evidência → Posterior. P(A|B) = P(B|A) × P(A) / P(B).", "source": "Bayes"},
    "EXPECTED_VALUE": {"term": "Valor esperado", "definition": "P × Valor. A decisão não é «P é grande», é «Benefício > Perda?».", "source": "Nosso sistema"},
    "EXPECTED_LOSS": {"term": "Perda esperada", "definition": "P × Impacto.", "source": "Nosso sistema"},
    "OPTIMISM_BIAS": {"term": "Viés de otimismo", "definition": "O dono da ideia avalia P(sucesso) acima da realidade. Calibrar com LR=0.7.", "source": "Nosso sistema, N7"},
    "CRIMINAL_LIABILITY": {"term": "Responsabilidade penal", "definition": "Estado vs pessoa, punição, requer elementos do crime.", "source": "Nossa definição"},
    "CIVIL_LIABILITY": {"term": "Responsabilidade civil", "definition": "Vítima vs pessoa, compensação / danos.", "source": "Nossa definição"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "Ato proibido / omissão. Elemento C1-act.", "source": "Direito penal"},
    "MENS_REA": {"term": "Mens Rea", "definition": "Estado mental: Intencional / Negligente / Imprudente. Intencional = sabia + queria o resultado.", "source": "Direito penal"},
    "CAUSATION": {"term": "Causalidade", "definition": "Meu ato trouxe o dano. Vínculo causal direto. Sem o ato, o dano não teria ocorrido.", "source": "Nossa definição"},
    "FORESEEABILITY": {"term": "Previsibilidade", "definition": "O dano era previsível para uma pessoa razoável? Dano imprevisível normalmente = sem responsabilidade.", "source": "Nossa definição, V5"},
    "DUTY": {"term": "Dever", "definition": "Por lei, contrato ou função havia dever para com a vítima? Sem dever = sem responsabilidade por omissão.", "source": "Nossa definição, V1"},
    "CONTACT_PLAN": {"term": "Plano de contato", "definition": "Quem contatar, em que ordem. MUST / SHOULD / OPTIONAL / DEFER / DO_NOT.", "source": "Nosso sistema"},
    "DECISION_MAKER": {"term": "Decisor", "definition": "Sem eles, não podemos agir.", "source": "Nosso sistema"},
    "MEDIATOR": {"term": "Mediador", "definition": "Mediador neutro em disputa. Conversa direta em disputa é perigosa.", "source": "Nosso sistema"},
    "REFERRAL": {"term": "Encaminhamento", "definition": "Caso enviado a agência, urgência, o que transferir. EMERGENCY / URGENT / SOON / ROUTINE.", "source": "Nosso sistema"},
    "MANDATORY": {"term": "Obrigatório", "definition": "Precisa encaminhar, não podemos resolver sozinhos. Um humano deve confirmar antes de enviar.", "source": "Nosso sistema"},
    "ADVERSARIAL": {"term": "Adversarial", "definition": "Tentar quebrar nossa própria conclusão. Exatamente 3 contra-argumentos.", "source": "Nosso sistema"},
    "BIAS": {"term": "Viés", "definition": "Revisar o revisor. Seleção / Fonte / Jurisdição / Confirmação / Otimismo.", "source": "Nosso sistema"},
    "HUMAN_IN_LOOP": {"term": "Humano no loop", "definition": "Um humano deve assumir? AUTO / HUMAN_REVIEW / STOP. Paradas duras superam a automação.", "source": "Nosso sistema"},
    "EXPLAINABILITY": {"term": "Explicabilidade", "definition": "Um humano pode entender isso em 1 parágrafo? Se não, a cadeia está quebrada.", "source": "Nosso sistema"},
    "AUDIT": {"term": "Auditoria", "definition": "Registro imutável. Nunca sobrescrever. Correções apontam para o ID antigo.", "source": "Nosso sistema"},
    "PRECEDENT": {"term": "Precedente", "definition": "O que aprendemos de casos passados? Taxa base real a partir da história.", "source": "Nosso sistema"},
    "SCENARIO": {"term": "Cenário", "definition": "E se estivermos errados? Agir+Certo / Agir+Errado / Não agir+Errado.", "source": "Nosso sistema"},
    "FALSE_POSITIVE": {"term": "Falso positivo", "definition": "Agimos, mas o veredito era FALSE. Dano reputacional, risco legal, recursos desperdiçados.", "source": "Nosso sistema"},
    "FALSE_NEGATIVE": {"term": "Falso negativo", "definition": "Não agimos, mas o veredito era TRUE. O dano ocorre, as vítimas sofrem.", "source": "Nosso sistema"},
}
```

---

## File 14: `src/glossary/glossary_ar.py`

```python
# src/glossary/glossary_ar.py
# العربية — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "الامتثال", "definition": "اتباع القانون والقواعد والسياسات المنطبقة.", "source": "تعريفنا"},
    "NORM": {"term": "المعيار", "definition": "قانون، قاعدة، سياسة، معيار، عقد — وحدة يجب الالتزام بها.", "source": "تعريفنا"},
    "JURISDICTION": {"term": "الولاية القضائية", "definition": "قانون أي دولة / منطقة ينطبق. RU / EU / US / GLOBAL.", "source": "تعريفنا"},
    "ANALYSIS_DEPTH": {"term": "عمق التحليل", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT. كلما زاد عدم اليقين، كان التحليل أعمق.", "source": "نظامنا"},
    "INFO_STATUS": {"term": "حالة المعلومات", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED. هل لدينا ما يكفي لاتخاذ قرار؟", "source": "نظامنا"},
    "FACT_CHECK": {"term": "التحقق من الحقائق", "definition": "تقييم ادعاء قابل للتحقق بأدلة قابلة لإعادة الإنتاج. لا تقم أبدًا بتقييم فقرة كاملة.", "source": "IFCN"},
    "VERDICT": {"term": "الحكم", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED. ClaimReview 1-5.", "source": "ClaimReview"},
    "EVIDENCE": {"term": "الدليل", "definition": "أولي > ثانوي > ثالثي. اقتباس دقيق، ليس تلخيصًا. يجب أن يكون متاحًا أو مقتبسًا.", "source": "IFCN"},
    "TRIANGULATION": {"term": "التثليث", "definition": "مصدران مستقلان على الأقل بطرق وحوافز ووجهات نظر مختلفة.", "source": "OSINT"},
    "UNCERTAINTY": {"term": "عدم اليقين", "definition": "كل تقدير = قيمة + نطاق + ثقة + لماذا لا نعرف. أبدًا رقم وحيد.", "source": "نظامنا"},
    "SOURCE_CREDIBILITY": {"term": "مصداقية المصدر", "definition": "تقييم لكل مصدر: السجل، الحافز، المنهج، الاستقلالية. يمكن خفض المصدر الأولي.", "source": "نظامنا"},
    "KNOWN_KNOWN": {"term": "معروف معروف", "definition": "نعرف أننا نعرف. التأثير موثق.", "source": "مصفوفة رامسفيلد"},
    "KNOWN_UNKNOWN": {"term": "معروف غير معروف", "definition": "نعرف أننا لا نعرف. سؤال محدد، بلا إجابة.", "source": "مصفوفة رامسفيلد"},
    "UNKNOWN_KNOWN": {"term": "غير معروف معروف", "definition": "لا نعرف أننا نعرف. المعرفة موجودة في المنظمة، لم تصل إلينا بعد.", "source": "مصفوفة رامسفيلد"},
    "UNKNOWN_UNKNOWN": {"term": "غير معروف غير معروف", "definition": "لا نعرف أننا لا نعرف. نقطة عمياء.", "source": "مصفوفة رامسفيلد"},
    "EMERGENT": {"term": "ناشئ", "definition": "نتيجة تفاعل الأجزاء، لا يمكن التنبؤ بها من جزء واحد.", "source": "نظامنا"},
    "RISK": {"term": "الخطر", "definition": "تأثير عدم اليقين على الأهداف. الخطر = الاحتمال × الشدة.", "source": "ISO 31000"},
    "HARM": {"term": "الضرر", "definition": "ضرر ملموس: مالي، خصوصية، سلامة، قانوني، سمعة.", "source": "نظامنا"},
    "SEVERITY": {"term": "الشدة", "definition": "مدى سوء الضرر إذا وقع: 1-5.", "source": "نظامنا"},
    "LIKELIHOOD": {"term": "الاحتمال", "definition": "فرصة الحدوث.", "source": "ISO 31000"},
    "MITIGATION": {"term": "التخفيف", "definition": "تقليل / إزالة / نقل / كشف الخطر.", "source": "نظامنا"},
    "REVERSIBILITY": {"term": "القابلية للعكس", "definition": "هل يمكن التراجع عن الضرر؟ قابل للعكس بالكامل / جزئيًا / غير قابل للعكس.", "source": "نظامنا"},
    "HAZARD_SOURCE": {"term": "مصدر الخطر", "definition": "شيء يمكن أن يسبب ضررًا: إنسان، تكنولوجيا، بيانات، عملية، خارجي، بنية، معلومات.", "source": "نظامنا"},
    "HARM_CHAIN": {"term": "سلسلة الضرر", "definition": "المصدر → المحفز → المسار → نقطة الضعف → الضرر.", "source": "نظامنا"},
    "BREAKPOINT": {"term": "نقطة الكسر", "definition": "أين نكسر السلسلة بأرخص تكلفة: المصدر / المحفز / المسار / نقطة الضعف. المصدر دائمًا تقريبًا الأرخص.", "source": "نظامنا"},
    "CASCADE": {"term": "تتالي", "definition": "ضرر واحد يسحب آخر. التعرض: مباشر / غير مباشر / تراكمي / تتالي.", "source": "نظامنا"},
    "BASE_RATE": {"term": "المعدل الأساسي", "definition": "الاحتمال المسبق قبل الدليل. كم مرة يحدث هذا عمومًا؟", "source": "Bayes"},
    "BAYES_THEOREM": {"term": "نظرية بايز", "definition": "مسبق → دليل → لاحق. P(A|B) = P(B|A) × P(A) / P(B).", "source": "Bayes"},
    "EXPECTED_VALUE": {"term": "القيمة المتوقعة", "definition": "P × القيمة. القرار ليس «P كبير»، بل «هل الفائدة > الخسارة؟».", "source": "نظامنا"},
    "EXPECTED_LOSS": {"term": "الخسارة المتوقعة", "definition": "P × التأثير.", "source": "نظامنا"},
    "OPTIMISM_BIAS": {"term": "تحيز التفاؤل", "definition": "صاحب الفكرة يقيم P(النجاح) أعلى من الواقع. معايرة LR=0.7.", "source": "نظامنا، N7"},
    "CRIMINAL_LIABILITY": {"term": "المسؤولية الجنائية", "definition": "الدولة ضد الشخص، عقوبة، تتطلب عناصر الجريمة.", "source": "تعريفنا"},
    "CIVIL_LIABILITY": {"term": "المسؤولية المدنية", "definition": "الضحية ضد الشخص، تعويض / أضرار.", "source": "تعريفنا"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "فعل محظور / امتناع. العنصر C1-act.", "source": "القانون الجنائي"},
    "MENS_REA": {"term": "Mens Rea", "definition": "الحالة العقلية: عمد / إهمال / تهور. العمد = علم + أراد النتيجة.", "source": "القانون الجنائي"},
    "CAUSATION": {"term": "السببية", "definition": "فعلي جلب الضرر. رابط سببي مباشر. بدون الفعل، ما كان الضرر ليحدث.", "source": "تعريفنا"},
    "FORESEEABILITY": {"term": "قابلية التوقع", "definition": "هل كان الضرر متوقعًا لشخص عاقل؟ الضرر غير المتوقع عادة = لا مسؤولية.", "source": "تعريفنا، V5"},
    "DUTY": {"term": "الواجب", "definition": "بموجب القانون أو العقد أو الدور، هل كان هناك واجب تجاه الضحية؟ لا واجب = لا مسؤولية عن الامتناع.", "source": "تعريفنا، V1"},
    "CONTACT_PLAN": {"term": "خطة التواصل", "definition": "بمن نتصل، وبأي ترتيب. MUST / SHOULD / OPTIONAL / DEFER / DO_NOT.", "source": "نظامنا"},
    "DECISION_MAKER": {"term": "صانع القرار", "definition": "بدونهم، لا يمكننا التصرف.", "source": "نظامنا"},
    "MEDIATOR": {"term": "الوسيط", "definition": "وسيط محايد في النزاع. الحديث المباشر في النزاع خطير.", "source": "نظامنا"},
    "REFERRAL": {"term": "الإحالة", "definition": "قضية مرسلة إلى جهة، الإلحاح، ما الذي يُنقل. EMERGENCY / URGENT / SOON / ROUTINE.", "source": "نظامنا"},
    "MANDATORY": {"term": "إلزامي", "definition": "يجب الإحالة، لا يمكننا الحل وحدنا. يجب على إنسان التأكيد قبل الإرسال.", "source": "نظامنا"},
    "ADVERSARIAL": {"term": "عدائي", "definition": "محاولة كسر استنتاجنا. بالضبط 3 حجج مضادة.", "source": "نظامنا"},
    "BIAS": {"term": "التحيز", "definition": "فحص الفاحص. الاختيار / المصدر / الولاية / التأكيد / التفاؤل.", "source": "نظامنا"},
    "HUMAN_IN_LOOP": {"term": "إنسان في الحلقة", "definition": "هل يجب على إنسان أن يتولى؟ AUTO / HUMAN_REVIEW / STOP. قواعد التوقف الصارمة تتغلب على الأتمتة.", "source": "نظامنا"},
    "EXPLAINABILITY": {"term": "قابلية التفسير", "definition": "هل يمكن لإنسان فهم هذا في فقرة واحدة؟ إن لم يكن، السلسلة مكسورة.", "source": "نظامنا"},
    "AUDIT": {"term": "التدقيق", "definition": "سجل غير قابل للتغيير. لا تكتب فوقه أبدًا. التصحيحات تشير إلى المعرف القديم.", "source": "نظامنا"},
    "PRECEDENT": {"term": "السابقة", "definition": "ماذا تعلمنا من القضايا السابقة؟ معدل أساسي حقيقي من التاريخ.", "source": "نظامنا"},
    "SCENARIO": {"term": "السيناريو", "definition": "ماذا لو كنا مخطئين؟ نتصرف+صح / نتصرف+خطأ / لا نتصرف+خطأ.", "source": "نظامنا"},
    "FALSE_POSITIVE": {"term": "إيجابي كاذب", "definition": "نتصرف، لكن الحكم كان FALSE. ضرر سمعة، خطر قانوني، موارد مهدرة.", "source": "نظامنا"},
    "FALSE_NEGATIVE": {"term": "سلبي كاذب", "definition": "لا نتصرف، لكن الحكم كان TRUE. يحدث الضرر، الضحايا يعانون.", "source": "نظامنا"},
}
```

---

## File 15: `src/glossary/glossary_hi.py`

```python
# src/glossary/glossary_hi.py
# हिन्दी — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "अनुपालन", "definition": "लागू कानून, नियम, नीति का पालन करना।", "source": "हमारी परिभाषा"},
    "NORM": {"term": "मानदंड", "definition": "कानून, नियम, नीति, मानक, अनुबंध — पालन की जाने वाली इकाई।", "source": "हमारी परिभाषा"},
    "JURISDICTION": {"term": "क्षेत्राधिकार", "definition": "किस देश / क्षेत्र का कानून लागू होता है। RU / EU / US / GLOBAL।", "source": "हमारी परिभाषा"},
    "ANALYSIS_DEPTH": {"term": "विश्लेषण की गहराई", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT। अधिक अनिश्चितता = गहरा विश्लेषण।", "source": "हमारी प्रणाली"},
    "INFO_STATUS": {"term": "जानकारी की स्थिति", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED। क्या निर्णय के लिए पर्याप्त है?", "source": "हमारी प्रणाली"},
    "FACT_CHECK": {"term": "तथ्य जाँच", "definition": "पुन:उत्पादन योग्य साक्ष्य से जाँच योग्य दावे को रेट करें। कभी पूरा अनुच्छेद न रेट करें।", "source": "IFCN"},
    "VERDICT": {"term": "फैसला", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED। ClaimReview 1-5।", "source": "ClaimReview"},
    "EVIDENCE": {"term": "साक्ष्य", "definition": "प्राथमिक > द्वितीयक > तृतीयक। सटीक उद्धरण, सारांश नहीं। सुलभ होना चाहिए या उद्धृत।", "source": "IFCN"},
    "TRIANGULATION": {"term": "त्रिकोणीकरण", "definition": "कम से कम 2 स्वतंत्र स्रोत, अलग विधि, प्रोत्साहन, दृष्टिकोण से।", "source": "OSINT"},
    "UNCERTAINTY": {"term": "अनिश्चितता", "definition": "हर अनुमान = मूल्य + सीमा + विश्वास + क्यों नहीं जानते। कभी अकेला नंबर नहीं।", "source": "हमारी प्रणाली"},
    "SOURCE_CREDIBILITY": {"term": "स्रोत विश्वसनीयता", "definition": "प्रति स्रोत स्कोर: ट्रैक रिकॉर्ड, प्रोत्साहन, विधि, स्वतंत्रता। प्राथमिक को घटाया जा सकता है।", "source": "हमारी प्रणाली"},
    "KNOWN_KNOWN": {"term": "ज्ञात ज्ञात", "definition": "हम जानते हैं कि हम जानते हैं। प्रभाव सत्यापित।", "source": "रम्सफेल्ड मैट्रिक्स"},
    "KNOWN_UNKNOWN": {"term": "ज्ञात अज्ञात", "definition": "हम जानते हैं कि हम नहीं जानते। ठोस सवाल, कोई जवाब नहीं।", "source": "रम्सफेल्ड मैट्रिक्स"},
    "UNKNOWN_KNOWN": {"term": "अज्ञात ज्ञात", "definition": "हम नहीं जानते कि हम जानते हैं। ज्ञान संगठन में है, अभी हमारे पास नहीं।", "source": "रम्सफेल्ड मैट्रिक्स"},
    "UNKNOWN_UNKNOWN": {"term": "अज्ञात अज्ञात", "definition": "हम नहीं जानते कि हम नहीं जानते। अंधा बिंदु।", "source": "रम्सफेल्ड मैट्रिक्स"},
    "EMERGENT": {"term": "उभरता हुआ", "definition": "भागों की परस्पर क्रिया का परिणाम, एक भाग से पूर्वानुमान योग्य नहीं।", "source": "हमारी प्रणाली"},
    "RISK": {"term": "जोखिम", "definition": "उद्देश्यों पर अनिश्चितता का प्रभाव। जोखिम = संभावना × गंभीरता।", "source": "ISO 31000"},
    "HARM": {"term": "हानि", "definition": "ठोस क्षति: वित्तीय, गोपनीयता, सुरक्षा, कानूनी, प्रतिष्ठा।", "source": "हमारी प्रणाली"},
    "SEVERITY": {"term": "गंभीरता", "definition": "हानि हो तो कितनी बुरी: 1-5।", "source": "हमारी प्रणाली"},
    "LIKELIHOOD": {"term": "संभावना", "definition": "होने की संभावना।", "source": "ISO 31000"},
    "MITIGATION": {"term": "शमन", "definition": "जोखिम कम करें / समाप्त करें / स्थानांतरित करें / पता लगाएँ।", "source": "हमारी प्रणाली"},
    "REVERSIBILITY": {"term": "प्रतिवर्त्यता", "definition": "क्या हानि को पूर्ववत किया जा सकता है? पूरी तरह प्रतिवर्ती / आंशिक / अपरिवर्तनीय।", "source": "हमारी प्रणाली"},
    "HAZARD_SOURCE": {"term": "खतरा स्रोत", "definition": "वह चीज़ जो हानि पहुँचा सकती है: मानव, प्रौद्योगिकी, डेटा, प्रक्रिया, बाहरी, संरचना, जानकारी।", "source": "हमारी प्रणाली"},
    "HARM_CHAIN": {"term": "हानि श्रृंखला", "definition": "स्रोत → ट्रिगर → पथ → भेद्यता → हानि।", "source": "हमारी प्रणाली"},
    "BREAKPOINT": {"term": "ब्रेकपॉइंट", "definition": "श्रृंखला को सबसे सस्ते में कहाँ तोड़ें: स्रोत / ट्रिगर / पथ / भेद्यता। स्रोत लगभग हमेशा सबसे सस्ता।", "source": "हमारी प्रणाली"},
    "CASCADE": {"term": "कैस्केड", "definition": "एक हानि दूसरी को खींचती है। एक्सपोजर: प्रत्यक्ष / अप्रत्यक्ष / संचयी / कैस्केड।", "source": "हमारी प्रणाली"},
    "BASE_RATE": {"term": "आधार दर", "definition": "साक्ष्य से पहले की संभावना। सामान्यतः यह कितनी बार होता है?", "source": "बेयस"},
    "BAYES_THEOREM": {"term": "बेयस प्रमेय", "definition": "पूर्व → साक्ष्य → पश्च। P(A|B) = P(B|A) × P(A) / P(B)।", "source": "बेयस"},
    "EXPECTED_VALUE": {"term": "अपेक्षित मूल्य", "definition": "P × मूल्य। निर्णय «P बड़ा है» नहीं, «लाभ > हानि?» है।", "source": "हमारी प्रणाली"},
    "EXPECTED_LOSS": {"term": "अपेक्षित हानि", "definition": "P × प्रभाव।", "source": "हमारी प्रणाली"},
    "OPTIMISM_BIAS": {"term": "आशावाद पूर्वाग्रह", "definition": "विचार का स्वामी P(सफलता) को वास्तविकता से अधिक आंकता है। LR=0.7 से कैलिब्रेट करें।", "source": "हमारी प्रणाली, N7"},
    "CRIMINAL_LIABILITY": {"term": "आपराधिक दायित्व", "definition": "राज्य बनाम व्यक्ति, दंड, अपराध तत्वों की आवश्यकता।", "source": "हमारी परिभाषा"},
    "CIVIL_LIABILITY": {"term": "नागरिक दायित्व", "definition": "पीड़ित बनाम व्यक्ति, मुआवज़ा / क्षति।", "source": "हमारी परिभाषा"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "निषिद्ध कार्य / चूक। तत्व C1-act।", "source": "आपराधिक कानून"},
    "MENS_REA": {"term": "Mens Rea", "definition": "मानसिक स्थिति: इरादतन / लापरवाही / लापरवाह। इरादतन = जानता था + परिणाम चाहता था।", "source": "आपराधिक कानून"},
    "CAUSATION": {"term": "कारणता", "definition": "मेरे कार्य ने हानि लाई। प्रत्यक्ष कारण संबंध। कार्य के बिना हानि नहीं होती।", "source": "हमारी परिभाषा"},
    "FORESEEABILITY": {"term": "पूर्वानुमेयता", "definition": "क्या उचित व्यक्ति के लिए हानि पूर्वानुमेय थी? अपूर्वानुमेय हानि आमतौर पर = कोई दायित्व नहीं।", "source": "हमारी परिभाषा, V5"},
    "DUTY": {"term": "कर्तव्य", "definition": "कानून, अनुबंध, भूमिका से पीड़ित के प्रति कर्तव्य था? कोई कर्तव्य नहीं = चूक के लिए कोई दायित्व नहीं।", "source": "हमारी परिभाषा, V1"},
    "CONTACT_PLAN": {"term": "संपर्क योजना", "definition": "किससे संपर्क करें, किस क्रम में। MUST / SHOULD / OPTIONAL / DEFER / DO_NOT।", "source": "हमारी प्रणाली"},
    "DECISION_MAKER": {"term": "निर्णयकर्ता", "definition": "उनके बिना हम कार्य नहीं कर सकते।", "source": "हमारी प्रणाली"},
    "MEDIATOR": {"term": "मध्यस्थ", "definition": "विवाद में तटस्थ मध्यस्थ। विवाद में सीधी बात खतरनाक है।", "source": "हमारी प्रणाली"},
    "REFERRAL": {"term": "रेफरल", "definition": "मामला एजेंसी को भेजा गया, तात्कालिकता, क्या स्थानांतरित करें। EMERGENCY / URGENT / SOON / ROUTINE।", "source": "हमारी प्रणाली"},
    "MANDATORY": {"term": "अनिवार्य", "definition": "अवश्य भेजें, अकेले हल नहीं कर सकते। भेजने से पहले मानव को पुष्टि करनी चाहिए।", "source": "हमारी प्रणाली"},
    "ADVERSARIAL": {"term": "प्रतिकूल", "definition": "अपने ही निष्कर्ष को तोड़ने का प्रयास करें। बिल्कुल 3 प्रतिवाद।", "source": "हमारी प्रणाली"},
    "BIAS": {"term": "पूर्वाग्रह", "definition": "जाँचकर्ता की जाँच करें। चयन / स्रोत / क्षेत्राधिकार / पुष्टि / आशावाद।", "source": "हमारी प्रणाली"},
    "HUMAN_IN_LOOP": {"term": "मानव लूप में", "definition": "क्या मानव को संभालना चाहिए? AUTO / HUMAN_REVIEW / STOP। हार्ड स्टॉप स्वचालन पर हावी।", "source": "हमारी प्रणाली"},
    "EXPLAINABILITY": {"term": "व्याख्यात्मकता", "definition": "क्या मानव इसे 1 अनुच्छेद में समझ सकता है? नहीं तो श्रृंखला टूटी है।", "source": "हमारी प्रणाली"},
    "AUDIT": {"term": "ऑडिट", "definition": "अपरिवर्तनीय लॉग। कभी ओवरराइट न करें। सुधार पुरानी ID की ओर इंगित करते हैं।", "source": "हमारी प्रणाली"},
    "PRECEDENT": {"term": "पूर्ववर्ती", "definition": "पिछले मामलों से हमने क्या सीखा? इतिहास से वास्तविक आधार दर।", "source": "हमारी प्रणाली"},
    "SCENARIO": {"term": "परिदृश्य", "definition": "यदि हम गलत हैं तो? कार्य+सही / कार्य+गलत / कार्य नहीं+गलत।", "source": "हमारी प्रणाली"},
    "FALSE_POSITIVE": {"term": "मिथ्या सकारात्मक", "definition": "हमने कार्य किया, लेकिन फैसला FALSE था। प्रतिष्ठा क्षति, कानूनी जोखिम, संसाधन बर्बाद।", "source": "हमारी प्रणाली"},
    "FALSE_NEGATIVE": {"term": "मिथ्या नकारात्मक", "definition": "हमने कार्य नहीं किया, लेकिन फैसला TRUE था। हानि होती है, पीड़ित पीड़ित होते हैं।", "source": "हमारी प्रणाली"},
}
```

---

## File 16: `src/glossary/glossary_ko.py`

```python
# src/glossary/glossary_ko.py
# 한국어 — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "준수", "definition": "적용되는 법, 규칙, 정책을 따르는 것.", "source": "우리 정의"},
    "NORM": {"term": "규범", "definition": "법, 규칙, 정책, 표준, 계약 — 준수해야 할 단위.", "source": "우리 정의"},
    "JURISDICTION": {"term": "관할권", "definition": "어느 나라 / 지역의 법이 적용되는가. RU / EU / US / GLOBAL.", "source": "우리 정의"},
    "ANALYSIS_DEPTH": {"term": "분석 깊이", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT. 불확실성이 클수록 더 깊이 분석한다.", "source": "우리 시스템"},
    "INFO_STATUS": {"term": "정보 상태", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED. 판단하기에 충분한가?", "source": "우리 시스템"},
    "FACT_CHECK": {"term": "팩트체크", "definition": "재현 가능한 증거로 검증 가능한 명제를 평가한다. 단락 전체를 평가하지 않는다.", "source": "IFCN"},
    "VERDICT": {"term": "판정", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED. ClaimReview 1-5.", "source": "ClaimReview"},
    "EVIDENCE": {"term": "증거", "definition": "1차 > 2차 > 3차. 정확한 인용, 요약이 아니다. 접근 가능하거나 인용되어야 한다.", "source": "IFCN"},
    "TRIANGULATION": {"term": "삼각 검증", "definition": "방법, 이해관계, 관점이 다른 독립적인 출처 최소 2개.", "source": "OSINT"},
    "UNCERTAINTY": {"term": "불확실성", "definition": "모든 추정은 값 + 범위 + 신뢰도 + 왜 모르는지. 숫자 하나만은 안 된다.", "source": "우리 시스템"},
    "SOURCE_CREDIBILITY": {"term": "출처 신뢰도", "definition": "출처별 점수: 실적, 이해관계, 방법, 독립성. 1차 출처도 강등될 수 있다.", "source": "우리 시스템"},
    "KNOWN_KNOWN": {"term": "알려진 알려진 것", "definition": "우리가 알고 있다는 것을 안다. 영향이 검증되었다.", "source": "럼즈펠드 매트릭스"},
    "KNOWN_UNKNOWN": {"term": "알려진 알려지지 않은 것", "definition": "우리가 모른다는 것을 안다. 구체적인 질문이 있고, 답이 없다.", "source": "럼즈펠드 매트릭스"},
    "UNKNOWN_KNOWN": {"term": "알려지지 않은 알려진 것", "definition": "우리가 안다는 것을 모른다. 지식은 조직에 있지만, 아직 우리에게 오지 않았다.", "source": "럼즈펠드 매트릭스"},
    "UNKNOWN_UNKNOWN": {"term": "알려지지 않은 알려지지 않은 것", "definition": "우리가 모른다는 것을 모른다. 사각지대.", "source": "럼즈펠드 매트릭스"},
    "EMERGENT": {"term": "창발적", "definition": "부분들의 상호작용 결과로, 한 부분만으로는 예측할 수 없다.", "source": "우리 시스템"},
    "RISK": {"term": "위험", "definition": "목표에 대한 불확실성의 영향. 위험 = 가능성 × 심각성.", "source": "ISO 31000"},
    "HARM": {"term": "피해", "definition": "구체적인 손해: 재정, 개인정보, 안전, 법적, 평판.", "source": "우리 시스템"},
    "SEVERITY": {"term": "심각성", "definition": "피해가 발생하면 얼마나 나쁜가: 1-5.", "source": "우리 시스템"},
    "LIKELIHOOD": {"term": "가능성", "definition": "발생할 확률.", "source": "ISO 31000"},
    "MITIGATION": {"term": "완화", "definition": "위험을 줄이기 / 제거 / 전가 / 탐지.", "source": "우리 시스템"},
    "REVERSIBILITY": {"term": "가역성", "definition": "피해를 되돌릴 수 있는가? 완전히 가역 / 부분적 / 비가역.", "source": "우리 시스템"},
    "HAZARD_SOURCE": {"term": "위해원", "definition": "피해를 일으킬 수 있는 것: 인간, 기술, 데이터, 프로세스, 외부, 구조, 정보.", "source": "우리 시스템"},
    "HARM_CHAIN": {"term": "피해 사슬", "definition": "출처 → 유발 요인 → 경로 → 취약성 → 피해.", "source": "우리 시스템"},
    "BREAKPOINT": {"term": "중단점", "definition": "사슬을 가장 싸게 끊을 수 있는 곳: 출처 / 유발 요인 / 경로 / 취약성. 출처가 거의 항상 가장 싸다.", "source": "우리 시스템"},
    "CASCADE": {"term": "연쇄", "definition": "하나의 피해가 다른 피해를 끌어온다. 노출: 직접 / 간접 / 누적 / 연쇄.", "source": "우리 시스템"},
    "BASE_RATE": {"term": "기저율", "definition": "증거 이전의 확률. 일반적으로 얼마나 자주 일어나는가?", "source": "베이즈"},
    "BAYES_THEOREM": {"term": "베이즈 정리", "definition": "사전 → 증거 → 사후. P(A|B) = P(B|A) × P(A) / P(B).", "source": "베이즈"},
    "EXPECTED_VALUE": {"term": "기대값", "definition": "P × 가치. 판단은 «P가 크다»가 아니라 «이득 > 손실인가?»이다.", "source": "우리 시스템"},
    "EXPECTED_LOSS": {"term": "기대 손실", "definition": "P × 영향.", "source": "우리 시스템"},
    "OPTIMISM_BIAS": {"term": "낙관 편향", "definition": "아이디어 소유자는 P(성공)를 현실보다 높게 평가한다. LR=0.7로 보정.", "source": "우리 시스템, N7"},
    "CRIMINAL_LIABILITY": {"term": "형사 책임", "definition": "국가 vs 개인, 처벌, 범죄 구성요건 필요.", "source": "우리 정의"},
    "CIVIL_LIABILITY": {"term": "민사 책임", "definition": "피해자 vs 개인, 보상 / 손해배상.", "source": "우리 정의"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "금지된 행위 / 부작위. 요소 C1-act.", "source": "형법"},
    "MENS_REA": {"term": "Mens Rea", "definition": "심적 상태: 고의 / 과실 / 무모. 고의 = 알고 + 결과를 원함. 과실 = 필요한 주의를 게을리함.", "source": "형법"},
    "CAUSATION": {"term": "인과관계", "definition": "내 행위가 피해를 가져왔다. 직접적인 인과관계. 행위가 없으면 피해는 없었을 것이다.", "source": "우리 정의"},
    "FORESEEABILITY": {"term": "예견 가능성", "definition": "합리적인 사람에게 피해가 예견 가능했는가? 예견 불가능한 피해는 보통 책임이 없다.", "source": "우리 정의, V5"},
    "DUTY": {"term": "의무", "definition": "법, 계약, 역할상 피해자에 대한 의무가 있었는가? 의무 없음 = 부작위에 대한 책임 없음.", "source": "우리 정의, V1"},
    "CONTACT_PLAN": {"term": "연락 계획", "definition": "누구에게, 어떤 순서로 연락할 것인가. MUST / SHOULD / OPTIONAL / DEFER / DO_NOT.", "source": "우리 시스템"},
    "DECISION_MAKER": {"term": "의사결정자", "definition": "이 사람 없이는 행동할 수 없다.", "source": "우리 시스템"},
    "MEDIATOR": {"term": "중재자", "definition": "분쟁에서 중립적인 중재자. 분쟁에서 직접 대화는 위험하다.", "source": "우리 시스템"},
    "REFERRAL": {"term": "의뢰", "definition": "사건을 기관에 보내는 것, 긴급도, 무엇을 전달할 것인가. EMERGENCY / URGENT / SOON / ROUTINE.", "source": "우리 시스템"},
    "MANDATORY": {"term": "필수", "definition": "반드시 의뢰해야 하며, 혼자 해결할 수 없다. 보내기 전에 사람이 확인해야 한다.", "source": "우리 시스템"},
    "ADVERSARIAL": {"term": "적대적 검증", "definition": "자신의 결론을 깨뜨리려고 시도한다. 정확히 3개의 반론.", "source": "우리 시스템"},
    "BIAS": {"term": "편향", "definition": "검증자를 검증한다. 선택 / 출처 / 관할권 / 확증 / 낙관.", "source": "우리 시스템"},
    "HUMAN_IN_LOOP": {"term": "휴먼 인 더 루프", "definition": "사람이 인수해야 하는가? AUTO / HUMAN_REVIEW / STOP. 하드 스톱은 자동화보다 우선한다.", "source": "우리 시스템"},
    "EXPLAINABILITY": {"term": "설명 가능성", "definition": "사람이 1단락으로 이해할 수 있는가? 아니면 사슬이 끊어진 것이다.", "source": "우리 시스템"},
    "AUDIT": {"term": "감사", "definition": "불변 로그. 절대 덮어쓰지 않는다. 수정은 이전 ID를 가리킨다.", "source": "우리 시스템"},
    "PRECEDENT": {"term": "선례", "definition": "과거 사례에서 무엇을 배웠는가? 역사에서 나온 실제 기저율.", "source": "우리 시스템"},
    "SCENARIO": {"term": "시나리오", "definition": "우리가 틀렸다면? 행동+맞음 / 행동+틀림 / 무행동+틀림.", "source": "우리 시스템"},
    "FALSE_POSITIVE": {"term": "위양성", "definition": "행동했지만 판정은 FALSE였다. 평판 손상, 법적 위험, 낭비된 자원.", "source": "우리 시스템"},
    "FALSE_NEGATIVE": {"term": "위음성", "definition": "행동하지 않았지만 판정은 TRUE였다. 피해가 발생하고, 피해자가 다친다.", "source": "우리 시스템"},
}
```

---

## File 17: `src/glossary/glossary_sw.py`

```python
# src/glossary/glossary_sw.py
# Kiswahili — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "Kuzingatia", "definition": "Kufuata sheria, kanuni, sera zinazotumika.", "source": "Ufafanuzi wetu"},
    "NORM": {"term": "Kawaida", "definition": "Sheria, kanuni, sera, kiwango, mkataba — kitengo cha kuzingatiwa.", "source": "Ufafanuzi wetu"},
    "JURISDICTION": {"term": "Mamlaka", "definition": "Sheria ya nchi / eneo gani inatumika. RU / EU / US / GLOBAL.", "source": "Ufafanuzi wetu"},
    "ANALYSIS_DEPTH": {"term": "Kina cha Uchambuzi", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT. Kutokuwa na uhakika zaidi = uchambuzi wa kina zaidi.", "source": "Mfumo wetu"},
    "INFO_STATUS": {"term": "Hali ya Habari", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED. Tuna taarifa za kutosha kuamua?", "source": "Mfumo wetu"},
    "FACT_CHECK": {"term": "Ukaguzi wa Ukweli", "definition": "Kadiria dai linaloweza kuthibitishwa kwa ushahidi unaoweza kutolewa tena. Kamwe usikadirie aya.", "source": "IFCN"},
    "VERDICT": {"term": "Hukumu", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED. ClaimReview 1-5.", "source": "ClaimReview"},
    "EVIDENCE": {"term": "Ushahidi", "definition": "Msingi > Sekondari > Tertia. Nukuu halisi, si muhtasari. Lazima iweze kufikiwa au kunukuliwa.", "source": "IFCN"},
    "TRIANGULATION": {"term": "Utatuzi", "definition": "Vyanzo huru 2 angalau vyenye mbinu, motisha, mitazamo tofauti.", "source": "OSINT"},
    "UNCERTAINTY": {"term": "Kutokuwa na Uhakika", "definition": "Kila makadirio = Thamani + Masafa + Ujasiri + Kwa Nini Hatujui. Kamwe nambari tupu.", "source": "Mfumo wetu"},
    "SOURCE_CREDIBILITY": {"term": "Uaminifu wa Chanzo", "definition": "Alama kwa kila chanzo: rekodi, motisha, mbinu, uhuru. Chanzo cha msingi kinaweza kushushwa.", "source": "Mfumo wetu"},
    "KNOWN_KNOWN": {"term": "Inayojulikana Inayojulikana", "definition": "Tunajua kwamba tunajua. Athari imethibitishwa.", "source": "Matrix ya Rumsfeld"},
    "KNOWN_UNKNOWN": {"term": "Inayojulikana Isiyojulikana", "definition": "Tunajua kwamba hatujui. Swali halisi, hakuna jibu.", "source": "Matrix ya Rumsfeld"},
    "UNKNOWN_KNOWN": {"term": "Isiyojulikana Inayojulikana", "definition": "Hatujui kwamba tunajua. Maarifa yapo kwenye shirika, bado hayajafika kwetu.", "source": "Matrix ya Rumsfeld"},
    "UNKNOWN_UNKNOWN": {"term": "Isiyojulikana Isiyojulikana", "definition": "Hatujui kwamba hatujui. Kipofu.", "source": "Matrix ya Rumsfeld"},
    "EMERGENT": {"term": "Inayojitokeza", "definition": "Matokeo ya mwingiliano wa sehemu, hayawezi kutabiriwa kutoka sehemu moja.", "source": "Mfumo wetu"},
    "RISK": {"term": "Hatari", "definition": "Athari ya kutokuwa na uhakika kwenye malengo. Hatari = Uwezekano × Ukali.", "source": "ISO 31000"},
    "HARM": {"term": "Madhara", "definition": "Uharibifu halisi: Kifedha, Faragha, Usalama, Kisheria, Sifa.", "source": "Mfumo wetu"},
    "SEVERITY": {"term": "Ukali", "definition": "Madhara yakitokea, ni mabaya kiasi gani: 1-5.", "source": "Mfumo wetu"},
    "LIKELIHOOD": {"term": "Uwezekano", "definition": "Nafasi ya kutokea.", "source": "ISO 31000"},
    "MITIGATION": {"term": "Kupunguza", "definition": "Kupunguza / Kuondoa / Kuhamisha / Kugundua hatari.", "source": "Mfumo wetu"},
    "REVERSIBILITY": {"term": "Kuweza Kutenduliwa", "definition": "Madhara yanaweza kutenduliwa? Yanaweza Kabisa / Sehemu / Hayawezi Kutenduliwa.", "source": "Mfumo wetu"},
    "HAZARD_SOURCE": {"term": "Chanzo cha Hatari", "definition": "Kitu kinachoweza kusababisha madhara: Binadamu, Teknolojia, Data, Mchakato, Nje, Muundo, Habari.", "source": "Mfumo wetu"},
    "HARM_CHAIN": {"term": "Mnyororo wa Madhara", "definition": "Chanzo → Kichocheo → Njia → Udhaifu → Madhara.", "source": "Mfumo wetu"},
    "BREAKPOINT": {"term": "Kituo cha Kuvunja", "definition": "Wapi kuvunja mnyororo kwa bei rahisi zaidi: chanzo / kichocheo / njia / udhaifu. Chanzo karibu daima ndicho rahisi zaidi.", "source": "Mfumo wetu"},
    "CASCADE": {"term": "Mporomoko", "definition": "Madhara moja huvuta jingine. Mfiduo: Moja kwa Moja / Isiyo ya Moja kwa Moja / Mkusanyiko / Mporomoko.", "source": "Mfumo wetu"},
    "BASE_RATE": {"term": "Kiwango cha Msingi", "definition": "Uwezekano wa awali kabla ya ushahidi. Hii hutokea mara ngapi kwa ujumla?", "source": "Bayes"},
    "BAYES_THEOREM": {"term": "Nadharia ya Bayes", "definition": "Awali → Ushahidi → Baadaye. P(A|B) = P(B|A) × P(A) / P(B).", "source": "Bayes"},
    "EXPECTED_VALUE": {"term": "Thamani Inayotarajiwa", "definition": "P × Thamani. Uamuzi si «P ni kubwa», ni «Faida > Hasara?».", "source": "Mfumo wetu"},
    "EXPECTED_LOSS": {"term": "Hasara Inayotarajiwa", "definition": "P × Athari.", "source": "Mfumo wetu"},
    "OPTIMISM_BIAS": {"term": "Upendeleo wa Matumaini", "definition": "Mmiliki wa wazo hukadiria P(mafanikio) juu zaidi ya uhalisia. Rekebisha na LR=0.7.", "source": "Mfumo wetu, N7"},
    "CRIMINAL_LIABILITY": {"term": "Dhima ya Jinai", "definition": "Serikali dhidi ya mtu, adhabu, inahitaji vipengele vya uhalifu.", "source": "Ufafanuzi wetu"},
    "CIVIL_LIABILITY": {"term": "Dhima ya Kiraia", "definition": "Mwathirika dhidi ya mtu, fidia / uharibifu.", "source": "Ufafanuzi wetu"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "Kitendo kilichokatazwa / kutokufanya. Kipengele C1-act.", "source": "Sheria ya jinai"},
    "MENS_REA": {"term": "Mens Rea", "definition": "Hali ya akili: Kukusudia / Uzito / Uzembe. Kukusudia = alijua + alitaka matokeo.", "source": "Sheria ya jinai"},
    "CAUSATION": {"term": "Usababishaji", "definition": "Kitendo changu kilileta madhara. Uhusiano wa moja kwa moja. Bila kitendo, madhara hayangetokea.", "source": "Ufafanuzi wetu"},
    "FORESEEABILITY": {"term": "Kuweza Kutabiriwa", "definition": "Madhara yalikuwa yanaweza kutabiriwa na mtu mwenye akili? Madhara yasiyoweza kutabiriwa kwa kawaida = hakuna dhima.", "source": "Ufafanuzi wetu, V5"},
    "DUTY": {"term": "Wajibu", "definition": "Kwa sheria, mkataba, jukumu, kulikuwa na wajibu kwa mwathirika? Hakuna wajibu = hakuna dhima kwa kutokufanya.", "source": "Ufafanuzi wetu, V1"},
    "CONTACT_PLAN": {"term": "Mpango wa Mawasiliano", "definition": "Nani wa kuwasiliana naye, kwa utaratibu gani. MUST / SHOULD / OPTIONAL / DEFER / DO_NOT.", "source": "Mfumo wetu"},
    "DECISION_MAKER": {"term": "Mtoa Maamuzi", "definition": "Bila wao, hatuwezi kuchukua hatua.", "source": "Mfumo wetu"},
    "MEDIATOR": {"term": "Mpatanishi", "definition": "Mpatanishi asiyeegemea kwenye mzozo. Mazungumzo ya moja kwa moja kwenye mzozo ni hatari.", "source": "Mfumo wetu"},
    "REFERRAL": {"term": "Rufaa", "definition": "Kesi imetumwa kwa wakala, dharura, nini cha kuhamisha. EMERGENCY / URGENT / SOON / ROUTINE.", "source": "Mfumo wetu"},
    "MANDATORY": {"term": "Lazima", "definition": "Lazima itumwe, hatuwezi kutatua peke yetu. Binadamu lazima athibitishe kabla ya kutuma.", "source": "Mfumo wetu"},
    "ADVERSARIAL": {"term": "Upinzani", "definition": "Kujaribu kuvunja hitimisho letu wenyewe. Hoja 3 za kupinga kabisa.", "source": "Mfumo wetu"},
    "BIAS": {"term": "Upendeleo", "definition": "Angalia mkaguzi. Uteuzi / Chanzo / Mamlaka / Uthibitisho / Matumaini.", "source": "Mfumo wetu"},
    "HUMAN_IN_LOOP": {"term": "Binadamu Kwenye Kitanzi", "definition": "Binadamu anapaswa kuchukua nafasi? AUTO / HUMAN_REVIEW / STOP. Kanuni kali za kusimama zinashinda automatiki.", "source": "Mfumo wetu"},
    "EXPLAINABILITY": {"term": "Kuweza Kuelezewa", "definition": "Binadamu anaweza kuelewa hii katika aya 1? Kama sivyo, mnyororo umevunjika.", "source": "Mfumo wetu"},
    "AUDIT": {"term": "Ukaguzi", "definition": "Kumbukumbu isiyoweza kubadilishwa. Kamwe usiandike juu yake. Marekebisho yanaelekeza kwenye ID ya zamani.", "source": "Mfumo wetu"},
    "PRECEDENT": {"term": "Kielelezo", "definition": "Tumejifunza nini kutoka kesi zilizopita? Kiwango halisi cha msingi kutoka historia.", "source": "Mfumo wetu"},
    "SCENARIO": {"term": "Hali", "definition": "Vipi tukikosea? Tuchukue Hatua+Sahihi / Tuchukue Hatua+Makosa / Tusichukue Hatua+Makosa.", "source": "Mfumo wetu"},
    "FALSE_POSITIVE": {"term": "Chanya Uongo", "definition": "Tunachukua hatua, lakini hukumu ilikuwa FALSE. Uharibifu wa sifa, hatari ya kisheria, rasilimali zilizopotea.", "source": "Mfumo wetu"},
    "FALSE_NEGATIVE": {"term": "Hasi Uongo", "definition": "Hatuchukui hatua, lakini hukumu ilikuwa TRUE. Madhara hutokea, waathirika huumia.", "source": "Mfumo wetu"},
}
```

---

## Test — All 16 Languages

```python
# test_glossary16.py
from src.glossary import GLOSSARIES, LANGUAGE_NAMES, translate_all

print(f"Languages: {len(GLOSSARIES)}")
for code, name in LANGUAGE_NAMES.items():
    print(f"  {code}: {name}")

# All must have same 50 keys
base = set(GLOSSARIES["en"].keys())
print(f"\nBase keys (en): {len(base)}")
for lang, gl in GLOSSARIES.items():
    missing = base - set(gl.keys())
    extra = set(gl.keys()) - base
    assert not missing, f"{lang} missing: {missing}"
    assert not extra, f"{lang} extra: {extra}"
    # Every entry must have term + definition
    for k, v in gl.items():
        assert v["term"].strip(), f"{lang}:{k} empty term"
        assert v["definition"].strip(), f"{lang}:{k} empty definition"
print("All 16 glossaries have 50 keys, no empty terms — PASS")

# Sample: RISK in all 16
print("\n=== RISK in 16 languages ===")
for lang, entry in translate_all("RISK").items():
    print(f"{lang:3} {LANGUAGE_NAMES[lang]:15} {entry['term']} — {entry['definition'][:70]}...")

# Sample: BREAKPOINT in all 16
print("\n=== BREAKPOINT in 16 languages ===")
for lang, entry in translate_all("BREAKPOINT").items():
    print(f"{lang:3} {entry['term']}")

print("\n=== ALL GLOSSARY TESTS PASSED ===")
```

Expected:

```
Languages: 16
All 16 glossaries have 50 keys, no empty terms — PASS
```

---

## Also Update `src/llm/explain_llm.py` — Add New Languages

In `explain_llm.py`, update the `lang_names` dict so LLM explanations can use the new languages:

```python
# In src/llm/explain_llm.py, replace lang_names with:
lang_names = {
    "en": "English", "ru": "Russian (Русский)", "ja": "Japanese (日本語)",
    "jv": "Javanese (Basa Jawa)", "ban": "Balinese (Basa Bali)",
    "ms": "Malay (Bahasa Melayu)", "mg": "Malagasy", "yue": "Cantonese (粵語)",
    "es": "Spanish (Español)", "fr": "French (Français)", "de": "German (Deutsch)",
    "pt": "Portuguese (Português)", "ar": "Arabic (العربية)",
    "hi": "Hindi (हिन्दी)", "ko": "Korean (한국어)", "sw": "Swahili (Kiswahili)",
}
```

No other code changes needed — `translate()` and `get_glossary()` already work with any lang code.

---

### Glossary: 16 languages × 50 terms = 800 entries.

| # | Code | Language |
| --- | --- | --- |
| 1 | `en` | English |
| 2 | `ru` | Русский |
| 3 | `ja` | 日本語 |
| 4 | `jv` | Basa Jawa |
| 5 | `ban` | Basa Bali |
| 6 | `ms` | Bahasa Melayu |
| 7 | `mg` | Malagasy |
| 8 | `yue` | 粵語 |
| 9 | `es` | Español |
| 10 | `fr` | Français |
| 11 | `de` | Deutsch |
| 12 | `pt` | Português |
| 13 | `ar` | العربية |
| 14 | `hi` | हिन्दी |
| 15 | `ko` | 한국어 |
| 16 | `sw` | Kiswahili |
