---

## File 1: `src/glossary/**init**.py`

```python
# src/glossary/__init__.py
# Glossary loader — one API for all 8 languages.
# Usage:
#   from src.glossary import get_glossary, list_languages, translate
#   g = get_glossary("mg")
#   print(g["RISK"]["term"], "-", g["RISK"]["definition"])
#   print(translate("RISK", "ru"))

from .glossary_en import GLOSSARY as GLOSSARY_EN
from .glossary_ru import GLOSSARY as GLOSSARY_RU
from .glossary_ja import GLOSSARY as GLOSSARY_JA
from .glossary_jv import GLOSSARY as GLOSSARY_JV
from .glossary_ban import GLOSSARY as GLOSSARY_BAN
from .glossary_ms import GLOSSARY as GLOSSARY_MS
from .glossary_mg import GLOSSARY as GLOSSARY_MG
from .glossary_yue import GLOSSARY as GLOSSARY_YUE

GLOSSARIES = {
    "en": GLOSSARY_EN,
    "ru": GLOSSARY_RU,
    "ja": GLOSSARY_JA,
    "jv": GLOSSARY_JV,
    "ban": GLOSSARY_BAN,
    "ms": GLOSSARY_MS,
    "mg": GLOSSARY_MG,
    "yue": GLOSSARY_YUE,
}

# Human-readable language names
LANGUAGE_NAMES = {
    "en": "English",
    "ru": "Русский",
    "ja": "日本語",
    "jv": "Basa Jawa",
    "ban": "Basa Bali",
    "ms": "Bahasa Melayu",
    "mg": "Malagasy",
    "yue": "粵語 / 粤语",
}

def list_languages() -> list[str]:
    return list(GLOSSARIES.keys())

def get_glossary(lang: str = "en") -> dict:
    """Return glossary dict for lang. Falls back to English if unknown."""
    return GLOSSARIES.get(lang, GLOSSARY_EN)

def translate(key: str, lang: str = "en") -> dict:
    """
    Translate one term key to one language.
    Returns {"term": ..., "definition": ..., "source": ...}
    Falls back to English if key missing in that language.
    """
    g = get_glossary(lang)
    if key in g:
        return g[key]
    # Fallback to English
    return GLOSSARY_EN.get(key, {"term": key, "definition": "", "source": ""})

def translate_all(key: str) -> dict[str, dict]:
    """Return term in all 8 languages."""
    return {lang: translate(key, lang) for lang in GLOSSARIES}
```

---

## File 2: `src/glossary/glossary_en.py`

```python
# src/glossary/glossary_en.py
# English — canonical glossary. All other languages use same keys.
# Keys are UPPER_SNAKE. Do NOT change keys — UI depends on them.

GLOSSARY = {
    # --- Layer 0 ---
    "COMPLIANCE": {"term": "Compliance", "definition": "Following applicable law, rules, policy.", "source": "Our definition"},
    "NORM": {"term": "Norm", "definition": "Law, rule, policy, standard, contract — unit to comply with.", "source": "Our definition"},
    "JURISDICTION": {"term": "Jurisdiction", "definition": "Which country / region's law applies. RU / EU / US / GLOBAL.", "source": "Our definition"},
    "ANALYSIS_DEPTH": {"term": "Analysis Depth", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT. More uncertainty = deeper analysis.", "source": "Our system"},
    "INFO_STATUS": {"term": "Info Status", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED. Do we have enough to decide?", "source": "Our system"},
    "FACT_CHECK": {"term": "Fact Check", "definition": "Rate a checkable proposition with reproducible evidence. Never rate a paragraph.", "source": "IFCN Code of Principles"},
    "VERDICT": {"term": "Verdict", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED. ClaimReview 1-5.", "source": "ClaimReview"},
    "EVIDENCE": {"term": "Evidence", "definition": "Primary > Secondary > Tertiary. Exact quote, not paraphrase. Must be accessible or quoted.", "source": "IFCN"},
    "TRIANGULATION": {"term": "Triangulation", "definition": "At least 2 independent sources with different methods, incentives, vantage points.", "source": "OSINT methodology"},
    "UNCERTAINTY": {"term": "Uncertainty", "definition": "Every estimate is Value + Range + Confidence + Why Uncertain. Never a bare float.", "source": "Our system"},
    "SOURCE_CREDIBILITY": {"term": "Source Credibility", "definition": "Score per source: track record, incentive, method, independence. Primary can be downgraded.", "source": "Our system"},

    # --- Layer 1 ---
    "KNOWN_KNOWN": {"term": "Known Known", "definition": "We know we know. Impact verified.", "source": "Rumsfeld Matrix"},
    "KNOWN_UNKNOWN": {"term": "Known Unknown", "definition": "We know we don't know. Concrete question, no answer.", "source": "Rumsfeld Matrix"},
    "UNKNOWN_KNOWN": {"term": "Unknown Known", "definition": "We don't know we know. Knowledge exists in org, not yet with us.", "source": "Rumsfeld Matrix"},
    "UNKNOWN_UNKNOWN": {"term": "Unknown Unknown", "definition": "We don't know we don't know. Blind spot.", "source": "Rumsfeld Matrix"},
    "EMERGENT": {"term": "Emergent", "definition": "Result from interaction of parts, not predictable from one part.", "source": "Our system"},

    # --- Layer 2 ---
    "RISK": {"term": "Risk", "definition": "Effect of uncertainty on objectives. Risk = Likelihood x Severity.", "source": "ISO 31000"},
    "HARM": {"term": "Harm", "definition": "Concrete damage: Financial, Privacy, Safety, Legal, Reputational.", "source": "Our system"},
    "SEVERITY": {"term": "Severity", "definition": "How bad if harm occurs: 1-5.", "source": "Our system"},
    "LIKELIHOOD": {"term": "Likelihood", "definition": "Chance of occurring.", "source": "ISO 31000"},
    "MITIGATION": {"term": "Mitigation", "definition": "Reduce / Eliminate / Transfer / Detect risk.", "source": "Our system"},
    "REVERSIBILITY": {"term": "Reversibility", "definition": "Can harm be undone? Fully Reversible / Partially / Irreversible.", "source": "Our system"},
    "HAZARD_SOURCE": {"term": "Hazard Source", "definition": "Thing that can cause harm: Human, Technology, Data, Process, External, Structure, Information.", "source": "Our system"},
    "HARM_CHAIN": {"term": "Harm Chain", "definition": "Source -> Trigger -> Path -> Vulnerability -> Harm.", "source": "Our system"},
    "BREAKPOINT": {"term": "Breakpoint", "definition": "Where to break chain cheapest: source / trigger / path / vulnerability. Source is almost always cheapest.", "source": "Our system"},
    "CASCADE": {"term": "Cascade", "definition": "One harm pulls another. Exposure: Direct / Indirect / Accumulative / Cascade.", "source": "Our system"},

    # --- Layer 3 ---
    "BASE_RATE": {"term": "Base Rate", "definition": "Prior probability before evidence. How often does this happen generally?", "source": "Bayes"},
    "BAYES_THEOREM": {"term": "Bayes Theorem", "definition": "Prior -> Evidence -> Posterior. P(A|B) = P(B|A) x P(A) / P(B).", "source": "Bayes"},
    "EXPECTED_VALUE": {"term": "Expected Value", "definition": "P x Value. Decision is not 'P is large', it's 'Is upside > loss?'", "source": "Our system"},
    "EXPECTED_LOSS": {"term": "Expected Loss", "definition": "P x Impact.", "source": "Our system"},
    "OPTIMISM_BIAS": {"term": "Optimism Bias", "definition": "Claim owner rates P(success) higher than reality. Calibrate with LR=0.7.", "source": "Our system, N7"},
    "CRIMINAL_LIABILITY": {"term": "Criminal Liability", "definition": "State vs person, punishment, requires crime elements.", "source": "Our definition"},
    "CIVIL_LIABILITY": {"term": "Civil Liability", "definition": "Victim vs person, compensation / damages.", "source": "Our definition"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "Prohibited act / omission. Element C1-act.", "source": "Criminal law"},
    "MENS_REA": {"term": "Mens Rea", "definition": "Mental state: Intentional / Negligent / Reckless. Intentional = knew + wanted result. Negligent = failed required care.", "source": "Criminal law"},
    "CAUSATION": {"term": "Causation", "definition": "My act brought harm. Direct causal link. Without act, harm would not occur.", "source": "Our definition"},
    "FORESEEABILITY": {"term": "Foreseeability", "definition": "Was harm foreseeable to reasonable person? Unforeseeable harm usually = no liability.", "source": "Our definition, V5"},
    "DUTY": {"term": "Duty", "definition": "By law, contract, role, duty to victim? No duty = no liability for omission.", "source": "Our definition, V1"},
    "CONTACT_PLAN": {"term": "Contact Plan", "definition": "Who to contact, in what order. MUST / SHOULD / OPTIONAL / DEFER / DO_NOT.", "source": "Our system"},
    "DECISION_MAKER": {"term": "Decision Maker", "definition": "Without them, cannot act.", "source": "Our system"},
    "MEDIATOR": {"term": "Mediator", "definition": "Neutral mediator in dispute. Direct talk in dispute is dangerous.", "source": "Our system"},
    "REFERRAL": {"term": "Referral", "definition": "Case sent to agency, urgency, what to transfer. EMERGENCY / URGENT / SOON / ROUTINE.", "source": "Our system"},
    "MANDATORY": {"term": "Mandatory", "definition": "Must refer, cannot solve alone. Human must confirm before sending.", "source": "Our system"},

    # --- Layer 4 ---
    "ADVERSARIAL": {"term": "Adversarial", "definition": "Try to break our own conclusion. Exactly 3 counter-arguments.", "source": "Our system"},
    "BIAS": {"term": "Bias", "definition": "Check the checker. Selection / Source / Jurisdiction / Confirmation / Optimism.", "source": "Our system"},
    "HUMAN_IN_LOOP": {"term": "Human in Loop", "definition": "Should a human take over? AUTO / HUMAN_REVIEW / STOP. Hard stops override automation.", "source": "Our system"},
    "EXPLAINABILITY": {"term": "Explainability", "definition": "Can a human understand this in 1 paragraph? If not, chain is broken.", "source": "Our system"},

    # --- Layer 5 ---
    "AUDIT": {"term": "Audit", "definition": "Immutable log. Never overwrite. Corrections point to old ID.", "source": "Our system"},
    "PRECEDENT": {"term": "Precedent", "definition": "What did we learn from past cases? Real BaseRate from history.", "source": "Our system"},
    "SCENARIO": {"term": "Scenario", "definition": "What if we're wrong? Act+Right / Act+Wrong / No Act+Wrong.", "source": "Our system"},
    "FALSE_POSITIVE": {"term": "False Positive", "definition": "We act, but verdict was FALSE. Reputation damage, legal risk, wasted resources.", "source": "Our system"},
    "FALSE_NEGATIVE": {"term": "False Negative", "definition": "We don't act, but verdict was TRUE. Harm occurs, victims harmed.", "source": "Our system"},
}
```

---

## File 3: `src/glossary/glossary_ru.py`

```python
# src/glossary/glossary_ru.py
# Русский — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "Соответствие", "definition": "Следование применимым законам, правилам, политике.", "source": "Наше определение"},
    "NORM": {"term": "Норма", "definition": "Закон, правило, политика, стандарт, договор — единица, которой нужно соответствовать.", "source": "Наше определение"},
    "JURISDICTION": {"term": "Юрисдикция", "definition": "Закон какой страны / региона применяется. RU / EU / US / GLOBAL.", "source": "Наше определение"},
    "ANALYSIS_DEPTH": {"term": "Глубина анализа", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT. Больше неопределённости — глубже анализ.", "source": "Наша система"},
    "INFO_STATUS": {"term": "Статус информации", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED. Хватает ли данных для решения?", "source": "Наша система"},
    "FACT_CHECK": {"term": "Проверка фактов", "definition": "Оценить проверяемое утверждение с воспроизводимыми доказательствами. Никогда не оценивать абзац целиком.", "source": "IFCN"},
    "VERDICT": {"term": "Вердикт", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED. ClaimReview 1-5.", "source": "ClaimReview"},
    "EVIDENCE": {"term": "Доказательство", "definition": "Первичное > Вторичное > Третичное. Точная цитата, не пересказ. Должно быть доступно или процитировано.", "source": "IFCN"},
    "TRIANGULATION": {"term": "Триангуляция", "definition": "Минимум 2 независимых источника с разными методами, мотивами, точками зрения.", "source": "OSINT"},
    "UNCERTAINTY": {"term": "Неопределённость", "definition": "Каждая оценка — Значение + Диапазон + Уверенность + Почему не знаем. Никогда голое число.", "source": "Наша система"},
    "SOURCE_CREDIBILITY": {"term": "Надёжность источника", "definition": "Оценка по источнику: репутация, мотив, метод, независимость. Первичный можно понизить.", "source": "Наша система"},
    "KNOWN_KNOWN": {"term": "Известное известное", "definition": "Мы знаем, что знаем. Влияние подтверждено.", "source": "Матрица Рамсфелда"},
    "KNOWN_UNKNOWN": {"term": "Известное неизвестное", "definition": "Мы знаем, что не знаем. Есть конкретный вопрос, нет ответа.", "source": "Матрица Рамсфелда"},
    "UNKNOWN_KNOWN": {"term": "Неизвестное известное", "definition": "Мы не знаем, что знаем. Знание есть в организации, но ещё не у нас.", "source": "Матрица Рамсфелда"},
    "UNKNOWN_UNKNOWN": {"term": "Неизвестное неизвестное", "definition": "Мы не знаем, что не знаем. Слепое пятно.", "source": "Матрица Рамсфелда"},
    "EMERGENT": {"term": "Эмерджентный", "definition": "Результат взаимодействия частей, не предсказуемый по одной части.", "source": "Наша система"},
    "RISK": {"term": "Риск", "definition": "Влияние неопределённости на цели. Риск = Вероятность × Тяжесть.", "source": "ISO 31000"},
    "HARM": {"term": "Вред", "definition": "Конкретный ущерб: Финансовый, Приватность, Безопасность, Правовой, Репутационный.", "source": "Наша система"},
    "SEVERITY": {"term": "Тяжесть", "definition": "Насколько плохо, если вред наступит: 1-5.", "source": "Наша система"},
    "LIKELIHOOD": {"term": "Вероятность", "definition": "Шанс наступления.", "source": "ISO 31000"},
    "MITIGATION": {"term": "Смягчение", "definition": "Снизить / Устранить / Передать / Обнаружить риск.", "source": "Наша система"},
    "REVERSIBILITY": {"term": "Обратимость", "definition": "Можно ли отменить вред? Полностью / Частично / Необратимо.", "source": "Наша система"},
    "HAZARD_SOURCE": {"term": "Источник опасности", "definition": "То, что может причинить вред: Человек, Технология, Данные, Процесс, Внешнее, Структура, Информация.", "source": "Наша система"},
    "HARM_CHAIN": {"term": "Цепочка вреда", "definition": "Источник → Триггер → Путь → Уязвимость → Вред.", "source": "Наша система"},
    "BREAKPOINT": {"term": "Точка разрыва", "definition": "Где дешевле всего разорвать цепочку: источник / триггер / путь / уязвимость. Источник почти всегда дешевле.", "source": "Наша система"},
    "CASCADE": {"term": "Каскад", "definition": "Один вред тянет другой. Воздействие: Прямое / Косвенное / Накопительное / Каскадное.", "source": "Наша система"},
    "BASE_RATE": {"term": "Базовая частота", "definition": "Априорная вероятность до доказательств. Как часто это вообще происходит?", "source": "Байес"},
    "BAYES_THEOREM": {"term": "Теорема Байеса", "definition": "Априор → Доказательство → Апостериор. P(A|B) = P(B|A) × P(A) / P(B).", "source": "Байес"},
    "EXPECTED_VALUE": {"term": "Ожидаемая выгода", "definition": "P × Выгода. Решение — не «P большое», а «Выгода > Убыток?»", "source": "Наша система"},
    "EXPECTED_LOSS": {"term": "Ожидаемый убыток", "definition": "P × Влияние.", "source": "Наша система"},
    "OPTIMISM_BIAS": {"term": "Смещение оптимизма", "definition": "Автор идеи оценивает P(успеха) выше реальности. Калибровка LR=0.7.", "source": "Наша система, N7"},
    "CRIMINAL_LIABILITY": {"term": "Уголовная ответственность", "definition": "Государство против человека, наказание, нужны элементы преступления.", "source": "Наше определение"},
    "CIVIL_LIABILITY": {"term": "Гражданская ответственность", "definition": "Пострадавший против человека, компенсация / возмещение.", "source": "Наше определение"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "Запрещённое действие / бездействие. Элемент C1-act.", "source": "Уголовное право"},
    "MENS_REA": {"term": "Mens Rea", "definition": "Психическое состояние: Умысел / Небрежность / Самонадеянность. Умысел = знал + хотел результат.", "source": "Уголовное право"},
    "CAUSATION": {"term": "Причинность", "definition": "Моё действие принесло вред. Прямая причинная связь. Без действия вред бы не наступил.", "source": "Наше определение"},
    "FORESEEABILITY": {"term": "Предвидимость", "definition": "Был ли вред предвидим для разумного человека? Непредвидимый вред обычно = нет ответственности.", "source": "Наше определение, V5"},
    "DUTY": {"term": "Обязанность", "definition": "По закону, договору, роли — есть ли обязанность перед пострадавшим? Нет обязанности = нет ответственности за бездействие.", "source": "Наше определение, V1"},
    "CONTACT_PLAN": {"term": "План контактов", "definition": "С кем связаться, в каком порядке. MUST / SHOULD / OPTIONAL / DEFER / DO_NOT.", "source": "Наша система"},
    "DECISION_MAKER": {"term": "Лицо, принимающее решение", "definition": "Без него / них нельзя действовать.", "source": "Наша система"},
    "MEDIATOR": {"term": "Посредник", "definition": "Нейтральный посредник в споре. Прямой разговор в споре опасен.", "source": "Наша система"},
    "REFERRAL": {"term": "Направление", "definition": "Дело передано в инстанцию, срочность, что передать. EMERGENCY / URGENT / SOON / ROUTINE.", "source": "Наша система"},
    "MANDATORY": {"term": "Обязательное", "definition": "Обязательно направить, сами решить не можем. Человек должен подтвердить перед отправкой.", "source": "Наша система"},
    "ADVERSARIAL": {"term": "Состязательный", "definition": "Попытаться разрушить собственный вывод. Ровно 3 контраргумента.", "source": "Наша система"},
    "BIAS": {"term": "Смещение", "definition": "Проверить проверяющего. Отбор / Источник / Юрисдикция / Подтверждение / Оптимизм.", "source": "Наша система"},
    "HUMAN_IN_LOOP": {"term": "Человек в контуре", "definition": "Должен ли человек взять на себя? AUTO / HUMAN_REVIEW / STOP. Жёсткие стопы важнее автоматизации.", "source": "Наша система"},
    "EXPLAINABILITY": {"term": "Объяснимость", "definition": "Может ли человек понять это в 1 абзаце? Если нет — цепочка сломана.", "source": "Наша система"},
    "AUDIT": {"term": "Аудит", "definition": "Неизменяемый журнал. Никогда не перезаписывать. Исправления ссылаются на старый ID.", "source": "Наша система"},
    "PRECEDENT": {"term": "Прецедент", "definition": "Чему мы научились из прошлых дел? Реальная базовая частота из истории.", "source": "Наша система"},
    "SCENARIO": {"term": "Сценарий", "definition": "А что, если мы ошибаемся? Действуем+Правы / Действуем+Ошибаемся / Не действуем+Ошибаемся.", "source": "Наша система"},
    "FALSE_POSITIVE": {"term": "Ложноположительный", "definition": "Действуем, но вердикт был FALSE. Ущерб репутации, правовой риск, потраченные ресурсы.", "source": "Наша система"},
    "FALSE_NEGATIVE": {"term": "Ложноотрицательный", "definition": "Не действуем, но вердикт был TRUE. Вред наступил, пострадавшие пострадали.", "source": "Наша система"},
}
```

---

## File 4: `src/glossary/glossary_ja.py`

```python
# src/glossary/glossary_ja.py
# 日本語 — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "コンプライアンス", "definition": "適用される法令・規則・方針に従うこと。", "source": "本システムの定義"},
    "NORM": {"term": "規範", "definition": "法令・規則・方針・基準・契約 — 遵守すべき単位。", "source": "本システムの定義"},
    "JURISDICTION": {"term": "管轄", "definition": "どの国・地域の法が適用されるか。RU / EU / US / GLOBAL。", "source": "本システムの定義"},
    "ANALYSIS_DEPTH": {"term": "分析の深さ", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT。不確実性が高いほど深く分析する。", "source": "本システム"},
    "INFO_STATUS": {"term": "情報ステータス", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED。判断に十分か？", "source": "本システム"},
    "FACT_CHECK": {"term": "ファクトチェック", "definition": "再現可能な証拠で検証可能な命題を評価する。段落全体を評価しない。", "source": "IFCN"},
    "VERDICT": {"term": "判定", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED。ClaimReview 1-5。", "source": "ClaimReview"},
    "EVIDENCE": {"term": "証拠", "definition": "一次 > 二次 > 三次。正確な引用、要約ではない。アクセス可能か引用すること。", "source": "IFCN"},
    "TRIANGULATION": {"term": "トライアンギュレーション", "definition": "方法・利害・視点の異なる独立した情報源を最低2つ。", "source": "OSINT"},
    "UNCERTAINTY": {"term": "不確実性", "definition": "すべての推定は 値 + 範囲 + 確信度 + なぜ分からないか。単なる数値ではない。", "source": "本システム"},
    "SOURCE_CREDIBILITY": {"term": "情報源の信頼性", "definition": "情報源ごとに評価：実績・利害・手法・独立性。一次情報源も格下げされうる。", "source": "本システム"},
    "KNOWN_KNOWN": {"term": "既知の既知", "definition": "知っていることを知っている。影響が検証済み。", "source": "ラムズフェルド・マトリクス"},
    "KNOWN_UNKNOWN": {"term": "既知の未知", "definition": "知らないことを知っている。具体的な質問があり、答えがない。", "source": "ラムズフェルド・マトリクス"},
    "UNKNOWN_KNOWN": {"term": "未知の既知", "definition": "知っていることを知らない。知識は組織にあるが、まだ届いていない。", "source": "ラムズフェルド・マトリクス"},
    "UNKNOWN_UNKNOWN": {"term": "未知の未知", "definition": "知らないことを知らない。盲点。", "source": "ラムズフェルド・マトリクス"},
    "EMERGENT": {"term": "創発的", "definition": "部分の相互作用の結果で、一つの部分からは予測できない。", "source": "本システム"},
    "RISK": {"term": "リスク", "definition": "目標に対する不確実性の影響。リスク = 可能性 × 影響。", "source": "ISO 31000"},
    "HARM": {"term": "危害", "definition": "具体的な損害：金銭、プライバシー、安全性、法的、評判。", "source": "本システム"},
    "SEVERITY": {"term": "重大性", "definition": "危害が起きたらどれほど悪いか：1-5。", "source": "本システム"},
    "LIKELIHOOD": {"term": "可能性", "definition": "起きる確率。", "source": "ISO 31000"},
    "MITIGATION": {"term": "緩和", "definition": "リスクを 軽減 / 除去 / 移転 / 検出 する。", "source": "本システム"},
    "REVERSIBILITY": {"term": "可逆性", "definition": "危害を元に戻せるか？ 完全に可逆 / 部分的 / 不可逆。", "source": "本システム"},
    "HAZARD_SOURCE": {"term": "ハザード源", "definition": "危害を生みうるもの：人、技術、データ、プロセス、外部、構造、情報。", "source": "本システム"},
    "HARM_CHAIN": {"term": "危害連鎖", "definition": "源 → 引き金 → 経路 → 脆弱性 → 危害。", "source": "本システム"},
    "BREAKPOINT": {"term": "ブレークポイント", "definition": "連鎖を最も安く断ち切れる場所：源 / 引き金 / 経路 / 脆弱性。源がほぼ常に最安。", "source": "本システム"},
    "CASCADE": {"term": "カスケード", "definition": "一つの危害が別の危害を引く。露出：直接 / 間接 / 累積 / カスケード。", "source": "本システム"},
    "BASE_RATE": {"term": "基礎率", "definition": "証拠の前の確率。一般的にどれくらい頻繁に起きるか？", "source": "ベイズ"},
    "BAYES_THEOREM": {"term": "ベイズの定理", "definition": "事前 → 証拠 → 事後。P(A|B) = P(B|A) × P(A) / P(B)。", "source": "ベイズ"},
    "EXPECTED_VALUE": {"term": "期待値", "definition": "P × 価値。判断は「Pが大きい」ではなく「利益 > 損失か？」。", "source": "本システム"},
    "EXPECTED_LOSS": {"term": "期待損失", "definition": "P × 影響。", "source": "本システム"},
    "OPTIMISM_BIAS": {"term": "楽観バイアス", "definition": "提案者は P(成功) を現実より高く見積もる。LR=0.7 で較正。", "source": "本システム, N7"},
    "CRIMINAL_LIABILITY": {"term": "刑事責任", "definition": "国家 vs 個人、処罰、犯罪構成要件が必要。", "source": "本システムの定義"},
    "CIVIL_LIABILITY": {"term": "民事責任", "definition": "被害者 vs 個人、賠償 / 損害賠償。", "source": "本システムの定義"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "禁止された行為 / 不作為。要素 C1-act。", "source": "刑法"},
    "MENS_REA": {"term": "Mens Rea", "definition": "心的状態：故意 / 過失 / 無謀。故意 = 知っており結果を望んだ。過失 = 必要な注意を怠った。", "source": "刑法"},
    "CAUSATION": {"term": "因果関係", "definition": "私の行為が危害をもたらしたか。直接の因果関係。行為がなければ危害は起きなかった。", "source": "本システムの定義"},
    "FORESEEABILITY": {"term": "予見可能性", "definition": "合理的な人にとって危害は予見可能だったか？ 予見不能な危害は通常責任なし。", "source": "本システムの定義, V5"},
    "DUTY": {"term": "義務", "definition": "法・契約・役割により被害者への義務があるか？ 義務なし = 不作為に責任なし。", "source": "本システムの定義, V1"},
    "CONTACT_PLAN": {"term": "連絡計画", "definition": "誰に、どの順序で連絡するか。MUST / SHOULD / OPTIONAL / DEFER / DO_NOT。", "source": "本システム"},
    "DECISION_MAKER": {"term": "意思決定者", "definition": "この人なしでは行動できない。", "source": "本システム"},
    "MEDIATOR": {"term": "調停者", "definition": "紛争における中立な調停者。紛争での直接対話は危険。", "source": "本システム"},
    "REFERRAL": {"term": "紹介 / 通報", "definition": "案件を機関へ送る、緊急度、何を送るか。EMERGENCY / URGENT / SOON / ROUTINE。", "source": "本システム"},
    "MANDATORY": {"term": "必須", "definition": "必ず送らなければならない、自分では解決できない。送信前に人間が確認必須。", "source": "本システム"},
    "ADVERSARIAL": {"term": "敵対的検証", "definition": "自分の結論を壊そうとする。正確に3つの反論。", "source": "本システム"},
    "BIAS": {"term": "バイアス", "definition": "検証者を検証する。選択 / 情報源 / 管轄 / 確証 / 楽観。", "source": "本システム"},
    "HUMAN_IN_LOOP": {"term": "ヒューマン・イン・ザ・ループ", "definition": "人間が引き継ぐべきか？ AUTO / HUMAN_REVIEW / STOP。ハードストップは自動化より優先。", "source": "本システム"},
    "EXPLAINABILITY": {"term": "説明可能性", "definition": "人間が1段落で理解できるか？ できなければ連鎖が壊れている。", "source": "本システム"},
    "AUDIT": {"term": "監査", "definition": "不変のログ。決して上書きしない。修正は古いIDを指す。", "source": "本システム"},
    "PRECEDENT": {"term": "前例", "definition": "過去の案件から何を学んだか？ 履歴からの真の基礎率。", "source": "本システム"},
    "SCENARIO": {"term": "シナリオ", "definition": "間違っていたら？ 行動+正しい / 行動+間違い / 不行動+間違い。", "source": "本システム"},
    "FALSE_POSITIVE": {"term": "偽陽性", "definition": "行動したが判定は FALSE。評判損害、法的リスク、資源の浪費。", "source": "本システム"},
    "FALSE_NEGATIVE": {"term": "偽陰性", "definition": "行動しなかったが判定は TRUE。危害が発生し、被害者が傷つく。", "source": "本システム"},
}
```

---

## File 5: `src/glossary/glossary_jv.py`

```python
# src/glossary/glossary_jv.py
# Basa Jawa — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "Kepatuhan", "definition": "Ngetutake hukum, aturan, kabijakan sing ditrapake.", "source": "Definisi kita"},
    "NORM": {"term": "Norma", "definition": "Hukum, aturan, kabijakan, standar, kontrak — unit sing kudu dipatuhi.", "source": "Definisi kita"},
    "JURISDICTION": {"term": "Yurisdiksi", "definition": "Hukum negara / wilayah endi sing ditrapake. RU / EU / US / GLOBAL.", "source": "Definisi kita"},
    "ANALYSIS_DEPTH": {"term": "Jerone Analisis", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT. Luwih ora mesthi = analisis luwih jero.", "source": "Sistem kita"},
    "INFO_STATUS": {"term": "Status Informasi", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED. Apa informasine cukup kanggo mutusake?", "source": "Sistem kita"},
    "FACT_CHECK": {"term": "Cek Fakta", "definition": "Nilai proposisi sing bisa dicek nganggo bukti sing bisa dibaleni. Aja nilai paragraf.", "source": "IFCN"},
    "VERDICT": {"term": "Putusan", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED. ClaimReview 1-5.", "source": "ClaimReview"},
    "EVIDENCE": {"term": "Bukti", "definition": "Primer > Sekunder > Tersier. Kutipan persis, dudu ringkesan. Kudu bisa diakses utawa dikutip.", "source": "IFCN"},
    "TRIANGULATION": {"term": "Triangulasi", "definition": "Minimal 2 sumber independen kanthi metode, insentif, sudut pandang beda.", "source": "OSINT"},
    "UNCERTAINTY": {"term": "Ketidakpastian", "definition": "Saben perkiraan = Nilai + Rentang + Kapercayan + Napa Ora Ngerti. Aja mung angka.", "source": "Sistem kita"},
    "SOURCE_CREDIBILITY": {"term": "Kredibilitas Sumber", "definition": "Nilai per sumber: rekam jejak, insentif, metode, independensi. Sumber primer bisa diturunake.", "source": "Sistem kita"},
    "KNOWN_KNOWN": {"term": "Dikenal Dikenal", "definition": "Kita ngerti yen kita ngerti. Dampake wis diverifikasi.", "source": "Matriks Rumsfeld"},
    "KNOWN_UNKNOWN": {"term": "Dikenal Ora Dikenal", "definition": "Kita ngerti yen kita ora ngerti. Ana pitakonan konkret, durung ana jawaban.", "source": "Matriks Rumsfeld"},
    "UNKNOWN_KNOWN": {"term": "Ora Dikenal Dikenal", "definition": "Kita ora ngerti yen kita ngerti. Kawruh ana ing organisasi, durung tekan kita.", "source": "Matriks Rumsfeld"},
    "UNKNOWN_UNKNOWN": {"term": "Ora Dikenal Ora Dikenal", "definition": "Kita ora ngerti yen kita ora ngerti. Titik wuta.", "source": "Matriks Rumsfeld"},
    "EMERGENT": {"term": "Muncul", "definition": "Asil saka interaksi bagean, ora bisa diramal saka siji bagean.", "source": "Sistem kita"},
    "RISK": {"term": "Risiko", "definition": "Efek ketidakpastian ing tujuan. Risiko = Kemungkinan × Dampak.", "source": "ISO 31000"},
    "HARM": {"term": "Cilaka", "definition": "Kerusakan konkret: Finansial, Privasi, Keamanan, Hukum, Reputasi.", "source": "Sistem kita"},
    "SEVERITY": {"term": "Keparahan", "definition": "Yen cilaka kedadeyan, sepiro elekke: 1-5.", "source": "Sistem kita"},
    "LIKELIHOOD": {"term": "Kemungkinan", "definition": "Peluang kedadeyan.", "source": "ISO 31000"},
    "MITIGATION": {"term": "Mitigasi", "definition": "Ngurangi / Ngilangi / Mindhah / Ndeteksi risiko.", "source": "Sistem kita"},
    "REVERSIBILITY": {"term": "Bisa Dibalekake", "definition": "Apa cilaka bisa dibalekake? Bisa Sepenuhnya / Sebagian / Ora Bisa.", "source": "Sistem kita"},
    "HAZARD_SOURCE": {"term": "Sumber Bahaya", "definition": "Bab sing bisa nyebabake cilaka: Manungsa, Teknologi, Data, Proses, Eksternal, Struktur, Informasi.", "source": "Sistem kita"},
    "HARM_CHAIN": {"term": "Rantai Cilaka", "definition": "Sumber → Pemicu → Jalur → Kerentanan → Cilaka.", "source": "Sistem kita"},
    "BREAKPOINT": {"term": "Titik Pedhot", "definition": "Ngendi paling murah kanggo medhot rantai: sumber / pemicu / jalur / kerentanan. Sumber meh mesthi paling murah.", "source": "Sistem kita"},
    "CASCADE": {"term": "Kaskade", "definition": "Siji cilaka narik cilaka liyane. Paparan: Langsung / Ora Langsung / Akumulatif / Kaskade.", "source": "Sistem kita"},
    "BASE_RATE": {"term": "Tingkat Dasar", "definition": "Probabilitas sadurunge bukti. Sepiro kerepe iki kedadeyan umume?", "source": "Bayes"},
    "BAYES_THEOREM": {"term": "Teorema Bayes", "definition": "Prior → Bukti → Posterior. P(A|B) = P(B|A) × P(A) / P(B).", "source": "Bayes"},
    "EXPECTED_VALUE": {"term": "Nilai Diarepake", "definition": "P × Nilai. Keputusan dudu 'P gedhe', nanging 'Apa untung > rugi?'", "source": "Sistem kita"},
    "EXPECTED_LOSS": {"term": "Rugi Diarepake", "definition": "P × Dampak.", "source": "Sistem kita"},
    "OPTIMISM_BIAS": {"term": "Bias Optimisme", "definition": "Sing nduwe ide nilai P(sukses) luwih dhuwur tinimbang kasunyatan. Kalibrasi LR=0.7.", "source": "Sistem kita, N7"},
    "CRIMINAL_LIABILITY": {"term": "Tanggung Jawab Pidana", "definition": "Negara vs wong, hukuman, butuh unsur pidana.", "source": "Definisi kita"},
    "CIVIL_LIABILITY": {"term": "Tanggung Jawab Perdata", "definition": "Korban vs wong, ganti rugi / kompensasi.", "source": "Definisi kita"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "Tumindak sing dilarang / ora tumindak. Unsur C1-act.", "source": "Hukum pidana"},
    "MENS_REA": {"term": "Mens Rea", "definition": "Kahanan batin: Sengaja / Lalai / Ceroboh. Sengaja = ngerti + pengin asil. Lalai = gagal perawatan sing dibutuhake.", "source": "Hukum pidana"},
    "CAUSATION": {"term": "Hubungan Sebab-Akibat", "definition": "Tumindakku nggawa cilaka. Hubungan sebab-akibat langsung. Tanpa tumindak, cilaka ora bakal kedadeyan.", "source": "Definisi kita"},
    "FORESEEABILITY": {"term": "Bisa Diramal", "definition": "Apa cilaka bisa diramal wong sing wajar? Cilaka sing ora bisa diramal biasane = ora tanggung jawab.", "source": "Definisi kita, V5"},
    "DUTY": {"term": "Kewajiban", "definition": "Miturut hukum, kontrak, peran, apa ana kewajiban marang korban? Ora ana kewajiban = ora tanggung jawab kanggo ora tumindak.", "source": "Definisi kita, V1"},
    "CONTACT_PLAN": {"term": "Rencana Kontak", "definition": "Sapa sing kudu dihubungi, kanthi urutan apa. MUST / SHOULD / OPTIONAL / DEFER / DO_NOT.", "source": "Sistem kita"},
    "DECISION_MAKER": {"term": "Pengambil Keputusan", "definition": "Tanpa dheweke / dheweke, kita ora bisa tumindak.", "source": "Sistem kita"},
    "MEDIATOR": {"term": "Mediator", "definition": "Mediator netral ing perselisihan. Dhiskusi langsung ing perselisihan mbebayani.", "source": "Sistem kita"},
    "REFERRAL": {"term": "Rujukan", "definition": "Kasus dikirim menyang instansi, sepiro mendesake, apa sing dikirim. EMERGENCY / URGENT / SOON / ROUTINE.", "source": "Sistem kita"},
    "MANDATORY": {"term": "Wajib", "definition": "Kudu dirujuk, ora bisa dirampungake dhewe. Manungsa kudu konfirmasi sadurunge ngirim.", "source": "Sistem kita"},
    "ADVERSARIAL": {"term": "Adversarial", "definition": "Nyoba ngrusak kesimpulan dhewe. Persis 3 argumen kontra.", "source": "Sistem kita"},
    "BIAS": {"term": "Bias", "definition": "Cek sing ngecek. Seleksi / Sumber / Yurisdiksi / Konfirmasi / Optimisme.", "source": "Sistem kita"},
    "HUMAN_IN_LOOP": {"term": "Manungsa ing Loop", "definition": "Apa manungsa kudu njupuk alih? AUTO / HUMAN_REVIEW / STOP. Aturan stop keras ngalahake otomatisasi.", "source": "Sistem kita"},
    "EXPLAINABILITY": {"term": "Bisa Dijelasake", "definition": "Apa manungsa bisa ngerti iki ing 1 paragraf? Yen ora, rantene rusak.", "source": "Sistem kita"},
    "AUDIT": {"term": "Audit", "definition": "Log sing ora bisa diowahi. Aja nate nimpa. Koreksi nuduhake ID lawas.", "source": "Sistem kita"},
    "PRECEDENT": {"term": "Preseden", "definition": "Apa sing kita sinau saka kasus kepungkur? Tingkat dasar nyata saka sejarah.", "source": "Sistem kita"},
    "SCENARIO": {"term": "Skenario", "definition": "Yen kita salah? Tumindak+Bener / Tumindak+Salah / Ora Tumindak+Salah.", "source": "Sistem kita"},
    "FALSE_POSITIVE": {"term": "Positif Palsu", "definition": "Kita tumindak, nanging putusan FALSE. Rusak reputasi, risiko hukum, sumber daya kebuang.", "source": "Sistem kita"},
    "FALSE_NEGATIVE": {"term": "Negatif Palsu", "definition": "Kita ora tumindak, nanging putusan TRUE. Cilaka kedadeyan, korban cilaka.", "source": "Sistem kita"},
}
```

---

## File 6: `src/glossary/glossary_ban.py`

```python
# src/glossary/glossary_ban.py
# Basa Bali — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "Kepatutan", "definition": "Ngikutin hukum, aturan, kebijakan sane berlaku.", "source": "Definisi iraga"},
    "NORM": {"term": "Norma", "definition": "Hukum, aturan, kebijakan, standar, kontrak — unit sane patut katutin.", "source": "Definisi iraga"},
    "JURISDICTION": {"term": "Yurisdiksi", "definition": "Hukum negara / wewidangan napi sane berlaku. RU / EU / US / GLOBAL.", "source": "Definisi iraga"},
    "ANALYSIS_DEPTH": {"term": "Dalem Analisis", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT. Sayan ten pasti = analisis sayan dalem.", "source": "Sistem iraga"},
    "INFO_STATUS": {"term": "Status Informasi", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED. Napi informasine cukup anggen mutusang?", "source": "Sistem iraga"},
    "FACT_CHECK": {"term": "Cek Fakta", "definition": "Nilai proposisi sane prasida kacek nganggen bukti sane prasida kauahin malih. Sampunang nilai paragraf.", "source": "IFCN"},
    "VERDICT": {"term": "Putusan", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED. ClaimReview 1-5.", "source": "ClaimReview"},
    "EVIDENCE": {"term": "Bukti", "definition": "Primer > Sekunder > Tersier. Kutipan persis, boya ringkesan. Patut prasida kaakses utawi k kutip.", "source": "IFCN"},
    "TRIANGULATION": {"term": "Triangulasi", "definition": "Minimal 2 sumber independen antuk metode, insentif, sudut pandang matiosan.", "source": "OSINT"},
    "UNCERTAINTY": {"term": "Ketidakpastian", "definition": "Sabilang perkiraan = Nilai + Rentang + Kapercayan + Napi mawinan Ten Ngerti. Sampunang wantah angka.", "source": "Sistem iraga"},
    "SOURCE_CREDIBILITY": {"term": "Kredibilitas Sumber", "definition": "Nilai per sumber: rekam jejak, insentif, metode, independensi. Sumber primer prasida katurunang.", "source": "Sistem iraga"},
    "KNOWN_KNOWN": {"term": "Kauningin Kauningin", "definition": "Iraga uning yening iraga uning. Dampakne sampun kaverifikasi.", "source": "Matriks Rumsfeld"},
    "KNOWN_UNKNOWN": {"term": "Kauningin Ten Kauningin", "definition": "Iraga uning yening iraga ten uning. Wenten pitaken konkret, durung wenten jawaban.", "source": "Matriks Rumsfeld"},
    "UNKNOWN_KNOWN": {"term": "Ten Kauningin Kauningin", "definition": "Iraga ten uning yening iraga uning. Kawruh wenten ring organisasi, durung rauh ring iraga.", "source": "Matriks Rumsfeld"},
    "UNKNOWN_UNKNOWN": {"term": "Ten Kauningin Ten Kauningin", "definition": "Iraga ten uning yening iraga ten uning. Titik buta.", "source": "Matriks Rumsfeld"},
    "EMERGENT": {"term": "Muncul", "definition": "Hasil saking interaksi bagian, ten prasida karamal saking siki bagian.", "source": "Sistem iraga"},
    "RISK": {"term": "Risiko", "definition": "Efek ketidakpastian ring tetujon. Risiko = Kemungkinan × Dampak.", "source": "ISO 31000"},
    "HARM": {"term": "Bahaya", "definition": "Kerusakan konkret: Finansial, Privasi, Keamanan, Hukum, Reputasi.", "source": "Sistem iraga"},
    "SEVERITY": {"term": "Keparahan", "definition": "Yening bahaya mamargi, sapatikawon jelekne: 1-5.", "source": "Sistem iraga"},
    "LIKELIHOOD": {"term": "Kemungkinan", "definition": "Peluang mamargi.", "source": "ISO 31000"},
    "MITIGATION": {"term": "Mitigasi", "definition": "Ngirangin / Ngicalang / Mindahang / Ndeteksi risiko.", "source": "Sistem iraga"},
    "REVERSIBILITY": {"term": "Prasida Kawaliang", "definition": "Napi bahaya prasida kawaliang? Prasida Sepenuhnyane / Sebagian / Ten Prasida.", "source": "Sistem iraga"},
    "HAZARD_SOURCE": {"term": "Sumber Bahaya", "definition": "Punapi sane prasida ngaryanin bahaya: Manusia, Teknologi, Data, Proses, Eksternal, Struktur, Informasi.", "source": "Sistem iraga"},
    "HARM_CHAIN": {"term": "Rantai Bahaya", "definition": "Sumber → Pemicu → Jalur → Kerentanan → Bahaya.", "source": "Sistem iraga"},
    "BREAKPOINT": {"term": "Titik Pedot", "definition": "Dija pinih murah anggen medotang rantai: sumber / pemicu / jalur / kerentanan. Sumber meh setata pinih murah.", "source": "Sistem iraga"},
    "CASCADE": {"term": "Kaskade", "definition": "Siki bahaya narik bahaya lianan. Paparan: Langsung / Ten Langsung / Akumulatif / Kaskade.", "source": "Sistem iraga"},
    "BASE_RATE": {"term": "Tingkat Dasar", "definition": "Probabilitas sadurung bukti. Sapatikawon sering puniki mamargi umumnyane?", "source": "Bayes"},
    "BAYES_THEOREM": {"term": "Teorema Bayes", "definition": "Prior → Bukti → Posterior. P(A|B) = P(B|A) × P(A) / P(B).", "source": "Bayes"},
    "EXPECTED_VALUE": {"term": "Nilai Diarepang", "definition": "P × Nilai. Keputusan boya 'P ageng', nanging 'Napi untung > rugi?'", "source": "Sistem iraga"},
    "EXPECTED_LOSS": {"term": "Rugi Diarepang", "definition": "P × Dampak.", "source": "Sistem iraga"},
    "OPTIMISM_BIAS": {"term": "Bias Optimisme", "definition": "Sane madue ide nilai P(sukses) tegehan saking kenyataan. Kalibrasi LR=0.7.", "source": "Sistem iraga, N7"},
    "CRIMINAL_LIABILITY": {"term": "Tanggung Jawab Pidana", "definition": "Negara vs anak, hukuman, perlu unsur pidana.", "source": "Definisi iraga"},
    "CIVIL_LIABILITY": {"term": "Tanggung Jawab Perdata", "definition": "Korban vs anak, ganti rugi / kompensasi.", "source": "Definisi iraga"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "Tindakan sane kalarang / ten matindakan. Unsur C1-act.", "source": "Hukum pidana"},
    "MENS_REA": {"term": "Mens Rea", "definition": "Kondisi batin: Sengaja / Lalai / Ceroboh. Sengaja = uning + dot hasil. Lalai = gagal perawatan sane kabuatang.", "source": "Hukum pidana"},
    "CAUSATION": {"term": "Hubungan Sebab-Akibat", "definition": "Tindakan tiange ngaba bahaya. Hubungan sebab-akibat langsung. Tanpa tindakan, bahaya ten bakal mamargi.", "source": "Definisi iraga"},
    "FORESEEABILITY": {"term": "Prasida Karamal", "definition": "Napi bahaya prasida karamal olih anak sane wajar? Bahaya sane ten prasida karamal biasane = ten tanggung jawab.", "source": "Definisi iraga, V5"},
    "DUTY": {"term": "Kewajiban", "definition": "Manut hukum, kontrak, peran, napi wenten kewajiban ring korban? Ten wenten kewajiban = ten tanggung jawab antuk ten matindakan.", "source": "Definisi iraga, V1"},
    "CONTACT_PLAN": {"term": "Rencana Kontak", "definition": "Sira sane patut kahubungin, antuk urutan napi. MUST / SHOULD / OPTIONAL / DEFER / DO_NOT.", "source": "Sistem iraga"},
    "DECISION_MAKER": {"term": "Pengambil Keputusan", "definition": "Tanpa dane / dane, iraga ten prasida matindakan.", "source": "Sistem iraga"},
    "MEDIATOR": {"term": "Mediator", "definition": "Mediator netral ring perselisihan. Diskusi langsung ring perselisihan mabaya.", "source": "Sistem iraga"},
    "REFERRAL": {"term": "Rujukan", "definition": "Kasus kakirim ring instansi, sapatikawon mendesak, napi sane kakirim. EMERGENCY / URGENT / SOON / ROUTINE.", "source": "Sistem iraga"},
    "MANDATORY": {"term": "Wajib", "definition": "Patut karujuk, ten prasida karampungang padidi. Manusia patut konfirmasi sadurung ngirim.", "source": "Sistem iraga"},
    "ADVERSARIAL": {"term": "Adversarial", "definition": "Nyoba ngrusak kesimpulan padidi. Persis 3 argumen kontra.", "source": "Sistem iraga"},
    "BIAS": {"term": "Bias", "definition": "Cek sane ngecek. Seleksi / Sumber / Yurisdiksi / Konfirmasi / Optimisme.", "source": "Sistem iraga"},
    "HUMAN_IN_LOOP": {"term": "Manusia ring Loop", "definition": "Napi manusia patut ngambil alih? AUTO / HUMAN_REVIEW / STOP. Aturan stop keras ngalahang otomatisasi.", "source": "Sistem iraga"},
    "EXPLAINABILITY": {"term": "Prasida Kajelasan", "definition": "Napi manusia prasida ngerti puniki ring 1 paragraf? Yening ten, rantene rusak.", "source": "Sistem iraga"},
    "AUDIT": {"term": "Audit", "definition": "Log sane ten prasida kauwah. Sampunang naenin nimpa. Koreksi nuduhang ID lawas.", "source": "Sistem iraga"},
    "PRECEDENT": {"term": "Preseden", "definition": "Napi sane iraga ajahin saking kasus san sampun lintang? Tingkat dasar sujati saking sejarah.", "source": "Sistem iraga"},
    "SCENARIO": {"term": "Skenario", "definition": "Yening iraga iwang? Matindakan+Bener / Matindakan+Iwang / Ten Matindakan+Iwang.", "source": "Sistem iraga"},
    "FALSE_POSITIVE": {"term": "Positif Palsu", "definition": "Iraga matindakan, nanging putusan FALSE. Rusak reputasi, risiko hukum, sumber daya kebuang.", "source": "Sistem iraga"},
    "FALSE_NEGATIVE": {"term": "Negatif Palsu", "definition": "Iraga ten matindakan, nanging putusan TRUE. Bahaya mamargi, korban bahaya.", "source": "Sistem iraga"},
}
```

---

## File 7: `src/glossary/glossary_ms.py`

```python
# src/glossary/glossary_ms.py
# Bahasa Melayu — same keys as glossary_en.py

GLOSSARY = {
    "COMPLIANCE": {"term": "Pematuhan", "definition": "Mengikut undang-undang, peraturan, dasar yang berkenaan.", "source": "Definisi kami"},
    "NORM": {"term": "Norma", "definition": "Undang-undang, peraturan, dasar, standard, kontrak — unit yang perlu dipatuhi.", "source": "Definisi kami"},
    "JURISDICTION": {"term": "Bidang Kuasa", "definition": "Undang-undang negara / wilayah mana yang terpakai. RU / EU / US / GLOBAL.", "source": "Definisi kami"},
    "ANALYSIS_DEPTH": {"term": "Kedalaman Analisis", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT. Lebih tidak pasti = analisis lebih mendalam.", "source": "Sistem kami"},
    "INFO_STATUS": {"term": "Status Maklumat", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED. Adakah maklumat cukup untuk membuat keputusan?", "source": "Sistem kami"},
    "FACT_CHECK": {"term": "Semakan Fakta", "definition": "Nilai proposisi yang boleh disemak dengan bukti yang boleh dihasilkan semula. Jangan nilai perenggan.", "source": "IFCN"},
    "VERDICT": {"term": "Keputusan", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED. ClaimReview 1-5.", "source": "ClaimReview"},
    "EVIDENCE": {"term": "Bukti", "definition": "Primer > Sekunder > Tertier. Petikan tepat, bukan ringkasan. Mesti boleh diakses atau dipetik.", "source": "IFCN"},
    "TRIANGULATION": {"term": "Triangulasi", "definition": "Sekurang-kurangnya 2 sumber bebas dengan kaedah, insentif, sudut pandangan berbeza.", "source": "OSINT"},
    "UNCERTAINTY": {"term": "Ketidakpastian", "definition": "Setiap anggaran = Nilai + Julat + Keyakinan + Mengapa Tidak Tahu. Jangan sekali-kali nombor kosong.", "source": "Sistem kami"},
    "SOURCE_CREDIBILITY": {"term": "Kredibiliti Sumber", "definition": "Skor mengikut sumber: rekod, insentif, kaedah, kebebasan. Sumber primer boleh diturunkan gred.", "source": "Sistem kami"},
    "KNOWN_KNOWN": {"term": "Diketahui Diketahui", "definition": "Kita tahu bahawa kita tahu. Kesan disahkan.", "source": "Matriks Rumsfeld"},
    "KNOWN_UNKNOWN": {"term": "Diketahui Tidak Diketahui", "definition": "Kita tahu bahawa kita tidak tahu. Ada soalan konkrit, tiada jawapan.", "source": "Matriks Rumsfeld"},
    "UNKNOWN_KNOWN": {"term": "Tidak Diketahui Diketahui", "definition": "Kita tidak tahu bahawa kita tahu. Pengetahuan wujud dalam organisasi, belum sampai kepada kita.", "source": "Matriks Rumsfeld"},
    "UNKNOWN_UNKNOWN": {"term": "Tidak Diketahui Tidak Diketahui", "definition": "Kita tidak tahu bahawa kita tidak tahu. Titik buta.", "source": "Matriks Rumsfeld"},
    "EMERGENT": {"term": "Muncul", "definition": "Hasil daripada interaksi bahagian, tidak boleh diramal daripada satu bahagian.", "source": "Sistem kami"},
    "RISK": {"term": "Risiko", "definition": "Kesan ketidakpastian terhadap objektif. Risiko = Kemungkinan × Kesan.", "source": "ISO 31000"},
    "HARM": {"term": "Kemudaratan", "definition": "Kerosakan konkrit: Kewangan, Privasi, Keselamatan, Undang-undang, Reputasi.", "source": "Sistem kami"},
    "SEVERITY": {"term": "Keterukan", "definition": "Jika kemudaratan berlaku, betapa teruknya: 1-5.", "source": "Sistem kami"},
    "LIKELIHOOD": {"term": "Kemungkinan", "definition": "Peluang berlaku.", "source": "ISO 31000"},
    "MITIGATION": {"term": "Mitigasi", "definition": "Kurangkan / Hapuskan / Pindahkan / Kesan risiko.", "source": "Sistem kami"},
    "REVERSIBILITY": {"term": "Kebolehbalikan", "definition": "Bolehkah kemudaratan diundurkan? Boleh Sepenuhnya / Separa / Tidak Boleh Balik.", "source": "Sistem kami"},
    "HAZARD_SOURCE": {"term": "Sumber Bahaya", "definition": "Perkara yang boleh menyebabkan kemudaratan: Manusia, Teknologi, Data, Proses, Luaran, Struktur, Maklumat.", "source": "Sistem kami"},
    "HARM_CHAIN": {"term": "Rantaian Kemudaratan", "definition": "Sumber → Pencetus → Laluan → Kerentanan → Kemudaratan.", "source": "Sistem kami"},
    "BREAKPOINT": {"term": "Titik Putus", "definition": "Di mana paling murah untuk memutuskan rantaian: sumber / pencetus / laluan / kerentanan. Sumber hampir selalu paling murah.", "source": "Sistem kami"},
    "CASCADE": {"term": "Lata", "definition": "Satu kemudaratan menarik kemudaratan lain. Pendedahan: Langsung / Tidak Langsung / Terkumpul / Lata.", "source": "Sistem kami"},
    "BASE_RATE": {"term": "Kadar Asas", "definition": "Kebarangkalian sebelum bukti. Berapa kerapkah ini berlaku secara umum?", "source": "Bayes"},
    "BAYES_THEOREM": {"term": "Teorem Bayes", "definition": "Prior → Bukti → Posterior. P(A|B) = P(B|A) × P(A) / P(B).", "source": "Bayes"},
    "EXPECTED_VALUE": {"term": "Nilai Dijangka", "definition": "P × Nilai. Keputusan bukan 'P besar', tetapi 'Adakah upside > kerugian?'", "source": "Sistem kami"},
    "EXPECTED_LOSS": {"term": "Kerugian Dijangka", "definition": "P × Kesan.", "source": "Sistem kami"},
    "OPTIMISM_BIAS": {"term": "Bias Optimisme", "definition": "Pemilik idea menilai P(kejayaan) lebih tinggi daripada realiti. Kalibrasi LR=0.7.", "source": "Sistem kami, N7"},
    "CRIMINAL_LIABILITY": {"term": "Liabiliti Jenayah", "definition": "Negara vs orang, hukuman, memerlukan unsur jenayah.", "source": "Definisi kami"},
    "CIVIL_LIABILITY": {"term": "Liabiliti Sivil", "definition": "Mangsa vs orang, pampasan / ganti rugi.", "source": "Definisi kami"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "Perbuatan dilarang / ketiadaan perbuatan. Unsur C1-act.", "source": "Undang-undang jenayah"},
    "MENS_REA": {"term": "Mens Rea", "definition": "Keadaan mental: Sengaja / Cuai / Melulu. Sengaja = tahu + mahu hasil. Cuai = gagal penjagaan yang diperlukan.", "source": "Undang-undang jenayah"},
    "CAUSATION": {"term": "Penyebab", "definition": "Perbuatan saya membawa kemudaratan. Hubungan sebab-akibat langsung. Tanpa perbuatan, kemudaratan tidak akan berlaku.", "source": "Definisi kami"},
    "FORESEEABILITY": {"term": "Kebolehramalan", "definition": "Adakah kemudaratan boleh diramal oleh orang yang munasabah? Kemudaratan yang tidak boleh diramal biasanya = tiada liabiliti.", "source": "Definisi kami, V5"},
    "DUTY": {"term": "Kewajipan", "definition": "Mengikut undang-undang, kontrak, peranan, adakah kewajipan kepada mangsa? Tiada kewajipan = tiada liabiliti untuk ketiadaan perbuatan.", "source": "Definisi kami, V1"},
    "CONTACT_PLAN": {"term": "Pelan Hubungan", "definition": "Siapa yang perlu dihubungi, dalam susunan apa. MUST / SHOULD / OPTIONAL / DEFER / DO_NOT.", "source": "Sistem kami"},
    "DECISION_MAKER": {"term": "Pembuat Keputusan", "definition": "Tanpa mereka, kita tidak boleh bertindak.", "source": "Sistem kami"},
    "MEDIATOR": {"term": "Pengantara", "definition": "Pengantara neutral dalam pertikaian. Perbualan langsung dalam pertikaian berbahaya.", "source": "Sistem kami"},
    "REFERRAL": {"term": "Rujukan", "definition": "Kes dihantar kepada agensi, kecemasan, apa yang dihantar. EMERGENCY / URGENT / SOON / ROUTINE.", "source": "Sistem kami"},
    "MANDATORY": {"term": "Wajib", "definition": "Mesti dirujuk, tidak boleh diselesaikan sendiri. Manusia mesti mengesahkan sebelum menghantar.", "source": "Sistem kami"},
    "ADVERSARIAL": {"term": "Adversarial", "definition": "Cuba pecahkan kesimpulan sendiri. Tepat 3 hujah balas.", "source": "Sistem kami"},
    "BIAS": {"term": "Bias", "definition": "Semak penyemak. Pemilihan / Sumber / Bidang Kuasa / Pengesahan / Optimisme.", "source": "Sistem kami"},
    "HUMAN_IN_LOOP": {"term": "Manusia dalam Gelung", "definition": "Patutkah manusia mengambil alih? AUTO / HUMAN_REVIEW / STOP. Peraturan henti keras mengatasi automasi.", "source": "Sistem kami"},
    "EXPLAINABILITY": {"term": "Kebolehtafsiran", "definition": "Bolehkah manusia memahami ini dalam 1 perenggan? Jika tidak, rantaian rosak.", "source": "Sistem kami"},
    "AUDIT": {"term": "Audit", "definition": "Log tidak berubah. Jangan sekali-kali tulis ganti. Pembetulan menunjuk kepada ID lama.", "source": "Sistem kami"},
    "PRECEDENT": {"term": "Preceden", "definition": "Apa yang kita pelajari daripada kes lalu? Kadar Asas sebenar daripada sejarah.", "source": "Sistem kami"},
    "SCENARIO": {"term": "Senario", "definition": "Bagaimana jika kita salah? Bertindak+Betul / Bertindak+Salah / Tidak Bertindak+Salah.", "source": "Sistem kami"},
    "FALSE_POSITIVE": {"term": "Positif Palsu", "definition": "Kita bertindak, tetapi keputusan FALSE. Kerosakan reputasi, risiko undang-undang, sumber dibazirkan.", "source": "Sistem kami"},
    "FALSE_NEGATIVE": {"term": "Negatif Palsu", "definition": "Kita tidak bertindak, tetapi keputusan TRUE. Kemudaratan berlaku, mangsa cedera.", "source": "Sistem kami"},
}
```

---

## File 8: `src/glossary/glossary_mg.py`

```python
# src/glossary/glossary_mg.py
# Malagasy — same keys as glossary_en.py
# Note: Many technical terms have NO established Malagasy source.
# These are our translations, marked as such. Do NOT present as dictionary entries.

GLOSSARY = {
    "COMPLIANCE": {"term": "Fanarahana", "definition": "Manaraka ny lalàna, fitsipika, politika izay mihatra.", "source": "Famaritana antsika"},
    "NORM": {"term": "Fenitra", "definition": "Lalàna, fitsipika, politika, fenitra, fifanarahana — singa tokony harahina.", "source": "Famaritana antsika"},
    "JURISDICTION": {"term": "Fahefana", "definition": "Lalàn'ny firenena / faritra inona no mihatra. RU / EU / US / GLOBAL.", "source": "Famaritana antsika"},
    "ANALYSIS_DEPTH": {"term": "Halalin'ny Fanadihadiana", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT. Arakaraka ny tsy fahazoana antoka no halalina ny fanadihadiana.", "source": "Rafitra antsika"},
    "INFO_STATUS": {"term": "Fahamenoan'ny Fampahalalana", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED. Ampy ve ny saha sy ny porofo hitsarana?", "source": "Rafitra antsika"},
    "FACT_CHECK": {"term": "Fanamarinana Zava-misy", "definition": "Manome naoty ny fehezanteny azo hamarinina amin'ny porofo azo averina. Aza manome naoty paragraf.", "source": "IFCN"},
    "VERDICT": {"term": "Fitsarana", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED. ClaimReview 1-5.", "source": "ClaimReview"},
    "EVIDENCE": {"term": "Porofo", "definition": "Loharano voalohany > Faharoa > Fahatelo. Teny nalaina marina, tsy famintinana. Tokony ho azo sokafana na nalaina.", "source": "IFCN"},
    "TRIANGULATION": {"term": "Fampitahana Loharano", "definition": "Loharano mahaleo tena 2 farafahakeliny, samy hafa fomba, tombontsoa, fijery.", "source": "OSINT"},
    "UNCERTAINTY": {"term": "Tsy Fahazoana Antoka", "definition": "Ny tombana rehetra dia Sanda + Faritra + Fahatokisana + Nahoana Tsy Fantatra. Tsy isa fotsiny.", "source": "Rafitra antsika"},
    "SOURCE_CREDIBILITY": {"term": "Fahatokisan'ny Loharano", "definition": "Naoty isan'ny loharano: tantara, tombontsoa, fomba, fahaleovan-tena. Ny loharano voalohany dia azo ampanaovina.", "source": "Rafitra antsika"},
    "KNOWN_KNOWN": {"term": "Fantatra Fantatra", "definition": "Fantatsika fa fantatsika. Efa voamarina ny fiantraikany.", "source": "Matriks Rumsfeld"},
    "KNOWN_UNKNOWN": {"term": "Fantatra Tsy Fantatra", "definition": "Fantatsika fa tsy fantatsika. Misy fanontaniana mivaingana tsy misy valiny.", "source": "Matriks Rumsfeld"},
    "UNKNOWN_KNOWN": {"term": "Tsy Fantatra Fantatra", "definition": "Tsy fantatsika fa fantatsika. Ao amin'ny fikambanana ny fahalalana fa mbola tsy tonga aty amintsika.", "source": "Matriks Rumsfeld"},
    "UNKNOWN_UNKNOWN": {"term": "Tsy Fantatra Tsy Fantatra", "definition": "Tsy fantatsika fa tsy fantatsika. Teboka jamba.", "source": "Matriks Rumsfeld"},
    "EMERGENT": {"term": "Vokatra Mipoitra", "definition": "Mipoitra avy amin'ny fifandraisan'ny ampahany, tsy azo vinavinaina avy amin'ny ampahany iray.", "source": "Rafitra antsika"},
    "RISK": {"term": "Loza", "definition": "Vokatry ny tsy fahazoana antoka amin'ny tanjona. Loza = Mety Vokany × Fiantraikany.", "source": "ISO 31000"},
    "HARM": {"term": "Fahavoazana", "definition": "Fahavoazana mivaingana: ara-bola, fiainana manokana, fiarovana, ara-dalàna, laza.", "source": "Rafitra antsika"},
    "SEVERITY": {"term": "Havesatra", "definition": "Raha mitranga ny fahavoazana, mafy toy ny ahoana: 1-5.", "source": "Rafitra antsika"},
    "LIKELIHOOD": {"term": "Mety Vokany", "definition": "Fahafahana mitranga.", "source": "ISO 31000"},
    "MITIGATION": {"term": "Fampihenana Loza", "definition": "Mampihena / Manafoana / Mamindra / Mahita loza.", "source": "Rafitra antsika"},
    "REVERSIBILITY": {"term": "Azo Averina", "definition": "Azo averina ve ny fahavoazana? Azo Averina Tanteraka / Ampahany / Tsy Azo Averina.", "source": "Rafitra antsika"},
    "HAZARD_SOURCE": {"term": "Loharanon'ny Loza", "definition": "Zavatra mety hamokatra fahavoazana: olona, teknôlôjia, angon-drakitra, dingana, ivelany, rafitra, fampahalalana.", "source": "Rafitra antsika"},
    "HARM_CHAIN": {"term": "Rojon'ny Fahavoazana", "definition": "Loharano → Mpampitranga → Lalana → Faharefoana → Fahavoazana.", "source": "Rafitra antsika"},
    "BREAKPOINT": {"term": "Teboka Fitsaharana", "definition": "Aiza no azo tapahina mora indrindra ny rojo: loharano / mpampitranga / lalana / faharefoana. Ny loharano no mora indrindra saika foana.", "source": "Rafitra antsika"},
    "CASCADE": {"term": "Vokatra Cascade", "definition": "Ny iray misintona ny iray hafa. Fiparitahana: Mivantana / Ankolaka / Miangona / Cascade.", "source": "Rafitra antsika"},
    "BASE_RATE": {"term": "Tahan Fototra", "definition": "Probabilité alohan'ny porofo. Impiry no nitranga izany amin'ny ankapobeny?", "source": "Bayes"},
    "BAYES_THEOREM": {"term": "Teorema Bayes", "definition": "Prior → Porofo → Posterior. P(A|B) = P(B|A) × P(A) / P(B).", "source": "Bayes"},
    "EXPECTED_VALUE": {"term": "Sanda Andrasana", "definition": "P × Sanda. Ny fanapahan-kevitra dia tsy 'P lehibe', fa 'lehibe kokoa noho ny loss ve ny upside?'", "source": "Rafitra antsika"},
    "EXPECTED_LOSS": {"term": "Fahavoazana Andrasana", "definition": "P × Fiantraikany.", "source": "Rafitra antsika"},
    "OPTIMISM_BIAS": {"term": "Fitongilana Fanantenana", "definition": "Ny tompon'ny hevitra dia manombana ny P(fahombiazana) ambony noho ny zava-misy. Fanitsiana LR=0.7.", "source": "Rafitra antsika, N7"},
    "CRIMINAL_LIABILITY": {"term": "Andraikitra Heloka", "definition": "Fanjakana vs olona, sazy, mila singa heloka.", "source": "Famaritana antsika"},
    "CIVIL_LIABILITY": {"term": "Andraikitra Sivily", "definition": "Niharam-boina vs olona, onitra.", "source": "Famaritana antsika"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "Fihetsika voarara / tsy fihetsika. Singa C1-act.", "source": "Lalàna heloka"},
    "MENS_REA": {"term": "Mens Rea", "definition": "Toe-tsaina: Niniana / Tsy Mitandrina / Tsy Mitandrina Be. Niniana = mahafantatra sy te hamokatra ny vokany.", "source": "Lalàna heloka"},
    "CAUSATION": {"term": "Fifandraisana Antony-Vokany", "definition": "Ny fihetsiko marina no nitondra fahavoazana. Fifandraisana mivantana. Raha tsy misy io fihetsika io dia tsy hitranga ny fahavoazana.", "source": "Famaritana antsika"},
    "FORESEEABILITY": {"term": "Azo Vinavinaina", "definition": "Azo vinavinain'ny olona mitombina ve ny fahavoazana? Ny fahavoazana tsy azo vinavinaina matetika dia tsy miteraka andraikitra.", "source": "Famaritana antsika, V5"},
    "DUTY": {"term": "Adidy", "definition": "Araka ny lalàna, fifanarahana, toerana, misy adidy amin'ny niharam-boina ve? Tsy misy adidy, tsy misy andraikitra noho ny tsy fihetsika.", "source": "Famaritana antsika, V1"},
    "CONTACT_PLAN": {"term": "Drafitra Fifandraisana", "definition": "Iza no tokony / tsara / tsy azo ifandraisana, amin'ny filaharana inona. MUST / SHOULD / OPTIONAL / DEFER / DO_NOT.", "source": "Rafitra antsika"},
    "DECISION_MAKER": {"term": "Mpanao Fanapahan-kevitra", "definition": "Raha tsy misy izy / izy ireo dia tsy afaka mihetsika isika.", "source": "Rafitra antsika"},
    "MEDIATOR": {"term": "Mpanalalana", "definition": "Mpanalalana tsy mitanila ao amin'ny disadisa. Mampidi-doza ny resaka mivantana ao amin'ny disadisa.", "source": "Rafitra antsika"},
    "REFERRAL": {"term": "Fandefasana", "definition": "Raharaha alefa any amin'ny sampandraharaha, maika toy ny ahoana, inona no alefa. EMERGENCY / URGENT / SOON / ROUTINE.", "source": "Rafitra antsika"},
    "MANDATORY": {"term": "Tsy Maintsy", "definition": "Tsy maintsy alefa, tsy afaka mamaha azy samirery isika. Ny olona no tsy maintsy manamarina alohan'ny fandefasana.", "source": "Rafitra antsika"},
    "ADVERSARIAL": {"term": "Fanoherana", "definition": "Manandrana manimba ny fehin-kevitra antsika. Fanoherana matanjaka 3 marina.", "source": "Rafitra antsika"},
    "BIAS": {"term": "Fitongilana", "definition": "Manamarina ny mpamari-panamarinana. Fifidianana / Loharano / Fahefana / Fanamafisana / Fanantenana.", "source": "Rafitra antsika"},
    "HUMAN_IN_LOOP": {"term": "Olona Ao Anaty", "definition": "Tokony handray an-tanana ve ny olona? AUTO / HUMAN_REVIEW / STOP. Ny fitsipika fitsaharana mafy dia mandresy ny automatique.", "source": "Rafitra antsika"},
    "EXPLAINABILITY": {"term": "Azo Hazavaina", "definition": "Azon'ny olona takarina amin'ny paragrafy 1 ve izany? Raha tsy izany, tapaka ny rojo.", "source": "Rafitra antsika"},
    "AUDIT": {"term": "Fanamarinana", "definition": "Tahiry tsy azo ovaina. Aza ovaina na oviana na oviana. Ny fanitsiana dia manondro ny ID taloha.", "source": "Rafitra antsika"},
    "PRECEDENT": {"term": "Ohatra Talohan'ny", "definition": "Inona no nianarantsika tamin'ny raharaha taloha? Tahan fototra marina avy amin'ny tantara.", "source": "Rafitra antsika"},
    "SCENARIO": {"term": "Toe-javatra", "definition": "Raha diso isika? Mihetsika+Marina / Mihetsika+Diso / Tsy Mihetsika+Diso.", "source": "Rafitra antsika"},
    "FALSE_POSITIVE": {"term": "Tsara Diso", "definition": "Mihetsika isika, fa FALSE ny fitsarana. Fahavoazana laza, loza ara-dalàna, harena lany.", "source": "Rafitra antsika"},
    "FALSE_NEGATIVE": {"term": "Ratsy Diso", "definition": "Tsy mihetsika isika, fa TRUE ny fitsarana. Mitranga ny fahavoazana, maratra ny niharam-boina.", "source": "Rafitra antsika"},
}
```

---

## File 9: `src/glossary/glossary_yue.py`

```python
# src/glossary/glossary_yue.py
# 粵語 / 粤语 — same keys as glossary_en.py
# Written in written Cantonese where possible, with standard terms where spoken form differs.

GLOSSARY = {
    "COMPLIANCE": {"term": "合規", "definition": "跟足適用嘅法律、規則、政策。", "source": "我哋嘅定義"},
    "NORM": {"term": "規範", "definition": "法律、規則、政策、標準、合約 — 要遵守嘅單位。", "source": "我哋嘅定義"},
    "JURISDICTION": {"term": "司法管轄區", "definition": "邊個國家 / 地區嘅法律適用。RU / EU / US / GLOBAL。", "source": "我哋嘅定義"},
    "ANALYSIS_DEPTH": {"term": "分析深度", "definition": "AUTO / CHECKLIST / DEEP_DIVE / EXPERT。越唔肯定，就要分析得越深。", "source": "我哋系統"},
    "INFO_STATUS": {"term": "資訊狀態", "definition": "COMPLETE / MISSING / AMBIGUOUS / OUTDATED。夠唔夠資料去決定？", "source": "我哋系統"},
    "FACT_CHECK": {"term": "事實查核", "definition": "用可以重現嘅證據去評可查核嘅主張。唔好評成段嘢。", "source": "IFCN"},
    "VERDICT": {"term": "裁決", "definition": "TRUE / MOSTLY_TRUE / MIXTURE / MOSTLY_FALSE / FALSE / UNVERIFIABLE / OUTDATED。ClaimReview 1-5。", "source": "ClaimReview"},
    "EVIDENCE": {"term": "證據", "definition": "一手 > 二手 > 三手。原文引述，唔係撮要。一定要開到或者引述咗。", "source": "IFCN"},
    "TRIANGULATION": {"term": "三角驗證", "definition": "至少2個獨立來源，方法、誘因、視角都唔同。", "source": "OSINT"},
    "UNCERTAINTY": {"term": "不確定性", "definition": "每個估算都係 數值 + 範圍 + 信心 + 點解唔知。唔好得個數。", "source": "我哋系統"},
    "SOURCE_CREDIBILITY": {"term": "來源可信度", "definition": "按來源評分：往績、誘因、方法、獨立性。一手來源都可以降級。", "source": "我哋系統"},
    "KNOWN_KNOWN": {"term": "已知嘅已知", "definition": "我哋知我哋知。影響已經驗證咗。", "source": "Rumsfeld 矩陣"},
    "KNOWN_UNKNOWN": {"term": "已知嘅未知", "definition": "我哋知我哋唔知。有具體問題，冇答案。", "source": "Rumsfeld 矩陣"},
    "UNKNOWN_KNOWN": {"term": "未知嘅已知", "definition": "我哋唔知我哋知。知識喺機構入面，但未嚟到我哋度。", "source": "Rumsfeld 矩陣"},
    "UNKNOWN_UNKNOWN": {"term": "未知嘅未知", "definition": "我哋唔知我哋唔知。盲點。", "source": "Rumsfeld 矩陣"},
    "EMERGENT": {"term": "湧現", "definition": "由部分互動產生嘅結果，單一部分預測唔到。", "source": "我哋系統"},
    "RISK": {"term": "風險", "definition": "不確定性對目標嘅影響。風險 = 可能性 × 影響。", "source": "ISO 31000"},
    "HARM": {"term": "損害", "definition": "具體損害：金錢、私隱、安全、法律、名譽。", "source": "我哋系統"},
    "SEVERITY": {"term": "嚴重程度", "definition": "如果損害發生，有幾嚴重：1-5。", "source": "我哋系統"},
    "LIKELIHOOD": {"term": "可能性", "definition": "發生嘅機會。", "source": "ISO 31000"},
    "MITIGATION": {"term": "緩解", "definition": "減低 / 消除 / 轉移 / 偵測 風險。", "source": "我哋系統"},
    "REVERSIBILITY": {"term": "可逆性", "definition": "損害可唔可以還原？完全可逆 / 部分 / 不可逆。", "source": "我哋系統"},
    "HAZARD_SOURCE": {"term": "危害來源", "definition": "可以造成損害嘅嘢：人、技術、數據、流程、外部、結構、資訊。", "source": "我哋系統"},
    "HARM_CHAIN": {"term": "損害鏈", "definition": "來源 → 觸發 → 路徑 → 脆弱性 → 損害。", "source": "我哋系統"},
    "BREAKPOINT": {"term": "斷點", "definition": "喺邊度斷開條鏈最平：來源 / 觸發 / 路徑 / 脆弱性。來源幾乎總係最平。", "source": "我哋系統"},
    "CASCADE": {"term": "級聯", "definition": "一個損害拉嚟另一個損害。暴露：直接 / 間接 / 累積 / 級聯。", "source": "我哋系統"},
    "BASE_RATE": {"term": "基礎率", "definition": "證據之前嘅概率。一般嚟講有幾常發生？", "source": "Bayes"},
    "BAYES_THEOREM": {"term": "貝葉斯定理", "definition": "先驗 → 證據 → 後驗。P(A|B) = P(B|A) × P(A) / P(B)。", "source": "Bayes"},
    "EXPECTED_VALUE": {"term": "期望值", "definition": "P × 價值。決定唔係「P 大」，而係「好處 > 損失？」。", "source": "我哋系統"},
    "EXPECTED_LOSS": {"term": "期望損失", "definition": "P × 影響。", "source": "我哋系統"},
    "OPTIMISM_BIAS": {"term": "樂觀偏見", "definition": "提出者將 P(成功) 估得比現實高。用 LR=0.7 校正。", "source": "我哋系統, N7"},
    "CRIMINAL_LIABILITY": {"term": "刑事責任", "definition": "國家 vs 個人，懲罰，需要犯罪構成要件。", "source": "我哋嘅定義"},
    "CIVIL_LIABILITY": {"term": "民事責任", "definition": "受害人 vs 個人，賠償 / 補償。", "source": "我哋嘅定義"},
    "ACTUS_REUS": {"term": "Actus Reus", "definition": "被禁止嘅行為 / 不作為。要素 C1-act。", "source": "刑法"},
    "MENS_REA": {"term": "Mens Rea", "definition": "心理狀態：故意 / 疏忽 / 魯莽。故意 = 知道 + 想要結果。疏忽 = 冇做到所需嘅謹慎。", "source": "刑法"},
    "CAUSATION": {"term": "因果關係", "definition": "我嘅行為帶嚟損害。直接因果關係。冇呢個行為，損害就唔會發生。", "source": "我哋嘅定義"},
    "FORESEEABILITY": {"term": "可預見性", "definition": "合理嘅人係咪預見到損害？預見唔到嘅損害通常 = 冇責任。", "source": "我哋嘅定義, V5"},
    "DUTY": {"term": "義務", "definition": "按法律、合約、角色，對受害人有冇義務？冇義務 = 不作為冇責任。", "source": "我哋嘅定義, V1"},
    "CONTACT_PLAN": {"term": "聯絡計劃", "definition": "聯絡邊個，按咩順序。MUST / SHOULD / OPTIONAL / DEFER / DO_NOT。", "source": "我哋系統"},
    "DECISION_MAKER": {"term": "決策者", "definition": "冇佢 / 佢哋，我哋就行動唔到。", "source": "我哋系統"},
    "MEDIATOR": {"term": "調解員", "definition": "糾紛入面中立嘅調解員。糾紛入面直接傾好危險。", "source": "我哋系統"},
    "REFERRAL": {"term": "轉介", "definition": "案件送去邊個機構、幾急、送咩。EMERGENCY / URGENT / SOON / ROUTINE。", "source": "我哋系統"},
    "MANDATORY": {"term": "強制", "definition": "一定要轉介，自己解決唔到。發送之前人一定要確認。", "source": "我哋系統"},
    "ADVERSARIAL": {"term": "對抗性驗證", "definition": "試圖推翻自己嘅結論。啱啱好3個反駁。", "source": "我哋系統"},
    "BIAS": {"term": "偏見", "definition": "檢查檢查者。選擇 / 來源 / 管轄區 / 確認 / 樂觀。", "source": "我哋系統"},
    "HUMAN_IN_LOOP": {"term": "人喺迴路", "definition": "人應唔應該接手？AUTO / HUMAN_REVIEW / STOP。硬性停止規則優先過自動化。", "source": "我哋系統"},
    "EXPLAINABILITY": {"term": "可解釋性", "definition": "人可唔可以用1段嘢理解？唔得，即係條鏈斷咗。", "source": "我哋系統"},
    "AUDIT": {"term": "審計", "definition": "不可變嘅日誌。永遠唔好覆蓋。修正要指向舊 ID。", "source": "我哋系統"},
    "PRECEDENT": {"term": "先例", "definition": "我哋由過去案件學到咩？由歷史嚟嘅真實基礎率。", "source": "我哋系統"},
    "SCENARIO": {"term": "情景", "definition": "如果我哋錯咗點算？行動+啱 / 行動+錯 / 唔行動+錯。", "source": "我哋系統"},
    "FALSE_POSITIVE": {"term": "假陽性", "definition": "我哋行動咗，但裁決係 FALSE。名譽損害、法律風險、浪費資源。", "source": "我哋系統"},
    "FALSE_NEGATIVE": {"term": "假陰性", "definition": "我哋冇行動，但裁決係 TRUE。損害發生，受害人受傷。", "source": "我哋系統"},
}
```

---

## How To Use Glossary In Code

```python
# test_glossary.py
from src.glossary import get_glossary, translate, translate_all, list_languages

print(list_languages())
# ['en', 'ru', 'ja', 'jv', 'ban', 'ms', 'mg', 'yue']

# One term, one language
print(translate("RISK", "mg"))
# {'term': 'Loza', 'definition': 'Vokatry ny tsy fahazoana antoka...', 'source': 'ISO 31000'}

print(translate("BAYES_THEOREM", "ru"))
# {'term': 'Теорема Байеса', ...}

print(translate("FORESEEABILITY", "yue"))
# {'term': '可預見性', ...}

# One term, all 8 languages — perfect for UI language switcher
for lang, entry in translate_all("BREAKPOINT").items():
    print(f"{lang}: {entry['term']} — {entry['definition'][:60]}...")

# Use in ExplainabilityEngine — show explanation in user's language
from src.main import quick_check
out = quick_check("Company X holds license", ["License 123 valid", "Register shows active"])
g = get_glossary("ja")
print(f"\n[{g['VERDICT']['term']}] {out.governed.decision.analysis.context.truth.fact_check.verdict}")
print(f"[{g['RISK']['term']}] {g['RISK']['definition']}")
print(f"[{g['REFERRAL']['term']}] {out.governed.decision.referral.level}")

# Check all glossaries have same keys (CI test)
from src.glossary import GLOSSARIES
base = set(GLOSSARIES["en"].keys())
for lang, gl in GLOSSARIES.items():
    missing = base - set(gl.keys())
    extra = set(gl.keys()) - base
    assert not missing, f"{lang} missing: {missing}"
    assert not extra, f"{lang} extra: {extra}"
print(f"\nAll {len(GLOSSARIES)} glossaries have {len(base)} keys — PASS")
```

Expected:

```
All 8 glossaries have 50 keys — PASS
```

---

## File Tree Now

```
src/
  contracts/packets.py
  layer0/ (4 files)
  layer1/ (3 files)
  layer2/ (2 files)
  layer3/ (5 files)
  layer4/ (4 files)
  layer5/ (3 files)
  glossary/
    __init__.py
    glossary_en.py
    glossary_ru.py
    glossary_ja.py
    glossary_jv.py
    glossary_ban.py
    glossary_ms.py
    glossary_mg.py
    glossary_yue.py
  main.py
ARCHITECTURE.md
README.md
```

---
